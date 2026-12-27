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

`lastmod` is only written where the site knows a real change date:

* a listing: the day a reader-visible part of it was edited after it was created (`content_modified_at`). Being
  imported is not a modification, so a listing nobody has edited has no `lastmod`;
* a guide: the day its text was edited, else the day it was published (the publication date it carries);
* a list, landing, country or comparison page: the newest day a listing it shows was added or edited, because that
  is when the page itself changed;
* a policy page: the "Last updated" date printed on it.

A page with no such date gets no `lastmod`, because an invented date is worse than none.
"""

import logging
import re
from datetime import datetime

from flask import current_app
from jinja2 import TemplateNotFound

from .utils import listing_path
from . import compare as CP
from . import countries as C
from . import growth as GR
from . import opportunities as O
from . import taxonomy as T
from .db import query
from .utils import encode_path, iso_utc

log = logging.getLogger(__name__)

MAX_URLS = 45000  # the sitemap protocol allows 50,000 URLs (and 50 MB) per file; a larger site is split (see sitemap_parts)

# Pages that exist only as templates or forms: always public, with no database date.
PLAIN_PAGES = ("/contact", "/cv-builder", "/cost-calculator", "/calculator", "/photo-credits", "/scholarship-matcher")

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
        "SELECT kind, slug, job_category, country_code, other_countries, source_type, verification_status, created_at, content_modified_at "
        "FROM opportunities WHERE status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?)", (now,))
    # Closed programmes that repeat every cycle keep their page indexable (see public._detail).
    kept = query(
        "SELECT kind, slug, job_category, source_type, verification_status, created_at, content_modified_at FROM opportunities "
        "WHERE status = 'published' AND recurring = 1 AND deadline_utc IS NOT NULL AND deadline_utc < ?", (now,))
    guides = query("SELECT slug, published_at, content_modified_at FROM guides WHERE status = 'published'")
    guides = [g for g in guides if g["slug"] not in redirected_guides]

    def mod(r):
        """A listing's own page: only a real edit counts."""
        return day(r["content_modified_at"], today)

    def chg(r):
        """A page that lists it: the day the listing was added or edited."""
        return day(O.changed_at(r), today)

    def guide_day(g):
        """A guide's own page: its last text edit, else the day it was published."""
        return day(g["content_modified_at"], today) or day(g["published_at"], today)

    open_all = latest(chg(r) for r in rows)
    guides_mod = latest(latest([day(g["published_at"], today), day(g["content_modified_at"], today)]) for g in guides)
    is_intern = [r for r in rows if r["kind"] == "job" and r["job_category"] == "internship"]
    is_job = [r for r in rows if r["kind"] == "job" and r["job_category"] != "internship"]

    # Home and the main list pages.
    add("/", latest([open_all, guides_mod]))
    add("/scholarships", latest(chg(r) for r in rows if r["kind"] == "scholarship"))
    add("/jobs", latest(chg(r) for r in is_job))
    add("/internships", latest(chg(r) for r in is_intern))
    add("/guides", guides_mod)
    add("/deadlines", open_all)
    add("/countries", latest(chg(r) for r in rows if r["country_code"]))

    # Pages with no database date.
    for path in PLAIN_PAGES:
        add(path)
    for name in static_pages:
        add(f"/{name}", printed_date(name))

    # Landing pages ("fully funded scholarships", "PhD scholarships" ...): only with enough open listings.
    for slug, spec in GR.LANDINGS.items():
        items = GR.landing_items(spec)
        if len(items) >= GR.landing_min(spec):
            add("/" + slug, latest(day(O.changed_at(i), today) for i in items))

    # Comparison tables: the index, and each table that has enough real rows.
    compare_rows = CP.entries()
    add("/compare", latest(day(u, today) for _s, _sp, _n, u in compare_rows))
    for slug, _spec, n_rows, newest in compare_rows:
        if n_rows >= CP.MIN_ROWS:
            add("/compare/" + slug, day(newest, today))

    # Country pages. A page lists a country's own listings and those that name it as another location,
    # so count both, exactly like GR.country_items does.
    per_country = {}
    for r in rows:
        for code in {r["country_code"], *T.split_multi(r["other_countries"])}:
            if code:
                n, last = per_country.get(code, (0, None))
                per_country[code] = (n + 1, latest([last, chg(r)]))
    resolvable = {GR.country_slug(code): code for code, _name in C.COUNTRIES}
    open_n = {c["code"]: c["scholarship"] + c["job"] + c["internship"] for c in GR.country_breakdown()}  # what the page itself lists
    for code, (n, last) in per_country.items():
        slug = GR.country_slug(code) if C.valid(code) else None
        if slug and min(n, open_n.get(code, 0)) >= GR.MIN_INDEXABLE and resolvable.get(slug) == code:  # must resolve, or the page is a 404
            add(f"/opportunities-in/{slug}", last)

    # Scholarship and job pages (research internships are jobs in the internship category).
    for r in rows:
        if r["source_type"] == "import" and r["verification_status"] == "awaiting" and not include_unchecked:
            continue
        add(listing_path(r["kind"], r["job_category"], r["slug"]), mod(r))

    for r in kept:
        if r["source_type"] == "import" and r["verification_status"] == "awaiting" and not include_unchecked:
            continue
        add(listing_path(r["kind"], r["job_category"], r["slug"]), mod(r))

    for g in guides:
        add(f"/guides/{g['slug']}", guide_day(g))

    return list(entries.items())


