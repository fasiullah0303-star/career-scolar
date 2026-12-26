# SEO audit and plan, 26 December 2026

Tools: the claude-seo toolkit (v3.0.1, packaged as the `c-seo` plugin): `render_page`, `crawl_site`, `page_checks`,
`transport_check`; plus a local link graph of all 521 sitemap URLs and public web searches. Read-only: nothing on the
live site or database was changed. Search Console and Bing data were **not** available to this audit; see section 6.

## 1. The short answer

**Correction, 26 December, evening.** The first version of this report said the site had "zero impressions" and that
this is normal for a new domain. Search Console screenshots sent by the owner show that was wrong: the site **was**
indexed and **was** shown. The corrected summary follows.

**What Search Console shows (screenshots of the Performance report, domain property `scholarcareer.com`):**

| Period | Clicks | Impressions | Average position |
|---|---|---|---|
| 3 December to 24 December (3-month view, Web) | 31 | 2.69K | 26.1 |
| Last 24 hours on 26 December | 0 | 5 | 63.4 |

In the daily chart, impressions start on about 5 December, rise to roughly 400 a day around 10 December, peak again
around 15 December (the best day for clicks: 6), then fall during 17 to 19 December to a few a day, and stay there.

What follows from that, and what does not:

* **Google has indexed pages from this site and shown them.** The site is not blocked and not removed. Five impressions
  at position 63 in the last 24 hours means at least some pages are still in the index; they are ranking far lower
  than before (position 26 on average over the period, 63 now), not gone.
* **The domain was registered on 3 December 2026** (public RDAP record), so the whole history is 23 days. An early
  burst of impressions followed by a fall to a low, steady level is a common pattern for a new site: Google shows new
  pages, then settles them according to what it learns about the site. That is one explanation. The data does not prove it.
* **Another explanation cannot be ruled out: something that changed on the site between 14 and 18 December.** In those
  five days the live database was rebuilt (14 Dec), the Matcher and Scholar AI were added (14 Dec), the site-wide
  redesign, command palette and floating Scholar Buddy went live and the old Matcher URLs were redirected (17 Dec),
  and Scholar Manager was added (18 Dec). The fall in impressions begins right after those changes. Timing is a
  reason to check, not proof of cause.
* **What an outside check found today:** the site answers Googlebot normally (25 of 25 requests returned 200, median
  0.17 s), there is no `noindex` and no `X-Robots-Tag` on public pages, and Googlebot receives the same HTML as a browser.
  So the site is serving correctly today. It says nothing about 14 to 19 December.
* The Performance totals alone cannot tell the two explanations apart. The Pages tab (which URLs got impressions) and
  the Crawl stats report (whether Google met errors on 14 to 19 December) can; see section 6.

Other facts:

* Every technical check that can be made from outside is clean (section 2).
* "Scholar Career" is a very generic name, and other sites already use it (for example the "Scholar Career Network"
  community on Skool). People should search `scholarcareer.com`, not the two words.
* Nobody can promise a ranking or a date. For competitive phrases such as "fully funded scholarships for Pakistani
  students 2027" the results are held by aggregators that are years old; for a young domain that is a matter of months
  and links, not of markup.

### What the Indexing report shows (screenshots, "last update" 21 December)

| Reason | Pages |
|---|---|
| **Indexed** | **460** |
| Crawled, currently not indexed (validation: Failed) | 808 |
| Not found (404) | 599 |
| Blocked by robots.txt | 103 |
| Excluded by `noindex` | 73 |
| Discovered, currently not indexed | 89 |
| Duplicate without user-selected canonical / Page with redirect / Alternate page with proper canonical | 2 + 2 + 2 |
| **Not indexed, total** | **1,678** |

**Most of the 1,678 are not pages of this site.** The example URLs Search Console lists for "Not found (404)" and
"Crawled, currently not indexed" are random sub-domains of the domain, for example `yxlcl.scholarcareer.com`,
`5392596035.scholarcareer.com`, `sore-under-lip.scholarcareer.com` and `6120-picture-rock-place-northwest.scholarcareer.com`,
last crawled between **19 and 22 August 2026**. That is before the domain was registered on 3 December 2026 (public
RDAP record: created 3 December 2026, expires 3 December 2027). None of those sub-domains has a DNS record today, and
a random name (`randomtest12345.scholarcareer.com`) does not resolve either, so there is no wildcard DNS that could be
serving them now. In the "Crawled, currently not indexed" list, which is sorted by last crawl date, newest first, only
the first two rows are from the current site (a job page crawled on 14 December and `/calendar/72.ics` on 8 December);
every other row on that page is from 20 to 22 August. The graph also shows about 1.45K "known" pages in the very first
days of data (3 to 4 December), when this site was much smaller than it is now.

What this means, and what it does not:

* **The site's own indexing is healthy.** 460 pages are indexed (the sitemap lists 521). Most of the rest of this
  site's non-indexed pages are intended: 103 blocked on purpose (calendar files and private Matcher screens), 73
  `noindex` (page-number variants of the list pages), and 89 discovered but not yet crawled.
