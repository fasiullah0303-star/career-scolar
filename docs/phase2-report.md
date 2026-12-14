# Scholar Career, Phase 2: final report

Branch `claude/phase2-seo-trust-17972610691539` (from `main` at `ce61bae`). Not merged, not deployed, no production
setting, DNS record or database touched. Evidence date: 14 Dec 2026.

## A. Problems found (plain language)

1. **Analytics cookies before consent.** A first visit to the live site set Google Analytics cookies (`_ga`, `_ga_MBEG5147HH`,
   400 days) with no banner, while the Cookie Policy said the site used no analytics cookies.
2. **Database persistence is unproven.** The site stores everything (listings, admin edits, subscribers) in one SQLite file.
   By default that file is inside the application folder, which Railway discards on every deploy unless a volume is
   attached. The live data shows the database was built from an empty file on 14 Dec. Whether it survives the next deploy is not
   known from the code alone.
3. **Same date everywhere.** All 223 scholarship pages, 227 job pages and 33 guides said they were published and modified on
   14 Dec 2026, in their JSON-LD and in `sitemap.xml`, while the visible "Published" date said something else.
4. **Repetitive FAQs.** 1,391 scholarship FAQ entries use only 330 different questions, 1,181 job entries only 137. "How can
   students apply?" appeared on 202 scholarship pages (and on job pages, where "students" is wrong) with a generic answer; 58
   answers were three words or fewer.
5. **Indexing cannot be confirmed.** The sitemap, canonicals and robots are clean, but whether Google indexed anything is
   visible only in Search Console, which was not available.
6. **`www.scholarcareer.com` does not exist** (DNS says NXDOMAIN).
7. **`/favicon.ico` returned 404.**
8. **Organization data was thin** (SVG logo, no contact point).
9. **JobPosting had no pay or identifier.**
10. **`/deadlines` is heavy** (460 rows, 286 KB, 6,300 elements) and slow on the server.
11. **No cache validators** on HTML, so every revisit re-downloaded the page.

## B. Root causes (evidence)

| # | Cause | Where |
|---|---|---|
| 1 | GTM loader was inline in every page head; GTM fires GA4 on load. Cookie page text was never updated. | `app/templates/base.html` (before), `pages/cookies.html`; live cookie measurement |
| 2 | `DATABASE_PATH` defaults to `<app>/instance/career_scholar.db`; repo has only a `Procfile`, no Railway config. 450 live listings all have `created_at = 2026-12-14` and the 5 seed listings whose deadlines passed 7 to 14 Dec return 404 live, so the live DB was built from empty after 12:00 London on 14 Dec. | `app/__init__.py`, `app/bootstrap.py`, live JSON-LD |
| 3 | JSON-LD and sitemap used `created_at` / `updated_at`, which are the day a row was inserted (the database build day). | `app/public.py`, `app/seo.py` (before) |
| 4 | Hand-written Q&A per listing plus template questions derived in `app/opportunities.py`; the apply answer was generic ("the Application process section lists the steps we hold"). | `app/opportunities.py` `derived_faqs` |
| 5 | Search Console not accessible; no verification tag in the HTML. | `docs/indexing-verification.md` |
| 6 | No `www` record at Spaceship (the DNS host). | public DNS lookups |
| 7 | Only an SVG icon was linked; no `/favicon.ico` route. | `base.html`, `app/public.py` |
| 10 | Server time was almost all `enrich()` building a quick answer, summary rows and FAQs the calendar never shows, plus repeated `strptime`. | profile of `/deadlines` |
| 11 | No `after_request` validator for HTML. | `app/__init__.py` |

## C. Fixes implemented (files)

* **P1 consent** (`bac04a4`): `app/templates/base.html` (no GTM in HTML; banner with Reject all / Accept all / Settings),
  `app/static/js/site.js` (loads GTM/GA/AdSense only after consent, Google Consent Mode, choice in `localStorage` for 180 days,
  withdrawing deletes `_ga*` cookies), `app/security.py` (no inline nonce), `app/static/css/site.css`,
  `pages/cookies.html` and `pages/privacy.html` (match the behaviour), `docs/cookie-consent.md`.
* **P2 persistence** (`a12cbf6`): read-only `app/persistence.py`, `flask --app wsgi db-info` (`app/cli.py`), startup
  warnings, an Admin > System "Database and storage" panel, `docs/database-persistence.md` (risk register, safe verification
  steps, backup and restore runbook). No data or path changed.
