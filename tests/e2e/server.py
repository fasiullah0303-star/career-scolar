"""A throwaway Scholar Career server for the browser tests: a fresh seeded database and a FAKE Groq provider.
Nothing here talks to the internet. The fake provider answers normally, or fails in a chosen way when the message starts with MODE:.

  python tests/e2e/server.py PORT
"""
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 5077
os.environ.update(SECRET_KEY="e2e-secret", DATABASE_PATH=tempfile.mkdtemp() + "/e2e.db", SITE_URL=f"http://127.0.0.1:{port}",
                  GROQ_API_KEY="gsk_fake_e2e_never_real", GROQ_MODEL="fake-model", TRUST_PROXY="0", APP_ENV="development")

from app import create_app  # noqa: E402
from app.scholar_ai import usage  # noqa: E402
from app.scholar_ai.provider import AIError, Provider  # noqa: E402

app = create_app({"TESTING": False})
app.test_cli_runner().invoke(args=["seed"])
with app.app_context():
    from app.db import execute
    for k, v in (("ai_hourly_ip_limit", "500"), ("ai_daily_limit", "5000")):
        execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (k, v))

FAILURES = {"model": AIError("model_unavailable", "Scholar AI is temporarily unavailable."),
            "timeout": AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True),
            "ratelimit": AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True, retry_after=40),
            "key": AIError("invalid_key", "Scholar AI is temporarily unavailable.")}


FLAKY = {}


class Fake(Provider):
    name = "fake"

    def configured(self):
        return True

    def complete(self, messages, model, max_tokens=700, timeout=12, budget=20):
        last = messages[-1]["content"]
        if last.startswith("MODE:"):
            raise FAILURES[last[5:].split()[0]]
        if last.startswith("BUSY"):          # always limited: used to show the listings fallback
            raise AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True, retry_after=40)
        if last.startswith("FLAKY"):         # limited for 2 seconds on the first call of each message, then fine: the page's one automatic retry
            n = FLAKY.get(last, 0); FLAKY[last] = n + 1
            if n == 0:
                raise AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True, retry_after=2)
            return {"text": "Recovered after the wait.", "model": model, "prompt_tokens": 1, "completion_tokens": 1}
        if last.startswith("LONGREPLY"):    # a reply well over 2000 characters, as the real model can produce
            return {"text": "Long answer. " + ("This sentence makes the answer long enough to pass two thousand characters. " * 40), "model": model, "prompt_tokens": 1, "completion_tokens": 1}
        if last.startswith("ITALIC"):
            return {"text": "Plain, *italic words* and **bold words** and a [link](http://127.0.0.1:" + str(port) + "/guides) and 2*3*4 and * not emphasis * and <script>window.__xss=1</script>\n\n* bullet one\n* bullet two", "model": model, "prompt_tokens": 1, "completion_tokens": 1}
        if last.startswith("SLOW"):
            time.sleep(6)
        time.sleep(0.3)
        return {"text": "## Answer\n- point **one**\n- point two\n\nYou asked: " + last + "\n\n<img src=x onerror=window.__xss=1>", "model": model, "prompt_tokens": 1, "completion_tokens": 1}


usage.provider = lambda: Fake()


@app.get("/__reset_breaker")   # test-only: the browser test clears the shared provider cooldown between its rate-limit scenarios
def _reset_breaker():
    from app.db import execute
    execute("DELETE FROM ai_provider_state")
    return "ok"

app.run(port=port, use_reloader=False, threaded=True)
