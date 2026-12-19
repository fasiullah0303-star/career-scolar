"""Scholar Manager backend: accounts, ownership isolation, opportunities, requirements, eligibility, documents, checklist, readiness, reminders,
timeline, import, assistant, account export and deletion."""
import io
import json
import os

import pytest

from app import create_app
from app.db import connect

PDF = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"
PROFILE = {"nationality": "PK", "completed": "bachelors", "desired_degree": "masters", "grading_scale": "cgpa4", "grade": 3.4, "subjects": ["computer science"],
           "age_range": "18-24", "ielts_status": "have", "ielts_score": 6.5, "residence": "PK"}
API = "/scholar-manager/api"


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    monkeypatch.setenv("MANAGER_STORAGE_DIR", str(tmp_path / "files"))
    monkeypatch.setenv("MANAGER_MODE", "accounts")   # these tests cover the account-based mode, which stays in the code for later
    app = create_app({"TESTING": True})
    return app


class Client:
    """A browser: its own cookie jar, and the CSRF token the pages would carry."""

    def __init__(self, app):
        self.c = app.test_client()
        real_open = self.c.open
        self.c.open = lambda *a, **kw: real_open(*a, **{"base_url": "https://localhost", **kw})   # Secure cookies are only sent over https
        self.seed()

    def seed(self):
        """The page a browser loads after logging in carries a fresh token; the tests set it directly."""
        with self.c.session_transaction() as s:
            s["_csrf"] = "tok"

    def h(self):
        return {"X-CSRF-Token": "tok"}

    def get(self, path, **kw):
        return self.c.get(path, **kw)

    def post(self, path, data=None, **kw):
        if isinstance(data, dict) and "data" not in kw and not kw.get("content_type"):
            return self.c.post(path, json=data, headers=self.h(), **kw)
        return self.c.post(path, data=data, headers=self.h(), **kw)

    def patch(self, path, data=None):
        return self.c.patch(path, json=data or {}, headers=self.h())

    def put(self, path, data=None):
        return self.c.put(path, json=data or {}, headers=self.h())

    def delete(self, path, data=None):
        return self.c.delete(path, json=data, headers=self.h())

    def signup(self, email="a@example.org", password="correct horse battery"):
        r = self.c.post("/account/signup", data={"email": email, "password": password, "password2": password, "terms": "1", "name": "Test"},
                        headers=self.h(), follow_redirects=False)
        self.seed()
        return r

    def login(self, email="a@example.org", password="correct horse battery"):
        r = self.c.post("/account/login", data={"email": email, "password": password}, headers=self.h())
        self.seed()
        return r

    def logout(self):
        self.c.post("/account/logout", headers=self.h())
        self.seed()

    def upload(self, path="/scholar-manager/api/documents", content=PDF, name="cv.pdf", **fields):
        data = {"file": (io.BytesIO(content), name), "title": "My CV", "category": "cv"}
        data.update(fields)
        return self.c.post(path, data=data, headers=self.h(), content_type="multipart/form-data")


@pytest.fixture()
def alice(app):
    c = Client(app)
    assert c.signup().status_code == 302
    return c


@pytest.fixture()
def bob(app):
    c = Client(app)
    assert c.signup("b@example.org").status_code == 302
    return c


def make_opp(c, **kw):
    body = {"title": "DAAD Scholarship", "organization": "DAAD", "category": "scholarship", "country_code": "DE", "application_url": "https://daad.de/apply",
            "deadline_date": "2099-01-31"}
    body.update(kw)
    r = c.post(f"{API}/opportunities", body)
    assert r.status_code == 201, r.get_data(as_text=True)
    return r.get_json()["id"]


def add_req(c, oid, kind, value, **kw):
    r = c.post(f"{API}/opportunities/{oid}/requirements", {"kind": kind, "value": value, **kw})
    assert r.status_code == 201, r.get_data(as_text=True)
    return r.get_json()


# ---------------------------------------------------------------- migration