* **P3 dates** (`c1f7bd1`): migration `013_content_dates.sql` (two nullable columns, two triggers),
  `app/opportunities.py`, `app/public.py`, `app/seo.py`, `app/compare.py`, `templates/guide.html`, `docs/dates-and-lastmod.md`.
* **P4 FAQs** (`3080995`): `app/opportunities.py` (derived answers are the listing's own application steps; no stated pay
  means no pay question; bare-date answers become sentences), `seed/listing_corrections_p2.json` (18 exact-match guarded
  rows) with the same final text in `seed/opportunities.json`, `app/bootstrap.py` (`faq` correctable, fix pack 5).
* **P5 indexing** (`f01547e`): `docs/indexing-verification.md`.
* **Secondary** (`a13b2d2`): favicon (`app/public.py`, `base.html`, three images), Organization (`app/schema.py`), JobPosting
  (`app/public.py`), `/deadlines` speed (`app/opportunities.py`, `app/growth.py`, `app/utils.py`), cache validators and the
  www redirect (`app/__init__.py`), `docs/phase2-technical.md`.

## D. Tests

| Run | Result |
|---|---|
| Baseline, `main` at `ce61bae`, clean worktree | 45 failed, 429 passed (474 tests) |
| Phase 2 branch, full suite | **40 failed, 530 passed (570 tests)** |
| New failures vs baseline | **none** (the 40 failures are a strict subset of the 45) |
| Baseline failures that now pass | 5 (3 Google fingerprint tests regenerated on purpose for P1; 2 sitemap tests that had a fixed closed-listing path) |
| New tests | 96: `test_consent.py` 22 (real Chromium), `test_persistence.py` 7, `test_dates.py` 24, `test_faq.py` 12, `test_phase2_technical.py` 31 |
| Existing tests changed on purpose | `test_gtm`, `test_google_integrations`, `test_phase_a`, `test_phase_b_meta`, `test_sitemap`, `test_ai_friendly_pages`, `test_structured_data_and_quality` (they asserted the old behaviour that Phase 2 deliberately changes) |

The 40 remaining failures fail on `main` too (11 `test_summary_sources_verification`, 7 `test_app`, 6
`test_bing_indexnow_visibility`, 5 `test_seo`, 4 `test_phase_d_audience_hubs`, 3 `test_phase_c_linking`, 2 `test_phase_b_meta`,
2 `test_growth`, and others). They are not caused by this work and were not investigated individually beyond the ones fixed.
The Chromium tests need Playwright, which is a development tool only and is not added to the requirements; they skip if it is absent.

## E. Data safety

* **Listings.** Seed: 455 entries before, 455 after, 0 removed, 0 added. A database built from it has 450 listings
  because the application never seeds a listing whose deadline has passed (5 of the 455 had closed before the build; they
  return 404 on live and are not part of this work). The user-facing "455" is the seed count.
* **Upgrade rehearsal.** A database built by the old code (normal boot), then started with the new code: 450 listings
  before and after, 0 removed; only one column changed in any row (`faq`, 18 rows); guides 33 and 33; `subscribers`,
  `admin_users`, `messages` unchanged; migration 013 applied; only the setting `seed_data_fix_pack` changed (4 to 5);
  `PRAGMA integrity_check` ok.
* **Records modified on deploy:** the `faq` text of 18 listings (each only if it still equals the exact old text, so an
  admin edit is never replaced; old and new text are in `seed/listing_corrections_p2.json`). Nothing deleted.
* **Migration required:** yes, `013_content_dates.sql`, applied automatically at start. Additive: two nullable columns and
  two triggers; nothing existing is altered. Rehearsed: the previous code started normally on the migrated database, served the main pages and accepted a write, so rolling the code back is safe.
* **Database persistence verified:** **No.** Marked unverified, with the exact checks in `docs/database-persistence.md`.
* No production setting, volume, DNS record, deployment or database was touched.

## F. SEO results

