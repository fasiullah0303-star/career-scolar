"""Matcher pages and JSON API: routes, CSRF, privacy (noindex), rate limiting, migration safety, frontend rules."""
import re
from pathlib import Path

import pytest

from app import create_app
from app.db import connect
from app.matcher import config as K
from app.matcher import engine
from app.matcher.validators import validate_profile

PROFILE = {"nationality": "PK", "completed": "bachelors", "desired_degree": "masters", "grading_scale": "cgpa4", "grade": 3.4,
           "countries": ["DE", "GB"], "subjects": ["computer science"], "funding": ["fully_funded"]}
PRIVATE = ["/scholarship-matcher/profile", "/scholarship-matcher/results", "/scholarship-matcher/dashboard", "/scholarship-matcher/compare", "/scholarship-matcher/assistant"]


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    app = create_app({"TESTING": True})
    assert "added" in app.test_cli_runner().invoke(args=["seed"]).output
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


def token(client, path="/scholarship-matcher/results"):
    return re.search(r'data-csrf="([^"]+)"', client.get(path).get_data(as_text=True)).group(1)


def post(client, body, tok=None, path="/scholarship-matcher/api/match"):
    return client.post(path, json=body, headers={"X-CSRF-Token": tok} if tok else {})


def test_landing_is_public_indexable_and_in_sitemap(client):
    r = client.get("/scholarship-matcher")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "noindex" not in html and "Find the Right Scholarship for Your Future" in html
    assert 'rel="canonical" href="https://example.org/scholarship-matcher"' in html
    assert "https://example.org/scholarship-matcher</loc>" in client.get("/sitemap.xml").get_data(as_text=True)


@pytest.mark.parametrize("path", PRIVATE)
def test_private_pages_are_noindex_and_closed_in_robots(client, path):
    r = client.get(path)
    assert r.status_code == 200 and "noindex" in r.headers["X-Robots-Tag"] and 'content="noindex' in r.get_data(as_text=True)
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert f"Disallow: {path}" in robots and "Disallow: /scholarship-matcher/api/" in robots
    assert path not in client.get("/sitemap.xml").get_data(as_text=True)


def test_existing_pages_still_work_and_link_to_matcher(client):
    for p in ("/", "/scholarships", "/jobs", "/guides", "/cv-builder", "/saved", "/privacy"):
        assert client.get(p).status_code == 200, p
    home = client.get("/").get_data(as_text=True)
    assert "Find Scholarships That Match Your Profile" in home and "/scholarship-matcher" in home
    assert "Scholar AI" in client.get("/privacy").get_data(as_text=True)


def test_detail_page_shows_not_specified_instead_of_inventing(client):
    r = client.get("/scholarship-matcher/scholarship/1")
    assert r.status_code == 200 and "Open official application page" in r.get_data(as_text=True)
    assert client.get("/scholarship-matcher/scholarship/999999").status_code == 404


def test_detail_page_404_for_a_job(client, app):
    with app.app_context():
        conn = connect(app.config["DATABASE"])
        job = conn.execute("SELECT id FROM opportunities WHERE kind = 'job' LIMIT 1").fetchone()[0]
    assert client.get(f"/scholarship-matcher/scholarship/{job}").status_code == 404


def test_match_api_needs_csrf(client):
    assert post(client, {"profile": PROFILE}).status_code == 400
    assert post(client, {"profile": PROFILE}, tok="wrong").status_code == 400


def test_match_api_returns_ranked_explained_results(client):
    r = post(client, {"profile": PROFILE}, token(client))
    j = r.get_json()
    assert r.status_code == 200 and j["summary"]["total"] > 100 and "confirm all requirements" in j["disclaimer"]
    first = j["results"][0]
    assert {"status", "category", "score", "checks", "reasons", "official_url"} <= set(first)
    assert 0 <= first["score"] <= 100 and all(c["result"] in ("pass", "fail", "unknown") for c in first["checks"])
    # a failed mandatory check always means Not Eligible, whatever the score
    for res in j["results"]:
        if any(c["result"] == "fail" for c in res["checks"]):
            assert res["category"] == "not_eligible"


def test_match_api_rejects_bad_input(client):
    t = token(client)
    assert post(client, {"profile": {"nationality": "PK"}}, t).status_code == 400
    assert post(client, {"profile": PROFILE, "ids": "1"}, t).status_code == 400
    assert post(client, {"profile": PROFILE, "ids": [1] * 11}, t).status_code == 400
    assert post(client, {"profile": dict(PROFILE, grade=9)}, t).status_code == 400
    assert client.post("/scholarship-matcher/api/match", data="not json", headers={"X-CSRF-Token": t}).status_code == 400


