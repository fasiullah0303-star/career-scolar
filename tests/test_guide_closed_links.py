"""Guides must not send readers to a listing that has closed and disappeared (a closed listing returns 404).
The UTRIP (University of Tokyo) call closed on 25 December 2026; two guides linked to it."""
import hashlib
import json
import re
from pathlib import Path

import pytest

from app import create_app
from app import bootstrap
from app import opportunities as O
from app.db import execute, query

ROOT = Path(__file__).resolve().parent.parent
GUIDES = json.loads((ROOT / "seed" / "guides.json").read_text(encoding="utf-8"))
SEED = json.loads((ROOT / "seed" / "opportunities.json").read_text(encoding="utf-8"))
SLUGS = {x["slug"] for x in SEED}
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


# ---------------------------------------------------------------- links to listings that left the site

def _listing(slug, kind, **over):
    template = next(x for x in SEED if x["kind"] == kind)
    item = dict(template, slug=slug, title="Test " + slug[:30], deadline_date="2999-12-15", status="published")
    item.update(over)
    for k, v in list(item.items()):
        if isinstance(v, list):
            item[k] = "," + ",".join(str(i) for i in v) + "," if v else ""
    O.save(item)


def test_link_to_a_listing_that_is_not_on_the_site_becomes_plain_text(app):
    with app.app_context():
        _listing("open-scholarship-x", "scholarship")
        _listing("open-internship-x", "job", job_category="internship")
        _listing("hidden-draft-x", "scholarship", status="draft")
        body = ("- [Open scholarship](/scholarships/open-scholarship-x) stays.\n"
                "- [Open internship](/internships/open-internship-x#language) stays, with its anchor.\n"
                "- [Same internship by the old path](/jobs/open-internship-x) stays (the site redirects it).\n"
                "- [Gone listing](/internships/gone-listing-x) loses its link.\n"
                "- [Unpublished listing](/scholarships/hidden-draft-x) loses its link.\n"
                "- [A job path for a scholarship](/jobs/open-scholarship-x) loses its link (that page does not exist).\n"
                "- [Guide](/guides/some-guide) and [the list](/internships) and [outside](https://example.org/a) are not listings.")
        out = O.link_only_live_listings(body)
    assert "[Open scholarship](/scholarships/open-scholarship-x)" in out
    assert "[Open internship](/internships/open-internship-x#language)" in out
    assert "[Same internship by the old path](/jobs/open-internship-x)" in out
    for text in ("Gone listing", "Unpublished listing", "A job path for a scholarship"):
        assert f"- {text} " in out and f"[{text}]" not in out
    assert "/internships/gone-listing-x" not in out and "/scholarships/hidden-draft-x" not in out and "/jobs/open-scholarship-x" not in out
    assert "[Guide](/guides/some-guide)" in out and "[the list](/internships)" in out and "[outside](https://example.org/a)" in out
    assert O.link_only_live_listings("No links here.") == "No links here."
    assert O.link_only_live_listings("") == ""


def test_the_guide_page_shows_plain_text_for_a_gone_listing_and_a_link_once_it_is_back(app):
    slug = "unlink-check-guide"
    body = "Intro line.\n\n- [Gone call](/internships/gone-call-y) closes soon.\n- [Open call](/scholarships/open-call-y) is open."
    with app.app_context():
        _listing("open-call-y", "scholarship")
        execute("INSERT INTO guides (slug, title, category, summary, body, status, updated_at, published_at) VALUES (?,?,?,?,?,?,?,?)",
                (slug, "Unlink check", "scholarship", "s" * 50, body, "published", "2026-12-26T00:00:00Z", "2026-12-26T00:00:00Z"))
    c = app.test_client()
    article = lambda: re.search(r'<div class="prose" data-article>(.*?)</div>', c.get(f"/guides/{slug}").get_data(as_text=True), re.S).group(1)
    page = article()
    assert 'href="/scholarships/open-call-y"' in page and "Gone call closes soon." in page
    assert "gone-call-y" not in page
    with app.app_context():
        _listing("gone-call-y", "job", job_category="internship")
    assert 'href="/internships/gone-call-y"' in article()
    # the stored guide was never changed
    with app.app_context():
        assert query("SELECT body FROM guides WHERE slug = ?", (slug,), one=True)["body"] == body
