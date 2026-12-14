# Published and modified dates: what each date means

Phase 2, Priority 3. Applies to listing pages, guides, their JSON-LD and `sitemap.xml`.

## The problem that was found

On the live site (checked 14 Dec 2026) the sitemap gives every one of the 223 scholarship pages, 227 job pages and 33
guides `lastmod = 2026-12-14`, and each page's JSON-LD said `datePublished` and `dateModified` were 14 Dec 2026, while the
visible "Published" date on the same page said something else (for example 28 Sep 2026).

Cause: the code used `opportunities.created_at` and `updated_at`. Those columns are set when a row is *inserted* into
the database, and every row was inserted on 14 Dec when the database was built from the seed (see
`docs/database-persistence.md`). They record when the database was built, not when the opportunity was published or
changed. Guides had the same problem with `updated_at`.

## What each date now means

| Where | Date | Source | If unknown |
|---|---|---|---|
| Listing JSON-LD `datePublished` | The official publication date, the same date the page shows as "Published" | `published_date` | omitted |
| Listing JSON-LD `dateModified`, sitemap `<lastmod>`, "page last updated" | The last time something a reader sees really changed | `content_modified_at` | omitted |
| Listing `lastReviewed`, "last checked" | The last time we checked the official page | `last_verified_at` | omitted |
| Guide JSON-LD `datePublished`, "Published" | The day the guide was published | `published_at` | omitted |
| Guide `dateModified`, sitemap `<lastmod>`, "· Updated" | A real edit to the guide text | `content_modified_at`; the publication day until then | the publication day |
| Hub pages (home, lists, countries, comparisons) in the sitemap | The newest creation or real-edit day of what they list | derived | omitted |

A date later than today is never published.

## `content_modified_at` (migration 013)

Two new nullable columns (`opportunities.content_modified_at`, `guides.content_modified_at`) and two database triggers.
A trigger stamps the column only when a reader-visible field actually changes value:

* listings: title, organization, summary, overview, eligibility, funding, deadline and opening dates, rolling flag,
  application and official links, documents, application steps, notes, FAQ, salary text, country/level/category fields,
  and `published_date`;
* guides: title, category, summary, body, author note.

It is **not** stamped by: a status change, a verification (`last_verified_at`, `verification_*`), SEO title or
description, the featured flag, view counters, or an admin "Save" that changes nothing. Because it is a trigger it
covers every write path (admin form, importer, scripts).

Migration 013 is additive. It backfills `content_modified_at` for a listing only where `updated_at` is later than
`created_at`, that is where the database itself shows the row was written again after it was created (an admin edit, a
status change such as closing a listing, or an enrichment). That is the closest evidence the old data holds; it can
include a save that changed nothing, so treat those few dates as "last written", not as proof of a text change. For every
other row the column stays empty. Nothing in an existing column is changed.

On the next deploy the 18 listings whose FAQ is corrected in Priority 4 will also get today's date, because their
visible FAQ really changes.

## Effect (same fresh database, before and after)

Before (`main`): every listing and guide `lastmod 2026-12-14`; JSON-LD of `kaust-fellowship-fall-2027`:
`datePublished 2026-12-14`, `dateModified 2026-12-14`, visible Published `28 Sep 2026`.

After: listing pages carry no `lastmod` until they are edited; guides carry the day they were published
(`2026-11-30`, `2026-12-01` or `2026-12-07`); the same listing's JSON-LD says `datePublished 2026-09-28` (the visible
date) and no `dateModified`; list pages and the home page still carry 14 Dec because listings really were added that day.

## What is deliberately not done

* No automatic rewrite of historic dates. The true publication date of a listing is `published_date` (set from the
  official page when known). If you know a better "last changed" date for some pages, set it through a reviewed,
  explicit change; the application will not guess one.
* An omitted `lastmod` is a valid sitemap and is better than a wrong one. It will fill in naturally as pages are edited.
