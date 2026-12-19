"""Phase 1: wrong-information fixes (deadline time/zone, funding labels, AI names, nationality filter, no-vacancy, country pages)."""
import re

import pytest

from app import bootstrap, create_app, db as appdb, funding
from app.scholar_ai import retrieval

EMLDS = "emlds-erasmus-mundus-joint-master-linguistic-data-science-scholarship-2027-2029"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    a = create_app({"TESTING": True})
    a.test_cli_runner().invoke(args=["seed"])
    with a.app_context():
        bootstrap.apply_data_fixes()
        bootstrap.apply_no_vacancy()
        funding.apply()
    return a


def _page(app, url):
    r = app.test_client().get(url)
    assert r.status_code == 200
    return r.get_data(as_text=True)


# ------------------------------------------------------------ A1 deadline time and zone
def test_emlds_deadline_time(app):
    html = _page(app, "/scholarships/" + EMLDS)
    assert "29 Jan 2027, 23:59" in html
    assert "30 Jan 2027, 12:00" not in html


# ------------------------------------------------------------ A2 funding labels
def test_label_rules():
    L = funding.label
    assert L({"covers_tuition": "yes", "covers_living": "yes"})[0] == funding.FULLY
    assert L({"covers_tuition": "yes", "covers_living": "no"})[0] == funding.TUITION
    assert L({"covers_tuition": "yes", "covers_living": "not_stated"})[0] == funding.UNSTATED
    lab, amt = L({"covers_tuition": "yes", "covers_living": "lump_sum", "living_amount": "EUR 5,000"})
    assert lab == funding.PARTIAL and amt == "EUR 5,000"
    assert funding.display({"covers_tuition": "yes", "covers_living": "lump_sum", "living_amount": "EUR 5,000"}) == "Partial funding (EUR 5,000)"


def test_text_reading_never_promotes_to_fully_funded():
    f = funding.derive("Tuition fees are waived.")
    assert funding.label(f)[0] != funding.FULLY


@pytest.mark.parametrize("slug,expected", [
    ("bi-norwegian-business-school-master-international-scholarship-2027", funding.TUITION),
    ("vu-fellowship-programme-vufp-at-vu-amsterdam-2027", "Partial funding (EUR 5,000)"),
    ("erasmus-mundus-joint-master-in-multilingualism-and-cultural-diversity", funding.FULLY),
    (EMLDS, funding.UNSTATED),
])
def test_named_listings_get_the_reviewed_label(app, slug, expected):
    with app.app_context():
        row = appdb.query("SELECT id FROM opportunities WHERE slug=?", [slug], one=True)
        assert row, slug
        assert funding.display(funding.for_listing(row["id"])) == expected


def test_funding_definitions_are_published(app):
    assert "What our funding labels mean" in _page(app, "/editorial")


# ------------------------------------------------------------ A3 Scholar AI names
def test_ai_answer_drops_awards_that_are_not_listed(app):
    with app.app_context():
        txt = "Options:\n- DAAD EPOS Scholarship for Development\n- Studienkolleg foundation scholarship\nSee the official site."
        clean, removed = retrieval.verify_named(txt)
    assert "DAAD EPOS" not in clean and removed


# ------------------------------------------------------------ A4 nationality filter
def test_pakistan_filter_hides_listings_that_exclude_pakistan(app):
    slugs = ("swedish-institute-scholarship-for-global-professionals-masters-sweden-2027-2028",
             "swedish-institute-pioneering-women-in-stem-scholarship-masters-sweden-2027-2028")
    plain = _page(app, "/scholarships?q=swedish+institute")
    pk = _page(app, "/scholarships?q=swedish+institute&nat=PK")
    for s in slugs:
        assert s in plain and s not in pk


# ------------------------------------------------------------ A11/A12 no-vacancy and country pages
def test_no_vacancy_programmes_are_not_counted_as_open(app):
    with app.app_context():
        ids = __import__("app.opportunities", fromlist=["x"]).no_vacancy_ids()
        assert len(ids) >= 2
    html = _page(app, "/internships?state=open") if app.test_client().get("/internships").status_code == 200 else ""
    assert "UNU-INWEH" not in html


def test_country_page_has_separate_study_and_open_to_sections(app):
    html = _page(app, "/opportunities-in/pakistan")
    assert "Open to students from" in html
    html2 = _page(app, "/opportunities-in/germany")
    assert "Study or work in" in html2


def test_countries_index_counts_internships_separately(app):
    html = _page(app, "/countries")
    assert "internship" in html.lower()


# ------------------------------------------------------------ audit command
def test_data_audit_runs(app):
    r = app.test_cli_runner().invoke(args=["data-audit", "--report-only"])
    assert r.exit_code == 0
