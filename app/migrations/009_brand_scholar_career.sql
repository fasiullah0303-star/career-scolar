-- Branding correction: the public name is "Scholar Career" (it was "Career Scholar").
-- Data only: no tables, columns, keys or URLs change. Each statement only touches rows that still
-- contain the old name, so it is safe to run on a database that was already corrected by hand.

-- Site name and any other saved setting that carries the old name (tagline, sender name, and so on).
UPDATE settings SET value = REPLACE(value, 'Career Scholar', 'Scholar Career') WHERE value LIKE '%Career Scholar%';

-- Guides: the author note shown on each guide, and any body/summary/title text that names the site.
UPDATE guides SET
    title            = REPLACE(title, 'Career Scholar', 'Scholar Career'),
    summary          = REPLACE(summary, 'Career Scholar', 'Scholar Career'),
    body             = REPLACE(body, 'Career Scholar', 'Scholar Career'),
    author_note      = REPLACE(author_note, 'Career Scholar', 'Scholar Career'),
    meta_description = REPLACE(meta_description, 'Career Scholar', 'Scholar Career')
WHERE title LIKE '%Career Scholar%' OR summary LIKE '%Career Scholar%' OR body LIKE '%Career Scholar%'
   OR author_note LIKE '%Career Scholar%' OR meta_description LIKE '%Career Scholar%';

-- Listing text (for example AI-written details) that mentions the site.
UPDATE opportunities SET
    summary             = REPLACE(summary, 'Career Scholar', 'Scholar Career'),
    overview            = REPLACE(overview, 'Career Scholar', 'Scholar Career'),
    organization_info   = REPLACE(organization_info, 'Career Scholar', 'Scholar Career'),
    eligibility         = REPLACE(eligibility, 'Career Scholar', 'Scholar Career'),
    application_procedure = REPLACE(application_procedure, 'Career Scholar', 'Scholar Career'),
    applicant_notes     = REPLACE(applicant_notes, 'Career Scholar', 'Scholar Career'),
    faq                 = REPLACE(faq, 'Career Scholar', 'Scholar Career')
WHERE summary LIKE '%Career Scholar%' OR overview LIKE '%Career Scholar%' OR organization_info LIKE '%Career Scholar%'
   OR eligibility LIKE '%Career Scholar%' OR application_procedure LIKE '%Career Scholar%'
   OR applicant_notes LIKE '%Career Scholar%' OR faq LIKE '%Career Scholar%';