def test_migration_is_additive_and_keeps_existing_data(tmp_path, monkeypatch):
    import shutil

    from app import db as DB
    old_dir = tmp_path / "old_migrations"
    old_dir.mkdir()
    for f in DB.MIGRATIONS_DIR.glob("*.sql"):
        if f.stem < "019_scholar_manager":
            shutil.copy(f, old_dir / f.name)
    real_dir = DB.MIGRATIONS_DIR
    conn = connect(str(tmp_path / "m.db"))
    monkeypatch.setattr(DB, "MIGRATIONS_DIR", old_dir)
    DB.migrate(conn)                                                      # the database as it was before Scholar Manager
    conn.execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES ('x@y.z', 'h', 'now')")
    conn.execute("INSERT INTO subscribers (email, created_at) VALUES ('s@y.z', 'now')") if False else None
    conn.commit()
    tables = ("admin_users", "opportunities", "subscribers", "deadline_reminders", "settings", "ai_usage_log")
    before = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}
    monkeypatch.setattr(DB, "MIGRATIONS_DIR", real_dir)
    assert DB.migrate(conn) == ["019_scholar_manager", "020_manager_ux", "021_funding_fields"]
    assert before == {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}      # nothing existing was touched
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    assert {"users", "mgr_opportunities", "mgr_requirements", "mgr_documents", "mgr_tasks", "mgr_reminders", "mgr_activity"} <= names
    assert DB.migrate(conn) == []                                         # running again changes nothing
    conn.close()


def test_database_refuses_a_child_row_owned_by_someone_else(app, alice, bob):
    oid = make_opp(alice)
    conn = connect(app.config["DATABASE"])
    bob_id = conn.execute("SELECT id FROM users WHERE email = 'b@example.org'").fetchone()[0]
    with pytest.raises(Exception):
        conn.execute("INSERT INTO mgr_tasks (opportunity_id, user_id, title, created_at, updated_at) VALUES (?, ?, 'x', 'n', 'n')", (oid, bob_id))
    conn.close()


# ---------------------------------------------------------------- accounts

def test_signup_login_logout_and_persistence(app, alice):
    oid = make_opp(alice)
    assert alice.get(f"{API}/overview").status_code == 200
    alice.logout()
    assert alice.get(f"{API}/overview").status_code == 401
    assert alice.login().status_code == 302
    assert [o["id"] for o in alice.get(f"{API}/opportunities").get_json()["opportunities"]] == [oid]   # data survives logout and login


def test_wrong_password_and_generic_message(app, alice):
    c = Client(app)
    r = c.login(password="wrong password here")
    assert r.status_code == 200 and "match an account" in r.get_data(as_text=True)
    assert "match an account" in c.login("nobody@example.org").get_data(as_text=True)    # same message for an unknown address


def test_login_is_rate_limited(app, alice):
    c = Client(app)
    for _ in range(8):
        c.login(password="wrong password here")
    r = c.login()                                   # even the right password is refused while limited
    assert "Too many attempts" in r.get_data(as_text=True)


def test_weak_password_and_duplicate_email(app, alice):
    c = Client(app)
    assert "at least 10" in c.signup("c@example.org", "short").get_data(as_text=True)
    assert "already has an account" in c.signup("a@example.org").get_data(as_text=True)


def test_login_redirect_cannot_leave_the_manager(app, alice):
    alice.logout()
    r = alice.c.post("/account/login?next=//evil.example", data={"email": "a@example.org", "password": "correct horse battery"}, headers=alice.h())
    assert r.headers["Location"].endswith("/scholar-manager")


def test_api_needs_login_and_csrf(app, alice):
    anon = Client(app)
    assert anon.get(f"{API}/overview").status_code == 401
    oid = make_opp(alice)
    no_token = alice.c.patch(f"{API}/opportunities/{oid}", json={"title": "x"})
    assert no_token.status_code == 400
    assert alice.c.delete(f"{API}/opportunities/{oid}?confirm=yes").status_code == 400   # DELETE needs the token too


def test_student_session_is_not_an_admin_session(app, alice):
    assert alice.get("/admin/").status_code in (301, 302)    # sent to the admin login, not in


# ---------------------------------------------------------------- opportunities

def test_opportunity_crud_filter_sort_and_confirmed_delete(app, alice):
    a = make_opp(alice, title="Alpha Grant", deadline_date="2099-03-01")
    b = make_opp(alice, title="Beta Internship", category="research_internship", deadline_date="2099-02-01")
    c = make_opp(alice, title="Gamma", deadline_date=None)
    rows = alice.get(f"{API}/opportunities?sort=deadline").get_json()["opportunities"]
    assert [r["id"] for r in rows] == [b, a, c]                                   # nearest deadline first, no deadline last
    assert [r["id"] for r in alice.get(f"{API}/opportunities?category=research_internship").get_json()["opportunities"]] == [b]
    assert [r["id"] for r in alice.get(f"{API}/opportunities?q=alpha").get_json()["opportunities"]] == [a]
    assert alice.patch(f"{API}/opportunities/{a}", {"title": "Alpha Grant 2", "notes": "hello"}).get_json()["opportunity"]["title"] == "Alpha Grant 2"
    assert alice.post(f"{API}/opportunities/{a}/status", {"status": "in_progress"}).get_json()["opportunity"]["status"] == "in_progress"
    assert alice.post(f"{API}/opportunities/{a}/status", {"status": "nonsense"}).status_code == 400
    assert alice.delete(f"{API}/opportunities/{a}").status_code == 400            # no confirmation, nothing deleted
    assert alice.delete(f"{API}/opportunities/{a}?confirm=yes").status_code == 200
    assert alice.get(f"{API}/opportunities/{a}").status_code == 404


