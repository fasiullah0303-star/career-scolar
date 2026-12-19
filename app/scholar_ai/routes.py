"""POST /scholarship-matcher/api/ai/chat: validates, limits, calls the provider, logs size only."""
import os
import re
import threading
import time

from flask import Blueprint, current_app, jsonify, request

from .. import opportunities as O
from ..db import query
from ..matcher.validators import validate_profile
from ..security import client_ip, rate_limited
from . import breaker, language, orchestrator, prompts, retrieval, usage
from .provider import AIError

bp = Blueprint("scholar_ai", __name__, url_prefix="/scholarship-matcher/api/ai")

MAX_MESSAGE = 2000     # characters in one message
MAX_TURNS = 12         # messages of the active conversation sent with a request
MAX_TOTAL = 8000       # characters of conversation sent with a request (about 2,000 tokens: provider limits count tokens per minute); the oldest messages are dropped first, the chat never ends

# At most this many AI calls run at the same time in one server process. Gunicorn runs a few worker threads per process
# (see the Procfile); AI calls are slow, so without a cap a burst of chats could use every thread and stall the whole site.
# Extra requests wait up to SLOT_WAIT seconds for a free slot and are then told the assistant is busy. Nothing is queued.
_cap = os.environ.get("AI_MAX_CONCURRENT", "2").strip()
MAX_CONCURRENT = int(_cap) if _cap.isdigit() and int(_cap) >= 1 else 2
SLOT_WAIT = 3
_slots = threading.BoundedSemaphore(MAX_CONCURRENT)

# The same visitor sending the same message while its answer is still being written (a double click, a second tab) must not
# become a second provider request: it would use the free quota twice and trigger the provider's rate limit.
# One visitor cannot start a new answer more often than this (seconds): a held-down Enter key or a script would otherwise use the
# shared provider quota for everyone. The page never sends faster than this, so students do not notice it.
MIN_INTERVAL = 1.5
_last_start = {}
_inflight = {}
_inflight_lock = threading.Lock()
INFLIGHT_TTL = 45


def _claim(key):
    now = time.monotonic()
    with _inflight_lock:
        for k in [k for k, t in _inflight.items() if now - t > INFLIGHT_TTL]:
            del _inflight[k]
        if key in _inflight:
            return False
        _inflight[key] = now
        return True


def _too_fast(ip):
    now = time.monotonic()
    with _inflight_lock:
        for k in [k for k, t in _last_start.items() if now - t > 60]:
            del _last_start[k]
        if MIN_INTERVAL and now - _last_start.get(ip, -999) < MIN_INTERVAL:
            return True
        _last_start[ip] = now
        return False


RETRYABLE_FALLBACK = ("provider_rate_limit", "timeout", "provider_error", "network", "busy")


def _fallback(records, latest, site, seconds=60):
    """While the AI cannot answer, never leave the student with nothing: the listings for this question when they are known,
    otherwise our listing and matcher pages. All from our own database and site; no model is involved. Fixed English wording.
    `seconds` is the wait the provider asked for (see breaker.wait_text); it is never presented as a reset time."""
    label, note = language.footer_parts("en")
    if records:
        lines = ["Scholar AI cannot write an explanation right now, but these are the matching listings from Scholar Career:", ""]
        lines += retrieval.links_footer(records, site, label) + ["", note]
    else:
        base = (site or "").rstrip("/")
        lines = ["Scholar AI cannot answer this right now. Meanwhile you can use Scholar Career directly:", "",
                 f"- All scholarships: {base}/scholarships", f"- Scholarship Matcher: {base}/scholarship-matcher"]
    lines += ["", f"You can send your question again {breaker.wait_text(seconds)}."]
    return "\n".join(lines)


def _paused(sec, why, records, latest, state, status=503):
    """The provider is cooling down or nearly out of allowance: answer at once, without calling it."""
    usage.record("limited", why)
    resp = jsonify(error=breaker.message(sec, why), code="provider_rate_limit", retry_after=int(sec),
                   fallback=_fallback(records, latest, current_app.config.get("SITE_URL", ""), sec), state=state)
    resp.status_code = status
    resp.headers["Retry-After"] = str(int(sec))
    return resp


def _release(key):
    with _inflight_lock:
        _inflight.pop(key, None)



HISTORY_CLIP = 6000    # characters kept of one OLDER message; a normal AI reply (max_tokens 1400) is far shorter


