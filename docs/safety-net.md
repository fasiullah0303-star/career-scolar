# Safety net: what runs, when, and what it reports

## Before every deploy
```
bash scripts/check.sh
```
Runs the data validation and then every test. Exit status 0 only when both pass.
`bash scripts/check.sh --skip-tests` runs only the data validation (a few seconds).

## 1. Data validation (`flask --app app data-audit`)
Reads the database; changes nothing.

**Contradictions (the run fails, exit status 1):** a closing time in the listing text but none stored; a funding label that disagrees
with the structured funding facts; a deadline time with no time zone; a stored deadline moment with no date; a closing date before the
opening date; a link that is not a web address; a last-checked date in the future.

**Missing information (listed, never fails):** official URL, last-checked date, deadline (date, rolling, or a note), structured funding
fields (scholarships), subject scope, eligible nationalities (scholarships), study country.
`--verbose` lists every listing behind each count. `--report-only` always exits 0.

## 2. Unit tests
`tests/test_phase7_safety_net.py` (days left, match score for a fixture student, funding label, nationality filter, Scholar AI names),
plus the earlier phase tests (`test_phase1_data_accuracy.py` to `test_phase6_layout.py`).

## 3. Student journey in a real browser
`tests/test_e2e_journey.py` runs `tests/e2e/journey.js`: search, nationality filter, profile, results, save, Scholar Manager, shared
profile, upload (including a bad upload), reminder, full backup and restore. Needs Node and Playwright; skipped without them.

## 4. Weekly link check (`flask --app app link-check`)
Checks every official and application link (one request per distinct address) and prints a report, broken links first, with the
listings that use each one. Options: `--open-only`, `--limit N`, `--output FILE`, `--fail-on-broken`.
`blocked` means the site refuses automated visits (403/429): check by hand. `error` means a timeout or server error: try again.

To run it weekly on Railway, add a cron service that runs
`flask --app app link-check --open-only --output /tmp/link-report.txt` once a week and read its log. (Not configured by this change.)

## 5. Report a problem
Readers use "Report a problem" on a listing (saved in `reports`, shown in **Admin > Reports**, with a Resolve button) or the Contact
page with the topic "Problem with a listing" (saved in `messages`, shown in **Admin > Messages**, subject starts with the topic).
