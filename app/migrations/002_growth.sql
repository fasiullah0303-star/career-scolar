-- Growth features: value-adding listing fields, guide language, community links, alert log.
ALTER TABLE opportunities ADD COLUMN applicant_notes TEXT NOT NULL DEFAULT '';
ALTER TABLE opportunities ADD COLUMN faq TEXT NOT NULL DEFAULT '';
ALTER TABLE guides ADD COLUMN lang TEXT NOT NULL DEFAULT 'en';

CREATE TABLE IF NOT EXISTS alert_sends (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    sent_at     TEXT NOT NULL,
    recipients  INTEGER NOT NULL,
    items       INTEGER NOT NULL
);

INSERT OR IGNORE INTO settings (key, value) VALUES
    ('whatsapp_url', ''),
    ('telegram_url', ''),
    ('facebook_url', ''),
    ('editor_name', ''),
    ('editor_bio', '');
