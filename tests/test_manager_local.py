"""Scholar Manager in local mode (the default): no accounts, the workspace lives in the browser, the server keeps nothing personal."""
import io
import json
import os
import sqlite3

import pytest

from app import create_app

PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    monkeypatch.setenv("MANAGER_STORAGE_DIR", str(tmp_path / "files"))
    monkeypatch.delenv("MANAGER_MODE", raising=False)
    return create_app({"TESTING": True})


class Browser:
    """What the page script does: keeps the workspace rows (like IndexedDB) and sends them with every call."""

    def __init__(self, app):
        self.c = app.test_client()
        real = self.c.open
        self.c.open = lambda *a, **kw: real(*a, **{"base_url": "https://localhost", **kw})
        with self.c.session_transaction() as s:
            s["_csrf"] = "tok"
        self.ws = {}
        self.blobs = {}

    def raw(self, env, file=None):
        h = {"X-CSRF-Token": "tok"}
        if file:
            return self.c.post("/scholar-manager/api/local", data={"envelope": json.dumps(env), "file": (io.BytesIO(file[1]), file[0])}, headers=h, content_type="multipart/form-data")
        return self.c.post("/scholar-manager/api/local", json=env, headers=h)

    def call(self, method, path, body=None, file=None):
        r = self.raw({"method": method, "path": path, "body": body, "ws": self.ws}, file)
        assert r.status_code == 200, r.status_code
        j = r.get_json()
        if j["status"] < 400:
            self.ws.update(j["changed"])
        return j["status"], j["data"]


@pytest.fixture()
def b(app):
    return Browser(app)


def site_rows(app):
    d = sqlite3.connect(app.config["DATABASE"])
    return {t: d.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("users", "mgr_profiles", "mgr_opportunities", "mgr_documents", "mgr_document_versions", "mgr_requirements", "mgr_reminders", "mgr_tasks", "mgr_activity")}


def test_pages_open_without_login_and_account_pages_are_gone(app):
    c = app.test_client()
    for p in ("/scholar-manager", "/scholar-manager/opportunities", "/scholar-manager/eligibility", "/scholar-manager/documents", "/scholar-manager/checklist",
              "/scholar-manager/reminders", "/scholar-manager/timeline", "/scholar-manager/assistant", "/scholar-manager/settings"):
        r = c.get(p)
        assert r.status_code == 200, p
        html = r.get_data(as_text=True)
        assert 'data-sm-mode="local"' in html and "Log out" not in html and "/account/" not in html, p
    for p in ("/account/signup", "/account/login", "/account/forgot", "/account/reset/x", "/account/verify/x"):
        assert c.get(p).status_code == 404, p
    assert c.post("/account/logout").status_code in (400, 403, 404, 405)


def test_direct_api_routes_are_closed_so_nothing_can_touch_the_site_database(app):
    c = app.test_client()
    with c.session_transaction() as s:
        s["_csrf"] = "tok"
    for path in ("overview", "opportunities", "profile", "documents", "account/export"):
        assert c.get("/scholar-manager/api/" + path).status_code == 404
    r = c.post("/scholar-manager/api/opportunities", json={"title": "x"}, headers={"X-CSRF-Token": "tok"}, base_url="https://localhost")
    assert r.status_code == 404
    assert site_rows(app)["mgr_opportunities"] == 0


def test_full_workflow_and_the_server_stores_nothing(app, b, tmp_path):
    assert b.call("GET", "overview")[0] == 200
    st, d = b.call("PUT", "profile", {"profile": {"nationality": "PK", "residence": "PK", "completed": "bachelors", "desired_degree": "masters", "grading_scale": "cgpa4",
                                                   "grade": 3.4, "age_range": "25-34", "subjects": ["Computer Science"], "ielts_status": "have", "ielts_score": 6.5}})
    assert st == 200
    st, d = b.call("POST", "opportunities", {"title": "Test Masters", "organization": "Org", "category": "scholarship", "country_code": "DE", "deadline_date": "2027-02-15",
                                              "required_documents": ["cv", "passport"]})
    assert st == 201
    oid = d["id"]
    for q in ({"kind": "education_level", "value": {"min": "bachelors"}}, {"kind": "min_grade", "value": {"scale": "cgpa4", "min": 3.0}},
              {"kind": "language", "value": {"test": "ielts", "min": 7.5}}):
        assert b.call("POST", f"opportunities/{oid}/requirements", q)[0] == 201
    assert b.call("POST", f"opportunities/{oid}/requirements-complete", {"complete": True})[0] == 200
    st, d = b.call("GET", "eligibility")
    assert st == 200 and "not_eligible" in json.dumps(d)           # IELTS 6.5 is below the 7.5 asked
    st, d = b.call("POST", "documents", {"title": "My CV", "category": "cv"}, file=("cv.pdf", PDF))
    assert st == 201 and d["documents"][0]["title"] == "My CV"
    assert len(b.ws["mgr_document_versions"]) == 1
    assert b.call("POST", "reminders", {"title": "Ask for a letter", "kind": "follow_up", "remind_at": "2027-01-05", "priority": "high", "opportunity_id": oid})[0] in (200, 201)
    assert b.call("GET", "tasks")[0] == 200 and b.call("GET", "activity")[0] == 200
    st, d = b.call("GET", "assistant/insights")
    assert st == 200
    # the whole thing, and the server holds nothing: no rows, no files, no users
    assert set(site_rows(app).values()) == {0}
    assert not os.path.exists(tmp_path / "files") or not any((tmp_path / "files").rglob("*"))
    # the data really is in the browser's copy
    assert b.ws["mgr_opportunities"][0]["title"] == "Test Masters" and b.ws["mgr_documents"][0]["title"] == "My CV"


