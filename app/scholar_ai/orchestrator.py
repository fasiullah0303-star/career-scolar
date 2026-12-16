"""One Scholar AI, two providers: Groq first, the free OpenRouter models as backup.

Every answer goes through generate(). The student sees one assistant: nothing here puts a provider name, a model id or a provider
error into a response. Each provider (and each backup model) has its own cooldown in the shared database (breaker.py), so every
worker knows at once that one of them is resting, and a resting provider is not called at all.

Order for each question:  Groq  ->  free OpenRouter models (at most BACKUP_ATTEMPTS of them)  ->  one honest error (the caller then
shows the matching listings). Everything shares one deadline below Gunicorn's 60 s timeout. A rate-limited request is never retried
here: the provider is put into cooldown for the wait it asked for and the next provider is tried.

The same messages go to both providers, so the conversation history and the system instructions are identical. The only difference
is deliberate: the optional student profile is never sent to the backup (see prompts.build(profile=None) in routes.py)."""
import time

from flask import current_app

from . import breaker, openrouter_client, usage
from .groq_client import GroqProvider
from .provider import AIError

TOTAL_BUDGET = 40        # seconds for one question across all providers (Gunicorn --timeout is 60)
GROQ_ATTEMPT = 12
BACKUP_ATTEMPTS = 2      # at most this many backup models per question
BACKUP_TIMEOUT = 20
MIN_ATTEMPT = 3          # do not start an attempt with less time than this left
PROBE_TIMEOUT = 6        # the one request that checks whether a failing primary is back
FAST_MIN = 6             # the primary's timeout never drops below this (seconds) ...
FAST_FACTOR = 4          # ... and is this many times its recent typical answer time, at most GROQ_ATTEMPT
FAST_SAMPLES = 5         # needs this many recent answers before the timeout is shortened
BACKUP = "openrouter"
PRIMARY = "groq"
# cooldown seconds per failure kind when another provider can answer instead
PRIMARY_COOLDOWN = {"timeout": 10, "provider_error": 20, "network": 20, "invalid_key": 900, "model_unavailable": 900}
MODEL_COOLDOWN = {"timeout": 60, "provider_error": 120, "network": 60, "invalid_response": 120, "provider_rejected": 300, "model_unavailable": 21600}
ACCOUNT_DEFAULT_WAIT = 3600   # the free-model allowance of the whole account is used up and the provider gave no reset time
ERROR_PRIORITY = ("timeout", "provider_error", "network", "invalid_response", "provider_rejected", "model_unavailable", "payment_required", "invalid_key")


def _open(key, seconds, limit=None, remaining=None):
    """Start a cooldown for one provider or model. The breaker is a safeguard: it must never turn a provider failure into a crash."""
    try:
        return breaker.open_for(seconds, limit, remaining, key)
    except Exception as bad:
        current_app.logger.error("Scholar AI breaker could not be updated: %s", type(bad).__name__)
        return min(max(seconds or 8, 2), 60)


def _guard(fn, default):
    """Health bookkeeping is a safeguard, never a reason for a student to see an error."""
    try:
        return fn()
    except Exception as bad:
        current_app.logger.error("Scholar AI provider health could not be read or updated: %s", type(bad).__name__)
        return default


def _model_key(model):
    return f"{BACKUP}:{model}"


def availability():
    """[{key, state, seconds}] for each provider that can be used: state is ok | cooldown | reserve | cap."""
    out = []
    g = breaker.blocked(PRIMARY)
    probe = _guard(lambda: breaker.probing(PRIMARY), 0) if usage.backup() else 0
    if g:
        out.append({"key": PRIMARY, "state": g[1], "seconds": g[0]})
    elif probe:   # a single request is checking whether the primary is back: everyone else is served by the backup meanwhile
        out.append({"key": PRIMARY, "state": "cooldown", "seconds": probe, "probe": True})
    elif usage.used_today(PRIMARY) >= breaker.daily_cap(usage.daily_limit(), PRIMARY):
        out.append({"key": PRIMARY, "state": "cap", "seconds": 0})
    else:
        out.append({"key": PRIMARY, "state": "ok", "seconds": 0})
    if usage.backup():
        b = breaker.blocked(BACKUP)
        if b:
            out.append({"key": BACKUP, "state": b[1], "seconds": b[0]})
        elif usage.used_today(BACKUP) >= breaker.daily_cap(usage.backup_daily_limit(), BACKUP):
            out.append({"key": BACKUP, "state": "cap", "seconds": 0})
        else:
            waits = [breaker.blocked(_model_key(m)) for m in usage.backup_models()]
            if all(waits):
                out.append({"key": BACKUP, "state": "cooldown", "seconds": min(w[0] for w in waits)})
            else:
                out.append({"key": BACKUP, "state": "ok", "seconds": 0})
    if out[0].get("probe") and not any(a["key"] == BACKUP and a["state"] == "ok" for a in out):
        out[0] = {"key": PRIMARY, "state": "ok", "seconds": 0}   # nobody else can answer, so the primary is tried even while one request checks it
    return out