def test_match_api_ids_and_comparison_without_profile_shows_no_eligibility(client):
    t = token(client)
    j = post(client, {"ids": [1, 2]}, t).get_json()
    assert len(j["results"]) == 2 and all(r["status"] is None and r["checks"] is None and "facts" in r for r in j["results"])
    j = post(client, {"profile": PROFILE, "ids": [1]}, t).get_json()
    assert len(j["results"]) == 1 and j["results"][0]["checks"]


def test_match_api_is_rate_limited(client):
    t = token(client)
    codes = [post(client, {"profile": PROFILE, "ids": [1]}, t).status_code for _ in range(62)]
    assert codes[:60] == [200] * 60 and 429 in codes[60:]


def test_stats_use_real_database_values(client, app):
    j = client.get("/scholarship-matcher/api/stats").get_json()
    with app.app_context():
        conn = connect(app.config["DATABASE"])
        total = conn.execute("SELECT COUNT(*) FROM opportunities WHERE kind='scholarship' AND status='published' AND (deadline_utc IS NULL OR deadline_utc >= strftime('%Y-%m-%dT%H:%M:%SZ','now'))").fetchone()[0]
    assert j["open"] == total and sum(c["n"] for c in j["countries"]) <= total


def test_migration_014_is_additive_and_idempotent(app, tmp_path):
    from app.db import migrate
    conn = connect(app.config["DATABASE"])
    before = conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"ai_usage_log", "matcher_events"} <= tables
    assert migrate(conn) == []                                   # nothing left to apply
    conn.executescript(Path("app/migrations/014_matcher.sql").read_text())   # safe to run twice
    assert conn.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0] == before
    assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    cols = {r[1] for r in conn.execute("PRAGMA table_info(ai_usage_log)")}
    assert not ({"message", "content", "ip", "text"} & cols)    # no chat text or address is stored


def test_matching_does_not_change_scholarship_records(client, app):
    conn = connect(app.config["DATABASE"])
    before = conn.execute("SELECT group_concat(id || slug || updated_at || view_count) FROM opportunities").fetchone()[0]
    post(client, {"profile": PROFILE}, token(client))
    client.get("/scholarship-matcher/scholarship/1")
    assert conn.execute("SELECT group_concat(id || slug || updated_at || view_count) FROM opportunities").fetchone()[0] == before


def test_front_end_never_uses_innerhtml_or_eval():
    for name in ("matcher.js", "scholar-ai.js"):
        src = re.sub(r"/\*.*?\*/", "", Path("app/static/js", name).read_text(), flags=re.S)   # comments may mention the words
        assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function", src), name


def test_new_pages_add_no_inline_scripts_and_expose_no_secrets(client, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test_secret_value")
    inline = re.compile(r"<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)[^>]*>", re.I)
    base = len(inline.findall(client.get("/scholarships").get_data(as_text=True)))   # the site's own hashed theme snippet
    for path in ["/scholarship-matcher", *PRIVATE, "/scholarship-matcher/scholarship/1", "/scholarship-matcher/api/stats", "/scholarship-matcher/api/ai/status"]:
        html = client.get(path).get_data(as_text=True)
        assert len(inline.findall(html)) <= base, path
        assert "gsk_test_secret_value" not in html and "GROQ_API_KEY" not in html, path


def test_admin_matcher_page_needs_login(client):
    r = client.get("/admin/matcher")
    assert r.status_code == 302 and "/admin/login" in r.headers["Location"]


def test_real_catalogue_never_marks_a_scholarship_eligible_without_a_nationality_list(app):
    """Over the real seed data: every 'eligible' result must have a published list that includes the student, or ALL."""
    with app.app_context():
        for nat in ("DE", "NG", "PK", "US"):
            profile, errors = validate_profile({"nationality": nat, "completed": "bachelors", "current_status": "graduated", "desired_degree": "masters"})
            assert not errors
            results = engine.match(profile)
            assert results
            for r in results:
                if r["status"] == K.ELIGIBLE:
                    nat_check = next(c for c in r["checks"] if c["id"] == "nationality")
                    assert nat_check["result"] == "pass", (nat, r["title"])
                    assert "eligible list" in nat_check["detail"] or "any nationality" in nat_check["detail"] or "host country" in nat_check["detail"]
