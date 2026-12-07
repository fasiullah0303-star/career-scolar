# SEO implementation log (phases A–F)

Each phase lists what changed, the files touched, the measured before/after, and the Google-integration check that ran
with it. Google integrations (Tag Manager `GTM-PD6ZQF8P`, GA4 inside GTM, Search Console, AdSense, `/ads.txt`, sitemap) are
protected by `tests/test_google_integrations.py`, which compares every phase's output with the snapshot taken before any SEO change.

## Phase A: closed pages are kept; JobPosting only for genuine vacancies (commit b4d7cb4)
* Expired listings are no longer deleted by default (`expire_scope = none`); the owner can still choose "imported only" or "all" in Admin → Automatic import. Recurring listings are never deleted.
* `recurring` and `next_cycle_note` columns (migration 010, additive). A closed recurring listing stays indexable and in the sitemap, with a "closed, next call" note.
* JobPosting structured data only for verified, open, genuine vacancies with a posted date, deadline and country.
* Files: `app/autoimport.py`, `app/bootstrap.py`, `app/admin.py`, `app/opportunities.py`, `app/public.py`, `app/seo.py`, `app/templates/detail.html`, admin templates, `app/migrations/010_keep_closed_pages.sql`.
* Google check: full suite green; no change to `base.html`, `security.py`, `site.js`, `_macros.html`, `/ads.txt`.
* Not recoverable: if the production database already ran the earlier start-up purge (PR #26), listings deleted then are gone.

## Phase B: a written title and description for every listing
* All 171 seed listings now carry a hand-written `meta_title` (≤ 60 characters) and `meta_description` (≤ 155), using only facts the listing states (name, place, deadline, funding amounts). Nothing is cut with "…".
* 33 programmes that repeat every year are marked `recurring` with a plain note ("offered in annual rounds; check the official page"). Humboldt and Aga Khan carry the dates their listings state.
* Databases seeded earlier receive the wording through `bootstrap.apply_seo_pack` (once per `SEO_PACK`): only **blank** fields are filled, so anything typed in the admin panel is kept; no visible text, URL, deadline or `updated_at` changes.
* `plain_text` ends on a full sentence when one finishes in the last 45% of the allowance; `fit_title` cuts at a natural break (colon, dash, comma) before it cuts a word. Both affect only generated text (hubs, imported listings).
* Generator and wording: `seo-research/tools/build_meta_pack.py`, `seo-research/tools/meta_hand.py`.
* Files: `seed/opportunities.json` (SEO keys only), `app/bootstrap.py`, `app/utils.py`, `app/public.py`, tests.

| Measured on the 170 listing pages a fresh database serves | Before | After |
|---|---|---|
| Titles over 60 characters or cut with "…" | 48 | **0** |
| Descriptions cut with "…" | 88 | **0** |
| Unique titles / unique descriptions | 170 / 170 | 170 / 170 |
| Longest description | 158 | 155 |

* Tests: `tests/test_phase_b_meta.py` (14). Google check: listing pages carry exactly the baseline Tag Manager, AdSense and CSP fingerprint; script hosts unchanged.
* Full suite: 276 passed.

## Phase C: internal linking and hygiene
* Every listing page now ends with "Browse similar opportunities": links to its country hub(s) and to the level, funding, Europe, no-IELTS and international hubs it fits. A hub is linked only when it has at least 3 open listings, i.e. when it is in the sitemap and indexable (`growth.hubs_for`); thin pages are never linked.
* Country lists (`/countries`, home, hub sidebars) count a listing for its own country **and** for each "other country" it names, the same rule `country_items` and the sitemap use. Before, a country whose page was in the sitemap could be missing from `/countries` (Czechia was).
* Hub and country titles no longer carry a changing "(N open)" count; the title is the stable "Name | Scholar Career" and still fits in 60 characters.
* `robots.txt`: added `Disallow: /calendar/` (.ics downloads). Every earlier rule and the `Sitemap:` line are unchanged; the downloads still work for visitors.
* Guide pages emit `Article` + `BreadcrumbList` in one JSON-LD graph (Home › Guides › title), matching the visible breadcrumb.
* Files: `app/growth.py`, `app/public.py`, `app/seo.py`, `app/templates/detail.html`, `app/static/css/site.css` (two small rules), `tests/test_phase_c_linking.py` (13 tests; 8 of them fail on the pre-SEO code).
* Google check: `base.html`, `security.py`, `site.js`, `_macros.html`, `/ads.txt` untouched; the changed pages carry exactly the baseline Tag Manager / AdSense / CSP fingerprint; `robots.txt` keeps the `Sitemap:` line.

| Measured on a fresh database (170 listing pages, 25 indexable country pages) | Before | After |
|---|---|---|
| Indexable country pages not linked from `/countries` | 1 (Czechia) | **0** |
| Links from a listing page body to hub pages (average) | 0 | **2.25** |
| Hub titles carrying a changing "(N open)" | 31 | **0** |
| `/calendar/*.ics` blocked for crawlers | no | yes |
| Guide pages with BreadcrumbList data | no | yes |

## Phase D: nationality eligibility and audience pages
* New column `eligible_countries` (migration 011, additive: one column, blank default, no listing touched). It holds the nationalities a listing's **own official-page wording** names (`,PK,IN,`) or `,ALL,` when the page says every nationality may apply. Empty means "not recorded", never "not eligible". Admin form: new multi-select with that rule in its hint.
* Filled for 15 of 171 seed listings, each with the exact words that justify it (`seo-research/ELIGIBILITY-EVIDENCE.md`; the generator refuses to write a value whose quoted words are not in the listing). Not inferred: "non-EU/EEA", "countries outside the EU", "visa-sensitive countries", "eligible countries of origin", or a previous cycle's applicants (Uppsala, Twente, Radboud, Aalto, Helsinki, CEU, Ernst Mach, ANSO, Stipendium Hungaricum are left blank).
* Audience pages `/scholarships-for-pakistani-students` and `/scholarships-for-indian-students` are real pages while **at least 8 open, verified or partially verified listings** state eligibility (`min_open`). Below that, the address redirects to `/scholarships-for-international-students` with a **temporary (302)** redirect, and the page is out of the sitemap and out of every internal link, so the pages never shrink into thin content. Intro, FAQ and guide links say plainly that nationality eligibility is not the same as qualifying and that unclear listings are left out.
* Listing pages gain an "Open to" line (only when recorded) and link to the audience pages they belong to, first among the hub chips.
* Existing databases receive the values once, for blank fields only (`SEO_PACK` 2), so an admin's own entry is never replaced.
* `/scholarships-without-ielts`: no code change was needed beyond the stable title (Phase C). It stays hidden (0 open, `noindex`, not in the sitemap) because **no scholarship states that IELTS is not required**; the one statement in the data (OIST internship) is not a scholarship. The page fills itself and becomes indexable at 3 listings once the owner marks `language_req` from official pages. Nothing was guessed.
* Files: `app/migrations/011_eligible_countries.sql`, `app/opportunities.py`, `app/admin.py`, `app/templates/admin/opportunity_form.html`, `app/templates/detail.html`, `app/growth.py`, `app/public.py`, `app/seo.py`, `app/bootstrap.py`, `seed/opportunities.json` (the key `eligible_countries`), `seo-research/tools/eligibility_hand.py`, `seo-research/tools/build_eligibility.py`, `tests/test_phase_d_audience_hubs.py` (15), two assertions in `tests/test_growth.py` updated for the pages now being real.
* Google check: baseline fingerprints equal on both audience pages and a listing page; `/ads.txt` still 404 with an empty setting; `robots.txt` keeps the Sitemap line and every Disallow.

| Measured on a fresh database | Before | After |
|---|---|---|
| `/scholarships-for-pakistani-students` | 301, 0 listings | **200, 13 open listings, indexable, in sitemap** |
| `/scholarships-for-indian-students` | 301, 0 listings | **200, 12 open listings, indexable, in sitemap** |
| `/scholarships-without-ielts` | 200, 0 open, noindex | unchanged (no scholarship states it; nothing guessed) |
| URLs in the sitemap | 246 | 248 |

Supply note: most of the 13 and 12 listings close between mid-January and late February, so without new eligible listings the pages return to the 302 in March. Adding verified listings that state eligibility (Admin → "Nationalities the official page says may apply") keeps them live.

## Phase E: guides and trust text
* Six new guides (33 in the seed, up from 27), each 820 to 950 words, each built on process knowledge and on facts the listings state, with dated examples that tests check against the listing data:
  `how-to-apply-for-scholarships-abroad-step-by-step` (with a Pakistan/India section), `scholarships-without-ielts-what-no-ielts-really-means` (five meanings, six dated examples, an email template, our labelling rule), `how-to-find-scholarships-a-method-that-starts-from-official-sources`, `summer-research-internships-abroad-timeline-for-international-students` (14 dated deadlines from the open calls), `admission-offers-and-scholarship-deadlines-how-they-fit-together`, `scholarships-after-intermediate-fsc-a-levels-or-class-12`.
* Existing databases receive them once (`GUIDE_PACK` 6); a guide the owner later deletes stays deleted.
* `/editorial` now states: what "last checked" means (and that not every listing is re-checked daily), that closed pages stay online and recurring ones stay open to search engines, that "no IELTS" labels and "Open to" lines come only from the official source, and a corrections log that honestly records that nothing has been corrected since it started on 7 December 2026. Its printed "Last updated" date feeds the sitemap.
* Not written, on purpose: per-programme "complete guides" (Chevening, DAAD, Fulbright, Türkiye, CSC, Gates Cambridge). They need a fresh check against each official page, which cannot be done honestly from here; a guide with unverified dates would harm trust.
* Files: `seed/guides.json`, `app/bootstrap.py` (`GUIDE_PACK`), `app/templates/pages/editorial.html`, `tests/test_phase_e_content.py` (9), counts updated in `tests/test_app.py`.
* Google check: guide and editorial pages carry the baseline Tag Manager / AdSense / CSP fingerprint; `/ads.txt` still 404 with an empty setting.

## Phase F (monitoring plan, re-crawl, final report): skipped at the owner's request.

## Google integrations: result after all phases
`tests/test_google_integrations.py` (9 tests) compares 15 page types in three setups with the snapshot taken before any SEO change, and hash-locks the source that emits Google code. It passes after every phase: Tag Manager `GTM-PD6ZQF8P` once per page (loader and noscript), no GA4 or other ID added, AdSense meta unchanged, Search Console token still renders when set, `/ads.txt` unchanged, CSP Google tokens unchanged, `robots.txt` keeps `Sitemap:`. `base.html`, `security.py`, `site.js` and `_macros.html` were not edited.
