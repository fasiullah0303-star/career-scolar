"""Command-line tools: `flask --app wsgi <command>`."""

import getpass

import os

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
        # Scholar Manager documents live outside the database; archive them with the same time stamp so the two can be restored together.
        from .manager import documents as mdocs
        stamp = os.path.basename(dest)[len("career_scholar-"):-len(".db")]
        files = mdocs.backup_files(current_app.config["BACKUP_DIR"], stamp)
        click.echo(f"Scholar Manager files archived to {files}" if files else "No Scholar Manager files to archive.")

    @app.cli.command("manager-restore-files")
    @click.argument("archive", type=click.Path(exists=True, dir_okay=False))
    def manager_restore_files(archive):
        """Restore Scholar Manager documents from a manager_files-*.tar.gz made by `backup` (existing files are never overwritten)."""
        import tarfile
        from pathlib import Path
        from .manager import documents as mdocs
        root = Path(mdocs.storage_root()).resolve()
        root.mkdir(parents=True, exist_ok=True)
        n = 0
        with tarfile.open(archive, "r:gz") as tar:
            for m in tar:
                parts = Path(m.name).parts
                # only regular files shaped user_id/32-hex-key; nothing else (no links, no paths that climb out) is ever written
                if not m.isfile() or len(parts) != 3 or parts[0] != "manager_files" or not parts[1].isdigit() or len(parts[2]) != 32 or any(c not in "0123456789abcdef" for c in parts[2]):
                    continue
                dest = root / parts[1] / parts[2]
                if dest.exists():
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                with tar.extractfile(m) as src, open(dest, "wb") as out:
                    out.write(src.read())
                os.chmod(dest, 0o600)
                n += 1
        click.echo(f"Restored {n} file(s) to {root}")

    @app.cli.command("db-info")
    def db_info():
        """Read-only: where the database file is, what is in it, when it was created, and storage warnings.

        Run it on the host (for example `railway run flask --app wsgi db-info`, or in the service's shell). If
        "database created" is later than the day the site first went live, the file was rebuilt at some deploy."""
        from .persistence import describe_current_app
        rep = describe_current_app()
        f = rep["facts"]
        click.echo(f"Database file:            {f['database_path']}  ({'set by DATABASE_PATH' if f['database_path_variable_set'] else 'DEFAULT, DATABASE_PATH is not set'})")
        click.echo(f"Size:                     {f['size_bytes']} bytes")
        click.echo(f"Inside the app folder:    {'yes' if f['inside_app_folder'] else 'no'}")
        click.echo(f"Same disk as the code:    {'yes' if f['same_disk_as_the_code'] else 'no (a separate mount)'}")
        click.echo(f"Database created:         {f['database_created']}   (the day migration 001_initial ran)")
        click.echo(f"Latest migration:         {f['latest_migration']}")
        click.echo(f"Listings created:         {f['oldest_listing_created']}  to  {f['newest_listing_created']}")
        click.echo(f"Manager documents:        {f['manager_files']} file(s) in {f['manager_files_folder']}  (archives: {f['manager_file_archives']}, newest: {f['newest_manager_archive'] or 'none'})")
        for d in f["listing_creation_days"]:
            click.echo(f"    {d['day']}: {d['listings']} listings")
        click.echo(f"Oldest admin account:     {f['oldest_admin_created']}")
        click.echo(f"Oldest subscriber:        {f['oldest_subscriber_created']}")
        click.echo("Rows: " + ", ".join(f"{k} {v}" for k, v in f["counts"].items()))
        click.echo(f"Backups:                  {f['backup_files']} in {f['backup_folder']}  (newest: {f['newest_backup'] or 'none'})")
        for w in rep["warnings"]:
            click.echo(f"WARNING: {w}")
        if not rep["warnings"]:
            click.echo("No storage warnings. This is what the app can see from inside; confirm the volume in the host's dashboard.")

    @app.cli.command("prune")
    def prune():
        """Delete old rate-limit records and error logs older than 90 days."""
        from datetime import timedelta
        from .utils import utcnow
        execute("DELETE FROM rate_events WHERE at < ?", (iso_utc(utcnow() - timedelta(days=2)),))
        execute("DELETE FROM system_errors WHERE created_at < ?", (iso_utc(utcnow() - timedelta(days=90)),))
        from .scholar_ai import usage
        usage.prune()
        click.echo("Pruned.")

    @app.cli.command("prune-matcher")
    @click.option("--days", type=int, default=None, help="Keep this many days (default: the retention set in Admin > Matcher, 90 unless changed).")
    @click.option("--dry-run", is_flag=True, help="Only count what would be deleted.")
    def prune_matcher(days, dry_run):
        """Delete Matcher and Scholar AI usage counts older than the retention period (counts only: no chat text, no profiles, no IPs)."""
        from .scholar_ai import usage
        if days is not None and days < usage.RETENTION_RANGE[0]:
            raise click.ClickException(f"Refusing to keep less than {usage.RETENTION_RANGE[0]} days.")
        for table, n in usage.prune(days, dry_run).items():
            click.echo(f"{table}: {n} row(s) {'would be ' if dry_run else ''}deleted")

    @app.cli.command("send-alerts")
    @click.option("--dry-run", is_flag=True, help="Show who would get an email without sending anything.")
    def send_alerts(dry_run):
        """Email each subscriber the new opportunities since the last alert (run weekly)."""
        from .alerts import send_weekly
        try:
            send_weekly(dry_run=dry_run, echo=click.echo)
        except RuntimeError as e:
            raise click.ClickException(str(e))

    @app.cli.command("send-reminders")
    @click.option("--dry-run", is_flag=True, help="Show how many reminders are due without sending anything.")
    def send_reminders(dry_run):
        """Email the per-scholarship deadline reminders that are due (run daily)."""
        from .matcher.reminders import send_due
        try:
            send_due(dry_run=dry_run, echo=click.echo)
        except RuntimeError as e:
            click.echo(f"Not sent: {e}")      # missing SMTP settings is not an error: the reminders stay queued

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

    @app.cli.command("data-audit")
    @click.option("--report-only", is_flag=True, help="Print the problems but always exit 0.")
    @click.option("--verbose", is_flag=True, help="Also list every listing with missing information.")
    def data_audit(report_only, verbose):
        """Find listings whose text contradicts their stored data (closing time, funding label). Changes nothing."""
        from . import dataaudit
        results = dataaudit.run()
        total = 0
        for name, items in results.items():
            click.echo(f"\n== {name}: {len(items)}")
            for it in items:
                click.echo(f"  #{it['id']} {it['title'][:70]} | {it.get('line') or it.get('problem')}")
            total += len(items)
        click.echo(f"\n{total} contradiction(s) to review by hand.")
        gaps = dataaudit.missing_items()
        click.echo("\nMissing information (gaps to fill; these do not fail the run):")
        for name, items in gaps.items():
            click.echo(f"  {name}: {len(items)}")
            if verbose:
                for it in items:
                    click.echo(f"    #{it['id']} {it['title'][:70]} | {it['problem']}")
        if total and not report_only:
            raise click.exceptions.Exit(1)

    @app.cli.command("link-check")
    @click.option("--open-only", is_flag=True, help="Only listings that have not closed.")
    @click.option("--limit", type=int, default=0, help="Check only the first N addresses (0 = all).")
    @click.option("--output", type=click.Path(), default="", help="Also write the report to this file.")
    @click.option("--fail-on-broken", is_flag=True, help="Exit 1 when any address is broken.")
    def link_check(open_only, limit, output, fail_on_broken):
        """Check every official link and report the broken ones. Changes nothing."""
        from . import linkcheck
        usage = linkcheck.links(open_only)
        urls = list(usage)[:limit] if limit else list(usage)
        text, counts = linkcheck.report(linkcheck.check(urls), usage)
        click.echo(text)
        if output:
            from pathlib import Path
            Path(output).write_text(text + "\n", encoding="utf-8")
        if fail_on_broken and counts["broken"]:
            raise click.exceptions.Exit(1)

    @app.cli.command("funding-review")
    def funding_review():
        """List every scholarship whose funding label would change (dry run: nothing is written)."""
        from . import funding
        plans = funding.plan()
        for p in plans:
            if p["changed"]:
                click.echo(f"#{p['id']} {p['title'][:70]} | {p['current'] or 'no label'} -> {p['effective']}"
                           f"{' (' + p['amount'] + ')' if p['amount'] else ''}")
        for p in plans:
            if p["suggested_promotion"]:
                click.echo(f"SUGGEST (needs your review, not applied) #{p['id']} {p['title'][:70]} | {p['current'] or 'no label'} -> Fully funded")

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

    @app.cli.command("indexnow-status")
    def indexnow_status():
        """Show whether IndexNow is on, where the key file is, and the latest addresses sent."""
        from . import indexnow
        st = indexnow.status()
        click.echo(f"IndexNow is {'ON' if st['enabled'] else 'OFF'}"
                   + ("" if st["enabled"] else " (set INDEXNOW_ENABLED=1 on the host, with a public https SITE_URL, to switch it on)"))
        click.echo(f"Key file address: {st['key_url']}")
        click.echo(f"Addresses sent so far: {st['total']} (at most {st['per_hour_cap']} an hour)")
        for r in st["recent"]:
            click.echo(f"  {r['sent_at']}  HTTP {r['http_status']}  {r['url']}")

    @app.cli.command("indexnow-submit")
    @click.option("--all", "everything", is_flag=True, help="Send every public listing and guide, even those already sent in their current state.")
    @click.option("--dry-run", is_flag=True, help="Only list what would be sent.")
    def indexnow_submit(everything, dry_run):
        """Send changed public pages to IndexNow (the catch-up for anything queued but not yet sent)."""
        from . import indexnow
        if not indexnow.enabled():
            raise click.ClickException("IndexNow is off. Set INDEXNOW_ENABLED=1 on the host (the site address must be a public https one).")
        if everything:
            from .utils import listing_path
            paths = [listing_path(r["kind"], r["job_category"], r["slug"]) for r in query("SELECT kind, slug, job_category FROM opportunities WHERE status = 'published'")]
            paths += [f"/guides/{r['slug']}" for r in query("SELECT slug FROM guides WHERE status = 'published'")]
        else:
            paths = indexnow.pending_urls()
        click.echo(f"{len(paths)} address(es) {'would be sent' if dry_run else 'to send'}.")
        if dry_run:
            for p in paths[:50]:
                click.echo("  " + p)
            return
        result = indexnow.submit(paths, force=everything)
        click.echo(f"Sent {result['sent']}, skipped {result['skipped']}" + (f", last HTTP status {result['status']}" if result["status"] is not None else "") + ".")

    @app.cli.command("ai-report")
    @click.option("--days", type=click.Choice(["7", "30", "90"]), default="30")
    def ai_report(days):
        """Print the AI crawler and AI referral counters this server recorded (no estimates; see Admin > AI visibility)."""
        from . import visibility as VIS
        data = VIS.report(int(days))
        click.echo(f"Counts since {data['since']} ({days} days)\n")
        click.echo("AI crawler visits")
        for c in data["crawlers"] or []:
            click.echo(f"  {c['source']:18} {c['visits']:>6} visits  {c['errors']:>4} not successful  last seen {c['last_day']}")
        if not data["crawlers"]:
            click.echo("  none recorded")
        click.echo("\nPage views from AI assistants")
        for r in data["referrals"] or []:
            click.echo(f"  {r['source']:18} {r['views']:>6}")
        if not data["referrals"]:
            click.echo("  none recorded")
        click.echo("\nThese are counts of what this server saw. They say nothing about whether an assistant mentioned the site.")
