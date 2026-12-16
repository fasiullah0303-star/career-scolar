"""One Scholar AI, two providers: Groq first, the free OpenRouter models as backup. Scripted network (nothing leaves the machine):
failover, independent cooldowns, free-only models, no profile to the backup, privacy and secret leakage."""
import io
import json
import logging
import socket
import threading
import time
import urllib.error
from email.message import Message

import pytest

from app.db import connect
from app.scholar_ai import breaker, openrouter_client as ORC, orchestrator, usage
from tests.test_scholar_ai import admin, app, chat, client, csrf, post_settings, saved, tok, user  # noqa: F401

M1, M2 = "vendor/model-one:free", "vendor/model-two:free"
GROQ_KEY, OR_KEY = "gsk_test_groq_key_123", "sk-or-test-key-456"
PROFILE = {"nationality": "PK", "completed_level": "bachelors", "desired_degree": "masters", "subjects": ["Physics"]}
NAMES = ("groq", "openrouter", "vendor/model", ":free", "qwen", "rate_limit_exceeded", "org_", "gsk_", "sk-or", "x-ratelimit")


def msg(headers):
    m = Message()
    for k, v in (headers or {}).items():
        m[k] = v
    return m


class Resp:
    def __init__(self, text="Backup or primary answer.", model="m", headers=None):
        self.body = json.dumps({"model": model, "choices": [{"message": {"content": text}}], "usage": {"prompt_tokens": 10, "completion_tokens": 5}}).encode()
        self.headers = msg(headers or {"x-ratelimit-limit-requests": "100", "x-ratelimit-remaining-requests": "60"})

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return self.body


def http(url, code, body=b"{}", headers=None):
    return urllib.error.HTTPError(url, code, "x", msg(headers), io.BytesIO(body))


class Net:
    """A scripted network: a handler per host. Every request is kept (model, headers, message count, whether it carries the profile)."""

    def __init__(self):
        self.sent = []
        self.groq = lambda req, n: Resp("Answer from the primary.", "groq-model")
        self.router = lambda req, n: Resp("Answer from the backup.", "backup-model")
        self.lock = threading.Lock()

    def __call__(self, req, timeout=None):
        body = json.loads(req.data.decode()) if req.data else {}
        host = "groq" if "groq.com" in req.full_url else "openrouter"
        with self.lock:
            self.sent.append({"host": host, "model": body.get("model"), "messages": body.get("messages"), "auth": req.get_header("Authorization"), "url": req.full_url})
            n = sum(1 for s in self.sent if s["host"] == host)
        out = (self.groq if host == "groq" else self.router)(req, n)
        if isinstance(out, Exception):
            raise out
        return out

    def count(self, host):
        return sum(1 for s in self.sent if s["host"] == host)


@pytest.fixture()
def net(monkeypatch, app):
    n = Net()
    monkeypatch.setenv("GROQ_API_KEY", GROQ_KEY)
    monkeypatch.setenv("OPENROUTER_API_KEY", OR_KEY)
    monkeypatch.setenv("OPENROUTER_MODELS", f"{M1}, {M2}")
    monkeypatch.setattr("urllib.request.urlopen", n)
    monkeypatch.setattr(ORC, "free_ids", lambda force=False: {M1, M2})
    from app.scholar_ai import groq_client as G
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    return n


@pytest.fixture()
def clock(monkeypatch):
    c = {"t": time.time()}
    monkeypatch.setattr(breaker, "now", lambda: c["t"])
    return c


def groq_429(url="u", ra="864"):
    return http(url, 429, b'{"error":{"message":"Rate limit reached","type":"requests","code":"rate_limit_exceeded"}}', {"retry-after": ra, "x-ratelimit-limit-requests": "100", "x-ratelimit-remaining-requests": "0"})


def rows(app):
    conn = connect(app.config["DATABASE"])
    r = [tuple(x) for x in conn.execute("SELECT provider, model, status, error_code FROM ai_usage_log ORDER BY id")]
    conn.close()
    return r


def ask(client, text="What is a scholarship?", **extra):
    body = dict(user(text))
    body.update(extra)
    return chat(client, body)


# ---------------------------------------------------------------- 1. Groq first
def test_groq_answers_first_and_the_backup_is_not_called(client, net, app):
    r = ask(client)
    assert r.status_code == 200 and "primary" in r.get_json()["reply"] and net.count("groq") == 1 and net.count("openrouter") == 0
    assert rows(app) == [("groq", "groq-model", "ok", "")]