def gate():
    """None when at least one provider can be asked now. Otherwise ("daily_limit", 0) when every provider has used its own daily cap,
    or (seconds, why) for the soonest provider that is only resting."""
    av = availability()
    if any(a["state"] == "ok" for a in av):
        return None
    resting = [a for a in av if a["state"] in ("cooldown", "reserve")]
    if not resting:
        return "daily_limit", 0
    best = min(resting, key=lambda a: a["seconds"])
    return best["seconds"], best["state"]


def typical_ms(provider=PRIMARY):
    """Median answer time of the last few successful answers of this provider in the last half hour (None with too few)."""
    from ..db import query
    from datetime import timedelta
    from ..utils import iso_utc, utcnow
    rows = query("SELECT latency_ms FROM ai_usage_log WHERE provider = ? AND status = 'ok' AND created_at >= ? ORDER BY id DESC LIMIT 20",
                 (provider, iso_utc(utcnow() - timedelta(minutes=30))))
    ms = sorted(r["latency_ms"] for r in rows)
    return ms[len(ms) // 2] if len(ms) >= FAST_SAMPLES else None


def primary_timeout():
    """Seconds the primary may take when a backup can answer instead: shorter than the fixed limit when the primary has been answering fast."""
    typical = typical_ms()
    if typical is None:
        return min(GROQ_ATTEMPT, TOTAL_BUDGET)
    return min(GROQ_ATTEMPT, TOTAL_BUDGET, max(FAST_MIN, FAST_FACTOR * typical / 1000))


def _attempt(name, model, call, has_scholarship):
    """One provider call. Returns (out, None) or (None, AIError). Logs and records the failure: never the prompt, the history or a key."""
    t = time.monotonic()
    try:
        out = call()
        out.setdefault("provider", name)
        return out, None
    except AIError as exc:
        ms = int((time.monotonic() - t) * 1000)
        current_app.logger.warning("Scholar AI provider error provider=%s code=%s model=%s ms=%s limits=[%s]", name, exc.code, model, ms, exc.limits)
        usage.record("error", exc.code, model, latency_ms=ms, has_scholarship=has_scholarship, provider=name)
        return None, exc


def generate(messages, backup_messages, max_tokens, has_scholarship=False):
    """The answer dict (text, model, tokens, provider, ...) or one AIError. `backup_messages` is what the backup may see (no profile)."""
    deadline = time.monotonic() + TOTAL_BUDGET
    av = {a["key"]: a for a in availability()}
    backup = usage.backup()
    backup_ok = bool(backup) and av.get(BACKUP, {}).get("state") == "ok"
    errors, attempts, out = [], 0, None

    # After failures in a row only one request (across all workers) checks whether the primary is back; the others go straight to the backup.
    # With no usable backup everyone may call the primary: there is nobody else to ask.
    if av[PRIMARY]["state"] == "ok" and (not backup_ok or _guard(lambda: breaker.claim_probe(PRIMARY), True)):
        primary = usage.provider()
        model = usage.model()
        kw = {"max_tokens": max_tokens}
        if backup_ok and isinstance(primary, GroqProvider):   # a backup can answer: fail over at once instead of retrying and waiting here
            wait = PROBE_TIMEOUT if _guard(lambda: breaker.probing(PRIMARY), 0) else primary_timeout()
            kw.update(retries=0, timeout=wait, budget=wait)
        attempts += 1
        out, exc = _attempt(PRIMARY, model, lambda: primary.complete(messages, model, **kw), has_scholarship)
        if exc:
            errors.append(exc)
            if exc.code == "provider_rate_limit":
                exc.retry_after = _open(PRIMARY, exc.retry_after, exc.limit_requests, exc.remaining_requests)
            elif backup and exc.code in ("timeout", "provider_error", "network"):   # slow or down: rest longer for every failure in a row
                _guard(lambda: breaker.escalate(PRIMARY_COOLDOWN[exc.code], PRIMARY), None)
            elif backup and exc.code in PRIMARY_COOLDOWN:
                _open(PRIMARY, PRIMARY_COOLDOWN[exc.code])
        else:
            _guard(lambda: breaker.recovered(PRIMARY), None)

    if out is None and backup_ok:
        tried = 0
        for model in usage.backup_models():
            left = deadline - time.monotonic()
            if tried >= BACKUP_ATTEMPTS or left < MIN_ATTEMPT:
                break
            if breaker.blocked(_model_key(model)):
                continue
            if not openrouter_client.usable(model):   # not listed as free right now: never called, checked again in an hour
                _open(_model_key(model), 3600)
                continue
            tried += 1
            attempts += 1
            out, exc = _attempt(BACKUP, model, lambda m=model: backup.complete(backup_messages, m, max_tokens=max_tokens, timeout=min(BACKUP_TIMEOUT, left)), has_scholarship)
            if not exc:
                break
            errors.append(exc)
            if exc.code == "provider_rate_limit":
                if getattr(exc, "scope", "") == "account":   # the free allowance of the whole account: another free model will not help
                    exc.retry_after = _open(BACKUP, exc.retry_after or ACCOUNT_DEFAULT_WAIT, exc.limit_requests, exc.remaining_requests)
                    break
                exc.retry_after = _open(_model_key(model), exc.retry_after or 60)
            elif exc.code in ("invalid_key", "payment_required"):   # never answered by paying, never retried with a rejected key
                _open(BACKUP, 3600 if exc.code == "payment_required" else 900)
                break
            elif exc.code in MODEL_COOLDOWN:
                _open(_model_key(model), MODEL_COOLDOWN[exc.code])

    if out is not None:
        return out
    raise _final(errors, attempts, av)


def _final(errors, attempts, av):
    """The one error the caller sees. A rate limit wins (with the soonest wait of any provider); otherwise the most useful other error."""
    if not errors:   # every provider was resting by the time we looked (another worker started a cooldown a moment ago)
        waits = [a["seconds"] for a in av.values() if a["seconds"]]
        err = AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True, retry_after=min(waits) if waits else 60)
        err.recorded = False
        return err
    rate = [e for e in errors if e.code == "provider_rate_limit"]
    if rate:
        err = min(rate, key=lambda e: e.retry_after if e.retry_after is not None else 60)
    else:
        err = sorted(errors, key=lambda e: ERROR_PRIORITY.index(e.code) if e.code in ERROR_PRIORITY else -1)[0]
        if err.code == "payment_required":   # an internal state: students only ever see "temporarily unavailable"
            err = AIError("model_unavailable", "Scholar AI is temporarily unavailable.")
    err.recorded = True
    return err


