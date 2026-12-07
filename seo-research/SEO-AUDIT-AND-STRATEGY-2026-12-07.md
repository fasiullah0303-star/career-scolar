# Scholar Career: SEO audit, research and strategy

**Date:** 7 December 2026 · **Phase:** research and audit only. **No production code, database record or URL was changed.** The only additions to the repository are this folder (`seo-research/`).
**Companion workbook:** `ScholarCareer-SEO-Research-2026-12-07.xlsx` (keywords, page map, opportunity matrix, competitor comparison, audit of all 170 listings, full crawl, seasonality, sources). Raw data and re-runnable scripts are in `data/` and `tools/`.

## 0. How to read this report

| Label | Meaning |
|---|---|
| **VERIFIED** | I measured it myself on 7 Dec 2026: live crawl of all 247 sitemap URLs, HTTP probes, page source, the repository, or a simulation against a copy of the code. |
| **THIRD-PARTY** | Stated by a competitor, news page or search summary. Unconfirmed until checked on the official site. |
| **RECOMMENDATION** | My judgement. Not a fact, and never a ranking guarantee. |

**What I could not get (so you know what is missing).** There was no access to Ahrefs, Semrush, Google Search Console, Google Analytics, Google Trends (returned 400) or the PageSpeed/CrUX API (daily quota exhausted on the shared proxy). Therefore **search volume, keyword difficulty, traffic, backlink counts and domain-authority scores are unavailable and are not estimated anywhere.** I also cannot read your production database. For listings I audited the live HTML of every listing in your sitemap and joined it to `seed/opportunities.json` by slug. Competitor sites behind bot protection (opportunitiesforyouth, scholarshiptab, findaphd, scholarshipportal, indeed) could not be fetched and are marked not assessable.

**Keyword data source.** Google Autocomplete, queried for four locales (US, PK, IN, GB) across 97 seed phrases, giving 1,442 distinct real suggestions. Autocomplete shows what people actually type and its order reflects popularity, but it carries no volume. Intent, cluster and page assignment are rule-based labels I applied; review them before acting.

---

## 1. Executive summary

**The foundation is good.** All 247 sitemap URLs return 200, every canonical is self-referencing, every page has one H1, there are no duplicate titles or descriptions, filtered/paged/search pages are `noindex, follow` with a canonical to the base page, closed listings are `noindex`, robots.txt is sane, the sitemap mirrors the page-level noindex rules, and the verification box ("checked on the official website, last checked …") is a real trust asset no sampled competitor matches. I recommend protecting all of that.

**The three biggest risks and opportunities**

1. **P0: Automatic deletion of expired listings is active again.** PR #25 reverted it, but merging PR #26 brought it back (VERIFIED, commit evidence in §5). Of your 170 listings, **132 (78%) close within 60 days and 56 within 30 days.** With the current defaults each one is hard-deleted the day after its deadline, turns into a 404 and leaves the sitemap. On the same schedule the site would shrink from 247 to roughly 115 indexable URLs by the end of February, and several country and landing pages would fall below the 3-listing threshold and drop out too. For recurring programmes (Chevening, Fulbright Pakistan, Stipendium Hungaricum, Türkiye Burslari, Erasmus Mundus) this discards the one URL that would capture demand when the next cycle opens.
2. **P0: `JobPosting` markup is emitted on student programmes that are not jobs.** 10 of the 20 pages with `JobPosting` are summer schools, student fellowships and "scholars programs" (e.g. ETH Zurich Student Summer Research Fellowship, RIKEN CBS Summer Program, Amgen Scholars, Vienna Biocenter Summer School). You asked specifically not to misuse this type. It is a policy risk and easy to fix.
3. **P1: The biggest demand pocket has no page.** "Scholarships for Pakistani students" and "…for Indian students" families appear in all four locales and expand into "after FSc / after 12th", "in Germany", "in UK", "fully funded", "masters". Your `/opportunities-in/pakistan` page lists opportunities *located in* Pakistan (3), which is a different intent from nationality eligibility. Only 8 of your listings mention Pakistan and 7 mention India. This is a **supply and data-model gap, not a copywriting gap.**

**The SERP opportunity is real but it is about accuracy, not volume.** For the head terms I searched, results are dominated by aggregators, many with stale or mislabelled cycle years ("…2025" in a title, dated slugs, disagreeing deadlines for Gates Cambridge). Your pages already carry correct, source-verified dates. That is the lever to pull.

**What I would do first (after you approve):** (a) stop auto-deleting and adopt the closed-page policy in §9; (b) fix `JobPosting` eligibility; (c) hand-write titles and descriptions for the 48 truncated titles and 88 clipped descriptions; (d) add hub/country/level links to listing pages; (e) populate `/scholarships-without-ielts` and build the PK/IN hubs only from verified data.

---

## 2. Verified baseline (the "before" numbers)

Measured 7 Dec 2026 against `https://scholarcareer.com`. Re-run `tools/crawl.py` after implementation for the "after".

