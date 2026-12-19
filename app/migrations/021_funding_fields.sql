-- Structured funding facts, one row per scholarship. The label students see (Fully funded, Tuition fee waiver, ...) is computed
-- from these fields (app/funding.py), never typed by hand. A value is one of: yes, partial, no, lump_sum (living only), not_stated.
CREATE TABLE IF NOT EXISTS opportunity_funding (
  opportunity_id INTEGER PRIMARY KEY REFERENCES opportunities(id) ON DELETE CASCADE,
  covers_tuition TEXT NOT NULL DEFAULT 'not_stated',
  covers_living TEXT NOT NULL DEFAULT 'not_stated',
  living_amount TEXT NOT NULL DEFAULT '',
  living_period TEXT NOT NULL DEFAULT '',
  covers_travel TEXT NOT NULL DEFAULT 'not_stated',
  covers_insurance TEXT NOT NULL DEFAULT 'not_stated',
  source TEXT NOT NULL DEFAULT 'derived',          -- derived (read from the listing text) or reviewed (checked by a person)
  updated_at TEXT NOT NULL DEFAULT ''
);

-- Programme pages that say no vacancy is open right now (for example a UN internship programme that only recruits through
-- posted vacancies and has none advertised). They stay listed, but are not counted or shown as open.
CREATE TABLE IF NOT EXISTS opportunity_flags (
  opportunity_id INTEGER PRIMARY KEY REFERENCES opportunities(id) ON DELETE CASCADE,
  no_vacancy INTEGER NOT NULL DEFAULT 0,
  note TEXT NOT NULL DEFAULT ''
);
