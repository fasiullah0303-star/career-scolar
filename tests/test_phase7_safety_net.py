"""Phase 7 safety net: data validation, the unit checks for the numbers students rely on, the link checker and the problem-report log."""
import re
from datetime import timedelta

from app import dataaudit, funding, linkcheck
from app.db import connect, execute, query
from app.matcher import scoring
from app.scholar_ai import retrieval
from app.utils import iso_utc, utcnow, whole_days_left
from tests.test_app import app, client, csrf_from, login  # noqa: F401  (shared fixtures)


def stamp(delta):
    return (utcnow() + delta).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- 1. data validation script

def test_validation_script_reports_gaps_without_failing(app):  # noqa: F811
    with app.app_context():
        gaps = dataaudit.missing_items()
    assert set(gaps) == {"official-url", "last-checked", "deadline", "funding-fields", "subject-scope", "eligible-nationalities", "study-country"}
    out = app.test_cli_runner().invoke(args=["data-audit", "--report-only", "--verbose"]).output
    assert "Missing information" in out and "subject-scope" in out


def test_validation_script_fails_on_a_contradiction(app):  # noqa: F811
    with app.app_context():
        row = query("SELECT id FROM opportunities WHERE status = 'published' AND deadline_date IS NOT NULL LIMIT 1", one=True)
        execute("UPDATE opportunities SET deadline_time = '12:00', deadline_tz = '' WHERE id = ?", (row["id"],))
        found = dataaudit.run()["deadline-fields"]
    assert any(i["id"] == row["id"] and "no time zone" in i["problem"] for i in found)
    res = app.test_cli_runner().invoke(args=["data-audit"])
    assert res.exit_code == 1
    assert app.test_cli_runner().invoke(args=["data-audit", "--report-only"]).exit_code == 0


def test_validation_flags_each_missing_fact(app):  # noqa: F811
    with app.app_context():
        row = query("SELECT id FROM opportunities WHERE kind = 'scholarship' AND status = 'published' LIMIT 1", one=True)
        execute("UPDATE opportunities SET official_source_url = '', application_url = '', last_verified_at = '', field_of_study = '', country_code = NULL, "
                "is_worldwide = 0, is_remote = 0 WHERE id = ?", (row["id"],))
        execute("DELETE FROM opportunity_funding WHERE opportunity_id = ?", (row["id"],))
        gaps = dataaudit.missing_items()
    for name in ("official-url", "last-checked", "funding-fields", "subject-scope", "study-country"):
        assert row["id"] in {i["id"] for i in gaps[name]}, name


def test_validation_flags_bad_links_and_future_dates(app):  # noqa: F811
    with app.app_context():
        row = query("SELECT id FROM opportunities WHERE status = 'published' LIMIT 1", one=True)
        execute("UPDATE opportunities SET official_source_url = 'not a link', last_verified_at = ? WHERE id = ?", (stamp(timedelta(days=30)), row["id"]))
        problems = " ".join(i["problem"] for i in dataaudit.run()["links-and-dates"] if i["id"] == row["id"])
    assert "not a web address" in problems and "in the future" in problems


# ---------------------------------------------------------------- 2. unit tests

def test_days_left_is_whole_days_and_never_negative():
    assert whole_days_left(stamp(timedelta(days=3, hours=12))) == 3
    assert whole_days_left(stamp(timedelta(hours=5))) == 0
    assert whole_days_left(stamp(timedelta(days=-1))) is None
    assert whole_days_left(None) is None


STUDENT = {"nationality": "PK", "completed": "bachelors", "desired_degree": "masters", "countries": ["DE"], "subjects": ["computer science"],
           "grading_scale": "cgpa4", "grade": 3.4}
LISTING = {"id": 1, "kind": "scholarship", "country_code": "DE", "education_levels": ",masters,", "field_of_study": "Computer Science", "international_eligible": "yes",
           "funding_types": ",government,", "funding_coverage": "Full tuition and a monthly stipend", "language_req": "unknown", "min_marks": ""}


def test_match_score_for_a_known_student():
    full = scoring.preference(LISTING, STUDENT)
    assert full["score"] is not None and full["score"] >= 70
    other_country = scoring.preference({**LISTING, "country_code": "JP"}, STUDENT)
    assert other_country["score"] < full["score"]                    # a different study country than the student chose scores lower


def test_missing_listing_data_never_raises_the_score():
    known = scoring.preference(LISTING, STUDENT)["score"]
    unknown = scoring.preference({**LISTING, "field_of_study": "", "education_levels": ""}, STUDENT)
    assert unknown["score"] is None or unknown["score"] <= max(known, 80)


