"""Groq client: success, bad key, rate limit with retry, timeout, bad responses. The network is always faked."""
import io
import json
import socket
import urllib.error

import pytest

from app.scholar_ai import groq_client as G
from app.scholar_ai.provider import AIError

MSGS = [{"role": "user", "content": "hi"}]


class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def ok(text="Hello", usage=(11, 7)):
    return Resp(json.dumps({"model": "m1", "choices": [{"message": {"content": text}}], "usage": {"prompt_tokens": usage[0], "completion_tokens": usage[1]}}).encode())


def http_error(code):
    return urllib.error.HTTPError(G.URL, code, "x", {}, io.BytesIO(b"{}"))


@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_unit_test")
    monkeypatch.setattr(G.time, "sleep", lambda s: None)


def script(monkeypatch, *outcomes):
    calls = []

    def fake(req, timeout=None):
        calls.append(req)
        out = outcomes[min(len(calls) - 1, len(outcomes) - 1)]
        if isinstance(out, Exception):
            raise out
        return out
    monkeypatch.setattr(G.urllib.request, "urlopen", fake)
    return calls


def test_success_returns_text_and_token_usage(monkeypatch):
    calls = script(monkeypatch, ok("Answer", (12, 5)))
    out = G.GroqProvider().complete(MSGS, "m1")
    assert out == {"text": "Answer", "truncated": False, "model": "m1", "prompt_tokens": 12, "completion_tokens": 5}
    req = calls[0]
    assert req.get_header("Authorization") == "Bearer gsk_unit_test" and json.loads(req.data)["model"] == "m1"


def test_missing_key_never_calls_the_network(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY")
    calls = script(monkeypatch, ok())
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "not_configured" and not calls and not G.GroqProvider().configured()


def test_invalid_key_is_not_retried_and_message_hides_details(monkeypatch):
    calls = script(monkeypatch, http_error(401))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "invalid_key" and len(calls) == 1 and "gsk_" not in e.value.message


def test_rate_limit_is_retried_then_succeeds(monkeypatch):
    calls = script(monkeypatch, http_error(429), http_error(503), ok("Recovered"))
    assert G.GroqProvider().complete(MSGS, "m")["text"] == "Recovered" and len(calls) == 3


def test_persistent_rate_limit_gives_up_after_retries(monkeypatch):
    calls = script(monkeypatch, http_error(429))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "provider_rate_limit" and len(calls) == G.RETRIES + 1


@pytest.mark.parametrize("exc", [socket.timeout(), TimeoutError(), urllib.error.URLError(socket.timeout())])
def test_timeouts_are_reported_as_timeout(monkeypatch, exc):
    script(monkeypatch, exc)
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "timeout"


def test_network_failure(monkeypatch):
    script(monkeypatch, urllib.error.URLError("dns"))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "network"


@pytest.mark.parametrize("body", [b"not json", b"{}", b'{"choices": []}', b'{"choices": [{"message": {"content": ""}}]}', b'{"choices": [{"message": {}}]}'])
def test_invalid_responses(monkeypatch, body):
    script(monkeypatch, Resp(body))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "invalid_response"


def test_other_client_errors_are_not_retried(monkeypatch):
    calls = script(monkeypatch, http_error(400))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "provider_rejected" and len(calls) == 1


def err_with_code(status, code):
    body = json.dumps({"error": {"message": "x", "type": "invalid_request_error", "code": code}}).encode()
    return urllib.error.HTTPError(G.URL, status, "x", {}, io.BytesIO(body))


@pytest.mark.parametrize("exc", [lambda: http_error(404), lambda: err_with_code(400, "model_decommissioned"), lambda: err_with_code(404, "model_not_found")])
def test_retired_or_unknown_model_is_reported_once_without_retry(monkeypatch, exc):
    calls = script(monkeypatch, exc())
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "gone-model")
    assert e.value.code == "model_unavailable" and len(calls) == 1
    assert "gone-model" not in e.value.message and "decommission" not in e.value.message.lower()


def test_other_400_with_unrelated_code_is_still_provider_rejected(monkeypatch):
    script(monkeypatch, err_with_code(400, "invalid_request"))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "provider_rejected"


