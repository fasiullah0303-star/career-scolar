"""Branded error pages: every status renders the standalone page, nothing technical leaks, and the page survives a failing database."""
import re
import sqlite3
from pathlib import Path

import pytest

from app import create_app
from app import errors as E

LEAKS = ("Traceback", "/home/", "site-packages", "career_scholar.db", "sqlite", "OperationalError", "RuntimeError", "secret-detail", "werkzeug", "Werkzeug")


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    monkeypatch.delenv("MAINTENANCE_MODE", raising=False)
    app = create_app({"TESTING": True})

    @app.route("/_boom")
    def boom():
        raise RuntimeError("secret-detail at /home/user/app/secret.py")

    @app.route("/_dblocked")
    def dblocked():
        raise sqlite3.OperationalError("database is locked: /data/career_scholar.db")

    @app.route("/_api/x")
    def _unused():
        return "x"

    @app.route("/api/_boom")
    def api_boom():
        raise RuntimeError("secret-detail")

    @app.route("/_abort/<int:code>")
    def abort_code(code):
        from flask import abort
        abort(code)
    return app


def assert_clean(text):
    for leak in LEAKS:
        assert leak not in text, f"{leak!r} leaked"


def test_404_is_branded_with_search_and_links(app):
    r = app.test_client().get("/definitely-not-a-page")
    t = r.get_data(as_text=True)
    assert r.status_code == 404
    assert 'class="error-page' in t and 'class="code er-code"' in t           # the hooks Scholar Buddy and the e2e test use
    assert "Back to Home" in t and 'action="/search"' in t and "Scholar Manager" in t
    assert "scholar-buddy.js" in t                                             # the Buddy shrug is kept on 404 only
    assert "no-store" in r.headers["Cache-Control"] and "noindex" in r.headers["X-Robots-Tag"]
    assert "Retry-After" not in r.headers


@pytest.mark.parametrize("code", [400, 403, 405, 413, 429, 500, 502, 503, 504])
def test_every_status_uses_the_branded_page(app, code):
    r = app.test_client().get(f"/_abort/{code}")
    t = r.get_data(as_text=True)
    assert r.status_code == code
    assert "Scholar Career" in t and "Back to Home" in t and "er-card" in t
    assert_clean(t)
    assert "scholar-buddy.js" not in t
    if code >= 500:
        assert re.search(r"SC-[0-9A-F]{8}", t)
        assert "Try Again" in t
    if code in (429, 502, 503, 504):
        assert r.headers["Retry-After"].isdigit()


def test_unhandled_error_hides_details_and_logs_privately(app, caplog):
    with caplog.at_level("ERROR"):
        r = app.test_client().get("/_boom")
    t = r.get_data(as_text=True)
    assert r.status_code == 500
    assert_clean(t)
    ref = re.search(r"SC-[0-9A-F]{8}", t).group(0)
    logged = "\n".join(m.getMessage() + (str(m.exc_info[1]) if m.exc_info else "") for m in caplog.records)
    assert ref in logged and "secret-detail" in logged                      # the details are in the private log, tied to the same reference


def test_database_that_is_locked_is_a_503_not_a_bug(app):
    r = app.test_client().get("/_dblocked")
    t = r.get_data(as_text=True)
    assert r.status_code == 503 and "be right back" in t and r.headers["Retry-After"] == "30"
    assert_clean(t)


def test_error_page_still_renders_when_the_database_is_down(app, monkeypatch):
    import app as appmod

    def dead(*a, **k):
        raise sqlite3.OperationalError("unable to open database file /data/career_scholar.db")
    monkeypatch.setitem(appmod.load_settings.__globals__, "query", dead)
    monkeypatch.setattr("app.db.query", dead)
    c = app.test_client()
    r = c.get("/_boom")
    assert r.status_code == 500 and "er-card" in r.get_data(as_text=True)
    assert_clean(r.get_data(as_text=True))
    assert c.get("/nope").status_code == 404
    assert c.get("/healthz").status_code == 200                              # liveness does not need the database
    assert c.get("/readyz").status_code == 503                               # readiness does


def test_last_resort_page_when_the_template_itself_fails(app, monkeypatch):
    monkeypatch.setattr(app.jinja_env, "get_template", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("template secret-detail")))
    r = app.test_client().get("/_boom")
    t = r.get_data(as_text=True)
    assert r.status_code == 500 and "Back to Home" in t and "Scholar Career" in t.replace("SCHOLAR CAREER", "Scholar Career")
    assert_clean(t)
    assert "style-src 'unsafe-inline'" in r.headers["Content-Security-Policy"]
    assert "script-src" not in r.headers["Content-Security-Policy"]


