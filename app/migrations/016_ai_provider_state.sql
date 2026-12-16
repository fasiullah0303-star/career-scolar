-- Shared Scholar AI provider state (additive only: one new small table, nothing existing is changed).
-- Every Gunicorn worker reads and writes this one row, so a provider cooldown known to one worker is known to all of them.
-- Holds timestamps and whole numbers only: no prompt, no message, no key, no visitor data.
CREATE TABLE IF NOT EXISTS ai_provider_state (
    provider           TEXT PRIMARY KEY,
    blocked_until      REAL NOT NULL DEFAULT 0,      -- unix time before which no request is sent to the provider
    retry_after        REAL NOT NULL DEFAULT 0,      -- seconds the provider asked us to wait when the block was set
    limit_requests     INTEGER,                      -- the provider's own request allowance as it last reported it
    remaining_requests INTEGER,
    seen_at            REAL NOT NULL DEFAULT 0,      -- when remaining_requests was last reported
    updated_at         TEXT NOT NULL DEFAULT ''
);