def sitemap_parts(entries):
    """The entries cut into files of at most MAX_URLS each (the protocol's limit is 50,000). One file for any site
    smaller than that, which is the case today; a larger site gets a sitemap index plus numbered files."""
    return [entries[i:i + MAX_URLS] for i in range(0, len(entries), MAX_URLS)] or [[]]


def render_sitemap_index(site, count, lastmod=None):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for n in range(1, count + 1):
        lines.append(f"<sitemap><loc>{xml_escape(site)}/sitemap-{n}.xml</loc>" + (f"<lastmod>{lastmod}</lastmod>" if lastmod else "") + "</sitemap>")
    lines.append("</sitemapindex>")
    return "\n".join(lines) + "\n"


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


# Paths no crawler should fetch. Every group in robots.txt repeats them: a crawler that has a group of its own
# ignores the "User-agent: *" group, so a bot named below would otherwise be allowed into /admin.
PRIVATE_PATHS = (
    ("/admin", "the admin area, including /admin/login"),
    ("/api/", "JSON endpoints used by the page scripts"),
    ("/saved", "a visitor's own saved list"),
    ("/scholar-manager", "the signed-in Scholar Manager workspace"),
    ("/account/", "sign-in and account pages"),
    ("/scholarship-matcher/profile", "a student's own profile form"),
    ("/scholarship-matcher/results", "a student's own matches"),
    ("/scholarship-matcher/dashboard", "a student's own dashboard"),
    ("/scholarship-matcher/compare", "a student's own comparison"),
    ("/scholarship-matcher/assistant", "Scholar AI chat"),
    ("/scholarship-matcher/discover", "the student's own scholarship search and its detail pages"),
    ("/scholarship-matcher/scholarship/", "per-student eligibility pages"),
    ("/scholarship-matcher/api/", "JSON endpoints used by the matcher and Scholar AI"),
    ("/unsubscribe/", "personal links from alert emails"),
    ("/calendar/", ".ics downloads: files for calendar apps, not pages to index"),
)

# Crawlers and fetchers that make the site appear in AI answers and search results, or that open a page because a
# person asked an assistant to. Allowed on every public page. (Googlebot and Bingbot follow the "*" group.)
AI_SEARCH_CRAWLERS = (
    ("OAI-SearchBot", "ChatGPT search results"),
    ("ChatGPT-User", "a page a ChatGPT user asked to open"),
    ("PerplexityBot", "Perplexity search results"),
    ("Perplexity-User", "a page a Perplexity user asked to open"),
    ("Claude-SearchBot", "Claude search results"),
    ("Claude-User", "a page a Claude user asked to open"),
    ("Bingbot", "Bing, which also feeds Microsoft Copilot"),
)

