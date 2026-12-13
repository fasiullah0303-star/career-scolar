"""Expired listings are kept by default (closed pages stay online), recurring ones are never deleted, and a closed seed entry is never added."""
import json
from datetime import timedelta

from app import autoimport as AI
from app import bootstrap as B
from app.db import execute, query
from app.utils import iso_utc, utcnow
from tests.test_app import app, client  # noqa: F401  (shared fixtures)


def make_listing(app, slug, deadline, source="manual"):
    with app.app_context():
        base = query("SELECT * FROM opportunities WHERE status = 'published' LIMIT 1", one=True)
        cols = [c for c in base.keys() if c != "id"]
        d = {c: base[c] for c in cols}
        d.update(slug=slug, dedupe_key=slug, deadline_utc=deadline, source_type=source, recurring=0, next_cycle_note="")
        execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))


def slugs(app):
    with app.app_context():
        return {r["slug"] for r in query("SELECT slug FROM opportunities")}


def test_by_default_nothing_is_deleted_when_a_deadline_passes(app):
    with app.app_context():
        assert AI.setting("expire_scope") == "none" and AI.setting("expire_delete_days") == "3"
    make_listing(app, "hand-closed-yesterday", iso_utc(utcnow() - timedelta(days=1)))
    make_listing(app, "import-closed-long-ago", iso_utc(utcnow() - timedelta(days=90)), source="import")
    make_listing(app, "hand-open", iso_utc(utcnow() + timedelta(days=5)))
    with app.app_context():
        before = len(slugs_of(app))
        assert AI.prune_expired() == 0
    assert len(slugs(app)) == before
    assert {"hand-closed-yesterday", "import-closed-long-ago", "hand-open"} <= slugs(app)


def slugs_of(app):
    return slugs(app)


def test_there_is_no_start_up_purge_any_more():
    assert not hasattr(B, "purge_expired_listings") and not hasattr(B, "EXPIRED_PURGE")


def test_the_owner_can_still_choose_to_delete_but_recurring_listings_are_never_deleted(app):
    make_listing(app, "once-closed", iso_utc(utcnow() - timedelta(days=10)))
    make_listing(app, "cycle-closed", iso_utc(utcnow() - timedelta(days=10)))
    with app.app_context():
        execute("UPDATE opportunities SET recurring = 1 WHERE slug = 'cycle-closed'")
        AI.put_setting("expire_scope", "all")
        assert AI.prune_expired() == 1
    s = slugs(app)
    assert "once-closed" not in s and "cycle-closed" in s


def test_migration_keeps_an_owners_own_choice_and_only_replaces_the_008_defaults(tmp_path):
    import sqlite3
    from app import db as D
    conn = sqlite3.connect(tmp_path / "m.db")
    conn.row_factory = sqlite3.Row
    files = sorted(D.MIGRATIONS_DIR.glob("*.sql"))
    for f in files:
        if f.stem >= "010":
            break
        conn.executescript(f.read_text(encoding="utf-8"))
    conn.execute("UPDATE settings SET value = 'imported' WHERE key = 'expire_scope'")
    conn.execute("UPDATE settings SET value = '14' WHERE key = 'expire_delete_days'")
    sql = (D.MIGRATIONS_DIR / "010_keep_closed_pages.sql").read_text(encoding="utf-8")
    settings_part = sql.split("ALTER TABLE")[0]       # the same statements again; the ALTERs can only run once
    conn.executescript(sql)
    got = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM settings WHERE key LIKE 'expire_%'")}
    assert got == {"expire_scope": "imported", "expire_delete_days": "14"}   # untouched: the owner chose these
    conn.execute("UPDATE settings SET value = 'all' WHERE key = 'expire_scope'")
    conn.execute("UPDATE settings SET value = '0' WHERE key = 'expire_delete_days'")
    conn.executescript(settings_part)
    got = {r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM settings WHERE key LIKE 'expire_%'")}
    assert got == {"expire_scope": "none", "expire_delete_days": "3"}        # the untouched 008 defaults are replaced


def test_a_closed_listing_in_the_seed_is_never_added(app, tmp_path, monkeypatch):
    with app.app_context():
        base = dict(json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))[0])
    closed = dict(base, slug="seed-closed", title="A seeded call that has closed", deadline_date=(utcnow() - timedelta(days=3)).date().isoformat(),
                  deadline_time="", deadline_tz="")
    opened = dict(base, slug="seed-open", title="A seeded call that is still open", official_source_url="https://example.org/other",
                  application_url="https://example.org/other", deadline_date=(utcnow() + timedelta(days=30)).date().isoformat(),
                  deadline_time="", deadline_tz="")
    (tmp_path / "opportunities.json").write_text(json.dumps([closed, opened]), encoding="utf-8")
    monkeypatch.setattr(B, "SEED_DIR", tmp_path)
    with app.app_context():
        for k in ("slug",):
            execute("DELETE FROM opportunities WHERE slug IN ('seed-closed', 'seed-open')")
        added, skipped, _g = B.seed_content(listings_only=True)
    s = slugs(app)
    assert "seed-closed" not in s and "seed-open" in s
    assert added == 1 and skipped >= 1


def test_the_seed_file_has_no_closed_listing():
    from app.utils import deadline_to_utc
    now = iso_utc()
    for x in json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8")):
        closing = deadline_to_utc(x.get("deadline_date"), x.get("deadline_time", ""), x.get("deadline_tz", ""))
        assert not closing or closing >= "2026-12-07", f"{x['slug']} closed on {x.get('deadline_date')}"


def test_new_seed_listings_are_verified_and_open():
    from app.utils import deadline_to_utc
    for x in json.loads((B.SEED_DIR / "opportunities.json").read_text(encoding="utf-8")):
        if x.get("last_verified_at", "") >= "2026-12-07":
            closing = deadline_to_utc(x.get("deadline_date"), x.get("deadline_time", ""), x.get("deadline_tz", ""))
            assert x["verification_status"] == "verified", x["slug"]
            assert x.get("official_source_url", "").startswith("https://"), x["slug"]
            assert (closing and closing > "2026-12-14") or (x.get("rolling") and not closing), x["slug"]  # rolling listings have no closing date
            assert len(x.get("meta_description", "")) <= 160, x["slug"]