| Measure | Value |
|---|---|
| URLs in sitemap | 247 = 170 listings + 28 guides + 25 country pages + 6 landing pages + 7 main hubs (home, scholarships, jobs, research-internships, guides, deadlines, countries) + 11 policy/utility pages |
| HTTP 200 / canonical self-referencing / `noindex` in sitemap | 247 / 247 / 0 |
| Duplicate titles / duplicate meta descriptions | 0 / 0 |
| Pages with exactly one H1 | 247 / 247 |
| Listing pages: rendered words (median / min / max) | 847 (jobs), 876 (scholarships) / 727 / 1,388 |
| Listing titles cut with "…" | **48 of 170 (28%)** |
| Listing meta descriptions cut with "…" | **88 of 170 (52%)** |
| Listings with a hand-written meta description / fallback to summary | 149 / 21 |
| Listing titles with no `meta_title` set | 170 of 170 (title is auto-built as "Name \| Organisation" then trimmed to 60 chars) |
| Listing pages with `JobPosting` / of which not genuine vacancies | 20 / 10 |
| Pages with `FAQPage` markup | 10 |
| Near-duplicate listing pairs (≥50% shingle overlap) | 1 cluster of 3 (Oxford mathematics postdocs) |
| Listing pages that link to a country hub | 0 of 170 |
| Orphan pages (no inbound internal link) | 1 (`/opportunities-in/czechia`) |
| Listings per education level (scholarships) | master's 64, PhD 14, undergraduate 7 |
| Listings that mention Pakistan / India | 8 / 7 |
| Deadlines: ≤14 days / 15-30 / 31-60 / >60 / none | 23 / 33 / 76 / 34 / 4 |
| `www.scholarcareer.com` | no DNS record from my resolver (see P1-6) |
| `/ads.txt` | 404 while the page header declares an AdSense account (see P2-9) |
| Mobile Lighthouse on the live site (my sandbox, 3 runs) | 94-97; LCP ≈ 1.3 s; CLS 0 |
| Core Web Vitals field data, GSC indexing/impressions/clicks | **unavailable to me** |

---

## 3. Technical SEO audit

### 3.1 What is working (VERIFIED, keep)
- **Sitemap logic** (`app/seo.py`): lists only indexable pages, real `lastmod` only, mirrors noindex rules, excludes unchecked imports, thresholds for thin hubs.
- **Canonicals and noindex rules** (`app/public.py` `page_meta`, `_detail`, `_discover`): paginated, filtered, sorted, search, saved pages are `noindex, follow` with canonical to the base page; `?utm_…` URLs canonicalise correctly.
- **Status handling:** unknown slugs return a real 404; `/archive`, `/blog`, `/career-guides` redirect with 301/302 in one hop; `http://` → `https://` 301.
- **Trust:** per-listing verification status, an editorial policy, About page with a named owner, guide author `Person` + `datePublished`/`dateModified`, "report a problem", no paid placement.
- **Performance** (Phases 1-2): mobile Lighthouse 94-97, LCP ≈ 1.3 s, CLS 0. Not a ranking blocker.

### 3.2 Issues found

| # | Finding | Evidence | Priority |
|---|---|---|---|
| T1 | Expired-listing deletion active (see §1, §9) | simulation + git history | **P0** |
| T2 | `JobPosting` on non-job programmes | 10 URLs, list in workbook | **P0** |
| T3 | Truncated titles / clipped descriptions / thin `meta_title` use | 48 / 88 / 170 | P1 |
| T4 | `www.` host does not resolve | `getent`/Python DNS failure | P1 |
| T5 | No hub/level/country links from listing pages; orphan Czechia (root cause: `/countries` counts only primary country, while the sitemap and the country page also count "other countries") | link graph | P1 |
| T6 | `/scholarships-without-ielts` has 0 listings, is `noindex`, and its title reads "(0 open)" | live page | P1 |
| T7 | `(N open)` counts inside hub titles change daily (title churn; Google may rewrite) | titles | P2 |
| T8 | `/calendar/<id>.ics` (170 files) is crawlable, not in robots.txt | link graph | P2 |
| T9 | `/ads.txt` 404 though AdSense account meta is hard-coded in `base.html`; `adsense_publisher_id` setting is empty | live probe | P2 |
| T10 | `FAQPage` markup on 10 pages: to my knowledge Google limits FAQ rich results to authoritative government/health sites, so it earns nothing visible (harmless; keep only where the FAQ is real on-page content) | Google docs (re-verify) | P3 |
| T11 | `WebSite` + `SearchAction` target `/scholarships?q=`: to my knowledge Google retired the sitelinks search box in 2024; harmless, optional to remove | Google docs (re-verify) | P3 |
| T12 | No `/favicon.ico` (404); the `<link rel="icon">` SVG exists | probe | P3 |
| T13 | `/scholarships/` (trailing slash) and mixed-case URLs 404 instead of redirecting | probe | P3 |
| T14 | No `hreflang`: **correct, do not add.** Single language (English), no regional URL variants (see §12) | - | n/a |

### 3.3 Indexation, crawl and redirect checks
- Redirect chains: none found (max one hop). Broken internal links: none among 247 crawled pages. Mobile usability and Accessibility: PSI accessibility 100 (your report); viewport present on every page.
- JavaScript rendering: all content is server-rendered Jinja; no content depends on JS. Home-page "live filters" progressively enhance normal links.
- Pagination: `?page=N` is `noindex, follow`; every listing is still reachable through the sitemap and related links, so deep listings are not orphaned.
- Image optimisation: no raster images above the fold; flag SVGs and one hero SVG. Done in Phase 1-2.

---

## 4. Structured data audit

| Type | Where | Verdict |
|---|---|---|
| `Organization`, `WebSite` | home | Keep. Add `logo` and `sameAs` (WhatsApp/Telegram/Facebook channels if you want them tied to the entity). Recommendation. |
| `BreadcrumbList` | 201 pages | Keep. Valid. **Guides have none**: add (low effort). |
| `Article` | 28 guides | Keep. Has author `Person`, `datePublished`, `dateModified`, image, publisher. Add `publisher.logo`. |
| `ItemList` | 31 hubs | Fine. Only names the list; harmless. |
| `FAQPage` | 10 pages | See T10. Keep only if the Q&A is visible on the page. |
| `JobPosting` | 20 job pages | **Restrict.** Keep for postdoc, faculty, technical, administrative, research-software vacancies **that have a verified `datePosted`**. Remove for internships, summer schools, student fellowships and "scholars programs". Add `directApply` (false unless the official page applies in-page), `identifier` (the official reference number when shown, e.g. "Ref. 538105"), and emit `addressLocality` only when known (currently emits an empty string when `city` is blank). Google requires `datePosted`, `title`, `description`, `hiringOrganization`, `jobLocation`; `validThrough` for expiring posts. Because Scholar Career is an aggregator, re-read Google's current "job posting" aggregator and apply-flow guidance before expanding use. |
| Scholarship pages | none beyond Breadcrumb | **There is no Google rich result for scholarships.** I recommend `WebPage` (or `Article`) with `dateModified` = "last checked" date and `about`/`mainEntity` only where genuine. Do not use `MonetaryGrant` or `EducationalOccupationalProgram` expecting visible features (competitors use them; I could not confirm any benefit). |
| Review/Rating/salary | none | Correct. Keep it that way: no ratings, no invented salary or dates. |

