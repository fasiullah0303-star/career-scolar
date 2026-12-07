"""Automatic daily import of scholarships, jobs and internships, and removal of expired listings.

Sources are chosen by the site owner in Admin > Automation:
  * RSS / Atom feeds published by universities, funders and job boards ("type | https://feed-url").
  * Optionally a Google Programmable Search engine restricted to sites the owner trusts (needs the
    GOOGLE_CSE_KEY and GOOGLE_CSE_CX variables). Scraping Google's normal result pages is not allowed.

Only facts the source actually states are stored: the title, the link, a short excerpt and a deadline that
is clearly written next to a word such as "closing date". Everything else stays empty, every imported
listing is labelled "Not checked yet", and the application link is never guessed.
"""
import html
import ipaddress
import json
import os
import re
import socket
import threading
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime

from . import countries as C
from . import opportunities as O
from .db import execute, get_db, query
from .utils import iso_utc, parse_date, utcnow

USER_AGENT = "CareerScholarBot/1.0 (listing aggregator; contact via the site)"
MAX_BYTES = 2 * 1024 * 1024
FEED_TIMEOUT = 12
PER_SOURCE_LIMIT = 20
PER_RUN_LIMIT = 60
GOOGLE_QUERIES_PER_RUN = 8
SOURCE_TYPES = ("scholarship", "job", "internship")

_run_lock = threading.Lock()


# ---------------------------------------------------------------- settings

def setting(key, default=""):
    row = query("SELECT value FROM settings WHERE key = ?", (key,), one=True)
    return row["value"] if row and row["value"] != "" else default


def put_setting(key, value):
    execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value))


def _int(key, default):
    try:
        return max(0, int(setting(key, str(default))))
    except ValueError:
        return default