# ---------------------------------------------------------------- 2. Groq 429 -> backup
def test_groq_rate_limit_moves_the_question_to_the_backup_without_the_student_noticing(client, net, app, clock):
    net.groq = lambda req, n: groq_429(req.full_url)
    r = ask(client)
    j = r.get_json()
    assert r.status_code == 200 and "backup" in j["reply"] and "error" not in j and "code" not in j
    assert net.count("groq") == 1 and net.count("openrouter") == 1                # a 429 is not retried: it moves on
    assert rows(app) == [("groq", "env-model", "error", "provider_rate_limit"), ("openrouter", "backup-model", "ok", "")]
    # while Groq rests, the next question goes straight to the backup and Groq is not called again
    r2 = ask(client, "Another question please")
    assert r2.status_code == 200 and net.count("groq") == 1 and net.count("openrouter") == 2


@pytest.mark.parametrize("failure", [
    socket.timeout("slow"),
    urllib.error.URLError("no route"),
    http("u", 503), http("u", 500),
    http("u", 401, b'{"error":{"message":"bad","type":"auth","code":"invalid_api_key"}}'),
])
def test_other_groq_failures_also_move_to_the_backup(client, net, failure):
    net.groq = lambda req, n: failure
    r = ask(client)
    assert r.status_code == 200 and "backup" in r.get_json()["reply"] and net.count("groq") == 1


def test_a_timeout_is_not_retried_on_groq_when_a_backup_can_answer(client, net):
    net.groq = lambda req, n: socket.timeout("slow")
    ask(client)
    assert net.count("groq") == 1                      # without a backup Groq would retry; with one we fail over at once


def test_without_a_backup_groq_behaves_as_before_including_its_own_retries(client, app, monkeypatch):
    n = Net()
    monkeypatch.setenv("GROQ_API_KEY", GROQ_KEY)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_MODELS", raising=False)
    monkeypatch.setattr("urllib.request.urlopen", n)
    from app.scholar_ai import groq_client as G
    monkeypatch.setattr(G.time, "sleep", lambda s: None)
    n.groq = lambda req, i: http("u", 503) if i == 1 else Resp("Recovered on Groq.")
    r = ask(client)
    assert r.status_code == 200 and "Recovered" in r.get_json()["reply"] and n.count("groq") == 2 and n.count("openrouter") == 0


# ---------------------------------------------------------------- 3. both unavailable
def test_when_both_are_limited_the_student_gets_one_honest_message_and_the_listings(client, net, clock):
    net.groq = lambda req, n: groq_429(req.full_url, "864")
    net.router = lambda req, n: http(req.full_url, 429, b'{"error":{"code":429,"message":"Rate limit exceeded: free-models-per-day","metadata":{"error_type":"rate_limit_exceeded"}}}',
                                     {"X-RateLimit-Limit": "50", "X-RateLimit-Remaining": "0", "X-RateLimit-Reset": str(int((clock["t"] + 7200) * 1000))})
    r = ask(client, "Fully funded masters scholarships in Germany")
    j = r.get_json()
    assert r.status_code == 502 and j["code"] == "provider_rate_limit" and j["retry_after"] == 864
    assert "usage limit" in j["error"] and "about 15 minutes" in j["error"] and j["fallback"] and "/scholarship" in j["fallback"]
    body = r.get_data(as_text=True).lower()
    for never in NAMES:
        assert never not in body, never
    assert net.count("groq") == 1 and net.count("openrouter") == 1               # an account-wide limit: the second free model is not tried
    r2 = ask(client, "Again")                                                    # both resting: nobody is called
    assert r2.status_code in (502, 503) and net.count("groq") == 1 and net.count("openrouter") == 1


def test_both_failing_with_other_errors_gives_a_generic_message_never_a_provider_error(client, net):
    net.groq = lambda req, n: http("u", 500, b'{"error":{"message":"internal secret detail"}}')
    net.router = lambda req, n: http("u", 503, b'{"error":{"message":"upstream secret detail"}}')
    r = ask(client)
    assert r.status_code == 502 and r.get_json()["code"] == "provider_error"
    body = r.get_data(as_text=True)
    assert "secret detail" not in body and not any(n in body.lower() for n in NAMES)