**Validation plan:** run every changed template through Google's Rich Results Test and the Schema.org validator, once for each page type (scholarship, postdoc job, faculty job, internship, guide, hub, home). I cannot run those two tools from this environment, so this is listed as a post-implementation gate, not as done.

---

## 5. The expired-listings finding in detail (P0-1)

**What happens (VERIFIED).** `app/migrations/008_expire_all.sql` sets `expire_scope='all'`, `expire_delete_days='0'`. `app/autoimport.py:prune_expired()` runs on a daily background pass triggered by normal page views (`maybe_run_daily`) and deletes every listing whose deadline has passed. `app/bootstrap.py:purge_expired_listings()` also deletes all expired listings once at start-up. A simulation on a fresh database with 5 listings given past deadlines deleted 5 of 170.

**How it came back (VERIFIED).** Commit `60156eb` introduced it. PR #25 (commit `7140bc8`, "Revert 'Delete expired listings…'") removed it: at `c1ee192` there is no migration 008, no `test_expiry.py`, no purge code. PR #26 ("Add 150 verified listings", merged at `a6e88ee`) was branched before the revert; at `a6e88ee` the migration, the purge function (2 references in `bootstrap.py`) and `tests/test_expiry.py` are all present again. **Please confirm whether you want deletion on.** The revert suggests you did not.

**Production state is unknown to me.** The values live in the `settings` table (Admin > Automatic import). If they currently read `all` / `0`, deletion is live.

**Why it matters for SEO**
- Every deletion is an indexed URL that becomes a 404; Google must recrawl to drop it. Accumulated signals (links, history) are lost.
- Sitemap and hub pages shrink with the thresholds (`MIN_INDEXABLE = 3`).
- Programme pages with annual cycles are rebuilt as new slugs each year (e.g. `…-2027-28`), so the URL never ages.
- Closed pages have standing user value: "closed, next cycle opens in August".

**Recommendation:** see the status policy in §9. In code the smallest safe change is to default `expire_scope` to a non-deleting mode, keep the existing admin control, and delete only listings with no further value (one-off vacancies) after a grace period and with a 410. Needs your decision before anything is changed.

---

## 6. Keyword research

### 6.1 Method and what the data shows
97 seed phrases × 4 locales → 1,442 distinct suggestions; 768 were suggested in ≥3 of 4 locales. After removing off-topic items (local city job searches, Indian domestic schemes, medical fellowships), 1,000 are core to Scholar Career's supply. Full list with intent, cluster, assigned page and priority: workbook sheet **Keywords**; cluster-level summary: **Opportunity Matrix**.

### 6.2 Findings that change the plan
1. **Audience-qualified scholarship queries are the largest family.** From real suggestions:
   - Pakistan: "scholarships for pakistani students" → "2026", "after fsc", "in germany", "in uk", "in saudi arabia", "in italy", "for masters", "fully funded", "undergraduate", "after 12th".
   - India: "…to study abroad", "in uk", "in germany", "to study in usa", "to study abroad after 12th science", "undergraduate".
2. **"Scholarships without IELTS" appears in all four locales**, with "2026", "2027", "and application fee", "or toefl", "in europe", "for international students", "norway". Related: "ielts waiver" (informational: meaning, universities in UK/USA, for Indian students).
3. **Named programmes have constant navigational demand** with cycle modifiers: "chevening scholarship 2027 / deadline / requirements / pakistan / india", "daad scholarship 2027 deadline / for indian students", "fulbright scholarship pakistan 2027".
4. **"fellowships" alone is a trap.** Its suggestions are dominated by medical fellowships ("after internal medicine", "after mbbs"). Use "research/postdoctoral fellowships" phrasing and never target the bare term.
5. **Research internship demand is strong and year-stamped:** "summer research internship 2027" is a top suggestion in PK, IN, US and GB; "research internships for undergraduates india", "abroad for indian students", "in japan".
6. **Generic "remote internships", "paid internships", "jobs for fresh graduates" are not your supply** (local-city and general-employment intent). Chasing them would dilute the site. Marked `Defer`.
7. **Jobs:** demand is real for "postdoc positions" (+ "in europe/germany/canada") and "assistant professor jobs" but results are city-local in PK/IN. Your international academic supply fits "postdoc positions in <country>" better than "jobs in Lahore".
8. **Informational cluster is large:** motivation letter/essay/sample/format, statement of purpose, "how to apply for scholarship (abroad/from Pakistan/after 12th)", "is X scholarship real or fake", CV for jobs abroad. Most map to guides you already have; "how to apply for scholarships abroad" and "how to find scholarships" are gaps.

### 6.3 Seasonality (see workbook **Seasonality**)
VERIFIED from official or listing data: Chevening opened early August and closed 6 Oct 2026; Gates Cambridge rounds 14 Oct 2026 / 8 Dec 2026 / 6 Jan 2027; Fulbright Pakistan 2027 closed 1 Apr 2026; Stipendium Hungaricum 2026 closed 15 Jan 2026 with 2027/28 "opening soon"; DAAD EPOS deadlines are course-specific (e.g. 15 Jun-31 Aug of the year before); Purdue SURF international deadline 15 Dec 2026; your own data has 83 deadlines in Jan 2027. THIRD-PARTY (unconfirmed): Türkiye Burslari standing 10 Jan-20 Feb window. Autocomplete shows both "2026" and "2027" variants for most terms. Google Trends curves: unavailable.

