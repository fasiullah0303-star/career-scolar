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
    for path in ("/scholarship-matcher/discover",):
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
        assert set(card) == {"id", "title", "organization", "country", "country_code", "flag", "funding", "funding_codes", "levels", "coverage",
                             "deadline", "deadline_date", "days_left", "soon", "closed", "note", "why", "match", "confirmed", "missing", "url", "official_url"}
        assert set(card["match"]) == {"percent", "label", "factors", "breakdown", "not_counted", "note"}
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
    html = client.get(f"/scholarship-matcher/discover/{cid}", follow_redirects=True).get_data(as_text=True)
    assert "Apply on Official Website" in html
    for word in ("Needs verification", "Likely match", "Insufficient", "Not verified"):
        assert word not in html


def test_landing_page_is_the_indexable_entry_and_leads_to_discover(client):
    r = client.get("/scholarship-matcher")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "noindex" not in r.headers.get("X-Robots-Tag", "") and 'content="noindex' not in html
    assert "application/ld+json" in html and "How it works" in html and 'href="/scholarship-matcher/discover"' in html
    assert "Quick search" not in html and "/scholarship-matcher/profile" not in html and "/scholarship-matcher/results" not in html


def test_every_matcher_entry_point_goes_to_discover(client):
    home = client.get("/").get_data(as_text=True)
    assert 'href="/scholarship-matcher/discover"' in home and "Find My Scholarships" in home and 'href="/scholarship-matcher/profile"' not in home
    page = client.get("/scholarships").get_data(as_text=True)
    assert 'href="/scholarship-matcher/discover" title="Smart Scholarship Matcher"' in page


def test_frontend_rules():
    from pathlib import Path
    js = Path("app/static/js/discover.js").read_text()
    assert "innerHTML" not in js and "eval(" not in js and "document.write" not in js
    # the address bar is only ever READ, and only for the two palette shortcuts; the profile is never written into a URL
    assert js.count("location.search") == 1 and 'qs.get("country")' in js and 'qs.get("funding")' in js
    assert "history.pushState" not in js and "history.replaceState" not in js and "location.href =" not in js and "location.assign(" not in js
    for tpl in ("discover.html",):
        html = Path("app/templates/matcher") .joinpath(tpl).read_text()
        assert " style=" not in html and "<script>" not in html and "onclick" not in html


# ---------------------------------------------------------------- Discover 2.0: real match, dashboard data, reminders

FULL = {"nationality": "PK", "completed": "bachelors", "desired_degree": "masters", "grading_scale": "cgpa4", "grade": 3.4,
        "countries": ["DE", "GB", "NL"], "subjects": ["computer science"], "funding": ["fully_funded"]}


def test_match_percent_is_exactly_the_scoring_engine_score(app):
    from app.matcher.validators import validate_profile
    with app.test_request_context("/"):
        profile, errors = validate_profile(FULL)
        assert not errors
        by_id = {o["id"]: o for o in engine.load_scholarships()}
        out = D.discover(profile, per_page=500)["results"]
        assert out
        for c in out:
            real = engine.evaluate(by_id[c["id"]], profile)
            assert c["match"]["percent"] == real["score"]
            assert c["match"]["factors"] == real["score_basis"]
            assert [b["factor"] for b in c["match"]["breakdown"]] == [b["factor"] for b in real["breakdown"]]
            if c["match"]["percent"] is None:
                assert c["match"]["breakdown"] == []
            # preference match and eligibility stay separate: 'confirmed' and 'missing' come from the rule checks only
            assert {x["label"] for x in c["confirmed"]} <= {chk["label"] for chk in real["checks"] if chk["result"] == K.PASS}
            assert {x["label"] for x in c["missing"]} <= {chk["label"] for chk in real["checks"] if chk["result"] == K.UNKNOWN}


def test_no_profile_means_no_percentage_not_an_invented_one(client):
    j = api(client, {"profile": {}, "ids": [1, 2]}).get_json()
    assert j["results"] and all(c["match"]["percent"] is None and c["match"]["breakdown"] == [] for c in j["results"])


def test_sorting_options(client):
    for sort in ("best", "match", "deadline", "funded"):
        j = api(client, {"profile": FULL, "sort": sort, "page": 1}).get_json()
        assert j["results"], sort
    m = api(client, {"profile": FULL, "sort": "match"}).get_json()["results"]
    scores = [c["match"]["percent"] if c["match"]["percent"] is not None else -1 for c in m]
    assert scores == sorted(scores, reverse=True)
    d = api(client, {"profile": FULL, "sort": "deadline"}).get_json()["results"]
    dates = [c["deadline_date"] or "9999" for c in d]
    assert dates == sorted(dates)