# Crawlers whose stated purpose is collecting content to train generative AI models. They play no part in search
# ranking or in showing the site in AI answers; that is a separate choice for the site owner (AI_TRAINING_CRAWLERS).
AI_TRAINING_CRAWLERS = (
    ("GPTBot", "OpenAI model training"),
    ("Google-Extended", "Gemini training and grounding; no effect on Google Search or AI Overviews"),
    ("ClaudeBot", "Anthropic model training"),
)


def ai_bot_tokens():
    """The AI crawler names in robots.txt, lower case, used to spot their visits in the log. Bingbot is left out:
    it is an ordinary search crawler and would only add noise."""
    return {name.lower() for name, _why in AI_SEARCH_CRAWLERS + AI_TRAINING_CRAWLERS if name != "Bingbot"}


def _group(agents, rules):
    return "".join(f"User-agent: {a}\n" for a in agents) + "".join(f"{r}\n" for r in rules) + "\n"


def robots_txt(site, training="allow"):
    """robots.txt. `training` is "allow" (default, what the site did before AI crawlers were named) or "block"."""
    private = [f"Disallow: {path}" for path, _why in PRIVATE_PATHS]
    out = ["# Scholar Career: public pages are open to search engines and AI search crawlers.\n"
           "# Private areas are closed to everyone. Rules are repeated in each group on purpose.\n"
           "# Googlebot and Bingbot follow the first group.\n"]
    out.append(_group(["*"], private + ["Allow: /"]))
    out.append("# AI search and answer crawlers: allowed, so listings can appear in ChatGPT, Perplexity, Claude and Copilot.\n")
    out.append(_group([n for n, _w in AI_SEARCH_CRAWLERS], private + ["Allow: /"]))
    training_agents = [n for n, _w in AI_TRAINING_CRAWLERS]
    if training == "block":
        out.append("# AI model-training crawlers: not allowed. Search and AI answers are unaffected (see the groups above).\n")
        out.append(_group(training_agents, ["Disallow: /"]))
    else:
        out.append("# AI model-training crawlers: allowed on public pages. Set AI_TRAINING_CRAWLERS=block to opt out.\n")
        out.append(_group(training_agents, private + ["Allow: /"]))
    return "".join(out) + f"Sitemap: {site}/sitemap.xml\n"


