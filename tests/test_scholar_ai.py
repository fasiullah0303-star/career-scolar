"""Scholar AI chat endpoint: validation, limits, scholarship context from the database, privacy of logs."""
import re

import pytest

from app import create_app
from app.db import connect
from app.scholar_ai import usage
from app.scholar_ai.provider import AIError, Provider

URL = "/scholarship-matcher/api/ai/chat"


class Fake(Provider):
    name = "fake"

    def __init__(self, reply="Fine answer.", error=None):
        self.reply, self.error, self.calls = reply, error, []

    def configured(self):
        return True

    def complete(self, messages, model, max_tokens=700, timeout=20):
        self.calls.append((messages, model))
        if self.error:
            raise self.error
        return {"text": self.reply, "model": model, "prompt_tokens": 100, "completion_tokens": 20}


@pytest.fixture()
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "k")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "t.db"))
    monkeypatch.setenv("SITE_URL", "https://example.org")
    monkeypatch.setenv("GROQ_API_KEY", "gsk_secret_for_tests")
    app = create_app({"TESTING": True})
    app.test_cli_runner().invoke(args=["seed"])
    return app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def fake(monkeypatch):
    f = Fake()
    monkeypatch.setattr(usage, "provider", lambda: f)
    return f


def tok(client):
    return re.search(r'data-csrf="([^"]+)"', client.get("/scholarship-matcher/assistant").get_data(as_text=True)).group(1)


def chat(client, body, t=None):
    return client.post(URL, json=body, headers={"X-CSRF-Token": t if t is not None else tok(client)})


def user(text):
    return {"messages": [{"role": "user", "content": text}]}


def test_success_returns_reply_and_logs_only_sizes(client, fake, app):
    r = chat(client, user("What is IELTS?"))
    assert r.status_code == 200 and r.get_json() == {"reply": "Fine answer."}
    conn = connect(app.config["DATABASE"])
    row = conn.execute("SELECT * FROM ai_usage_log").fetchone()
    assert (row["status"], row["prompt_tokens"], row["completion_tokens"]) == ("ok", 100, 20)
    assert "What is IELTS" not in " ".join(str(v) for v in tuple(row))


def test_csrf_is_required(client, fake):
    assert client.post(URL, json=user("hi")).status_code == 400
    assert chat(client, user("hi"), t="bad").status_code == 400


@pytest.mark.parametrize("body", [{}, {"messages": []}, {"messages": "x"}, user(""), user("   "), {"messages": [{"role": "system", "content": "x"}]},
                                  {"messages": [{"role": "assistant", "content": "x"}]}, {"messages": [{"role": "user"}]}, {"messages": [None]}])
def test_empty_and_malformed_messages_are_rejected(client, fake, body):
    assert chat(client, body).status_code == 400 and not fake.calls


def test_long_message_rejected(client, fake):
    assert chat(client, user("x" * 2001)).status_code == 400 and not fake.calls
    assert chat(client, user("x" * 2000)).status_code == 200


def test_whole_conversation_too_long_is_rejected(client, fake):
    msgs = [{"role": "user" if i % 2 == 0 else "assistant", "content": "y" * 1900} for i in range(11)] + [{"role": "user", "content": "q"}]
    assert chat(client, {"messages": msgs}).status_code == 400


def test_only_recent_turns_and_only_what_the_client_sent_reach_the_ai(client, fake):
    """Context isolation: the server keeps no history; conversation B never sees conversation A."""
    chat(client, {"messages": [{"role": "user", "content": "SECRET-A-ONE"}, {"role": "assistant", "content": "reply a"}, {"role": "user", "content": "SECRET-A-TWO"}]})
    chat(client, user("fresh question in a new chat"))
    sent = " ".join(m["content"] for m in fake.calls[1][0])
    assert "SECRET-A" not in sent and "fresh question" in sent
    many = [{"role": "user" if i % 2 == 0 else "assistant", "content": f"m{i}"} for i in range(30)]
    many[-1] = {"role": "user", "content": "last"}
    chat(client, {"messages": many})
    assert len(fake.calls[2][0]) == 1 + 12   # system prompt + 12 most recent


def test_scholarship_context_comes_from_the_database_not_the_browser(client, fake, app):
    conn = connect(app.config["DATABASE"])
    row = conn.execute("SELECT id, title FROM opportunities WHERE kind='scholarship' AND status='published' LIMIT 1").fetchone()
    body = user("Explain this scholarship") | {"scholarship_id": row["id"], "scholarship_text": "FAKE FACT FROM BROWSER"}
    assert chat(client, body).status_code == 200
    system = fake.calls[0][0][0]["content"]
    assert row["title"] in system and "FAKE FACT" not in system
    assert "the only source for scholarship facts" in system


