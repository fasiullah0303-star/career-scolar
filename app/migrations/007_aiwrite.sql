-- AI-written details for imported listings, and an automatic weekly summary post.
ALTER TABLE opportunities ADD COLUMN ai_written_at TEXT;
ALTER TABLE opportunities ADD COLUMN ai_attempts INTEGER NOT NULL DEFAULT 0;
INSERT OR IGNORE INTO settings (key, value) VALUES
    ('ai_write_enabled', 'yes'),
    ('ai_write_per_run', '8'),
    ('weekly_digest', 'yes');
