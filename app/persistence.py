"""Where the database lives, and whether that place is likely to survive a deploy. Read-only: nothing here writes,
moves or deletes a file or a row.

SQLite keeps everything (listings, admin edits, subscribers, reports, settings) in ONE file. On Railway and similar
hosts the app folder is rebuilt on every deploy, so the file must be on a mounted volume (README: mount `/data`, set
`DATABASE_PATH=/data/career_scholar.db`). The code cannot see the host's dashboard, so it reports what it can see
from inside the running app and says plainly what that proves and what it does not.
"""
import os
from pathlib import Path

TABLES = ("opportunities", "guides", "subscribers", "admin_users", "reports", "messages")


def _device(path):
    try:
        return os.stat(path).st_dev
    except OSError:
        return None


def _inside(path, folder):
    try:
        Path(path).resolve().relative_to(Path(folder).resolve())
        return True
    except ValueError:
        return False


def _count(conn, table):
    try:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    except Exception:  # a table this version does not have
        return None


def _one(conn, sql):
    try:
        row = conn.execute(sql).fetchone()
        return row[0] if row else None
    except Exception:
        return None


def storage_report(conn, db_path, backup_dir, base_dir, database_path_env_set, production):
    """Facts and plain-language warnings about the database file. `conn` is an open connection to that database."""
    db_path, backup_dir = str(db_path), str(backup_dir)
    db_dir = str(Path(db_path).parent)
    size = os.path.getsize(db_path) if os.path.exists(db_path) else None
    in_app = _inside(db_path, base_dir)
    own_disk = _device(db_dir) is not None and _device(db_dir) == _device(base_dir)
    backups = sorted(Path(backup_dir).glob("career_scholar-*.db")) if os.path.isdir(backup_dir) else []
    backup_in_app = _inside(backup_dir, base_dir)
    backup_same_disk = _device(backup_dir if os.path.isdir(backup_dir) else Path(backup_dir).parent) == _device(db_dir)

    facts = {
        "database_path": db_path,
        "database_path_variable_set": bool(database_path_env_set),
        "size_bytes": size,
        "inside_app_folder": in_app,
        "same_disk_as_the_code": own_disk,
        "counts": {t: _count(conn, t) for t in TABLES},
        "database_created": _one(conn, "SELECT applied_at FROM schema_migrations WHERE version = '001_initial'"),
        "latest_migration": _one(conn, "SELECT version || ' (' || applied_at || ')' FROM schema_migrations ORDER BY version DESC LIMIT 1"),
        "oldest_listing_created": _one(conn, "SELECT MIN(created_at) FROM opportunities"),
        "newest_listing_created": _one(conn, "SELECT MAX(created_at) FROM opportunities"),
        "listing_creation_days": [dict(day=r[0], listings=r[1]) for r in conn.execute(
            "SELECT substr(created_at, 1, 10) d, COUNT(*) FROM opportunities GROUP BY d ORDER BY d")] if _count(conn, "opportunities") is not None else [],
        "oldest_admin_created": _one(conn, "SELECT MIN(created_at) FROM admin_users"),
        "oldest_subscriber_created": _one(conn, "SELECT MIN(created_at) FROM subscribers"),
        "backup_folder": backup_dir,
        "backup_files": len(backups),
        "newest_backup": backups[-1].name if backups else None,
    }

    warnings = []
    if not database_path_env_set:
        warnings.append("DATABASE_PATH is not set, so the database is the default file inside the application folder. "
                        "On Railway, Render and similar hosts that folder is rebuilt on every deploy and the data is lost.")
    elif in_app:
        warnings.append("The database file is inside the application folder. That folder is rebuilt on every deploy on most hosts. "
                        "Point DATABASE_PATH at a mounted volume (for example /data/career_scholar.db).")
    elif production and own_disk:
        warnings.append("The database file is on the same disk as the application code, so no separate volume is mounted there. "
                        "This is a hint, not proof: confirm in the host's dashboard that a volume is attached at that path.")
    if production and (not backup_dir or backup_in_app):
        warnings.append("Backups are written inside the application folder, which is rebuilt on every deploy, so they are lost with it. "
                        "Set BACKUP_DIR to the volume (for example /data/backups).")
    elif production and backup_same_disk:
        warnings.append("Backups are on the same disk as the database. They protect against a bad change or a damaged file, "
                        "not against losing the disk: keep a copy somewhere else too.")
    if production and not backups:
        warnings.append("No backup file was found in the backup folder. Run `flask --app wsgi backup` (and schedule it).")
    return {"facts": facts, "warnings": warnings}


def describe_current_app():
    """The report for the running app. Needs an app context."""
    from flask import current_app

    from .db import get_db

    base_dir = Path(current_app.root_path).parent
    production = current_app.config.get("ENV_NAME") == "production"
    rep = storage_report(get_db(), current_app.config["DATABASE"], current_app.config["BACKUP_DIR"], base_dir,
                         bool(os.environ.get("DATABASE_PATH")), production)
    # Scholar Manager documents are files outside the database: they need the same persistence and backup care.
    from .manager.documents import storage_root
    root = storage_root()
    files = sum(1 for p in root.rglob("*") if p.is_file()) if root.is_dir() else 0
    archives = sorted(Path(current_app.config["BACKUP_DIR"]).glob("manager_files-*.tar.gz")) if os.path.isdir(current_app.config["BACKUP_DIR"]) else []
    rep["facts"].update(manager_files_folder=str(root), manager_files=files, manager_file_archives=len(archives), newest_manager_archive=archives[-1].name if archives else None)
    if current_app.config.get("MANAGER_MODE") == "local":
        return rep          # local mode keeps no documents on the server, so there is nothing to warn about
    if production and _inside(root, base_dir):
        rep["warnings"].append("Scholar Manager documents are stored inside the application folder, which is rebuilt on every deploy, so uploads would be lost. "
                               "Set MANAGER_STORAGE_DIR to the volume (for example /data/manager_files) or keep it next to the database.")
    if production and files and not archives:
        rep["warnings"].append("Scholar Manager has uploaded documents but no manager_files-*.tar.gz archive was found in the backup folder. "
                               "`flask --app wsgi backup` now archives them too: run and schedule it.")
    return rep


def log_startup_warnings(app):
    """One WARNING line per risk at start-up, in production only. Never raises: a report problem must not stop the site."""
    if app.config.get("ENV_NAME") != "production" or app.config.get("TESTING"):
        return
    try:
        with app.app_context():
            for text in describe_current_app()["warnings"]:
                app.logger.warning("storage check: %s", text)
    except Exception as exc:  # pragma: no cover - defensive
        app.logger.warning("storage check could not run: %s", exc)
