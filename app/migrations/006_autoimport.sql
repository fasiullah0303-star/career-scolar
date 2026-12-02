-- Automatic daily import from official feeds (and an optional Google Programmable Search engine),
-- and removal of expired listings. All of it is controlled from Admin > Automation.
INSERT OR IGNORE INTO settings (key, value) VALUES
    ('import_enabled', 'yes'),
    ('import_publish', 'yes'),
    ('import_feeds', ''),
    ('import_google_queries', ''),
    ('expire_delete_days', '3'),
    ('expire_scope', 'imported'),
    ('import_keep_days', '45'),
    ('import_last_run', ''),
    ('import_last_report', '');

-- Addresses already imported once, so a listing that was deleted after it expired is not brought back
-- the next day while it is still in the feed.
CREATE TABLE IF NOT EXISTS import_seen (
    url        TEXT PRIMARY KEY,
    first_seen TEXT NOT NULL
);
