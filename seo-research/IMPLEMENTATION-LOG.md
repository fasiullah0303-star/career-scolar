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
