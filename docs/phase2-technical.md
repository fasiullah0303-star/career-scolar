# Phase 2 technical notes: www domain, favicon, structured data, deadlines page, cache headers

Evidence below was gathered read-only on 14 Dec 2026. Nothing was changed at the domain provider, in Railway, or in the
production database.

## 6. The `www` domain

**Found.** Public DNS (queried through Google Public DNS, independent of the sandbox resolver):

| Name | Result |
|---|---|
| `scholarcareer.com` A | `153.52.255.103` |
| `scholarcareer.com` NS | `launch1.spaceship.net`, `launch2.spaceship.net` (DNS is hosted at Spaceship) |
| `www.scholarcareer.com` A / CNAME | **NXDOMAIN**: the name does not exist, so a visitor who types `www.` gets a browser error |
| `scholarcareer.com` CAA | none (any certificate authority may issue) |

The earlier "502" for `www` in the audit was the sandbox proxy's reply, not the site: there is simply no `www` record.

**Code changed (safe, inert until DNS exists).** `app/__init__.py`: when `SITE_URL` is a public `https` address and a
request arrives for `www.<that host>`, a GET/HEAD gets one `301` to the same path and query on the canonical host. It
only runs if the request reaches the app, so it does nothing today. Tests: `tests/test_phase2_technical.py`.

**Not done (needs your approval and access): the DNS and Railway steps.** Do them in this order so there is no gap:

1. Railway > the web service > **Settings > Networking > Custom Domain > add `www.scholarcareer.com`**. Railway shows
   a CNAME target (for example `xxxx.up.railway.app`) and may ask for a verification TXT record. Copy them exactly.
2. Spaceship > Domain > **DNS records**: add `CNAME` host `www`, value the target Railway showed (and the TXT record if
   asked). Do not edit the existing apex `A` record or the nameservers.
3. Wait until Railway shows the domain as verified and has issued its certificate (usually minutes, up to an hour).
4. Check: `https://www.scholarcareer.com/jobs?x=1` should answer `301` to `https://scholarcareer.com/jobs?x=1`, with a
   valid certificate and no browser warning. `curl -sI` is enough.
5. Search Console: if the property is a Domain property it already covers `www`; if it is a URL-prefix property for the
   apex, no change is needed (the redirect is the signal).

If the apex is later moved to a Railway-provided address, re-check that the apex `A` record still matches what Railway says.

## 7. Favicon

**Found.** `/favicon.ico` returned 404, and the pages only linked an SVG icon. Many crawlers and older browsers ask for
`/favicon.ico` regardless, and Google's favicon guidance asks for a square icon in multiples of 48 px.

**Changed.** The existing SVG brand mark was rendered (no new design) to `app/static/img/favicon.ico` (16, 32 and 48 px),
`apple-touch-icon.png` (180 px, full-bleed square) and `logo-512.png`. `app/public.py` serves `/favicon.ico`
(`Cache-Control: public, max-age=86400`); `app/templates/base.html` links the ICO, the SVG and the touch icon on every public
page; the admin pages link the ICO and SVG. Test: every kind of page (home, list, listing, guide, legal, 404, admin login)
links icons that return 200, and the files are valid.

## 8. Organization structured data

**Found (live home page).** `name`, `url`, `@id`, `description`, `logo` (the SVG favicon) and `founder` (the owner name
from Settings, which matches the About page). No `sameAs` and no contact point.

**Changed.** `logo` is now the 512 x 512 PNG. A `contactPoint` is added that points at the site's own `/contact` page, and
includes `email` only if the owner has entered a public contact email in Admin > Settings. `sameAs` is built only from the
https links entered in Settings (WhatsApp channel, Telegram channel, Facebook page): none are set on the live site, so none
appear. **No social profile, email or phone was invented.** If the site has real profiles, add them in Admin > Settings
and they appear in the markup on the next page load.

## 9. JobPosting structured data

Only genuine, open, verified employment vacancies get a JobPosting (87 on a fresh build). Added, from the listing's own
verified text, only when it is stated in one unambiguous form:

* `baseSalary` (34 of the 87): "EUR 2,300 gross per month", "From EUR 2,788 gross per month", "EUR 3,706 to EUR 5,760 gross
  per month ...", "GBP 43,099 to GBP 59,390 per annum ...". Skipped: no unit (the New Zealand scales), two stages ("first
  year ... fourth year"), several scales, "salary not shown", unverified pay. The same pay is shown on the page.
* `identifier` (2 of 87): only where the stored text quotes "Reference number X".
* `directApply`: **not added.** It says whether an applicant can apply without leaving the page, and the listing does not
  record how each employer's form works. It would be a guess.

## 10. Deadlines page performance

**Found.** `/deadlines` lists every open listing (about 460 rows, 286 KB of HTML, 6,300 elements). The cost on the server
was almost all in `enrich()`, which also built a quick answer, summary rows and FAQs for every row, although the calendar row
shows only title, place and days left, and in repeated `strptime` calls on the same stored dates.

**Changed.** `enrich(row, light=True)` skips those three parts for the calendar; `parse_date` / `parse_iso` are memoised.
Measured in-process on the same database: **98 ms to 63 ms per request** (about 36% less). Every listing is still in the HTML
as a normal link; nothing is paginated, hidden or loaded by script, so search engines see what they saw before (tested).

**Considered, not done.** Pagination or "load more" would remove links from the crawlable page. `content-visibility: auto`
would help rendering, but anchor jumps from the month tabs can land off position. The live 0.4 s first-byte time also includes
the network and the host, which cannot be measured from here.

## 11. Cache headers

**Found.** Static files are already correct (`?v=<hash>` URLs are cached a year, immutable). HTML, `sitemap.xml` and
`robots.txt` had no validator, so every revisit and every crawler re-downloaded the whole page.

**Changed.** Public HTML pages, `sitemap.xml` and `robots.txt` now carry a weak `ETag` of their own body and
`Cache-Control: no-cache`; a request with a matching `If-None-Match` gets an empty `304`. `no-cache` means a cache must ask
first, so nothing is ever served stale and pages that differ per visitor stay correct (a changed page gets a new ETag).
**Not touched:** `/admin` and `/api/` (no validator; admin stays `no-store`), any response that sets a cookie, and anything
that already chose its own Cache-Control (static files, images, `llms.txt`, downloads). `Last-Modified` is not sent for HTML:
there is no truthful single date for a page built from many rows, and the ETag does the job. Tests cover each case.
