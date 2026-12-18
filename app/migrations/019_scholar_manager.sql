-- Scholar Manager (additive only: new tables, no existing table or row is changed).
--
-- A private, per-user workspace. Every Manager row belongs to a user. Child rows carry user_id as well, and a composite foreign key
-- (opportunity_id, user_id) -> mgr_opportunities(id, user_id) makes the database itself refuse a child row whose owner differs from its parent's.
-- Uploaded files are NOT stored here: only metadata and a random storage key. The files live outside the web root (see app/manager/documents.py).
-- All timestamps are UTC ISO 8601 text; calendar dates are "YYYY-MM-DD".

CREATE TABLE IF NOT EXISTS users (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    email             TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password_hash     TEXT NOT NULL,
    display_name      TEXT NOT NULL DEFAULT '',
    email_verified_at TEXT,
    status            TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'disabled')),
    created_at        TEXT NOT NULL,
    last_login_at     TEXT
);

-- Single-use tokens for email verification and password reset. Only a SHA-256 of the token is stored.
CREATE TABLE IF NOT EXISTS user_tokens (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    purpose    TEXT NOT NULL CHECK (purpose IN ('verify_email', 'reset_password')),
    token_hash TEXT NOT NULL UNIQUE,
    expires_at TEXT NOT NULL,
    used_at    TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_user_tokens_user ON user_tokens (user_id, purpose);

-- The student's academic profile, in the same schema as the Smart Scholarship Matcher's profile (matcher/validators.py).
CREATE TABLE IF NOT EXISTS mgr_profiles (
    user_id      INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    profile_json TEXT NOT NULL DEFAULT '{}',
    updated_at   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mgr_preferences (
    user_id          INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    email_reminders  INTEGER NOT NULL DEFAULT 0 CHECK (email_reminders IN (0, 1)),
    deadline_lead    INTEGER NOT NULL DEFAULT 7 CHECK (deadline_lead BETWEEN 1 AND 60),
    timezone         TEXT NOT NULL DEFAULT 'UTC',
    updated_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mgr_opportunities (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id               INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    source_opportunity_id INTEGER REFERENCES opportunities(id) ON DELETE SET NULL,   -- set when imported from the public listings
    category              TEXT NOT NULL DEFAULT 'scholarship' CHECK (category IN ('scholarship', 'research_internship', 'university_job', 'other')),
    title                 TEXT NOT NULL,
    organization          TEXT NOT NULL DEFAULT '',
    country_code          TEXT NOT NULL DEFAULT '',
    application_url       TEXT NOT NULL DEFAULT '',
    deadline_date         TEXT,
    deadline_time         TEXT NOT NULL DEFAULT '',
    deadline_tz           TEXT NOT NULL DEFAULT '',
    deadline_utc          TEXT,
    notes                 TEXT NOT NULL DEFAULT '',
    status                TEXT NOT NULL DEFAULT 'planning' CHECK (status IN (
        'planning', 'not_started', 'in_progress', 'ready_to_apply', 'submitted', 'under_review', 'interview', 'accepted', 'rejected', 'withdrawn')),
    requirements_complete INTEGER NOT NULL DEFAULT 0 CHECK (requirements_complete IN (0, 1)),   -- the user says every requirement from the official page is entered
    status_changed_at     TEXT NOT NULL,
    created_at            TEXT NOT NULL,
    updated_at            TEXT NOT NULL,
    UNIQUE (id, user_id)
);
CREATE INDEX IF NOT EXISTS idx_mgr_opp_user_status   ON mgr_opportunities (user_id, status);
CREATE INDEX IF NOT EXISTS idx_mgr_opp_user_deadline ON mgr_opportunities (user_id, deadline_utc);
CREATE INDEX IF NOT EXISTS idx_mgr_opp_user_created  ON mgr_opportunities (user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_mgr_opp_source        ON mgr_opportunities (source_opportunity_id);

CREATE TABLE IF NOT EXISTS mgr_requirements (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL,
    user_id        INTEGER NOT NULL,
    kind           TEXT NOT NULL CHECK (kind IN (
        'education_level', 'min_grade', 'nationality', 'country', 'age', 'subject', 'language', 'experience', 'other')),
    label          TEXT NOT NULL,                          -- what the official source says, in the user's or the listing's words
    value_json     TEXT NOT NULL DEFAULT '{}',             -- typed value, shape depends on kind (see app/manager/eligibility.py)
    source         TEXT NOT NULL DEFAULT 'user' CHECK (source IN ('user', 'imported')),
    self_confirmed INTEGER NOT NULL DEFAULT 0 CHECK (self_confirmed IN (0, 1)),   -- the user states they meet a requirement we cannot check
    position       INTEGER NOT NULL DEFAULT 0,
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL,
    FOREIGN KEY (opportunity_id, user_id) REFERENCES mgr_opportunities (id, user_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_mgr_req_opp ON mgr_requirements (opportunity_id);

-- A snapshot each time the user runs an eligibility assessment (the live result is always recomputed; snapshots show history and staleness).
CREATE TABLE IF NOT EXISTS mgr_assessments (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL,
    user_id        INTEGER NOT NULL,
    method_version TEXT NOT NULL,
    input_hash     TEXT NOT NULL,                          -- hash of the profile and requirements this run used
    overall        TEXT NOT NULL,
    verified_count INTEGER NOT NULL,
    total_count    INTEGER NOT NULL,
    details_json   TEXT NOT NULL DEFAULT '[]',
    created_at     TEXT NOT NULL,
    FOREIGN KEY (opportunity_id, user_id) REFERENCES mgr_opportunities (id, user_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_mgr_assess_opp ON mgr_assessments (opportunity_id, created_at);

CREATE TABLE IF NOT EXISTS mgr_documents (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id            INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category           TEXT NOT NULL CHECK (category IN (
        'cv', 'sop', 'transcript', 'degree', 'recommendation', 'passport', 'language_certificate', 'other')),
    title              TEXT NOT NULL,
    description        TEXT NOT NULL DEFAULT '',
    expiry_date        TEXT,
    current_version_id INTEGER,
    created_at         TEXT NOT NULL,
    updated_at         TEXT NOT NULL,
    UNIQUE (id, user_id)
);
CREATE INDEX IF NOT EXISTS idx_mgr_doc_user_cat ON mgr_documents (user_id, category);

CREATE TABLE IF NOT EXISTS mgr_document_versions (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id   INTEGER NOT NULL,
    user_id       INTEGER NOT NULL,
    version_no    INTEGER NOT NULL,
    storage_key   TEXT NOT NULL UNIQUE,                    -- random name of the file on disk; never the user's file name
    original_name TEXT NOT NULL DEFAULT '',
    mime          TEXT NOT NULL,
    size_bytes    INTEGER NOT NULL,
    sha256        TEXT NOT NULL,
    uploaded_at   TEXT NOT NULL,
    UNIQUE (document_id, version_no),
    FOREIGN KEY (document_id, user_id) REFERENCES mgr_documents (id, user_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_mgr_docver_doc ON mgr_document_versions (document_id);

-- The documents an opportunity asks for, and which vault document answers each one. A vault document may answer many.
CREATE TABLE IF NOT EXISTS mgr_required_documents (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL,
    user_id        INTEGER NOT NULL,
    category       TEXT NOT NULL CHECK (category IN (
        'cv', 'sop', 'transcript', 'degree', 'recommendation', 'passport', 'language_certificate', 'other')),
    label          TEXT NOT NULL,
    required       INTEGER NOT NULL DEFAULT 1 CHECK (required IN (0, 1)),
    document_id    INTEGER,
    review_state   TEXT NOT NULL DEFAULT 'pending' CHECK (review_state IN ('pending', 'ok', 'needs_review')),
    position       INTEGER NOT NULL DEFAULT 0,
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL,
    FOREIGN KEY (opportunity_id, user_id) REFERENCES mgr_opportunities (id, user_id) ON DELETE CASCADE,
    -- No ON DELETE action on purpose: SET NULL on a composite key would also null user_id. documents.delete() detaches the links first.
    FOREIGN KEY (document_id, user_id) REFERENCES mgr_documents (id, user_id)
);
CREATE INDEX IF NOT EXISTS idx_mgr_reqdoc_opp ON mgr_required_documents (opportunity_id);
CREATE INDEX IF NOT EXISTS idx_mgr_reqdoc_doc ON mgr_required_documents (document_id);

CREATE TABLE IF NOT EXISTS mgr_tasks (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    opportunity_id INTEGER NOT NULL,
    user_id        INTEGER NOT NULL,
    title          TEXT NOT NULL,
    notes          TEXT NOT NULL DEFAULT '',
    auto_key       TEXT,                                   -- set on generated tasks ("eligibility", "doc:12", "submit"); NULL on the user's own
    required_doc_id INTEGER,
    status         TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'done')),
    due_date       TEXT,
    completed_at   TEXT,
    position       INTEGER NOT NULL DEFAULT 0,
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL,
    FOREIGN KEY (opportunity_id, user_id) REFERENCES mgr_opportunities (id, user_id) ON DELETE CASCADE,
    FOREIGN KEY (required_doc_id) REFERENCES mgr_required_documents (id) ON DELETE SET NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_mgr_task_autokey ON mgr_tasks (opportunity_id, auto_key) WHERE auto_key IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_mgr_task_user_status ON mgr_tasks (user_id, status, due_date);

CREATE TABLE IF NOT EXISTS mgr_reminders (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    opportunity_id INTEGER,
    kind           TEXT NOT NULL DEFAULT 'custom' CHECK (kind IN (
        'deadline', 'missing_document', 'incomplete_form', 'document_review', 'follow_up', 'custom')),
    title          TEXT NOT NULL,
    notes          TEXT NOT NULL DEFAULT '',
    remind_at      TEXT NOT NULL,                          -- "YYYY-MM-DD"
    priority       TEXT NOT NULL DEFAULT 'normal' CHECK (priority IN ('low', 'normal', 'high')),
    status         TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'done', 'dismissed')),
    email_sent_at  TEXT,
    created_at     TEXT NOT NULL,
    updated_at     TEXT NOT NULL,
    FOREIGN KEY (opportunity_id, user_id) REFERENCES mgr_opportunities (id, user_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_mgr_rem_user ON mgr_reminders (user_id, status, remind_at);
CREATE INDEX IF NOT EXISTS idx_mgr_rem_opp  ON mgr_reminders (opportunity_id);

-- Append-only history of what happened to each application.
CREATE TABLE IF NOT EXISTS mgr_activity (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    opportunity_id INTEGER,
    event          TEXT NOT NULL,
    summary        TEXT NOT NULL,
    meta_json      TEXT NOT NULL DEFAULT '{}',
    created_at     TEXT NOT NULL,
    FOREIGN KEY (opportunity_id, user_id) REFERENCES mgr_opportunities (id, user_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_mgr_act_opp  ON mgr_activity (opportunity_id, created_at);
CREATE INDEX IF NOT EXISTS idx_mgr_act_user ON mgr_activity (user_id, created_at);
