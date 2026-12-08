# URL structure (audit)

The URLs below are **kept as they are**. They are already short, lowercase, hyphenated and readable, and they are
in the sitemap and in other sites' links. Renaming them (for example to `/scholarships/germany/`) would need
redirects for every old address and would risk losing existing search results, so no URL was renamed.

| Pattern | Example | Notes |
|---|---|---|
| `/` | | Home |
| `/scholarships`, `/jobs`, `/research-internships`, `/guides`, `/countries`, `/deadlines`, `/compare`, `/cv-builder` | | Hubs |
| `/scholarships/<slug>` | `/scholarships/gates-cambridge-scholarship-2027-28` | Slug is made from the title when the listing is created, is unique, and is kept when the listing is edited |
| `/jobs/<slug>` | `/jobs/staff-scientist-aalto-university-rotor-laboratory` | Jobs and internships |
| `/guides/<slug>` | | Guides; a renamed guide gets a one-step 301 to the new address (`MOVED_GUIDES` in `app/public.py`) |
| `/opportunities-in/<country>` | | Country pages; `noindex` below 3 open listings |
| `/<topic>` (for example `/fully-funded-scholarships`) | | Topic pages from `app/growth.py` `LANDINGS`; `noindex` below 3 open listings |
| `/compare/<slug>` | `/compare/european-university-scholarships` | Comparison tables; `noindex` below 3 rows |
| `/about`, `/faq`, `/privacy`, `/terms`, `/disclaimer`, `/cookies`, `/contact` | | Trust and policy pages |
| `/sitemap.xml`, `/sitemap-<n>.xml`, `/robots.txt`, `/llms.txt`, `/<indexnow-key>.txt` | | Machine files; the sitemap is an index only when it passes 45,000 URLs; the key file exists only while IndexNow is on |
| `/admin/...`, `/api/...`, `/saved`, `/unsubscribe/...`, `/calendar/...` | | Blocked in `robots.txt` and never in the sitemap |
| `/search` | | `noindex`, never in the sitemap |
| `/scholarships-for-pakistani-students`, `/scholarships-for-indian-students` | | Redirect (302) to the international-students page until enough open listings state who can apply; the redirect is lifted automatically when they do |

Rules the code enforces (and `flask quality-check` / `tests/test_crawlable_html.py` check):

* One canonical absolute `https` address per page, equal to the page's own address unless the page is `noindex`.
* Every URL in the sitemap answers 200, has exactly one `<h1>`, a title, a description and valid JSON-LD.
* A sitemap `lastmod` is the page's own `updated_at` (or the date printed on a policy page); a verification entry or a layout change does not move it.
* A guide that is renamed gets a one-step 301 to the new address, never a chain.
