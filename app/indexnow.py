"""IndexNow: tell Bing (and the other engines that take part) when a public page is added, changed or removed.

IndexNow does not submit anything to Google and does not guarantee that a page is indexed; it only says "this
address changed, come and look". It is OFF unless INDEXNOW_ENABLED=1 is set on the host, so deploying this code
changes nothing by itself.

Rules this module keeps:

* Only public addresses are ever sent: a published listing that the sitemap lists, and a published guide. Admin,
  API, saved-list and unsubscribe addresses are never sent, and neither is an unchecked import the sitemap leaves out.
* Only a meaningful change is sent: a new listing, an edit that changes its text or deadline (`updated_at`), a listing
  that stopped being public, a deleted listing or guide. Recording a verification date does not count as a change.
* An address is not sent twice for the same state: what was last sent is kept in `indexnow_sent`.
* Changes are collected for a short while and sent as one request, never one request per listing, and at most
  MAX_PER_HOUR addresses are sent in an hour.
* A failure is logged (it shows in Admin > System) and retried a few times for network errors, 429 and 5xx; a
  rejection (400, 403, 422) is not retried. A failed address is not marked as sent, so `flask indexnow-submit` sends it later.
* The key is public by design (the key file is how an engine checks you own the site). It is made from SECRET_KEY, or
  set with INDEXNOW_KEY, and never stored.
"""

import hashlib
import hmac
import json
import logging
import os
import re
import threading
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from flask import current_app

from .db import execute, query
from .utils import _is_local_host, iso_utc

log = logging.getLogger(__name__)

ENDPOINT = "https://api.indexnow.org/indexnow"
BATCH_SECONDS = 45          # changes are collected this long and sent together
MAX_PER_REQUEST = 1000      # the protocol allows 10,000; a smaller batch keeps one bad address from costing the lot
MAX_PER_HOUR = 500
RETRIES = (2, 6)            # seconds to wait before the 2nd and 3rd attempt
_KEY_RE = re.compile(r"^[A-Za-z0-9-]{8,128}$")

_lock = threading.Lock()
_pending = {}               # path -> reason
_timer = None


# ---------------------------------------------------------------- configuration

def enabled():
    """On only when the host sets INDEXNOW_ENABLED=1 and the site address is a public https address."""
    if os.environ.get("INDEXNOW_ENABLED", "0") != "1":
        return False
    site = current_app.config.get("SITE_URL", "")
    parts = urlsplit(site)
    return parts.scheme == "https" and bool(parts.hostname) and not _is_local_host(parts.hostname)


def key():
    """The IndexNow key: INDEXNOW_KEY when set and valid, else a stable value derived from SECRET_KEY."""
    given = os.environ.get("INDEXNOW_KEY", "").strip()
    if _KEY_RE.match(given):
        return given
    secret = (current_app.config.get("SECRET_KEY") or "").encode("utf-8")
    return hmac.new(secret, b"scholar-career-indexnow-v1", hashlib.sha256).hexdigest()[:32]


def key_url():
    return f"{current_app.config['SITE_URL']}/{key()}.txt"


# ---------------------------------------------------------------- what is public, and what changed

def listing_public(row):
    """True when the sitemap lists this listing's page (the same rule as seo.build_entries)."""
    if row["status"] != "published":
        return False
    closed = bool(row["deadline_utc"]) and row["deadline_utc"] < iso_utc()
    if closed and not row["recurring"]:
        return False
    unchecked_import = row["source_type"] == "import" and row["verification_status"] == "awaiting"
    if unchecked_import:
        from .public import index_unchecked_imports
        return index_unchecked_imports()
    return True


def _path(row):
    from .utils import listing_path
    return listing_path(row["kind"], row["job_category"] if "job_category" in row.keys() else "", row["slug"])


def fingerprint(updated_at, public):
    """What "the same state" means: the last edit time, and whether the page is public."""
    return hashlib.sha1(f"{updated_at}|{int(bool(public))}".encode("utf-8")).hexdigest()


def after_listing_saved(opp_id):
    """Called when a listing was saved: queue its address when the page is public, or was public and just stopped."""
    if not enabled():
        return
    row = query("SELECT kind, slug, job_category, status, deadline_utc, recurring, source_type, verification_status, updated_at FROM opportunities WHERE id = ?",
                (opp_id,), one=True)
    if not row:
        return
    path = _path(row)
    public = listing_public(row)
    sent = query("SELECT fingerprint FROM indexnow_sent WHERE url = ?", (path,), one=True)
    if public or sent:                       # a page that was never sent and is not public is nobody's business
        queue(path, "listing")


def after_removed(path):
    """Called when a listing or guide was deleted or taken offline: the engines are asked to look again."""
    if enabled() and query("SELECT 1 FROM indexnow_sent WHERE url = ?", (path,), one=True):
        queue(path, "removed")


def after_guide_saved(slug):
    if enabled():
        row = query("SELECT status FROM guides WHERE slug = ?", (slug,), one=True)
        if row and (row["status"] == "published" or query("SELECT 1 FROM indexnow_sent WHERE url = ?", (f"/guides/{slug}",), one=True)):
            queue(f"/guides/{slug}", "guide")


def _state_of(path):
    """(fingerprint, public) of a path as it is now, or ("gone", False) when it no longer exists."""
    m = re.match(r"^/(scholarships|jobs)/([^/]+)$", path)
    if m:
        row = query("SELECT kind, slug, job_category, status, deadline_utc, recurring, source_type, verification_status, updated_at FROM opportunities WHERE slug = ?",
                    (m.group(2),), one=True)
        if not row:
            return "gone", False
        public = listing_public(row)
        return fingerprint(row["updated_at"], public), public
    m = re.match(r"^/guides/([^/]+)$", path)
    if m:
        row = query("SELECT status, updated_at FROM guides WHERE slug = ?", (m.group(1),), one=True)
        if not row:
            return "gone", False
        return fingerprint(row["updated_at"], row["status"] == "published"), row["status"] == "published"
    return "", False


