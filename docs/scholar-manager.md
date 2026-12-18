# Scholar Manager

A separate premium tool inside Scholar Career for managing the opportunities a student has *chosen* to pursue. It does not discover
scholarships (that is the Smart Scholarship Matcher) and it never submits anything to an external site.

## Modes: local (default, testing phase) and accounts
`MANAGER_MODE` selects how the workspace is stored. Nothing else about the tool changes.

| | `local` (default) | `accounts` (kept for later) |
|---|---|---|
| Who can use it | anyone, no signup or login | logged-in students |
| Where the data lives | the visitor's own browser: IndexedDB (`static/js/manager/local-store.js`) | the site database + `MANAGER_STORAGE_DIR` |
| Documents | Blobs in the browser; the server only checks the bytes in memory and discards them | files on the server volume |
| Server-side personal data | none | everything |
| Lost when | the visitor clears site data, uses private browsing, or changes device/browser | never (backups cover it) |
| Email (reset, confirmation, reminders) | not available | needs SMTP |

How local mode works: the page script sends ONE stateless call per action, `POST /scholar-manager/api/local` with `{method, path, body, ws}`
(`ws` = the workspace rows from IndexedDB). `app/manager/local.py` loads them into a throw-away in-memory copy of the Manager schema, runs the
unchanged Manager code (`dbx.get_db()` returns that copy), returns the tables that changed and drops the copy. Nothing is written to the site
database or to disk, and the request body is never logged. The direct `/scholar-manager/api/*` routes and `/account/*` are not served in local mode.

Going back to accounts or adding cloud sync later: set `MANAGER_MODE=accounts` (everything in `auth.py` and the tables are still there), or replace
`local-store.js` with a store that talks to a server, behind the same `SM.api(method, path, body)` contract.

## UX improvements (branch `claude/manager-ux-improvements`)

- **One status system.** Not Started, Preparing, Ready to Apply, Applied, Interview, Accepted, Rejected (plus Withdrawn). The stored keys did not change (the database CHECK allows exactly these); `config.LEGACY_STATUS` maps the older names when a record is read (`planning` is Not Started, `under_review` is Applied), so no record is rewritten and history is kept. Status is chosen by the student and never changes eligibility; Eligibility and checklist progress are separate indicators.
- **Plain eligibility language.** Per requirement: Meets Requirement / Does Not Meet / Needs Confirmation, with the requirement, "Your information", the basis (confirmed from the profile, confirmed by you, or an estimate) and the explanation. Missing information is Needs Confirmation, never a failure; unknown is never success. Internal keys (`pass/fail/unknown`, `confirmed/estimated/...`) did not change.
- **Requirements extractor** (`extractor.py`, `POST opportunities/<id>/extract` then `extract/confirm`). Candidates only: every item shows the exact words it came from, is "found" or "uncertain", and nothing is saved or marked as met until the student reviews, edits and confirms. With AI: strict JSON, every item must quote the pasted text (others are dropped), numbers must appear in the quote, country lists are always "uncertain". Without AI (or when the answer is unusable): pattern rules for IELTS/TOEFL, CGPA/percentage, age, experience, degree level and documents. Only the pasted official text is sent to the AI provider. The text is kept in `mgr_opportunities.requirements_text`.
- **One-click add.** `manager-add.js` (+ `local-store.js`) on listing pages and Matcher results: copies title, organization, category, country, deadline, description, source link and the requirements the listing states; reports which details are missing; never imports the same listing twice (`source_opportunity_id`); the button turns into "In Scholar Manager: open". It gets a form token from `GET /scholar-manager/csrf` (local mode only, never cached) because public pages are cached.
- **Vault.** Same-category documents are suggested per required document; nothing is attached until the student clicks "Use this document"; the same exact file (SHA-256) cannot be uploaded twice; one document can serve many opportunities.
- **Your next step** (`insights.next_step`) is recomputed from the records on every Overview load. The first-time guide is client-side (`localStorage sm_onboard`): shown only for a workspace that was empty on its first Overview load, ticks only from real records, can be skipped, never returns.
- **Deadlines & Reminders** in one page (overdue / due soon / upcoming + own reminders, edit supported, duplicates refused with 409). Optional browser notifications (`notify.js`): permission is requested only on the button click; they work only while a Scholar Manager page is open; never email. Without permission, in-app reminders are unchanged. Deadline times without a zone are shown as UTC.
- **Assistant** is the Scholar Manager Application Assistant: the page states what it can and cannot do, answers use the records (requirements with results, documents, tasks, next step), answers carry links to the relevant sections, and the backup provider never receives records.
- **Storage change:** migration `020_manager_ux.sql` adds the optional texts `description`, `source_url`, `requirements_text` in (a new table `mgr_opportunity_details`, one optional row per opportunity; no existing table is altered, and the migration is re-runnable). A workspace saved before this still loads (missing columns read as empty).