def parse_sources(text):
    """Lines of `type | https://url | country=GB | org=Name` -> list of dicts, plus a list of problems."""
    sources, problems = [], []
    for n, raw in enumerate((text or "").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        kind = parts[0].lower()
        if kind not in SOURCE_TYPES or len(parts) < 2:
            problems.append(f"Line {n}: start with scholarship, job or internship, then | and the feed address.")
            continue
        url = parts[1]
        if not url.startswith("https://") or " " in url:
            problems.append(f"Line {n}: the feed address must be a full https:// link.")
            continue
        opts = {}
        for extra in parts[2:]:
            if "=" in extra:
                k, v = extra.split("=", 1)
                opts[k.strip().lower()] = v.strip()
        code = opts.get("country", "").upper()
        if code and not C.valid(code):
            problems.append(f"Line {n}: {code} is not a country code (use two letters such as GB or PK).")
            continue
        sources.append({"type": kind, "url": url, "country": code, "org": opts.get("org", "")})
    return sources, problems


def parse_queries(text):
    out, problems = [], []
    for n, raw in enumerate((text or "").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        kind, _, q = line.partition("|")
        kind, q = kind.strip().lower(), q.strip()
        if kind not in SOURCE_TYPES or len(q) < 4:
            problems.append(f"Line {n}: write scholarship, job or internship, then | and the words to search for.")
            continue
        out.append({"type": kind, "query": q[:120]})
    return out, problems


# ---------------------------------------------------------------- fetching

def _public_host(host):
    """Refuse addresses that point inside a private network."""
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False
    return True


def fetch(url):
    """GET a page over https with a time and size limit. Tests replace this function."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or not _public_host(parsed.hostname):
        raise ValueError("only public https addresses are allowed")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml, application/atom+xml, application/xml, application/json, text/xml;q=0.9, */*;q=0.5"})
    with urllib.request.urlopen(req, timeout=FEED_TIMEOUT) as resp:
        data = resp.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("the response is too large")
    return data


# ---------------------------------------------------------------- reading feeds

def _local(tag):
    return tag.rsplit("}", 1)[-1].lower() if isinstance(tag, str) else ""


def clean_text(value, limit=None):
    t = html.unescape(re.sub(r"<[^>]+>", " ", value or ""))
    t = re.sub(r"\s+", " ", t).strip()
    if limit and len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0] + "…"
    return t


def _child_text(node, *names):
    for ch in node:
        if _local(ch.tag) in names and (ch.text or "").strip():
            return ch.text.strip()
    return ""


def _to_date(value):
    if not value:
        return None
    value = value.strip()
    try:
        return parsedate_to_datetime(value).date()
    except (TypeError, ValueError, IndexError):
        pass
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def parse_feed(data):
    """RSS 2.0 or Atom bytes -> {"title": feed title, "entries": [{title, link, summary, date, author}]}."""
    if re.search(rb"<!(DOCTYPE|ENTITY)", data[:4096], re.I):
        raise ValueError("feeds with a DOCTYPE are refused")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        raise ValueError(f"not a valid feed ({e})")
    feed_title = ""
    entries = []
    nodes = list(root.iter())
    for node in nodes:
        name = _local(node.tag)
        if name in ("channel", "feed") and not feed_title:
            feed_title = clean_text(_child_text(node, "title"), 120)
        if name not in ("item", "entry"):
            continue
        link = ""
        for ch in node:
            if _local(ch.tag) == "link":
                href = ch.get("href") or (ch.text or "").strip()
                if href and (ch.get("rel") in (None, "alternate") or not ch.get("href")):
                    link = href.strip()
                    break
        author = ""
        for ch in node:
            if _local(ch.tag) in ("creator", "author", "source"):
                author = clean_text(_child_text(ch, "name") or ch.text or "", 120)
                if author:
                    break
        entries.append({
            "title": clean_text(_child_text(node, "title"), 220),
            "link": link,
            "summary": clean_text(_child_text(node, "description", "summary", "encoded", "content"), 1500),
            "date": _to_date(_child_text(node, "pubdate", "published", "updated", "date")),
            "author": author,
        })
    return {"title": feed_title, "entries": entries}


def parse_google(data):
    """Programmable Search JSON -> the same entry shape."""
    items = (json.loads(data.decode("utf-8", "replace")) or {}).get("items") or []
    out = []
    for it in items:
        out.append({"title": clean_text(it.get("title"), 220), "link": it.get("link", ""),
                    "summary": clean_text(it.get("snippet"), 600), "date": None,
                    "author": clean_text(it.get("displayLink"), 120)})
    return out


# ---------------------------------------------------------------- reading facts from text

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"], 1)}
MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})
MONTHS["sept"] = 9
_MONTH_RE = "|".join(sorted(MONTHS, key=len, reverse=True))
_DEADLINE_WORDS = (r"(?:closing\s+date|closes?(?:\s+on)?|deadline|apply\s+by|applications?\s+(?:close|due|must\s+be\s+received\s+by)|"
                   r"last\s+date|submit\s+(?:by|before)|due\s+(?:on|by))")
_DATE_FORMS = [
    rf"(?P<d>\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?(?P<m>{_MONTH_RE})\.?,?\s+(?P<y>20\d\d)",
    rf"(?P<m2>{_MONTH_RE})\.?\s+(?P<d2>\d{{1,2}})(?:st|nd|rd|th)?,?\s+(?P<y2>20\d\d)",
    r"(?P<y3>20\d\d)-(?P<m3>\d{2})-(?P<d3>\d{2})",
]
DEADLINE_RE = re.compile(_DEADLINE_WORDS + r"[^0-9A-Za-z]{0,25}(?:(?:is|:|-|–)\s*)?(?:\w+day,?\s+)?(?:" + "|".join(_DATE_FORMS) + ")", re.I)


def find_deadline(text, today=None):
    """A date written right after "deadline", "closing date", "apply by" ... or None. Never guesses."""
    today = today or utcnow().date()
    for m in DEADLINE_RE.finditer(text or ""):
        g = m.groupdict()
        try:
            if g.get("d"):
                d = date(int(g["y"]), MONTHS[g["m"].lower()], int(g["d"]))
            elif g.get("d2"):
                d = date(int(g["y2"]), MONTHS[g["m2"].lower()], int(g["d2"]))
            else:
                d = date(int(g["y3"]), int(g["m3"]), int(g["d3"]))
        except (ValueError, KeyError):
            continue
        if today - timedelta(days=366) <= d <= today + timedelta(days=900):
            return d
    return None


def _has(text, *words):
    t = (text or "").lower()
    return any(re.search(r"\b" + w, t) for w in words)


def detect_levels(text):
    levels = []
    for words, codes in (
        (("phd", "doctoral", "doctorate", "dphil"), ["phd"]),
        (("master", "msc", "mphil", "postgraduate"), ["masters"]),
        (("bachelor", "undergraduate"), ["undergrad"]),
        (("postdoc",), ["postdoc"]),
    ):
        if _has(text, *words):
            levels += [c for c in codes if c not in levels]
    return levels


def detect_job_category(text, internship):
    if internship:
        return "internship"
    if _has(text, "postdoc"):
        return "postdoc"
    if _has(text, "professor", "lecturer", "faculty", "assistant professor", "teaching fellow"):
        return "faculty"
    if _has(text, "technician", "laboratory", "technologist"):
        return "technical"
    if _has(text, "software", "data scientist", "developer", "research engineer"):
        return "research_software"
    return "other"


def detect_country(title, forced=""):
    if forced:
        return forced
    low = f" {title.lower()} "
    for code, name in C.COUNTRIES:
        if len(name) >= 6 and re.search(r"\b" + re.escape(name.lower()) + r"\b", low):
            return code
    return ""


def domain_of(url):
    return (urllib.parse.urlparse(url).hostname or "").removeprefix("www.")


# ---------------------------------------------------------------- turning an entry into a listing

def build_listing(entry, source, feed_title, today):
    """The dict for opportunities.save(), or (None, reason) when the entry should be skipped."""
    title = entry["title"]
    link = (entry["link"] or "").strip()
    if not title or len(title) < 8:
        return None, "no usable title"
    if not link.startswith("https://") or len(link) > 600:
        return None, "no https link"
    text = f"{title}. {entry['summary']}"
    deadline = find_deadline(text, today)
    if deadline and deadline < today:
        return None, "already expired"
    internship = source["type"] == "internship"
    kind = "scholarship" if source["type"] == "scholarship" else "job"
    code = detect_country(title, source.get("country", ""))
    org = source.get("org") or entry.get("author") or feed_title or domain_of(link)
    excerpt = clean_text(entry["summary"], 600)
    summary = clean_text(entry["summary"], 280) if len(excerpt) >= 40 else f"Listed from {domain_of(link)}. Open the official page for the details."
    pub = entry.get("date")
    levels = detect_levels(text) if kind == "scholarship" else []
    data = {
        "kind": kind, "title": title[:200], "organization": org[:200],
        "country_code": code or None, "is_worldwide": 0 if code else 1,
        "education_levels": ("," + ",".join(levels) + ",") if levels else "",
        "funding_types": ",fully_funded," if kind == "scholarship" and _has(text, "fully funded", "fully-funded", "full funding") else "",
        "job_category": detect_job_category(text, internship) if kind == "job" else "",
        "summary": summary,
        "overview": (excerpt + "\n\n" if excerpt else "") + "This summary was added automatically from the source's own feed. "
                    "Open the official page for the full details before you apply.",
        "official_source_url": link,
        "published_date": pub.isoformat() if pub and today - timedelta(days=366) <= pub <= today else None,
        "deadline_date": deadline.isoformat() if deadline else None,
        "verification_status": "awaiting",
        "verification_notes": f"Imported automatically from {domain_of(link)} on {today.isoformat()}. A person has not checked the details yet.",
        "status": "published" if setting("import_publish", "yes") == "yes" else "pending",
        "source_type": "import",
    }
    return data, ""


def _already_have(data):
    if query("SELECT 1 FROM import_seen WHERE url = ?", (data["official_source_url"],), one=True):
        return True
    if query("SELECT 1 FROM opportunities WHERE official_source_url = ?", (data["official_source_url"],), one=True):
        return True
    _key, dupes = O.find_duplicates(data)
    return bool(dupes)


def store(data):
    O.save(data)
    execute("INSERT OR IGNORE INTO import_seen (url, first_seen) VALUES (?, ?)", (data["official_source_url"], iso_utc()))


# ---------------------------------------------------------------- the run

def run_import(echo=None):
    """Fetch every source once. Returns a report dict; never raises for one bad source."""
    today = utcnow().date()
    say = echo or (lambda *_a, **_k: None)
    report = {"added": 0, "duplicates": 0, "expired": 0, "skipped": 0, "lines": []}
    sources, _p = parse_sources(setting("import_feeds"))
    queries, _q = parse_queries(setting("import_google_queries"))

    def take(entries, source, feed_title, label):
        added = 0
        for entry in entries:
            if added >= PER_SOURCE_LIMIT or report["added"] >= PER_RUN_LIMIT:
                break
            data, why = build_listing(entry, source, feed_title, today)
            if not data:
                report["expired" if why == "already expired" else "skipped"] += 1
                continue
            if _already_have(data):
                report["duplicates"] += 1
                continue
            store(data)
            added += 1
            report["added"] += 1
        report["lines"].append(f"{label}: {len(entries)} found, {added} added")
        say(report["lines"][-1])

    for s in sources:
        label = f"{s['type']} feed {domain_of(s['url'])}"
        try:
            feed = parse_feed(fetch(s["url"]))
            take(feed["entries"], s, feed["title"], label)
        except Exception as e:  # one broken source must not stop the others
            report["lines"].append(f"{label}: FAILED ({str(e)[:120]})")
            say(report["lines"][-1])

    key, cx = os.environ.get("GOOGLE_CSE_KEY", ""), os.environ.get("GOOGLE_CSE_CX", "")
    if queries and not (key and cx):
        report["lines"].append("Google search: skipped (GOOGLE_CSE_KEY and GOOGLE_CSE_CX are not set on the host)")
    elif queries:
        for q in queries[:GOOGLE_QUERIES_PER_RUN]:
            label = f"google search '{q['query']}'"
            url = "https://www.googleapis.com/customsearch/v1?" + urllib.parse.urlencode(
                {"key": key, "cx": cx, "q": q["query"], "num": 10, "dateRestrict": "m1"})
            try:
                take(parse_google(fetch(url)), {"type": q["type"], "country": "", "org": ""}, "", label)
            except Exception as e:
                report["lines"].append(f"{label}: FAILED ({str(e)[:80].replace(key, '***')})")
    return report


def prune_expired(echo=None):
    """Delete expired listings according to Admin > Automatic import. Returns the number deleted.

    The default scope is "none": nothing is deleted, closed pages stay online (noindex, or indexable for a
    recurring programme) so their URLs, links and history are kept. The owner can still choose "imported"
    (only listings the importer added) or "all", `expire_delete_days` after the deadline. A listing marked
    recurring is never deleted automatically, whatever the scope."""
    now = utcnow()
    scope = setting("expire_scope", "none")
    n = 0
    if scope in ("imported", "all"):
        cutoff = iso_utc(now - timedelta(days=_int("expire_delete_days", 3)))
        where = ("deadline_utc IS NOT NULL AND deadline_utc < ? AND recurring = 0"
                 + ("" if scope == "all" else " AND source_type = 'import'"))
        n = len(query(f"SELECT id FROM opportunities WHERE {where}", (cutoff,)))
        execute(f"DELETE FROM opportunities WHERE {where}", (cutoff,))
        old = iso_utc(now - timedelta(days=_int("import_keep_days", 45) or 45))
        stale = "source_type = 'import' AND deadline_utc IS NULL AND recurring = 0 AND created_at < ?"
        n += len(query(f"SELECT id FROM opportunities WHERE {stale}", (old,)))
        execute(f"DELETE FROM opportunities WHERE {stale}", (old,))
    execute("DELETE FROM import_seen WHERE first_seen < ?", (iso_utc(now - timedelta(days=200)),))
    (echo or (lambda *_a: None))(f"{n} expired listings deleted")
    return n


def run_all(echo=None):
    """One full daily pass: import, then delete what has expired. Saves a short report for Admin > Automation."""
    started = utcnow()
    put_setting("import_last_run", iso_utc(started))
    report = {"lines": [], "added": 0, "duplicates": 0, "expired": 0, "skipped": 0}
    from . import aiwrite
    try:
        if setting("import_enabled", "yes") == "yes":
            report = run_import(echo)
            report["lines"] += aiwrite.enrich_imports(echo)
            digest = aiwrite.weekly_digest(echo)
            if digest:
                report["lines"].append(f"Weekly summary post published: /guides/{digest}")
    finally:
        deleted = prune_expired(echo)
        aiwrite.prune_digests()
    text = (f"Run at {iso_utc(started)[:16].replace('T', ' ')} UTC. Added {report['added']}, "
            f"already known {report['duplicates']}, expired {report['expired']}, skipped {report['skipped']}, deleted {deleted}.\n"
            + "\n".join(report["lines"]))
    put_setting("import_last_report", text[:4000])
    return text


# ---------------------------------------------------------------- the daily trigger

def claim_daily_run(hours=22):
    """True for exactly one caller per `hours`: the one that wins the update. Safe with several workers."""
    cutoff = iso_utc(utcnow() - timedelta(hours=hours))
    db = get_db()
    cur = db.execute("UPDATE settings SET value = ? WHERE key = 'import_last_run' AND (value = '' OR value < ?)", (iso_utc(), cutoff))
    db.commit()
    return cur.rowcount == 1


def start_background(app, force=False):
    """Run the daily pass in a thread so no visitor waits for it."""
    def work():
        if not _run_lock.acquire(blocking=False):
            return
        try:
            with app.app_context():
                try:
                    run_all()
                except Exception:
                    app.logger.exception("Automatic import failed")
        finally:
            _run_lock.release()
    threading.Thread(target=work, name="auto-import", daemon=True).start()


def maybe_run_daily(app, settings):
    """Called after normal page views: starts the daily pass when it is due.

    It runs when sources are configured, or when the owner chose to delete expired listings automatically."""
    if app.config.get("TESTING") or os.environ.get("IMPORT_ON_REQUEST", "1") == "0":
        return
    has_sources = settings.get("import_enabled", "yes") == "yes" and bool(
        settings.get("import_feeds", "").strip() or settings.get("import_google_queries", "").strip())
    if not has_sources and settings.get("expire_scope", "none") not in ("all", "imported"):
        return
    last = settings.get("import_last_run", "")
    if last and last >= iso_utc(utcnow() - timedelta(hours=22)):
        return
    if claim_daily_run():
        start_background(app)
