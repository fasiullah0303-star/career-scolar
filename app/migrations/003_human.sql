-- Human touches: the site owner's name, a personal note on guides, a WhatsApp contact.
ALTER TABLE guides ADD COLUMN editor_note TEXT NOT NULL DEFAULT '';
INSERT OR IGNORE INTO settings (key, value) VALUES ('contact_whatsapp', '');
UPDATE settings SET value = 'Fasiullah Ayaz' WHERE key IN ('owner_name', 'editor_name') AND value = '';
