"""Automated content-quality checks.

Two kinds of check, both read-only (nothing here edits, hides or publishes a listing):

* data_issues(): looks at the listings in the database (sources, deadlines, countries, duplicates, check dates).
  Anything that needs a person's judgement is reported as "review", never fixed automatically. In particular a
  listing is never marked active or closed here: whether it is open comes only from its deadline.
* page_issues() / site_issues(): look at the rendered pages (title, description, canonical, headings, social
  tags, JSON-LD). site_issues() walks the URLs in sitemap.xml.

Run from the command line with `flask quality-check` (add --links to also test the official links, which needs
internet access), or read the data part in the admin panel under "Content quality".
"""

import json
import re
from collections import defaultdict
from datetime import datetime, timedelta
from urllib.parse import urlsplit

from . import opportunities as O
from . import verification as V
from .db import query
from .utils import iso_utc

ERROR, WARN, REVIEW, INFO = "error", "warning", "review", "info"
ORDER = {ERROR: 0, WARN: 1, REVIEW: 2, INFO: 3}
STALE_DAYS = V.REVERIFY_DAYS          # a "verified" listing last compared with its source longer ago than this is queued for re-check
TITLE_MAX, DESCRIPTION_MAX = 70, 175

_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)


def issue(severity, code, where, message, opp_id=None):
    return {"severity": severity, "code": code, "where": where, "message": message, "id": opp_id}


