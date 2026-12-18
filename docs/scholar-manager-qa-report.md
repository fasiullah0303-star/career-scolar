# Scholar Manager: final QA report

Branch `claude/scholar-manager` (not merged, no pull request). Screenshots: `docs/qa-screenshots/` (desktop 1280, tablet 768, mobile 390).

## 1. Responsiveness at 768px (and 1280 / 390)
All 11 views (9 sections + opportunity detail + requirements tab) were loaded in Chromium with realistic sample data at three widths.
No horizontal overflow, no JavaScript errors, no tap target under 32px at tablet/mobile. The side menu becomes a slide-in drawer below 960px.
**Defects found and fixed during this review:** hero title unreadable (dark on navy); stat cards cramped and wrapping mid-word; grey shadow strip
along the left edge when the drawer was closed (drawer is now hidden from view and keyboard until opened); duplicate "4/6" in the eligibility ring;
duplicate "Submitted" badge; "Not enough information" badge on opportunities with no requirements.

## 2. Smart Scholarship Matcher regression
The project's own browser suite (`tests/test_e2e_browser.py`: wizard, results, compare, tracker, Scholar AI chats/failures, buddy, mobile layout,
CSP) passes with the Manager changes applied. The 1120-test Python suite has no new failures.

## 3. Upload security and file ownership
Reviewed `app/manager/documents.py` and the file route. Controls: type decided from file bytes (PDF/PNG/JPEG/DOCX); extension must match;
5 MB, 50 files, 100 MB per user; images verified with Pillow and pixel-capped; DOCX zips only have their directory listing read, never unpacked;
random 32-hex storage keys, no extension, `0600` files in `0700` per-user folders outside the web root; only served through an authenticated route
with `no-store`, `nosniff`, attachment by default, restrictive CSP, same-origin resource policy; foreign ids return 404; the database refuses
cross-user links by composite foreign keys; upload and delete are rate-limited and need CSRF.
**Bug found and fixed:** any upload over 512 KB was rejected (413) because the site-wide CSRF check parsed the form before the upload limit was
raised. The check now reads the `X-CSRF-Token` header first. New tests cover a 2 MB upload, HTML/SVG/zip/double-extension/traversal names,
missing CSRF, unauthenticated upload and cross-user read/rename/delete/version/attach attempts.

## 4. Backups
`flask --app wsgi backup` now also writes `manager_files-<same stamp>.tar.gz` next to the database backup. New
`flask --app wsgi manager-restore-files <archive>` restores only regular files shaped `<user id>/<32-hex key>` and never overwrites or escapes the
folder (tested with a hostile archive). `db-info` reports document count and archives and warns in production if documents sit inside the app folder
or have no archive. Not done: automatic pruning of old backups (existing behaviour for database backups too).

## 5. Privacy Policy and Terms
Drafts only, in `docs/legal-drafts/scholar-manager-privacy-and-terms-DRAFT.md`. The live pages are unchanged. **Note:** the current Privacy Policy says the
site does not store CVs or ID documents, which becomes untrue when Scholar Manager launches. Six decisions are listed for you.

## 6. Effects on the original site
Changes outside the new module: `app/__init__.py` (module registration; session lifetime 8h to 30 days), `app/security.py` (CSRF on PUT/PATCH/DELETE,
header-first token read, admin 8h check), `app/admin.py` (records login time), `app/seo.py` (two robots Disallow lines), `app/templates/base.html`
(one "Manager" link in the site sidebar), `app/cli.py` and `app/persistence.py` (backup coverage), one new migration (new tables only), and the migrations
test list. No existing table, route, template or script was removed or altered. No existing PUT/PATCH/DELETE route exists, so extending CSRF breaks nothing.
Robots rule uses `/account/` so unrelated paths such as `/accounting...` are unaffected. Sitemap does not list Manager pages.
Visible change for visitors: a "Manager" item with a "New" badge in the site sidebar. Say if you want it removed or hidden until launch.

## 7. Session lifetimes (tested in `tests/test_session_lifetimes.py`)
Student cookie `Expires` is 30 days. Admin: refused at 8h02m, accepted at 7h58m, refused if the login time is missing. A student session is never an admin session.
Because one cookie lifetime serves both, the admin limit is enforced on the server (the cookie itself may remain in the browser for 30 days but is ignored).
Admins signed in before deployment must log in once more.

## Test results
* New/changed tests: 77 in the Manager, page, migration and session files, all passing.
* Full existing suite: 1120 passed, 48 failed, 10 skipped. The 48 are identical to the baseline on untouched code (date-dependent: seeded listing deadlines
  have passed; 11 in `test_summary_sources_verification.py`, the rest SEO/listing tests). Not caused by this work and not changed.

## Remaining issues / not verified
1. Privacy/Terms wording awaits your approval and legal review (blocking for launch).
2. No virus scanning of uploads; DOCX/PDF are only ever stored and downloaded (PDF/image previews open in a new tab).
3. No encryption at rest beyond the volume; backups of deleted users persist until backups are rotated (no pruning is automated).
4. Email flows (verification, reset, reminders) were only tested with the mail sender mocked; no real SMTP test.
5. Not tested: Firefox/Safari, dark-mode screenshots, screen-reader pass, load test under gunicorn, scheduled reminder job on the host.
6. Concurrent uploads can overshoot the 50-file/100 MB quota by one file (cosmetic).
7. The browser screenshot script for the Manager is not part of the automated suite (the Matcher's is); I can add it.
8. The 48 pre-existing date-dependent failures remain.