### 6.4 Search results observed (workbook **SERP observations**)
Head terms ("fully funded scholarships for international students 2027", "scholarships for pakistani students 2027", "scholarships without IELTS") return mostly aggregators, several with out-of-date cycle labels or lists dated 2021-2024; "research internships for undergraduates summer 2027" returns the official university programmes themselves. Caveat: one web-search tool, US-based, no rank tracking.

---

## 7. Competitor comparison

Sampled with real page fetches (workbook **Competitors**). Same programmes compared: Gates Cambridge and Türkiye Scholarships.

| Site | What they do well | Weakness I could verify |
|---|---|---|
| **scholars4dev** | Long-lived brand; clear category paths (`/masters-scholarships/`, `/phd-scholarships/`, `/uk-scholarships/`); Organization/Person/BlogPosting schema | Page response 1.0-1.2 s in my samples; short pages (770-840 words); a canonical mismatch on one page |
| **scholarshipunion** | **Hub-and-spoke guides subdomain** (deadline, how-to-apply, funding, FAQ pages per scholarship); rich schema; fast | A related page still titled "…2025"; 26 external links per post |
| **scholarshipsads** | Country hubs `/fully-funded-scholarships-in-<country>`; Article + FAQ + program schema | 35 external links, no detected official link on sampled pages; dated URL slug (`…3feb2026`) |
| **opportunitiescircle** | `/country/pakistan/`, level and internship category paths; long guides (2-3k words) | Keyword-stuffed 89-103 char titles; no structured data on listing pages |
| **wemakescholars** | Structured platform, university pages | Slowest (1.5-3.5 s); showed a conflicting Gates Cambridge deadline (2 Dec 2026) |
| **afterschoolafrica** | Strong Africa focus, internships/fellowships categories | Thin homepage; 18 external links on a sampled page |
| **jobs.ac.uk / euraxess / HigherEdJobs** | First-party vacancy data, huge, authoritative; euraxess has country sections | Not curation-led; hard to outrank for generic job terms |
| **Scholar Career (ours)** | Fast; official-source links on every page; verification status + last-checked date; consistent structure; no clutter | Breadcrumb-only markup; no hub links from listings; truncated titles/descriptions; no PK/IN hubs; programme pages deleted after each cycle |

**Where a stronger, non-duplicate platform can win (RECOMMENDATION):** (1) accuracy and freshness of dates against official pages, visibly; (2) nationality-aware scholarship lists (Pakistan/India) built from official eligibility, not copied lists; (3) "closed, next cycle" pages for recurring programmes; (4) a guides cluster per major programme (deadline, documents, FAQ) written from the official page; (5) fast, uncluttered pages.

---

## 8. Keyword-to-page map and cannibalisation rules

Full map: workbook **Keyword-Page Map**. Rules that prevent competing pages:

| Intent | Owner page | Never also target on |
|---|---|---|
| "scholarships 2027", deadlines | `/scholarships` | landing pages |
| "fully funded scholarships" | `/fully-funded-scholarships` | `/scholarships`, level hubs |
| "masters / phd / undergraduate scholarships" | respective hub | `/fully-funded-…` |
| "scholarships for international students" | `/scholarships-for-international-students` (differentiate from `/scholarships`: eligibility = international) | `/scholarships` |
| "scholarships without ielts" | `/scholarships-without-ielts` (browse) + language-tests guide (informational) | listings |
| "scholarships for Pakistani / Indian students" | **new** nationality hubs (only with ≥8 verified-eligible listings) | `/opportunities-in/pakistan|india` (location intent) |
| "scholarships in <country>" | country hub (split scholarship/jobs where ≥8 each) | the nationality hubs |
| "chevening / daad / fulbright …" | one evergreen page per programme | per-year duplicates |
| "research internships" | `/research-internships` | `/jobs` |
| "postdoc positions", "assistant professor jobs" | sub-hubs of `/jobs` when supply ≥15 / ≥15 | `/jobs` |
| how-to / templates / checks | the guide that matches; `/guides` index for the rest | listing pages |

Specific overlaps to fix: `/scholarships` vs `/scholarships-for-international-students`; the guide `scholarships-for-pakistani-students-how-to-plan` vs the future hub (give them clearly different titles: plan vs list).

---

## 9. Listing audit (all 170): summary

Per-listing results, drafts and issues are in workbook sheet **Listings Audit (170)** (filter by priority, type, deadline bucket). Findings by pattern:

1. **Titles (48 truncated, 28%).** `fit_title()` in `app/public.py` drops the organisation then cuts at 60 characters, producing endings like "Chinese Government Scholarship-High Level Postgraduate…" and "Erasmus Mundus Joint Master in Responsible…". Job titles often lose the university ("Assistant Professor - Integrated Circuits and Systems" with no institution). Only 44 titles carry a year. No listing has a hand-written `meta_title`. The sheet gives a rule-based **draft** for each; about 48 need a hand-written title because the programme name alone is longer than 60 characters.
2. **Descriptions (88 clipped, 21 fallback, many templated).** 149 listings have a hand-written description but they exceed the 158-character cut in `plain_text(description, 158)`, so they end mid-sentence with "…". 52 start "Master's scholarship from …". Rewrite to ≤155 characters, leading with the programme, who can apply and the deadline. I did not auto-generate descriptions: templated text is what you asked to avoid.
3. **Headings.** One H1 each, 10-14 H2s from a consistent outline (Overview, Eligibility criteria, Funding/Salary, Application process, Application deadline, Official application link, Guides). Good. Recommended: make "Funding coverage" and "Who can apply" explicit for scholarships so featured snippets can pick them up.
4. **Content depth.** Median ~411 words of article text per listing plus template. Where a field is genuinely unknown the page says so, which is correct. 4 listings have no fixed deadline (Clarendon, Humboldt, Stipendium Hungaricum, Aga Khan) and 4 have no required-documents block; do not pad them. Record `Rolling`/`Not announced` and a "last checked" note.
5. **Official source links.** Every listing has an official source and an application URL; 94 use the same URL for both (fine). Official domains are institutional or the institution's recruitment system (e.g. `lu.varbi.com` is Lund University's system). **Recommendation:** show a small "Official source: <domain>" label for institutional domains versus recruitment-platform domains, and keep the rule that third-party references are labelled as such.
6. **Duplicates.** Titles and descriptions are unique. One near-duplicate cluster: three Oxford Mathematical Institute postdoc pages share 64-67% of their wording (same department, near-identical boilerplate). Keep all three (distinct vacancies) but differentiate the first paragraph and the title; do not noindex.
7. **Internal links.** Each listing links ~4 related listings and guides, but **none to a country or level hub**. Median inbound links per listing is 6 (min 2).
8. **Structured data.** See §4.
9. **Expiry risk.** 23 close within 14 days, 56 within 30. See §5.