# ---------------------------------------------------------------- 4. backup models
def test_a_missing_free_model_is_skipped_for_the_next_one_and_rested_for_hours(client, net, clock):
    net.groq = lambda req, n: http("u", 503)
    net.router = lambda req, n: http("u", 404, b'{"error":{"code":404,"message":"No endpoints found"}}') if req and n == 1 else Resp("Second model answered.")
    r = ask(client)
    assert r.status_code == 200 and "Second model" in r.get_json()["reply"]
    assert [s["model"] for s in net.sent if s["host"] == "openrouter"] == [M1, M2]
    from app.scholar_ai import breaker as B
    with client.application.app_context():
        assert B.blocked(f"openrouter:{M1}")[0] > 6 * 3600 - 5 and B.blocked(f"openrouter:{M2}") is None
    ask(client, "next question")                                                  # the first model is not tried again
    assert [s["model"] for s in net.sent if s["host"] == "openrouter"][2:] == [M2]


def test_an_upstream_limit_of_one_free_model_does_not_stop_the_next_model(client, net):
    net.groq = lambda req, n: http("u", 503)
    net.router = lambda req, n: http(req.full_url, 429, b'{"error":{"code":429,"metadata":{"provider_code":"429"}}}', {"retry-after": "30"}) if n == 1 else Resp("Next model.")
    r = ask(client)
    assert r.status_code == 200 and net.count("openrouter") == 2


def test_at_most_two_backup_models_are_tried_per_question(client, net, monkeypatch):
    monkeypatch.setenv("OPENROUTER_MODELS", f"{M1}, {M2}, c/three:free")
    monkeypatch.setattr(ORC, "free_ids", lambda force=False: {M1, M2, "c/three:free"})
    net.groq = lambda req, n: http("u", 503)
    net.router = lambda req, n: http("u", 500)
    assert ask(client).status_code == 502
    assert net.count("openrouter") == orchestrator.BACKUP_ATTEMPTS == 2


def test_a_model_that_is_not_listed_as_free_is_never_called(client, net, monkeypatch):
    monkeypatch.setattr(ORC, "free_ids", lambda force=False: {M2})                # M1 left the free list
    net.groq = lambda req, n: http("u", 503)
    r = ask(client)
    assert r.status_code == 200 and [s["model"] for s in net.sent if s["host"] == "openrouter"] == [M2]


def test_paid_models_are_dropped_and_without_a_free_model_the_backup_is_off(client, net, monkeypatch):
    monkeypatch.setenv("OPENROUTER_MODELS", "openai/gpt-5, anthropic/claude-x, vendor/paid")
    net.groq = lambda req, n: http("u", 503)
    r = ask(client)
    assert r.status_code == 502 and net.count("openrouter") == 0
    assert ORC.parse_models("openai/gpt-5, a/b:free, openrouter/free, bad id:free, c/d") == ["a/b:free", "openrouter/free"]
    with pytest.raises(Exception):
        ORC.OpenRouterProvider().complete([{"role": "user", "content": "x"}], "openai/gpt-5")   # the adapter refuses a paid id even if asked directly


def test_a_request_to_the_backup_names_one_free_model_and_never_a_fallback_list(client, net):
    net.groq = lambda req, n: http("u", 503)
    ask(client)
    sent = [s for s in net.sent if s["host"] == "openrouter"][0]
    assert sent["model"] == M1 and sent["url"] == ORC.URL


def test_payment_required_switches_the_backup_off_and_is_never_retried(client, net, clock):
    net.groq = lambda req, n: http("u", 503)
    net.router = lambda req, n: http("u", 402, b'{"error":{"code":402,"message":"Insufficient credits"}}')
    r = ask(client)
    assert r.status_code in (502, 503) and net.count("openrouter") == 1
    assert "credit" not in r.get_data(as_text=True).lower()
    ask(client, "again")
    assert net.count("openrouter") == 1                                           # resting for an hour: no second call


def test_a_rejected_backup_key_is_not_retried(client, net):
    net.groq = lambda req, n: http("u", 503)
    net.router = lambda req, n: http("u", 401)
    ask(client)
    ask(client, "second")
    assert net.count("openrouter") == 1


def test_an_empty_backup_answer_moves_to_the_next_model_and_thinking_text_is_removed(client, net):
    net.groq = lambda req, n: http("u", 503)
    net.router = lambda req, n: Resp("   ") if n == 1 else Resp("<think>private reasoning</think>The visible answer.")
    j = ask(client).get_json()
    assert j["reply"].strip().startswith("The visible answer") and "private reasoning" not in j["reply"]