def test_ids_similar_and_compare_modes(client):
    first = api(client, {"profile": FULL}).get_json()["results"]
    ids = [c["id"] for c in first[:3]]
    got = api(client, {"profile": FULL, "ids": ids}).get_json()["results"]
    assert [c["id"] for c in got] == ids
    sim = api(client, {"profile": FULL, "similar_to": ids[0]}).get_json()["results"]
    assert len(sim) <= 4 and all(c["id"] != ids[0] and not c["closed"] for c in sim)
    cmp_ = api(client, {"profile": FULL, "compare": ids}).get_json()["items"]
    assert [c["id"] for c in cmp_] == ids and all("facts" in c for c in cmp_)
    assert api(client, {"profile": FULL, "compare": ids[:1]}).status_code == 400
    assert api(client, {"profile": FULL, "ids": ["x"]}).status_code == 400
    assert api(client, {"profile": FULL, "ids": list(range(51))}).status_code == 400


def test_profile_endpoint_validates_and_cleans(client):
    tok = token(client)
    ok = client.post("/scholarship-matcher/api/discover/profile", json={"profile": dict(FULL, evil="<script>")}, headers={"X-CSRF-Token": tok})
    assert ok.status_code == 200 and "evil" not in ok.get_json()["profile"]
    bad = client.post("/scholarship-matcher/api/discover/profile", json={"profile": {"nationality": "PK"}}, headers={"X-CSRF-Token": tok})
    assert bad.status_code == 400 and bad.get_json()["fields"]


def test_all_discover_pages_render(client):
    for path in ("", "/profile", "/saved", "/compare", "/alerts"):
        r = client.get("/scholarship-matcher/discover" + path)
        html = r.get_data(as_text=True)
        assert r.status_code == 200 and "noindex" in r.headers["X-Robots-Tag"], path
        for label in ("Discover", "My Profile", "Saved", "Compare", "Alerts", "Guides"):
            assert label in html, (path, label)
        assert " style=" not in html


def test_existing_matcher_pages_still_work(client):
    for p in ("/scholarship-matcher", "/scholarship-matcher/assistant", "/scholarship-matcher/discover"):
        assert client.get(p).status_code == 200, p


# ---- reminders

def _future_opp_id(app):
    from app.db import query
    from app.utils import iso_utc
    with app.test_request_context("/"):
        row = query("SELECT id FROM opportunities WHERE kind='scholarship' AND status='published' AND deadline_utc > ? ORDER BY deadline_utc LIMIT 1", (iso_utc(),), one=True)
        return row["id"]


def remind(client, **body):
    return client.post("/scholarship-matcher/api/discover/reminder", json=body, headers={"X-CSRF-Token": token(client)})


def test_reminder_validation_and_consent(client, app):
    oid = _future_opp_id(app)
    good = {"id": oid, "email": "a@example.com", "days_before": 7, "consent": True}
    assert remind(client, **dict(good, consent=False)).status_code == 400
    assert remind(client, **dict(good, email="nope")).status_code == 400
    assert remind(client, **dict(good, days_before=5)).status_code == 400
    assert remind(client, **dict(good, id=999999)).status_code == 400
    assert remind(client, **dict(good, id="1")).status_code == 400
    assert remind(client, **good).status_code == 200


def test_reminder_is_sent_once_and_never_duplicated(app, client, monkeypatch):
    from datetime import timedelta
    from app.db import execute, query
    from app.matcher import reminders as RM
    from app.utils import iso_utc, utcnow
    oid = _future_opp_id(app)
    assert remind(client, id=oid, email="a@example.com", days_before=7, consent=True).status_code == 200
    assert remind(client, id=oid, email="A@Example.com", days_before=7, consent=True).status_code == 200      # same reminder again: no second row
    sent = []

    class FakeSMTP:
        def __init__(self, *a, **k): pass
        def starttls(self): pass
        def login(self, *a): pass
        def send_message(self, msg): sent.append(msg)
        def quit(self): pass
    for k, v in (("SMTP_HOST", "h"), ("SMTP_USER", "u"), ("SMTP_PASSWORD", "p"), ("ALERTS_FROM", "Scholar Career <a@b.co>")):
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(RM.smtplib, "SMTP", FakeSMTP)
    with app.test_request_context("/"):
        assert query("SELECT COUNT(*) n FROM deadline_reminders", one=True)["n"] == 1
        execute("UPDATE opportunities SET deadline_utc = ? WHERE id = ?", (iso_utc(utcnow() + timedelta(days=3)), oid))   # inside the 7-day window
        assert RM.send_due(echo=lambda *_: None) == 1
        assert RM.send_due(echo=lambda *_: None) == 0                        # already sent: never again
    assert len(sent) == 1 and sent[0]["To"] == "a@example.com" and "Unsubscribe" in sent[0].get_body(("plain",)).get_content()
    assert "List-Unsubscribe" in sent[0]


