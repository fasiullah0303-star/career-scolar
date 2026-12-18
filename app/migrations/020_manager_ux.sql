-- Scholar Manager UX improvements. Additive and re-runnable: one new table holding three optional texts per opportunity. No existing table is altered.
--   description        what the public listing says about the opportunity (copied on import, editable)
--   source_url         the official source page the details came from
--   requirements_text  the official requirements text pasted for the requirements extractor (kept as the student's reference)
CREATE TABLE IF NOT EXISTS mgr_opportunity_details (
    opportunity_id    INTEGER PRIMARY KEY REFERENCES mgr_opportunities(id) ON DELETE CASCADE,
    description       TEXT NOT NULL DEFAULT '',
    source_url        TEXT NOT NULL DEFAULT '',
    requirements_text TEXT NOT NULL DEFAULT '',
    updated_at        TEXT NOT NULL
);