# ---------------------------------------------------------------- 5. history and profile
def test_the_conversation_and_instructions_are_identical_on_both_providers_and_the_profile_stays_with_groq(client, net):
    net.groq = lambda req, n: http("u", 503)
    body = {"messages": [{"role": "user", "content": "I study physics"}, {"role": "assistant", "content": "Nice. What degree?"}, {"role": "user", "content": "Masters in Germany please"}],
            "profile": PROFILE}
    r = chat(client, body)
    assert r.status_code == 200
    g = [s for s in net.sent if s["host"] == "groq"][0]["messages"]
    o = [s for s in net.sent if s["host"] == "openrouter"][0]["messages"]
    assert g[1:] == o[1:] and [m["role"] for m in o] == ["system", "user", "assistant", "user"]   # the same history in the same order
    assert "Physics" in g[0]["content"] and "Physics" not in o[0]["content"] and "Nationality" not in o[0]["content"]
    assert g[0]["content"].split("\n")[0] == o[0]["content"].split("\n")[0]                     # same instructions and personality
    assert "Never say, guess or hint which AI model" in o[0]["content"]


def test_a_follow_up_after_a_switch_keeps_the_context(client, net):
    first = ask(client, "Tell me about studying in Germany")
    assert first.status_code == 200
    net.groq = lambda req, n: http("u", 503)
    r = chat(client, {"messages": [{"role": "user", "content": "Tell me about studying in Germany"}, {"role": "assistant", "content": first.get_json()["reply"]}, {"role": "user", "content": "And the deadlines?"}]})
    assert r.status_code == 200
    sent = [s for s in net.sent if s["host"] == "openrouter"][0]["messages"]
    assert [m["content"] for m in sent if m["role"] == "user"] == ["Tell me about studying in Germany", "And the deadlines?"]


# ---------------------------------------------------------------- 6. cooldowns are independent
def test_each_provider_and_each_model_has_its_own_cooldown(app, clock):
    with app.app_context():
        breaker.open_for(864, provider="groq")
        assert breaker.blocked("groq") and breaker.blocked("openrouter") is None and breaker.blocked(f"openrouter:{M1}") is None
        breaker.open_for(60, provider=f"openrouter:{M1}")
        assert breaker.blocked(f"openrouter:{M1}") and breaker.blocked(f"openrouter:{M2}") is None and breaker.blocked("openrouter") is None
        clock["t"] += 61
        assert breaker.blocked(f"openrouter:{M1}") is None and breaker.blocked("groq")


def test_the_backup_has_its_own_daily_cap_below_what_the_provider_reports(client, net, app, monkeypatch):
    with app.app_context():
        breaker.observe(50, 40, "openrouter")
        assert breaker.daily_cap(40, "openrouter") == 40 and breaker.daily_cap(100, "openrouter") == 40   # 80% of 50
    conn = connect(app.config["DATABASE"])
    from app.utils import iso_utc
    for _ in range(40):
        conn.execute("INSERT INTO ai_usage_log (created_at, provider, model, status) VALUES (?, 'openrouter', 'm', 'ok')", (iso_utc(),))
    conn.commit()
    net.groq = lambda req, n: http("u", 503)
    r = ask(client)
    assert r.status_code == 502 and net.count("openrouter") == 0                  # the backup's own cap is used up: it is not called


# ---------------------------------------------------------------- 7. concurrency and duplicates
def test_a_burst_with_groq_limited_is_answered_by_the_backup_with_few_groq_calls(client, net, app):
    net.groq = lambda req, n: groq_429(req.full_url)
    net.router = lambda req, n: (time.sleep(0.05), Resp("Backup answer."))[1]
    out = []

    def student(i):
        c = app.test_client()
        out.append(chat(c, user("burst question %d" % i), tok(c)).status_code)

    th = [threading.Thread(target=student, args=(i,)) for i in range(8)]
    [t.start() for t in th]
    [t.join(30) for t in th]
    assert len(out) == 8 and set(out) <= {200, 502, 503} and out.count(200) >= 2
    assert net.count("groq") <= 4                                                 # the first 429s opened the cooldown: no storm of Groq calls


def test_the_same_message_twice_at_once_is_one_provider_attempt_chain(client, net, app):
    net.groq = lambda req, n: (time.sleep(0.3), groq_429(req.full_url))[1]
    res = []

    def go():
        c = app.test_client()
        res.append(chat(c, user("exactly the same message"), tok(c)).status_code)

    # same client address and same text: the in-flight guard answers the second one with 409
    t1, t2 = threading.Thread(target=go), threading.Thread(target=go)
    t1.start()
    time.sleep(0.05)
    t2.start()
    t1.join(30)
    t2.join(30)
    assert sorted(res) == [200, 409] and net.count("groq") == 1 and net.count("openrouter") == 1


