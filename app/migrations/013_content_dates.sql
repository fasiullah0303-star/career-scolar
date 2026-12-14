-- Real change dates for pages (Phase 2, Priority 3).
--
-- `updated_at` means "this row was written": it is set when a listing or guide is inserted (the seed, the importer, a
-- new database) and on every save, status flip or enrichment. The audit found it used as the public modification date,
-- so after a database build every listing and guide claimed it had been modified on the day it was imported.
--
-- `content_modified_at` is the date a reader-visible part of the page really changed after it was created. It stays
-- NULL until that happens, and a NULL date is simply left out of the page's JSON-LD, its "page last updated" line and
-- the sitemap. A trigger sets it, so every code path (admin form, importer, AI write-up, data fix, guide rewrite) is
-- covered and a save that changes nothing leaves it alone.
--
-- Additive only: two nullable columns, two triggers, no existing value is changed or removed.

ALTER TABLE opportunities ADD COLUMN content_modified_at TEXT;
ALTER TABLE guides ADD COLUMN content_modified_at TEXT;

-- Keep what the data already proves: a listing whose row was written after it was created had been edited.
-- (Guides have no creation time, so nothing can be proven for them: they start with no modification date.)
UPDATE opportunities SET content_modified_at = updated_at WHERE updated_at > created_at;

CREATE TRIGGER opportunities_content_modified AFTER UPDATE OF
    title, organization, country_code, other_countries, city, is_worldwide, is_remote, education_levels, funding_types,
    language_req, field_of_study, min_qualification, min_marks, duration, funding_coverage, international_eligible,
    job_category, qualification, experience_level, employment_types, fresh_graduate, salary_text, salary_verified,
    summary, overview, organization_info, eligibility, required_documents, application_procedure, important_dates,
    language_details, official_source_url, application_url, published_date, published_note, opens_date, deadline_date,
    deadline_time, deadline_tz, deadline_note, rolling, applicant_notes, faq, recurring, next_cycle_note,
    eligible_countries, secondary_sources
ON opportunities
WHEN OLD.title IS NOT NEW.title OR OLD.organization IS NOT NEW.organization OR OLD.country_code IS NOT NEW.country_code
  OR OLD.other_countries IS NOT NEW.other_countries OR OLD.city IS NOT NEW.city OR OLD.is_worldwide IS NOT NEW.is_worldwide
  OR OLD.is_remote IS NOT NEW.is_remote OR OLD.education_levels IS NOT NEW.education_levels
  OR OLD.funding_types IS NOT NEW.funding_types OR OLD.language_req IS NOT NEW.language_req
  OR OLD.field_of_study IS NOT NEW.field_of_study OR OLD.min_qualification IS NOT NEW.min_qualification
  OR OLD.min_marks IS NOT NEW.min_marks OR OLD.duration IS NOT NEW.duration OR OLD.funding_coverage IS NOT NEW.funding_coverage
  OR OLD.international_eligible IS NOT NEW.international_eligible OR OLD.job_category IS NOT NEW.job_category
  OR OLD.qualification IS NOT NEW.qualification OR OLD.experience_level IS NOT NEW.experience_level
  OR OLD.employment_types IS NOT NEW.employment_types OR OLD.fresh_graduate IS NOT NEW.fresh_graduate
  OR OLD.salary_text IS NOT NEW.salary_text OR OLD.salary_verified IS NOT NEW.salary_verified
  OR OLD.summary IS NOT NEW.summary OR OLD.overview IS NOT NEW.overview OR OLD.organization_info IS NOT NEW.organization_info
  OR OLD.eligibility IS NOT NEW.eligibility OR OLD.required_documents IS NOT NEW.required_documents
  OR OLD.application_procedure IS NOT NEW.application_procedure OR OLD.important_dates IS NOT NEW.important_dates
  OR OLD.language_details IS NOT NEW.language_details OR OLD.official_source_url IS NOT NEW.official_source_url
  OR OLD.application_url IS NOT NEW.application_url OR OLD.published_date IS NOT NEW.published_date
  OR OLD.published_note IS NOT NEW.published_note OR OLD.opens_date IS NOT NEW.opens_date
  OR OLD.deadline_date IS NOT NEW.deadline_date OR OLD.deadline_time IS NOT NEW.deadline_time
  OR OLD.deadline_tz IS NOT NEW.deadline_tz OR OLD.deadline_note IS NOT NEW.deadline_note OR OLD.rolling IS NOT NEW.rolling
  OR OLD.applicant_notes IS NOT NEW.applicant_notes OR OLD.faq IS NOT NEW.faq OR OLD.recurring IS NOT NEW.recurring
  OR OLD.next_cycle_note IS NOT NEW.next_cycle_note OR OLD.eligible_countries IS NOT NEW.eligible_countries
  OR OLD.secondary_sources IS NOT NEW.secondary_sources
BEGIN
    UPDATE opportunities SET content_modified_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = NEW.id;
END;

CREATE TRIGGER guides_content_modified AFTER UPDATE OF title, category, summary, body, author_note ON guides
WHEN OLD.title IS NOT NEW.title OR OLD.category IS NOT NEW.category OR OLD.summary IS NOT NEW.summary
  OR OLD.body IS NOT NEW.body OR OLD.author_note IS NOT NEW.author_note
BEGIN
    UPDATE guides SET content_modified_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = NEW.id;
END;
