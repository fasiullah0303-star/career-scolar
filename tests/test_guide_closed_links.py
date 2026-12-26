"""Guides must not send readers to a listing that has closed and disappeared (a closed listing returns 404).
The UTRIP (University of Tokyo) call closed on 25 December 2026; two guides linked to it."""
import hashlib
import json
import re
from pathlib import Path

import pytest

from app import create_app
from app import bootstrap
from app.db import execute, query

ROOT = Path(__file__).resolve().parent.parent
GUIDES = json.loads((ROOT / "seed" / "guides.json").read_text(encoding="utf-8"))
SLUGS = {x["slug"] for x in json.loads((ROOT / "seed" / "opportunities.json").read_text(encoding="utf-8"))}
CLOSED = "/internships/utrip-university-of-tokyo-research-internship-program-2027"


def test_no_guide_links_the_closed_utrip_listing():
    for g in GUIDES:
        assert CLOSED not in g["body"], g["slug"]


def test_the_calendar_guide_still_names_utrip_and_says_it_closed():
    g = next(x for x in GUIDES if x["slug"] == "summer-research-internships-abroad-timeline-for-international-students")
    assert "- UTRIP, University of Tokyo: 25 December 2026 (closed for this cycle)." in g["body"]
    g = next(x for x in GUIDES if x["slug"] == "scholarships-without-ielts-what-no-ielts-really-means")
    assert "UTRIP" not in g["body"] and g["body"].count("\n- The [") + g["body"].count("\n- [") >= 5, "five other examples remain"


def test_every_listing_link_in_the_guides_points_to_a_listing_we_hold():
    """Independent of today's date: a typo or a removed listing is caught even while every call is still open."""
    for g in GUIDES:
        for path in re.findall(r"\]\(/(?:scholarships|jobs|internships)/([^)#?\s]+)\)", g["body"]):
            assert path in SLUGS, (g["slug"], path)


def test_rewritten_guides_carry_a_valid_previous_hash():
    for g in GUIDES:
        if "previous_sha256" in g:
            assert re.fullmatch(r"[0-9a-f]{64}", g["previous_sha256"]), g["slug"]


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    return create_app({"TESTING": True})


def test_a_rewritten_guide_replaces_the_old_text_once_and_never_an_admin_edit(app, tmp_path, monkeypatch):
    old_a, old_b = "Old text A.", "Old text B."
    h = lambda t: hashlib.sha256(t.strip().encode("utf-8")).hexdigest()
    seed = [{"slug": "guide-a", "body": "New text A.", "previous_sha256": h(old_a)},
            {"slug": "guide-b", "body": "New text B.", "previous_sha256": h(old_b)}]
    (tmp_path / "guides.json").write_text(json.dumps(seed), encoding="utf-8")
    monkeypatch.setattr(bootstrap, "SEED_DIR", tmp_path)
    with app.app_context():
        for slug, body in (("guide-a", old_a), ("guide-b", old_b + " Edited by an admin.")):
            execute("INSERT INTO guides (slug, title, category, summary, body, status, updated_at) VALUES (?,?,?,?,?,?,?)",
                    (slug, slug, "scholarship", "s", body, "published", "2026-12-26T00:00:00Z"))
        assert bootstrap.refresh_guides() == 1
        got = lambda s: query("SELECT body FROM guides WHERE slug = ?", (s,), one=True)["body"]
        assert got("guide-a") == "New text A."
        assert got("guide-b") == old_b + " Edited by an admin."
        assert bootstrap.refresh_guides() == 0