| Item | Status |
|---|---|
| P1 consent | **Done and tested** (no Google request or `_ga*` cookie before a choice; Reject, Accept, Settings and withdrawal work; content works without consent; policy matches) |
| P2 persistence | Investigated; **unverified**; documented and instrumented |
| P3 dates | **Done**: listing pages carry no fake `lastmod`; guides carry their publication day; `datePublished` equals the visible "Published" date |
| P4 FAQs | **Done**: 58 short answers to 0, specific apply answers, similar pages kept and differentiated |
| P5 indexing | Technical signals verified; **actual indexing not verifiable** (no Search Console) |
| 6 www | Investigated; redirect code added; **DNS and Railway steps await approval** |
| 7 favicon | Done |
| 8 Organization | Done with real data only; `sameAs` empty until real profiles are entered |
| 9 JobPosting | `baseSalary` on 34 of 87, `identifier` on 2 of 87; `directApply` deliberately not added |
| 10 `/deadlines` | 98 ms to 63 ms in-process; nothing hidden from crawlers |
| 11 cache | ETag and 304 for public HTML, sitemap, robots; admin, API, cookie-setting and static responses untouched |

Before and after (same fresh database): sitemap `lastmod` for 223 scholarships, 227 jobs and 33 guides was all `2026-12-14`
(also live today); now listings have none until edited and guides show `2026-11-30`, `2026-12-01` or `2026-12-07`. For
`kaust-fellowship-fall-2027`: before `datePublished 2026-12-14`, `dateModified 2026-12-14`, visible Published 28 Sep 2026;
after `datePublished 2026-09-28`, no `dateModified`. FAQ: scholarship pages still have 1,391 entries (331 distinct questions, was 330) because the common questions are kept
on purpose; what changed is that the answers are now specific. Job pages went from 1,181 to 1,162 entries (the "pay not stated"
filler is gone). Answers of three words or fewer: 58 to 0.

## G. Remaining issues (could not verify or safely fix)

1. **Live persistence** and the Railway volume settings: needs the dashboard (or Admin > System) to confirm.
2. **GTM container contents.** Consent here controls whether the container loads at all. Confirm the container holds only
   analytics tags (no advertising or remarketing tags) and ideally uses Consent Mode.
3. **GA4 data retention and Google Signals** are set inside GA4, not visible from outside.
4. **Search Console**: ownership method (see the risk in `docs/indexing-verification.md` section 3), sitemap submission and
   every indexing number.
5. **`www` DNS** (steps in `docs/phase2-technical.md`; Spaceship and Railway access needed).
6. **Legal compliance is not claimed.** The banner and policy match what the code does. Whether that satisfies the law that
   applies to your visitors (UK, EU, Pakistan and others) needs your own advice.
7. **Historic modification dates** are not backfilled beyond what the database proves. Pages with no known publication date
   show none.
8. **Other similar pages** (Manchester 2, Canterbury 6, Inria 31) are separate vacancies with distinct official links; only
   the Inria PhD/postdoc pair on the same topic and the UQ and Lund groups needed an extra differentiating question.
9. **`directApply`** needs per-employer knowledge the data does not hold.
10. Live first-byte time of `/deadlines` includes network and hosting, which could not be measured here.

## H. Deployment instructions (wait for explicit approval before any of this)

1. **Read-only checks in Railway first:** Variables (`DATABASE_PATH`, `BACKUP_DIR`) and the Volumes tab, per
   `docs/database-persistence.md`. If there is no volume, creating one and setting `DATABASE_PATH` is a production change that
   needs your approval and a backup plan; do it before relying on persistence.
2. **Back up the live database** before the deploy (`flask --app wsgi backup`, or the volume snapshot), because this release
   runs migration 013 and fix pack 5 on it.
3. **Search Console:** open Settings > Ownership verification. If the method is Tag Manager or Analytics, add the HTML tag
   (Admin > Settings) or a DNS TXT record first.
4. **Review** the branch diff, then merge it into `main` yourself (or ask me to open a pull request). Railway then deploys.
5. **After the deploy:**
   * DevTools > Application > Cookies on a private window: no `_ga*` before choosing; Accept shows them; Reject keeps them away.
   * Admin > System: migration `013_content_dates` applied, the Database and storage panel, listing count unchanged.
   * `https://scholarcareer.com/favicon.ico` returns 200; `sitemap.xml` shows no `lastmod` on listing URLs.
   * View source of one listing: JSON-LD `datePublished` equals the visible Published date and there is no `dateModified`.
   * `/deadlines` loads; a second request with `If-None-Match` returns 304.
6. **Rollback:** revert the merge and redeploy; migration 013 is additive and harmless to older code; restore the backup
   only if data ever looks wrong.
7. **Afterwards, with your approval:** the `www` DNS and Railway domain steps, and submitting the sitemap in Search Console.
