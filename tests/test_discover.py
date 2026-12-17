"""Discover: the student-first presentation layer. It must never show an internal status, a score or a verification label, must never
invent eligibility, and must hide what the student should not see."""
import json
import re

import pytest

from app import create_app
from app.matcher import config as K
from app.matcher import discover as D
from app.matcher import engine

PROFILE = {"nationality": "PK", "desired_degree": "masters", "countries": [], "subjects": []}
FORBIDDEN = ("status", "score", "category", "verification", "verified", "confidence", "checks", "breakdown", "eligible")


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


def api(client, body, tok=True):
    return client.post("/scholarship-matcher/api/discover", json=body, headers={"X-CSRF-Token": token(client)} if tok else {})


def test_pages_render_and_are_private(client):
    for path in ("/scholarship-matcher/discover", "/scholarship-matcher/discover/1"):
        r = client.get(path)
        assert r.status_code == 200 and "noindex" in r.headers["X-Robots-Tag"], path
    assert "Disallow: /scholarship-matcher/discover" in client.get("/robots.txt").get_data(as_text=True)
    assert "/scholarship-matcher/discover" not in client.get("/sitemap.xml").get_data(as_text=True)
    assert client.get("/scholarship-matcher/discover/999999").status_code == 404


def test_api_needs_csrf_and_valid_profile(client):
    assert api(client, {"profile": PROFILE}, tok=False).status_code in (400, 403)
    assert api(client, {"profile": {}}).status_code == 400
    assert api(client, {"profile": PROFILE, "id": True}).status_code == 400
    assert api(client, {"profile": PROFILE, "id": 999999}).status_code == 404


def test_cards_never_leak_internal_fields(client):
    j = api(client, {"profile": PROFILE}).get_json()
    assert j["results"] and j["total"] >= len(j["results"])
    text = json.dumps(j).lower()
    for card in j["results"]:
        assert set(card) == {"id", "title", "organization", "country", "country_code", "flag", "funding", "levels", "coverage", "deadline",
                             "days_left", "soon", "note", "why", "url", "official_url"}
    for word in ("needs_verification", "likely_match", "insufficient", "partially_verified", "not_eligible", "\"score\"", "\"status\""):
        assert word not in text
    assert "you qualify" not in text and "you are eligible" not in text


def test_paging_is_stable_and_complete(client):
    seen, page = [], 1
    while True:
        j = api(client, {"profile": PROFILE, "page": page}).get_json()
        seen += [c["id"] for c in j["results"]]
        if not j["has_more"]:
            break
        page += 1
    assert len(seen) == len(set(seen)) == j["total"]


def test_hidden_rules(app):
    with app.test_request_context("/"):
        everything = engine.load_scholarships()
        profile, _ = __import__("app.matcher.validators", fromlist=["x"]).validate_profile(D.quick_profile(PROFILE, {}))
        shown = {c["id"] for c in D.discover(profile, per_page=500)["results"]}
        for o in everything:
            r = engine.evaluate(o, profile)
            if o["id"] in shown:
                assert r["category"] != K.NOT_ELIGIBLE and o["verification_status"] in ("verified", "partially_verified")
            if r["category"] == K.NOT_ELIGIBLE or o["verification_status"] == "awaiting":
                assert o["id"] not in shown


def test_stale_records_are_hidden(app, monkeypatch):
    with app.test_request_context("/"):
        profile, _ = __import__("app.matcher.validators", fromlist=["x"]).validate_profile(D.quick_profile(PROFILE, {}))
        before = D.discover(profile, per_page=500)["total"]
        assert before > 0
        monkeypatch.setattr(D, "_age", lambda opp: D.STALE_HIDE_DAYS + 1)
        assert D.discover(profile, per_page=500)["total"] == 0


def test_quick_profile_keeps_saved_details_and_assumes_prerequisite_only_when_missing():
    q = D.quick_profile({"nationality": "PK", "desired_degree": "phd", "completed": "masters", "grade": 3.5}, {"desired_degree": "masters"})
    assert q["completed"] == "masters" and q["grade"] == 3.5 and q["desired_degree"] == "masters"
    assert D.quick_profile({"nationality": "PK", "desired_degree": "masters"}, {})["completed"] == "bachelors"


def test_note_is_single_and_honest(app):
    with app.test_request_context("/"):
        profile, _ = __import__("app.matcher.validators", fromlist=["x"]).validate_profile(D.quick_profile(PROFILE, {}))
        cards = D.discover(profile, per_page=500)["results"]
        notes = [c["note"] for c in cards if c["note"]]
        assert notes, "the seed data has unknown nationality lists, so some notes are expected"
        for n in notes:
            assert n.count("\n") == 0 and len(n) < 200


def test_funding_filter_and_country_filter(client):
    j = api(client, {"profile": PROFILE, "filters": {"funding": "fully_funded"}}).get_json()
    assert all(c["funding"] == "Fully funded" for c in j["results"])
    if j["countries"]:
        code = j["countries"][0]["code"]
        k = api(client, {"profile": PROFILE, "filters": {"country": code}}).get_json()
        assert all(c["country_code"] == code for c in k["results"])


def test_detail_has_apply_button_and_no_status_words(client):
    j = api(client, {"profile": PROFILE}).get_json()
    cid = j["results"][0]["id"]
    html = client.get(f"/scholarship-matcher/discover/{cid}").get_data(as_text=True)
    assert "Apply on the official website" in html
    for word in ("Needs verification", "Likely match", "Insufficient", "Not verified"):
        assert word not in html


def test_feature_flag_controls_entry_point_only(client, app):
    assert "Quick search" not in client.get("/scholarship-matcher").get_data(as_text=True)
    with app.test_request_context("/"):
        from app.db import execute
        execute("INSERT INTO settings (key, value) VALUES ('matcher_discover', 'yes') ON CONFLICT(key) DO UPDATE SET value = excluded.value")
    assert "Quick search" in client.get("/scholarship-matcher").get_data(as_text=True)
    assert client.get("/scholarship-matcher/discover").status_code == 200


def test_frontend_rules():
    from pathlib import Path
    js = Path("app/static/js/discover.js").read_text()
    assert "innerHTML" not in js and "eval(" not in js and "location.search" not in js
    for tpl in ("discover.html", "discover_detail.html"):
        html = Path("app/templates/matcher") .joinpath(tpl).read_text()
        assert " style=" not in html and "<script>" not in html and "onclick" not in html