# ---------------------------------------------------------------- 8. privacy and secrets
def test_no_key_prompt_or_history_reaches_the_log_and_the_student_never_sees_a_provider(client, net, caplog):
    secret = "MY-PRIVATE-PASSPORT-A1234567"
    net.groq = lambda req, n: groq_429(req.full_url)
    net.router = lambda req, n: http(req.full_url, 500, b'{"error":{"code":500,"message":"upstream echoed: ' + secret.encode() + b'","metadata":{"raw":"' + secret.encode() + b'"}}}')
    with caplog.at_level(logging.INFO):
        r = chat(client, {"messages": [{"role": "user", "content": "earlier PRIVATE-HISTORY"}, {"role": "assistant", "content": "ok"}, {"role": "user", "content": secret}], "profile": PROFILE})
    log = " ".join(x.getMessage() for x in caplog.records)
    for never in (GROQ_KEY, OR_KEY, "gsk_", "sk-or", secret, "PRIVATE-HISTORY", "You are Scholar AI", "Physics", "Bearer"):
        assert never not in log, never
        assert never not in r.get_data(as_text=True), never
    assert "provider=openrouter" in log and "code=provider_error" in log          # what we need to debug is there


def test_keys_are_sent_only_in_the_authorization_header_of_their_own_provider(client, net):
    net.groq = lambda req, n: http("u", 503)
    ask(client)
    g = [s for s in net.sent if s["host"] == "groq"][0]
    o = [s for s in net.sent if s["host"] == "openrouter"][0]
    assert g["auth"] == "Bearer " + GROQ_KEY and o["auth"] == "Bearer " + OR_KEY
    assert GROQ_KEY not in o["url"] + json.dumps(o["messages"]) and OR_KEY not in g["url"] + json.dumps(g["messages"]) and "key=" not in o["url"]


def test_answers_that_name_a_provider_or_model_are_not_shown_by_the_prompt_rule(net):
    from app.scholar_ai import prompts
    assert "Never say, guess or hint which AI model" in prompts.SYSTEM


# ---------------------------------------------------------------- 9. usage tracking and admin
def test_usage_is_tracked_per_provider_and_model_and_shown_to_the_admin(admin, client, net, app):
    net.groq = lambda req, n: groq_429(req.full_url) if n == 1 else Resp("Groq again.", "groq-model")
    ask(client, "first")
    with app.app_context():
        st = {p["key"]: p for p in orchestrator.admin_status()}
    g, o = st["groq"], st["openrouter"]
    assert g["configured"] and o["configured"] and g["state"] == "cooldown" and g["seconds"] > 800 and g["limit"] == 100
    gm = [m for m in g["models"] if m["model"] == "env-model"][0]
    assert gm["rl"] == 1 and gm["err"] == 1 and gm["ok"] == 0
    om = [m for m in o["models"] if m["model"] == "backup-model"][0]
    assert om["ok"] == 1 and o["used_today"] == 1 and g["used_today"] == 0
    assert g["last_error"][0] == "provider_rate_limit"
    page = admin.get("/admin/matcher").get_data(as_text=True)
    assert "AI providers" in page and "cooling down" in page and "Groq" in page and "OpenRouter" in page and "backup-model" in page
    assert GROQ_KEY not in page and OR_KEY not in page


def test_admin_accepts_free_backup_models_and_rejects_paid_ones(admin, app, net):
    page = post_settings(admin, ai_backup_models="openai/gpt-5, a/b:free", ai_backup_daily_limit="30").get_data(as_text=True)
    assert "Paid models are never accepted" in page and saved(app, "ai_backup_models") in (None, "")
    page = post_settings(admin, ai_backup_models="a/b:free, openrouter/free", ai_backup_daily_limit="30", ai_backup_enabled="yes").get_data(as_text=True)
    assert saved(app, "ai_backup_models") == "a/b:free, openrouter/free" and saved(app, "ai_backup_daily_limit") == "30"


