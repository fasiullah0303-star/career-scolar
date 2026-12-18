"""Validation of everything a user can send. Only whitelisted, typed values come out; every error is a plain-language sentence."""
import re
from datetime import date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .. import countries as C
from ..utils import deadline_to_utc, parse_date
from . import config as K

_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_URL = re.compile(r"^https?://[^\s<>\"'\\]+$", re.I)
_TIME = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def text(v, n):
    """A single trimmed line of text without control characters."""
    return _CTRL.sub("", str(v if v is not None else "")).replace("\r", " ").replace("\n", " ").strip()[:n]


def long_text(v, n):
    """Multi-line text (notes). Control characters other than newline are removed."""
    return _CTRL.sub("", str(v if v is not None else "")).replace("\r\n", "\n").strip()[:n]


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def date_str(v):
    """(value, ok): an empty value is fine and becomes None."""
    v = text(v, 10)
    if not v:
        return None, True
    d = parse_date(v)
    return (d.isoformat(), True) if d and 2000 <= d.year <= 2100 else (None, False)


def tz_ok(tz):
    if not tz:
        return True
    try:
        ZoneInfo(tz)
        return True
    except (ZoneInfoNotFoundError, ValueError, OSError):
        return False


def clean_opportunity(raw, partial=False):
    """(fields, errors). With partial=True only the keys present in `raw` are validated and returned (for PATCH)."""
    raw = raw if isinstance(raw, dict) else {}
    out, err = {}, {}

    def has(k):
        return (k in raw) or not partial

    if has("title"):
        t = text(raw.get("title"), K.MAX_TITLE)
        if not t:
            err["title"] = "Give the opportunity a title."
        out["title"] = t
    if has("organization"):
        out["organization"] = text(raw.get("organization"), K.MAX_TITLE)
    if has("category"):
        c = str(raw.get("category") or "scholarship")
        if c not in K.CATEGORY_KEYS:
            err["category"] = "Choose a category."
        out["category"] = c if c in K.CATEGORY_KEYS else "scholarship"
    if has("country_code"):
        cc = str(raw.get("country_code") or "").upper()
        if cc and not C.valid(cc):
            err["country_code"] = "Choose a country from the list."
            cc = ""
        out["country_code"] = cc
    if has("application_url"):
        u = text(raw.get("application_url"), 600)
        if u and not _URL.match(u):
            err["application_url"] = "Enter a full web address starting with https://"
            u = ""
        out["application_url"] = u
    if has("notes"):
        out["notes"] = long_text(raw.get("notes"), K.MAX_NOTES)
    if "description" in raw:
        out["description"] = long_text(raw.get("description"), 4000)
    if "requirements_text" in raw:
        out["requirements_text"] = long_text(raw.get("requirements_text"), 8000)
    if "source_url" in raw:
        u = text(raw.get("source_url"), 600)
        if u and not _URL.match(u):
            err["source_url"] = "Enter a full web address starting with https://"
            u = ""
        out["source_url"] = u
    if has("deadline_date") or has("deadline_time") or has("deadline_tz"):
        d, ok = date_str(raw.get("deadline_date"))
        if not ok:
            err["deadline_date"] = "Enter the deadline as a valid date."
        t = text(raw.get("deadline_time"), 5)
        if t and not _TIME.match(t):
            err["deadline_time"] = "Enter the time as HH:MM (24-hour)."
            t = ""
        tz = text(raw.get("deadline_tz"), 60)
        if not tz_ok(tz):
            err["deadline_tz"] = "Unknown time zone."
            tz = ""
        out.update(deadline_date=d, deadline_time=t if d else "", deadline_tz=tz if d and t else "")
        out["deadline_utc"] = deadline_to_utc(d, out["deadline_time"], out["deadline_tz"]) if d else None
    if "status" in raw:
        s = str(raw.get("status") or "")
        if s not in K.STATUS_KEYS:
            err["status"] = "Choose a valid status."
        else:
            out["status"] = s
    return out, err


def clean_task(raw, partial=False):
    raw = raw if isinstance(raw, dict) else {}
    out, err = {}, {}
    if "title" in raw or not partial:
        t = text(raw.get("title"), 160)
        if not t:
            err["title"] = "Give the task a title."
        out["title"] = t
    if "notes" in raw:
        out["notes"] = long_text(raw.get("notes"), 1000)
    if "due_date" in raw:
        d, ok = date_str(raw.get("due_date"))
        if not ok:
            err["due_date"] = "Enter a valid due date."
        out["due_date"] = d
    return out, err


def clean_reminder(raw, partial=False):
    raw = raw if isinstance(raw, dict) else {}
    out, err = {}, {}
    if "title" in raw or not partial:
        t = text(raw.get("title"), 160)
        if not t:
            err["title"] = "Give the reminder a title."
        out["title"] = t
    if "kind" in raw or not partial:
        k = str(raw.get("kind") or "custom")
        if k not in K.REMINDER_KEYS:
            err["kind"] = "Choose a reminder type."
        out["kind"] = k if k in K.REMINDER_KEYS else "custom"
    if "remind_at" in raw or not partial:
        d, ok = date_str(raw.get("remind_at"))
        if not ok or not d:
            err["remind_at"] = "Choose the date to be reminded."
        out["remind_at"] = d
    if "priority" in raw or not partial:
        p = str(raw.get("priority") or "normal")
        if p not in K.PRIORITIES:
            err["priority"] = "Choose a priority."
        out["priority"] = p if p in K.PRIORITIES else "normal"
    if "notes" in raw:
        out["notes"] = long_text(raw.get("notes"), 1000)
    if "opportunity_id" in raw:
        o = raw.get("opportunity_id")
        if o is not None and not is_int(o):
            err["opportunity_id"] = "Choose a valid opportunity."
        out["opportunity_id"] = o
    return out, err


def clean_document_meta(raw, partial=False):
    raw = raw if isinstance(raw, dict) else {}
    out, err = {}, {}
    if "title" in raw or not partial:
        t = text(raw.get("title"), 120)
        if not t:
            err["title"] = "Give the document a name."
        out["title"] = t
    if "category" in raw or not partial:
        c = str(raw.get("category") or "")
        if c not in K.DOC_CATEGORY_KEYS:
            err["category"] = "Choose a document category."
        out["category"] = c
    if "description" in raw:
        out["description"] = text(raw.get("description"), 400)
    if "expiry_date" in raw:
        d, ok = date_str(raw.get("expiry_date"))
        if not ok:
            err["expiry_date"] = "Enter a valid expiry date."
        out["expiry_date"] = d
    return out, err


def today():
    return date.today().isoformat()