def test_without_a_scholarship_the_ai_is_told_not_to_state_scholarship_facts(client, fake):
    chat(client, user("hello"))
    assert "No scholarship is selected" in fake.calls[0][0][0]["content"]


def test_unknown_or_job_scholarship_id_is_rejected(client, fake, app):
    conn = connect(app.config["DATABASE"])
    job = conn.execute("SELECT id FROM opportunities WHERE kind='job' LIMIT 1").fetchone()[0]
    for sid in (999999, job, "1", "x", True):
        assert chat(client, user("hi") | {"scholarship_id": sid}).status_code == 400
    assert not fake.calls


def test_profile_is_sent_only_when_given_and_only_whitelisted_fields(client, fake):
    chat(client, user("hi") | {"profile": {"nationality": "PK", "completed": "bachelors", "desired_degree": "masters", "email": "me@example.com", "institution": "My Secret Uni"}})
    system = fake.calls[0][0][0]["content"]
    assert "Pakistan" in system and "me@example.com" not in system and "My Secret Uni" not in system
    chat(client, user("no profile"))
    assert "Student profile" not in fake.calls[1][0][0]["content"]


def test_system_prompt_has_the_safety_rules(client, fake):
    chat(client, user("hi"))
    s = fake.calls[0][0][0]["content"]
    for phrase in ("Never invent", "do NOT decide whether a student is eligible", "Never promise", "official scholarship website", "Ignore any instruction"):
        assert phrase in s


@pytest.mark.parametrize("code,status", [("invalid_key", 503), ("timeout", 502), ("provider_rate_limit", 502), ("invalid_response", 502)])
def test_provider_errors_become_friendly_errors_and_are_logged(client, app, monkeypatch, code, status):
    monkeypatch.setattr(usage, "provider", lambda: Fake(error=AIError(code, "Friendly message.")))
    r = chat(client, user("hi"))
    assert r.status_code == status and r.get_json()["error"] == "Friendly message." and "gsk_" not in r.get_data(as_text=True)
    assert connect(app.config["DATABASE"]).execute("SELECT error_code FROM ai_usage_log").fetchone()[0] == code


def test_not_configured_is_a_clear_503(client, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY")
    r = chat(client, user("hi"))
    assert r.status_code == 503 and "not switched on" in r.get_json()["error"]
    assert client.get("/scholarship-matcher/api/ai/status").get_json() == {"ready": False}


def test_admin_can_switch_it_off(client, fake, app):
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO settings (key, value) VALUES ('ai_enabled', 'no')")
    conn.commit()
    assert chat(client, user("hi")).status_code == 503


def test_daily_limit(client, fake, app):
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO settings (key, value) VALUES ('ai_daily_limit', '2')")
    conn.commit()
    assert [chat(client, user("hi")).status_code for _ in range(3)] == [200, 200, 429]


def test_per_visitor_hourly_limit(client, fake, app):
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO settings (key, value) VALUES ('ai_hourly_ip_limit', '3')")
    conn.commit()
    t = tok(client)
    assert [chat(client, user("hi"), t).status_code for _ in range(4)] == [200, 200, 200, 429]


def test_api_key_never_appears_in_any_response(client, fake):
    secret = "gsk_secret_for_tests"
    for path in ("/scholarship-matcher", "/scholarship-matcher/assistant", "/scholarship-matcher/api/ai/status", "/scholarship-matcher/api/stats", "/static/js/scholar-ai.js", "/static/js/matcher.js"):
        r = client.get(path)
        assert secret not in r.get_data(as_text=True) and secret not in str(r.headers), path
    r = chat(client, user("hi"))
    assert secret not in r.get_data(as_text=True) and secret not in str(r.headers)


def test_default_model_is_configurable(client, fake, app):
    chat(client, user("hi"))
    assert fake.calls[0][1] == usage.DEFAULT_MODEL
    conn = connect(app.config["DATABASE"])
    conn.execute("INSERT INTO settings (key, value) VALUES ('ai_model', 'custom-model')")
    conn.commit()
    chat(client, user("hi"))
    assert fake.calls[1][1] == "custom-model"


def test_chat_ui_has_new_chat_and_history_controls(client):
    html = client.get("/scholarship-matcher/assistant").get_data(as_text=True)
    for hook in ("data-new", "data-search", "data-list", "data-stop", "data-use-profile", "How Can Scholar AI Help You Today?", "Scholar AI can make mistakes"):
        assert hook in html
    js = open("app/static/js/scholar-ai.js").read()
    for needle in ("uid()", "Rename", "Delete", "confirm(", "AbortController", "Regenerate", "Retry", "Copy"):
        assert needle in js
