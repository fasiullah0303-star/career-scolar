# Google indexing: what is verified, what is not, and how to check

Last reviewed: 14 December 2026 (Phase 2, Priority 5).

**Short answer.** Nothing here proves that any page is in Google's index. The site is *eligible* to be indexed (every
technical signal we can read from outside is clean), but whether Google has indexed, discovered or excluded a given
listing can only be read from Google Search Console, which this review could not open. No Search Console numbers appear
below because none were seen. A page being in `sitemap.xml` means it was *offered* to Google, not that it is indexed.

## 1. What was verified (read-only, from outside the site)

Live checks on 14 Dec 2026 with a self-identifying client (`scholarcareer-audit/1.0`), plus the full crawl of all
sitemap URLs made earlier in the audit.

| Signal | Result | Evidence |
|---|---|---|
| `robots.txt` | 200. `User-agent: *` allows everything except `/admin`, `/api/`, `/saved`, `/unsubscribe/`, `/calendar/`. No `Disallow` on listings, guides or the sitemap. | live fetch |
| `sitemap.xml` | 200, `application/xml`, 547 URLs (223 scholarships, 227 jobs, 33 guides, hubs and static pages). | live fetch |
| HTTP status of every sitemap URL | 547 of 547 return 200, no redirects. | full crawl |
| Canonical | 547 of 547 have a canonical that is the page's own URL. Sampled again live: 8 of 8 self-canonical. | crawl and live sample |
| Meta robots / `X-Robots-Tag` | No `noindex` anywhere on the 547 pages (no meta robots, no header). | crawl and live sample |
| Titles and H1 | 547 distinct titles, every page has one H1. | crawl |
| Internal links | Every page has at least one internal link pointing at it (0 orphans; the lowest is 1 inbound link). | crawl link graph |
| Search Console verification tag | **Not present** in the live HTML (`google-site-verification` and `msvalidate.01` both absent). | crawl and live fetch |

Where the sitemap is not a clean signal: before Priority 3, every listing and guide carried the same `lastmod`
(14 Dec 2026). Google treats a `lastmod` that is wrong on most URLs as unreliable, so the old dates may have been
ignored. See `docs/dates-and-lastmod.md`.

## 2. What could not be verified

* Submitted, discovered, crawled, indexed and excluded counts: **unknown**. Search Console was not accessible.
* Whether any representative URL passes URL Inspection ("URL is on Google"): **unknown**.
* Whether Search Console is even set up for the site: **unknown**. The HTML-tag method is not in use (the tag is absent).
  A property can still be verified by DNS TXT record, an uploaded HTML file, Google Analytics or Google Tag Manager,
  none of which are visible from outside.
* Web searches for `site:scholarcareer.com` returned nothing usable in this review. That is not evidence either way.

## 3. A risk this change introduces (check before deploying Priority 1)

Before Priority 1 the Google Tag Manager snippet was in the HTML of every page. If the owner proved ownership in
Search Console with the **Google Tag Manager** (or **Google Analytics**) method, that proof was that snippet. After
Priority 1 the snippet is not in the HTML until a visitor accepts analytics, so Search Console could lose the
verification at its next periodic check, and with it the data and sitemap submissions.

Before merging, in Search Console, open **Settings > Ownership verification** and read which method is listed.

* DNS record, or HTML file: nothing to do.
* Google Tag Manager or Google Analytics: first add a second method, then deploy. The simplest is the HTML tag:
  copy the `content` value of the meta tag Search Console offers, paste it in **Admin > Settings > Google Search
  Console token** (the page already outputs `<meta name="google-site-verification">` from it), save, and press
  Verify. Or add the DNS TXT record at the domain provider (a Domain property then also covers `www` and any
  subdomain).
* No property yet: create one now (Domain property by DNS is the most robust), and submit `https://scholarcareer.com/sitemap.xml`.

## 4. How to get the real indexing numbers (owner, about 15 minutes)

1. **Sitemaps** report: submit `sitemap.xml` if it is not there. Note *Discovered URLs* and *Status = Success*. Expect
   about 547 once Google has read it; fewer means Google has not fetched it yet.
2. **Pages** report (Indexing > Pages): note *Indexed* and *Not indexed*, then open each reason. For this kind of
   site the usual reasons are *Discovered, currently not indexed* and *Crawled, currently not indexed* (Google chose not
   to index yet or at all, often for large sets of similar listings), *Duplicate, Google chose different canonical*, and
   *Page with redirect*. The sitemap filter ("All submitted pages") shows the numbers for the submitted URLs only.
3. **URL Inspection**: paste at least one of each type (home, a scholarship, a job, a guide, a closed listing) and
   record *Indexed / Not indexed*, *User-declared canonical* against *Google-selected canonical*, and *Last crawl*.
   Use **Request indexing** on a few new listings; it is a request, not a guarantee, and has a daily quota.
4. **Performance** report, last 28 days: pages with at least one impression is the practical measure of "being in the
   index and shown".
5. Export the Pages report (the button above the table) and keep it. Fill in this table with what you see, not with a guess:

| Measure | Value | Date read |
|---|---|---|
| Submitted URLs (sitemap) | _not yet read_ | |
| Discovered, not crawled | _not yet read_ | |
| Crawled, not indexed | _not yet read_ | |
| Indexed | _not yet read_ | |
| Excluded, with the main reasons | _not yet read_ | |

## 5. What would help Google index more of the listings (no promise)

* Correct `lastmod`: listings are no longer all stamped with the build day (Priority 3).
* Distinct, specific FAQs and answers per listing instead of the same template (Priority 4).
* Keep expired listings reachable with a clear "closed" state rather than deleting them; do not mark them `noindex`
  unless you want them out.
* Do not rely on IndexNow to prove indexing. It only notifies Bing and a few engines; Google does not use it.
