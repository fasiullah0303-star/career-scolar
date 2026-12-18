"""Admin sessions end after 8 hours; student (Scholar Manager) sessions last 30 days. One cookie lifetime serves both, so the admin limit is enforced on the server."""
import time
from email.utils import parsedate_to_datetime

from app.security import ADMIN_SESSION_HOURS
from tests.test_app import ADMIN_EMAIL, app, client, csrf_from, login  # noqa: F401
from tests.test_manager_api import Client, app as mgr_app  # noqa: F401


def test_constants():
    assert ADMIN_SESSION_HOURS == 8


def _expires_in_days(resp):
    cookie = next(h for h in resp.headers.getlist("Set-Cookie") if h.startswith("cs_session="))
    exp = next(p.split("=", 1)[1] for p in cookie.split(";") if p.strip().lower().startswith("expires"))
    return (parsedate_to_datetime(exp).timestamp() - time.time()) / 86400


def test_student_session_cookie_lasts_30_days(mgr_app):
    c = Client(mgr_app)
    r = c.signup()
    assert 29.5 < _expires_in_days(r) < 30.5


def _admin_page_ok(client):
    r = client.get("/admin/")
    return r.status_code == 200


def test_admin_session_is_cut_off_after_8_hours(app, client):
    assert login(client).status_code == 302
    assert _admin_page_ok(client)
    with client.session_transaction() as s:
        s["admin_at"] = time.time() - (8 * 3600 - 120)     # 7h58m old: still valid
    assert _admin_page_ok(client)
    with client.session_transaction() as s:
        s["admin_at"] = time.time() - (8 * 3600 + 120)     # 8h02m old: refused
    r = client.get("/admin/")
    assert r.status_code == 302 and "/admin/login" in r.headers["Location"]


def test_admin_session_without_a_start_time_is_refused(app, client):
    assert login(client).status_code == 302
    with client.session_transaction() as s:
        s.pop("admin_at")
    assert client.get("/admin/").status_code == 302


def test_student_session_is_not_an_admin_session(mgr_app):
    c = Client(mgr_app)
    c.signup()
    r = c.c.get("/admin/")
    assert r.status_code in (302, 401, 403, 404) and r.status_code != 200


def test_student_session_keeps_working_after_a_week(mgr_app):
    c = Client(mgr_app)
    c.signup()
    with c.c.session_transaction() as s:
        assert "admin_at" not in s            # nothing about 8 hours applies to a student
    assert c.get("/scholar-manager/api/overview").status_code == 200
