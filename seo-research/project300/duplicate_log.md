# Duplicate-check log (Project 300)

Every candidate is run through `tools/dupcheck.py` (same dedupe key, same official/application URL, same slug, same organisation with a similar title, or a very similar title) against the whole seed and every earlier batch. A candidate that matches is NOT published a second time. Candidates dropped for this reason:

| Candidate researched | Already on the site as | Why it was dropped |
|---|---|---|
| University of Sydney Vice-Chancellor's International Scholarships (Sem 2, 2027) | `vice-chancellor-s-international-scholarships-scheme` (closes 2027-02-15) | same official URL, same deadline |
| Uppsala University Global Scholarship (autumn 2027) | `uppsala-university-global-scholarship-autumn-2027` | same slug and same scholarship |
| KTH Scholarship (autumn 2027) | existing "KTH Scholarship" listing | same official URL |
| University of Helsinki Master's scholarship programme (tuition waivers) | existing "University of Helsinki Scholarship Programme" listing | same official URL |
| Euroculture Erasmus Mundus Joint Master 2027-2029 | `euroculture-erasmus-mundus-2027-2029` | same programme, same 2027-01-15 deadline |
| MultiDiverse Erasmus Mundus Joint Master 2027-2029 | existing MultiDiverse listing | same official URL |

Lesson applied from here on: `tools/known.py <keyword>` is run on an institution BEFORE it is researched.
