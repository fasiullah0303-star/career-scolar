"""Bing verification tag, IndexNow (off by default, public pages only, no duplicates) and the AI visibility counters."""
import re

import pytest

from app import indexnow as IN
from app import visibility as VIS
from app.db import execute, query
from tests.test_app import app, client, csrf_from, login  # noqa: F401  (shared fixtures)
from tests.test_structured_data_and_quality import clone

GATES = "gates-cambridge-scholarship-2027-28"


@pytest.fixture()
def on(app, monkeypatch):
    """IndexNow switched on with the network call replaced; returns the list of payloads that would have been posted."""
    monkeypatch.setenv("INDEXNOW_ENABLED", "1")
    app.config.update(SITE_URL="https://scholarcareer.com", INDEXNOW_SYNC=True)
    sent = []
    monkeypatch.setattr(IN, "_post", lambda payload: (sent.append(payload), 200)[1])
    return sent


# ---------------------------------------------------------------- Bing

def test_bing_meta_tag_appears_only_when_a_code_is_saved(app, client):
    assert "msvalidate.01" not in client.get("/").get_data(as_text=True)
    with app.app_context():
        execute("INSERT INTO settings (key, value) VALUES ('bing_verification_token', 'ABC123-def_456') ON CONFLICT(key) DO UPDATE SET value = excluded.value")
    assert '<meta name="msvalidate.01" content="ABC123-def_456">' in client.get("/").get_data(as_text=True)


def test_bing_code_is_validated_in_the_admin(client):
    login(client)
    token = csrf_from(client.get("/admin/settings").get_data(as_text=True))
    form = {"_csrf": token, "site_name": "Scholar Career", "bing_verification_token": '"><script>alert(1)</script>'}
    page = client.post("/admin/settings", data=form).get_data(as_text=True)
    assert "Paste only the content value" in page


# ---------------------------------------------------------------- IndexNow

def test_indexnow_is_off_by_default_and_the_key_file_is_hidden(app, client):
    with app.app_context():
        assert IN.enabled() is False
        assert IN.submit(["/guides/anything"])["sent"] == 0
        key = IN.key()
    assert client.get(f"/{key}.txt").status_code == 404


def test_indexnow_stays_off_for_a_local_or_http_site_even_when_switched_on(app, monkeypatch):
    monkeypatch.setenv("INDEXNOW_ENABLED", "1")
    with app.app_context():
        app.config["SITE_URL"] = "http://localhost:5000"
        assert IN.enabled() is False
        app.config["SITE_URL"] = "http://scholarcareer.com"
        assert IN.enabled() is False


def test_key_file_serves_the_key_only_when_on(app, client, on):
    with app.app_context():
        key = IN.key()
        assert re.fullmatch(r"[0-9a-f]{32}", key) and IN.key_url() == f"https://scholarcareer.com/{key}.txt"
    r = client.get(f"/{key}.txt")
    assert r.status_code == 200 and r.get_data(as_text=True) == key and r.mimetype == "text/plain"
    assert client.get("/wrong-key.txt").status_code == 404
    assert client.get("/robots.txt").status_code == 200 and client.get("/llms.txt").status_code == 200   # the other .txt files are untouched


def test_key_can_be_set_by_the_host_but_only_if_valid(app, monkeypatch):
    monkeypatch.setenv("INDEXNOW_KEY", "owner-chosen-key-123")
    with app.app_context():
        assert IN.key() == "owner-chosen-key-123"
    monkeypatch.setenv("INDEXNOW_KEY", "bad key!")
    with app.app_context():
        assert re.fullmatch(r"[0-9a-f]{32}", IN.key())


