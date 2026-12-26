# AdSense readiness report (updated 26 December 2026)

Google AdSense rejected scholarcareer.com for "Low value content". This is the state of the site after the work of the last weeks, the evidence behind each statement, what is still open, and what only the owner can do. Nothing here is a promise that Google will approve the site; no one outside Google can promise that.

*Update of 26 December 2026:* the listing originality pass (PR 101), the grade row (PRs 100 and 102) and the guide links (PRs 103 and 104) are added, the numbers below were re-measured, and the live site was checked again.

## 1. What the audit found and what is true now

The audit (`docs/seo-adsense-audit.md`, kept on the unmerged branch `claude/seo-adsense-audit-179777800414334`) named these causes. "Now" figures were measured on `main` as of 26 December 2026 (a live check of the public pages was made the same day).

| Finding | Now | How it was measured |
|---|---|---|
| About 25-32% of sentences on listing pages were repeated boilerplate | By the stricter measure of the dedupe pass (share of a listing's words in sentences of 6+ words that appear in four or more listings) the median listing is 0.8% (was 1.2%). Listings above 15%: 43 before, 0 now. Above 40% (all Inria): 27 before, 0 now. This measure is not the audit's, so the two percentages are not directly comparable | `docs/content-dedupe-review.md` |
| 93 jobs and 41 scholarships had under 250 words of real content | 6 of 455 listings in the seed are under 250 words; the median listing has 808 words of body text (scholarships 694, jobs 958, internships 901) | word count of summary, overview, eligibility, documents, procedure, dates, organisation and FAQ fields in `seed/opportunities.json` |
| Thin listing text and placeholder document lists | 223 listings rewritten from their official pages in our own words: 10 + 76 + 80 in three batches, plus 57 in the dedupe pass (no overlap between them); 267 listings changed in total once repeated filler lines are counted. No placeholder document text remains in the seed. Listings whose official page could not be read (it blocks automated access) are marked UNVERIFIED in the batch docs and keep only the facts they already had. **Second pass (PR 101):** each live listing was compared with its own official page; 243 sentences in 123 listings that repeated that page word for word were reworded, with every number, date, amount and link kept. Listings that share a run of 20 or more identical words with their page: 67 before, **0 now** (398 comparable listings; 30 pages could not be read). Listings with more than 30% of their words also on the page: 40 before, 15 now. Longest identical run: 33 words before, 19 now | `docs/content-batch1-review.md`, `content-batch2-review.md`, `content-batch3-review.md`, `content-dedupe-review.md`, `originality-review.md`; `seed/listing_corrections_u2.json` to `u5.json` and `u7.json` |
| Disruptive third-party ads (Monetag push and OnClick) on every page, loaded before consent | Removed from every page and from the CSP; the verification file `/sw.js` is 404; 15 public paths are tested for ad-network hosts | `tests/test_no_third_party_ads.py` |
| Six country pages (Czechia, Taiwan, Singapore, Norway, Hong Kong, Portugal) with 3-4 listings and no country text | The 24 country pages in the sitemap each carry an original guide: three sections, three questions and five official links. The thinnest (Norway) went from 673 to 1,226 words; the median is 1,882. Czechia still has too few listings, so its page is `noindex` and not in the sitemap | `docs/country-guides-review.md`, `tests/test_country_guides.py` |
| Broken or redirecting links | 954 internal links checked on 23 December: 950 opened, 4 returned 404 (3 in guides, fixed; 1 was a cached calendar button that no longer appears); 16 guide links that redirected were corrected. On 26 December a guide link to the UTRIP listing (closed 25 December) was removed (PR 103), and guide pages now show a listing's name as plain text whenever that listing has left the site (PR 104); checked on the live site afterwards: all 33 guides open and their 56 distinct internal links return 200. 582 external links: 552 opened, 14 refuse automated access, 4 did not load from the test machine, 6 are dead (5 belong to expired listings the site already hides; 1 is a live listing that needs your decision, see section 4) | `docs/link-check-report.md` |
| "Grades needed: Not stated. Check the official page." repeated on almost every scholarship page (217 of 219 pages in the audit) | The minimum grade is now filled from the official page for 43 of the 224 scholarships (41 added in PR 100, 2 before). Where no figure is stated (174 of the 217 live scholarship pages) the row is left out of the "Can I apply?" box (PR 102); the full Eligibility list still says "Minimum marks or GPA: Not specified". Checked on the live site: 43 pages show the row with a value, 174 do not | `docs/min-grades-review.md`, `tests/test_min_marks.py` |
| Tools not reviewed; Privacy Policy silent on Scholar Manager; CV builder asked Google for fonts before consent | Three tools exercised in a browser (desktop and phone width); fonts now hosted here; Privacy and Cookie policies updated; CV builder page explained | `docs/tools-review.md`, `tests/test_tools_pages.py` |

The listing, guide, country-page, tools, grade and guide-link changes (PRs 96 to 104) were each checked on the live site after they were merged.

## 2. Test status

Latest full suite (branch of PR 104): 1,340 passed, 48 failed, 10 skipped. 47 of the 48 failures were already on the list recorded before this work (older listing, sitemap and date tests); the 48th is `test_jobposting_markup_only_with_verified_dates`, which depends on today's date and also fails on `main`. No test added by this work fails. The guide link test no longer depends on the date: it reads each guide page as built.

## 3. Risks that remain

1. **"Genuine user interest".** The third point of Google's notice is about real visitors. Nothing in the code can create that. Changed pages must be crawled and indexed first, which takes days to weeks.
2. **Listings summarise official pages.** What the site adds is plain language, checked dates, structured facts, the tools and the guides, but a reviewer may still see listings as derivative. The more guides, comparison tables and tool use a visitor meets, the weaker that impression. The self-check (first official page only; 30 pages unreadable; not a plagiarism-tool report) still finds 104 listings with a 15 to 19 word run shared with their page, mostly fixed phrases and name lists that cannot be reworded without changing the fact.
3. **Freshness.** The site hides listings after their deadline. Unless checked listings keep being added, the number of open pages falls; 29 of the 455 seed listings are already past their deadlines, and eight listings that guides link to close between 3 and 15 January 2027 (their guide links turn into plain text by themselves, but sentences such as "closes on 15 January" stay, so re-read those guides in mid-January).
4. **Guides are signed "Written by the Scholar Career team."** There is no named editor. A real, named reviewer would help, but I cannot invent one.
5. **Consent for ads in the EEA and UK.** After approval, Google requires a Google-certified consent tool for ads shown to visitors there. The site's own cookie banner is not one; check "Privacy & messaging" in AdSense before turning ads on.

## 4. Information required from owner

- **AdSense publisher ID and ads.txt.** `/ads.txt` returns 404 because the setting is empty (checked again on 26 December). The setting is in Admin Settings and takes the form `ca-pub-6620264685340583` (the form rejects an ID without `ca-pub-`). As the Admin page says, filling it turns on both `ads.txt` and the labelled ad slots (shown only to visitors who accept advertising). Decide when to switch it on; do not set it only to get `ads.txt` unless you are ready for the slots to appear.
- **Public contact details.** Add the public contact e-mail in Admin Settings ("Public contact email"). The Contact page names the site's owner and has a form, but on 26 December it still shows no e-mail or postal address. Add a postal address only if you want to publish one.
- **Monetag dashboard.** Pause the old zones (OnClick 12533123 and 12533355; Multitag 325929 and 12533356 to 12533358). The code is already gone from the site.
- **Max Planck Institute for Behavioral Economics (Bonn) internship.** The listing is open and marked verified (deadline 31 December 2026), but the institute's page says it is not accepting internship applications. Unpublish or correct it.
- **Inria listings 264, 265, 337, 338.** Their official pages say "not found". Consider unpublishing.
- **Deadline mismatches.** Listing 335 (official page 31 January 2027, listing 31 December 2026) and listing 313 (official page 15 February 2027, listing 7 January 2027).
- **Links to open once in a normal browser:** the 14 that refuse automated access and the 4 that did not load from here (list in `docs/link-check-report.md`).
- **Country guides** are written from official pages as of December 2026 and say so on the page. Time-bound items to refresh each autumn: the UK Commonwealth Scholarship 2027/28 call, the UK Graduate visa length change from January 2027, the Swiss 2027 to 2028 round, and the Swedish Institute 2027 intake lists. Germany has no DAAD link because the DAAD sites were down while writing; add it later.
- Confirm the Stipendium Hungaricum label, and verify the Clarendon listing by hand (Oxford blocks automated reading).
- `/countries` and `/compare` (about 450 words of body text each by the earlier count) are hub pages I left unchanged.

## 5. Recommendation before you request a review

1. Do the owner items above (contact e-mail, the three listing decisions, the Monetag zones, and the ads.txt decision).
2. Wait one to two weeks. The changes went live between 24 and 26 December, so check Google Search Console around 7 to 9 January 2027 at the earliest: are the changed listings, guides and country pages crawled and indexed?
3. Do not tick "I confirm I have fixed the issues" until then; a second rejection delays the next review.
4. Keep adding checked listings and guides during the wait, so the site is visibly maintained, and re-read the guides that mention the January deadlines.
5. After approval, start with a few ad units, and set up the EEA/UK consent tool before turning ads on for all visitors.