def refresh_backup_quota():
    """Admin button: read the free-model allowance of the backup key (a read-only, free call) and remember it for the daily cap."""
    status = usage.backup().key_status() if usage.backup() else None
    if status and status["limit"] is not None:
        remaining = max(0, status["limit"] - status["used"]) if status["used"] is not None else None
        breaker.observe(status["limit"], remaining, BACKUP)
    return status


def admin_status():
    """Everything the admin page shows about both providers: configuration, cooldown, quota, and today / 30 days of usage per model."""
    from ..db import query
    from datetime import timedelta

    from ..utils import iso_utc, utcnow
    day = iso_utc(utcnow())[:10]
    month = iso_utc(utcnow() - timedelta(days=30))
    sql = ("SELECT provider, model, SUM(status = 'ok') AS ok, SUM(status = 'error') AS err, SUM(error_code = 'provider_rate_limit') AS rl, "
           "SUM(status = 'limited') AS paused, AVG(CASE WHEN status IN ('ok', 'error') THEN latency_ms END) AS ms "
           "FROM ai_usage_log WHERE created_at >= ? GROUP BY provider, model")
    today = {(r["provider"], r["model"]): r for r in query(sql, (day,))}
    last30 = {(r["provider"], r["model"]): r for r in query(sql, (month,))}
    state = {r["provider"]: r for r in breaker.rows()}
    av = {a["key"]: a for a in availability()}
    out = []
    for key, role in ((PRIMARY, "Primary"), (BACKUP, "Backup (free models only)")):
        configured = usage.provider().configured() if key == PRIMARY else bool(usage.backup())
        row = state.get(key)
        a = av.get(key)
        models = [usage.model()] if key == PRIMARY else usage.backup_models()
        seen = {m for (p, m) in list(today) + list(last30) if p == key and m}
        entries = []
        for m in list(dict.fromkeys(models + sorted(seen))):
            t, l = today.get((key, m)), last30.get((key, m))
            cool = breaker.blocked(_model_key(m)) if key == BACKUP else None
            entries.append({"model": m, "configured": m in models,
                            "ok": int(t["ok"] or 0) if t else 0, "err": int(t["err"] or 0) if t else 0, "rl": int(t["rl"] or 0) if t else 0,
                            "ms": int(t["ms"]) if t and t["ms"] is not None else None,
                            "ok30": int(l["ok"] or 0) if l else 0, "err30": int(l["err"] or 0) if l else 0, "rl30": int(l["rl"] or 0) if l else 0,
                            "cooldown": cool[0] if cool else 0})
        last = query("SELECT error_code, created_at FROM ai_usage_log WHERE provider = ? AND status = 'error' ORDER BY id DESC LIMIT 1", (key,), one=True)
        paused = sum(int(r["paused"] or 0) for (p, _m), r in today.items() if p == key)
        out.append({"key": key, "role": role, "configured": configured, "state": a["state"] if a else ("off" if not configured else "ok"),
                    "seconds": a["seconds"] if a else 0, "limit": row["limit_requests"] if row else None,
                    "remaining": row["remaining_requests"] if row else None, "used_today": usage.used_today(key),
                    "cap": breaker.daily_cap(usage.daily_limit() if key == PRIMARY else usage.backup_daily_limit(), key),
                    "fails": _guard(lambda: breaker.fails(key), 0), "models": entries, "last_error": (last["error_code"], last["created_at"]) if last else None, "paused": paused})
    return out