def test_a_public_listing_is_sent_once_per_state_and_again_after_a_real_edit(app, client, on):
    login(client)
    with app.app_context():
        opp = query("SELECT id, slug FROM opportunities WHERE slug = ?", (GATES,), one=True)
        IN.after_listing_saved(opp["id"])
    assert len(on) == 1 and on[0]["urlList"] == [f"https://scholarcareer.com/scholarships/{GATES}"]
    assert on[0]["host"] == "scholarcareer.com" and on[0]["key"] == on[0]["keyLocation"].rsplit("/", 1)[1][:-4]
    with app.app_context():
        IN.after_listing_saved(opp["id"])                       # same state: nothing is sent again
    assert len(on) == 1
    token = csrf_from(client.get(f"/admin/opportunities/{opp['id']}").get_data(as_text=True))
    from tests.test_admin_lifecycle import FORM
    form = {"_csrf": token, **FORM, "title": "Gates Cambridge Scholarship 2027–28", "summary": "An edited summary that is long enough to pass."}
    # a verification record is not a content change
    client.post(f"/admin/opportunities/{opp['id']}/verify", data={"_csrf": token, "confirm": "1", "outcome": "verified"})
    assert len(on) == 1


def test_a_listing_that_is_not_public_is_never_sent(app, on):
    clone(app, "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY id LIMIT 1",
          slug="pending-one", dedupe_key="pending-one", title="Pending One", status="pending", source_type="manual")
    with app.app_context():
        row = query("SELECT id FROM opportunities WHERE slug = 'pending-one'", one=True)
        IN.after_listing_saved(row["id"])
        assert IN.submit(["/scholarships/pending-one", "/admin/opportunities", "/api/search", "/saved"])["sent"] == 0
    assert on == []


def test_unpublishing_a_sent_page_notifies_once_and_a_deleted_page_too(app, client, on):
    login(client)
    with app.app_context():
        opp = query("SELECT id FROM opportunities WHERE slug = ?", (GATES,), one=True)
        IN.after_listing_saved(opp["id"])
    assert len(on) == 1
    token = csrf_from(client.get(f"/admin/opportunities/{opp['id']}").get_data(as_text=True))
    client.post(f"/admin/opportunities/{opp['id']}/status", data={"_csrf": token, "status": "rejected"})
    assert len(on) == 2 and on[1]["urlList"] == [f"https://scholarcareer.com/scholarships/{GATES}"]
    client.post(f"/admin/opportunities/{opp['id']}/delete", data={"_csrf": token, "confirm": "delete"})
    assert len(on) == 3


def test_failures_are_logged_and_not_marked_sent_and_network_errors_are_retried(app, monkeypatch, caplog):
    monkeypatch.setenv("INDEXNOW_ENABLED", "1")
    app.config.update(SITE_URL="https://scholarcareer.com", INDEXNOW_SYNC=True)
    calls = []
    answers = iter([0, 500, 202])
    monkeypatch.setattr(IN, "_post", lambda payload: (calls.append(1), next(answers))[1])
    with app.app_context():
        result = IN.submit([f"/scholarships/{GATES}"])
        assert result["sent"] == 1 and len(calls) == 3                   # two failures, then accepted
        assert query("SELECT http_status FROM indexnow_sent", one=True)["http_status"] == 202
    monkeypatch.setattr(IN, "_post", lambda payload: 403)
    with app.app_context():
        execute("DELETE FROM indexnow_sent")
        with caplog.at_level("ERROR"):
            result = IN.submit([f"/scholarships/{GATES}"])
        assert result["sent"] == 0 and query("SELECT COUNT(*) n FROM indexnow_sent", one=True)["n"] == 0
    assert "were not accepted (HTTP 403)" in caplog.text


def test_hourly_cap_limits_how_many_addresses_are_sent(app, monkeypatch, on):
    monkeypatch.setattr(IN, "MAX_PER_HOUR", 2)
    with app.app_context():
        paths = [f"/scholarships/{r['slug']}" for r in query("SELECT slug FROM opportunities WHERE kind = 'scholarship' AND status = 'published' LIMIT 6")]
        assert IN.submit(paths)["sent"] == 2


def test_pending_urls_lists_only_what_changed_and_the_catch_up_command_sends_it(app, on):
    with app.app_context():
        first = IN.pending_urls()
        assert f"/scholarships/{GATES}" in first and all(p.startswith(("/scholarships/", "/jobs/", "/guides/")) for p in first)
        assert IN.submit(first)["sent"] == len(first)
        assert IN.pending_urls() == []


