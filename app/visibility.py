"""What this server can truthfully say about AI visibility: who fetched pages and who arrived from an assistant.

Counted, per day, and stored without any personal data (no address, no cookie, no user-agent text):

* "crawler": a request from a known AI search or training crawler (named in robots.txt), by crawler name and path;
* "crawler_error": the same, when the answer was not a success (so a path a crawler keeps missing shows up);
* "referral": a page view that arrived from an AI assistant, by assistant name and landing path.

What it cannot say, and the report says so: whether an assistant mentioned the site (most answers carry no click),
visits where the assistant removed the referrer, or crawlers that do not name themselves. The user-agent text is
set by the sender, so a crawler count is "claims to be", not proof. Nothing here is an estimate of AI citations.
"""

from urllib.parse import urlsplit

from .db import execute, query
from .utils import iso_utc

ASSISTANTS = {
    "chatgpt.com": "chatgpt", "chat.openai.com": "chatgpt", "perplexity.ai": "perplexity", "www.perplexity.ai": "perplexity",
    "gemini.google.com": "gemini", "copilot.microsoft.com": "copilot", "claude.ai": "claude",
}
MAX_NEW_ROWS_PER_DAY = 2000   # a flood of made-up paths cannot grow the table without bound
KEEP_DAYS = 180


def assistant_for(referrer, utm_source=""):
    """'chatgpt', 'perplexity', 'gemini', 'copilot' or 'claude' when a visit came from that assistant, else ''."""
    try:
        host = (urlsplit(referrer or "").hostname or "").lower()
    except ValueError:
        host = ""
    return ASSISTANTS.get(host) or ASSISTANTS.get((utm_source or "").strip().lower(), "")


def record(kind, source, path):
    """Add one to today's count for (kind, source, path). Needs an app context. Never raises into a page view."""
    day = iso_utc()[:10]
    path = (path or "")[:200]
    cur = get = None
    from .db import get_db
    db = get_db()
    cur = db.execute("UPDATE ai_visits SET hits = hits + 1 WHERE day = ? AND kind = ? AND source = ? AND path = ?", (day, kind, source, path))
    if cur.rowcount == 0:
        today_rows = db.execute("SELECT COUNT(*) FROM ai_visits WHERE day = ?", (day,)).fetchone()[0]
        if today_rows == 0:
            db.execute("DELETE FROM ai_visits WHERE day < date(?, ?)", (day, f"-{KEEP_DAYS} days"))
        if today_rows < MAX_NEW_ROWS_PER_DAY:
            db.execute("INSERT INTO ai_visits (day, kind, source, path, hits) VALUES (?, ?, ?, ?, 1)", (day, kind, source, path))
    db.commit()


def report(days=30):
    """The numbers of the last `days` days, straight from the counters."""
    since = query("SELECT date(?, ?) AS d", (iso_utc()[:10], f"-{int(days)} days"), one=True)["d"]
    crawlers = query(
        "SELECT source, SUM(CASE WHEN kind = 'crawler' THEN hits ELSE 0 END) AS visits, "
        "SUM(CASE WHEN kind = 'crawler_error' THEN hits ELSE 0 END) AS errors, MAX(day) AS last_day "
        "FROM ai_visits WHERE kind IN ('crawler', 'crawler_error') AND day >= ? GROUP BY source ORDER BY visits DESC", (since,))
    referrals = query("SELECT source, SUM(hits) AS views FROM ai_visits WHERE kind = 'referral' AND day >= ? GROUP BY source ORDER BY views DESC", (since,))
    landing = query("SELECT path, source, SUM(hits) AS views FROM ai_visits WHERE kind = 'referral' AND day >= ? "
                    "GROUP BY path, source ORDER BY views DESC, path LIMIT 25", (since,))
    missed = query("SELECT source, path, SUM(hits) AS hits FROM ai_visits WHERE kind = 'crawler_error' AND day >= ? "
                   "GROUP BY source, path ORDER BY hits DESC LIMIT 15", (since,))
    daily = query("SELECT day, kind, SUM(hits) AS hits FROM ai_visits WHERE day >= ? GROUP BY day, kind ORDER BY day", (since,))
    top_viewed = query("SELECT title, kind, slug, view_count FROM opportunities WHERE status = 'published' ORDER BY view_count DESC LIMIT 10")
    return {"since": since, "days": int(days), "crawlers": crawlers, "referrals": referrals, "landing": landing, "missed": missed,
            "daily": daily, "top_viewed": top_viewed}