def test_data_survives_a_new_server_process_and_a_second_browser_sees_nothing(app, tmp_path, monkeypatch, b):
    b.call("POST", "opportunities", {"title": "Mine", "organization": "O", "category": "scholarship", "country_code": "DE", "deadline_date": "2027-02-15"})
    app2 = create_app({"TESTING": True})                           # "restart" the server: the browser still has its rows
    b2 = Browser(app2)
    b2.ws = json.loads(json.dumps(b.ws))
    st, d = b2.call("GET", "opportunities")
    assert st == 200 and [o["title"] for o in d["opportunities"]] == ["Mine"]
    other = Browser(app2)                                           # a different browser: its own empty workspace
    st, d = other.call("GET", "opportunities")
    assert st == 200 and d["opportunities"] == []


def test_upload_rules_still_apply_and_nothing_is_written_to_disk(app, b, tmp_path):
    assert b.call("POST", "documents", {"title": "x", "category": "cv"}, file=("evil.pdf", b"MZ not a pdf"))[0] == 400
    assert b.call("POST", "documents", {"title": "x", "category": "cv"}, file=("cv.png", PDF))[0] == 400            # name does not match content
    assert b.call("POST", "documents", {"title": "x", "category": "cv"}, file=("big.pdf", b"%PDF-" + b"0" * (5 * 1024 * 1024 + 10)))[0] == 400
    assert b.call("POST", "documents", {"title": "ok", "category": "cv"}, file=("ok.pdf", PDF))[0] == 201
    st, d = b.call("POST", f"documents/{b.ws['mgr_documents'][0]['id']}/versions", file=("v2.pdf", PDF + b"\n% second version"))
    assert st in (200, 201) and len(b.ws["mgr_document_versions"]) == 2
    assert not os.path.exists(tmp_path / "files") or not any((tmp_path / "files").rglob("*"))
    did = b.ws["mgr_documents"][0]["id"]
    assert b.call("DELETE", f"documents/{did}?confirm=yes")[0] == 200
    assert b.ws["mgr_document_versions"] == [] and b.ws["mgr_documents"] == []         # versions go with the document, so the page can drop the stored files


def test_untrusted_workspace_cannot_break_out(app, b):
    assert b.raw({"method": "GET", "path": "../../admin", "ws": {}}).get_json()["status"] == 400
    assert b.raw({"method": "GET", "path": "/etc/passwd", "ws": {}}).get_json()["status"] == 400
    assert b.raw({"method": "GET", "path": "account/export", "ws": {}}).get_json()["status"] == 404
    assert b.raw({"method": "GET", "path": "documents/1/file", "ws": {}}).get_json()["status"] == 404
    assert b.raw({"method": "GET", "path": "local", "ws": {}}).get_json()["status"] in (404, 405)
    assert b.raw({"method": "GET", "path": "overview", "ws": {"mgr_opportunities": [{"id": 1, "title": {"x": 1}}]}}).get_json()["status"] == 400
    assert b.raw({"method": "GET", "path": "overview", "ws": "nope"}).get_json()["status"] == 400
    # SQL in a column name or value is just data
    st = b.raw({"method": "GET", "path": "overview", "ws": {"mgr_opportunities": [{"id": 1, "title": "x'); DROP TABLE users;--", "evil_col": 1}]}}).get_json()["status"]
    assert st in (200, 400)
    # a row cannot claim another user's id: everything is forced to the one local workspace
    b.call("POST", "opportunities", {"title": "A", "organization": "O", "category": "scholarship", "country_code": "DE", "deadline_date": "2027-02-15"})
    rows = json.loads(json.dumps(b.ws))
    rows["mgr_opportunities"][0]["user_id"] = 999
    r = b.raw({"method": "GET", "path": "opportunities", "ws": rows}).get_json()
    assert r["status"] == 200 and len(r["data"]["opportunities"]) == 1
    assert b.raw({"method": "GET", "path": "overview"}).status_code == 200      # missing ws is an empty workspace, not an error


def test_requires_csrf_and_is_not_cached(app):
    c = app.test_client()
    r = c.post("/scholar-manager/api/local", json={"method": "GET", "path": "overview", "ws": {}}, base_url="https://localhost")
    assert r.status_code in (400, 403)
    b2 = Browser(app)
    r = b2.raw({"method": "GET", "path": "overview", "ws": {}})
    assert "no-store" in r.headers.get("Cache-Control", "")


def test_public_listing_import_still_works_without_a_server_copy(app, b):
    assert "added" in app.test_cli_runner().invoke(args=["seed"]).output
    st, d = b.call("GET", "listings/search?q=Scholarship")
    assert st == 200 and d["results"]
    lid, title = d["results"][0]["id"], d["results"][0]["title"]
    st, d = b.call("POST", "opportunities/import", {"listing_id": lid})
    assert st in (200, 201) and d["opportunity"]["title"] == title
    assert b.ws["mgr_opportunities"][0]["source_opportunity_id"] == lid
    assert b.call("POST", "opportunities/import", {"listing_id": lid})[0] == 200        # same listing is not imported twice
    assert b.call("POST", "opportunities/import", {"listing_id": 99999999})[0] == 400
    assert site_rows(app)["mgr_opportunities"] == 0


def test_accounts_mode_still_exists_for_later(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "a.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    monkeypatch.setenv("MANAGER_MODE", "accounts")
    a = create_app({"TESTING": True})
    c = a.test_client()
    assert c.get("/account/login").status_code == 200
    assert c.get("/scholar-manager").status_code == 302
    assert c.post("/scholar-manager/api/local", json={}, base_url="https://localhost").status_code in (400, 403, 404)