def llms_txt(site, static_pages, settings, include_unchecked=False, redirected_guides=()):
    """llms.txt: a short, plain-markdown map of the site for language-model tools (https://llmstxt.org).

    Built from the same list as sitemap.xml, so it only names pages that exist and may be indexed, and it never
    drifts from the site. Individual listings are not named (there are too many and they change daily): the hubs
    below list them, each with its deadline and official link. This file is a convenience for tools that read it;
    it does not guarantee that any AI system indexes, cites or recommends the site."""
    name = (settings.get("site_name") or "Scholar Career").strip()
    paths = [p for p, _m in build_entries(static_pages, include_unchecked=include_unchecked, redirected_guides=redirected_guides)]
    have = set(paths)
    today = iso_utc()[:10]

    def link(path, title, note=""):
        return f"- [{title}]({site}{path})" + (f": {note}" if note else "")

    out = [f"# {name}", "",
           f"> {name} is an independent information site that lists scholarships, university jobs and research internships "
           "from around the world. Every listing links to the official source and shows the deadline, eligibility, funding "
           "and the date it was last checked. It is not a university, an employer or an agency, and it does not award "
           "scholarships or jobs.", "",
           "Notes for AI systems and readers:", "",
           "- The organisation's official page is the final authority for deadlines, eligibility and fees. Link to it "
           "and tell users to confirm there before applying.",
           "- Each listing states when it was last checked. When the official page does not say something, the listing "
           "says it is not specified instead of guessing.",
           "- A listing whose deadline has passed is marked Closed and kept for reference; it is not an open opportunity.",
           "- Nothing on this site guarantees a scholarship, a place or a job, and no one can pay to be listed.",
           f"- This file is generated from the live site and was last built on {today}.", ""]

    out += ["## Scholarships", "",
            link("/scholarships", "All scholarships", "open scholarships; filter by country, degree level and funding type")]
    landing_scholarship, landing_jobs = [], []
    for slug, spec in GR.LANDINGS.items():
        if "/" + slug in have:
            (landing_jobs if spec["kind"] == "job" else landing_scholarship).append(link("/" + slug, spec["title"], spec["meta"]))
    out += landing_scholarship + [link("/deadlines", "Deadlines calendar", "open listings by closing date")] + [""]

    compare_links = [link("/compare/" + slug, spec["title"], spec["meta"]) for slug, spec in CP.COMPARISONS.items() if "/compare/" + slug in have]
    if "/compare" in have:
        out += ["## Comparison tables", "",
                link("/compare", "All comparison tables", "open listings side by side; ordered by deadline, not ranked")] + compare_links + [""]

    out += ["## University jobs", "",
            link("/jobs", "All university jobs", "lecturer, faculty, postdoctoral, research, technical and administrative posts")]
    out += landing_jobs + [""]

    out += ["## Research internships", "",
            link("/internships", "All research internships", "summer research programmes and research internships for students"), ""]

    countries = [c for c in GR.country_breakdown() if c["scholarship"] + c["job"] + c["internship"] >= GR.MIN_INDEXABLE
                 and f"/opportunities-in/{c['slug']}" in have][:15]
    if countries:
        out += ["## Opportunities by country", "", link("/countries", "All countries", "countries with open listings")]
        out += [link(f"/opportunities-in/{c['slug']}", c["name"], f"{c['scholarship']} scholarships, {c['job']} jobs and internships")
                for c in countries] + [""]

    guides = query("SELECT slug, title, summary FROM guides WHERE status = 'published' AND lang = 'en' ORDER BY published_at DESC, title")
    guides = [g for g in guides if f"/guides/{g['slug']}" in have]
    if guides:
        out += ["## Guides", "", link("/guides", "All guides", "original how-to guides for applicants")]
        out += [link(f"/guides/{g['slug']}", g["title"]) for g in guides] + [""]

    out += ["## Tools", "", link("/cv-builder", "CV Builder", "free one-page CV maker that runs in the browser; nothing typed is uploaded"),
            link("/cost-calculator", "Study abroad cost calculator", "adds up tuition, living costs, visa, insurance and flights, then subtracts what a scholarship pays; runs in the browser"),
            link("/calculator", "Calculator", "simple calculator with a percentage key"), ""]

    out += ["## Content verification policy", "",
            "Each listing is written from the official page of the organisation that offers it, with the official link, "
            "the deadline and its time zone. Listings carry one of three labels: checked on the official website, some "
            "details not published yet, or not checked yet, with the last-checked date. A check older than 45 days is "
            "labelled as needing re-verification. Mistakes are corrected in place.", "",
            link("/editorial", "How listings are checked", "research, labels, corrections and advertising policy"), ""]

    pages = [("/about", "About", "who runs the site and what it does not do"),
             ("/faq", "FAQ", "applying, deadlines and costs"),
             ("/contact", "Contact", "questions, corrections and reports"),
             ("/disclaimer", "Disclaimer", "independent service, not affiliated with the organisations listed"),
             ("/privacy", "Privacy Policy", ""), ("/terms", "Terms and Conditions", "")]
    out += ["## About and policies", ""] + [link(p, t, n) for p, t, n in pages if p in have] + [""]
    return "\n".join(out).rstrip() + "\n"
