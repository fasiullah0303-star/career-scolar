-- Smart Scholarship Matcher and Scholar AI (additive only: no existing table or row is changed).
-- Nothing here holds a student's profile, name, email, IP address or chat text. Those stay in the visitor's browser.

-- One row per AI request: size and outcome only. Pruned after 90 days (see app/scholar_ai/usage.py).
CREATE TABLE IF NOT EXISTS ai_usage_log (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at        TEXT NOT NULL,
    provider          TEXT NOT NULL DEFAULT 'groq',
    model             TEXT NOT NULL DEFAULT '',
    prompt_tokens     INTEGER NOT NULL DEFAULT 0,
    completion_tokens INTEGER NOT NULL DEFAULT 0,
    latency_ms        INTEGER NOT NULL DEFAULT 0,
    status            TEXT NOT NULL,            -- ok | error | limited | not_configured
    error_code        TEXT NOT NULL DEFAULT '',
    has_scholarship   INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_ai_usage_created ON ai_usage_log(created_at);

-- Counts of matcher use (profile matched, results opened). No profile content. Pruned after 90 days.
CREATE TABLE IF NOT EXISTS matcher_events (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    event      TEXT NOT NULL,                   -- match_run | match_error
    results    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_matcher_events_created ON matcher_events(created_at);
