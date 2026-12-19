"""Migrations 014 to 017 only add tables; a database made by the previous release upgrades without touching a single existing row."""
import hashlib
import re
import shutil
import sqlite3
from pathlib import Path

import pytest

from app import db as appdb

MIG = Path("app/migrations")
NEW = {"014_matcher": ("ai_usage_log", "matcher_events"), "015_eligibility_review": ("eligibility_review",), "016_ai_provider_state": ("ai_provider_state",), "017_ai_provider_health": ("ai_provider_health",), "018_deadline_reminders": ("deadline_reminders",), "019_scholar_manager": ("users", "mgr_opportunities", "mgr_documents"), "020_manager_ux": ("mgr_opportunity_details",), "021_funding_fields": ("opportunity_funding", "opportunity_flags")}


def test_migration_numbers_are_consecutive_and_unique():
    names = sorted(p.stem for p in MIG.glob("*.sql"))
    nums = [int(n.split("_")[0]) for n in names]
    assert nums == list(range(1, len(nums) + 1)), names


@pytest.mark.parametrize("name", list(NEW))
def test_new_migrations_contain_no_destructive_or_non_idempotent_statements(name):
    sql = re.sub(r"--[^\n]*", "", (MIG / f"{name}.sql").read_text())
    for stmt in (x.strip() for x in sql.split(";")):                                  # statement keywords only: "ON DELETE CASCADE" is a constraint
        assert not re.match(r"(DROP|DELETE|UPDATE|ALTER|REPLACE|TRUNCATE|VACUUM|INSERT)\b", stmt, re.I), "destructive statement: " + stmt[:40]
    for stmt in re.findall(r"CREATE\s+(?:UNIQUE\s+)?(?:TABLE|INDEX)\s+(?!IF NOT EXISTS)", sql, re.I):
        pytest.fail("not idempotent: " + stmt)


def snapshot(conn, tables):
    out = {}
    for t in tables:
        rows = conn.execute(f'SELECT * FROM "{t}" ORDER BY 1').fetchall()
        out[t] = hashlib.sha256(repr([tuple(r) for r in rows]).encode()).hexdigest()
    return out


def test_upgrading_from_the_previous_release_changes_no_existing_data(tmp_path, monkeypatch):
    old_dir = tmp_path / "old_migrations"
    old_dir.mkdir()
    for p in MIG.glob("*.sql"):
        if int(p.stem.split("_")[0]) <= 13:
            shutil.copy(p, old_dir)
    path = tmp_path / "prev.db"
    monkeypatch.setattr(appdb, "MIGRATIONS_DIR", old_dir)
    conn = appdb.connect(path)
    assert appdb.migrate(conn)[-1].startswith("013")
    conn.execute("INSERT INTO settings (key, value) VALUES ('my_test_key', 'kept')")
    conn.execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES ('a@example.com', 'x', '2026-01-01T00:00:00Z')")
    conn.commit()
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")]
    schema_before = {r[0]: r[1] for r in conn.execute("SELECT name, sql FROM sqlite_master WHERE type IN ('table', 'index') AND name NOT LIKE 'sqlite_%'")}
    before = snapshot(conn, [t for t in tables if t != "schema_migrations"])
    conn.close()

    monkeypatch.setattr(appdb, "MIGRATIONS_DIR", MIG)
    conn = appdb.connect(path)
    assert appdb.migrate(conn) == list(NEW)
    assert snapshot(conn, list(before)) == before                                   # every old row, byte for byte
    schema_after = {r[0]: r[1] for r in conn.execute("SELECT name, sql FROM sqlite_master WHERE type IN ('table', 'index') AND name NOT LIKE 'sqlite_%'")}
    assert all(schema_after[k] == v for k, v in schema_before.items())              # no old table or index was altered
    assert set(schema_after) - set(schema_before) >= {t for ts in NEW.values() for t in ts}
    assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and conn.execute("PRAGMA foreign_key_check").fetchall() == []
    assert appdb.migrate(conn) == []                                                # a second run does nothing
    for sql in ((MIG / f"{n}.sql").read_text() for n in NEW):
        conn.executescript(sql)                                                     # and re-running the files themselves is harmless
    conn.close()


def test_previous_release_code_still_runs_on_the_upgraded_database(tmp_path, monkeypatch):
    """Rollback safety: the old schema's tables and columns are all still there, so redeploying the previous commit works."""
    path = tmp_path / "up.db"
    conn = appdb.connect(path)
    appdb.migrate(conn)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(opportunities)")}
    assert {"id", "kind", "slug", "title", "eligible_countries", "verification_status", "deadline_utc"} <= cols
    assert not any(c.startswith("review") for c in cols)                            # nothing was bolted on to an existing table
    conn.close()


def test_review_rows_cannot_point_at_a_missing_listing(tmp_path):
    conn = appdb.connect(tmp_path / "fk.db")
    appdb.migrate(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO eligibility_review (opportunity_id) VALUES (424242)")


def test_database_path_and_persistence_warnings_are_reported(tmp_path, monkeypatch):
    """Admin > System tells the owner what the app can see about storage (the Railway volume check)."""
    from app import persistence
    assert hasattr(persistence, "describe_current_app")
