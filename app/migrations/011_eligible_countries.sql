-- Nationality eligibility, taken only from what a listing's official page states.
--
-- eligible_countries holds the nationalities the official page names as eligible, in the same ",PK,IN," form
-- as other_countries, or the single value ",ALL," when the page says applicants of every nationality may apply.
-- Empty means "not recorded", never "not eligible": nothing is inferred. It feeds the Pakistan / India
-- audience pages (shown only when enough open listings state eligibility) and one line on the listing page.
--
-- Additive only: one new column; no listing is touched.

ALTER TABLE opportunities ADD COLUMN eligible_countries TEXT NOT NULL DEFAULT '';