def test_the_sitemap_and_indexnow_agree_on_which_listings_are_public(app, client):
    sm = client.get("/sitemap.xml").get_data(as_text=True)
    with app.app_context():
        for r in query("SELECT kind, slug, status, deadline_utc, recurring, source_type, verification_status FROM opportunities"):
            path = f"/{'scholarships' if r['kind'] == 'scholarship' else 'jobs'}/{r['slug']}"
            assert IN.listing_public(r) == (f"{path}</loc>" in sm), path


# ---------------------------------------------------------------- AI visibility counters

def test_a_named_ai_crawler_is_counted_by_name_and_path_only(app, client):
    client.get(f"/scholarships/{GATES}", headers={"User-Agent": "Mozilla/5.0 (compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot)"})
    client.get("/no-such-page-xyz", headers={"User-Agent": "PerplexityBot/1.0"})
    client.get("/no-such-page-abc", headers={"User-Agent": "PerplexityBot/1.0"})
    with app.app_context():
        rows = {(r["kind"], r["source"], r["path"]): r["hits"] for r in query("SELECT * FROM ai_visits")}
        cols = {c["name"] for c in query("PRAGMA table_info(ai_visits)")}
    assert rows[("crawler", "oai-searchbot", f"/scholarships/{GATES}")] == 1
    assert rows[("crawler_error", "perplexitybot", "(no such page)")] == 2          # made-up addresses collapse into one row
    assert cols == {"day", "kind", "source", "path", "hits"}


def test_a_visit_from_an_assistant_is_counted_by_referrer_or_utm(app, client):
    client.get(f"/scholarships/{GATES}", headers={"Referer": "https://chatgpt.com/"})
    client.get("/?utm_source=perplexity.ai")
    client.get("/", headers={"Referer": "https://www.google.com/"})
    client.get(f"/scholarships/{GATES}")
    with app.app_context():
        rows = {(r["source"], r["path"]): r["hits"] for r in query("SELECT * FROM ai_visits WHERE kind = 'referral'")}
    assert rows == {("chatgpt", f"/scholarships/{GATES}"): 1, ("perplexity", "/"): 1}


def test_assistant_detection():
    assert VIS.assistant_for("https://gemini.google.com/app", "") == "gemini"
    assert VIS.assistant_for("https://copilot.microsoft.com/", "") == "copilot"
    assert VIS.assistant_for("", "chatgpt.com") == "chatgpt"
    assert VIS.assistant_for("not a url", "") == "" and VIS.assistant_for("https://example.com/", "newsletter") == ""


def test_the_table_cannot_grow_without_bound_in_a_day(app, monkeypatch):
    monkeypatch.setattr(VIS, "MAX_NEW_ROWS_PER_DAY", 3)
    with app.app_context():
        for i in range(10):
            VIS.record("referral", "chatgpt", f"/p{i}")
        assert query("SELECT COUNT(*) n FROM ai_visits", one=True)["n"] == 3
        VIS.record("referral", "chatgpt", "/p0")                                   # an existing row still counts up
        assert query("SELECT hits FROM ai_visits WHERE path = '/p0'", one=True)["hits"] == 2


def test_admin_report_and_csv_show_only_recorded_counts(app, client):
    client.get(f"/scholarships/{GATES}", headers={"User-Agent": "ClaudeBot/1.0", "Referer": "https://claude.ai/"})
    login(client)
    page = client.get("/admin/ai-visibility?days=30").get_data(as_text=True)
    assert "claudebot" in page and "What this cannot tell you" in page and "IndexNow" in page
    csv_text = client.get("/admin/ai-visibility?format=csv").get_data(as_text=True)
    assert csv_text.splitlines()[0] == "since,kind,source,path,hits" and "claudebot" in csv_text


def test_ai_visibility_report_needs_a_login(client):
    assert client.get("/admin/ai-visibility").status_code == 302
