"""Command-line tools: `flask --app wsgi <command>`."""

import getpass
import json
from pathlib import Path

import click
from flask import current_app
from werkzeug.security import generate_password_hash

from .db import backup as db_backup
from .db import execute, query
from .utils import iso_utc, valid_email

SEED_DIR = Path(__file__).resolve().parent.parent / "seed"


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
        from . import countries as C
        from . import opportunities as O
        from . import taxonomy as T

        added = skipped = 0
        data = json.loads((SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
        allowed = {
            "education_levels": T.codes(T.EDU_LEVELS),
            "funding_types": T.codes(T.FUNDING_TYPES),
            "employment_types": T.codes(T.EMPLOYMENT_TYPES),
            "other_countries": set(C.NAMES),
        }
        for item in data:
            for key, ok in allowed.items():
                if isinstance(item.get(key), list):
                    item[key] = T.join_multi(item[key], ok)
            key, dupes = O.find_duplicates(item)
            if dupes or query("SELECT 1 FROM opportunities WHERE slug = ?", (item.get("slug", ""),), one=True):
                skipped += 1
                continue
            O.save(item)
            added += 1
        click.echo(f"Opportunities: {added} added, {skipped} already present.")

        g_added = 0
        for g in json.loads((SEED_DIR / "guides.json").read_text(encoding="utf-8")):
            if query("SELECT 1 FROM guides WHERE slug = ?", (g["slug"],), one=True):
                continue
            now = iso_utc()
            execute("INSERT INTO guides (slug, title, category, summary, body, status, author_note, meta_description, published_at, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, 'published', ?, ?, ?, ?)",
                    (g["slug"], g["title"], g["category"], g["summary"], g["body"], g.get("author_note", ""),
                     g.get("meta_description", ""), g.get("published_at", now), now))
            g_added += 1
        click.echo(f"Guides: {g_added} added.")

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

    @app.cli.command("check-deadlines")
    def check_deadlines():
        """List published listings that closed or close within 7 days (for a daily cron)."""
        from . import opportunities as O
        rows = [O.enrich(r) for r in query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc IS NOT NULL ORDER BY deadline_utc")]
        for o in rows:
            if o["state"] in ("closed", "closing"):
                click.echo(f"{o['state']:8} {o['deadline_date']}  {o['title']}")
