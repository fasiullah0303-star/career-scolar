"""Expired listings: they are deleted by default, once at the next start, and never seeded again."""
import json
import logging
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
        d.update(slug=slug, dedupe_key=slug, deadline_utc=deadline, source_type=source)
        execute(f"INSERT INTO opportunities ({','.join(d)}) VALUES ({','.join('?' * len(d))})", list(d.values()))


def slugs(app):
    with app.app_context():
        return {r["slug"] for r in query("SELECT slug FROM opportunities")}


def test_by_default_every_expired_listing_is_deleted_straight_away(app):
    with app.app_context():
        assert AI.setting("expire_scope") == "all" and AI.setting("expire_delete_days") == "0"
    make_listing(app, "hand-closed-yesterday", iso_utc(utcnow() - timedelta(days=1)))
    make_listing(app, "hand-closed-an-hour-ago", iso_utc(utcnow() - timedelta(hours=1)))
    make_listing(app, "hand-open", iso_utc(utcnow() + timedelta(days=5)))
    make_listing(app, "hand-no-deadline", None)
    with app.app_context():
        assert AI.prune_expired() == 2
    s = slugs(app)
    assert {"hand-open", "hand-no-deadline"} <= s and not {"hand-closed-yesterday", "hand-closed-an-hour-ago"} & s


def test_the_one_time_purge_removes_closed_listings_and_runs_once(app):
    make_listing(app, "old-a", iso_utc(utcnow() - timedelta(days=30)))
    make_listing(app, "old-b", iso_utc(utcnow() - timedelta(days=2)), source="import")
    make_listing(app, "still-open", iso_utc(utcnow() + timedelta(days=2)))
    with app.app_context():
        assert B.purge_expired_listings(logging.getLogger("t")) == 2
    assert "old-a" not in slugs(app) and "old-b" not in slugs(app) and "still-open" in slugs(app)
    make_listing(app, "old-c", iso_utc(utcnow() - timedelta(days=3)))
    with app.app_context():
        assert B.purge_expired_listings(logging.getLogger("t")) == 0  # once per EXPIRED_PURGE value
    assert "old-c" in slugs(app)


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
            assert closing and closing > "2026-12-14", x["slug"]
            assert len(x.get("meta_description", "")) <= 160, x["slug"]