def test_reminder_not_due_yet_and_missing_smtp_is_graceful(app, client, monkeypatch):
    from app.matcher import reminders as RM
    for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "ALERTS_FROM"):
        monkeypatch.delenv(k, raising=False)
    oid = _future_opp_id(app)
    assert remind(client, id=oid, email="b@example.com", days_before=1, consent=True).status_code == 200
    with app.test_request_context("/"):
        assert RM.send_due(echo=lambda *_: None) == 0                        # a deadline further away than 1 day is not due
    result = app.test_cli_runner().invoke(args=["send-reminders"])
    assert result.exit_code == 0                                             # never a crash


def test_missing_smtp_keeps_due_reminders_queued(app, client, monkeypatch):
    from datetime import timedelta
    from app.db import execute, query
    from app.matcher import reminders as RM
    from app.utils import iso_utc, utcnow
    for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "ALERTS_FROM"):
        monkeypatch.delenv(k, raising=False)
    oid = _future_opp_id(app)
    assert remind(client, id=oid, email="c@example.com", days_before=7, consent=True).status_code == 200
    with app.test_request_context("/"):
        execute("UPDATE opportunities SET deadline_utc = ? WHERE id = ?", (iso_utc(utcnow() + timedelta(days=2)), oid))
        with pytest.raises(RuntimeError):
            RM.send_due(echo=lambda *_: None)
        assert query("SELECT sent_at FROM deadline_reminders", one=True)["sent_at"] is None


def test_unsubscribe_link_removes_the_address(app, client):
    from app.db import query
    from app.matcher import reminders as RM
    oid = _future_opp_id(app)
    assert remind(client, id=oid, email="d@example.com", days_before=3, consent=True).status_code == 200
    with app.test_request_context("/"):
        row = query("SELECT * FROM deadline_reminders", one=True)
        tok = RM.token(row["id"], row["email"])
    assert client.get(f"/scholarship-matcher/reminders/{tok}").status_code == 200
    assert client.get("/scholarship-matcher/reminders/1-bad").status_code == 200       # invalid link: page says so, nothing is deleted
    page = client.get(f"/scholarship-matcher/reminders/{tok}").get_data(as_text=True)
    t = re.search(r'name="_csrf" value="([^"]+)"', page).group(1)
    assert "removed" in client.post(f"/scholarship-matcher/reminders/{tok}", data={"_csrf": t}).get_data(as_text=True)
    with app.test_request_context("/"):
        assert query("SELECT COUNT(*) n FROM deadline_reminders", one=True)["n"] == 0


def test_reminder_endpoint_is_rate_limited(client, app):
    oid = _future_opp_id(app)
    codes = [remind(client, id=oid, email=f"u{i}@example.com", days_before=7, consent=True).status_code for i in range(12)]
    assert 429 in codes


# ---------------------------------------------------------------- command palette and Dynamic Island

def test_extra_left_panel_is_gone_but_main_sidebar_and_mobile_nav_stay(client):
    for path in ("", "/profile", "/saved", "/compare", "/alerts"):
        html = client.get("/scholarship-matcher/discover" + path).get_data(as_text=True)
        assert 'class="dc-rail' not in html and "dc-rail-title" not in html and "dc-shell" not in html, path
        assert 'aria-label="Discover navigation (mobile)"' in html                       # bottom navigation kept
        assert "data-gx-open" in html and "data-gx-island" in html and "data-gx-palette" in html
        assert 'role="combobox"' in html and 'role="listbox"' in html
        assert 'class="side' in html or "sidebar" in html.lower() or "Free CV Builder" in html   # the site's own sidebar is untouched
        for label in ("Discover Scholarships", "My Profile", "Saved Scholarships", "Compare Scholarships", "Deadline Alerts", "Scholarship Guides"):
            assert label in html, (path, label)
    css = open("app/static/css/discover.css").read()
    assert ".dc-rail" not in css


