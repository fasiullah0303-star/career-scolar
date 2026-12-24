# AdSense readiness report (24 December 2026)

Google AdSense rejected scholarcareer.com for "Low value content". This is the state of the site after the work of the last weeks, the evidence behind each statement, what is still open, and what only the owner can do. Nothing here is a promise that Google will approve the site; no one outside Google can promise that.

## 1. What the audit found and what is true now

The audit (`docs/seo-adsense-audit.md`, kept on the unmerged branch `claude/seo-adsense-audit-179777800414334`) named these causes. "Now" figures were measured on the current `main` plus this branch.

| Finding | Now | How it was measured |
|---|---|---|
| About 25-32% of sentences on listing pages were repeated boilerplate | By the stricter measure of the dedupe pass (share of a listing's words in sentences of 6+ words that appear in four or more listings) the median listing is 0.8% (was 1.2%). Listings above 15%: 43 before, 0 now. Above 40% (all Inria): 27 before, 0 now. This measure is not the audit's, so the two percentages are not directly comparable | `docs/content-dedupe-review.md` |
| 93 jobs and 41 scholarships had under 250 words of real content | 6 of 455 listings in the seed are under 250 words; the median listing has 806 words of body text (scholarships 695, jobs 960, internships 898) | word count of summary, overview, eligibility, documents, procedure, dates, organisation and FAQ fields in `seed/opportunities.json` |
| Thin listing text and placeholder document lists | 223 listings rewritten from their official pages in our own words: 10 + 76 + 80 in three batches, plus 57 in the dedupe pass (no overlap between them); 267 listings changed in total once repeated filler lines are counted. No placeholder document text remains in the seed. Listings whose official page could not be read (it blocks automated access) are marked UNVERIFIED in the batch docs and keep only the facts they already had | `docs/content-batch1-review.md`, `content-batch2-review.md`, `content-batch3-review.md`, `content-dedupe-review.md`; `seed/listing_corrections_u2.json` to `u5.json` |
| Disruptive third-party ads (Monetag push and OnClick) on every page, loaded before consent | Removed from every page and from the CSP; the verification file `/sw.js` is 404; 15 public paths are tested for ad-network hosts | `tests/test_no_third_party_ads.py` |
| Six country pages (Czechia, Taiwan, Singapore, Norway, Hong Kong, Portugal) with 3-4 listings and no country text | The 24 country pages in the sitemap each carry an original guide: three sections, three questions and five official links. The thinnest (Norway) went from 673 to 1,226 words; the median is 1,882. Czechia still has too few listings, so its page is `noindex` and not in the sitemap | `docs/country-guides-review.md`, `tests/test_country_guides.py` |
| Broken or redirecting links | 954 internal links checked: 950 opened, 4 returned 404 (3 in guides, fixed; 1 was a cached calendar button that no longer appears); 16 guide links that redirected were corrected. 582 external links: 552 opened, 14 refuse automated access, 4 did not load from the test machine, 6 are dead (5 belong to expired listings the site already hides; 1 is a live listing that needs your decision, see section 4) | `docs/link-check-report.md` |
| Tools not reviewed; Privacy Policy silent on Scholar Manager; CV builder asked Google for fonts before consent | Three tools exercised in a browser (desktop and phone width); fonts now hosted here; Privacy and Cookie policies updated; CV builder page explained | `docs/tools-review.md`, `tests/test_tools_pages.py` |

The listing, guide and country-page changes (PRs 96, 97, 98) were each checked on the live site after they were merged. The tools branch, which also carries this report, is not merged yet.

## 2. Test status

Full suite on the tools branch: 1,320 passed, 48 failed, 10 skipped. 47 of the 48 failures were already on the list recorded before this work (older listing, sitemap and date tests); the 48th is `test_jobposting_markup_only_with_verified_dates`, which depends on today's date and also fails on `main`. No test added by this work fails.

## 3. Risks that remain

1. **"Genuine user interest".** The third point of Google's notice is about real visitors. Nothing in the code can create that. Changed pages must be crawled and indexed first, which takes days to weeks.
2. **Listings summarise official pages.** What the site adds is plain language, checked dates, structured facts, the tools and the guides, but a reviewer may still see listings as derivative. The more guides, comparison tables and tool use a visitor meets, the weaker that impression.
3. **Freshness.** The site hides listings after their deadline. Unless checked listings keep being added, the number of open pages falls; 14 seed listings are already past their deadlines.
4. **"Grades needed: Not stated. Check the official page." is still on almost every scholarship page.** The audit counted 217 of 219 pages. Today 25 of 25 live scholarship pages sampled show it. The text is honest, but the field is filled for only 2 of the 224 scholarships in the seed, so one identical row repeats across the site. Two ways out: fill the field from the official pages in a separate research pass, or stop showing the row when the value is missing. I did not change this because it alters the "Can I apply?" box; it is your decision.
5. **Guides are signed "Written by the Scholar Career team."** There is no named editor. A real, named reviewer would help, but I cannot invent one.
6. **Consent for ads in the EEA and UK.** After approval, Google requires a Google-certified consent tool for ads shown to visitors there. The site's own cookie banner is not one; check "Privacy & messaging" in AdSense before turning ads on.

## 4. Information required from owner

- **AdSense publisher ID and ads.txt.** `/ads.txt` returns 404 because the setting is empty. The setting is in Admin Settings and takes the form `ca-pub-6620264685340583` (the form rejects an ID without `ca-pub-`). As the Admin page says, filling it turns on both `ads.txt` and the labelled ad slots (shown only to visitors who accept advertising). Decide when to switch it on; do not set it only to get `ads.txt` unless you are ready for the slots to appear.
- **Public contact details.** Add the public contact e-mail in Admin Settings ("Public contact email"). The Contact page names the site's owner but shows no e-mail or postal address today. Add a postal address only if you want to publish one.
- **Monetag dashboard.** Pause the old zones (OnClick 12533123 and 12533355; Multitag 325929 and 12533356 to 12533358). The code is already gone from the site.
- **Max Planck Institute for Behavioral Economics (Bonn) internship.** The listing is open and marked verified (deadline 31 December 2026), but the institute's page says it is not accepting internship applications. Unpublish or correct it.
- **Inria listings 264, 265, 337, 338.** Their official pages say "not found". Consider unpublishing.
- **Deadline mismatches.** Listing 335 (official page 31 January 2027, listing 31 December 2026) and listing 313 (official page 15 February 2027, listing 7 January 2027).
- **Links to open once in a normal browser:** the 14 that refuse automated access and the 4 that did not load from here (list in `docs/link-check-report.md`).
- **Country guides** are written from official pages as of December 2026 and say so on the page. Time-bound items to refresh each autumn: the UK Commonwealth Scholarship 2027/28 call, the UK Graduate visa length change from January 2027, the Swiss 2027 to 2028 round, and the Swedish Institute 2027 intake lists. Germany has no DAAD link because the DAAD sites were down while writing; add it later.
- Confirm the Stipendium Hungaricum label, and verify the Clarendon listing by hand (Oxford blocks automated reading).
- `/countries` (457 words) and `/compare` (443 words) are hub pages I left unchanged.

## 5. Recommendation before you request a review

1. Do the owner items above (contact e-mail, the three listing decisions, the Monetag zones, and the ads.txt decision).
2. Decide about the "Grades needed: Not stated" row (risk 4).
3. Wait one to two weeks. In Google Search Console check that the changed pages are crawled and indexed.
4. Do not tick "I confirm I have fixed the issues" until then; a second rejection delays the next review.
5. Keep adding checked listings and guides during the wait, so the site is visibly maintained.
6. After approval, start with a few ad units, and set up the EEA/UK consent tool before turning ads on for all visitors.
