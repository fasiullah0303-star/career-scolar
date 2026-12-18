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