def test_validation_errors_are_plain_and_urls_are_checked(app, alice):
    r = alice.post(f"{API}/opportunities", {"title": "", "application_url": "javascript:alert(1)", "deadline_date": "31/01/2099"})
    assert r.status_code == 400
    f = r.get_json()["fields"]
    assert {"title", "application_url", "deadline_date"} <= set(f)


# ---------------------------------------------------------------- eligibility

def test_eligibility_green_red_yellow_and_no_invented_requirements(app, alice):
    oid = make_opp(alice)
    assert alice.get(f"{API}/opportunities/{oid}").get_json()["assessment"]["total"] == 0          # nothing is invented
    alice.put(f"{API}/profile", {"profile": PROFILE})
    add_req(alice, oid, "min_grade", {"scale": "cgpa4", "min": 3.0})
    add_req(alice, oid, "min_grade", {"scale": "cgpa4", "min": 3.8})
    add_req(alice, oid, "language", {"test": "toefl", "min": 90})
    a = alice.get(f"{API}/opportunities/{oid}").get_json()["assessment"]
    assert [x["result"] for x in a["results"]] == ["pass", "fail", "unknown"]
    assert a["overall"] == "not_eligible" and a["verified"] == 1 and a["total"] == 3 and "percent" not in json.dumps(a).lower()


def test_confirmed_needs_complete_list_and_data_only_passes(app, alice):
    oid = make_opp(alice)
    alice.put(f"{API}/profile", {"profile": PROFILE})
    add_req(alice, oid, "min_grade", {"scale": "cgpa4", "min": 3.0})
    a = alice.get(f"{API}/opportunities/{oid}").get_json()["assessment"]
    assert a["overall"] == "estimated"                                              # all green, but the list is not marked complete
    d = alice.post(f"{API}/opportunities/{oid}/requirements-complete", {"complete": True}).get_json()
    assert d["assessment"]["overall"] == "confirmed"
    add_req(alice, oid, "other", {}, label="Reference from a professor")
    d = alice.get(f"{API}/opportunities/{oid}").get_json()
    assert d["assessment"]["overall"] == "estimated" and not d["opportunity"]["requirements_complete"]    # adding a requirement reopens the list


def test_self_confirmation_is_labelled_and_never_makes_it_confirmed(app, alice):
    oid = make_opp(alice)
    alice.put(f"{API}/profile", {"profile": PROFILE})
    d = add_req(alice, oid, "other", {}, label="Two years of teaching", self_confirmed=True)
    alice.post(f"{API}/opportunities/{oid}/requirements-complete", {"complete": True})
    a = alice.get(f"{API}/opportunities/{oid}").get_json()["assessment"]
    assert a["results"][0]["basis"] == "self_confirmed" and a["overall"] == "estimated"


def test_assessment_snapshot_is_logged_and_marks_stale(app, alice):
    oid = make_opp(alice)
    alice.put(f"{API}/profile", {"profile": PROFILE})
    add_req(alice, oid, "min_grade", {"scale": "cgpa4", "min": 3.0})
    d = alice.post(f"{API}/opportunities/{oid}/assess").get_json()
    assert d["last_assessment"]["stale"] is False
    alice.put(f"{API}/profile", {"profile": {**PROFILE, "grade": 2.0}})
    assert alice.get(f"{API}/opportunities/{oid}").get_json()["last_assessment"]["stale"] is True
    events = [e["event"] for e in alice.get(f"{API}/activity?opportunity_id={oid}").get_json()["events"]]
    assert "eligibility_checked" in events


# ---------------------------------------------------------------- documents

def test_upload_validation(app, alice):
    assert alice.upload().status_code == 201
    assert alice.upload(content=b"MZ\x90\x00 not a pdf", name="cv.pdf").status_code == 400                # wrong bytes
    assert alice.upload(content=PDF, name="cv.exe").status_code == 400                                    # name does not match the content
    assert alice.upload(content=b"%PDF-" + b"0" * (5 * 1024 * 1024 + 10), name="big.pdf").status_code in (400, 413)
    assert alice.upload(content=b"", name="empty.pdf").status_code == 400
    assert alice.upload(category="nonsense").status_code == 400
    assert len(alice.get(f"{API}/documents").get_json()["documents"]) == 1