## Where things live
| Area | Location |
|---|---|
| Module | `app/manager/` (registered by one line in `app/__init__.py`) |
| Pages | `/scholar-manager/...` (`pages.py`), accounts `/account/...` (`auth.py`) |
| JSON API | `/scholar-manager/api/...` (`api.py`) |
| Templates / CSS / JS | `app/templates/manager/`, `app/static/css/manager.css`, `app/static/js/manager/` |
| Migration | `app/migrations/019_scholar_manager.sql` (additive only: new tables, nothing altered or dropped) |
| Tests | `tests/test_manager_api.py`, `tests/test_manager_pages.py` |
| CLI | `flask manager-send-reminders`, `manager-set-password`, `manager-sweep-files` |

## Data model
`users`, `user_tokens`, `mgr_profiles`, `mgr_preferences`, `mgr_opportunities`, `mgr_requirements`, `mgr_assessments`, `mgr_documents`,
`mgr_document_versions`, `mgr_required_documents`, `mgr_tasks`, `mgr_reminders`, `mgr_activity`. Every child row carries `user_id`, and
child tables reference `(opportunity_id, user_id)` with a composite foreign key, so the database itself refuses a row that points at
another user's opportunity.

## Security
* Student accounts are separate from admin accounts (`session["user_id"]` vs `session["admin_id"]`); a student session never reaches `/admin`.
* Foreign ids answer **404**, never 403. Ownership is checked before input is validated.
* Files are stored outside the web root as `<storage>/<user_id>/<random key>`, served only through an authenticated route with
  `Cache-Control: private, no-store`, `nosniff` and attachment disposition (inline preview only for PDF/PNG/JPG). Type is detected from
  the file's bytes, not its name; 5 MB per file, 50 files and 100 MB per user.
* CSRF is enforced on every non-GET method (POST/PUT/PATCH/DELETE) site-wide.
* Passwords: Werkzeug hashes, 10-128 characters. Verification/reset tokens are random, single use, expire, stored only as SHA-256.
* Login, signup, upload, assistant and delete actions are rate-limited.
* Admin sessions now expire after 8 hours (student sessions last 30 days). Existing admin sessions must log in once more.

## Honest by design
* Eligibility only uses requirements the user entered (or a listing states). It never shows a percentage; it shows "verified of total"
  and one of `confirmed`, `estimated`, `not eligible`, `unknown`. See `docs/scholar-manager-eligibility.md`.
* "Ready to Apply" means the records look complete; it is not "Submitted".
* The AI assistant gets a server-built fact sheet of the user's own records. The backup provider never receives it. When no provider is
  available the assistant answers deterministically from the same records.

## Operations
* **Backups:** the database *and* the manager file directory (default `<data dir>/manager_files`) must be backed up together.
* **Email** (verification, reset, reminders) works only when the site's existing SMTP variables are set; everything else works without it.
* Schedule `flask manager-send-reminders` daily if email reminders are wanted.

## Known limitations
No virus scanning and no application-level encryption at rest (rely on the volume); SQLite on a single volume; eligibility is bounded by
what was entered; email features need SMTP; the "Premium" label is branding only (no billing).
