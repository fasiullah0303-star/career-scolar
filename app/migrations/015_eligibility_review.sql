-- Admin completion of eligibility data, one optional row per scholarship (additive: one new table, no existing row is touched).
--
-- completion:  pending (nobody has looked), in_progress, complete.
--              "complete" means an admin read the OFFICIAL page and confirmed that the listing's eligibility fields hold every
--              mandatory requirement, so a blank minimum-marks or subject field means "no such requirement". Only then may the
--              matcher show the result as Eligible. The server refuses "complete" while key fields are still unknown.
-- age_policy:  unknown (not recorded), none (the official page states no age limit), limited (age_min/age_max apply).
-- No student data is stored here.

CREATE TABLE IF NOT EXISTS eligibility_review (
    opportunity_id INTEGER PRIMARY KEY REFERENCES opportunities(id) ON DELETE CASCADE,
    completion     TEXT NOT NULL DEFAULT 'pending' CHECK (completion IN ('pending', 'in_progress', 'complete')),
    age_policy     TEXT NOT NULL DEFAULT 'unknown' CHECK (age_policy IN ('unknown', 'none', 'limited')),
    age_min        INTEGER CHECK (age_min IS NULL OR (age_min >= 0 AND age_min <= 120)),
    age_max        INTEGER CHECK (age_max IS NULL OR (age_max >= 0 AND age_max <= 120)),
    note           TEXT NOT NULL DEFAULT '',
    reviewed_at    TEXT,
    reviewed_by    INTEGER REFERENCES admin_users(id) ON DELETE SET NULL
);
CREATE INDEX IF NOT EXISTS idx_eligibility_review_completion ON eligibility_review (completion);