def test_files_are_stored_privately_and_served_only_to_the_owner(app, alice, bob, tmp_path):
    doc = alice.upload().get_json()["id"]
    stored = [p for p in (tmp_path / "files").rglob("*") if p.is_file()]
    assert len(stored) == 1 and stored[0].name != "cv.pdf" and len(stored[0].name) == 32          # random key, not the user's file name
    assert stored[0].read_bytes() == PDF
    r = alice.get(f"{API}/documents/{doc}/file")
    assert r.status_code == 200 and r.data == PDF
    assert "attachment" in r.headers["Content-Disposition"] and r.headers["X-Content-Type-Options"] == "nosniff"
    assert "no-store" in r.headers["Cache-Control"]
    assert "inline" in alice.get(f"{API}/documents/{doc}/file?inline=1").headers["Content-Disposition"]
    assert bob.get(f"{API}/documents/{doc}/file").status_code == 404                               # someone else's file does not exist for Bob
    assert Client(app).get(f"{API}/documents/{doc}/file").status_code == 401
    assert Client(app).get("/static/manager_files/" + stored[0].name).status_code == 404            # not reachable as a static file


def test_versions_rename_expiry_and_delete(app, alice, tmp_path):
    doc = alice.upload(expiry_date="2020-01-01").get_json()["id"]
    assert alice.get(f"{API}/documents").get_json()["documents"][0]["expired"] is True
    n = alice.upload(f"{API}/documents/{doc}/versions", content=PDF + b"v2", name="cv2.pdf").get_json()["versions"]
    assert [v["version_no"] for v in n] == [2, 1]
    assert alice.get(f"{API}/documents/{doc}/file?version={n[1]['id']}").data == PDF                # an older version is still available
    assert alice.patch(f"{API}/documents/{doc}", {"title": "Renamed", "expiry_date": "2099-01-01"}).get_json()["documents"][0]["title"] == "Renamed"
    assert alice.delete(f"{API}/documents/{doc}").status_code == 400
    assert alice.delete(f"{API}/documents/{doc}?confirm=yes").status_code == 200
    assert not [p for p in (tmp_path / "files").rglob("*") if p.is_file()]                         # the files are gone too


def test_required_documents_states_and_reuse_across_opportunities(app, alice):
    o1, o2 = make_opp(alice, title="One"), make_opp(alice, title="Two")
    r1 = alice.post(f"{API}/opportunities/{o1}/required-documents", {"category": "cv"}).get_json()["required_documents"][0]
    assert r1["status"] == "missing"
    doc = alice.upload().get_json()["id"]
    r1 = alice.get(f"{API}/opportunities/{o1}").get_json()["required_documents"][0]
    assert r1["status"] == "available" and r1["suggestions"][0]["id"] == doc                          # in the vault, not attached yet
    alice.patch(f"{API}/required-documents/{r1['id']}", {"document_id": doc})
    alice.post(f"{API}/opportunities/{o2}/required-documents", {"category": "cv"})
    r2 = alice.get(f"{API}/opportunities/{o2}").get_json()["required_documents"][0]
    alice.patch(f"{API}/required-documents/{r2['id']}", {"document_id": doc})                       # one document, two opportunities
    assert alice.get(f"{API}/opportunities/{o1}").get_json()["required_documents"][0]["status"] == "uploaded"
    assert alice.get(f"{API}/documents").get_json()["documents"][0]["used_in"] == 2
    alice.upload(f"{API}/documents/{doc}/versions", content=PDF + b"2", name="cv.pdf")
    assert alice.get(f"{API}/opportunities/{o1}").get_json()["required_documents"][0]["status"] == "needs_review"   # a new version needs review
    alice.patch(f"{API}/documents/{doc}", {"expiry_date": "2020-01-01"})
    assert alice.get(f"{API}/opportunities/{o2}").get_json()["required_documents"][0]["status"] == "expired"


# ---------------------------------------------------------------- checklist and readiness