def pending_urls(limit=5000):
    """Public pages whose state differs from what was last sent, plus sent pages that are no longer public. For
    `flask indexnow-submit`: a catch-up for changes that were queued but not sent (for example a restart)."""
    paths = [_path(r) for r in query(
        "SELECT kind, slug, job_category FROM opportunities WHERE status = 'published'")] + [f"/guides/{r['slug']}" for r in query("SELECT slug FROM guides WHERE status = 'published'")]
    paths += [r["url"] for r in query("SELECT url FROM indexnow_sent")]
    out = []
    for p in dict.fromkeys(paths):
        fp, public = _state_of(p)
        sent = query("SELECT fingerprint FROM indexnow_sent WHERE url = ?", (p,), one=True)
        if (public and (not sent or sent["fingerprint"] != fp)) or (not public and sent and sent["fingerprint"] != fp):
            out.append(p)
        if len(out) >= limit:
            break
    return out


# ---------------------------------------------------------------- collecting and sending

def queue(path, reason=""):
    """Collect an address; the batch goes out BATCH_SECONDS after the first one (at once when testing)."""
    global _timer
    app = current_app._get_current_object()
    with _lock:
        _pending[path] = reason
        if app.config.get("INDEXNOW_SYNC"):
            _timer = None
            run_now = True
        else:
            run_now = False
            if _timer is None:
                _timer = threading.Timer(BATCH_SECONDS, _flush_in_thread, args=(app,))
                _timer.daemon = True
                _timer.start()
    if run_now:
        flush(app)


def _flush_in_thread(app):
    global _timer
    with _lock:
        _timer = None
    try:
        flush(app)
    except Exception:
        log.exception("IndexNow: the batch could not be sent")


def flush(app):
    with _lock:
        paths = list(_pending)
        _pending.clear()
    if not paths:
        return {"sent": 0}
    with app.app_context():
        return submit(paths)


def _post(payload):
    """POST one batch; returns the HTTP status (0 on a network error). Replaced in tests."""
    request = urllib.request.Request(ENDPOINT, data=json.dumps(payload).encode("utf-8"), method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "ScholarCareer-IndexNow/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=10) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def _sent_last_hour():
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 3600))
    return query("SELECT COUNT(*) n FROM indexnow_sent WHERE sent_at >= ?", (since,), one=True)["n"]


def submit(paths, force=False):
    """Send addresses (needs an app context). Returns {"sent": n, "skipped": n, "status": code}.
    Skips an address already sent in its current state unless `force`, and any that is not public and was never sent."""
    result = {"sent": 0, "skipped": 0, "status": None}
    if not enabled():
        return result
    site = current_app.config["SITE_URL"]
    todo, states = [], {}
    for p in dict.fromkeys(paths):
        fp, public = _state_of(p)
        if fp == "":                                         # not a kind of page IndexNow is used for
            result["skipped"] += 1
            continue
        sent = query("SELECT fingerprint FROM indexnow_sent WHERE url = ?", (p,), one=True)
        if not force and sent and sent["fingerprint"] == fp:
            result["skipped"] += 1
            continue
        if not public and not sent:
            result["skipped"] += 1
            continue
        todo.append(p)
        states[p] = fp
    budget = MAX_PER_HOUR - _sent_last_hour()
    if len(todo) > max(budget, 0):
        log.warning("IndexNow: %s addresses are waiting; only %s can be sent this hour. Run flask indexnow-submit later for the rest.",
                    len(todo), max(budget, 0))
        todo = todo[:max(budget, 0)]
    for i in range(0, len(todo), MAX_PER_REQUEST):
        batch = todo[i:i + MAX_PER_REQUEST]
        payload = {"host": urlsplit(site).hostname, "key": key(), "keyLocation": key_url(), "urlList": [site + p for p in batch]}
        status = 0
        for attempt in range(len(RETRIES) + 1):
            status = _post(payload)
            if status in (200, 202):
                break
            if status in (400, 403, 422) or attempt == len(RETRIES):
                break
            time.sleep(RETRIES[attempt]) if not current_app.config.get("INDEXNOW_SYNC") else None
        result["status"] = status
        if status in (200, 202):
            now = iso_utc()
            for p in batch:
                execute("INSERT INTO indexnow_sent (url, fingerprint, sent_at, http_status) VALUES (?, ?, ?, ?) "
                        "ON CONFLICT(url) DO UPDATE SET fingerprint = excluded.fingerprint, sent_at = excluded.sent_at, http_status = excluded.http_status",
                        (p, states[p], now, status))
            result["sent"] += len(batch)
        else:
            log.error("IndexNow: %s addresses were not accepted (HTTP %s). They stay pending; flask indexnow-submit sends them later.", len(batch), status or "no answer")
    return result


def status():
    """What the admin and the CLI show: whether it is on, the key address, and the latest sends."""
    return {"enabled": enabled(), "env_on": os.environ.get("INDEXNOW_ENABLED", "0") == "1", "key_url": key_url(),
            "recent": query("SELECT url, sent_at, http_status FROM indexnow_sent ORDER BY sent_at DESC LIMIT 20"),
            "total": query("SELECT COUNT(*) n FROM indexnow_sent", one=True)["n"], "per_hour_cap": MAX_PER_HOUR}
