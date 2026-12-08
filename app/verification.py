"""Verification of a listing against its official source: what the page says, and the history behind it.

Rules this module keeps:

* Nothing here ever claims a listing is verified. A listing is "verified" only because an admin recorded
  that they compared it with the official source (admin.opportunity_verify, or the listing form), and the date is
  the day they gave, never the day a layout or text was edited.
* Recording a verification does not change `updated_at`: the content did not change, so the page's "last updated"
  date, its sitemap `lastmod` and IndexNow are not touched.
* Every recording is also written to `verification_log`, so earlier checks are kept.
* An old check is not hidden: after REVERIFY_DAYS the page says the check is old and the listing joins the admin's
  re-verification queue. It is never switched back to "not checked" or marked active by itself.
"""

from datetime import datetime, timezone

from .db import execute, query
from .utils import iso_utc, parse_date

REVERIFY_DAYS = 45

# What the summary box and the admin show for each state. "closed" and "upcoming" describe the listing's life cycle
# (see opportunities.open_state); the others describe the check against the official source.
STATES = {
    "verified": "Verified on the official source",
    "needs_reverification": "Needs re-verification",
    "partial": "Partly verified: some details are not published yet",
    "unverified": "Not verified yet",
    "closed": "Closed",
}


def age_days(last_verified_at, today=None):
    """Whole days since a stored check date, or None when there is none (or it is not a date)."""
    day = (last_verified_at or "")[:10]
    if not parse_date(day):
        return None
    today = today or iso_utc()[:10]
    delta = datetime.strptime(today, "%Y-%m-%d") - datetime.strptime(day, "%Y-%m-%d")
    return max(delta.days, 0)


def describe(status, last_verified_at, life_state, today=None):
    """(code, label) for one listing. `life_state` is the listing's open_state ('open', 'closing', 'upcoming', 'closed' ...)."""
    if life_state == "closed":
        return "closed", STATES["closed"]
    if status == "awaiting":
        return "unverified", STATES["unverified"]
    if status == "partially_verified":
        return "partial", STATES["partial"]
    age = age_days(last_verified_at, today)
    if age is not None and age > REVERIFY_DAYS:
        return "needs_reverification", STATES["needs_reverification"]
    return "verified", STATES["verified"]


def history(opp_id, limit=30):
    return query("SELECT * FROM verification_log WHERE opportunity_id = ? ORDER BY checked_on DESC, id DESC LIMIT ?", (opp_id, limit))


def record(opp_id, checked_on, status, note="", source_url="", admin_email=""):
    """Write one verification event and make it the listing's current check. Returns an error text or None.

    `checked_on` is the day the official source was compared (YYYY-MM-DD, not in the future). `status` is
    'verified' or 'partially_verified'. `updated_at` is deliberately left alone."""
    if status not in ("verified", "partially_verified"):
        return "Choose whether the official source was fully or only partly confirmed."
    if not parse_date(checked_on):
        return "Enter the day you checked the official source (YYYY-MM-DD)."
    if checked_on > iso_utc()[:10]:
        return "The check date cannot be in the future."
    row = query("SELECT id FROM opportunities WHERE id = ?", (opp_id,), one=True)
    if not row:
        return "That listing no longer exists."
    execute("UPDATE opportunities SET verification_status = ?, last_verified_at = ? WHERE id = ?",
            (status, checked_on + "T00:00:00Z", opp_id))
    execute("INSERT INTO verification_log (opportunity_id, checked_on, status, note, source_url, admin_email, recorded_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (opp_id, checked_on, status, (note or "")[:500], (source_url or "")[:600], (admin_email or "")[:254], iso_utc()))
    return None


def log_form_change(opp_id, before, after, admin_email=""):
    """Called when the listing form saved a different verification status or date: keep the change in the history."""
    if (before.get("verification_status"), (before.get("last_verified_at") or "")[:10]) == \
            (after.get("verification_status"), (after.get("last_verified_at") or "")[:10]):
        return
    day = (after.get("last_verified_at") or "")[:10]
    if after.get("verification_status") == "awaiting" or not parse_date(day):
        return
    execute("INSERT INTO verification_log (opportunity_id, checked_on, status, note, source_url, admin_email, recorded_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (opp_id, day, after["verification_status"], "Set in the listing form.", after.get("official_source_url", "")[:600],
             (admin_email or "")[:254], iso_utc()))


def due(limit=100):
    """Published listings to re-check first: never checked, then the oldest check. Closed listings are left out."""
    now = iso_utc()
    cutoff = datetime.now(timezone.utc).timestamp() - REVERIFY_DAYS * 86400
    cutoff_day = datetime.fromtimestamp(cutoff, timezone.utc).strftime("%Y-%m-%d")
    return query(
        "SELECT * FROM opportunities WHERE status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?) "
        "AND (verification_status != 'verified' OR last_verified_at IS NULL OR substr(last_verified_at, 1, 10) < ?) "
        "ORDER BY (last_verified_at IS NULL) DESC, last_verified_at ASC, id ASC LIMIT ?", (now, cutoff_day, limit))
