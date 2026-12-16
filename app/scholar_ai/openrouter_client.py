"""OpenRouter chat completions over HTTPS (OpenAI-compatible API): the FREE backup for Scholar AI. No SDK: standard library only.

OPENROUTER_API_KEY is read from the environment on every call and is never logged or returned.

Free only, by construction:
  * a model id is accepted only when it ends in ":free" (or is OpenRouter's own free-models router "openrouter/free");
  * one model per request: the request never carries a list of fallback models, so a paid model can never be picked silently;
  * when the public model list can be read, a model must also be listed there with a price of 0, otherwise it is treated as unavailable;
  * a 402 (payment required) is never retried: it disables the backup instead of spending anything.
Nothing here buys credits or changes an account."""
import json
import os
import re
import socket
import threading
import time
import urllib.error
import urllib.request

from .groq_client import _clean, _int_header, _limit_info, _retry_after
from .provider import AIError, Provider

URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS_URL = "https://openrouter.ai/api/v1/models"
KEY_URL = "https://openrouter.ai/api/v1/key"
ROUTER_ID = "openrouter/free"
ATTEMPT_TIMEOUT = 20      # free models are slower than Groq
LIST_TTL = 3600           # the public model list is re-read at most once an hour per process
_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)
_cache = {"at": 0.0, "free": None, "failed": 0.0}
RETRY_LIST = 120           # after a failed read of the public list, do not try again for this many seconds
_lock = threading.Lock()


def is_free_id(model):
    """True only for ids that are free by OpenRouter's own naming rule."""
    m = str(model or "").strip()
    return bool(re.fullmatch(r"[A-Za-z0-9_.~\-]+/[A-Za-z0-9_.~\-]+(:free)?", m)) and (m.endswith(":free") or m == ROUTER_ID)


def parse_models(text):
    """An ordered, de-duplicated list of free model ids from a comma or space separated setting. Anything that is not free is dropped."""
    out = []
    for part in re.split(r"[,\s]+", str(text or "")):
        if is_free_id(part) and part not in out:
            out.append(part)
    return out[:4]