### Closed/expired status policy (RECOMMENDATION, needs your approval)
| Page type | While open | After closing |
|---|---|---|
| Recurring flagship programme (Chevening, Fulbright, DAAD, Gates Cambridge, Türkiye Burslari, Stipendium Hungaricum, Erasmus Mundus…) | `200`, indexable | `200`, **stays indexable** with a clear "Closed: next cycle expected ~<month>" block and a notify option; update in place when the next call opens (no new URL) |
| One-off scholarship with useful reference value | `200` indexable | `200`, `noindex, follow` (current behaviour), kept 12 months, then evaluate |
| One-off job vacancy / single-cohort internship | `200` indexable | `200` + `noindex` for ~30 days (so users arriving from old links see a closed notice), then **`410 Gone`** and removal; remove `JobPosting` immediately at expiry |
| Anything with inbound links or traffic (check Search Console first) | - | prefer `200` closed page or a `301` to the closest hub, not a 404 |

Needs: a boolean such as `recurring` on `opportunities` (additive migration, no data loss), a "next expected" note field, and changes in `bootstrap.py`/`autoimport.py`/`public._detail`.

---

## 10. Internal linking strategy

Principles: link where it helps a reader decide or continue; descriptive anchors; no sitewide keyword blocks.

1. **Listing → hubs (new "Browse more" block under the sidebar or after Overview).** A master's scholarship in Germany links to `Master's scholarships`, `Scholarships in Germany` (when the hub is indexable), `Fully funded scholarships` (when true). Anchor examples: "More master's scholarships", "Scholarships in Germany", "Fully funded scholarships". Data is already on the row (`education_levels`, `country_code`, `funding_types`). Per-listing hub list: workbook column "hubs to link from this page".
2. **Listing → guide.** Already present (every listing). Make it topical: IELTS-related listings → the language-tests guide; PhD listings → "finding a PhD supervisor"; Pakistan-eligible listings → HEC attestation and the PK plan guide.
3. **Hub → listings** already via cards. Add 2-3 sentences of unique editorial context per hub (what changed this cycle, typical deadlines, common mistakes) so hubs are more than lists.
4. **Fix the Czechia-type orphan.** Make `/countries` count the same way as the sitemap and country page (primary + other countries).
5. **Guides get more inbound links:** 7 guides have only 1-2 inbound links today. Link them from relevant hubs and from the listings they explain.
6. **Related listings:** keep current relevance-based logic; add the near-duplicate cluster to each other deliberately.
7. **Avoid:** footers with dozens of country links; auto-generated "related" links with no common attribute (the existing logic already refuses those, keep it).

---

## 11. Trust and authority (E-E-A-T) review

Present and good: named owner (About, Editorial policy), explicit verification labels with dates, "no one can pay to be listed", scam warnings and a guide on spotting fake offers, contact + report-a-problem, privacy/terms/cookies/disclaimer/copyright/photo-credits pages, guide author with `Person` schema.

Gaps to close (small):
- State plainly on About and in the footer that Scholar Career is an **independent information platform, not a university, agent, funder or employer** (About says it; make it consistent in the footer/disclaimer).
- Add an **update policy** to the editorial page: how often open listings are re-checked, what "last checked" means, and what happens at expiry (ties to §9).
- Add a short **methodology note** for the "No IELTS" labelling (already how the data works, but not public as a rule).
- Show **"Last checked" in the SERP-visible area** (first paragraph) and use it for `dateModified`.
- A public **corrections log** (small, dated) is a differentiating trust signal.
- Author info: a real, short bio and a photo for the owner already exist as settings (`editor_name`, `editor_bio`); confirm they are filled in on production.

---

## 12. International SEO strategy

**Audience and language.** The site is English-only and serves international students, especially Pakistan and India. **Do not add hreflang** (no alternate language or regional URL versions exist; hreflang would be wrong markup). Countries are targeted by content and links, not by URL structure.

**Two kinds of country page; keep them distinct.**
- *Destination* pages (where the opportunity is located): `/opportunities-in/<country>`, 25 today (each with ≥3 open listings). Keep, but (a) drop the live "(N open)" from titles, (b) split scholarships vs jobs once a country has ≥8 of each, (c) only create new ones above the existing ≥3 rule.
- *Audience* pages (who may apply): `/scholarships-for-pakistani-students`, `/scholarships-for-indian-students`. These need a **nationality-eligibility field** (e.g. `eligible_countries`, populated only from the official eligibility text; `unknown` stays `unknown`). Today `international_eligible` is yes/no/unknown for the whole world; 46 of 74 scholarships are `unknown`.

**Country priorities (evidence from your supply and the autocomplete data):**
| Country | Role | Action |
|---|---|---|
| Pakistan, India | Primary audiences | Audience hubs (gated), HEC/UGC document guides, internships-for-PK/IN section |
| United Kingdom, Germany | Largest destination demand and supply (23 / 13 listings) | Strong destination hubs; Chevening/DAAD evergreen pages |
| Türkiye, China | Named-programme demand (Türkiye Burslari, CSC) | Evergreen programme pages; wait for official 2027 calls |
| USA, Canada, Australia | High query volume, small supply (6 / 4 / 4) | Do not create new hubs until supply ≥8; focus on Fulbright, Mitacs |
| Netherlands, France, Switzerland, Japan, Sweden, Finland | Good supply | Keep existing hubs |

Do **not** create hundreds of empty country pages (explicit rule: a page exists only with unique content and ≥3-8 real listings).

---

## 13. Content development roadmap (guides must add original value)

You have 28 guides live (27 in the seed file; ~900-1,250 words each). Gaps relative to real queries (all to be written from official sources and real process knowledge, not generic filler):

| Priority | Guide | Why (evidence) |
|---|---|---|
| 1 | How to apply for scholarships abroad: the whole process, step by step (with timeline and a Pakistan/India section) | "how to apply for scholarship(s) abroad" suggested in PK/IN/GB |
| 2 | Scholarships without IELTS: what "no IELTS" really means, MOI letters, waivers by country (with a dated "checked" table) | Suggested in 4/4 locales; existing guide is general |
| 3 | Scholarships after FSc / A-levels / 12th: realistic undergraduate routes | "after fsc", "after 12th" suggestions; only 7 undergrad listings today |
| 4 | Per-programme "complete guide" clusters for 6 recurring programmes (Chevening, DAAD, Fulbright Pakistan, Türkiye, CSC, Gates Cambridge): deadline, documents, FAQ, common mistakes, written from the official page | The leader (scholarshipunion) wins with this structure; yours would be official-source-first |
| 5 | How to find scholarships (search method, official databases) | "how to find scholarships" |
| 6 | Summer research internships: how to apply as an international student (timeline Dec-Feb) | strong seasonal demand |
| 7 | Research-career guidance: from internship to PhD to postdoc (what recruiters check) | internal-link bridge between internships, PhD and jobs |
| 8 | Study-abroad admission: how admissions and scholarships interact (offer vs funding dates) | informational gap |
| 9 | Annual **"Scholarship deadlines by month"** page (update monthly) | "scholarship deadlines" top-ranked suggestion; also a natural link magnet |

Editorial standards: one named author, sources cited with official links, "last checked" date, no AI filler, no copied competitor text.

---

## 14. Backlink and authority plan (RECOMMENDATION; no link data was available)

I could not pull backlink profiles (no third-party data access), so I make no claims about your current link count or competitors'. Earn links that real people would give:

1. **Linkable assets.** The annual deadline calendar; a "how we verify" methodology page; a dataset page ("N scholarships checked this cycle, X% had a changed deadline", only with real numbers); a PK/IN eligibility explainer; a scam-spotting guide (already written, promote it).
2. **University and organisation resource pages.** International-student offices, career centres, student unions and country associations (e.g. Pakistani/Indian student societies abroad) maintain "scholarship resources" pages. Offer a specific, relevant listing or guide, never a mass email.
3. **Official-source reciprocity.** When your page helps users find an official programme, notify the programme's international office; some list independent guides.
4. **Student communities and educators.** Teachers/counsellors in Pakistan and India (alumni groups, career-counselling centres) value verified, free resources. Offer a short usable guide pack.
5. **Genuine editorial contributions.** Guest pieces on education publications and student blogs with real expertise (document attestation, deadlines).
6. **Corrections as outreach.** When a competitor page shows a wrong deadline for a major programme, do **not** attack; publish the accurate dated page and let it speak.

**Avoid:** purchased links, PBNs, automated outreach, mass directory submissions, link exchanges, exact-match anchor campaigns. Success measure: referring domains from relevant education/university sites (target a small, steady number each quarter), not link volume.

---

## 15. Google Search Console / Analytics monitoring plan

Google Tag Manager (`GTM-PD6ZQF8P`) is present on live pages (VERIFIED in the page source). A direct GA4 tag loads only when the `ga_measurement_id` setting is filled **and** no GTM container is configured (`base.html`, `site.js`), so GA4, if you use it, is wired inside GTM, which I cannot see. There is **no `google-site-verification` tag** in the page source (the `search_console_token` setting is empty), so Search Console must be verified another way (DNS or a tag in GTM). I cannot see either account; please confirm the property type (Domain vs URL-prefix, with/without `www`).

**Setup (one time)**
1. Property: prefer a **Domain property**. Submit `https://scholarcareer.com/sitemap.xml`.
2. Also verify and submit in **Bing Webmaster Tools** (and enable IndexNow if offered by your host).
3. Link GA4 ↔ Search Console. The site sends **no custom events today** (VERIFIED: no event code in the templates or `site.js`). Recommendation: add a GTM click trigger on the "Apply on Official Website" outbound link and mark that event as a GA4 key event, to measure usefulness and not only visits. This is a GTM change, not a code change.
4. Create a Looker Studio report from the Search Console export (page, query, country, device).

