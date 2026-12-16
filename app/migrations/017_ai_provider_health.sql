-- Scholar AI provider health (additive only: one new small table, nothing existing is changed).
-- fail_count: how many slow/unavailable answers in a row the provider gave (0 = healthy). It makes the resting time grow while
--             a provider stays down, so students are not sent to a dead provider every few seconds.
-- probe_until: while in the future, one single request is already checking whether the provider is back.
-- Timestamps and whole numbers only: no prompt, no message, no key, no visitor data.
CREATE TABLE IF NOT EXISTS ai_provider_health (
    provider    TEXT PRIMARY KEY,
    fail_count  INTEGER NOT NULL DEFAULT 0,
    probe_until REAL NOT NULL DEFAULT 0,
    updated_at  TEXT NOT NULL DEFAULT ''
);