def test_checklist_is_generated_from_real_requirements_and_follows_the_records(app, alice):
    oid = make_opp(alice)
    alice.put(f"{API}/profile", {"profile": PROFILE})
    add_req(alice, oid, "min_grade", {"scale": "cgpa4", "min": 3.0})
    add_req(alice, oid, "language", {"test": "toefl", "min": 90})
    alice.post(f"{API}/opportunities/{oid}/required-documents", {"category": "sop"})
    d = alice.get(f"{API}/opportunities/{oid}").get_json()
    keys = {t["auto_key"] for t in d["tasks"]}
    assert {"eligibility", "form", "review_final", "submit"} <= keys and any(k.startswith("doc:") for k in keys)
    assert sum(1 for k in keys if k.startswith("req:")) == 1                                      # only the requirement that is not yet met
    assert d["progress"]["done"] == 0 and d["progress"]["total"] == len(d["tasks"])
    tasks = {t["auto_key"]: t for t in d["tasks"]}
    assert alice.post(f"{API}/tasks/{tasks['eligibility']['id']}/done", {"done": True}).status_code == 400     # system-owned: not tickable by hand
    assert alice.post(f"{API}/tasks/{tasks['form']['id']}/done", {"done": True}).status_code == 200
    alice.post(f"{API}/opportunities/{oid}/assess")
    d = alice.get(f"{API}/opportunities/{oid}").get_json()
    assert {t["auto_key"]: t["status"] for t in d["tasks"]}["eligibility"] == "done"
    assert d["progress"]["done"] == 2
    assert alice.post(f"{API}/tasks/{tasks['form']['id']}/done", {"done": False}).get_json()["progress"]["done"] == 1      # reopen


def test_custom_tasks_edit_delete_and_due_dates(app, alice):
    oid = make_opp(alice)
    d = alice.post(f"{API}/opportunities/{oid}/tasks", {"title": "Email professor", "due_date": "2020-01-01"}).get_json()
    t = next(t for t in d["tasks"] if t["title"] == "Email professor")
    assert t["overdue"] and not t["auto"]
    assert alice.patch(f"{API}/tasks/{t['id']}", {"title": "Email Prof. Khan", "due_date": "2099-01-01"}).get_json()
    assert alice.delete(f"{API}/tasks/{t['id']}").status_code == 200
    auto = next(t for t in alice.get(f"{API}/opportunities/{oid}").get_json()["tasks"] if t["auto"])
    assert alice.delete(f"{API}/tasks/{auto['id']}").status_code == 400


def test_readiness_explains_itself_and_reaches_ready_to_apply(app, alice):
    oid = make_opp(alice)
    assert alice.get(f"{API}/opportunities/{oid}").get_json()["readiness"]["state"] == "not_started"
    alice.put(f"{API}/profile", {"profile": PROFILE})
    add_req(alice, oid, "min_grade", {"scale": "cgpa4", "min": 3.0})
    alice.post(f"{API}/opportunities/{oid}/required-documents", {"category": "cv"})
    r = alice.get(f"{API}/opportunities/{oid}").get_json()["readiness"]
    assert r["state"] == "requirements_incomplete" and any("not marked as complete" in x["text"] for x in r["reasons"])
    alice.post(f"{API}/opportunities/{oid}/requirements-complete", {"complete": True})
    alice.post(f"{API}/opportunities/{oid}/assess")
    d = alice.get(f"{API}/opportunities/{oid}").get_json()
    t = {t["auto_key"]: t for t in d["tasks"]}
    alice.post(f"{API}/tasks/{t['form']['id']}/done", {"done": True})
    alice.post(f"{API}/tasks/{t['review_final']['id']}/done", {"done": True})
    r = alice.get(f"{API}/opportunities/{oid}").get_json()["readiness"]
    assert r["state"] == "documents_incomplete" and r["blockers"]
    doc = alice.upload().get_json()["id"]
    rd = alice.get(f"{API}/opportunities/{oid}").get_json()["required_documents"][0]
    alice.patch(f"{API}/required-documents/{rd['id']}", {"document_id": doc})
    r = alice.get(f"{API}/opportunities/{oid}").get_json()["readiness"]
    assert r["state"] == "ready_to_apply" and r["ready"], r
    # the application is not submitted by Scholar Manager: the status stays whatever the user set
    assert alice.get(f"{API}/opportunities/{oid}").get_json()["opportunity"]["status"] == "not_started"
    alice.post(f"{API}/opportunities/{oid}/status", {"status": "submitted"})
    d = alice.get(f"{API}/opportunities/{oid}").get_json()
    assert d["readiness"]["state"] == "submitted" and {t["auto_key"]: t["status"] for t in d["tasks"]}["submit"] == "done"


# ---------------------------------------------------------------- reminders, timeline, overview

