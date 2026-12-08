-- Verification history, secondary sources, AI visit counters and IndexNow state.
--
-- Additive only: three new tables and one new column. No listing is changed and no column is rewritten.
--
-- verification_log keeps every time a person compared a listing with its official source. The listing keeps
-- showing its latest check (opportunities.last_verified_at), and this table keeps the earlier ones, so a check is
-- never overwritten and a re-verification never loses the previous one. Only an admin action writes to it.
--
-- secondary_sources holds third-party references (one "Label | https://address" per line) for a listing. They are
-- shown apart from the official sources and are never presented as official. Empty for every existing listing.
--
-- ai_visits counts, per day, visits by known AI crawlers and visits that arrive from an AI assistant. It stores no
-- address, no cookie and no user agent text: only the crawler or assistant name, the page path and a count.
--
-- indexnow_sent remembers what was last sent to IndexNow for each address, so an unchanged page is never sent twice.

CREATE TABLE IF NOT EXISTS verification_log (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    checked_on     TEXT NOT NULL,
    status         TEXT NOT NULL,
    note           TEXT NOT NULL DEFAULT '',
    source_url     TEXT NOT NULL DEFAULT '',
    admin_email    TEXT NOT NULL DEFAULT '',
    recorded_at    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_vlog_opp ON verification_log(opportunity_id, checked_on);

ALTER TABLE opportunities ADD COLUMN secondary_sources TEXT NOT NULL DEFAULT '';

CREATE TABLE IF NOT EXISTS ai_visits (
    day    TEXT NOT NULL,
    kind   TEXT NOT NULL,
    source TEXT NOT NULL,
    path   TEXT NOT NULL,
    hits   INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, kind, source, path)
);

CREATE TABLE IF NOT EXISTS indexnow_sent (
    url         TEXT PRIMARY KEY,
    fingerprint TEXT NOT NULL,
    sent_at     TEXT NOT NULL,
    http_status INTEGER NOT NULL DEFAULT 0
);

INSERT OR IGNORE INTO settings (key, value) VALUES ('bing_verification_token', '');
