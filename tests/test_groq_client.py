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
    assert out == {"text": "Answer", "model": "m1", "prompt_tokens": 12, "completion_tokens": 5}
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
