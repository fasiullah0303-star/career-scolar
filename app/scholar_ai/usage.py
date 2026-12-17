"""Settings, usage logging and limits for Scholar AI. Counts and sizes only: never message text, never an IP address."""
import os
from datetime import timedelta

from ..db import execute, get_db, query
from ..utils import iso_utc, utcnow
from . import openrouter_client
from .groq_client import GroqProvider

# There is deliberately no default model: Groq retires models regularly, so a name baked into the code can silently break
# every chat. Scholar AI stays switched off until a model is chosen in Admin > Matcher (checked against Groq's live
# model list) or set in the GROQ_MODEL environment variable.
DEFAULTS = {"ai_model": "", "ai_daily_limit": "300", "ai_hourly_ip_limit": "20", "ai_enabled": "yes",
            "ai_backup_models": "", "ai_backup_daily_limit": "40", "ai_backup_enabled": "yes", "matcher_discover": "no",
            "data_retention_days": "90", "chat_retention_days": "180"}
RETENTION_RANGE = (30, 730)   # server-side usage counts: never kept for less than a month, never longer than two years
PRUNE_BATCH = 2000            # rows deleted per statement, so a cleanup never holds the database for long


def provider():
    return GroqProvider()


def backup_models():
    """The ordered FREE backup models: the admin setting, else the OPENROUTER_MODELS variable. Anything that is not free is dropped."""
    return openrouter_client.parse_models(setting("ai_backup_models") or os.environ.get("OPENROUTER_MODELS", ""))


def backup():
    """The free backup provider, or None when it is off, has no key or has no free model configured."""
    p = openrouter_client.OpenRouterProvider()
    return p if (p.configured() and setting("ai_backup_enabled") != "no" and backup_models()) else None


def backup_daily_limit():
    return _int("ai_backup_daily_limit", 40)


def configured():
    return provider().configured() and bool(model()) and setting("ai_enabled") == "yes"


def blockers():
    """Why Scholar AI is off, one entry per missing requirement ([] when it is on). Names only, never a secret value."""
    out = []
    if not provider().configured():
        out.append("GROQ_API_KEY is not set in the server environment (set it in the hosting service's variables, then restart).")
    if not model():
        out.append("No model is chosen: pick one in Admin > Matcher (\"Check available models\") or set GROQ_MODEL.")
    if setting("ai_enabled") != "yes":
        out.append("The \"Scholar AI enabled\" setting in Admin > Matcher is switched off.")
    return out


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


def used_today(provider=None):
    """Answers given today (UTC day), all providers or one."""
    if provider:
        return query("SELECT COUNT(*) AS n FROM ai_usage_log WHERE status = 'ok' AND provider = ? AND created_at >= ?", (provider, iso_utc(utcnow())[:10]), one=True)["n"]
    return query("SELECT COUNT(*) AS n FROM ai_usage_log WHERE status = 'ok' AND created_at >= ?", (iso_utc(utcnow())[:10],), one=True)["n"]


def record(status, error_code="", model_name="", prompt=0, completion=0, latency_ms=0, has_scholarship=False, provider="groq"):
    execute("INSERT INTO ai_usage_log (created_at, provider, model, prompt_tokens, completion_tokens, latency_ms, status, error_code, has_scholarship) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (iso_utc(), provider, model_name, prompt, completion, latency_ms, status, error_code, int(bool(has_scholarship))))


def retention_days():
    """How long usage counts are kept on the server (days). Admin-configurable, clamped to RETENTION_RANGE."""
    lo, hi = RETENTION_RANGE
    return max(lo, min(hi, _int("data_retention_days", 90) or 90))


def chat_retention_days():
    """Browser-side housekeeping: conversations unused for this many days are removed from the visitor's own browser. 0 = never."""
    v = _int("chat_retention_days", 180)
    return 0 if v == 0 else max(RETENTION_RANGE[0], min(RETENTION_RANGE[1], v))


def prune(days=None, dry_run=False):
    """Delete usage counts older than the retention period, in small batches. Only ai_usage_log and matcher_events: no listing,
    no admin data, no student content exists in these tables. Returns {table: rows deleted (or that would be)}."""
    cutoff = iso_utc(utcnow() - timedelta(days=days if days is not None else retention_days()))
    out = {}
    for table in ("ai_usage_log", "matcher_events"):
        if dry_run:
            out[table] = query(f"SELECT COUNT(*) AS n FROM {table} WHERE created_at < ?", (cutoff,), one=True)["n"]
            continue
        total = 0
        while True:
            db = get_db()
            cur = db.execute(f"DELETE FROM {table} WHERE id IN (SELECT id FROM {table} WHERE created_at < ? LIMIT {PRUNE_BATCH})", (cutoff,))
            db.commit()
            total += cur.rowcount
            if cur.rowcount < PRUNE_BATCH:
                break
        out[table] = total
    return out


def prune_if_due():
    """At most one cleanup per day, run by whichever request notices it is due. It can never break that request."""
    try:
        today = iso_utc()[:10]
        if setting("matcher_last_prune") == today:
            return
        execute("INSERT INTO settings (key, value) VALUES ('matcher_last_prune', ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (today,))
        prune()
        # the rate-limit records hold an IP address: the privacy page promises they go within a few days, so this must not wait for a manual job
        execute("DELETE FROM rate_events WHERE at < ?", (iso_utc(utcnow() - timedelta(days=2)),))
    except Exception:   # housekeeping only
        pass
