"""Command-line tools for Scholar Manager: `flask --app wsgi <command>`."""
import getpass

import click
from werkzeug.security import generate_password_hash

from ..db import execute, query
from . import auth, documents, reminders


def register_cli(app):
    @app.cli.command("manager-send-reminders")
    @click.option("--dry-run", is_flag=True, help="Show what would be sent without sending.")
    def send_reminders(dry_run):
        """Email the Scholar Manager reminders that are due (run daily)."""
        try:
            reminders.send_due(dry_run=dry_run, echo=click.echo)
        except RuntimeError as exc:
            raise click.ClickException(str(exc))

    @app.cli.command("manager-set-password")
    @click.option("--email", prompt="Account email")
    def set_password(email):
        """Set a new password for a student account (for when email reset is not available)."""
        email = email.strip().lower()
        if not query("SELECT 1 FROM users WHERE email = ?", (email,), one=True):
            raise click.ClickException("No account has that email address.")
        password = getpass.getpass(f"New password ({auth.MIN_PASSWORD}+ characters): ")
        problem = auth.check_password(password)
        if problem:
            raise click.ClickException(problem)
        if password != getpass.getpass("Repeat password: "):
            raise click.ClickException("Passwords do not match.")
        execute("UPDATE users SET password_hash = ? WHERE email = ?", (generate_password_hash(password), email))
        click.echo("Password updated.")

    @app.cli.command("manager-sweep-files")
    @click.option("--delete", is_flag=True, help="Delete the orphaned files (default: only list them).")
    def sweep_files(delete):
        """List (or delete) uploaded files that no database row refers to."""
        from ..db import get_db  # noqa: F401  (the command runs inside an app context)
        found = documents.sweep_orphans(dry_run=not delete)
        for p in found:
            click.echo(("deleted " if delete else "orphan ") + str(p))
        click.echo(f"{len(found)} orphaned file(s).")
