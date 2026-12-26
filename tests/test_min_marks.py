"""Minimum grades added to scholarships (seed/listing_corrections_u6.json): each value comes from the official page, is short,
is written so the Matcher never compares it automatically, matches the seed, and applies once without touching an admin's edit."""
import html as htmllib
import json
import re
from pathlib import Path

import pytest

from app import create_app
from app import opportunities as O
from app import taxonomy as T
from app.bootstrap import CORRECTABLE, apply_listing_corrections
from app.db import execute, query
from app.matcher import grading

ROOT = Path(__file__).resolve().parent.parent
ROWS = json.loads((ROOT / "seed" / "listing_corrections_u6.json").read_text(encoding="utf-8"))
SEED = json.loads((ROOT / "seed" / "opportunities.json").read_text(encoding="utf-8"))


def test_file_is_well_formed():
    assert len(ROWS) >= 40
    assert "min_marks" in CORRECTABLE
    by_slug = {x["slug"]: x for x in SEED}
    seen = set()
    for r in ROWS:
        assert set(r) == {"slug", "field", "old", "new"} and r["field"] == "min_marks" and r["old"] == ""
        assert r["slug"] not in seen
        seen.add(r["slug"])
        assert by_slug[r["slug"]]["kind"] == "scholarship"
        assert 10 <= len(r["new"]) <= 118, r["new"]        # the "Can I apply?" row cuts text at 120 characters
        assert r["new"] == r["new"].strip() and not r["new"].endswith("..")


def test_the_seed_holds_the_same_values():
    by_slug = {x["slug"]: x for x in SEED}
    for r in ROWS:
        assert by_slug[r["slug"]]["min_marks"] == r["new"], r["slug"]


def test_the_matcher_never_compares_these_values_automatically():
    """Most official pages say "or equivalent", so a student's own grade is not compared with them; the Matcher keeps
    saying "read the official page" for these listings, exactly as before."""
    for r in ROWS:
        assert grading.parse_minimum(r["new"]) is None, r["new"]
        assert "%" not in r["new"] and not re.search(r"percent\b", r["new"], re.I), r["new"]


def test_values_state_a_grade_and_no_marketing_words():
    for r in ROWS:
        v = r["new"].lower()
        assert re.search(r"gpa|cgpa|grade|average|class|honours|2:1|2:2|minimum|atar|distinction|top 10|excellent", v), r["new"]
        for filler in ("unlock", "ultimate", "world-class", "prestigious"):
            assert filler not in v


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    return create_app({"TESTING": True})


def _save_blank(slug):
    """A scholarship that holds exactly what the live site holds today: an empty minimum-marks field."""
    template = next(x for x in SEED if x["kind"] == "scholarship" and x["slug"] not in {r["slug"] for r in ROWS})
    item = dict(template, slug=slug, title="Test " + slug[:30], deadline_date="2999-12-15", min_marks="")
    item["education_levels"] = T.join_multi(item["education_levels"], T.codes(T.EDU_LEVELS)) if isinstance(item.get("education_levels"), list) else item.get("education_levels", "")
    item["funding_types"] = T.join_multi(item["funding_types"], T.codes(T.FUNDING_TYPES)) if isinstance(item.get("funding_types"), list) else item.get("funding_types", "")
    for k, v in list(item.items()):
        if isinstance(v, list):
            item[k] = "," + ",".join(str(i) for i in v) + "," if v else ""
    O.save(item)
    execute("UPDATE opportunities SET min_marks = '' WHERE slug = ?", (slug,))


def test_applies_once_shows_on_the_page_and_never_over_an_admin_edit(app):
    first, second = ROWS[0], ROWS[1]
    with app.app_context():
        for r in (first, second):
            _save_blank(r["slug"])
        execute("UPDATE opportunities SET min_marks = ? WHERE slug = ?", ("Set by an admin", second["slug"]))
        assert apply_listing_corrections() >= 1
        got = lambda s: query("SELECT min_marks AS v FROM opportunities WHERE slug = ?", (s,), one=True)["v"]
        assert got(first["slug"]) == first["new"]
        assert got(second["slug"]) == "Set by an admin"
        assert apply_listing_corrections() == 0
    page = htmllib.unescape(app.test_client().get(f"/scholarships/{first['slug']}").get_data(as_text=True))
    flat = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    assert "Grades needed" in flat and first["new"] in flat
    assert "Grades needed Not stated" not in flat


def test_the_grades_row_is_hidden_when_no_grade_is_stated_and_shown_when_one_is(app):
    """About 174 scholarship pages state no grade. The "Can I apply?" box leaves the row out for them instead of
    printing "Grades needed: Not stated"; the other rows, and the full eligibility list further down, are unchanged."""
    slug = "grades-row-check-listing"
    with app.app_context():
        _save_blank(slug)
    c = app.test_client()
    flat = lambda: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", htmllib.unescape(c.get(f"/scholarships/{slug}").get_data(as_text=True))))
    page = flat()
    assert "Can I apply?" in page and "Who can apply" in page and "Degree level" in page
    assert "Grades needed" not in page
    assert "Minimum marks or GPA Not specified" in page, "the full eligibility list still says what is not specified"
    with app.app_context():
        execute("UPDATE opportunities SET min_marks = ? WHERE slug = ?", ("GPA 3.0 or equivalent", slug))
    page = flat()
    assert "Grades needed GPA 3.0 or equivalent" in page


def test_glance_function_leaves_the_grades_row_out_only_when_empty():
    base = {"kind": "scholarship", "eligible_all": False, "eligible_names": [], "international_eligible": "unknown", "levels": [],
            "min_qualification": "", "language_req": "unknown", "language_details": "", "funding": [], "funding_coverage": "",
            "required_documents": "", "docs_unconfirmed": False, "language_label": "Not stated"}
    labels = lambda marks: [r["label"] for r in O.apply_glance(dict(base, min_marks=marks))]
    assert "Grades needed" not in labels("") and "Grades needed" not in labels("   ")
    assert "Grades needed" in labels("GPA 3.0")
    assert labels("")[:2] == ["Who can apply", "Degree level"] and "What it pays for" in labels("")
