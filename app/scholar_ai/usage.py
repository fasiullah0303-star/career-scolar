"""Settings, usage logging and limits for Scholar AI. Counts and sizes only: never message text, never an IP address."""
import os
from datetime import timedelta

from ..db import execute, query
from ..utils import iso_utc, utcnow
from .groq_client import GroqProvider

# There is deliberately no default model: Groq retires models regularly, so a name baked into the code can silently break
# every chat. Scholar AI stays switched off until a model is chosen in Admin > Matcher (checked against Groq's live
# model list) or set in the GROQ_MODEL environment variable.
DEFAULTS = {"ai_model": "", "ai_daily_limit": "300", "ai_hourly_ip_limit": "20", "ai_enabled": "yes"}


def provider():
    return GroqProvider()


def configured():
    return provider().configured() and bool(model()) and setting("ai_enabled") == "yes"


def setting(key):
    row = query("SELECT value FROM settings WHERE key = ?", (key,), one=True)
    return (row["value"] if row and row["value"] != "" else DEFAULTS.get(key, ""))


def model():
    return setting("ai_model") or os.environ.get("GROQ_MODEL", "").strip()


def _int(key, default):
    try:
        return max(0, int(setting(key)))
    except ValueError:
        return default


def daily_limit():
    return _int("ai_daily_limit", 300)


def hourly_ip_limit():
    return _int("ai_hourly_ip_limit", 20)


def used_today():
    return query("SELECT COUNT(*) AS n FROM ai_usage_log WHERE status = 'ok' AND created_at >= ?", (iso_utc(utcnow())[:10],), one=True)["n"]


def record(status, error_code="", model_name="", prompt=0, completion=0, latency_ms=0, has_scholarship=False):
    execute("INSERT INTO ai_usage_log (created_at, provider, model, prompt_tokens, completion_tokens, latency_ms, status, error_code, has_scholarship) "
            "VALUES (?, 'groq', ?, ?, ?, ?, ?, ?, ?)",
            (iso_utc(), model_name, prompt, completion, latency_ms, status, error_code, int(bool(has_scholarship))))


def prune(days=90):
    cutoff = iso_utc(utcnow() - timedelta(days=days))
    execute("DELETE FROM ai_usage_log WHERE created_at < ?", (cutoff,))
    execute("DELETE FROM matcher_events WHERE created_at < ?", (cutoff,))
