"""What search engines are told about: sitemap.xml and robots.txt.

The sitemap lists exactly the pages that are allowed to be indexed. Every rule below mirrors the
`noindex` rule of the page itself in public.py, so the two can never disagree:

* a listing is included while it is published and not closed, and an imported listing nobody has
  checked yet is left out until it is checked (or the owner switches that on). A closed listing is
  included only when it is marked as repeating every cycle: its page stays indexable with a
  "closed, next call" note, so the URL keeps its history for the next round;
* a landing page or country page is included only with MIN_INDEXABLE or more open listings;
* filtered, sorted and paged list pages, search, saved items, unsubscribe pages, redirects, the
  admin area and the JSON API are never included.

`lastmod` is only written where the site knows a real change date: a listing's or guide's
`updated_at`, the newest `updated_at` among the listings a list page shows, and the "Last updated"
date printed on a policy page. A page with no such date gets no `lastmod`, because an invented
date is worse than none.
"""

import logging
import re
from datetime import datetime

from flask import current_app
from jinja2 import TemplateNotFound

from . import countries as C
from . import growth as GR
from . import taxonomy as T
from .db import query
from .utils import encode_path, iso_utc

log = logging.getLogger(__name__)

MAX_URLS = 50000  # the sitemap protocol allows 50,000 URLs (and 50 MB) per file

# Pages that exist only as templates or forms: always public, with no database date.
PLAIN_PAGES = ("/contact", "/cv-builder", "/photo-credits")

_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
_PRINTED_DATE = re.compile(r"Last updated:\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})")
_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september",
           "october", "november", "december"]


def day(value, today):
    """The YYYY-MM-DD part of a stored timestamp, or None if it is missing or not a real date.
    A date in the future is held back to today."""
    m = _DAY.match(value or "")
    if not m:
        return None
    try:
        datetime.strptime(m.group(0), "%Y-%m-%d")
    except ValueError:
        return None
    return min(m.group(0), today)


def latest(values):
    values = [v for v in values if v]
    return max(values) if values else None


def printed_date(name):
    """The 'Last updated: 30 November 2026' date shown on a policy page, as YYYY-MM-DD, else None.
    Reading the page itself means the sitemap can never drift from what visitors are told."""
    env = current_app.jinja_env
    try:
        source = env.loader.get_source(env, f"pages/{name}.html")[0]
    except TemplateNotFound:
        return None
    m = _PRINTED_DATE.search(source)
    if not m or m.group(2).lower() not in _MONTHS:
        return None
    try:
        return datetime(int(m.group(3)), _MONTHS.index(m.group(2).lower()) + 1, int(m.group(1))).strftime("%Y-%m-%d")
    except ValueError:
        return None


def build_entries(static_pages, include_unchecked=False, redirected_guides=()):
    """Every indexable URL path with its lastmod (or None), in a stable order.

    static_pages: the names of the policy pages (public.STATIC_PAGES).
    include_unchecked: whether imported, unchecked listings may be indexed (an owner setting).
    redirected_guides: guide slugs that now redirect elsewhere and so must not be listed."""
    now = iso_utc()
    today = now[:10]
    entries = {}

    def add(path, lastmod=None):
        entries.setdefault(path, lastmod)

    rows = query(
        "SELECT kind, slug, job_category, country_code, other_countries, source_type, verification_status, updated_at "
        "FROM opportunities WHERE status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?)", (now,))
    # Closed programmes that repeat every cycle keep their page indexable (see public._detail).
    kept = query(
        "SELECT kind, slug, source_type, verification_status, updated_at FROM opportunities "
        "WHERE status = 'published' AND recurring = 1 AND deadline_utc IS NOT NULL AND deadline_utc < ?", (now,))
    guides = query("SELECT slug, updated_at FROM guides WHERE status = 'published'")
    guides = [g for g in guides if g["slug"] not in redirected_guides]

    def mod(r):
        return day(r["updated_at"], today)

    open_all = latest(mod(r) for r in rows)
    guides_mod = latest(day(g["updated_at"], today) for g in guides)
    is_intern = [r for r in rows if r["kind"] == "job" and r["job_category"] == "internship"]
    is_job = [r for r in rows if r["kind"] == "job" and r["job_category"] != "internship"]

    # Home and the main list pages.
    add("/", latest([open_all, guides_mod]))
    add("/scholarships", latest(mod(r) for r in rows if r["kind"] == "scholarship"))
    add("/jobs", latest(mod(r) for r in is_job))
    add("/research-internships", latest(mod(r) for r in is_intern))
    add("/guides", guides_mod)
    add("/deadlines", open_all)
    add("/countries", latest(mod(r) for r in rows if r["country_code"]))

    # Pages with no database date.
    for path in PLAIN_PAGES:
        add(path)
    for name in static_pages:
        add(f"/{name}", printed_date(name))

    # Landing pages ("fully funded scholarships", "PhD scholarships" ...): only with enough open listings.
    for slug, spec in GR.LANDINGS.items():
        items = GR.landing_items(spec)
        if len(items) >= GR.landing_min(spec):
            add("/" + slug, latest(day(i["updated_at"], today) for i in items))

    # Country pages. A page lists a country's own listings and those that name it as another location,
    # so count both, exactly like GR.country_items does.
    per_country = {}
    for r in rows:
        for code in {r["country_code"], *T.split_multi(r["other_countries"])}:
            if code:
                n, last = per_country.get(code, (0, None))
                per_country[code] = (n + 1, latest([last, mod(r)]))
    resolvable = {GR.country_slug(code): code for code, _name in C.COUNTRIES}
    for code, (n, last) in per_country.items():
        slug = GR.country_slug(code) if C.valid(code) else None
        if slug and n >= GR.MIN_INDEXABLE and resolvable.get(slug) == code:  # must resolve, or the page is a 404
            add(f"/opportunities-in/{slug}", last)

    # Scholarship and job pages (research internships are jobs in the internship category).
    for r in rows:
        if r["source_type"] == "import" and r["verification_status"] == "awaiting" and not include_unchecked:
            continue
        section = "scholarships" if r["kind"] == "scholarship" else "jobs"
        add(f"/{section}/{r['slug']}", mod(r))

    for r in kept:
        if r["source_type"] == "import" and r["verification_status"] == "awaiting" and not include_unchecked:
            continue
        add(f"/{'scholarships' if r['kind'] == 'scholarship' else 'jobs'}/{r['slug']}", mod(r))

    for g in guides:
        add(f"/guides/{g['slug']}", day(g["updated_at"], today))

    out = list(entries.items())
    if len(out) > MAX_URLS:
        log.error("The sitemap has %d URLs; only the first %d are listed. Split it into several files.", len(out), MAX_URLS)
        out = out[:MAX_URLS]
    return out


def xml_escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")


def render_sitemap(site, entries):
    """Valid sitemap XML: absolute URLs under `site`, percent-encoded and XML-escaped."""
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, lastmod in entries:
        loc = xml_escape(site + encode_path(path))
        lines.append(f"<url><loc>{loc}</loc>" + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "") + "</url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def robots_txt(site):
    return ("User-agent: *\n"
            "Disallow: /admin\n"        # the admin area, including /admin/login
            "Disallow: /api/\n"
            "Disallow: /saved\n"
            "Disallow: /unsubscribe/\n"  # personal links from alert emails
            "Disallow: /calendar/\n"     # .ics downloads: files for calendar apps, not pages to index
            "Allow: /\n"
            "\n"
            f"Sitemap: {site}/sitemap.xml\n")