* **The domain very probably had an earlier life as a spam site before 3 December** (random sub-domains named after
  people, phone numbers and street addresses are typical of that). The domain was then dropped and re-registered. This
  is an inference from the dates and URLs above; I could not read the old content, because the Internet Archive is not
  reachable from this environment. The owner can check it in a browser: `web.archive.org/web/*/scholarcareer.com`.
* **That history can matter.** Google has its own records of the domain from before and treats a re-registered domain
  that was used for spam with caution. It tries to reset such signals after an ownership change, but it can take
  weeks or months, and nobody outside Google can see where it stands. Early impressions followed by a fall to a low
  position (26, then 63) fits "new site settling" and also fits "inherited reputation". The data cannot separate the two.
* **The old URLs are harmless by themselves.** They are not on this server, they return errors, and Google drops such
  URLs over time. They are not worth any action beyond leaving them alone. They only make the "Not indexed" figure look large.
* **What would be serious:** a **manual action** or a **security issue** left over from the earlier owner. Search
  Console → Security & Manual actions shows both. Impressions exist, so a site-wide manual action is unlikely, but it has
  not been checked.

## 2. What was measured

| Check | Result |
|---|---|
| Home page, 47 deterministic on-page checks | 0 Critical, 0 High, 0 Medium, 1 Low (a `<select>` with 199 options). Title 59 chars, one H1, self-canonical, viewport, Open Graph with 1200x630 image, JSON-LD valid, 21 images all with alt text or marked decorative. |
| Crawl, 300 pages from the home page (cap) | 300 of 300 return 200. 0 broken internal links, 0 redirect chains, 0 missing titles or descriptions, 0 duplicate titles or descriptions among clean URLs. The only duplicates are filter and page-number variants, which all declare the clean URL as canonical. |
| `robots.txt` | 200. Public pages open; admin, API, saved list, Scholar Manager, calendar files and private Matcher screens closed. Sitemap not blocked. |
| `sitemap.xml` | 200, 521 URLs, no redirects. |
| Filter and page-number URLs | `?page=2`, `?funding=…`, `?lv=…`: canonical to the clean page, and the paginated ones also `noindex, follow`. `/search` is `noindex`. |
| Internal links (local graph of all 521 URLs, counting links from indexable pages only) | 0 pages without an inbound link. Every listing can be reached from the home page through indexable links (median depth 2 clicks) and has a median of 5 inbound links. **Gap:** the five comparison tables had one inbound link each (from `/compare`). Fixed in this branch. |
| Structured data | Organization and WebSite on the home page; BreadcrumbList, WebPage and FAQPage on listings; Article with the real author and dates on guides; CollectionPage and ItemList on hubs; complete JobPosting (datePosted, validThrough, employer, place, salary) on 36 of the 90 job pages sampled, and only where the dates are verified, which is the right rule. |
| Security and transport | HTTPS, HSTS (1 year, subdomains), CSP, `nosniff`, `frame-ancestors none`, referrer policy, permissions policy, session cookie Secure + HttpOnly + SameSite=Lax. `http://` answers 301 to `https://`. |
| `www.scholarcareer.com` | **Does not resolve (no DNS record).** The app already redirects `www` to the bare domain once a record and a Railway custom domain exist. |
| Brand search (web search tool) | No result for `site:scholarcareer.com` or `scholarcareer.com`; the closest results belong to other sites with a similar name. This tool is not Google, so it is a hint, not proof. |
| Search competition (4 queries) | "fully funded scholarships for Pakistani students 2027", "scholarships without IELTS 2027", "summer research internships 2027", "postdoctoral positions Europe 2027": page one is mostly long-established aggregators, Nature Careers and EURAXESS, and university pages. Several of those pages carry deadlines that have already passed, which is the opening for a site that shows deadline state honestly. |

## 3. What changed in this branch

