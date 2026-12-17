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
PRIVATE = ["/scholarship-matcher/discover", "/scholarship-matcher/discover/profile", "/scholarship-matcher/discover/saved", "/scholarship-matcher/discover/compare", "/scholarship-matcher/discover/alerts", "/scholarship-matcher/assistant"]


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


def token(client, path="/scholarship-matcher/discover"):
    return re.search(r'data-csrf="([^"]+)"', client.get(path).get_data(as_text=True)).group(1)


def post(client, body, tok=None, path="/scholarship-matcher/api/discover"):
    return client.post(path, json=body, headers={"X-CSRF-Token": tok} if tok else {})


def test_landing_is_public_indexable_and_in_sitemap(client):
    r = client.get("/scholarship-matcher")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "noindex" not in html and "Find the Right Scholarship" in html and "for Your Future" in html
    assert 'rel="canonical" href="https://example.org/scholarship-matcher"' in html
    assert "https://example.org/scholarship-matcher</loc>" in client.get("/sitemap.xml").get_data(as_text=True)


def test_existing_pages_still_work_and_link_to_matcher(client):
    for p in ("/", "/scholarships", "/jobs", "/guides", "/cv-builder", "/saved", "/privacy"):
        assert client.get(p).status_code == 200, p
    home = client.get("/").get_data(as_text=True)
    assert "Find Scholarships That Match Your Profile" in home and "/scholarship-matcher" in home
    assert "Scholar AI" in client.get("/privacy").get_data(as_text=True)


@pytest.mark.parametrize("path", PRIVATE)
def test_private_pages_are_noindex_and_closed_in_robots(client, path):
    r = client.get(path)
    assert r.status_code == 200 and "noindex" in r.headers["X-Robots-Tag"] and 'content="noindex' in r.get_data(as_text=True)
    robots = client.get("/robots.txt").get_data(as_text=True)
    assert "Disallow: /scholarship-matcher/discover" in robots and "Disallow: /scholarship-matcher/api/" in robots
    assert path not in client.get("/sitemap.xml").get_data(as_text=True)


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


def test_front_end_never_uses_innerhtml_or_eval():
    for name in ("discover.js", "palette.js", "scholar-ai.js"):
        src = re.sub(r"/\*.*?\*/", "", Path("app/static/js", name).read_text(), flags=re.S)   # comments may mention the words
        assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function", src), name


def test_new_pages_add_no_inline_scripts_and_expose_no_secrets(client, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test_secret_value")
    inline = re.compile(r"<script(?![^>]*\bsrc=)(?![^>]*application/ld\+json)[^>]*>", re.I)
    base = len(inline.findall(client.get("/scholarships").get_data(as_text=True)))   # the site's own hashed theme snippet
    for path in ["/scholarship-matcher", *PRIVATE, "/scholarship-matcher/api/ai/status"]:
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