def test_list_models_reads_ids_and_sends_the_key_only_in_the_header(monkeypatch):
    calls = script(monkeypatch, Resp(json.dumps({"data": [{"id": "b-model"}, {"id": "a-model"}, {"id": "a-model"}, {"nope": 1}]}).encode()))
    assert G.GroqProvider().list_models() == ["a-model", "b-model"]
    assert calls[0].full_url == G.MODELS_URL and calls[0].get_header("Authorization") == "Bearer gsk_unit_test" and "gsk_unit_test" not in calls[0].full_url


@pytest.mark.parametrize("out,code", [(http_error(401), "invalid_key"), (http_error(500), "provider_error"), (urllib.error.URLError("down"), "network"),
                                      (Resp(b"not json"), "invalid_response"), (Resp(b'{"data": []}'), "invalid_response")])
def test_list_models_failures(monkeypatch, out, code):
    script(monkeypatch, out)
    with pytest.raises(AIError) as e:
        G.GroqProvider().list_models()
    assert e.value.code == code and "gsk_unit_test" not in e.value.message


def test_list_models_without_a_key_never_calls_the_network(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY")
    calls = script(monkeypatch, ok())
    with pytest.raises(AIError) as e:
        G.GroqProvider().list_models()
    assert e.value.code == "not_configured" and calls == []


# ---------------------------------------------------------------- time budget and Retry-After

class Clock:
    """A fake monotonic clock: sleeping advances it, and so does every (simulated) slow request."""
    def __init__(self):
        self.now = 1000.0

    def monotonic(self):
        return self.now

    def sleep(self, s):
        self.now += s


def slow_script(monkeypatch, clock, outcomes, cost=12.0):
    """Every request 'takes' `cost` seconds of the fake clock, then yields the next outcome. Records each request's timeout."""
    seen = []

    def fake(req, timeout=None):
        seen.append(timeout)
        clock.now += min(cost, timeout or cost)
        out = outcomes[min(len(seen) - 1, len(outcomes) - 1)]
        if isinstance(out, Exception):
            raise out
        return out
    monkeypatch.setattr(G.urllib.request, "urlopen", fake)
    monkeypatch.setattr(G.time, "monotonic", clock.monotonic)
    monkeypatch.setattr(G.time, "sleep", clock.sleep)
    return seen


def test_total_time_is_capped_even_when_every_attempt_times_out(monkeypatch):
    clock = Clock()
    seen = slow_script(monkeypatch, clock, [socket.timeout()] * 5)
    start = clock.now
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert clock.now - start <= 20.01                           # the old code could hold a thread for about 62 seconds
    assert G.TOTAL_BUDGET == 20 and G.ATTEMPT_TIMEOUT == 12 and G.RETRIES == 2
    assert all(t <= G.ATTEMPT_TIMEOUT + 1e-9 for t in seen) and e.value.code == "timeout"
    assert len(seen) < 5                                       # and it stopped retrying once the budget was nearly spent


def test_retries_are_limited_to_two_extra_attempts(monkeypatch):
    clock = Clock()
    seen = slow_script(monkeypatch, clock, [http_error(500)] * 9, cost=0.1)
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert len(seen) == 3 and e.value.code == "provider_error"


@pytest.mark.parametrize("status,code", [(401, "invalid_key"), (403, "invalid_key"), (404, "model_unavailable"), (400, "provider_rejected"), (422, "provider_rejected")])
def test_non_retryable_errors_make_exactly_one_request(monkeypatch, status, code):
    calls = script(monkeypatch, http_error(status))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert len(calls) == 1 and e.value.code == code and not e.value.retryable


def rate_limited_with(seconds):
    return urllib.error.HTTPError(G.URL, 429, "x", {"Retry-After": str(seconds)}, io.BytesIO(b"{}"))


def test_retry_after_is_honoured_when_short(monkeypatch):
    clock = Clock()
    seen = slow_script(monkeypatch, clock, [rate_limited_with(3), ok()], cost=0.1)
    start = clock.now
    assert G.GroqProvider().complete(MSGS, "m")["text"] == "Hello"
    assert len(seen) == 2 and clock.now - start >= 3


def test_a_long_retry_after_is_not_waited_for(monkeypatch):
    clock = Clock()
    seen = slow_script(monkeypatch, clock, [rate_limited_with(120), ok()], cost=0.1)
    start = clock.now
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "provider_rate_limit" and len(seen) == 1 and clock.now - start < 1


def test_a_bad_retry_after_header_falls_back_to_the_normal_backoff(monkeypatch):
    clock = Clock()
    err = urllib.error.HTTPError(G.URL, 429, "x", {"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"}, io.BytesIO(b"{}"))
    seen = slow_script(monkeypatch, clock, [err, ok()], cost=0.1)
    assert G.GroqProvider().complete(MSGS, "m")["text"] == "Hello" and len(seen) == 2


def test_error_messages_never_contain_the_key_the_model_or_provider_text(monkeypatch):
    for out in (http_error(401), http_error(404), http_error(429), http_error(500), socket.timeout(), urllib.error.URLError("boom gsk_unit_test")):
        script(monkeypatch, out)
        with pytest.raises(AIError) as e:
            G.GroqProvider().complete(MSGS, "secret-model-name")
        assert "gsk_unit_test" not in e.value.message and "secret-model-name" not in e.value.message and "boom" not in e.value.message


def test_a_reply_cut_off_by_the_token_limit_is_flagged_and_the_limit_is_generous(monkeypatch):
    body = json.dumps({"model": "m1", "choices": [{"message": {"content": "Half an ans"}, "finish_reason": "length"}], "usage": {}}).encode()
    calls = script(monkeypatch, Resp(body))
    out = G.GroqProvider().complete(MSGS, "m1")
    assert out["truncated"] is True
    assert json.loads(calls[0].data)["max_tokens"] >= 1200


# ---- rate-limit handling v2: jittered backoff, longer waits, limit numbers for the log
def test_a_ten_second_retry_after_is_now_waited_for_once_then_recovers(monkeypatch):
    clock = Clock()
    seen = slow_script(monkeypatch, clock, [rate_limited_with(10), ok()], cost=0.1)
    start = clock.now
    assert G.GroqProvider().complete(MSGS, "m")["text"] == "Hello"
    assert len(seen) == 2 and 10 <= clock.now - start <= G.MAX_RETRY_AFTER + 1


def test_a_wait_longer_than_the_cap_is_reported_not_slept(monkeypatch):
    clock = Clock()
    slow_script(monkeypatch, clock, [rate_limited_with(G.MAX_RETRY_AFTER + 5), ok()], cost=0.1)
    start = clock.now
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert e.value.code == "provider_rate_limit" and e.value.retry_after == G.MAX_RETRY_AFTER + 5 and clock.now - start < 1


def test_backoff_grows_and_has_jitter(monkeypatch):
    pauses = []
    clock = Clock()
    seen = slow_script(monkeypatch, clock, [http_error(503), http_error(503), ok()], cost=0.1)
    monkeypatch.setattr(G.time, "sleep", lambda s: pauses.append(s) or clock.sleep(s))
    G.GroqProvider().complete(MSGS, "m")
    assert len(seen) == 3 and len(pauses) == 2 and pauses[0] >= G.BACKOFF[0] and pauses[1] >= G.BACKOFF[1] and pauses[1] > pauses[0]
    assert pauses[0] <= G.BACKOFF[0] * 1.4 + 0.01 and pauses[1] <= G.BACKOFF[1] * 1.4 + 0.01
    monkeypatch.setattr(G.random, "uniform", lambda a, b: b)
    pauses.clear(); clock2 = Clock()
    slow_script(monkeypatch, clock2, [http_error(503), http_error(503), ok()], cost=0.1)
    monkeypatch.setattr(G.time, "sleep", lambda s: pauses.append(s) or clock2.sleep(s))
    G.GroqProvider().complete(MSGS, "m")
    assert pauses[0] > G.BACKOFF[0]           # the jitter really is added


def test_only_temporary_errors_are_retried(monkeypatch):
    for status in (400, 401, 403, 404):
        calls = script(monkeypatch, http_error(status), ok())
        with pytest.raises(AIError):
            G.GroqProvider().complete(MSGS, "m")
        assert len(calls) == 1


def test_limit_numbers_are_kept_for_the_log_without_any_secret(monkeypatch):
    hdr = {"retry-after": "30", "x-ratelimit-remaining-tokens": "120", "x-ratelimit-reset-tokens": "9s", "authorization": "Bearer gsk_unit_test"}
    script(monkeypatch, urllib.error.HTTPError(G.URL, 429, "x", hdr, io.BytesIO(b"{}")))
    with pytest.raises(AIError) as e:
        G.GroqProvider().complete(MSGS, "m")
    assert "remaining-tokens=120" in e.value.limits and "retry-after=30" in e.value.limits and "gsk_" not in e.value.limits and "Bearer" not in e.value.limits