def test_reminders_crud_and_lists(app, alice):
    oid = make_opp(alice)
    r = alice.post(f"{API}/reminders", {"title": "Ask referee", "remind_at": "2020-01-01", "priority": "high", "kind": "follow_up", "opportunity_id": oid})
    assert r.status_code == 201
    rid = r.get_json()["id"]
    lst = alice.get(f"{API}/reminders?status=pending").get_json()
    assert lst["reminders"][0]["overdue"] and lst["reminders"][0]["opportunity_title"] == "DAAD Scholarship"
    assert alice.patch(f"{API}/reminders/{rid}", {"status": "done"}).status_code == 200
    assert alice.get(f"{API}/reminders?status=done").get_json()["reminders"][0]["id"] == rid
    assert alice.post(f"{API}/reminders", {"title": "x", "remind_at": "not a date"}).status_code == 400
    assert alice.post(f"{API}/reminders", {"title": "x", "remind_at": "2099-01-01", "opportunity_id": 99999}).status_code == 404
    assert alice.delete(f"{API}/reminders/{rid}").status_code == 200


def test_reminder_emails_are_claimed_once_and_only_for_opted_in_verified_users(app, alice, monkeypatch):
    from app.manager import mail, reminders
    alice.post(f"{API}/reminders", {"title": "Due today", "remind_at": "2020-01-01"})
    sent = []
    monkeypatch.setattr(mail, "available", lambda: True)
    monkeypatch.setattr(mail, "send", lambda to, subject, text: sent.append((to, subject, text)))
    with app.app_context():
        assert reminders.send_due(echo=lambda *_: None) == 0                         # not opted in, not verified
    alice.put(f"{API}/preferences", {"email_reminders": True})
    conn = connect(app.config["DATABASE"])
    conn.execute("UPDATE users SET email_verified_at = 'now'")
    conn.commit()
    conn.close()
    with app.app_context():
        assert reminders.send_due(echo=lambda *_: None) == 1
        assert reminders.send_due(echo=lambda *_: None) == 0                         # claimed: never sent twice
    assert len(sent) == 1 and sent[0][0] == "a@example.org" and "Due today" in sent[0][2]


def test_timeline_records_what_happened_in_order(app, alice):
    oid = make_opp(alice)
    alice.post(f"{API}/opportunities/{oid}/status", {"status": "ready_to_apply"})
    alice.post(f"{API}/opportunities/{oid}/status", {"status": "submitted"})
    alice.post(f"{API}/opportunities/{oid}/status", {"status": "interview"})
    alice.post(f"{API}/opportunities/{oid}/status", {"status": "accepted"})
    ev = [e["event"] for e in alice.get(f"{API}/activity?opportunity_id={oid}").get_json()["events"] if e["event"] != "task_completed"]   # (the system also notes the detected "Submit" task)
    assert ev == ["decision", "interview", "submitted", "marked_ready", "opportunity_added"]


def test_overview_numbers_come_from_real_rows(app, alice):
    assert alice.get(f"{API}/overview").get_json()["summary"] == {"total": 0, "ready_to_apply": 0, "in_progress": 0, "pending_tasks": 0, "upcoming_deadlines": 0}
    soon = make_opp(alice, title="Soon", deadline_date=(__import__("datetime").date.today() + __import__("datetime").timedelta(days=5)).isoformat())
    alice.post(f"{API}/opportunities/{soon}/status", {"status": "in_progress"})
    s = alice.get(f"{API}/overview").get_json()["summary"]
    assert s["total"] == 1 and s["in_progress"] == 1 and s["upcoming_deadlines"] == 1 and s["ready_to_apply"] == 0 and s["pending_tasks"] >= 1


# ---------------------------------------------------------------- isolation between users

