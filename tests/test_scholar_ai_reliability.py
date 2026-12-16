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
    j = r.get_json()
    assert r.status_code == status and j["code"] == code
    assert j["error"] == ("Scholar AI is busy right now. Please try again in a minute." if code == "provider_rate_limit" else "Friendly.")


def test_a_failed_request_can_be_repeated_and_then_succeeds(client, monkeypatch):
    state = {"n": 0}

    class Flaky(Fake):
        def complete(self, messages, model, **kw):
            state["n"] += 1
            if state["n"] == 1:
                raise AIError("timeout", "slow", retryable=True)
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


# ---- permanent fix: wait hint, fallback listings, per-visitor pause, smaller answers for short questions
from tests.test_scholar_ai_retrieval import listings  # noqa: E402,F401


def _clock(monkeypatch):
    from app.scholar_ai import breaker
    import time as _t
    c = {"t": _t.time()}
    monkeypatch.setattr(breaker, "now", lambda: c["t"])
    return c


def test_rate_limit_response_carries_the_providers_own_wait_time(client, monkeypatch):
    c = _clock(monkeypatch)
    for retry_after, expect in ((30, 30), (None, 10), (864, 864), (9999999, 86400)):   # no header: a short default; nonsense: capped at a day
        monkeypatch.setattr(usage, "provider", lambda ra=retry_after: Fake(error=AIError("provider_rate_limit", "busy", retryable=True, retry_after=ra)))
        assert chat(client, user("hello there")).get_json()["retry_after"] == expect
        c["t"] += expect + 1                                  # the wait is over: the next request may reach the provider again


def test_when_the_ai_is_busy_a_listing_search_still_shows_the_matching_listings(client, monkeypatch, listings):
    monkeypatch.setattr(usage, "provider", lambda: Fake(error=AIError("provider_rate_limit", "busy", retryable=True)))
    j = chat(client, user("Fully funded masters scholarships in Germany")).get_json()
    assert j["code"] == "provider_rate_limit" and "Alpha German Masters Scholarship" in j["fallback"] and "https://apply.example/de-one" in j["fallback"]
    assert "Echo UK" not in j["fallback"] and j["state"]["shown"] and "confirm all requirements" in j["fallback"]


def test_a_plain_question_gets_our_own_pages_as_fallback_and_a_configuration_error_gets_none(client, monkeypatch, listings):
    monkeypatch.setattr(usage, "provider", lambda: Fake(error=AIError("provider_rate_limit", "busy", retryable=True)))
    fb = chat(client, user("What is IELTS?")).get_json()["fallback"]
    assert "/scholarships" in fb and "/scholarship-matcher" in fb and "Alpha German" not in fb
    monkeypatch.setattr(usage, "provider", lambda: Fake(error=AIError("invalid_key", "off")))
    _clock(monkeypatch)["t"] += 100000
    assert "fallback" not in chat(client, user("Fully funded masters scholarships in Germany")).get_json()


def test_busy_server_also_returns_fallback_and_wait_time(client, monkeypatch, listings):
    monkeypatch.setattr(routes, "SLOT_WAIT", 0.05)
    held = [routes._slots.acquire(timeout=0.1) for _ in range(routes.MAX_CONCURRENT)]
    try:
        monkeypatch.setattr(usage, "provider", lambda: Fake())
        j = chat(client, user("Fully funded masters scholarships in Germany")).get_json()
        assert j["code"] == "busy" and j["retry_after"] == 3 and "Alpha German" in j["fallback"]
    finally:
        for _ in held:
            routes._slots.release()


def test_a_visitor_cannot_start_answers_faster_than_the_minimum_pause(client, monkeypatch):
    monkeypatch.setattr(routes, "MIN_INTERVAL", 30)
    routes._last_start.clear()
    monkeypatch.setattr(usage, "provider", lambda: Fake())
    assert chat(client, user("first question")).status_code == 200
    r = chat(client, user("second question"))
    assert r.status_code == 429 and r.get_json()["code"] == "too_fast" and r.get_json()["retry_after"] == 2
    routes._last_start.clear()
    assert chat(client, user("third question")).status_code == 200


