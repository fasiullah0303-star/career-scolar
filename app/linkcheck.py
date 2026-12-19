"""Official-link checker: finds listing links that no longer work, so a person can fix or retire the listing.

Run weekly with `flask --app app link-check` (see docs/safety-net.md). Only reads: it sends one polite HEAD request per distinct
address (a GET if the server refuses HEAD) and writes a report. It never edits a listing.

Result classes:
  ok       the address answered (2xx, or a redirect that ends on a page)
  broken   404 or 410, the name does not exist, or the connection is refused: very likely a dead link
  blocked  401, 403, 429 or 999: the site refuses automated visits, so this tells us nothing. Check by hand if you doubt it
  error    a timeout, a server error (5xx) or a TLS problem: try again later before acting
"""
import socket
import ssl
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from .db import query

UA = "ScholarCareerLinkCheck/1.0 (weekly check of official links)"
BLOCKED = {401, 403, 429, 999}


def fetch(url, timeout=15):
    """(status, note) for one address. Network errors are returned, not raised."""
    def go(method):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
        with urllib.request.urlopen(req, timeout=timeout) as r:       # redirects are followed
            return r.status
    try:
        try:
            return go("HEAD"), ""
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 405, 501):
                return go("GET"), ""
            raise
    except urllib.error.HTTPError as e:
        return e.code, e.reason or ""
    except urllib.error.URLError as e:
        reason = e.reason
        if isinstance(reason, socket.gaierror):
            return 0, "name does not exist"
        if isinstance(reason, ConnectionRefusedError):
            return 0, "connection refused"
        if isinstance(reason, (socket.timeout, TimeoutError)):
            return -1, "timed out"
        if isinstance(reason, ssl.SSLError):
            return -1, "TLS problem"
        return -1, str(reason)[:80]
    except (socket.timeout, TimeoutError):
        return -1, "timed out"
    except Exception as e:                                           # a report must finish; one odd address cannot stop it
        return -1, type(e).__name__


def classify(status):
    if 200 <= status < 400:
        return "ok"
    if status in BLOCKED:
        return "blocked"
    if status in (404, 410) or status == 0:
        return "broken"
    return "error"


def links(only_open=False):
    """Every distinct official address with the listings that use it: {url: [(id, title, field)]}."""
    sql = "SELECT id, title, official_source_url, application_url FROM opportunities WHERE status = 'published'"
    if only_open:
        sql += " AND (deadline_utc IS NULL OR deadline_utc >= strftime('%Y-%m-%dT%H:%M:%SZ','now'))"
    out = {}
    for r in query(sql + " ORDER BY id"):
        for f in ("official_source_url", "application_url"):
            u = (r[f] or "").strip()
            if u.lower().startswith(("http://", "https://")):
                out.setdefault(u, []).append((r["id"], r["title"], f))
    return out


def check(urls, fetcher=fetch, workers=8):
    """[{url, status, kind, note}] in the order given."""
    def one(u):
        status, note = fetcher(u)
        return {"url": u, "status": status, "kind": classify(status), "note": note}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(one, urls))


def report(results, usage):
    """A plain-text report: broken first, then errors and blocked, with the listings that use each address."""
    counts = {k: sum(1 for r in results if r["kind"] == k) for k in ("ok", "broken", "error", "blocked")}
    lines = [f"Link check: {len(results)} addresses. ok {counts['ok']}, broken {counts['broken']}, error {counts['error']}, blocked {counts['blocked']}", ""]
    for kind, head in (("broken", "BROKEN (fix or retire the listing)"), ("error", "ERRORS (try again later)"), ("blocked", "BLOCKED (the site refuses automated visits; check by hand if in doubt)")):
        items = [r for r in results if r["kind"] == kind]
        if not items:
            continue
        lines.append(f"== {head}: {len(items)}")
        for r in items:
            lines.append(f"  {r['status'] or 'no answer'} {r['note']} {r['url']}")
            for oid, title, field in usage.get(r["url"], [])[:5]:
                lines.append(f"      #{oid} {title[:70]} ({field})")
        lines.append("")
    return "\n".join(lines), counts
