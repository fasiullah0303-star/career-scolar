"""Provider-aware circuit breaker: a Groq 429 with a long Retry-After stops every worker from sending requests, visitors get an honest
message and the listings, our own cap stays below the provider's allowance, and nothing sensitive is shown or logged."""
import io
import json
import logging
import sqlite3
import threading
import time
import urllib.error
from email.message import Message

import pytest

from app.scholar_ai import breaker, groq_client as G, routes, usage
from tests.test_scholar_ai import Fake, app, chat, client, fake, tok, user  # noqa: F401

# The kind of body Groq sent in production (numbers as reported; the organisation id is made up).
RAW_RPD = (b'{"error":{"message":"Rate limit reached for model `qwen/qwen3.8-27b` in organization `org_01xyz` service tier `on_demand` on requests per day (RPD): '
           b'Limit 100, Used 100, Requested 1. Please try again in 14m24s.","type":"requests","code":"rate_limit_exceeded"}}')
HDR_RPD = {"retry-after": "864", "x-ratelimit-limit-requests": "100", "x-ratelimit-remaining-requests": "0", "x-ratelimit-reset-requests": "24h0m0s"}
SECRETS = ("org_01xyz", "rate_limit_exceeded", "on_demand", "qwen/qwen3.8-27b", "requests per day", "Limit 100", "gsk_", "x-ratelimit", "24h0m0s")


def msg(headers):
    """Headers as a real HTTP response has them: names are case-insensitive."""
    m = Message()
    for k, v in headers.items():
        m[k] = v
    return m


@pytest.fixture()
def clock(monkeypatch):
    c = {"t": time.time()}
    monkeypatch.setattr(breaker, "now", lambda: c["t"])
    return c


@pytest.fixture()
def groq(monkeypatch, app):
    """The real Groq client talking to a scripted network: counts the requests that really leave the server."""
    monkeypatch.setenv("GROQ_API_KEY", "gsk_unit_test_key")
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    sent = []
    mode = {"fail": True}

    class Resp:
        headers = msg({"x-ratelimit-limit-requests": "100", "x-ratelimit-remaining-requests": "37"})

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps({"model": "m", "choices": [{"message": {"content": "A real answer."}}], "usage": {"prompt_tokens": 5, "completion_tokens": 3}}).encode()

    def fake_open(req, timeout=None):
        sent.append(1)
        if mode["fail"]:
            raise urllib.error.HTTPError(G.URL, 429, "Too Many Requests", msg(HDR_RPD), io.BytesIO(RAW_RPD))
        return Resp()

    monkeypatch.setattr(G.urllib.request, "urlopen", fake_open)
    monkeypatch.setattr(usage, "provider", lambda: G.GroqProvider())
    return sent, mode


def _state(app):
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM ai_provider_state WHERE provider='groq'").fetchone()
    conn.close()
    return dict(row) if row else None


def test_a_daily_limit_429_is_not_retried_and_opens_the_shared_cooldown(client, app, groq, clock):
    sent, _ = groq
    r = chat(client, user("What is a scholarship?"))
    j = r.get_json()
    assert len(sent) == 1                                           # Retry-After 864 is far beyond the wait we would sleep: no second attempt
    assert r.status_code == 502 and j["code"] == "provider_rate_limit" and j["retry_after"] == 864
    assert "about 15 minutes" in j["error"] and "reset" not in j["error"].lower() and "tomorrow" not in j["error"].lower()
    st = _state(app)
    assert st["retry_after"] == 864 and abs(st["blocked_until"] - (clock["t"] + 864)) < 2 and st["limit_requests"] == 100 and st["remaining_requests"] is None   # the rejection's "remaining 0" is not kept


def test_during_the_cooldown_nothing_reaches_the_provider_and_the_visitor_gets_an_honest_answer(client, app, groq, clock):
    sent, _ = groq
    chat(client, user("first question"))
    assert len(sent) == 1
    clock["t"] += 100
    r = chat(client, user("Fully funded masters scholarships in Germany"))
    j = r.get_json()
    assert len(sent) == 1                                           # no request was sent
    assert r.status_code == 503 and j["code"] == "provider_rate_limit" and j["retry_after"] == 764 and r.headers["Retry-After"] == "764"
    assert "usage limit" in j["error"] and "about 13 minutes" in j["error"]
    assert j["fallback"] and "/scholarship" in j["fallback"] and "about 13 minutes" in j["fallback"]
    body = r.get_data(as_text=True)
    for never in SECRETS:
        assert never not in body, never


def test_cooldown_answers_cost_no_visitor_slot_are_logged_as_limited_and_hold_no_text(client, app, groq, clock):
    chat(client, user("first question"))
    from app.db import connect
    conn = connect(app.config["DATABASE"])
    before = conn.execute("SELECT COUNT(*) FROM rate_events WHERE bucket='ai_chat'").fetchone()[0]
    secret = "MY-PRIVATE-QUESTION-A1234567"
    for _ in range(5):
        chat(client, user(secret))
    assert conn.execute("SELECT COUNT(*) FROM rate_events WHERE bucket='ai_chat'").fetchone()[0] == before
    rows = conn.execute("SELECT status, error_code FROM ai_usage_log").fetchall()
    assert sum(1 for r in rows if (r[0], r[1]) == ("limited", "cooldown")) == 5
    assert secret not in str([tuple(x) for x in conn.execute("SELECT * FROM ai_usage_log")])


def test_after_the_wait_one_request_goes_through_and_a_success_does_not_reopen_it(client, app, groq, clock):
    sent, mode = groq
    chat(client, user("first question"))
    clock["t"] += 865
    mode["fail"] = False
    r = chat(client, user("second question"))
    assert r.status_code == 200 and r.get_json()["reply"] == "A real answer." and len(sent) == 2
    with app.app_context():
        assert breaker.blocked() is None   # 37 of 100 left: above the reserve, so the cooldown is over and stays over
    st = _state(app)
    assert st["limit_requests"] == 100 and st["remaining_requests"] == 37


