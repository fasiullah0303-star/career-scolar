-- Career Scholar initial schema (SQLite).
-- All timestamps are stored in UTC as ISO 8601 text ("2026-11-30T10:00:00Z").
-- Calendar dates (publication date, deadline date) are stored as "YYYY-MM-DD".

CREATE TABLE countries (
    code        TEXT PRIMARY KEY CHECK (length(code) = 2),
    name        TEXT NOT NULL,
    is_priority INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE opportunities (
    id                     INTEGER PRIMARY KEY AUTOINCREMENT,
    kind                   TEXT NOT NULL CHECK (kind IN ('scholarship', 'job')),
    slug                   TEXT NOT NULL UNIQUE,
    title                  TEXT NOT NULL,
    organization           TEXT NOT NULL,
    organization_type      TEXT NOT NULL DEFAULT '',
    country_code           TEXT REFERENCES countries(code),
    other_countries        TEXT NOT NULL DEFAULT '',   -- ",DE,NL," for multi-country programmes
    city                   TEXT NOT NULL DEFAULT '',
    is_worldwide           INTEGER NOT NULL DEFAULT 0,
    is_remote              INTEGER NOT NULL DEFAULT 0,

    -- scholarship fields
    education_levels       TEXT NOT NULL DEFAULT '',
    funding_types          TEXT NOT NULL DEFAULT '',
    language_req           TEXT NOT NULL DEFAULT 'unknown',
    field_of_study         TEXT NOT NULL DEFAULT '',
    min_qualification      TEXT NOT NULL DEFAULT '',
    min_marks              TEXT NOT NULL DEFAULT '',
    duration               TEXT NOT NULL DEFAULT '',
    funding_coverage       TEXT NOT NULL DEFAULT '',
    international_eligible TEXT NOT NULL DEFAULT 'unknown',

    -- job fields
    job_category           TEXT NOT NULL DEFAULT '',
    qualification          TEXT NOT NULL DEFAULT '',
    experience_level       TEXT NOT NULL DEFAULT '',
    employment_types       TEXT NOT NULL DEFAULT '',
    fresh_graduate         INTEGER NOT NULL DEFAULT 0,
    salary_text            TEXT NOT NULL DEFAULT '',
    salary_verified        INTEGER NOT NULL DEFAULT 0,

    -- page content (plain text with light formatting)
    summary                TEXT NOT NULL DEFAULT '',
    overview               TEXT NOT NULL DEFAULT '',
    organization_info      TEXT NOT NULL DEFAULT '',
    eligibility            TEXT NOT NULL DEFAULT '',
    required_documents     TEXT NOT NULL DEFAULT '',
    application_procedure  TEXT NOT NULL DEFAULT '',
    important_dates        TEXT NOT NULL DEFAULT '',
    language_details       TEXT NOT NULL DEFAULT '',

    -- sources and dates
    official_source_url    TEXT NOT NULL DEFAULT '',
    application_url        TEXT NOT NULL DEFAULT '',
    published_date         TEXT,                        -- verified publication / opening date
    published_note         TEXT NOT NULL DEFAULT '',
    opens_date             TEXT,                        -- for opportunities that have not opened yet
    deadline_date          TEXT,
    deadline_time          TEXT NOT NULL DEFAULT '',
    deadline_tz            TEXT NOT NULL DEFAULT '',
    deadline_utc           TEXT,                        -- computed, used for comparisons
    deadline_note          TEXT NOT NULL DEFAULT '',
    rolling                INTEGER NOT NULL DEFAULT 0,

    -- verification and workflow
    verification_status    TEXT NOT NULL DEFAULT 'awaiting',
    verification_notes     TEXT NOT NULL DEFAULT '',
    last_verified_at       TEXT,
    discovered_at          TEXT NOT NULL,
    status                 TEXT NOT NULL DEFAULT 'pending',
    source_type            TEXT NOT NULL DEFAULT 'manual',   -- manual | agent (Phase 2)
    confidence             REAL,                              -- agent confidence (Phase 2)
    dedupe_key             TEXT NOT NULL,
    view_count             INTEGER NOT NULL DEFAULT 0,

    meta_title             TEXT NOT NULL DEFAULT '',
    meta_description       TEXT NOT NULL DEFAULT '',
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL
);

CREATE INDEX idx_opp_kind_status ON opportunities(kind, status);
CREATE INDEX idx_opp_deadline ON opportunities(deadline_utc);
CREATE INDEX idx_opp_published ON opportunities(published_date);
CREATE INDEX idx_opp_country ON opportunities(country_code);
CREATE INDEX idx_opp_dedupe ON opportunities(dedupe_key);

CREATE TABLE guides (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    slug             TEXT NOT NULL UNIQUE,
    title            TEXT NOT NULL,
    category         TEXT NOT NULL CHECK (category IN ('scholarship', 'career')),
    summary          TEXT NOT NULL DEFAULT '',
    body             TEXT NOT NULL DEFAULT '',
    status           TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published')),
    author_note      TEXT NOT NULL DEFAULT '',
    published_at     TEXT,
    updated_at       TEXT NOT NULL,
    meta_description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE admin_users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TEXT NOT NULL,
    last_login_at TEXT
);

CREATE TABLE reports (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    reason         TEXT NOT NULL,
    details        TEXT NOT NULL DEFAULT '',
    email          TEXT NOT NULL DEFAULT '',
    status         TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved')),
    created_at     TEXT NOT NULL
);

CREATE TABLE messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL,
    subject    TEXT NOT NULL,
    body       TEXT NOT NULL,
    handled    INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE subscribers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    email       TEXT NOT NULL UNIQUE,
    interests   TEXT NOT NULL DEFAULT '',
    countries   TEXT NOT NULL DEFAULT '',
    consent_at  TEXT NOT NULL,
    created_at  TEXT NOT NULL
);

CREATE TABLE settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL DEFAULT ''
);

CREATE TABLE rate_events (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    bucket  TEXT NOT NULL,
    ip      TEXT NOT NULL,
    at      TEXT NOT NULL
);
CREATE INDEX idx_rate ON rate_events(bucket, ip, at);

CREATE TABLE audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_id   INTEGER,
    action     TEXT NOT NULL,
    entity     TEXT NOT NULL,
    entity_id  INTEGER,
    detail     TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE system_errors (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    level      TEXT NOT NULL,
    message    TEXT NOT NULL,
    path       TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

INSERT INTO settings (key, value) VALUES
    ('site_name', 'Career Scholar'),
    ('tagline', 'Scholarships. Jobs. Your Next Opportunity.'),
    ('owner_name', ''),
    ('contact_email', ''),
    ('postal_address', ''),
    ('adsense_publisher_id', ''),
    ('ga_measurement_id', ''),
    ('search_console_token', ''),
    ('auto_publish', '0');