def search(client, q):
    return client.post("/scholarship-matcher/api/discover/search", json={"q": q}, headers={"X-CSRF-Token": token(client)})


def test_palette_search_returns_only_real_published_scholarships(client, app):
    from app.db import query
    j = search(client, "erasmus").get_json()
    assert j["scholarships"]
    with app.test_request_context("/"):
        for r in j["scholarships"]:
            row = query("SELECT title, status, kind FROM opportunities WHERE id = ?", (r["id"],), one=True)
            assert row and row["status"] == "published" and row["kind"] == "scholarship" and row["title"] == r["title"]
            assert r["url"].startswith("/scholarships/") and r["url"] != "/scholarships/"
    assert search(client, "zzqxjv").get_json() == {"scholarships": [], "filters": []}     # nothing invented for a nonsense query
    assert search(client, "e").get_json() == {"scholarships": [], "filters": []}


def test_palette_country_and_funding_shortcuts_are_real(client):
    j = search(client, "UK scholarships").get_json()
    assert j["filters"] == [{"label": "Show scholarships: United Kingdom", "url": "/scholarship-matcher/discover?country=GB"}]
    assert all(r["country"] == "United Kingdom" for r in j["scholarships"])
    k = search(client, "germany fully funded").get_json()
    assert k["filters"][0]["url"] == "/scholarship-matcher/discover?country=DE&funding=fully_funded"
    # a country with no listing gets no shortcut (never promise what is not there)
    assert search(client, "antarctica").get_json()["filters"] == []
    assert search(client, "us").get_json()["filters"][0]["url"].endswith("country=US")
    assert search(client, "bonus").get_json()["filters"] == []                              # whole words only: 'us' inside a word does not count


def test_palette_search_validation_and_rate_limit(client):
    bad = client.post("/scholarship-matcher/api/discover/search", json={"q": 5}, headers={"X-CSRF-Token": token(client)})
    assert bad.status_code == 400
    assert client.post("/scholarship-matcher/api/discover/search", json={"q": "uk"}).status_code in (400, 403)   # CSRF


def status(client, profile, saved):
    return client.post("/scholarship-matcher/api/discover/status", json={"profile": profile, "saved": saved}, headers={"X-CSRF-Token": token(client)})


def test_island_numbers_match_the_stored_data(app, client):
    from datetime import timedelta
    from app.db import execute
    from app.matcher.validators import validate_profile
    from app.utils import iso_utc, utcnow
    with app.test_request_context("/"):
        profile, _ = validate_profile(D.quick_profile(PROFILE, {}))
        items = [(o, engine.evaluate(o, profile)) for o in engine.load_scholarships()]
        since = (utcnow() - timedelta(days=D.NEW_DAYS)).strftime("%Y-%m-%d")
        expect_new = sum(1 for o, r in items if D.visible(o, r) and r["state"] != "closed" and D._added(o) >= since)
        saved = [o["id"] for o, r in items if r["days_left"] is not None and 0 <= r["days_left"] <= D.DEADLINE_DAYS][:2]
        expect_dead = len(saved)
    j = status(client, PROFILE, saved).get_json()
    assert j["new_matches"]["count"] == expect_new and j["has_profile"] is True
    assert j["deadlines"]["count"] == expect_dead == len(j["deadlines"]["items"]) and j["saved"]["total"] == len(saved)
    assert all(0 <= d["days_left"] <= 30 for d in j["deadlines"]["items"])
    assert len(j["new_matches"]["items"]) <= 3


def test_island_empty_states_never_invent_numbers(client):
    j = status(client, {}, []).get_json()
    assert j["has_profile"] is False and j["new_matches"] is None                    # no profile: an invitation, not a number
    assert j["deadlines"] == {"count": 0, "items": [], "window": 30} and j["saved"] == {"total": 0, "closed": [], "closed_count": 0}
    assert status(client, PROFILE, ["x"]).status_code == 400
    assert status(client, PROFILE, list(range(60))).status_code == 400


def test_island_reports_a_closed_saved_scholarship(app, client):
    from app.db import execute
    from app.utils import iso_utc
    from datetime import timedelta
    from app.utils import utcnow
    oid = _future_opp_id(app)
    with app.test_request_context("/"):
        execute("UPDATE opportunities SET deadline_utc = ? WHERE id = ?", (iso_utc(utcnow() - timedelta(days=2)), oid))
    j = status(client, PROFILE, [oid]).get_json()
    assert j["saved"]["closed_count"] == 1 and j["saved"]["closed"][0]["id"] == oid and j["deadlines"]["count"] == 0


