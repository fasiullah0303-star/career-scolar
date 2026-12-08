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
3. Optionally enable IndexNow (Bing → *Configure My Site*); it is not built in.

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
* Run `flask quality-check --links` before a big release to test every internal link (slow; uses the test client).
* The job/internship topic pages only list genuine listings of that kind. Do not add a listing to a job page just to make the page bigger.

## 5. Rollback

Every change is additive and reachable through one merge commit. To go back, revert that merge commit on `main` (`git revert -m 1 <merge-sha>`); Railway redeploys in about a minute. No database tables were added or changed, so no data needs to be restored. The only setting added is `AI_TRAINING_CRAWLERS`; removing it restores the default (`allow`).
