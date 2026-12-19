"""Data checks that catch wrong or contradictory listing information before it reaches students.

Run with `flask --app app data-audit` (exit status 1 when a contradiction is found; `--report-only` always exits 0).
Nothing here changes data. It only reads and reports, so a person can review the list and decide.

Checks:
  deadline-time   the listing text states a clock time for the closing date (for example "23:59 CET") but the listing
                  stores no time, so the page would say the deadline ends at the close of that day anywhere on Earth.
  funding-label   the funding label (Fully funded, Tuition fee waiver, ...) disagrees with what the listing text says it covers.
"""
import re

from .db import query

# "23:59 CET", "23.59 UTC+2", "09:00 GMT +2", "12:00 CET", "midnight CET", "11:59 pm Pacific time"
_TIME = re.compile(
    r"\b(?:[01]?\d|2[0-3])[:.][0-5]\d\s*(?:am|pm)?\s*\(?(?:CET|CEST|WET|WEST|GMT|UTC|BST|EET|EEST|EST|EDT|PST|PDT|PT|AoE|Pacific|Eastern|[A-Z][a-z]+ time)\b"
    r"|\bmidnight\s+(?:on\s+)?(?:[A-Z]{2,4}\b|[A-Z][a-z]+ time)", re.I)
_CLOSING = re.compile(r"clos|deadline|due|submission|apply by|last day", re.I)
_TEXT_FIELDS = ("important_dates", "deadline_note", "application_procedure", "eligibility", "overview")


def deadline_time_gaps():
    """Open listings with a closing date and no stored time whose text gives a clock time on a line about closing or a deadline."""
    out = []
    rows = query("SELECT id, slug, title, deadline_date, " + ", ".join(_TEXT_FIELDS) +
                 " FROM opportunities WHERE deadline_date IS NOT NULL AND (deadline_time IS NULL OR deadline_time = '')")
    for r in rows:
        for field in _TEXT_FIELDS:
            hit = None
            for line in str(r[field] or "").splitlines():
                m = _TIME.search(line)
                if m and _CLOSING.search(line):
                    hit = line.strip(" -*")
                    break
            if hit:
                out.append({"id": r["id"], "slug": r["slug"], "title": r["title"], "deadline_date": r["deadline_date"],
                            "field": field, "line": hit[:200]})
                break
    return out


def funding_contradictions():
    from . import funding
    return funding.contradictions()


def _rows():
    return query("SELECT o.*, f.opportunity_id AS has_funding FROM opportunities o LEFT JOIN opportunity_funding f ON f.opportunity_id = o.id "
                 "WHERE o.status = 'published' ORDER BY o.id")


def _item(r, problem):
    return {"id": r["id"], "slug": r["slug"], "title": r["title"], "problem": problem}


def missing_items():
    """Facts a published listing should have and does not. These are gaps to fill, not contradictions: they never fail a run.

    official-url, last-checked, deadline (a date, or rolling, or a note saying why not), funding fields (scholarships),
    subject scope, eligible nationalities (scholarships), study country."""
    from .matcher.scoring import subject_scope
    out = {"official-url": [], "last-checked": [], "deadline": [], "funding-fields": [], "subject-scope": [], "eligible-nationalities": [], "study-country": []}
    for r in _rows():
        if not ((r["official_source_url"] or "").strip() or (r["application_url"] or "").strip()):
            out["official-url"].append(_item(r, "no official or application URL"))
        if not (r["last_verified_at"] or "").strip():
            out["last-checked"].append(_item(r, "no last-checked date"))
        if not r["deadline_date"] and not r["rolling"] and not (r["deadline_note"] or "").strip():
            out["deadline"].append(_item(r, "no deadline date, not rolling and no note about the deadline"))
        if r["kind"] == "scholarship" and not r["has_funding"]:
            out["funding-fields"].append(_item(r, "no structured funding fields"))
        if subject_scope(dict(r))[0] == "unknown":
            out["subject-scope"].append(_item(r, "no subject information"))
        if r["kind"] == "scholarship" and (r["international_eligible"] or "unknown") == "unknown" and not (r["eligible_countries"] or "").strip():
            out["eligible-nationalities"].append(_item(r, "nationalities not stated (international eligibility unknown and no country list)"))
        if not (r["country_code"] or "").strip() and not r["is_worldwide"] and not r["is_remote"]:
            out["study-country"].append(_item(r, "no study country"))
    return out


def deadline_contradictions():
    """A time without a zone, a stored UTC moment without a date, or a closing date before the opening date."""
    out = []
    for r in _rows():
        if (r["deadline_time"] or "").strip() and not (r["deadline_tz"] or "").strip():
            out.append(_item(r, f"deadline time {r['deadline_time']} has no time zone"))
        if r["deadline_utc"] and not r["deadline_date"]:
            out.append(_item(r, "a deadline moment is stored but the deadline date is empty"))
        if r["deadline_date"] and r["opens_date"] and r["deadline_date"] < r["opens_date"]:
            out.append(_item(r, f"closes {r['deadline_date']} before it opens {r['opens_date']}"))
    return out


def link_contradictions():
    """Official links that are not http(s) addresses, and last-checked dates in the future."""
    from .utils import iso_utc
    now, out = iso_utc(), []
    for r in _rows():
        for f in ("official_source_url", "application_url"):
            u = (r[f] or "").strip()
            if u and not re.match(r"^https?://[^\s/]+\.[^\s/]+", u):
                out.append(_item(r, f"{f} is not a web address: {u[:60]}"))
        if (r["last_verified_at"] or "") > now:
            out.append(_item(r, f"last-checked date {r['last_verified_at']} is in the future"))
    return out


def run():
    """Contradictions, as {name: [problems]}. A run with any of these fails."""
    return {"deadline-time": deadline_time_gaps(), "funding-label": funding_contradictions(),
            "deadline-fields": deadline_contradictions(), "links-and-dates": link_contradictions()}