def test_palette_js_has_the_keyboard_contract():
    from pathlib import Path
    js = Path("app/static/js/palette.js").read_text()
    assert "innerHTML" not in js and "eval(" not in js and "document.write" not in js and "location.search" not in js
    for needle in ['"ArrowDown"', '"ArrowUp"', '"Enter"', "showModal", "aria-activedescendant", "e.metaKey", "e.ctrlKey", '"k"']:
        assert needle in js, needle


# ---------------------------------------------------------------- site-wide palette and island (every visitor, every page)

SITE_PAGES = ("/", "/scholarships", "/jobs", "/internships", "/guides", "/deadlines", "/countries", "/cv-builder", "/about", "/faq", "/contact", "/saved",
              "/compare", "/scholarship-matcher", "/scholarship-matcher/discover")


def test_palette_and_island_are_on_every_page_for_a_guest(client):
    for path in SITE_PAGES:
        r = client.get(path)
        assert r.status_code == 200, path
        html = r.get_data(as_text=True)
        assert "data-gx-open" in html and "data-gx-palette" in html and "data-gx-island" in html, path
        assert "css/futuristic.css" in html and "js/palette.js" in html, path
        assert 'id="main"' in html and 'id="sidebar"' in html, path               # the main site sidebar is untouched
        assert "dc-rail" not in html, path


def test_palette_lists_the_six_destinations_and_site_pages(client):
    html = client.get("/").get_data(as_text=True)
    for label in ("Discover Scholarships", "My Profile", "Saved Scholarships", "Compare Scholarships", "Deadline Alerts", "Scholarship Guides",
                  "University Jobs", "Research Internships", "Deadlines by Month", "Countries", "CV Builder", "FAQ", "Ask Scholar AI"):
        assert label in html, label


def test_palette_api_works_without_an_account(client):
    token = client.get("/").get_data(as_text=True).split('data-csrf="')[1].split('"')[0]
    r = client.post("/scholarship-matcher/api/discover/search", json={"q": "scholarship"}, headers={"X-CSRF-Token": token})
    assert r.status_code == 200 and "scholarships" in r.get_json()


# ---------------------------------------------------------------- replacing the old matcher: step 1, every old profile field lives in Discover

OLD_PROFILE_FIELDS = ("age_range", "current_level", "results_awaited", "research_interests", "universities", "other_language", "english_medium",
                      "institution", "graduation_year", "grading_scale", "grade", "achievements", "research_experience", "work_experience", "residence")


def test_discover_profile_has_every_old_profile_field(client):
    html = client.get("/scholarship-matcher/discover/profile").get_data(as_text=True)
    for name in OLD_PROFILE_FIELDS:
        assert f'name="{name}"' in html, name


def test_saving_in_discover_keeps_stored_fields_the_form_does_not_show():
    from pathlib import Path
    js = Path("app/static/js/discover.js").read_text()
    assert "Object.assign({}, profile())" in js and '"results_awaited"' in js and '"age_range"' in js


# ---------------------------------------------------------------- step 2: the eligibility check lives in the Discover detail page

def test_discover_detail_returns_the_engine_eligibility_check(client):
    from app.matcher import engine
    oid = api(client, {"profile": PROFILE}).get_json()["results"][0]["id"]
    j = api(client, {"profile": PROFILE, "id": oid}).get_json()
    el = j["eligibility"]
    assert el["status"] in ("eligible", "likely_match", "needs_verification", "insufficient_information", "not_eligible")
    assert el["total"] == len(el["checks"]) and all({"label", "result", "detail"} <= set(c) for c in el["checks"])
    with client.application.test_request_context("/"):
        opp = engine.load_scholarships([oid])[0]
        from app.matcher.validators import validate_profile
        want = engine.evaluate(opp, validate_profile(PROFILE)[0])
    assert el["status"] == want["status"] and el["reason"] == want["status_reason"]       # exactly the engine's answer, nothing added


def test_discover_detail_without_a_profile_has_no_eligibility(client):
    oid = api(client, {"profile": PROFILE}).get_json()["results"][0]["id"]
    html = client.get(f"/scholarship-matcher/discover/{oid}", follow_redirects=True).get_data(as_text=True)
    assert "data-fit" in html and "data-fit-elig" in html           # the one listing page: the fit panel exists but stays hidden until a profile is stored
    assert "Quick answer" in html


# ---------------------------------------------------------------- steps 3-4: tracker on the Saved page, delete-my-data, old compare choice carried over

