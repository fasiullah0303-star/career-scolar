# Listing originality review (round 2): copied sentences reworded

**Date:** 24 December 2026 · **Branch:** `claude/uniqueness-1798138749` · **Correction file:** `seed/listing_corrections_u7.json` · **`DATA_FIX_PACK`:** 15

## Why this round

After the earlier rewrites (u2–u5) I compared every live listing with its own official page (read-only). Many listings
still repeated whole sentences of that page word for word. Google AdSense asks for original content, so this round
rewrites those sentences in our own words. No fact was changed: names, dates, amounts, conditions and links stay as they were.

## How the check works

* For each of the 428 live listings with a source link, the text of the official page was fetched once and saved outside the repository.
* The check lists every run of words that is identical, in the same order, in a listing and in that page (6-word
  shingles, joined into runs). Result: 398 listings could be compared. The other 30 pages could not be read (blocked, PDF or
  script-only), so they are **not** covered by these numbers.
* Only the first official page of each listing is compared. Sub-pages, PDFs and the wider web are not.
  This is a self-check, not a plagiarism-tool report.

## Result

| Measure (398 comparable listings) | Before | After |
|---|---|---|
| Listings with a word-for-word run of **20 words or more** | 67 | **0** |
| Listings with a run of 15 words or more | 188 | 104 |
| Listings where more than 30% of the words also sit on the official page | 40 | 15 |
| Longest word-for-word run | 33 words | 19 words |
| Highest share of words also on the official page | 44.4% | 33.7% |
| Median share of words also on the official page | 12.3% | 11.6% |

What remains is mostly names, programme titles, lists of countries, amounts and short fixed phrases (for example "a
Master's degree or equivalent", "the right to live and work in the UK"). Those cannot be reworded without changing
the fact, so I left them. Listings that are mainly a requirement list (job adverts) have the highest remaining share.

## What changed

* 243 sentences or paragraphs, in 173 fields, in **123 listings** (67 scholarships, 56 jobs and programmes).
* Fields touched: overview 95, eligibility 56, faq 10, required documents 6, organisation 3, application procedure 2, applicant notes 1.
* Word count of the touched listings: 88,225 before, 88,350 after (nothing was cut or padded; the test requires each
  field to stay within 80–130% of its old length).
* Only these columns changed in `seed/opportunities.json`; no title, date, link or amount column was edited.

## How a change reaches the live site

`seed/listing_corrections_u7.json` holds one row per field: `old` (the full text now live) and `new`. At start-up the
row is applied only if the stored text still equals `old`, so a value edited in the admin panel is never replaced and
the second start-up changes nothing. `DATA_FIX_PACK` is raised to "15" so the corrections run once on deploy.
**No database change is made until this branch is merged and deployed**, which needs the owner's approval.

## Tests (`tests/test_listing_originality.py`)

* the file is well formed, all fields are allowed ones, `old` differs from `new`;
* the seed holds the same text as the file;
* **every number, date, amount and link in the old wording is still in the new wording** (this caught one lost "2027", fixed);
* no field shrank or grew by more than the limits above; list items and "A:" answers keep their shape;
* no marketing filler was added;
* the correction applies once, shows on the live page, and never over an admin's edit.

## Not done / limits

* 104 listings still share a 15-to-19-word run with their page. Most are fixed phrases or name lists. More could be
  reworded in a further round, with diminishing returns.
* The 30 unreadable pages and every sub-page or PDF were not compared.
* Wording was checked by me for meaning, not by the official institutions. Each listing still links to its official
  page, and applicants should confirm requirements there.
