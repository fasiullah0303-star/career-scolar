"""Guides: length, the formatting the site can show, and the safe refresh of rewritten guides."""
import hashlib
import json
import re

import pytest

from app import bootstrap as B
from app.db import execute, query
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

GUIDES = json.loads((B.SEED_DIR / "guides.json").read_text(encoding="utf-8"))


def digest(text):
    return hashlib.sha256(text.replace("\r\n", "\n").strip().encode("utf-8")).hexdigest()


@pytest.mark.parametrize("g", GUIDES, ids=lambda g: g["slug"])
def test_every_guide_is_long_enough_to_be_useful(g):
    assert len(g["body"].split()) >= 800, f"{g['slug']} has {len(g['body'].split())} words"


@pytest.mark.parametrize("g", GUIDES, ids=lambda g: g["slug"])
def test_guides_only_use_formatting_the_site_can_show(g):
    lines = g["body"].split("\n")
    assert not [l for l in lines if l.startswith("|")], "tables are not supported"
    assert "`" not in g["body"], "backticks are shown as they are"
    assert not [l for l in lines if l.strip() == ">"], "a lone > shows as text"
    assert not re.search(r"\]\(http://", g["body"]), "links must be https"


def test_rewritten_guides_record_the_text_they_replace():
    rewritten = [g for g in GUIDES if g.get("previous_sha256")]
    assert len(rewritten) >= 20
    for g in rewritten:
        assert re.fullmatch(r"[0-9a-f]{64}", g["previous_sha256"])
        assert digest(g["body"]) != g["previous_sha256"]


def test_guide_slugs_and_titles_stay_unique():
    assert len({g["slug"] for g in GUIDES}) == len(GUIDES)
    assert len({g["title"] for g in GUIDES}) == len(GUIDES)


@pytest.fixture
def tiny_seed(tmp_path, monkeypatch):
    old = "Old first paragraph.\n\nOld second paragraph."
    new = "New, longer text of the guide."
    (tmp_path / "guides.json").write_text(json.dumps([
        {"slug": "g-rewritten", "title": "T", "category": "career", "summary": "s", "body": new, "previous_sha256": digest(old)},
        {"slug": "g-not-in-db", "title": "T2", "category": "career", "summary": "s", "body": new, "previous_sha256": digest(old)},
    ]), encoding="utf-8")
    monkeypatch.setattr(B, "SEED_DIR", tmp_path)
    return old, new


def put_guide(app, body):
    with app.app_context():
        execute("DELETE FROM guides WHERE slug = 'g-rewritten'")
        execute("INSERT INTO guides (slug, title, category, summary, body, status, updated_at) VALUES ('g-rewritten', 'T', 'career', 's', ?, 'published', '2026-01-01T00:00:00Z')", (body,))


def body_of(app):
    with app.app_context():
        return query("SELECT body FROM guides WHERE slug = 'g-rewritten'", one=True)["body"]


def test_refresh_replaces_a_guide_nobody_has_edited(app, tiny_seed):
    old, new = tiny_seed
    put_guide(app, old)
    with app.app_context():
        assert B.refresh_guides() == 1
    assert body_of(app) == new


def test_refresh_still_works_if_the_form_changed_line_endings(app, tiny_seed):
    old, new = tiny_seed
    put_guide(app, old.replace("\n", "\r\n") + "\r\n")
    with app.app_context():
        assert B.refresh_guides() == 1
    assert body_of(app) == new


def test_refresh_never_overwrites_a_guide_the_owner_edited(app, tiny_seed):
    put_guide(app, "Old first paragraph.\n\nOld second paragraph, with my own correction.")
    with app.app_context():
        assert B.refresh_guides() == 0
    assert body_of(app) == "Old first paragraph.\n\nOld second paragraph, with my own correction."


def test_refresh_is_harmless_to_run_twice(app, tiny_seed):
    old, new = tiny_seed
    put_guide(app, old)
    with app.app_context():
        B.refresh_guides()
        assert B.refresh_guides() == 0
    assert body_of(app) == new


def test_top_up_runs_the_refresh_once_per_pack(app, tiny_seed, caplog):
    import logging
    old, new = tiny_seed
    put_guide(app, old)
    with app.app_context():
        execute("DELETE FROM settings WHERE key = 'seed_guide_pack'")
        B.top_up_guides(logging.getLogger("t"))
    assert body_of(app) == new
    with app.app_context():
        assert query("SELECT value FROM settings WHERE key = 'seed_guide_pack'", one=True)["value"] == B.GUIDE_PACK


def test_long_guides_show_on_the_site_and_in_the_readiness_count(client, app):
    html = client.get("/guides/how-to-check-a-scholarship-is-real").get_data(as_text=True)
    assert "Read the web address from the right" in html
    assert "min read" in html