def test_saved_page_has_the_application_tracker(client):
    from pathlib import Path
    html = client.get("/scholarship-matcher/discover/saved").get_data(as_text=True)
    assert "Application tracker" in html and "data-dc-board" in html
    js = Path("app/static/js/discover.js").read_text()
    for status in ("Not started", "Preparing", "Submitted", "Under review", "Accepted", "Rejected"):
        assert f'"{status}"' in js                                       # the same six statuses the old tracker used
    assert '"cs_apps"' in js


def test_profile_page_can_delete_all_device_data(client):
    html = client.get("/scholarship-matcher/discover/profile").get_data(as_text=True)
    assert "data-dc-delete-all" in html
    from pathlib import Path
    js = Path("app/static/js/discover.js").read_text()
    for key in ("cs_profile", "cs_saved", "cs_recent", "cs_compare", "cs_reminders", "cs_apps", "cs_ai_chats"):
        assert f'"{key}"' in js


def test_old_session_compare_choice_is_carried_over():
    from pathlib import Path
    js = Path("app/static/js/discover.js").read_text()
    assert 'sessionStorage.getItem("cs_compare")' in js


# ---------------------------------------------------------------- the old matcher is gone; its URLs only redirect

MOVED = {"/scholarship-matcher/profile": "/scholarship-matcher/discover/profile", "/scholarship-matcher/results": "/scholarship-matcher/discover",
         "/scholarship-matcher/dashboard": "/scholarship-matcher/discover", "/scholarship-matcher/compare": "/scholarship-matcher/discover/compare"}


def test_old_matcher_urls_redirect_permanently(client):
    for old, new in MOVED.items():
        r = client.get(old)
        assert r.status_code == 301 and r.headers["Location"].endswith(new), old
    oid = api(client, {"profile": PROFILE}).get_json()["results"][0]["id"]
    r = client.get(f"/scholarship-matcher/scholarship/{oid}")
    assert r.status_code == 301 and r.headers["Location"].startswith("/scholarships/")      # straight to the one listing page


def test_no_redirect_loops_and_exactly_one_hop(client):
    oid = api(client, {"profile": PROFILE}).get_json()["results"][0]["id"]
    from app.db import query
    with client.application.app_context():
        slug = query("SELECT slug FROM opportunities WHERE id = ?", (oid,), one=True)["slug"]
    targets = dict(MOVED, **{f"/scholarship-matcher/scholarship/{oid}": f"/scholarships/{slug}"})
    for old, new in targets.items():
        r = client.get(old, follow_redirects=True)
        assert r.status_code == 200 and len(r.history) == 1 and r.request.path == new, old
    for target in set(targets.values()) | {"/scholarship-matcher", "/scholarship-matcher/discover/saved", "/scholarship-matcher/discover/alerts", "/scholarship-matcher/assistant"}:
        r = client.get(target)
        assert r.status_code == 200, target                                       # the targets themselves never redirect


def test_guest_and_returning_visitors_get_the_same_answer(client, app):
    other = app.test_client()
    other.set_cookie("cs_returning", "1")
    for old in MOVED:
        a, b = client.get(old), other.get(old)
        assert (a.status_code, a.headers["Location"]) == (b.status_code, b.headers["Location"])


def test_old_matcher_files_and_endpoints_are_gone(client):
    from pathlib import Path
    for gone in ("app/static/js/matcher.js", "app/static/css/matcher.css", "app/templates/matcher/profile.html", "app/templates/matcher/results.html",
                 "app/templates/matcher/dashboard.html", "app/templates/matcher/compare.html", "app/templates/matcher/detail.html"):
        assert not Path(gone).exists(), gone
    rules = {r.rule for r in client.application.url_map.iter_rules()}
    assert "/scholarship-matcher/api/match" not in rules and "/scholarship-matcher/api/stats" not in rules


def test_scholar_ai_still_works_after_the_replacement(client):
    assert client.get("/scholarship-matcher/assistant").status_code == 200
    assert client.get("/scholarship-matcher/api/scholarship/1").status_code in (200, 404)
    assert client.get("/scholarship-matcher/api/ai/status").status_code == 200


def test_robots_still_close_the_old_urls_and_sitemap_keeps_the_landing_page(client):
    robots = client.get("/robots.txt").get_data(as_text=True)
    for old in MOVED:
        assert f"Disallow: {old}" in robots
    assert "/scholarship-matcher</loc>" in client.get("/sitemap.xml").get_data(as_text=True)
