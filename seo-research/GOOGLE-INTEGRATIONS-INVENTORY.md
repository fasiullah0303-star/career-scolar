# Google integrations: inventory and protection (taken before any SEO change)

**Rule for all six SEO phases:** no Google integration is modified, removed, replaced or duplicated, and no new tracking ID is introduced.
Measured on 7 Dec 2026 from (a) the repository at the commit before the SEO work (`44bd33c`), (b) the live site `https://scholarcareer.com`, (c) a golden snapshot rendered from a pristine checkout of that commit.

## 1. What exists

| # | Integration | Where it lives | Live state (VERIFIED) | Behaviour to preserve |
|---|---|---|---|---|
| 1 | **Google Tag Manager `GTM-PD6ZQF8P`** | `app/__init__.py:65` (`GTM_ID` env var, default `GTM-PD6ZQF8P`; empty value switches GTM off), validated by `security.gtm_container_id()` (`^GTM-[A-Z0-9]{4,12}$`). Loader `<script nonce=…>` in `<head>` and `<noscript><iframe>` right after `<body>` in `app/templates/base.html`. | On `/`, a listing, a guide and a country page: loader ×1, noscript ×1, `GTM-PD6ZQF8P` ×2, `dataLayer` | exactly one loader + one noscript on every public page; none on `/admin`; CSP nonce per request |
| 2 | **Google Analytics 4** | Not in the code. Any GA4 tag is configured **inside GTM**, which I cannot see. A *direct* GA4 loader exists as a fallback: `app/static/js/site.js` consent block loads `gtag/js?id=<setting ga_measurement_id>` after the visitor accepts cookies. | No `G-…` or `UA-…` ID anywhere in the live HTML | The direct loader stays **off whenever GTM is on** (`data-ga=""` in `base.html`), so GA4 can never fire twice. Do not add a second tag. |
| 3 | **Search Console verification** | Setting `search_console_token` → `<meta name="google-site-verification">` in `base.html` (Admin → Settings). Checklist item in `app/alerts.py`. Sitemap submitted from `/sitemap.xml`; `robots.txt` carries the `Sitemap:` line. | **No verification meta is in the live HTML** (token setting is empty), so the property is verified another way (DNS, GTM, GA, or a file) which I cannot see. | The token setting and its meta tag keep working. Nothing here is changed. |
| 4 | **Google AdSense** | `base.html` hard-codes `<meta name="google-adsense-account" content="ca-pub-6620264685340583">`. Setting `adsense_publisher_id` drives ad slots (`app/templates/_macros.html`), the consent-gated loader (`site.js`), the cookie banner, `/ads.txt` (`app/public.py`) and the AdSense CSP hosts (`app/security.py`). | The meta tag is live once per page. `data-adsense=""` and `/ads.txt` = 404 because the publisher setting is empty, so no ad slots render. | Meta tag unchanged. Publisher setting, ad slots, `/ads.txt` and CSP behave exactly as before. **I do not set the publisher ID** and I do not generate an ads.txt from the hard-coded meta value. |
| 5 | Custom analytics events | none | `dataLayer` is only initialised by the GTM snippet; no `dataLayer.push` / `gtag('event')` in templates or JS | nothing to preserve; no event is added |
| 6 | Google Fonts | `fonts.googleapis.com` in `admin/base.html`, `admin/login.html`, `cv_builder.html` only (the public site self-hosts Inter since the performance work) | not on public pages | untouched |
| 7 | Other Google URLs | Google Calendar "Add to calendar" link (`app/growth.py`), optional server-side Programmable Search for the importer (`GOOGLE_CSE_KEY`, `GOOGLE_CSE_CX` environment variables) | n/a | untouched |
| 8 | Sitemap and indexing | `app/seo.py` (`/sitemap.xml`, `/robots.txt`), `noindex` rules in `app/public.py` | 247 URLs, all 200 | existing rules kept; changes are additive and covered by `tests/test_sitemap.py` |

## 2. Findings that correct the earlier audit report
* The report said GA4 is "present on live pages". **Wrong:** only GTM is verifiable. GA4, if used, lives inside GTM.
* The report suggested making `/ads.txt` work or removing the hard-coded AdSense meta (P2-9). **Withdrawn.** Both would modify the AdSense integration. The owner can enable `/ads.txt` by entering the publisher ID in Admin → Settings after AdSense approval; I made no change.
* The report said the site "sends no custom events". Confirmed: none exist in the code. Any events live in the GTM container.

## 3. How preservation is enforced (runs in the normal test suite)
* `tests/fixtures/google_baseline.json`: Google-related fingerprints of 15 page types in three setups (production default; GA4 + AdSense + Search Console all filled in; GTM off), rendered from a pristine checkout of `44bd33c`, plus SHA-256 of the source that emits Google code (`site.js` consent block, `base.html` GTM loader, verification + AdSense meta, `<body>` switches + noscript, the ad-slot macro).
* `tests/test_google_integrations.py` compares the current output with that baseline for every page type, and also asserts: one GTM loader and one noscript, `GTM-PD6ZQF8P` exactly twice, no `G-`/`UA-` ID on a default page, no new `ca-pub-` ID, AdSense meta unchanged, Search Console meta still rendered when a token is set, `/ads.txt` unchanged (404 with empty setting; same line with a setting), CSP Google tokens and nonce unchanged, admin settings fields still present.
* `tests/test_gtm.py` (already in the repository) continues to cover every sitemap URL.
* Every phase's new pages (hubs, guides, listing changes) are also fingerprinted by `tests/google_guard.py` in that phase's tests.

## 4. Files an SEO task may touch, and the limit
| File | May change? | Limit |
|---|---|---|
| `app/templates/base.html` | avoided | If a footer/nav link is ever needed, only outside the protected slices (the GTM loader, verification/AdSense meta, `<body>` switches and noscript). The hash test fails otherwise. |
| `app/security.py`, `app/__init__.py` (GTM_ID, CSP) | no | Not part of the SEO plan. |
| `app/static/js/site.js` (consent block) | no | Hash-locked. |
| `app/templates/_macros.html` ad slot | no | Hash-locked. |
| `app/public.py` | yes | `/ads.txt` route and the verification/AdSense settings reads are not touched. |
| `app/seo.py` | yes | `robots.txt`/sitemap only; the `Sitemap:` line and existing `Disallow` rules stay. |
