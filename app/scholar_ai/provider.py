"""The interface every AI provider implements, so another provider can be added without touching the routes."""


class AIError(Exception):
    """A failure the chat route can show to a student. `code` is stored in the usage log; `message` is shown."""

    def __init__(self, code, message, retryable=False):
        super().__init__(message)
        self.code, self.message, self.retryable = code, message, retryable


class Provider:
    name = "base"

    def configured(self):
        raise NotImplementedError

    def complete(self, messages, model, max_tokens=700, timeout=20):
        """Return {"text": str, "prompt_tokens": int, "completion_tokens": int, "model": str} or raise AIError."""
        raise NotImplementedError