**Weekly checks**
| Area | Where | What to look for | Action trigger |
|---|---|---|---|
| Indexed pages | GSC > Pages | Indexed count vs sitemap (247 now; will rise with new pages) | Gap > 10% for 2+ weeks |
| Discovered, not indexed | GSC > Pages | New listing URLs sitting there | Check internal links and page quality first; **do not request indexing in bulk** |
| Crawled, not indexed | GSC > Pages | Which templates (listings vs hubs) | Thin or near-duplicate content; improve before resubmitting |
| 404s / soft 404s | GSC > Pages | Spike after expiry runs | Apply the §9 status policy |
| Excluded by noindex | GSC > Pages | Should be only filters/search/closed | Unexpected URLs = rule bug |
| Core Web Vitals | GSC > CWV, PSI | LCP < 2.5 s, INP < 200 ms, CLS < 0.1 on mobile | Regressions after releases |
| Rich results | GSC > Enhancements | Job postings: valid items, no errors; count should drop after P0-2 | Any "invalid" items |
| Performance | GSC > Performance | Impressions, clicks, CTR, average position by **query, page, country, device** | See below |
| Search appearance | GSC > Performance filter | Job postings / Breadcrumbs / Page experience | - |
| Country performance | GSC > Performance > Countries | Pakistan, India, UK, US, Germany, Türkiye | Impressions without clicks = title/description issue |

