# Link check, 23 December 2026

Read-only check of the live site (https://scholarcareer.com). Nothing in the database was touched.

## What was checked

| Group | Count | How |
|---|---|---|
| Pages in the sitemap | 525 | fetched, every `<a href>` collected |
| Internal links found on those pages | 954 | each requested, redirects followed |
| External links (listing official/application URLs plus links inside guides) | 582 | each requested with a normal browser user agent, one retry |
| Share and calendar buttons (WhatsApp, Facebook, X, Telegram, LinkedIn, Google Calendar) | 5 patterns | one sample of each opened; all reach their service |

## Internal links

* 950 of 954 open (200).
* 16 of them redirect (301) because two guides used the wrong section in the address (for example `/jobs/…` for an internship) and one linked to `/research-internships`. Fixed in this branch (`seed/guides.json`, `GUIDE_PACK` 8, new test `tests/test_guide_links.py`).
* 3 links were dead (404): two guide links to closed Purdue and ETH Zurich programmes (the site hides closed listings) and one to the closed HEC Balochistan listing. They are now plain text with the closing date.
* `/calendar/39.ics` returned 404 once: the listing closed on 22 December and a cached page still showed the button. A fresh page no longer has it.

## External links

* 552 of 582 open (200 to 399).
* 6 are gone (404/410). Five belong to listings whose deadline has already passed and which the site already hides, so no visitor reaches them: HKU Society of Fellows, KIT postdoc, two Cambridge jobs, Cardiff technician.
* **1 affects a live listing:** `max-planck-institute-behavioral-economics-bonn-student-internship-summer-2027` (deadline 31 December 2026). Its source page returns 404, and the institute's vacancies page now says "Currently we do not accept any applications for internships!". The listing is still "verified" and open on the site.
* 14 return 403 to automated requests (bot protection). They need a manual look in a browser: MIT Admissions, UNCTAD, UNRIC (2), UN Women, PSI (2), CERN SmartRecruiters, Oxford (2, Clarendon), Aalto (2), RADMEP, eCandidat Bourgogne.
* 8 could not be reached from the test environment (connection closed before a reply). Three of them (KU Leuven, GLOCAL, EGEI) answered 200 on a second attempt. HEC BF-III (closed listing), Technion, St Andrews St Leonard's and DESY did not; they should be opened by hand.
* Others: SCK CEN answers 409 (bot protection), WTO Workday answered 429 once and 200 on retry.

## Information required from owner

1. Decide what to do with the MPI Behavioral Economics Bonn internship listing (unpublish, mark closed, or keep if you know the programme is open).
2. Open the 403 and unreachable links above once in a normal browser.
3. Inria listings 264, 265, 337, 338 (pages "not found" on 23 December) are covered in `docs/content-dedupe-review.md`.

## Update, 26 December 2026: a closed listing still linked from two guides

The UTRIP (University of Tokyo) call closed on 25 December 2026 at 17:00 Tokyo time, and the site hides a listing once its
deadline passes, so its page now returns 404. Two guides still linked to it. Fixed:

- "Scholarships without IELTS: what "no IELTS" really means": the UTRIP example is removed (five other examples remain).
- "Summer research internships abroad: timeline": UTRIP stays in the calendar as plain text, "(closed for this cycle)", the way
  Purdue and ETH Zurich already are.

All 57 distinct internal paths linked from the guides and country guides were then opened: none returns 404. Linked listings that
**close soon and will need the same treatment** (seed deadlines): USEQIP 3 Jan 2027, MIT regular-action aid 4 Jan, the AI and smart
cities communications internship 8 Jan, MPIA 14 Jan, and on 15 Jan the Tianjin CSC, the Erasmus Mundus MultiDiverse master's,
Stipendium Hungaricum and the KU Leuven Master Mind scholarship. `test_every_internal_link_in_the_new_guides_opens` will fail on
those days until the links are removed or the listings are renewed.

## Update, 26 December 2026 (second): links to listings that left the site now turn into plain text by themselves

Removing one link by hand does not last: eight more linked listings close between 3 and 15 January 2027, and the site drops a
listing once its call has closed. The guide page now checks each listing link when it builds the page
(`app/opportunities.py::link_only_live_listings`): if a published listing with that address still exists, the link stays
(this includes a closed listing that is kept for reference); if not, the guide shows the name as plain text. The stored guide
text is not changed, so a listing that comes back gets its link back.

Check with the date set to 16 January 2027 and the seed loaded as it would be then: 6 guide links point to listings that are gone
(MIT regular-action aid, MPIA, Stipendium Hungaricum, KU Leuven Master Mind, the AI and smart cities communications internship,
USEQIP); all 50 distinct internal links on the 33 rendered guide pages still open. Links to guides, list pages and the Scholar
Career sections are never touched.

`test_every_internal_link_in_the_new_guides_opens` now reads each guide page as built, so it no longer fails when a listing expires.