def parse_messages(raw):
    """(messages, error).

    Only the student's LATEST message is validated against MAX_MESSAGE. Earlier messages (including the assistant's own,
    often long, replies) are history: they are never refused for their length. History is kept in order, malformed
    entries are dropped, neighbours with the same role are merged, and when the chat is too long the OLDEST whole
    messages are dropped first. The result always starts with a student message and ends with the latest student message."""
    if not isinstance(raw, list) or not raw:
        return None, "Write a message first."
    items = []
    for m in raw[-MAX_TURNS:]:
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") or not isinstance(m.get("content"), str):
            return None, "That conversation could not be read."
        text = m["content"].strip()
        if text:
            items.append({"role": m["role"], "content": text})
    if not items or items[-1]["role"] != "user":
        return None, "Write a message first."
    latest = items.pop()
    if len(latest["content"]) > MAX_MESSAGE:
        return None, f"Please keep your message under {MAX_MESSAGE} characters (it is {len(latest['content'])} now)."
    msgs = []
    for m in items:   # history: clip absurd sizes (only a hand-made request has them), merge same-role neighbours
        text = m["content"] if len(m["content"]) <= HISTORY_CLIP else m["content"][:HISTORY_CLIP].rsplit(" ", 1)[0] + " ..."
        if msgs and msgs[-1]["role"] == m["role"]:
            msgs[-1]["content"] += "\n\n" + text
        else:
            msgs.append({"role": m["role"], "content": text})
    if msgs and msgs[-1]["role"] == "user":      # the student wrote twice in a row (an earlier answer failed): one message
        latest["content"] = msgs.pop()["content"] + "\n\n" + latest["content"]
        if len(latest["content"]) > MAX_MESSAGE * 2:
            latest["content"] = latest["content"][-MAX_MESSAGE * 2:]
    msgs.append(latest)
    while len(msgs) > 1 and sum(len(m["content"]) for m in msgs) > MAX_TOTAL:
        msgs.pop(0)   # a long chat loses its oldest messages instead of being refused
    while len(msgs) > 1 and msgs[0]["role"] != "user":
        msgs.pop(0)   # the history sent must start with a student message
    return msgs, None


@bp.get("/status")
def status():
    return jsonify(ready=usage.configured())