def test_api_and_json_clients_get_json(app):
    c = app.test_client()
    r = c.get("/api/_boom")
    assert r.status_code == 500 and r.is_json
    body = r.get_json()
    assert body["code"] == 500 and body["reference"].startswith("SC-") and "secret" not in str(body)
    r = c.get("/nope", headers={"Accept": "application/json"})
    assert r.status_code == 404 and r.get_json()["code"] == 404
    r = c.get("/nope", headers={"Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
    assert not r.is_json
    r = c.get("/scholar-manager/api/overview")                                # Manager's own JSON answer is untouched (404 in local mode, 401 with accounts)
    assert r.status_code in (401, 404) and r.is_json


def test_csrf_message_is_still_shown_but_other_descriptions_are_not(app):
    c = app.test_client()
    r = c.post("/contact", data={"x": "1"})
    assert r.status_code == 400 and "Your form session expired" in r.get_data(as_text=True)
    r = c.get("/_abort/400")
    assert "could not understand" not in r.get_data(as_text=True)


def test_maintenance_mode_variable(app, monkeypatch):
    c = app.test_client()
    monkeypatch.setenv("MAINTENANCE_MODE", "1")
    r = c.get("/scholarships")
    t = r.get_data(as_text=True)
    assert r.status_code == 503 and "be right back" in t and "data-auto-retry" in t and r.headers["Retry-After"] == "30"
    assert c.get("/healthz").status_code == 200                              # health checks and static files stay reachable
    assert c.get("/static/css/errors.css").status_code == 200
    assert c.get("/admin/login").status_code != 503                          # so the owner can still get in
    monkeypatch.delenv("MAINTENANCE_MODE")
    assert c.get("/scholarships").status_code == 200


def test_maintenance_mode_flag_file(app):
    flag = Path(app.config["DATABASE"]).parent / "maintenance"
    c = app.test_client()
    flag.write_text("")
    assert c.get("/").status_code == 503
    flag.unlink()
    assert c.get("/").status_code == 200


def test_error_pages_follow_the_site_rules(app):
    t = app.test_client().get("/nope").get_data(as_text=True)
    assert not re.search(r"\sstyle\s*=", t)                                  # no inline styles (site CSP)
    for m in re.finditer(r"<script\b([^>]*)>", t):
        assert "src=" in m.group(1)
    assert "googletagmanager" not in t and "adsbygoogle" not in t           # no analytics or ads on error pages
    css = Path(app.static_folder, "css/errors.css").read_text()
    assert "prefers-reduced-motion" in css                                    # motion is switched off for those who ask
    assert Path(app.static_folder, "js/errors.js").exists()
    assert "Content-Security-Policy" in app.test_client().get("/nope").headers


def test_unsubscribe_and_other_pages_unaffected(app):
    c = app.test_client()
    assert c.get("/").status_code == 200
    assert c.get("/unsubscribe/not-a-token").status_code in (200, 404)


def test_proxy_hops_setting(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")

    def seen(hops):
        if hops:
            monkeypatch.setenv("PROXY_HOPS", hops)
        else:
            monkeypatch.delenv("PROXY_HOPS", raising=False)
        a = create_app({"TESTING": True})

        @a.route("/_ip")
        def ip():
            from flask import request
            return request.remote_addr
        return a.test_client().get("/_ip", headers={"X-Forwarded-For": "203.0.113.7, 172.70.1.1"}).get_data(as_text=True)
    assert seen(None) == "172.70.1.1"        # default: one trusted proxy, exactly as before
    assert seen("2") == "203.0.113.7"        # Cloudflare + Railway
    assert seen("banana") == "172.70.1.1"    # bad value falls back to the default


def test_app_errors_are_marked_so_the_edge_leaves_them_alone(app):
    assert app.test_client().get("/nope").headers["X-App-Error"] == "1"
    assert app.test_client().get("/_abort/503").headers["X-App-Error"] == "1"


def test_edge_fallback_files_are_self_contained():
    root = Path(__file__).resolve().parent.parent / "docs" / "edge"
    html = (root / "error-fallback.html").read_text()
    assert "http://" not in html and "https://" not in html and "<script src" not in html and "<link" not in html     # nothing to fetch while the origin is down
    assert "Back to Home" in html and "Try Again" in html
    worker = (root / "cloudflare-worker.js").read_text()
    assert "X-App-Error" in worker and "502" in worker and "504" in worker and "Be right back" in worker