**Finding opportunities**
- *Position 8-20 queries* with decent impressions: improve that page's title/description and add internal links.
- *High impressions, low CTR:* rewrite title/meta (the 48 truncated titles first).
- *Queries landing on the wrong page* (cannibalisation): filter by query, check which URLs appear; consolidate per §8.
- *Queries with impressions and no matching page:* feed the content roadmap (PK/IN hubs, IELTS-free).
- *Pages with traffic then 404:* re-instate or 301 (§9).

**Indexing problems:** compare the sitemap URL list to the GSC "Indexed" export; classify gaps into (a) not crawled (links), (b) crawled-not-indexed (quality), (c) excluded (rules). Fix in that order. Request indexing only for a handful of strategic, already-checked pages (new hub launches), never for hundreds of URLs.

Scoreboard to record monthly: indexed pages, impressions, clicks, CTR, average position (overall and for the PK/IN/UK/DE/TR countries), top 20 queries, top 20 pages, listings with ≥1 click, CWV pass %, count of closed-page 404s.

---

## 16. Prioritised findings (what, why, change, files/records, benefit, verification)

### P0: critical
**P0-1 Auto-deletion of expired listings**
- *What:* active default deletes every listing the day after its deadline (§5).
- *Why:* URL churn, 404s, shrinking sitemap/hubs; recurring programmes lose their URL.
- *Change:* stop default deletion; adopt §9 policy; keep admin control; 410 only for low-value one-offs after grace.
- *Files/records:* `app/migrations/008_expire_all.sql` (data effect already applied in prod if deployed; compensate via settings), `app/bootstrap.py` (`purge_expired_listings`, `EXPIRED_PURGE`), `app/autoimport.py` (`prune_expired`, `maybe_run_daily`), `app/public.py` `_detail`, `app/seo.py`; `settings` rows `expire_scope`, `expire_delete_days`, `expired_purge`; tests `tests/test_expiry.py`.
- *Benefit:* preserves indexed URLs and accumulated signals; keeps hub thresholds met.
- *Verify:* Admin > Automatic import shows non-deleting settings; simulation with a past-deadline listing keeps its row; sitemap count stays stable across a deadline wave; GSC 404 count flat.

**P0-2 `JobPosting` on non-job programmes**
- *What:* 10 of 20 pages are summer programmes/student fellowships (list in workbook; filter "JobPosting action = REMOVE").
- *Why:* structured-data policy risk; can trigger a manual action or invalid items affecting job rich results site-wide.
- *Change:* emit only for postdoc/faculty/technical/administrative/research-software vacancies with verified `datePosted`; never for internships, summer schools, student fellowships; remove `JobPosting` at expiry; omit empty `addressLocality`; add `directApply`, `identifier` where the official page gives a reference.
- *Files:* `app/public.py` (`_detail` JobPosting block), `tests/test_seo.py` (+ new tests).
- *Benefit:* policy-safe markup; cleaner Enhancements report.
- *Verify:* Rich Results Test on all remaining `JobPosting` pages (expect 10 valid), GSC Enhancements, unit test asserting no `JobPosting` for `job_category='internship'`.

### P1: high impact
**P1-1 Titles.** 48 truncated, 0 hand-written. *Change:* set `meta_title` (column exists) for the 48+; fix `fit_title()` so it never ends in "…" (prefer dropping the brand, then shortening at a natural boundary); include year, level, country, funding where known. Add institution to job titles. *Files:* `opportunities.meta_title` records, `app/public.py` (`fit_title`, `_detail`). *Verify:* re-crawl: 0 titles ending "…", all ≤60.
**P1-2 Descriptions.** 88 clipped, 21 fallback, many templated. *Change:* hand-write per listing (≤155 chars, programme + who + deadline + one benefit), fix the 158 cut to end at a sentence/word boundary without "…". *Files:* `opportunities.meta_description` records, `app/utils.py` (`plain_text`). *Verify:* re-crawl; CTR on rewritten pages in GSC after 4-6 weeks.
**P1-3 Audience hubs (Pakistan, India).** *Change:* add an eligibility-by-nationality field (additive migration), populate from official pages only, build hubs once ≥8 verified-eligible listings exist; keep `/opportunities-in/pakistan|india` as destination pages. *Files:* new migration, `app/growth.py` (LANDINGS), `app/taxonomy.py`, admin form, `app/seo.py`. *Verify:* hub has ≥8 listings, indexable, in sitemap, GSC shows PK/IN impressions for "scholarships for pakistani/indian students".
**P1-4 `/scholarships-without-ielts`.** *Change:* verify each scholarship's official language policy (only label `ielts_not_required`/`none` when the official page says so), then the page populates itself via the existing rule; remove "(0 open)" from the title. *Files:* `opportunities.language_req` records, `app/growth.py`. *Verify:* ≥3 open listings → indexable and in sitemap.
**P1-5 Supply gaps.** undergraduate 7, PhD 14, PK/IN mentions 8/7. *Change:* editorial supply plan (add verified listings), not code. *Verify:* counts on hubs.
**P1-6 `www` host.** *What:* no DNS record from my resolver. *Why:* mistyped/old www links and some tools fail. *Change:* DNS CNAME to the host plus a 301 www → apex at the host/proxy. *Files:* DNS/Railway domain settings (no repo change). *Verify:* `curl -sI https://www.scholarcareer.com/` returns 301 to the apex.
**P1-7 Internal links to hubs; orphan fix.** *Change:* §10 items 1, 4, 5. *Files:* `app/templates/detail.html`, `app/growth.py` (`country_breakdown`), guide template. *Verify:* link-graph script: listings link to ≥2 hubs, 0 orphans.

