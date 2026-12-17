"""Retention and cleanup: usage counts on the server, conversations in the browser, and what the privacy policy says."""
import re
from datetime import timedelta

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.db import connect
from app.scholar_ai import usage
from app.utils import iso_utc, utcnow


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    monkeypatch.setenv("GROQ_API_KEY", "gsk_x")
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO admin_users (email, password_hash, created_at) VALUES (?, ?, ?)", ("admin@example.com", generate_password_hash("correct horse battery staple"), iso_utc()))
    conn.commit()
    conn.close()
    return app


def add_rows(app, days_old, n=3):
    at = iso_utc(utcnow() - timedelta(days=days_old))
    conn = connect(app.config["DATABASE"])
    for _ in range(n):
        conn.execute("INSERT INTO ai_usage_log (created_at, provider, model, status) VALUES (?, 'groq', 'm', 'ok')", (at,))
        conn.execute("INSERT INTO matcher_events (created_at, event, results) VALUES (?, 'match_run', 5)", (at,))
    conn.commit()
    conn.close()


def counts(app):
    conn = connect(app.config["DATABASE"])
    return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("ai_usage_log", "matcher_events")}


def test_prune_removes_only_rows_older_than_the_retention_period(app):
    add_rows(app, 200)
    add_rows(app, 100)
    add_rows(app, 10)
    with app.app_context():
        assert usage.retention_days() == 90
        assert usage.prune() == {"ai_usage_log": 6, "matcher_events": 6}
    assert counts(app) == {"ai_usage_log": 3, "matcher_events": 3}


def test_dry_run_deletes_nothing(app):
    add_rows(app, 200)
    with app.app_context():
        assert usage.prune(dry_run=True) == {"ai_usage_log": 3, "matcher_events": 3}
    assert counts(app) == {"ai_usage_log": 3, "matcher_events": 3}


def test_a_row_exactly_at_the_boundary_is_kept_and_one_day_over_is_removed(app):
    add_rows(app, 89, 1)
    add_rows(app, 91, 1)
    with app.app_context():
        usage.prune()
    assert counts(app) == {"ai_usage_log": 1, "matcher_events": 1}


def test_large_cleanups_run_in_batches(app, monkeypatch):
    monkeypatch.setattr(usage, "PRUNE_BATCH", 4)
    add_rows(app, 400, 11)
    with app.app_context():
        assert usage.prune()["ai_usage_log"] == 11
    assert counts(app) == {"ai_usage_log": 0, "matcher_events": 0}


def test_prune_never_touches_other_tables(app):
    conn = connect(app.config["DATABASE"])
    before = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("opportunities", "guides", "admin_users", "settings", "audit_log", "subscribers")}
    add_rows(app, 500)
    with app.app_context():
        usage.prune()
    after = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in before}
    assert before == after


