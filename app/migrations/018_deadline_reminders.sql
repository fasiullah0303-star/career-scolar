-- Per-scholarship deadline reminders by email (additive only: one new table, nothing existing is changed).
-- A visitor types an email address and ticks a consent box; no account is created. One row = one reminder:
-- "email me N days before this scholarship's deadline". The row is unique per (email, scholarship, days_before), and sent_at is
-- set the moment a send is claimed, so the same reminder can never be emailed twice. Rows are removed a week after the deadline.
CREATE TABLE IF NOT EXISTS deadline_reminders (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    email          TEXT NOT NULL,
    opportunity_id INTEGER NOT NULL,
    days_before    INTEGER NOT NULL,
    consent_at     TEXT NOT NULL,
    created_at     TEXT NOT NULL,
    sent_at        TEXT,
    UNIQUE (email, opportunity_id, days_before)
);
CREATE INDEX IF NOT EXISTS idx_deadline_reminders_due ON deadline_reminders (sent_at, opportunity_id);