def test_user_b_cannot_touch_user_a_anything(app, alice, bob):
    oid = make_opp(alice)
    req = add_req(alice, oid, "min_grade", {"scale": "cgpa4", "min": 3.0})["id"]
    doc = alice.upload().get_json()["id"]
    rd = alice.post(f"{API}/opportunities/{oid}/required-documents", {"category": "cv"}).get_json()["required_documents"][0]["id"]
    task = alice.get(f"{API}/opportunities/{oid}").get_json()["tasks"][0]["id"]
    rem = alice.post(f"{API}/reminders", {"title": "x", "remind_at": "2099-01-01"}).get_json()["id"]
    checks = [("get", f"/opportunities/{oid}"), ("patch", f"/opportunities/{oid}"), ("delete", f"/opportunities/{oid}?confirm=yes"), ("post", f"/opportunities/{oid}/status"),
              ("post", f"/opportunities/{oid}/assess"), ("post", f"/opportunities/{oid}/requirements"), ("post", f"/opportunities/{oid}/requirements-complete"),
              ("post", f"/opportunities/{oid}/required-documents"), ("post", f"/opportunities/{oid}/tasks"), ("get", f"/activity?opportunity_id={oid}"),
              ("patch", f"/requirements/{req}"), ("delete", f"/requirements/{req}"), ("get", f"/documents/{doc}/file"), ("get", f"/documents/{doc}/versions"),
              ("patch", f"/documents/{doc}"), ("delete", f"/documents/{doc}?confirm=yes"), ("post", f"/documents/{doc}/versions"),
              ("patch", f"/required-documents/{rd}"), ("delete", f"/required-documents/{rd}"), ("patch", f"/tasks/{task}"), ("post", f"/tasks/{task}/done"),
              ("delete", f"/tasks/{task}"), ("patch", f"/reminders/{rem}"), ("delete", f"/reminders/{rem}")]
    for verb, path in checks:
        r = getattr(bob, verb)(API + path, {"title": "hack", "status": "accepted", "done": True, "category": "cv", "kind": "other", "value": {}}) if verb != "get" else bob.get(API + path)
        assert r.status_code == 404, (verb, path, r.status_code, r.get_data(as_text=True)[:200])
    assert bob.get(f"{API}/opportunities").get_json()["opportunities"] == []
    assert bob.get(f"{API}/documents").get_json()["documents"] == []
    assert bob.get(f"{API}/reminders").get_json()["reminders"] == []
    assert bob.get(f"{API}/overview").get_json()["summary"]["total"] == 0
    # Bob cannot attach Alice's document to his own opportunity, nor put his reminder on her opportunity
    mine = make_opp(bob)
    brd = bob.post(f"{API}/opportunities/{mine}/required-documents", {"category": "cv"}).get_json()["required_documents"][0]["id"]
    assert bob.patch(f"{API}/required-documents/{brd}", {"document_id": doc}).status_code == 404
    assert bob.post(f"{API}/reminders", {"title": "x", "remind_at": "2099-01-01", "opportunity_id": oid}).status_code == 404
    # and nothing of Alice's was changed by any of it
    d = alice.get(f"{API}/opportunities/{oid}").get_json()
    assert d["opportunity"]["title"] == "DAAD Scholarship" and d["opportunity"]["status"] == "not_started" and len(d["requirements"]) == 1
    assert len(alice.get(f"{API}/documents").get_json()["documents"]) == 1


def test_profiles_and_preferences_are_per_user(app, alice, bob):
    alice.put(f"{API}/profile", {"profile": PROFILE})
    assert bob.get(f"{API}/profile").get_json()["profile"]["nationality"] == ""
    alice.put(f"{API}/preferences", {"deadline_lead": 14})
    assert bob.get(f"{API}/preferences").get_json()["preferences"]["deadline_lead"] == 7
    assert alice.put(f"{API}/preferences", {"deadline_lead": 999}).status_code == 400


# ---------------------------------------------------------------- import from the public listings

def test_import_listing_copies_only_what_it_states_and_never_twice(app, alice):
    assert "added" in app.test_cli_runner().invoke(args=["seed"]).output
    hits = alice.get(f"{API}/listings/search?q=Scholarship").get_json()["results"]
    assert hits
    lid = hits[0]["id"]
    r = alice.post(f"{API}/opportunities/import", {"listing_id": lid})
    assert r.status_code == 201
    oid = r.get_json()["id"]
    assert alice.post(f"{API}/opportunities/import", {"listing_id": lid}).get_json()["id"] == oid         # the same listing is not imported twice
    d = alice.get(f"{API}/opportunities/{oid}").get_json()
    assert d["opportunity"]["source_opportunity_id"] == lid
    assert all(x["source"] == "imported" for x in d["requirements"]) and not d["opportunity"]["requirements_complete"]
    assert alice.post(f"{API}/opportunities/import", {"listing_id": 99999999}).status_code == 400
    # manual creation never needs the listings
    assert make_opp(Client(app) if False else alice, title="Manual one")


