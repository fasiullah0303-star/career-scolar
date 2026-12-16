"""Provider-aware circuit breaker for Scholar AI, shared by every Gunicorn worker through one row in the database.

What the provider (Groq) documents, and what this module relies on:
  * A 429 carries `Retry-After` (seconds) = how long to wait before another request. That is the only wait we act on.
  * `x-ratelimit-limit-requests` / `x-ratelimit-remaining-requests` are the daily request allowance and what is left of it.
It does NOT promise when a quota "resets", so no reset time is ever shown to students: only the provider's Retry-After, as "about".

While the breaker is open no request is sent to the provider at all (a rejected request is wasted work, and a loop of retries
could keep a limit from recovering). Visitors get an honest message plus the matching listings from our own database.
The state lives in SQLite (WAL) on the same volume for every worker of this service. Separate machines with separate volumes
would each keep their own copy; Railway volumes are attached to one instance, so one service instance is the supported setup."""
import math
import time

from ..db import execute, query
from ..utils import iso_utc

PROVIDER = "groq"
MAX_BLOCK = 86400          # never trust a wait of more than a day
APP_SHARE = 0.8            # our own daily cap: this share of the provider's reported daily allowance (the rest is a reserve)
RESERVE_MIN = 3            # keep at least this many provider requests unused
RESERVE_SHARE = 0.1        # ... or this share of the allowance, whichever is larger
RESERVE_TTL = 900          # a "nearly used up" reading is trusted for this long (seconds), then one request is let through to re-read it
DEFAULT_WAIT = 10          # when a 429 carries no Retry-After
now = time.time


def _row(provider=PROVIDER):
    return query("SELECT * FROM ai_provider_state WHERE provider = ?", (provider,), one=True)


def rows():
    """Every stored state row (the primary provider, the backup provider and each backup model), for the admin page."""
    return query("SELECT * FROM ai_provider_state ORDER BY provider")


def _upsert(provider=PROVIDER, **cols):
    names = ["provider", "updated_at"] + list(cols)
    vals = [provider, iso_utc()] + list(cols.values())
    sets = ", ".join(f"{c} = excluded.{c}" for c in names[1:])
    execute(f"INSERT INTO ai_provider_state ({', '.join(names)}) VALUES ({', '.join('?' * len(names))}) ON CONFLICT(provider) DO UPDATE SET {sets}", vals)


def open_for(retry_after, limit=None, remaining=None, provider=PROVIDER):
    """A request was rejected with a rate limit: stop sending requests for the time the provider asked (never shorter than the
    wait already running, never longer than a day). Returns the seconds the block lasts."""
    wait = float(retry_after) if retry_after is not None and retry_after >= 0 else DEFAULT_WAIT
    wait = min(max(wait, 2.0), MAX_BLOCK)
    until = now() + wait
    execute("INSERT INTO ai_provider_state (provider, blocked_until, retry_after, updated_at) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(provider) DO UPDATE SET blocked_until = MAX(blocked_until, excluded.blocked_until), retry_after = excluded.retry_after, updated_at = excluded.updated_at",
            (provider, until, wait, iso_utc()))
    if limit is not None:
        observe(limit, None, provider)   # the allowance itself; the "remaining 0" of a rejection is deliberately not kept: the wait above covers it
    return wait


def observe(limit, remaining, provider=PROVIDER):
    """The provider's own request allowance, read from a response header. Whole numbers only."""
    if limit is None and remaining is None:
        return
    row = _row(provider)
    _upsert(provider, limit_requests=limit if limit is not None else (row["limit_requests"] if row else None),
            remaining_requests=remaining if remaining is not None else (row["remaining_requests"] if row else None), seen_at=now())


def reserve(limit):
    return max(RESERVE_MIN, math.ceil(limit * RESERVE_SHARE)) if limit else 0


def blocked(provider=PROVIDER):
    """None when requests may go to the provider, else (seconds_left, why) with why 'cooldown' (a 429 wait is running) or
    'reserve' (the provider's allowance is almost used up, so the last few requests are kept back)."""
    row = _row(provider)
    if not row:
        return None
    t = now()
    if row["blocked_until"] and row["blocked_until"] > t:
        return max(1, math.ceil(row["blocked_until"] - t)), "cooldown"
    lim, rem = row["limit_requests"], row["remaining_requests"]
    if lim and rem is not None and rem <= reserve(lim) and t - row["seen_at"] < RESERVE_TTL:
        return max(1, math.ceil(RESERVE_TTL - (t - row["seen_at"]))), "reserve"
    return None


def daily_cap(admin_limit, provider=PROVIDER):
    """The admin's daily limit, lowered to a safe share of the provider's own daily allowance once the provider has reported it."""
    row = _row(provider)
    lim = row["limit_requests"] if row else None
    return min(admin_limit, max(1, int(lim * APP_SHARE))) if lim else admin_limit


def wait_text(seconds):
    """'about 15 minutes' from the provider's own wait. Never a reset time."""
    if seconds <= 90:
        return "in a minute"
    if seconds < 7200:
        return f"in about {math.ceil(seconds / 60)} minutes"
    return f"in about {math.ceil(seconds / 3600)} hours"


def message(seconds, why="cooldown"):
    """What a student reads. No provider name, code, quota figures or organisation details."""
    if why == "reserve":
        return f"Scholar AI is limiting questions for a while to stay within its daily allowance. Please try again {wait_text(seconds)}."
    if seconds <= 90:
        return "Scholar AI is busy right now. Please try again in a minute."
    return f"Scholar AI has reached its usage limit for now. Please try again {wait_text(seconds)}."