def test_another_worker_sees_the_cooldown_because_it_lives_in_the_database_not_in_memory(client, app, groq, clock, monkeypatch):
    sent, _ = groq
    chat(client, user("first question"))
    from app import create_app
    other = create_app({"TESTING": True})                           # a second application object = a second worker's view of the same database
    assert other.config["DATABASE"] == app.config["DATABASE"]
    assert not [k for k, v in vars(breaker).items() if isinstance(v, (dict, list, set)) and not k.startswith("__")]   # no module-level state to diverge
    c2 = other.test_client()
    r = chat(c2, user("a different student"), tok(c2))
    assert r.status_code == 503 and r.get_json()["retry_after"] > 0 and len(sent) == 1


def test_a_burst_during_the_cooldown_sends_no_provider_requests_at_all(client, app, groq, clock):
    sent, _ = groq
    chat(client, user("first question"))
    out = []

    def student(i):
        c = app.test_client()
        out.append(chat(c, user("burst question %d" % i), tok(c)).status_code)

    th = [threading.Thread(target=student, args=(i,)) for i in range(10)]
    [t.start() for t in th]
    [t.join(20) for t in th]
    assert out.count(503) == 10 and len(sent) == 1


def test_a_failing_breaker_never_turns_a_rate_limit_into_a_crash(client, groq, monkeypatch):
    def boom(*a, **k):
        raise sqlite3.OperationalError("database is locked")
    monkeypatch.setattr(breaker, "open_for", boom)
    r = chat(client, user("question"))
    assert r.status_code == 502 and r.get_json()["code"] == "provider_rate_limit" and r.get_json()["fallback"]


def test_the_server_log_has_the_reason_for_us_but_the_student_never_sees_it(client, groq, caplog):
    with caplog.at_level(logging.WARNING):
        r = chat(client, user("question"))
    log = " ".join(x.getMessage() for x in caplog.records)
    assert "type=requests" in log and "code=rate_limit_exceeded" in log and "retry-after=864" in log and "gsk_" not in log and "org_01xyz" not in log
    for never in SECRETS:
        assert never not in r.get_data(as_text=True)


# ---- the wording follows the provider's own wait ----
@pytest.mark.parametrize("sec,why,has,hasnt", [
    (5, "cooldown", "busy right now", "usage limit"),
    (60, "cooldown", "in a minute", "usage limit"),
    (864, "cooldown", "usage limit for now. Please try again in about 15 minutes", "busy"),
    (3600, "cooldown", "about 60 minutes", "busy"),
    (3 * 3600, "cooldown", "about 3 hours", "busy"),
    (500, "reserve", "daily allowance", "busy"),
])
def test_message_follows_the_providers_wait(sec, why, has, hasnt):
    m = breaker.message(sec, why)
    assert has in m and hasnt not in m
    for never in ("reset", "Groq", "429", "quota", "RPD", "organization", "tomorrow", "midnight"):
        assert never.lower() not in m.lower(), never


# ---- our own cap stays below the provider's allowance ----
def test_the_daily_cap_follows_the_providers_reported_allowance(app, clock):
    with app.app_context():
        assert breaker.daily_cap(300) == 300                        # nothing reported yet: the admin's number
        breaker.observe(100, 60)
        assert breaker.daily_cap(300) == 80 and breaker.daily_cap(50) == 50   # 80% of 100; a lower admin number still wins
        breaker.observe(14400, None)
        assert breaker.daily_cap(300) == 300                        # a large allowance never raises the admin's number


def test_requests_over_our_cap_are_refused_before_the_provider_is_asked(client, app, fake, clock):
    from app.db import connect
    with app.app_context():
        breaker.observe(100, 60)
    conn = connect(app.config["DATABASE"])
    from app.utils import iso_utc
    for _ in range(80):
        conn.execute("INSERT INTO ai_usage_log (created_at, provider, model, status) VALUES (?, 'groq', 'm', 'ok')", (iso_utc(),))
    conn.commit()
    r = chat(client, user("Fully funded masters scholarships in Germany"))
    j = r.get_json()
    assert r.status_code == 429 and j["code"] == "daily_limit" and "daily limit" in j["error"] and j["fallback"] and not fake.calls


def test_the_reserve_keeps_the_last_requests_back_then_rechecks(app, clock):
    with app.app_context():
        breaker.observe(100, 11)
        assert breaker.blocked() is None
        breaker.observe(100, 10)                                    # reserve = max(3, 10% of 100)
        sec, why = breaker.blocked()
        assert why == "reserve" and 1 <= sec <= breaker.RESERVE_TTL
        clock["t"] += breaker.RESERVE_TTL + 1                       # one request is let through to read the allowance again
        assert breaker.blocked() is None
        breaker.observe(100, 50)
        assert breaker.blocked() is None


def test_a_longer_wait_is_never_shortened_by_a_later_shorter_one(app, clock):
    with app.app_context():
        breaker.open_for(864)
        breaker.open_for(5)
        assert breaker.blocked()[0] >= 860
        assert breaker.open_for(None) == breaker.DEFAULT_WAIT and breaker.open_for(10 ** 9) == breaker.MAX_BLOCK


def test_a_reserve_block_asks_no_provider_and_is_logged(client, app, fake, clock):
    with app.app_context():
        breaker.observe(100, 5)
    r = chat(client, user("What is IELTS?"))
    j = r.get_json()
    assert r.status_code == 503 and not fake.calls and "daily allowance" in j["error"] and j["fallback"]