@bp.post("/chat")
def chat():
    body = request.get_json(silent=True)
    body = body if isinstance(body, dict) else {}
    messages, err = parse_messages(body.get("messages"))
    if err:
        return jsonify(error=err), 400
    if not usage.configured():
        usage.record("not_configured", "not_configured")
        return jsonify(error="Scholar AI is not switched on yet. Please check back soon."), 503
    if rate_limited("ai_chat", usage.hourly_ip_limit(), 60, record=False):
        usage.record("limited", "ip_limit")
        return jsonify(error="You have sent many messages. Please wait a while and try again."), 429

    scholarship = None
    sid = body.get("scholarship_id")
    if sid is not None:
        row = query("SELECT * FROM opportunities WHERE id = ? AND kind = 'scholarship' AND status = 'published'", (sid,), one=True) if isinstance(sid, int) and not isinstance(sid, bool) else None
        if not row:
            return jsonify(error="That scholarship could not be found."), 400
        scholarship = O.enrich(row)
    profile = None
    if body.get("profile") is not None:
        profile, _errors = validate_profile(body.get("profile"))  # whitelisted fields only; invalid values are dropped

    latest = messages[-1]["content"]
    users = [m["content"] for m in messages if m["role"] == "user"]
    shown, focus = _state(body)
    search_text = focus_text = hint = None
    clarify = False
    records, new_shown, new_focus = [], shown, focus
    if scholarship:
        new_focus = scholarship["id"]
    else:
        ids, ambiguous = retrieval.resolve(latest, shown, focus)
        if retrieval.is_search(latest, users[:-1]):
            wants = retrieval.read_wants(users[-(retrieval.HISTORY_USER_TURNS + 1):])
            records, _notes = retrieval.search(wants, profile)
            search_text = retrieval.search_block(records, wants)
            new_shown = [o["id"] for o in records]
            new_focus = new_shown[0] if len(new_shown) == 1 else None
        elif ambiguous:
            clarify = True
        elif ids:
            records = retrieval.by_ids(ids, profile)
            if records:
                focus_text = retrieval.focus_block(records)
                new_focus = records[0]["id"] if len(records) == 1 else None
            else:
                clarify = "none"
        elif not shown and retrieval.has_ordinal(latest):
            clarify = "none"
        else:
            hint = _hint(latest, len(messages))

    site_url = current_app.config.get("SITE_URL", "")
    state = {"shown": new_shown, "focus": new_focus}
    gate = orchestrator.gate() if usage.used_today() < usage.daily_limit() else ("daily_limit", 0)   # shared by every worker: a resting provider is not called
    if gate:
        if gate[0] == "daily_limit":   # the admin's limit, or the safe cap of every provider (a share of what each reports) is used up
            usage.record("limited", "daily_limit")
            return jsonify(error="Scholar AI has reached its daily limit. Please try again tomorrow.", code="daily_limit",
                           fallback=_fallback(records, latest, site_url, 3600), state=state), 429
        return _paused(gate[0], gate[1], records, latest, state)
    if _too_fast(client_ip()):
        return jsonify(error="You are sending messages very quickly. Please wait a second and try again.", code="too_fast", retry_after=2), 429
    claim = (client_ip(), hash(latest))
    if not _claim(claim):
        return jsonify(error="Scholar AI is already answering that message. Please wait a moment.", code="duplicate"), 409
    if not _slots.acquire(timeout=SLOT_WAIT):
        _release(claim)
        usage.record("limited", "busy")
        return jsonify(error="Scholar AI is busy answering other students. Please try again in a moment.", code="busy", retry_after=3,
                       fallback=_fallback(records, latest, site_url, 3), state=state), 503
    try:
        rate_limited("ai_chat", usage.hourly_ip_limit(), 60)   # counts against this visitor only once a slot was really used
        started = time.monotonic()
        model = usage.model()
        prompt = prompts.build(scholarship, profile, len(messages) - 1, search_text, focus_text, hint, clarify)
        # The backup (free models run by other companies) never receives the optional student profile: same instructions, same history, no profile.
        backup_prompt = prompts.build(scholarship, None, len(messages) - 1, search_text, focus_text, hint, clarify) if profile else prompt
        out = orchestrator.generate([{"role": "system", "content": prompt}] + messages, [{"role": "system", "content": backup_prompt}] + messages,
                                    _max_tokens(latest, search_text, focus_text, scholarship), bool(scholarship))
    except AIError as exc:
        if not getattr(exc, "recorded", False):   # the orchestrator already logged and recorded every provider attempt
            current_app.logger.warning("Scholar AI provider error code=%s model=%s ms=%s limits=[%s]", exc.code, model, int((time.monotonic() - started) * 1000), exc.limits)   # no prompt, no message, no key
            usage.record("error", exc.code, model, latency_ms=int((time.monotonic() - started) * 1000), has_scholarship=bool(scholarship))
        extra, message = {}, exc.message
        if exc.code == "provider_rate_limit":
            wait = min(max(exc.retry_after if exc.retry_after is not None else 8, 2), breaker.MAX_BLOCK)
            extra["retry_after"] = int(wait)   # the provider's own wait; the page counts down and retries once only when it is short
            message = breaker.message(wait)
        if exc.code in RETRYABLE_FALLBACK:
            extra["fallback"] = _fallback(records, latest, site_url, extra.get("retry_after", 60))
            extra["state"] = state
        return jsonify(error=message, code=exc.code, **extra), (503 if exc.code in ("invalid_key", "not_configured", "model_unavailable") else 502)
    except Exception as exc:   # a bug or an unexpected provider failure: a safe message, the class name only (never the content) in the log
        current_app.logger.error("Scholar AI unexpected error: %s", type(exc).__name__)
        usage.record("error", "unexpected", model, latency_ms=int((time.monotonic() - started) * 1000), has_scholarship=bool(scholarship))
        return jsonify(error="Scholar AI had a problem. Please try again.", code="unexpected"), 502
    finally:
        _slots.release()
        _release(claim)
    usage.prune_if_due()
    served_by = out.get("provider", "groq")
    try:
        breaker.observe(out.get("limit_requests"), out.get("remaining_requests"), served_by)   # the provider's own allowance, whole numbers
    except Exception as bad:
        current_app.logger.error("Scholar AI breaker could not be updated: %s", type(bad).__name__)
    usage.record("ok", "", out["model"], out["prompt_tokens"], out["completion_tokens"], int((time.monotonic() - started) * 1000), bool(scholarship), served_by)
    text = _drop_repeated_intro(out["text"], len(messages) > 1)
    if out.get("truncated"):
        text = text.rstrip() + "\n\n(This answer was cut short. Send \"continue\" and I will carry on.)"
    site = current_app.config.get("SITE_URL", "")
    text = _guard(text, records, scholarship, site)
    reply = _with_source(text, scholarship, latest)
    if records:
        label, note = language.footer_parts(language.footer_language(latest, text))
        lines = retrieval.links_footer(records, site, label)
        if not language.has_reminder(reply):
            lines.append(note)
        reply = reply.rstrip() + "\n\n" + "\n".join(lines)
    return jsonify(reply=reply, state={"shown": new_shown, "focus": new_focus})