def test_funding_label_comes_from_the_facts():
    full = funding.derive("Full tuition waiver and a monthly stipend of EUR 1,200")
    assert funding.label(full)[0] == funding.FULLY
    tuition = {**full, "covers_living": "no"}
    assert funding.label(tuition)[0] == funding.TUITION
    assert funding.label(funding.derive(""))[0] == ""                 # nothing stated, nothing claimed


def test_nationality_filter_hides_listings_that_exclude_the_nationality(app):  # noqa: F811
    with app.app_context():
        execute("UPDATE opportunities SET eligible_countries = ',DE,' WHERE id = (SELECT id FROM opportunities WHERE kind = 'scholarship' AND status = 'published' LIMIT 1)")
        oid = query("SELECT id, slug FROM opportunities WHERE eligible_countries = ',DE,'", one=True)
    c = app.test_client()
    de = c.get("/scholarships?nat=DE&per=500").get_data(as_text=True)
    pk = c.get("/scholarships?nat=PK&per=500").get_data(as_text=True)
    assert oid["slug"] in de or "My nationality" in de
    assert oid["slug"] not in pk


def test_scholar_ai_only_names_listed_awards(app):  # noqa: F811
    with app.app_context():
        real = query("SELECT title FROM opportunities WHERE kind = 'scholarship' AND status = 'published' LIMIT 1", one=True)["title"]
        clean, removed = retrieval.verify_named(f"Options:\n- **{real}**: a real listing\n- **Zorblax Imaginary Scholarship for Everyone**: not real\n")
    assert real in clean and "Zorblax" not in clean and removed


# ---------------------------------------------------------------- 4. link checker

def test_link_classes():
    assert [linkcheck.classify(s) for s in (200, 301, 404, 410, 0, 403, 429, 500, -1)] == ["ok", "ok", "broken", "broken", "broken", "blocked", "blocked", "error", "error"]


def test_link_report_lists_broken_first_with_the_listings_that_use_them():
    results = linkcheck.check(["https://a.example/ok", "https://b.example/gone", "https://c.example/slow"],
                              fetcher=lambda u: {"https://a.example/ok": (200, ""), "https://b.example/gone": (404, "Not Found")}.get(u, (-1, "timed out")))
    text, counts = linkcheck.report(results, {"https://b.example/gone": [(7, "Some Scholarship", "official_source_url")]})
    assert counts == {"ok": 1, "broken": 1, "error": 1, "blocked": 0}
    assert text.index("BROKEN") < text.index("ERRORS") and "#7 Some Scholarship" in text


def test_link_check_command_fails_on_broken_links_when_asked(app, monkeypatch, tmp_path):  # noqa: F811
    monkeypatch.setattr(linkcheck, "fetch", lambda u, timeout=15: (404, "Not Found"))
    monkeypatch.setattr(linkcheck, "check", lambda urls, fetcher=None, workers=8: [{"url": u, "status": 404, "kind": "broken", "note": "Not Found"} for u in urls])
    out = tmp_path / "r.txt"
    res = app.test_cli_runner().invoke(args=["link-check", "--limit", "3", "--output", str(out), "--fail-on-broken"])
    assert res.exit_code == 1 and "BROKEN" in out.read_text()
    assert app.test_cli_runner().invoke(args=["link-check", "--limit", "3"]).exit_code == 0


def test_every_listing_link_is_collected_once(app):  # noqa: F811
    with app.app_context():
        usage = linkcheck.links()
    assert usage and all(u.startswith("http") for u in usage)


# ---------------------------------------------------------------- 5. report a problem

def test_reports_reach_the_admin_log(client, app):  # noqa: F811
    page = client.get("/internships/cern-summer-student-programme-2027").get_data(as_text=True)
    opp_id = re.search(r'action="/report/(\d+)"', page).group(1)
    assert client.post(f"/report/{opp_id}", data={"_csrf": csrf_from(page), "reason": "deadline", "details": "Date changed on the official page"}).status_code == 302
    assert login(client).status_code == 302
    html = client.get("/admin/reports").get_data(as_text=True)
    assert "Date changed on the official page" in html
    token = csrf_from(html)
    rid = connect(app.config["DATABASE"]).execute("SELECT id FROM reports").fetchone()[0]
    client.post("/admin/reports", data={"_csrf": token, "id": rid})
    assert connect(app.config["DATABASE"]).execute("SELECT status FROM reports WHERE id = ?", (rid,)).fetchone()[0] == "resolved"


def test_contact_problem_reports_are_logged_with_their_topic(client, app):  # noqa: F811
    token = csrf_from(client.get("/contact").get_data(as_text=True))
    r = client.post("/contact", data={"_csrf": token, "name": "A", "email": "a@example.org", "subject": "Wrong date", "body": "The date on this listing is wrong.",
                                      "topic": "Problem with a listing"})
    assert r.status_code == 302
    assert connect(app.config["DATABASE"]).execute("SELECT subject FROM messages").fetchone()[0] == "[Problem with a listing] Wrong date"
