-- Closed listings are kept, not deleted (SEO: a deleted listing is a 404 and loses its history).
--
-- 1. Expiry settings. Migration 008 had made "delete every expired listing the day after its deadline" the
--    default. That default is replaced by "never delete" (expire_scope = none). Only the untouched 008
--    defaults are changed: a database whose owner chose another scope or number of days keeps its choice.
--    The three settings stay editable in Admin > Automatic import.
-- 2. recurring: the programme opens again every cycle (Chevening, DAAD ...). Its page is kept and stays
--    indexable after a deadline, with a "closed, next call" note, and it is never removed automatically.
-- 3. next_cycle_note: one factual sentence about when the next call is expected (blank = unknown).
--
-- Additive only: no column is dropped or rewritten and no listing is touched.

UPDATE settings SET value = '3' WHERE key = 'expire_delete_days' AND value = '0'
    AND (SELECT value FROM settings WHERE key = 'expire_scope') = 'all';
UPDATE settings SET value = 'none' WHERE key = 'expire_scope' AND value = 'all';

ALTER TABLE opportunities ADD COLUMN recurring INTEGER NOT NULL DEFAULT 0;
ALTER TABLE opportunities ADD COLUMN next_cycle_note TEXT NOT NULL DEFAULT '';