def test_retention_setting_is_clamped_and_changes_the_cutoff(app):
    conn = connect(app.config["DATABASE"])
    for stored, expected in (("45", 45), ("5", 30), ("99999", 730), ("abc", 90), ("", 90)):
        conn.execute("INSERT INTO settings (key, value) VALUES ('data_retention_days', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (stored,))
        conn.commit()
        with app.app_context():
            assert usage.retention_days() == expected, stored
    add_rows(app, 60)
    conn.execute("UPDATE settings SET value = '45' WHERE key = 'data_retention_days'")
    conn.commit()
    with app.app_context():
        usage.prune()
    assert counts(app) == {"ai_usage_log": 0, "matcher_events": 0}


def test_cli_prune_matcher_dry_run_and_refuses_too_short_a_period(app):
    add_rows(app, 200)
    runner = app.test_cli_runner()
    out = runner.invoke(args=["prune-matcher", "--dry-run"])
    assert out.exit_code == 0 and "would be deleted" in out.output and counts(app)["ai_usage_log"] == 3
    out = runner.invoke(args=["prune-matcher", "--days", "3"])
    assert out.exit_code != 0 and "Refusing" in out.output and counts(app)["ai_usage_log"] == 3
    out = runner.invoke(args=["prune-matcher"])
    assert out.exit_code == 0 and counts(app) == {"ai_usage_log": 0, "matcher_events": 0}
    assert runner.invoke(args=["prune"]).exit_code == 0


def test_cleanup_runs_at_most_once_a_day_from_a_normal_request(app):
    add_rows(app, 300)
    c = app.test_client()
    t = re.search(r'data-csrf="([^"]+)"', c.get("/scholarship-matcher/discover").get_data(as_text=True)).group(1)
    body = {"profile": {"nationality": "PK", "completed": "bachelors", "desired_degree": "masters"}}
    assert c.post("/scholarship-matcher/api/discover", json=body, headers={"X-CSRF-Token": t}).status_code == 200
    first = counts(app)
    assert first == {"ai_usage_log": 0, "matcher_events": 1}           # old rows gone; the new run is the only one left
    add_rows(app, 300)
    assert c.post("/scholarship-matcher/api/discover", json=body, headers={"X-CSRF-Token": t}).status_code == 200
    assert counts(app)["ai_usage_log"] == 3                              # same day: no second cleanup


def test_a_cleanup_failure_never_breaks_the_request(app, monkeypatch):
    monkeypatch.setattr(usage, "prune", lambda *a, **k: 1 / 0)
    c = app.test_client()
    t = re.search(r'data-csrf="([^"]+)"', c.get("/scholarship-matcher/discover").get_data(as_text=True)).group(1)
    r = c.post("/scholarship-matcher/api/discover", json={"profile": {"nationality": "PK", "completed": "bachelors", "desired_degree": "masters"}}, headers={"X-CSRF-Token": t})
    assert r.status_code == 200


# ---------------------------------------------------------------- admin form

def login(app):
    c = app.test_client()
    t = re.search(r'name="_csrf" value="([^"]+)"', c.get("/admin/login").get_data(as_text=True)).group(1)
    c.post("/admin/login", data={"_csrf": t, "email": "admin@example.com", "password": "correct horse battery staple"})
    return c


def post_settings(c, **over):
    data = {"_csrf": re.search(r'name="_csrf" value="([^"]+)"', c.get("/admin/matcher").get_data(as_text=True)).group(1),
            "ai_model": "", "ai_daily_limit": "300", "ai_hourly_ip_limit": "20", "ai_enabled": "yes", "data_retention_days": "90", "chat_retention_days": "180"}
    data.update(over)
    return c.post("/admin/matcher", data=data, follow_redirects=True).get_data(as_text=True)


def stored(app, key):
    row = connect(app.config["DATABASE"]).execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row[0] if row else None


@pytest.mark.parametrize("keep,chat,ok", [("90", "180", True), ("30", "0", True), ("730", "730", True), ("29", "180", False), ("731", "180", False),
                                          ("90", "29", False), ("90", "-1", False), ("abc", "180", False)])
def test_admin_retention_values_are_validated(app, keep, chat, ok):
    c = login(app)
    page = post_settings(c, data_retention_days=keep, chat_retention_days=chat)
    assert ("settings saved" in page) is ok
    assert (stored(app, "data_retention_days") == keep) is ok or not ok


def test_blank_retention_fields_leave_the_stored_values_alone(app):
    c = login(app)
    post_settings(c, data_retention_days="120", chat_retention_days="200")
    page = post_settings(c, data_retention_days="", chat_retention_days="")
    assert "settings saved" in page
    assert stored(app, "data_retention_days") == "120" and stored(app, "chat_retention_days") == "200"


def test_admin_page_shows_the_current_retention_and_assistant_gets_it(app):
    c = login(app)
    post_settings(c, data_retention_days="120", chat_retention_days="60")
    page = c.get("/admin/matcher").get_data(as_text=True)
    assert 'name="data_retention_days" value="120"' in page and 'name="chat_retention_days" value="60"' in page
    assert 'data-retention-days="60"' in app.test_client().get("/scholarship-matcher/assistant").get_data(as_text=True)


# ---------------------------------------------------------------- privacy policy and browser rules

def test_privacy_policy_states_what_is_sent_and_how_long_things_are_kept(app):
    c = app.test_client()
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c.get("/privacy").get_data(as_text=True)))
    for needle in ("Groq", "never sent", "only if you tick", "90 days", "180 days", "your own browser", "IP address", "never the text of messages"):
        assert needle in text, needle
    post_settings(login(app), data_retention_days="45", chat_retention_days="0")
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c.get("/privacy").get_data(as_text=True)))
    assert "45 days" in text


def test_browser_cleanup_never_removes_the_open_chat_or_recent_chats():
    js = open("app/static/js/scholar-ai.js").read()
    tidy = js[js.index("function tidy()"): js.index("function notice(")]
    assert "c.id === activeId" in tidy and "now - c.updatedAt < RECENT" in tidy and "!RETAIN" in tidy
    assert "HARD_MAX" in tidy and "c.id !== activeId && now - c.updatedAt >= RECENT" in tidy
    assert "MAX_CHATS" not in js                                   # the old silent 50-chat cap is gone
    assert "storage is full or blocked" in js                       # a failed save is shown, never swallowed


def test_scholar_ai_privacy_text_matches_the_data_flow(app):
    """The policy must say messages ARE transmitted (to our server and on to Groq), when the profile is sent, and what is stored."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", app.test_client().get("/privacy").get_data(as_text=True)))
    for needle in ("sent to our server, which passes them on to our AI provider, Groq", "only if you tick \"Use my profile in this chat\"",
                   "does not save the text of your messages", "rate-limit record that is deleted automatically after about 2 to 3 days",
                   "Groq processes messages under its own terms", "looks up matching public listings"):
        assert needle in text, needle
    assert "They are not sent to us" not in text.split("Scholar AI, what is sent")[0].split("Scholar AI")[-1]


def test_rate_limit_ip_records_are_removed_by_the_daily_cleanup(app):
    from app.db import connect
    from app.scholar_ai import usage
    with connect(app.config["DATABASE"]) as db:
        db.execute("DELETE FROM settings WHERE key = 'matcher_last_prune'")
        db.execute("INSERT INTO rate_events (bucket, ip, at) VALUES ('ai_chat', '1.2.3.4', '2000-01-01T00:00:00Z')")
        db.execute("INSERT INTO rate_events (bucket, ip, at) VALUES ('ai_chat', '5.6.7.8', ?)", (__import__("app.utils", fromlist=["iso_utc"]).iso_utc(),))
    with app.app_context():
        usage.prune_if_due()
    with connect(app.config["DATABASE"]) as db:
        ips = [r[0] for r in db.execute("SELECT ip FROM rate_events")]
    assert "1.2.3.4" not in ips and "5.6.7.8" in ips
