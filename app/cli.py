"""Command-line tools: `flask --app wsgi <command>`."""

import getpass

import click
from flask import current_app
from werkzeug.security import generate_password_hash

from .db import backup as db_backup
from .db import execute, query
from .utils import iso_utc, valid_email


def register(app):
    @app.cli.command("create-admin")
    @click.option("--email", prompt="Admin email")
    def create_admin(email):
        """Create an admin account (password is asked for, never passed as an argument)."""
        email = email.strip().lower()
        if not valid_email(email):
            raise click.ClickException("That email address is not valid.")
        password = getpass.getpass("Password (12+ characters): ")
        if len(password) < 12:
            raise click.ClickException("Use at least 12 characters.")
        if password != getpass.getpass("Repeat password: "):
            raise click.ClickException("Passwords do not match.")
        if query("SELECT 1 FROM admin_users WHERE email = ?", (email,), one=True):
            execute("UPDATE admin_users SET password_hash = ? WHERE email = ?", (generate_password_hash(password), email))
            click.echo(f"Password updated for {email}.")
        else:
            execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)",
                    (email, generate_password_hash(password), iso_utc()))
            click.echo(f"Admin {email} created.")

    @app.cli.command("seed")
    def seed():
        """Load verified launch listings and guides from seed/*.json (skips ones already present)."""
        from .bootstrap import seed_content

        added, skipped, guides_added = seed_content()
        click.echo(f"Opportunities: {added} added, {skipped} already present.")
        click.echo(f"Guides: {guides_added} added.")

    @app.cli.command("backup")
    def backup():
        """Write a consistent copy of the database to BACKUP_DIR."""
        dest = db_backup(current_app.config["DATABASE"], current_app.config["BACKUP_DIR"])
        click.echo(f"Backup written to {dest}")

    @app.cli.command("prune")
    def prune():
        """Delete old rate-limit records and error logs older than 90 days."""
        from datetime import timedelta
        from .utils import utcnow
        execute("DELETE FROM rate_events WHERE at < ?", (iso_utc(utcnow() - timedelta(days=2)),))
        execute("DELETE FROM system_errors WHERE created_at < ?", (iso_utc(utcnow() - timedelta(days=90)),))
        click.echo("Pruned.")

    @app.cli.command("send-alerts")
    @click.option("--dry-run", is_flag=True, help="Show who would get an email without sending anything.")
    def send_alerts(dry_run):
        """Email each subscriber the new opportunities since the last alert (run weekly)."""
        from .alerts import send_weekly
        try:
            send_weekly(dry_run=dry_run, echo=click.echo)
        except RuntimeError as e:
            raise click.ClickException(str(e))

    @app.cli.command("import-feeds")
    def import_feeds():
        """Fetch the feeds set in Admin > Automation and add new listings."""
        from .autoimport import run_import
        report = run_import(echo=click.echo)
        click.echo(f"Added {report['added']}, already known {report['duplicates']}, expired {report['expired']}, skipped {report['skipped']}.")

    @app.cli.command("prune-expired")
    def prune_expired_cmd():
        """Delete listings that closed more than the configured number of days ago."""
        from .autoimport import prune_expired
        prune_expired(echo=click.echo)

    @app.cli.command("auto-run")
    def auto_run():
        """The whole daily pass (import, then delete expired). Same as the automatic one; for a scheduled job."""
        from .autoimport import run_all
        click.echo(run_all(echo=click.echo))

    @app.cli.command("check-deadlines")
    def check_deadlines():
        """List published listings that closed or close within 7 days (for a daily cron)."""
        from . import opportunities as O
        rows = [O.enrich(r) for r in query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc IS NOT NULL ORDER BY deadline_utc")]
        for o in rows:
            if o["state"] in ("closed", "closing"):
                click.echo(f"{o['state']:8} {o['deadline_date']}  {o['title']}")

    @app.cli.command("quality-check")
    @click.option("--links", is_flag=True, help="Also test every official link (needs internet access; takes a few minutes).")
    @click.option("--no-pages", is_flag=True, help="Skip the rendered-page checks and only check the listing data.")
    @click.option("--fail-on", type=click.Choice(["error", "warning", "never"]), default="error",
                  help="Exit with status 1 when an issue of this level (or worse) is found.")
    def quality_check(links, no_pages, fail_on):
        """Check listing data and rendered pages (titles, canonical, headings, JSON-LD, sources, deadlines). Read-only."""
        from . import quality as Q
        found = Q.data_issues()
        if not no_pages:
            found += Q.site_issues(current_app.test_client(), current_app.config["SITE_URL"])
        if links:
            found += Q.link_issues()
        found.sort(key=lambda i: (Q.ORDER[i["severity"]], i["code"], i["where"]))
        for i in found:
            if i["severity"] != Q.INFO:
                click.echo(f"{i['severity']:8} {i['code']:22} {i['where'][:70]}  {i['message']}")
        counts = Q.summary(found)
        click.echo(f"\n{counts[Q.ERROR]} errors, {counts[Q.WARN]} warnings, {counts[Q.REVIEW]} to review, {counts[Q.INFO]} notes.")
        if (fail_on == "error" and counts[Q.ERROR]) or (fail_on == "warning" and (counts[Q.ERROR] or counts[Q.WARN])):
            raise SystemExit(1)
