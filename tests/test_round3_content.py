"""Round 3: verified RELIC and TIGP details, listing wording without repeated organisation text, safe corrections."""
import json
import re

from app import bootstrap
from app.db import execute, query
from tests.test_app import app, client  # noqa: F401  (shared fixtures)

RELIC = "relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura"
TIGP = "tigp-international-internship-program-tigp-iip-2027-academia-sinica"
SEED = json.loads((bootstrap.SEED_DIR / "opportunities.json").read_text(encoding="utf-8"))
ROWS = json.loads((bootstrap.SEED_DIR / "listing_corrections.json").read_text(encoding="utf-8"))


def text(page):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))


def test_relic_page_carries_the_verified_details(client):
    page = text(client.get(f"/scholarships/{RELIC}").get_data(as_text=True))
    for needle in ("Jagiellonian University", "Universidad de Guanajuato", "Universitat Autònoma de Barcelona",
                   "Sree Sankaracharya University of Sanskrit", "The Cyprus Institute", "Motivation letter in English, maximum 750 words",
                   "Copy of the photo page of a valid passport", "EUR 1,400 per month", "Accommodation, living costs, travel",
                   "relic-ma@rug.nl"):
        assert needle in page, needle
    assert "The official page lists what you must submit" not in page
    assert "does not list the partner universities" not in page


def test_relic_funding_label_matches_what_the_text_says():
    r = next(x for x in SEED if x["slug"] == RELIC)
    assert r["funding_types"] == ["fully_funded", "tuition_waiver"]   # no unsupported "Government scholarship"
    assert "EUR 1,400" in r["funding_coverage"] and "full participation fee waiver" in r["funding_coverage"]
    assert r["language_req"] == "other_english"  # IELTS is one of several accepted tests


def test_relic_source_and_application_links_are_different_official_pages():
    r = next(x for x in SEED if x["slug"] == RELIC)
    assert r["official_source_url"] == "https://www.relic-ma.eu/programme"
    assert r["application_url"] == "https://www.relic-ma.eu/copia-de-degree-policy"


def test_tigp_separates_application_dates_from_internship_dates(client):
    page = text(client.get(f"/internships/{TIGP}").get_data(as_text=True))
    assert "Application opens: 15 December 2026" in page and "Create Account button appears" in page
    assert "Internship (not the application): two months" in page and "1 May to 30 June" in page
    assert "NTD 30,000 per month" in page
    assert "two pages disagree" not in page


def test_job_pages_do_not_repeat_the_organisation_in_three_places():
    jobs = [x for x in SEED if x["kind"] == "job"]
    assert [x["slug"] for x in jobs if "is recruiting for this" in x["overview"]] == []
    assert [x["slug"] for x in jobs if re.fullmatch(r"[^\n]+ is based in [^\n]+\.", x.get("organization_info") or "")] == []
    rewritten = {r["slug"] for r in ROWS if r["field"] == "summary"}
    assert len(rewritten) >= 50
    assert [x["slug"] for x in jobs if x["slug"] in rewritten and x["slug"] != TIGP and f" at {x['organization']}" in x["summary"]] == []
    assert [x["slug"] for x in jobs if x["slug"] in rewritten and x["summary"].startswith(x["title"][:30])] == []


def test_rewritten_summaries_only_use_words_already_in_the_listing():
    old_by_slug = {}
    for r in ROWS:
        old_by_slug.setdefault(r["slug"], {})[r["field"]] = r["old"]
    # a later correction file may rewrite a summary on purpose, from the official page, for a whole listing
    later = {r["slug"] for p in sorted(bootstrap.SEED_DIR.glob("listing_corrections_*.json")) if p.name > "listing_corrections_s2.json"
             for r in json.loads(p.read_text(encoding="utf-8")) if r["field"] == "summary"}
    for x in SEED:
        old = old_by_slug.get(x["slug"], {})
        if x["slug"] in (RELIC, TIGP) or "summary" not in old or x["slug"] in later:
            continue
        role = re.search(r"The role: ([^\n]+)", old["overview"]).group(1).rstrip(".")
        assert role in x["summary"], x["slug"]


def test_corrections_apply_once_and_never_overwrite_an_admin_edit(app):
    with app.app_context():
        victim = next(x for x in SEED if x["kind"] == "job" and "summary" in {r["field"] for r in ROWS if r["slug"] == x["slug"]})
        old = next(r for r in ROWS if r["slug"] == victim["slug"] and r["field"] == "summary")
        execute("UPDATE opportunities SET summary = ? WHERE slug = ?", (old["old"], victim["slug"]))
        edited = next(x for x in SEED if x["kind"] == "job" and x["slug"] != victim["slug"]
                      and any(r["slug"] == x["slug"] and r["field"] == "summary" for r in ROWS))
        execute("UPDATE opportunities SET summary = 'Typed by the owner' WHERE slug = ?", (edited["slug"],))
        n = bootstrap.apply_listing_corrections()
        assert n >= 1
        final = old["new"]   # a later round may rewrite the same summary again (seed/listing_corrections_u*.json): the last value wins
        for path in sorted(bootstrap.SEED_DIR.glob("listing_corrections*.json")):
            for row in json.loads(path.read_text(encoding="utf-8")):
                if row["slug"] == victim["slug"] and row["field"] == "summary":
                    final = row["new"]
        assert query("SELECT summary FROM opportunities WHERE slug = ?", (victim["slug"],), one=True)[0] == final
        assert query("SELECT summary FROM opportunities WHERE slug = ?", (edited["slug"],), one=True)[0] == "Typed by the owner"
        assert bootstrap.apply_listing_corrections() == 0


def test_corrections_file_only_touches_known_columns():
    assert {r["field"] for r in ROWS} <= bootstrap.CORRECTABLE