def _max_tokens(latest, search_text, focus_text, scholarship):
    """Short, plain questions need short answers: asking the provider for fewer tokens leaves more of the per-minute quota for others.
    Listings and scholarship questions keep the full 1,400 (a cut answer can be continued with "continue")."""
    if search_text or focus_text or scholarship or len(latest) > 160:
        return 1400
    return 800


def _state(body):
    """The listing ids the chat showed earlier and the one discussed last, as the browser kept them. Anything that is not a
    plain list of integers is ignored; the ids are only ever looked up (published scholarships), never trusted."""
    raw = body.get("shown")
    shown = [i for i in raw if isinstance(i, int) and not isinstance(i, bool)][:retrieval.MAX_RESULTS] if isinstance(raw, list) else []
    f = body.get("focus")
    return shown, (f if isinstance(f, int) and not isinstance(f, bool) else None)


_GREETING = re.compile(r"^\s*(?:hi+|hello+|hey+|salam|salaam|assalam[\w ]*|assalamu[\w ]*|aoa|namaste|good (?:morning|evening|afternoon)|how are you|kaise ho|kese ho|kya hal|kia hal)\b[^\n]{0,40}$", re.I)
_WORRY = re.compile(r"\b(?:stress\w*|worried|worry|anxious|anxiety|scared|afraid|depress\w*|hopeless|overwhelm\w*|tension|pareshan|dar lag|ghabra\w*|nervous)\b", re.I)


def _hint(text, n_messages):
    if _WORRY.search(text):
        return "worry"
    if _GREETING.match(text) and len(text.split()) <= 7:
        return "greeting"
    return None


def _guard(text, records, scholarship, site):
    """Last line of defence on what the model wrote: no instruction text, no key-shaped strings, and no web address that is not an
    official link of a listing in this very answer."""
    if prompts.CANARY in text or re.search(r"\bgsk_[A-Za-z0-9]{8,}", text) or "RULES YOU MUST FOLLOW" in text.upper():
        return "I can't share that, but I'm happy to help with scholarships, applications and studying abroad."
    allowed = retrieval.allowed_urls(records + ([scholarship] if scholarship else []), site)
    for o in ([scholarship] if scholarship else []):
        for u in (o.get("application_url"), o.get("official_source_url")):
            if u:
                allowed.add(retrieval.norm_url(u))
    host = retrieval.norm_url(site) if site else ""
    text = retrieval.scrub_urls(text, allowed, host)
    known = [o.get("title", "") for o in (records + ([scholarship] if scholarship else []))]
    try:
        text, removed = retrieval.verify_named(text, known)      # every named award must be a listing that exists
        if removed:
            current_app.logger.info("Scholar AI: %s named item(s) removed because they are not in the directory", len(removed))
    except Exception as bad:   # a lookup problem must never block the answer
        current_app.logger.error("Scholar AI named-listing check failed: %s", type(bad).__name__)
    return text


_INTRO = re.compile(r"^\s*(?:hello|hi|hey|dear|welcome)[^.!?\n]*[.!?]\s*(?:(?:i am|i'm|this is|my name is)[^.!?\n]*scholar ai[^.!?\n]*[.!?]\s*)?", re.I)


def _drop_repeated_intro(text, has_history):
    """The model is told not to greet after the first reply; if it still opens with a greeting and a self-introduction,
    remove that opening so a follow-up starts with the actual answer (only when something real follows it)."""
    if not has_history:
        return text
    m = _INTRO.match(text)
    if not m or not re.search(r"scholar ai|welcome", m.group(0), re.I):
        return text
    rest = text[m.end():].lstrip()
    return rest if len(rest) >= 20 else text


def _with_source(text, scholarship, user_text=""):
    """When the question is about one scholarship, every reply carries its official link and the confirm-on-the-official-site
    reminder, added here by the server so it never depends on what the model chose to write. Both lines are fixed texts in the
    language of the reply (see language.py); neither is added twice."""
    if not scholarship:
        return text
    url = scholarship["application_url"] or scholarship["official_source_url"] or ""
    label, note = language.footer_parts(language.footer_language(user_text, text))
    add = []
    if url and url not in text:
        add.append(f"{label}: {url}")
    if not language.has_reminder(text):
        add.append(note)
    return text.rstrip() + "\n\n" + "\n".join(add) if add else text