def _day_ok(value):
    if not isinstance(value, str) or not _DAY.match(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def _abs(url):
    return isinstance(url, str) and url.startswith("https://") and bool(urlsplit(url).netloc)


# ---------------------------------------------------------------- data checks

def data_issues():
    """Problems in the listing data. Needs an app context. Returns a list of issue dicts, worst first."""
    out = []
    now = iso_utc()
    today = now[:10]
    stale_before = (datetime.strptime(today, "%Y-%m-%d") - timedelta(days=STALE_DAYS)).strftime("%Y-%m-%d")
    rows = query("SELECT * FROM opportunities WHERE status = 'published' ORDER BY id")
    seen_title, seen_key = defaultdict(list), defaultdict(list)
    for r in rows:
        opp = O.enrich(r)
        where = f"{r['kind']}:{r['slug']}"
        seen_title[((r["title"] or "").strip().lower(), (r["organization"] or "").strip().lower())].append(where)
        if r["dedupe_key"]:
            seen_key[r["dedupe_key"]].append(where)
        if not (r["title"] or "").strip():
            out.append(issue(ERROR, "missing_title", where, "The listing has no title.", opp_id=r["id"]))
        if not (r["summary"] or "").strip():
            out.append(issue(WARN, "missing_summary", where, "No summary: the card and the meta description will be thin.", opp_id=r["id"]))
        if not _abs(r["official_source_url"]):
            out.append(issue(ERROR, "missing_source", where, "No https official source link: the listing cannot show where it came from.", opp_id=r["id"]))
        if r["application_url"] and not _abs(r["application_url"]):
            out.append(issue(WARN, "insecure_apply_link", where, "The application link is not an https link.", opp_id=r["id"]))
        if not r["country_code"] and not r["is_worldwide"] and not r["is_remote"]:
            out.append(issue(REVIEW, "missing_country", where, "No country is set (and it is not marked worldwide or remote).", opp_id=r["id"]))
        has_dates = r["deadline_date"] or r["rolling"] or r["recurring"] or r["opens_date"]
        if opp["state"] != "closed" and not has_dates:
            out.append(issue(REVIEW, "missing_deadline", where, "Open listing with no deadline: it shows 'Not announced yet'. Check the official page.", opp_id=r["id"]))
        if r["deadline_date"] and not _day_ok(r["deadline_date"]):
            out.append(issue(ERROR, "bad_deadline", where, f"Deadline {r['deadline_date']!r} is not a real date.", opp_id=r["id"]))
        if r["deadline_date"] and r["rolling"]:
            out.append(issue(REVIEW, "rolling_with_deadline", where, "Marked rolling but also has a deadline date.", opp_id=r["id"]))
        for col in ("published_date", "last_verified_at"):  # these two can never be in the future
            v = (r[col] or "")[:10]
            if v and (not _day_ok(v) or v > today):
                out.append(issue(ERROR, "bad_date", where, f"{col} is {r[col]!r}: not a real date, or in the future.", opp_id=r["id"]))
        if r["opens_date"] and not _day_ok(r["opens_date"][:10]):  # an opening date may well be in the future
            out.append(issue(ERROR, "bad_date", where, f"opens_date is {r['opens_date']!r}: not a real date.", opp_id=r["id"]))
        status, checked = r["verification_status"], (r["last_verified_at"] or "")[:10]
        if status == "awaiting":
            out.append(issue(REVIEW, "not_checked", where, "Published but not yet checked against the official page.", opp_id=r["id"]))
        elif not checked:
            out.append(issue(ERROR, "no_check_date", where, "Marked checked, but there is no last-checked date.", opp_id=r["id"]))
        elif checked < stale_before:
            out.append(issue(REVIEW, "stale_check", where, f"Last checked {checked}, more than {STALE_DAYS} days ago: re-check it.", opp_id=r["id"]))
        if r["kind"] == "scholarship":
            if not r["funding_types"]:
                out.append(issue(REVIEW, "missing_funding", where, "No funding type is recorded: the page shows 'Not specified'. Check the official page.", opp_id=r["id"]))
            if not r["education_levels"]:
                out.append(issue(REVIEW, "missing_level", where, "No education level is recorded: the page shows 'Not specified'.", opp_id=r["id"]))
            if not (r["eligibility"] or "").strip() and not r["eligible_countries"]:
                out.append(issue(REVIEW, "missing_eligibility", where, "No eligibility text and no recorded nationalities.", opp_id=r["id"]))
        if opp["state"] != "closed" and not (r["application_url"] or "").strip():
            out.append(issue(INFO, "no_application_link", where, "No application link: the page sends people to the official source page instead.", opp_id=r["id"]))
        if (r["required_documents"] or "").strip() in O.PLACEHOLDER_DOCUMENTS:
            out.append(issue(INFO, "documents_unconfirmed", where, "No confirmed document list (the page says so).", opp_id=r["id"]))
    flagged = set()
    for key, places in seen_title.items():
        if key[0] and len(places) > 1:
            flagged.add(frozenset(places))
            out.append(issue(ERROR, "duplicate_listing", ", ".join(places), f"Same title and organisation listed {len(places)} times."))
    for places in seen_key.values():
        if len(places) > 1 and frozenset(places) not in flagged:
            out.append(issue(WARN, "duplicate_key", ", ".join(places), "These listings share one duplicate-detection key."))
    return sorted(out, key=lambda i: (ORDER[i["severity"]], i["code"], i["where"]))


# ---------------------------------------------------------------- page checks

def extract_jsonld(html):
    """(blocks, problems): every JSON-LD script parsed, and a message for each one that is not valid JSON."""
    blocks, problems = [], []
    for raw in _LD.findall(html):
        try:
            blocks.append(json.loads(raw))
        except ValueError as e:
            problems.append(f"JSON-LD is not valid JSON: {e}")
    return blocks, problems


def _nodes(block):
    if isinstance(block, dict) and isinstance(block.get("@graph"), list):
        return block["@graph"]
    return [block] if isinstance(block, dict) else []


def jsonld_issues(html, page_url, allow_jobposting=False):
    """Check a page's structured data. `allow_jobposting` is true only for a listing that is a genuine job vacancy."""
    where, out = page_url, []
    blocks, problems = extract_jsonld(html)
    out += [issue(ERROR, "jsonld_invalid", where, p) for p in problems]
    today = iso_utc()[:10]
    types = []
    for block in blocks:
        if block.get("@context") not in ("https://schema.org", "http://schema.org"):
            out.append(issue(ERROR, "jsonld_context", where, "JSON-LD has no schema.org @context."))
        for node in _nodes(block):
            t = node.get("@type")
            if not t:
                out.append(issue(ERROR, "jsonld_type", where, "A JSON-LD node has no @type."))
                continue
            types.append(t)
            out += _node_issues(node, t, where, today, allow_jobposting)
    for t in {t for t in types if types.count(t) > 1}:
        out.append(issue(ERROR, "jsonld_duplicate", where, f"The {t} type is described {types.count(t)} times on one page."))
    return out


def _node_issues(node, t, where, today, allow_jobposting):
    out = []
    err = lambda code, msg: out.append(issue(ERROR, code, where, msg))  # noqa: E731
    if t == "JobPosting":
        if not allow_jobposting:
            err("jobposting_not_a_job", "JobPosting on a page that is not a genuine, open, verified job vacancy.")
        for key in ("title", "description", "datePosted", "validThrough", "hiringOrganization", "jobLocation"):
            if not node.get(key):
                err("jobposting_field", f"JobPosting is missing {key}.")
        if not _day_ok((node.get("datePosted") or "")[:10]) or (node.get("datePosted") or "")[:10] > today:
            err("jobposting_date", "JobPosting datePosted is not a real past date.")
        if (node.get("validThrough") or "")[:10] < today:
            err("jobposting_expired", "JobPosting validThrough is in the past: an expired post must not be marked up as active.")
    elif t == "BreadcrumbList":
        items = node.get("itemListElement") or []
        if len(items) < 2:
            err("breadcrumb_short", "BreadcrumbList has fewer than two items.")
        for i, it in enumerate(items, 1):
            if it.get("position") != i or not it.get("name") or not _abs(it.get("item")):
                err("breadcrumb_item", f"BreadcrumbList item {i} needs position {i}, a name and an absolute https item.")
    elif t in ("WebPage", "CollectionPage", "AboutPage", "ContactPage"):
        if not node.get("name") or not _abs(node.get("url")):
            err("webpage_field", f"{t} needs a name and an absolute https url.")
        for key in ("datePublished", "dateModified", "lastReviewed"):
            if key in node and (not _day_ok(node[key]) or node[key] > today):
                err("webpage_date", f"{t} {key} is {node[key]!r}: not a real date, or in the future.")
    elif t == "Article":
        for key in ("headline", "datePublished", "author", "publisher"):
            if not node.get(key):
                err("article_field", f"Article is missing {key}.")
    elif t == "FAQPage":
        qs = node.get("mainEntity") or []
        if not qs or any(not q.get("name") or not (q.get("acceptedAnswer") or {}).get("text") for q in qs):
            err("faq_field", "FAQPage needs at least one question, and every question an answer.")
    elif t == "ItemList":
        elems = node.get("itemListElement") or []
        if not elems or any(not _abs(e.get("url")) or not e.get("name") for e in elems) or node.get("numberOfItems", 0) < len(elems):
            err("itemlist_field", "ItemList needs items with an absolute https url and a name, and a correct numberOfItems.")
    elif t == "Organization":
        if not node.get("name") or not _abs(node.get("url")):
            err("organization_field", "Organization needs a name and an absolute https url.")
    elif t == "WebSite":
        if not node.get("name") or not _abs(node.get("url")):
            err("website_field", "WebSite needs a name and an absolute https url.")
    return out


def page_issues(path, html, site, noindex_ok=False):
    """Check one rendered HTML page."""
    where, out = path, []
    title = (re.search(r"<title>(.*?)</title>", html, re.S) or [None, ""])[1].strip()
    desc = (re.search(r'<meta name="description" content="([^"]*)"', html) or [None, ""])[1].strip()
    canonical = (re.search(r'<link rel="canonical" href="([^"]+)"', html) or [None, ""])[1]
    robots = (re.search(r'<meta name="robots" content="([^"]+)"', html) or [None, ""])[1]
    if not title:
        out.append(issue(ERROR, "missing_title", where, "No <title>."))
    elif len(title) > TITLE_MAX:
        out.append(issue(WARN, "long_title", where, f"Title is {len(title)} characters (over {TITLE_MAX}); it may be cut in results."))
    if not desc:
        out.append(issue(ERROR, "missing_description", where, "No meta description."))
    elif len(desc) > DESCRIPTION_MAX:
        out.append(issue(WARN, "long_description", where, f"Meta description is {len(desc)} characters (over {DESCRIPTION_MAX})."))
    if not canonical:
        out.append(issue(ERROR, "missing_canonical", where, "No canonical link."))
    elif not noindex_ok and "noindex" not in robots and canonical != site + path:
        out.append(issue(ERROR, "canonical_mismatch", where, f"Canonical is {canonical}, not the page's own address."))
    body = re.sub(r"<script.*?</script>", "", html, flags=re.S)
    levels = [int(h) for h in re.findall(r"<h([1-6])[ >]", body)]
    if levels.count(1) != 1:
        out.append(issue(ERROR, "h1_count", where, f"{levels.count(1)} <h1> elements; a page needs exactly one."))
    for a, b in zip(levels, levels[1:]):
        if b > a + 1:
            out.append(issue(WARN, "heading_skip", where, f"Heading level jumps from h{a} to h{b}."))
            break
    for tag in ('property="og:title"', 'property="og:description"', 'property="og:image"', 'name="twitter:card"', 'name="twitter:image"'):
        if tag not in html:
            out.append(issue(WARN, "social_tag", where, f"Missing {tag.split('=')[1].strip(chr(34))} tag."))
    if re.search(r"<img\b(?![^>]*\balt=)[^>]*>", html):
        out.append(issue(WARN, "image_alt", where, "An <img> has no alt attribute."))
    return out


def site_issues(client, site, limit=None):
    """Fetch every URL in sitemap.xml with `client` (a Flask test client) and check each page.
    Also reports duplicate titles and descriptions across the site."""
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    if "<sitemapindex" in xml:      # a site large enough to be split: read every numbered file
        xml = "".join(client.get(u[len(site):]).get_data(as_text=True) for u in re.findall(r"<loc>([^<]+)</loc>", xml) if u.startswith(site))
    paths = [u[len(site):] for u in re.findall(r"<loc>([^<]+)</loc>", xml) if u.startswith(site)]
    paths = paths[:limit] if limit else paths
    out, titles, descs = [], defaultdict(list), defaultdict(list)
    job_ok = _jobposting_paths()
    from unittest import mock
    with mock.patch.object(O, "count_view", lambda *_a, **_k: None):  # a check must not add to the pages' view counts
        pages = [(path, client.get(path)) for path in paths]
    for path, r in pages:
        if r.status_code != 200:
            out.append(issue(ERROR, "sitemap_not_200", path, f"The sitemap lists this URL but it answers {r.status_code}."))
            continue
        html = r.get_data(as_text=True)
        out += page_issues(path, html, site)
        out += jsonld_issues(html, site + path, allow_jobposting=path in job_ok)
        titles[(re.search(r"<title>(.*?)</title>", html, re.S) or [None, ""])[1].strip()].append(path)
        descs[(re.search(r'<meta name="description" content="([^"]*)"', html) or [None, ""])[1].strip()].append(path)
    for label, groups in (("title", titles), ("description", descs)):
        for text, places in groups.items():
            if text and len(places) > 1:
                out.append(issue(ERROR, f"duplicate_{label}", ", ".join(places[:4]), f"{len(places)} pages share one {label}."))
    return sorted(out, key=lambda i: (ORDER[i["severity"]], i["code"], i["where"]))


def _jobposting_paths():
    """Paths of the pages that are allowed to carry a JobPosting (genuine, open, verified vacancies)."""
    from .public import JOBPOSTING_CATEGORIES
    rows = query("SELECT * FROM opportunities WHERE kind = 'job' AND status = 'published'")
    allowed = set()
    for r in rows:
        opp = O.enrich(r)
        if (opp["job_category"] in JOBPOSTING_CATEGORIES and opp["state"] != "closed" and opp["verification_status"] == "verified"
                and opp["published_date"] and opp["deadline_utc"] and opp["country_code"]):
            allowed.add(opp["path"])
    return allowed


# ---------------------------------------------------------------- official links (needs internet)

def link_issues(timeout=15, limit=None):
    """Test the official source and application links with a plain HEAD/GET. Network access required.
    A 403 or a refused connection often means the site blocks automated checks, so those are 'review', not errors."""
    import urllib.error
    import urllib.request
    rows = query("SELECT slug, kind, official_source_url, application_url FROM opportunities WHERE status = 'published'")
    urls = {}
    for r in rows:
        for col in ("official_source_url", "application_url"):
            if r[col]:
                urls.setdefault(r[col], f"{r['kind']}:{r['slug']}")
    out = []
    for url, where in list(urls.items())[:limit]:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ScholarCareer link check)"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status >= 400:
                    out.append(issue(ERROR, "link_broken", where, f"{url} answered {resp.status}."))
        except urllib.error.HTTPError as e:
            sev = REVIEW if e.code in (401, 403, 405, 429) else ERROR
            out.append(issue(sev, "link_broken" if sev == ERROR else "link_blocked", where, f"{url} answered {e.code}."))
        except Exception as e:  # DNS failure, timeout, TLS problem, refused connection
            out.append(issue(REVIEW, "link_unreachable", where, f"{url} could not be reached ({type(e).__name__})."))
    return out


def summary(issues):
    counts = defaultdict(int)
    for i in issues:
        counts[i["severity"]] += 1
    return {s: counts.get(s, 0) for s in (ERROR, WARN, REVIEW, INFO)}