def test_admin_can_check_the_backup_models_against_the_public_list_without_a_key(admin, net, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(ORC, "free_ids", lambda force=False: {M1})
    page = admin.post("/admin/matcher", data={"_csrf": csrf(admin, "/admin/matcher"), "action": "backup_models", "ai_backup_models": f"{M1}, {M2}"}).get_data(as_text=True)
    assert M1 + "</code>: free" in page and M2 + "</code>: not free or not listed" in page


def test_the_backup_allowance_is_read_with_a_free_read_only_call_and_lowers_our_cap(admin, net, app, monkeypatch):
    def key_call(req, timeout=None):
        assert req.full_url == ORC.KEY_URL and req.data is None                  # a plain GET, nothing spent
        r = Resp()
        r.read = lambda: json.dumps({"data": {"free_model_daily_requests": {"used": 7, "limit": 50}}}).encode()
        return r
    monkeypatch.setattr("urllib.request.urlopen", key_call)
    r = admin.post("/admin/matcher", data={"_csrf": csrf(admin, "/admin/matcher"), "action": "backup_quota"}, follow_redirects=True)
    assert "7 of 50" in r.get_data(as_text=True)
    with app.app_context():
        assert breaker.daily_cap(100, "openrouter") == 40


# ---------------------------------------------------------------- 10. the adapter itself
@pytest.mark.parametrize("status,code", [(401, "invalid_key"), (403, "invalid_key"), (402, "payment_required"), (404, "model_unavailable"), (408, "timeout"),
                                         (429, "provider_rate_limit"), (500, "provider_error"), (503, "provider_error"), (400, "provider_rejected")])
def test_openrouter_errors_map_to_safe_codes(monkeypatch, status, code):
    monkeypatch.setenv("OPENROUTER_API_KEY", OR_KEY)
    n = Net()
    n.router = lambda req, i: http(req.full_url, status)
    monkeypatch.setattr("urllib.request.urlopen", n)
    with pytest.raises(Exception) as e:
        ORC.OpenRouterProvider().complete([{"role": "user", "content": "x"}], M1)
    assert e.value.code == code and OR_KEY not in str(e.value.limits) and "Scholar AI" in e.value.message


def test_an_error_inside_a_200_response_and_timeouts_are_handled(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", OR_KEY)
    n = Net()
    monkeypatch.setattr("urllib.request.urlopen", n)
    for body, code in ((b'{"error":{"code":429,"message":"x"}}', "provider_rate_limit"), (b'{"error":{"code":502}}', "provider_error"), (b"not json", "invalid_response"), (b'{"choices":[]}', "invalid_response")):
        r = Resp()
        r.read = lambda b=body: b
        n.router = lambda req, i, r=r: r
        with pytest.raises(Exception) as e:
            ORC.OpenRouterProvider().complete([{"role": "user", "content": "x"}], M1)
        assert e.value.code == code
    n.router = lambda req, i: socket.timeout("t")
    with pytest.raises(Exception) as e:
        ORC.OpenRouterProvider().complete([{"role": "user", "content": "x"}], M1)
    assert e.value.code == "timeout"


def test_an_account_limit_is_told_apart_from_a_model_limit_and_the_reset_header_is_read(monkeypatch, clock):
    own = ORC.OpenRouterProvider._mapped(429, msg({"X-RateLimit-Limit": "50", "X-RateLimit-Remaining": "0", "X-RateLimit-Reset": str(int((time.time() + 600) * 1000))}), "")
    assert own.scope == "account" and 590 < own.retry_after < 610 and own.limit_requests == 50 and own.remaining_requests == 0
    up = ORC.OpenRouterProvider._mapped(429, msg({"Retry-After": "30"}), "")
    assert up.scope == "model" and up.retry_after == 30


# ---------------------------------------------------------------- 11. documentation and policy
def test_the_privacy_page_names_the_backup_honestly_and_promises_no_privacy_for_it(app):
    import re
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", app.test_client().get("/privacy").get_data(as_text=True)))
    for needle in ("free AI model reached through OpenRouter", "never sent to the backup", "we cannot promise that messages sent to the backup stay private",
                   "Groq processes messages under its own terms"):
        assert needle in text, needle


def test_no_other_provider_is_mentioned_in_the_application_code():
    from pathlib import Path
    word = "gem" + "ini"
    scope = list(Path("app/scholar_ai").glob("*.py")) + [Path("app/admin.py"), Path("app/templates/admin/matcher.html"), Path("app/templates/pages/privacy.html"),
                                                         Path("README.md"), Path(".env.example"), Path("docs/matcher.md")]   # (unrelated site code, e.g. AI-visit detection, is not part of Scholar AI)
    for path in scope:
        assert word not in path.read_text(errors="ignore").lower(), path
