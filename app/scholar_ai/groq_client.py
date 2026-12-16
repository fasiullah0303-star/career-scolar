"""Groq chat completions over HTTPS (OpenAI-compatible API). No SDK: standard library only.

GROQ_API_KEY is read from the environment on every call and is never logged or returned."""
import json
import os
import random
import socket
import time
import urllib.error
import urllib.request

from .provider import AIError, Provider

URL = "https://api.groq.com/openai/v1/chat/completions"
MODELS_URL = "https://api.groq.com/openai/v1/models"
MODEL_GONE = ("model_not_found", "model_decommissioned", "model_terms_required")
RETRIES = 2          # extra attempts for temporary failures (429, 5xx, timeouts)
BACKOFF = (0.8, 2.0)   # base pauses; each gets random jitter so simultaneous retries do not collide again
ATTEMPT_TIMEOUT = 12  # seconds for one request to Groq
TOTAL_BUDGET = 20     # seconds for the whole call including retries and waits: a web worker thread is never held longer
MAX_RETRY_AFTER = 12  # a provider asking us to wait longer than this is treated as "busy" and reported with the wait time, not waited for here


def _retry_after(exc):
    """Seconds the provider asked us to wait (Retry-After header), or None."""
    try:
        v = float(exc.headers.get("Retry-After")) if exc.headers else None
        return v if v is not None and v >= 0 else None
    except (TypeError, ValueError, AttributeError):
        return None


def _limit_info(exc):
    """The numbers Groq sends about the limit (remaining and reset), as one short string for the log. Headers only: no key, no prompt."""
    try:
        keep = ("x-ratelimit-remaining-requests", "x-ratelimit-remaining-tokens", "x-ratelimit-reset-requests", "x-ratelimit-reset-tokens", "retry-after")
        return " ".join(f"{k.replace('x-ratelimit-', '')}={str(exc.headers.get(k))[:12]}" for k in keep if exc.headers and exc.headers.get(k))
    except Exception:
        return ""


def _error_code(exc):
    """The provider's error code from a failed response body (never logged, only compared)."""
    try:
        err = json.loads(exc.read().decode("utf-8")).get("error")
        return str(err.get("code") or "") if isinstance(err, dict) else ""
    except (ValueError, UnicodeDecodeError, AttributeError, OSError):
        return ""


class GroqProvider(Provider):
    name = "groq"

    def configured(self):
        return bool(os.environ.get("GROQ_API_KEY", "").strip())

    def complete(self, messages, model, max_tokens=1400, timeout=ATTEMPT_TIMEOUT, budget=TOTAL_BUDGET):
        """One chat completion. Retries only temporary failures (429, 5xx, timeouts, network), at most RETRIES times, and
        never past `budget` seconds in total. Authentication errors, retired models and bad requests are not retried."""
        key = os.environ.get("GROQ_API_KEY", "").strip()
        if not key:
            raise AIError("not_configured", "Scholar AI is not switched on yet.")
        body = json.dumps({"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0.3}).encode()
        end = time.monotonic() + budget
        last = None
        for attempt in range(RETRIES + 1):
            left = end - time.monotonic()
            if left < 1:
                break
            try:
                return self._once(body, key, min(timeout, left), model)
            except AIError as exc:
                last = exc
                if not exc.retryable or attempt == RETRIES:
                    raise
                base = BACKOFF[min(attempt, len(BACKOFF) - 1)] if exc.retry_after is None else exc.retry_after
                pause = min(base + random.uniform(0, 0.4 * max(base, 0.5)), MAX_RETRY_AFTER)   # exponential base plus jitter
                if exc.retry_after is not None and exc.retry_after > MAX_RETRY_AFTER or end - time.monotonic() <= pause + 1:
                    raise
                time.sleep(pause)
        raise last or AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True)

    def list_models(self, timeout=10):
        """Ids of the models this key can use right now (Groq's live list). Raises AIError when it cannot be read."""
        key = os.environ.get("GROQ_API_KEY", "").strip()
        if not key:
            raise AIError("not_configured", "GROQ_API_KEY is not set on the server.")
        req = urllib.request.Request(MODELS_URL, headers={"Authorization": "Bearer " + key, "User-Agent": "scholar-career/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            ids = sorted({str(m["id"]) for m in data["data"] if isinstance(m, dict) and m.get("id")})
        except urllib.error.HTTPError as exc:
            raise AIError("invalid_key" if exc.code in (401, 403) else "provider_error", "Groq refused the model list request (HTTP %s)." % exc.code) from None
        except (socket.timeout, TimeoutError, urllib.error.URLError):
            raise AIError("network", "Could not reach Groq to read the model list.") from None
        except (ValueError, KeyError, TypeError, UnicodeDecodeError):
            raise AIError("invalid_response", "Groq sent a model list we could not read.") from None
        if not ids:
            raise AIError("invalid_response", "Groq sent an empty model list.")
        return ids

    @staticmethod
    def _once(body, key, timeout, model):
        req = urllib.request.Request(URL, data=body, method="POST", headers={
            "Authorization": "Bearer " + key, "Content-Type": "application/json", "User-Agent": "scholar-career/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403):
                raise AIError("invalid_key", "Scholar AI is temporarily unavailable.") from None
            if exc.code == 404 or (exc.code == 400 and _error_code(exc) in MODEL_GONE):
                raise AIError("model_unavailable", "Scholar AI is temporarily unavailable.") from None
            if exc.code == 429:
                err = AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True, retry_after=_retry_after(exc))
                err.limits = _limit_info(exc)
                raise err from None
            if exc.code >= 500:
                raise AIError("provider_error", "Scholar AI had a temporary problem. Please try again.", retryable=True) from None
            raise AIError("provider_rejected", "Scholar AI could not answer that request.") from None
        except (socket.timeout, TimeoutError):
            raise AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True) from None
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, (socket.timeout, TimeoutError)):
                raise AIError("timeout", "Scholar AI took too long to answer. Please try again.", retryable=True) from None
            raise AIError("network", "Could not reach Scholar AI. Please try again.", retryable=True) from None
        except (ValueError, UnicodeDecodeError):
            raise AIError("invalid_response", "Scholar AI sent an answer we could not read.") from None
        try:
            text = data["choices"][0]["message"]["content"]
            if not isinstance(text, str) or not text.strip():
                raise ValueError
            usage = data.get("usage") or {}
            cut = data["choices"][0].get("finish_reason") == "length"
            return {"text": text.strip(), "truncated": cut, "model": str(data.get("model") or model),
                    "prompt_tokens": int(usage.get("prompt_tokens") or 0), "completion_tokens": int(usage.get("completion_tokens") or 0)}
        except (KeyError, IndexError, TypeError, ValueError):
            raise AIError("invalid_response", "Scholar AI sent an answer we could not read.") from None