def test_import_requirements_are_built_only_from_stated_facts():
    from app.manager import importer
    row = {"min_marks": "3.0/4 CGPA", "eligible_countries": ",PK,IN,", "international_eligible": "yes", "country_code": "DE", "language_req": "ielts_required",
           "language_details": "IELTS 6.5", "field_of_study": "Any subject", "min_qualification": "", "eligibility": "", "required_documents": "CV, transcripts and two reference letters"}
    kinds = [k for k, _l, _v in importer.requirements_from(row)]
    assert kinds == ["min_grade", "nationality", "language"]                                     # no subject (any subject), nothing invented
    assert [c for c, _l in importer.documents_from(row)] == ["cv", "transcript", "recommendation"]
    assert importer.requirements_from({**row, "min_marks": "", "eligible_countries": "", "international_eligible": "unknown", "language_req": "unknown",
                                       "field_of_study": ""}) == []


# ---------------------------------------------------------------- assistant

def test_assistant_without_ai_answers_from_records_only(app, alice):
    out = alice.post(f"{API}/assistant/chat", {"messages": [{"role": "user", "content": "what is missing?"}]}).get_json()
    assert out["source"] == "records" and "not added an opportunity" in out["reply"]
    oid = make_opp(alice, title="Real Grant")
    alice.post(f"{API}/opportunities/{oid}/required-documents", {"category": "sop"})
    out = alice.post(f"{API}/assistant/chat", {"messages": [{"role": "user", "content": "which documents are missing?"}]}).get_json()["reply"]
    assert "Real Grant" in out and "Statement of Purpose" in out and "not uploaded" in out
    assert alice.post(f"{API}/assistant/chat", {"messages": []}).status_code == 400
    assert alice.post(f"{API}/assistant/chat", {"messages": [{"role": "user", "content": "x" * 5000}]}).status_code == 400


def test_assistant_ai_prompt_has_the_records_and_the_backup_never_sees_them(app, alice, monkeypatch):
    from app.manager import assistant as AS
    from app.scholar_ai import orchestrator, usage
    seen = {}
    monkeypatch.setattr(usage, "configured", lambda: True)
    monkeypatch.setattr(orchestrator, "availability", lambda: [{"key": "groq", "state": "ok", "seconds": 0}])
    monkeypatch.setattr(usage, "used_today", lambda *a, **k: 0)

    def fake(main, backup, max_tokens, has_scholarship=False):
        seen["main"], seen["backup"] = main, backup
        return {"text": "Do this first. https://evil.example/x", "model": "m", "prompt_tokens": 1, "completion_tokens": 1, "provider": "groq"}
    monkeypatch.setattr(orchestrator, "generate", fake)
    make_opp(alice, title="Secret Grant Name")
    out = alice.post(f"{API}/assistant/chat", {"messages": [{"role": "user", "content": "what next?"}]}).get_json()
    assert out["source"] == "ai" and "evil.example" not in out["reply"]                              # links are scrubbed from the answer
    assert "Secret Grant Name" in seen["main"][0]["content"] and AS.CANARY in seen["main"][0]["content"]
    assert "Secret Grant Name" not in json.dumps(seen["backup"])                                      # the backup provider never receives the records


# ---------------------------------------------------------------- account export and deletion

def test_export_contains_only_own_data_and_delete_removes_everything(app, alice, bob, tmp_path):
    oid = make_opp(alice)
    alice.upload()
    bob_opp = make_opp(bob, title="Bobs private")
    ex = alice.get(f"{API}/account/export")
    data = json.loads(ex.data)
    assert [o["id"] for o in data["opportunities"]] == [oid] and "Bobs private" not in ex.get_data(as_text=True) and "storage_key" not in ex.get_data(as_text=True)
    assert alice.delete(f"{API}/account", {"confirm": "DELETE", "password": "wrong"}).status_code == 400
    assert alice.delete(f"{API}/account", {"confirm": "DELETE", "password": "correct horse battery"}).status_code == 200
    assert alice.get(f"{API}/overview").status_code == 401
    conn = connect(app.config["DATABASE"])
    assert conn.execute("SELECT COUNT(*) FROM mgr_opportunities WHERE id = ?", (oid,)).fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM mgr_documents").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM mgr_opportunities WHERE id = ?", (bob_opp,)).fetchone()[0] == 1     # Bob is untouched
    conn.close()
    assert not [p for p in (tmp_path / "files").rglob("*") if p.is_file()]


def test_orphan_sweep_finds_files_without_rows(app, alice, tmp_path):
    from app.manager import documents
    alice.upload()
    stray = tmp_path / "files" / "1" / ("a" * 32)
    stray.write_bytes(b"x")
    with app.app_context():
        assert [p.name for p in documents.sweep_orphans(dry_run=True)] == ["a" * 32] and stray.exists()
        documents.sweep_orphans(dry_run=False)
    assert not stray.exists() and len(list((tmp_path / "files" / "1").iterdir())) == 1
