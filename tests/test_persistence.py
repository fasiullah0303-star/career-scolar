"""Priority 2: the read-only storage report (where the database is, what is in it, what looks risky)."""
import os
import re
import sqlite3
from pathlib import Path

import pytest

from app import create_app
from app import persistence as P
from tests.test_app import ADMIN_EMAIL, ADMIN_PASSWORD, login


def make_app(tmp_path, monkeypatch, **env):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "data" / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    return app


def test_report_counts_dates_and_does_not_change_the_database(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch)
    db = app.config["DATABASE"]
    before = Path(db).read_bytes() if not os.path.exists(db + "-wal") else None
    with app.app_context():
        rep = P.describe_current_app()
    f = rep["facts"]
    assert f["database_path"] == db and f["database_path_variable_set"] is True
    assert f["counts"]["opportunities"] > 100 and f["counts"]["guides"] > 10 and f["counts"]["subscribers"] == 0
    assert re.match(r"\d{4}-\d\d-\d\dT", f["database_created"])                 # when migration 001_initial ran
    assert f["listing_creation_days"] and sum(d["listings"] for d in f["listing_creation_days"]) == f["counts"]["opportunities"]
    assert f["oldest_listing_created"] <= f["newest_listing_created"]
    con = sqlite3.connect(db)
    n = con.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
    con.close()
    assert n == f["counts"]["opportunities"]
    if before is not None:
        assert Path(db).read_bytes() == before


def test_warns_when_database_path_is_not_set_or_inside_the_app_folder(tmp_path):
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript("CREATE TABLE schema_migrations (version TEXT, applied_at TEXT); CREATE TABLE opportunities (created_at TEXT);")
    base = tmp_path / "app"
    (base / "instance").mkdir(parents=True)
    rep = P.storage_report(conn, base / "instance" / "x.db", base / "backups", base, database_path_env_set=False, production=True)
    text = " ".join(rep["warnings"])
    assert "DATABASE_PATH is not set" in text and "Backups are written inside the application folder" in text and "No backup file" in text
    rep = P.storage_report(conn, base / "instance" / "x.db", base / "backups", base, database_path_env_set=True, production=True)
    assert any("inside the application folder" in w and "mounted volume" in w for w in rep["warnings"])


def test_no_warning_when_the_database_and_backups_are_outside_the_app_on_another_disk(tmp_path, monkeypatch):
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript("CREATE TABLE schema_migrations (version TEXT, applied_at TEXT); CREATE TABLE opportunities (created_at TEXT);")
    base, vol = tmp_path / "app", tmp_path / "data"
    (base).mkdir(); (vol / "backups").mkdir(parents=True)
    (vol / "backups" / "career_scholar-20261214-010101.db").write_bytes(b"x")
    devices = {str(base): 1, str(vol): 2, str(vol / "backups"): 2}
    monkeypatch.setattr(P, "_device", lambda p: devices.get(str(p)))
    rep = P.storage_report(conn, vol / "career_scholar.db", vol / "backups", base, database_path_env_set=True, production=True)
    # same-disk warning for the backup is expected (it is on the same volume as the database); nothing about the app folder or the disk
    assert not any("inside the application folder" in w or "same disk as the application code" in w or "No backup file" in w for w in rep["warnings"])
    assert any("same disk as the database" in w for w in rep["warnings"])
    assert rep["facts"]["backup_files"] == 1 and rep["facts"]["same_disk_as_the_code"] is False


def test_hint_when_production_database_shares_the_disk_with_the_code(tmp_path, monkeypatch):
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript("CREATE TABLE schema_migrations (version TEXT, applied_at TEXT); CREATE TABLE opportunities (created_at TEXT);")
    base, vol = tmp_path / "app", tmp_path / "data"
    base.mkdir(); vol.mkdir()
    monkeypatch.setattr(P, "_device", lambda p: 7)
    rep = P.storage_report(conn, vol / "c.db", vol / "b", base, database_path_env_set=True, production=True)
    assert any("same disk as the application code" in w and "hint, not proof" in w for w in rep["warnings"])


def test_db_info_command_is_read_only_and_prints_the_facts(tmp_path, monkeypatch):
    app = make_app(tmp_path, monkeypatch)
    out = app.test_cli_runner().invoke(args=["db-info"]).output
    for needle in ("Database file:", "Database created:", "Listings created:", "Rows: opportunities", "Backups:"):
        assert needle in out
    assert str(tmp_path / "data" / "t.db") in out and "set by DATABASE_PATH" in out


def test_admin_system_page_shows_the_storage_panel(tmp_path, monkeypatch):
    from werkzeug.security import generate_password_hash
    from app.db import connect
    from app.utils import iso_utc
    app = make_app(tmp_path, monkeypatch)
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)",
                 (ADMIN_EMAIL, generate_password_hash(ADMIN_PASSWORD), iso_utc()))
    conn.commit(); conn.close()
    c = app.test_client()
    login(c)
    html = c.get("/admin/system").get_data(as_text=True)
    assert "Database and storage" in html and "Database created (migration 001_initial ran)" in html
    assert "Listings were created on:" in html and str(tmp_path / "data" / "t.db") in html


def test_startup_warning_is_production_only_and_never_raises(tmp_path, monkeypatch, caplog):
    app = make_app(tmp_path, monkeypatch)
    app.config["TESTING"] = False
    app.config["ENV_NAME"] = "development"
    with caplog.at_level("WARNING"):
        P.log_startup_warnings(app)
    assert "storage check" not in caplog.text
    app.config["ENV_NAME"] = "production"
    monkeypatch.setattr(P, "describe_current_app", lambda: (_ for _ in ()).throw(RuntimeError("boom")))
    with caplog.at_level("WARNING"):
        P.log_startup_warnings(app)                                                   # must not raise
    assert "storage check could not run" in caplog.text