def test_short_plain_questions_ask_for_fewer_tokens_listings_keep_the_full_budget(client, monkeypatch, listings):
    seen = []

    class Cap(Fake):
        def complete(self, messages, model, max_tokens=0, **kw):
            seen.append(max_tokens)
            return {"text": "ok", "model": model, "prompt_tokens": 1, "completion_tokens": 1}

    monkeypatch.setattr(usage, "provider", lambda: Cap())
    chat(client, user("Hello"))
    chat(client, user("Fully funded masters scholarships in Germany"))
    chat(client, user("x " * 100))
    assert seen == [800, 1400, 1400]


def test_many_students_at_once_all_recover_after_a_temporary_limit(client, monkeypatch):
    """A burst where the provider limits the first call of each student: nobody is stuck, each finishes after the retry."""
    state = {"n": 0}
    lock = threading.Lock()

    class Burst(Fake):
        def complete(self, messages, model, **kw):
            with lock:
                state["n"] += 1
                n = state["n"]
            time.sleep(0.05)
            if n <= 3:
                raise AIError("provider_rate_limit", "busy", retryable=True, retry_after=2)
            return {"text": "fine", "model": model, "prompt_tokens": 1, "completion_tokens": 1}

    monkeypatch.setattr(usage, "provider", lambda: Burst())
    app = client.application
    clock = _clock(monkeypatch)
    out, first = {}, {}

    def ask(i):
        c = app.test_client()
        return c.post("/scholarship-matcher/api/ai/chat", json=user("question number %d" % i), headers={"X-CSRF-Token": tok(c)})

    def student(i):
        first[i] = ask(i).status_code

    th = [threading.Thread(target=student, args=(i,)) for i in range(6)]
    [t.start() for t in th]
    [t.join(20) for t in th]
    assert set(first.values()) <= {200, 502, 503}   # those that queued behind the limited calls find the provider resting and are not sent on
    calls_in_first_round = state["n"]
    assert calls_in_first_round <= 6                    # the breaker stopped the rest from reaching the provider
    out.update(first)
    for _round in range(3):                            # the provider's 2 second wait is over: the page retries (a limited call may need one more round)
        clock["t"] += 3
        for i in [i for i, code in out.items() if code != 200]:
            out[i] = ask(i).status_code
    assert sorted(out.values()) == [200] * 6 and state["n"] <= 6 + 3   # 3 limited calls plus one answer each: no storm of repeated provider calls


def test_the_server_log_shows_groqs_reason_but_no_prompt_history_or_key(client, monkeypatch, caplog):
    import io, urllib.error
    from app.scholar_ai import groq_client as G
    raw = b'{"error":{"message":"Rate limit reached in organization `org_zz9` on requests per minute (RPM). Limit 30, Used 30.","type":"requests","code":"rate_limit_exceeded"}}'
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    monkeypatch.setattr(G.urllib.request, "urlopen", lambda *a, **k: (_ for _ in ()).throw(urllib.error.HTTPError(G.URL, 429, "x", {"Retry-After": "2", "x-ratelimit-remaining-requests": "0"}, io.BytesIO(raw))))
    monkeypatch.setenv("GROQ_API_KEY", "gsk_route_key_1234")
    monkeypatch.setattr(usage, "provider", lambda: G.GroqProvider())
    with caplog.at_level(logging.WARNING):
        r = chat(client, {"messages": [{"role": "user", "content": "earlier PRIVATE-HISTORY-TEXT"}, {"role": "assistant", "content": "ok"}, {"role": "user", "content": "PRIVATE-LATEST-QUESTION"}]})
    text = " ".join(x.getMessage() for x in caplog.records)
    assert "code=provider_rate_limit" in text and "type=requests" in text and "code=rate_limit_exceeded" in text and "remaining-requests=0" in text and "retry-after=2" in text
    for never in ("PRIVATE-HISTORY-TEXT", "PRIVATE-LATEST-QUESTION", "gsk_", "org_zz9", "You are Scholar AI"):
        assert never not in text
