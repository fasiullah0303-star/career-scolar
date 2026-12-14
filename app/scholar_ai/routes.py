"""POST /scholarship-matcher/api/ai/chat: validates, limits, calls the provider, logs size only."""
import time

from flask import Blueprint, jsonify, request

from .. import opportunities as O
from ..db import query
from ..matcher.validators import validate_profile
from ..security import rate_limited
from . import prompts, usage
from .provider import AIError

bp = Blueprint("scholar_ai", __name__, url_prefix="/scholarship-matcher/api/ai")

MAX_MESSAGE = 2000     # characters in one message
MAX_TURNS = 12         # messages of the active conversation sent with a request
MAX_TOTAL = 8000       # characters across the request


def parse_messages(raw):
    """(messages, error). Only role and content survive; the last message must come from the student."""
    if not isinstance(raw, list) or not raw:
        return None, "Write a message first."
    msgs = []
    for m in raw[-MAX_TURNS:]:
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") or not isinstance(m.get("content"), str):
            return None, "That conversation could not be read."
        text = m["content"].strip()
        if len(text) > MAX_MESSAGE:
            return None, f"Please keep each message under {MAX_MESSAGE} characters."
        msgs.append({"role": m["role"], "content": text})
    if msgs[-1]["role"] != "user" or not msgs[-1]["content"]:
        return None, "Write a message first."
    if sum(len(m["content"]) for m in msgs) > MAX_TOTAL:
        return None, "This conversation is too long. Start a new chat."
    return [m for m in msgs if m["content"]], None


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
    if usage.used_today() >= usage.daily_limit():
        usage.record("limited", "daily_limit")
        return jsonify(error="Scholar AI has reached its daily limit. Please try again tomorrow."), 429
    if rate_limited("ai_chat", usage.hourly_ip_limit(), 60):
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

    started = time.monotonic()
    model = usage.model()
    try:
        out = usage.provider().complete([{"role": "system", "content": prompts.build(scholarship, profile)}] + messages, model)
    except AIError as exc:
        usage.record("error", exc.code, model, latency_ms=int((time.monotonic() - started) * 1000), has_scholarship=bool(scholarship))
        return jsonify(error=exc.message, code=exc.code), (503 if exc.code in ("invalid_key", "not_configured", "model_unavailable") else 502)
    usage.record("ok", "", out["model"], out["prompt_tokens"], out["completion_tokens"], int((time.monotonic() - started) * 1000), bool(scholarship))
    return jsonify(reply=out["text"])