def _fetch_free_ids(timeout=4):
    """Ids of the models OpenRouter lists with a price of 0 for both prompt and completion. The list is public: no key is sent."""
    req = urllib.request.Request(MODELS_URL, headers={"User-Agent": "scholar-career/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    ids = set()
    for m in data.get("data", []):
        pr = m.get("pricing") or {}
        if str(pr.get("prompt")) in ("0", "0.0") and str(pr.get("completion")) in ("0", "0.0") and m.get("id"):
            ids.add(str(m["id"]))
    return ids


def free_ids(force=False):
    """The currently free model ids, or None when the public list cannot be read (the ":free" naming rule still applies then)."""
    with _lock:
        if not force and _cache["free"] is not None and time.time() - _cache["at"] < LIST_TTL:
            return _cache["free"]
        if not force and time.time() - _cache["failed"] < RETRY_LIST:
            return None
    try:
        ids = _fetch_free_ids()
    except Exception:
        with _lock:
            _cache["failed"] = time.time()
        return None
    with _lock:
        _cache.update(at=time.time(), free=ids)
    return ids


def model_report(models, force=True):
    """For the admin page: {model: 'free' | 'not free or not listed' | 'cannot check'} from the public list."""
    ids = free_ids(force)
    return {m: ("cannot check" if ids is None else "free" if m in ids else "not free or not listed") for m in models}


def usable(model):
    """Free by name, and (when the public list is readable) listed as free right now."""
    if not is_free_id(model):
        return False
    ids = free_ids()
    return True if ids is None else model in ids


def _reset_seconds(headers):
    """Seconds until the limit that OpenRouter reports resets, from X-RateLimit-Reset (a unix time in seconds or milliseconds), or None."""
    try:
        v = headers.get("X-RateLimit-Reset") if headers else None
        n = float(v)
    except (TypeError, ValueError, AttributeError):
        return None
    if n > 1e12:
        n /= 1000.0
    if n > 1e9:
        n -= time.time()
    return n if n > 0 else None


class OpenRouterProvider(Provider):
    name = "openrouter"

    def configured(self):
        return bool(os.environ.get("OPENROUTER_API_KEY", "").strip())

    def complete(self, messages, model, max_tokens=1400, timeout=ATTEMPT_TIMEOUT, budget=None):
        """One attempt with one free model. Never retries by itself: the orchestrator decides what to try next."""
        key = os.environ.get("OPENROUTER_API_KEY", "").strip()
        if not key:
            raise AIError("not_configured", "The backup is not set up.")
        if not is_free_id(model):
            raise AIError("model_unavailable", "The backup model is not a free model.")   # a paid model is never called
        body = json.dumps({"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0.3}).encode()
        req = urllib.request.Request(URL, data=body, method="POST", headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "scholar-career/1.0", "X-Title": "Scholar Career"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise self._http_error(exc) from None
        except (socket.timeout, TimeoutError):
            raise AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True) from None
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                raise AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True) from None
            raise AIError("network", "Could not reach Scholar AI. Please try again.", retryable=True) from None
        except (ValueError, UnicodeDecodeError):
            raise AIError("invalid_response", "Scholar AI sent an answer we could not read.") from None
        return self._parse(data, model)

    @staticmethod
    def _parse(data, model):
        err = data.get("error") if isinstance(data, dict) else None
        if err:   # OpenRouter can report a failure inside a 200 response
            code = err.get("code") if isinstance(err, dict) else None
            raise OpenRouterProvider._mapped(int(code) if str(code).isdigit() else 502, None, "")
        try:
            choice = data["choices"][0]
            text = choice["message"]["content"]
            text = _THINK.sub("", text).strip() if isinstance(text, str) else ""
            if not text:
                raise ValueError
            usage = data.get("usage") or {}
            return {"text": text, "truncated": choice.get("finish_reason") == "length", "model": str(data.get("model") or model),
                    "prompt_tokens": int(usage.get("prompt_tokens") or 0), "completion_tokens": int(usage.get("completion_tokens") or 0),
                    "limit_requests": None, "remaining_requests": None, "provider": "openrouter"}
        except (KeyError, IndexError, TypeError, ValueError):
            raise AIError("invalid_response", "Scholar AI sent an answer we could not read.") from None

    @staticmethod
    def _http_error(exc):
        info = _limit_info(exc, with_message=False)   # reads the body once; only status, type, code and limit headers are kept (no free text)
        err = OpenRouterProvider._mapped(exc.code, exc.headers, info)
        return err

    @staticmethod
    def _mapped(status, headers, info):
        if status in (401, 403):
            e = AIError("invalid_key", "Scholar AI is temporarily unavailable.")
        elif status == 402:
            e = AIError("payment_required", "Scholar AI is temporarily unavailable.")   # never answered by paying: the backup is switched off
        elif status in (404, 410):
            e = AIError("model_unavailable", "Scholar AI is temporarily unavailable.")
        elif status == 429:
            own = bool(headers and (headers.get("X-RateLimit-Limit") or headers.get("X-RateLimit-Reset")))   # OpenRouter's own free-model limit
            wait = _retry_after_headers(headers)
            if wait is None and own:
                wait = _reset_seconds(headers)
            e = AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True, retry_after=wait)
            e.scope = "account" if own else "model"
            e.limit_requests = _int_header(headers, "X-RateLimit-Limit")
            e.remaining_requests = _int_header(headers, "X-RateLimit-Remaining")
        elif status == 408:
            e = AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True)
        elif status >= 500:
            e = AIError("provider_error", "Scholar AI had a temporary problem. Please try again.", retryable=True)
        else:
            e = AIError("provider_rejected", "Scholar AI could not answer that request.")
        e.limits = info
        return e

    def key_status(self, timeout=10):
        """The free-model request allowance of this key: {"limit": int|None, "used": int|None}. A read-only call that costs nothing."""
        key = os.environ.get("OPENROUTER_API_KEY", "").strip()
        if not key:
            raise AIError("not_configured", "OPENROUTER_API_KEY is not set on the server.")
        req = urllib.request.Request(KEY_URL, headers={"Authorization": "Bearer " + key, "User-Agent": "scholar-career/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = (json.loads(resp.read().decode("utf-8")) or {}).get("data") or {}
        except urllib.error.HTTPError as exc:
            raise AIError("invalid_key" if exc.code in (401, 403) else "provider_error", "OpenRouter refused the quota request (HTTP %s)." % exc.code) from None
        except (socket.timeout, TimeoutError, urllib.error.URLError, ValueError, UnicodeDecodeError):
            raise AIError("network", "OpenRouter could not be reached.") from None
        fm = data.get("free_model_daily_requests") or {}

        def num(v):
            return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 else None
        return {"limit": num(fm.get("limit")), "used": num(fm.get("used"))}


def _retry_after_headers(headers):
    class _E:   # reuse the Groq parser, which reads exc.headers
        pass
    e = _E()
    e.headers = headers
    return _retry_after(e)
