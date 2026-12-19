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


def run():
    """All checks as {name: [problems]}."""
    return {"deadline-time": deadline_time_gaps(), "funding-label": funding_contradictions()}