### P2: content quality, linking, keywords
**P2-1** Remove "(N open)" from hub titles (title churn). `app/public.py` `_landing`, country page.
**P2-2** Add scholarship `WebPage` markup with `dateModified` = last-checked; add `BreadcrumbList` to guides. Templates/`public.py`.
**P2-3** Differentiate `/scholarships` vs `/scholarships-for-international-students`; update titles with year and audience.
**P2-4** Differentiate the three Oxford postdoc pages (lead paragraph/title).
**P2-5** Official-source labels (institution vs recruitment platform) next to the apply button.
**P2-6** Publish update policy, methodology for "no IELTS", corrections log (§11).
**P2-7** Guides: add "how to apply abroad", "no IELTS", "after FSc/12th" first (§13).
**P2-8** Disallow `/calendar/` (or `X-Robots-Tag: noindex`) so `.ics` files stop consuming crawl budget. `app/seo.py` `robots_txt`.
**P2-9** `/ads.txt`: the page declares `ca-pub-6620264685340583` but `adsense_publisher_id` is empty, so `/ads.txt` 404s. Set the setting (Admin) or remove the hard-coded meta if AdSense is not in use. `app/templates/base.html`, `settings`.

### P3: long-term authority and growth
**P3-1** Evergreen programme pages and per-programme guide clusters (§9, §13).
**P3-2** Annual "Scholarship deadlines by month" page.
**P3-3** Backlink programme (§14).
**P3-4** Postdoc/faculty sub-hubs when supply ≥15 each.
**P3-5** Trailing-slash and mixed-case redirects; `/favicon.ico`.
**P3-6** Bing Webmaster/IndexNow; Looker Studio dashboard.
**P3-7** Optional: remove `SearchAction`; add `publisher.logo`.

---

## 17. Safe implementation plan (nothing executed yet)

**Guardrails.** No listing deletion; no URL changes; migrations are additive and reversible; admin and the automated import keep working; GA/GTM/Search Console untouched; each phase is a separate PR with tests; production backup (`flask backup`) before any migration; deploy behind the existing test suite (240 tests) plus new SEO tests.

| Phase | Scope | Gate to proceed |
|---|---|---|
| **A: Stop the bleeding** | P0-1 (settings + code default), P0-2 (JobPosting rules + tests) | Your decision on deletion; Rich Results Test on 20 pages |
| **B: Snippets** | P1-1, P1-2 (data-only updates to `meta_title`/`meta_description`; `fit_title` fix) | Review of the 48 titles and 88 descriptions; no URL changes |
| **C: Linking & hygiene** | P1-6, P1-7, P2-1, P2-8, P2-9 | Link-graph re-crawl |
| **D: Data model & hubs** | P1-3/4 (additive migration + admin fields + gated hubs), closed-page policy fields | Verified eligibility data for ≥8 listings per hub |
| **E: Content** | Guides and programme clusters (§13), trust pages | Editorial review |
| **F: Authority & monitoring** | §14, §15 | Ongoing |

**Before/after measurement set** (re-run `tools/crawl.py` against the sitemap and compare to §2): titles cut, descriptions cut, `JobPosting` count/validity, listings linking to hubs, orphan count, sitemap URL count across a deadline wave, mobile Lighthouse, and (from GSC, once you share exports) impressions/clicks/CTR/position by page group.

**Decisions I need from you before Phase A:**
1. Is automatic deletion of expired listings intended? (The git history suggests the revert was.)
2. Is the §9 closed-page policy acceptable, and which programmes count as recurring?
3. Can you export from Search Console (Performance by query/page/country, last 3-16 months, plus the Pages report) so I can replace estimates with your real data?
4. Who can verify official language policies and nationality eligibility for the PK/IN and no-IELTS pages? (I will not infer them.)

---

## 18. Mapping to your requested deliverables

| # | Deliverable | Where |
|---|---|---|
| 1 | Complete SEO audit report | this document §2-5 |
| 2 | Competitor comparison report | §7 + workbook *Competitors*, *SERP observations* |
| 3 | Keyword research spreadsheet | workbook *Keywords* (1,442 rows), *Opportunity Matrix* |
| 4 | Keyword-to-page mapping | §8 + workbook *Keyword-Page Map* |
| 5 | Optimisation report for all 170 listings | §9 + workbook *Listings Audit (170)* |
| 6 | Technical SEO report | §3, §4 + workbook *Site Crawl (247)* |
| 7 | Internal linking strategy | §10 |
| 8 | Content development roadmap | §13 |
| 9 | International SEO strategy | §12 |
| 10 | Backlink acquisition strategy | §14 |
| 11 | Search Console monitoring plan | §15 |
| 12 | Complete list of modified files | **None changed.** Added only `seo-research/` (this report, the workbook, `data/`, `tools/`) |
| 13 | Before-and-after measurements | "Before" in §2 and `data/baseline-live-crawl-2026-12-07.json`; "after" follows implementation |
| 14 | Remaining issues and recommendations | §16-17 and the limits in §0 |

**Honest limits, restated.** No search volume, keyword difficulty, backlink or traffic numbers are available to me and none were estimated. SERP observations are single US-based searches, not rank tracking. Nothing here guarantees ranking; the plan is aimed at accuracy, completeness, trust and technical cleanliness, which are the durable levers.
