"""The interface every AI provider implements, so another provider can be added without touching the routes."""


class AIError(Exception):
    """A failure the chat route can show to a student. `code` is stored in the usage log; `message` is shown."""

    def __init__(self, code, message, retryable=False, retry_after=None):
        super().__init__(message)
        self.code, self.message, self.retryable, self.retry_after = code, message, retryable, retry_after
        self.limit_requests = self.remaining_requests = None   # the provider's request allowance as it reported it (whole numbers only)
        self.limits = ""   # provider rate-limit numbers for the log (never a prompt, never a key)


class Provider:
    name = "base"

    def configured(self):
        raise NotImplementedError

    def complete(self, messages, model, max_tokens=1400, timeout=12, budget=20):
        """Return {"text": str, "prompt_tokens": int, "completion_tokens": int, "model": str} or raise AIError."""
        raise NotImplementedError
