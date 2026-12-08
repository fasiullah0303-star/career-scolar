# AI search visibility (GEO): what the site does, and what the owner does by hand

Nothing here can **guarantee** that ChatGPT, Perplexity, Gemini, Copilot or Claude will show or cite Scholar Career.
Answer engines choose their own sources. What the site can do is be easy to crawl, easy to understand and honest
about how fresh each fact is. This page lists what is built in and the manual steps that cannot be done from code.

## 1. What is built in

| Area | Where | What it does |
|---|---|---|
| `robots.txt` | `app/seo.py` `robots_txt`, route `/robots.txt` | Three groups: everyone (`*`), AI **search** crawlers, AI **training** crawlers. Each group repeats the private `Disallow` lines, because a crawler with its own group ignores the `*` group. `Sitemap:` is last. |
| `llms.txt` | `app/seo.py` `llms_txt`, route `/llms.txt` | A short, generated map of the site (scholarships, jobs, internships, topic pages, guides, trust pages). It follows the sitemap, so it is never out of date. It is a convenience for tools that read it; no major engine has promised to use it. |
| Structured data | `app/schema.py`, wired in `app/public.py` | Organization + WebSite (home), WebPage + BreadcrumbList on every detail page, CollectionPage + ItemList on topic pages, FAQPage where questions exist, JobPosting **only** for genuine open verified vacancies. Scholarships are never marked up as jobs. Missing values are left out, never invented. |
| Quick answer | `app/opportunities.py` `quick_answer`, `detail.html` | One factual sentence at the top of each listing, built only from stored fields ("not specified" when unknown), plus "last verified" and "page last updated". |
| Topic pages | `app/growth.py` `LANDINGS` | Data-driven pages (scholarship topics, country pages, and five job/internship pages). A page with fewer than 3 open listings is `noindex` and left out of the sitemap and `llms.txt`. |
| Quality checks | `app/quality.py`, `flask quality-check`, **Admin → Content quality** | Checks every page for title/description length and uniqueness, canonical, robots meta, JSON-LD validity, expired listings marked as active, stale verification dates, bad dates, dead internal links. |
| Bot visibility | `app/__init__.py` `_ai_bot_log` | One log line per visit of a known AI crawler: `ai_bot_visit bot=<name> status=<code> path=<path>`. No address or cookie is logged. |
| Referral events | `app/static/js/site.js` `analyticsEvents` | Pushes `ai_referral` (visitor arrived from an AI assistant) and `apply_click` (clicked the official apply link) to the `dataLayer`. Only public facts are sent: page path, listing kind, destination domain, assistant name. |
| Opportunity summary | `app/opportunities.py` `summary_rows`, `_macros.html` `opportunity_summary` | One box, same rows in the same order on every listing: name, host country / location, organisation, funding, level, eligibility, deadline, status, official source, official application link, last verified. A value the record lacks reads "Not specified". |
| Verification states | `app/verification.py`, migration `012` | Verified, Needs re-verification (a check older than 45 days), Partly verified, Not verified, Closed. A date is only set when an admin records a check (**Admin → edit listing → Record a verification**); every check is kept in `verification_log`. Editing or re-styling a page never changes the verification date. **Admin → Listings → "Re-verification due"** is the work queue. |
| Source citation | `app/sources.py`, `_macros.html` `source_list` | "Official sources and application link" section: primary official pages only. Third-party references can be added in the listing form (one `Label | https://…` per line); they are shown as "Other references (not official)" and never described as official. |
| Answer-first FAQ | `app/opportunities.py` `derived_faqs`, `_macros.html` `faq_block` | Hand-written questions first, then questions built only from fields the listing states (deadline, who can apply, language, pay, documents, how to apply). Nothing is shown for a field that is empty, and the FAQPage markup contains exactly the questions on the page. |
| Comparison pages | `app/compare.py`, routes `/compare`, `/compare/<slug>` | Tables built from the listing records, sortable, with the date they were built. No rankings and no "best/top". A group with fewer than 3 rows is `noindex` and left out of the sitemap. |
| Sitemap | `app/seo.py`, `app/public.py` | One file today. If the site ever lists more than 45,000 URLs, `/sitemap.xml` becomes an index and the entries move to `/sitemap-1.xml`, `/sitemap-2.xml`, … automatically. `lastmod` comes from the page's own `updated_at` (or the date printed on a policy page), never from a layout change or a verification entry. |
| Bing + IndexNow | `app/indexnow.py`, Admin → Settings | See section 6. IndexNow is **off** until the owner switches it on. |
| AI visibility counters | `app/visibility.py`, **Admin → AI visibility**, `flask ai-report` | Daily counters of AI-crawler visits and of page views that arrived from an AI assistant. Counts of what this server saw; no addresses, no cookies. |