* The five comparison tables are now linked from the landing pages that cover the same ground (international,
  fully funded, Europe, Pakistan, India, "without IELTS", undergraduate, master's, summer research), shown in a
  "Comparison tables" block only when the table has enough rows to be indexed. Tests: `tests/test_compare_links.py`.
* This report.

Nothing else needed changing in code. Rewriting titles or descriptions for the sake of change would risk what already works.

## 4. The 15 phases

| # | Phase | Status | Finding or next step |
|---|---|---|---|
| 1 | Complete technical SEO audit | Done | Section 2. No blocking issue. |
| 2 | Search Console investigation | **Needs your data** | See section 6. |
| 3 | Indexing and crawlability | Done | Crawlable, in the sitemap, and 460 pages are indexed (Search Console, 21 Dec). The large "not indexed" figure is mostly URLs from before the domain was registered; see section 1. |
| 4 | Homepage and brand SEO | Partly | Title, description, schema are sound. Brand name is generic, so give Google more signals: verified Search Console, Bing Webmaster Tools, real profile pages that link back (Facebook, WhatsApp and Telegram are supported by the schema if you add them in Admin → Settings), and the `www` record. |
| 5 | Scholarships category | Done | Hub plus level, country, audience and funding landing pages and comparison tables exist and are indexable. |
| 6 | Internships category | Done | `/internships`, `/summer-research-programs`, internship comparison table. |
| 7 | Jobs category | Done | `/jobs` plus four job landing pages; JobPosting markup where dates are verified. |
| 8 | Individual listing pages | Done | Specific titles and descriptions, FAQ, breadcrumb, verified-date schema. These are the pages most likely to earn impressions first, because they name one programme or post. |
| 9 | 33 guides | Done | Article schema with real author and dates. Re-read the January-deadline guides mid-January. |
| 10 | Country and subject landing pages | Done | 24 indexed country pages; 39 are linked from `/countries`. |
| 11 | Internal linking | Done | Comparison-table gap fixed here. |
| 12 | Schema and rich results | Done | Valid. FAQ rich results no longer appear in Google, so the FAQ markup is harmless but gives no visible benefit. |
| 13 | Duplicate content and cannibalisation | Done | No duplicate titles or descriptions on clean URLs; listing text was reworded in the originality pass (docs/originality-review.md). Check "Duplicate, Google chose different canonical" in Search Console once data exists. |
| 14 | Natural content quality | Done | About, FAQ, Editorial and the Matcher page were rewritten on 26 December; listings were reworded earlier. |
| 15 | Final testing and monitoring | Starts when data exists | Section 7. |

## 5. What only the owner can do (in this order)

1. **Search Console.** Confirm the property is verified (Domain property by DNS is the most reliable), then in
   Sitemaps submit `https://scholarcareer.com/sitemap.xml`. Then use URL Inspection and "Request indexing" on the home
   page, `/scholarships`, `/jobs`, `/internships`, `/guides` and one listing of each kind. The quota is small; do a few a day.
2. **Bing Webmaster Tools.** Add the site (it can import from Search Console) and submit the same sitemap. In
   Railway set `INDEXNOW_ENABLED=1` (the code is already written and off by default); then `flask --app wsgi indexnow-submit
   --all` once tells Bing and the other IndexNow engines about all pages. This does not reach Google.
3. **DNS:** add a `www` record at the DNS provider (the name servers are Spaceship's) and the custom domain
   `www.scholarcareer.com` in Railway. The app will redirect it to the bare domain.
4. **Links from real places.** This is the largest lever and it is slow. Follow `docs/off-page-authority.md`: real
   accounts, answers that help first, disclose that you run the site, no purchased links, no automated posting.
   A link from a university careers page, a student society or a real community counts for more than fifty directory links.
5. **Public contact e-mail** in Admin → Settings (still empty), and your real profile links, so that Organization
   markup and the Contact page show them.

## 6. Data I need from you (please send, or paste as text; screenshots are fine)

Already received: Performance totals, Indexing → Pages with the reasons table, and example URLs for two reasons. Still needed, most useful first:

1. **Security & Manual actions** (both pages in the left menu): does each say "No issues"? If either lists an issue, that is the first thing to deal with.
2. **Is this domain new to you?** Did you register it on 3 December 2026, or was it bought, transferred or used before that? Where was it registered (the name servers are Spaceship's)? Is there anything in your registrar's history about a previous owner?
3. **Wayback Machine** in your browser: open `web.archive.org/web/*/scholarcareer.com` and tell me the earliest and latest capture dates and what the pages show (a screenshot of the calendar page is enough).
4. **Indexing → Pages → "Crawled, currently not indexed"**: use the URL filter "contains `https://scholarcareer.com/`" and tell me the count ("1-10 of N"), then paste the first 15 URLs. The same for "Not found (404)". This separates this site's own pages from the old sub-domains.
5. **Performance → Pages tab**, 8 to 17 December and 20 to 26 December: the top 10 URLs by impressions; and the **Queries tab** for the same ranges.
6. **Settings → Crawl stats**: "Total crawl requests", "By response" and "Host status" charts for 1 to 26 December.
7. **Sitemaps**: is `sitemap.xml` listed, its status and "Discovered URLs".
8. Whether Bing Webmaster Tools is set up, and whether `INDEXNOW_ENABLED` is set in Railway.

## 7. How to monitor (once a week, 10 minutes)

Pages indexed (Pages report), impressions and clicks (Performance), average position for `scholarcareer.com`, number of
referring domains (Links), and the sitemap's discovered URLs. Do not judge anything before about 4 weeks of data after
indexing starts. If, 3 to 4 weeks after the sitemap is processed and a few pages have been inspected, most listing
pages still show "Discovered, currently not indexed" or "Crawled, currently not indexed", that points to site-level
quality or authority, and the next step is more original content plus links, not more markup.

## 8. What not to do

No purchased links or link exchanges, no auto-generated pages in bulk, no fake reviews, no keyword stuffing, no
hidden text, no claims such as "No. 1" or "guaranteed ranking". They either do not work or can lead to the site being
removed from results.
