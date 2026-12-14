"""Groq chat completions over HTTPS (OpenAI-compatible API). No SDK: standard library only.

GROQ_API_KEY is read from the environment on every call and is never logged or returned."""
import json
import os
import socket
import time
import urllib.error
import urllib.request

from .provider import AIError, Provider

URL = "https://api.groq.com/openai/v1/chat/completions"
MODELS_URL = "https://api.groq.com/openai/v1/models"
MODEL_GONE = ("model_not_found", "model_decommissioned", "model_terms_required")
RETRIES = 2          # extra attempts for temporary failures (429, 5xx, timeouts)
BACKOFF = (0.5, 1.5)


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

    def complete(self, messages, model, max_tokens=700, timeout=20):
        key = os.environ.get("GROQ_API_KEY", "").strip()
        if not key:
            raise AIError("not_configured", "Scholar AI is not switched on yet.")
        body = json.dumps({"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0.3}).encode()
        last = None
        for attempt in range(RETRIES + 1):
            try:
                return self._once(body, key, timeout, model)
            except AIError as exc:
                last = exc
                if not exc.retryable or attempt == RETRIES:
                    raise
                time.sleep(BACKOFF[min(attempt, len(BACKOFF) - 1)])
        raise last  # pragma: no cover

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
                raise AIError("provider_rate_limit", "Scholar AI is busy right now. Please try again in a minute.", retryable=True) from None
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
            return {"text": text.strip(), "model": str(data.get("model") or model),
                    "prompt_tokens": int(usage.get("prompt_tokens") or 0), "completion_tokens": int(usage.get("completion_tokens") or 0)}
        except (KeyError, IndexError, TypeError, ValueError):
            raise AIError("invalid_response", "Scholar AI sent an answer we could not read.") from None