### Search crawlers versus training crawlers

* **Search / answer crawlers** (OAI-SearchBot, ChatGPT-User, PerplexityBot, Perplexity-User, Claude-SearchBot, Claude-User, Bingbot, Googlebot) fetch pages so an assistant can find and cite them. They are always allowed.
* **Training crawlers** (GPTBot, ClaudeBot, Google-Extended) collect text to train models. They are allowed by default (the site's previous behaviour). To refuse them set `AI_TRAINING_CRAWLERS=block` on the host and redeploy. Blocking them does **not** remove the site from ChatGPT search, Perplexity, Claude search or Google Search.
* `Google-Extended` is only a robots token. It never affects Google Search ranking or AI Overviews.
* OpenAI says a robots.txt change can take about 24 hours to be picked up.

Whatever you choose is an owner decision; the code does not guess.

## 2. Manual steps (cannot be done from the code)

Tick these off and keep the date next to each.

### Google Search Console
1. Add the property for the live host (`https://scholarcareer.com`, or the Domain property) and verify it (DNS record or HTML tag).
2. **Sitemaps** → submit `https://scholarcareer.com/sitemap.xml`. The status must read *Success*; the "Discovered URLs" number should be close to the number of `<loc>` entries in the file.
3. **URL Inspection** → paste the home page, one scholarship, one job, one country page and `/llms.txt`. Look at *Page indexing*, *Canonical* (Google-selected must equal user-declared) and, under *View crawled page*, the rendered HTML.
4. **Pages** report → note the reasons under "Not indexed" (for example "Crawled – currently not indexed", "Duplicate, Google chose different canonical"). Do not request indexing for pages that are intentionally `noindex`.
5. **Enhancements → Breadcrumbs / FAQ / Job postings** → read the errors and warnings, if the report appears.
6. Paste a listing and a topic page into the **Rich Results Test** (<https://search.google.com/test/rich-results>) and into **validator.schema.org**.

### Bing Webmaster Tools
1. Add the site (importing from Google Search Console is the quickest) and submit the same sitemap.
2. **URL Inspection** on the same sample pages. Bing's index also feeds Copilot and several other answer engines, so this is worth doing.
3. If you verify with the **HTML meta tag** option, paste only the code (the long value of `content=`) into **Admin → Settings → Bing Webmaster Tools meta-tag verification code (msvalidate.01)**. The site prints the tag; it does not claim the site is registered. You are not registered until Bing shows the site as verified.
4. IndexNow is built in but off; see section 6.

### Performance
Run <https://pagespeed.web.dev/> on the home page, one listing and one topic page (mobile). Record LCP, INP and CLS. Real-user numbers appear in Search Console → *Core Web Vitals* after a few weeks of traffic.

### Contact details
If **Admin → Settings** has no public contact email, add one so the trust pages can show it (the live pages showed none when this was written).

## 3. Reading the numbers

### Which AI crawlers reached the site
On Railway: **Deployments → View logs**, filter for `ai_bot_visit`. Example line:

```
ai_bot_visit bot=oai-searchbot status=200 path=/scholarships/gates-cambridge-scholarship-2027-28
```

Repeating `status=404` or `status=5xx` for the same path means a broken link that a crawler keeps hitting. Absence of a bot only means it has not visited in the window you looked at. It does not prove it is blocked.

### Visits that came from AI assistants
`site.js` pushes `{event: "ai_referral", ai_source: "chatgpt" | "perplexity" | "gemini" | "copilot" | "claude", landing_path}` once per browser tab session, from the referrer host or the `utm_source` the assistant adds to links. Many assistants strip referrers, so the true count is higher than what is measured.

In **Google Tag Manager** (container is already on the site):
1. Triggers → New → *Custom Event*, event name `ai_referral`. Repeat for `apply_click`.
2. Variables → *Data Layer Variable*: `ai_source`, `landing_path`, `listing_kind`, `listing_path`, `destination_domain`.
3. Tags → *GA4 Event* with the same event names, passing those variables as parameters, fired by the triggers above. Publish after previewing.

In **GA4** (no code needed, works without the events above):
1. Admin → Data display → Channel groups → create a group with a channel *AI assistants* where **Source** matches regex
   `(chatgpt\.com|chat\.openai\.com|perplexity\.ai|gemini\.google\.com|copilot\.microsoft\.com|claude\.ai)`.
2. Put it above *Referral* so it is matched first.
3. Reports → Acquisition → Traffic acquisition → add the secondary dimension *Landing page*.

### Weekly tracking sheet
Record, once a week, from the tools above (never estimated):

| Week of | GSC indexed pages | GSC impressions / clicks | Bing indexed pages | AI-assistant sessions (GA4) | Apply clicks | `ai_bot_visit` 4xx/5xx paths | Notes |
|---|---|---|---|---|---|---|---|

Whether an assistant *cites* the site cannot be measured from here. Ask a few real questions in each assistant now and then ("fully funded scholarships for Pakistani students", "lecturer jobs at universities") and note by hand whether the site appeared, with the date and the exact wording used.

## 4. Keeping content trustworthy

* `flask quality-check` (or **Admin → Content quality**) lists problems; it never changes a listing by itself. An expired listing is **never** switched back to active automatically. A person re-checks the official page and edits the listing.
* Run `flask quality-check --links` now and then to test every official link (slow; needs internet). A 403 or a refused connection often means the site blocks automated checks, so it is reported as "review", not as a broken link.
* The job/internship topic pages only list genuine listings of that kind. Do not add a listing to a job page just to make the page bigger.

## 5. Updating what students see: verification workflow

1. Open **Admin → Listings**, filter **Re-verification due**.
2. Open the official page in another tab, compare the deadline, eligibility, funding and link.
3. In the listing, use **Record a verification**: pick the date you actually checked, the result (verified / partly verified / not verified), a note and, if useful, the page you checked. Saving adds one line to the history and changes the public "last verified" date. It does not change "page last updated", so the sitemap `lastmod` stays honest.
4. If something differs, edit the field and save. The save changes "page last updated" and, when IndexNow is on, tells it about the page.
5. Nothing marks a listing as verified automatically. A listing with no recorded check reads "Not verified yet".

## 6. Bing Webmaster Tools and IndexNow

**Status when this was written:** the site has not been verified in Bing Webmaster Tools and IndexNow is off. Do not tell anyone otherwise until you have seen it in Bing.

### Bing verification
1. <https://www.bing.com/webmasters> → Add a site → choose **HTML Meta Tag**, copy the `content` value.
2. **Admin → Settings → Bing Webmaster Tools meta-tag verification code (msvalidate.01)** → paste, save. View source on the home page: `<meta name="msvalidate.01" content="…">` must be there.
3. Back in Bing press **Verify**, then **Sitemaps → Submit** `https://scholarcareer.com/sitemap.xml`.

### IndexNow (optional)
IndexNow tells Bing and the engines that take part that a public page was added, changed or removed. It does **not** submit anything to Google and does not guarantee indexing.

1. On Railway set `INDEXNOW_ENABLED=1` (and, if you want your own key, `INDEXNOW_KEY=` 8–128 letters, digits or dashes; otherwise a stable key is derived from `SECRET_KEY`). Redeploy.
2. `flask --app wsgi indexnow-status` prints whether it is on and the key-file address (`https://scholarcareer.com/<key>.txt`). Open that address: it must show the key.
3. `flask --app wsgi indexnow-submit --dry-run` lists what would be sent, `flask --app wsgi indexnow-submit --all` sends every public listing and guide once.
4. From then on, a new or meaningfully edited listing/guide, a listing that stops being public and a deletion are queued and sent in one batched request (at most 500 addresses an hour). Recording a verification date is not a change. Failures are logged and retried; `indexnow-submit` sends anything left.
5. While `INDEXNOW_ENABLED` is not `1` the key file answers 404 and nothing is sent.

Only public pages are ever sent. Admin, API, saved-list, unsubscribe and not-indexable pages are not.

## 7. Reading the AI visibility counters

* **Admin → AI visibility** (7/30/90 days, CSV download) and `flask --app wsgi ai-report --days 30` show how often each AI crawler fetched a page, how many of those fetches failed, and how many page views came from each assistant.
* These are counts of what this server saw. They do not show whether an assistant **mentioned** or **cited** the site, and they are not a ranking. Some assistants strip the referrer, so referral counts are a floor.
* Check mentions by hand, as in the tracking sheet above, and write down the date and the exact question asked.

## 8. Rollback

Every change is additive. To go back, revert the merge commit on `main` (`git revert -m 1 <merge-sha>`); Railway redeploys in about a minute.

* Round 1 added no database tables. Round 2 adds migration `012_verification_history_and_ai_visits.sql`: the tables `verification_log`, `ai_visits`, `indexnow_sent`, a `secondary_sources` column and the empty `bing_verification_token` setting. They are harmless if the code is reverted (old code never reads them), so no data needs to be restored or dropped.
* Settings/env: `AI_TRAINING_CRAWLERS` (round 1), `INDEXNOW_ENABLED` and `INDEXNOW_KEY` (round 2). Removing them restores the defaults (allow; IndexNow off).
