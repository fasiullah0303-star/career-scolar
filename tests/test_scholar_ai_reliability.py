"""Provider overload and duplicate sends: friendly errors, no second request for the same message, safe logs."""
import logging
import threading
import time

import pytest

from app.scholar_ai import routes, usage
from app.scholar_ai.provider import AIError, Provider
from tests.test_scholar_ai import Fake, app, chat, client, fake, tok, user  # noqa: F401


def test_rate_limit_gives_a_friendly_message_and_the_usage_row_has_no_text(client, monkeypatch, app):
    secret = "my private question about passport A1234567"
    monkeypatch.setattr(usage, "provider", lambda: Fake(error=AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True)))
    r = chat(client, user(secret))
    assert r.status_code == 502 and r.get_json()["code"] == "provider_rate_limit" and "busy right now" in r.get_json()["error"]
    from app.db import connect
    rows = connect(app.config["DATABASE"]).execute("SELECT * FROM ai_usage_log").fetchall()
    assert rows and secret not in str([tuple(x) for x in rows])


def test_provider_errors_are_logged_without_prompt_message_or_key(client, monkeypatch, caplog):
    monkeypatch.setattr(usage, "provider", lambda: Fake(error=AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True)))
    with caplog.at_level(logging.WARNING):
        chat(client, user("SECRET-MESSAGE-TEXT"))
    text = " ".join(r.getMessage() for r in caplog.records)
    assert "code=timeout" in text and "SECRET-MESSAGE-TEXT" not in text and "gsk_" not in text and "You are Scholar AI" not in text


@pytest.mark.parametrize("code,status", [("timeout", 502), ("provider_error", 502), ("provider_rate_limit", 502), ("invalid_key", 503), ("model_unavailable", 503)])
def test_every_provider_failure_is_a_json_error_the_page_can_show(client, monkeypatch, code, status):
    monkeypatch.setattr(usage, "provider", lambda: Fake(error=AIError(code, "Friendly.")))
    r = chat(client, user("hi"))
    assert r.status_code == status and r.get_json() == {"error": "Friendly.", "code": code}


def test_a_failed_request_can_be_repeated_and_then_succeeds(client, monkeypatch):
    state = {"n": 0}

    class Flaky(Fake):
        def complete(self, messages, model, **kw):
            state["n"] += 1
            if state["n"] == 1:
                raise AIError("provider_rate_limit", "busy", retryable=True)
            return {"text": "Now it works.", "model": model, "prompt_tokens": 1, "completion_tokens": 1}

    monkeypatch.setattr(usage, "provider", lambda: Flaky())
    body = user("Tell me about IELTS")
    assert chat(client, body).status_code == 502
    r = chat(client, body)                      # Retry: the same request, nothing was stuck behind the failure
    assert r.status_code == 200 and r.get_json()["reply"] == "Now it works."


def test_the_same_message_sent_twice_at_once_makes_one_provider_request(client, monkeypatch):
    gate, started, calls = threading.Event(), threading.Event(), []

    class Slow(Fake):
        def complete(self, messages, model, **kw):
            calls.append(1)
            started.set()
            gate.wait(5)
            return {"text": "Done.", "model": model, "prompt_tokens": 1, "completion_tokens": 1}

    monkeypatch.setattr(usage, "provider", lambda: Slow())
    t = tok(client)
    results = []

    def first():
        c2 = client.application.test_client()
        c2.get("/scholarship-matcher/assistant")
        results.append(c2.post("/scholarship-matcher/api/ai/chat", json=user("same question"), headers={"X-CSRF-Token": tok(c2)}))

    th = threading.Thread(target=first)
    th.start()
    assert started.wait(5)
    # a second send of the same text from the same address while the first is still being answered
    dup = chat(client, user("same question"), t)
    gate.set()
    th.join(5)
    assert dup.status_code == 409 and dup.get_json()["code"] == "duplicate" and "already answering" in dup.get_json()["error"]
    assert len(calls) == 1 and results[0].status_code == 200
    # once finished, the same text can be sent again
    assert chat(client, user("same question"), t).status_code == 200


def test_a_different_message_is_not_blocked_by_a_running_one(client, monkeypatch):
    routes._inflight.clear()
    assert routes._claim(("1.1.1.1", 1)) and not routes._claim(("1.1.1.1", 1)) and routes._claim(("1.1.1.1", 2))
    routes._release(("1.1.1.1", 1))
    assert routes._claim(("1.1.1.1", 1))
    routes._inflight.clear()


def test_server_busy_is_reported_not_queued_forever(client, monkeypatch):
    monkeypatch.setattr(routes, "SLOT_WAIT", 0.05)
    held = []
    for _ in range(routes.MAX_CONCURRENT):
        assert routes._slots.acquire(timeout=0.1)
        held.append(1)
    try:
        monkeypatch.setattr(usage, "provider", lambda: Fake())
        t0 = time.monotonic()
        r = chat(client, user("hello busy"))
        assert r.status_code == 503 and r.get_json()["code"] == "busy" and time.monotonic() - t0 < 2
        assert chat(client, user("hello busy")).status_code == 503      # the failed claim was released, so this is "busy" again, not "duplicate"
    finally:
        for _ in held:
            routes._slots.release()
