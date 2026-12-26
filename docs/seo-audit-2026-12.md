# SEO audit and plan, 26 December 2026

Tools: the claude-seo toolkit (v3.0.1, packaged as the `c-seo` plugin): `render_page`, `crawl_site`, `page_checks`,
`transport_check`; plus a local link graph of all 521 sitemap URLs and public web searches. Read-only: nothing on the
live site or database was changed. Search Console and Bing data were **not** available to this audit; see section 6.

## 1. The short answer

**The site is not blocked, broken or hidden. It is 23 days old.**

* The domain `scholarcareer.com` was registered on **3 December 2026** (public RDAP record, Verisign). The listings
  went live on 14 December. Zero impressions after three weeks is what a new domain with no links to it normally looks
  like; it is not, by itself, a sign of a technical fault.
* Every technical check that can be made from outside is clean (section 2). More technical work will not by itself
  create impressions. What changes them is: Google fetching and indexing the pages, other sites linking to this one, and
  pages that answer specific questions better than what already ranks.
* Searching for the name finds nothing yet, and "Scholar Career" is a very generic name. Other sites already use it
  (for example the "Scholar Career Network" community on Skool). Until Google indexes the site, people should search
  `scholarcareer.com`, not the two words.
* Nobody can promise a ranking or a date. A realistic window for a new, link-less domain to start appearing for its own
  name and for long, specific queries is a few weeks; for competitive phrases such as "fully funded scholarships for
  Pakistani students 2027" it is months, if ever (those results are held by aggregators that are years old).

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
| 3 | Indexing and crawlability | Done from outside; **index status needs Search Console** | Crawlable and in the sitemap. Whether Google has indexed it is unknown. |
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

1. Search Console → **Settings → Ownership verification**: which method, and the property type (Domain or URL prefix).
2. **Sitemaps** report: is `sitemap.xml` listed, its status, and "Discovered URLs".
3. **Indexing → Pages**: the numbers for Indexed and Not indexed, and the list of reasons with counts (use Export).
4. **URL Inspection** for the home page, one `/scholarships/…`, one `/jobs/…`, one `/guides/…`: the verdict
   ("URL is on Google" or not), "Crawled/Discovered", last crawl date and the Google-selected canonical.
5. **Performance** (since the start): impressions, clicks, and any queries or pages.
6. **Security & Manual actions**: whether both say "No issues".
7. **Links** report: the number of external links (it will probably be 0 or very small).
8. Whether Bing Webmaster Tools is set up, and whether `INDEXNOW_ENABLED` is set in Railway.

With those I can say which pages Google has and has not taken, and why, instead of guessing.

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
