"""Optional import of a published Scholar Career listing as the user's own opportunity.

A one-way copy: after import the Manager record is the user's own and never changes when the public listing changes. Nothing is invented:
a requirement is created only from something the listing actually states (a minimum grade it names, an eligible-country list, a language
test, a subject, free-text conditions copied as written). Required documents come from keywords in the listing's own "required documents"
text. The Smart Scholarship Matcher is not involved: this reads the shared opportunities table only."""
import re

from .. import countries as C
from .. import taxonomy as T
from ..db import get_db as real_db
from .dbx import get_db
from ..matcher import grading
from ..matcher import review as R
from ..opportunities import PLACEHOLDER_DOCUMENTS
from ..utils import deadline_to_utc
from . import config as K
from . import eligibility as E
from . import service as S

_DOC_PATTERNS = (
    ("cv", re.compile(r"\b(cv|curriculum vitae|resume|résumé)\b", re.I)),
    ("sop", re.compile(r"statement of purpose|\bsop\b|motivation(?:al)? letter|personal statement|study plan|research proposal", re.I)),
    ("transcript", re.compile(r"transcript|mark ?sheet|academic records?", re.I)),
    ("degree", re.compile(r"diploma|degree certificate|certificates? of (?:degree|graduation)|graduation certificate", re.I)),
    ("recommendation", re.compile(r"recommendation|reference letter|letters? of reference|referee|reference", re.I)),
    ("passport", re.compile(r"passport", re.I)),
    ("language_certificate", re.compile(r"ielts|toefl|language (?:certificate|proficiency|test)|english (?:proficiency|test|certificate)", re.I)),
)
_ANY_SUBJECT = re.compile(r"any subject|all subjects?|all fields|any field|all disciplines", re.I)


def _clip(text, n):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " ..."


def requirements_from(row, review=None):
    """[(kind, label, value)] built only from what the listing states."""
    out = []
    marks = (row["min_marks"] or "").strip()
    if marks:
        minimum = grading.parse_minimum(marks)
        if minimum:
            out.append(("min_grade", f"Minimum grade: {_clip(marks, 120)}", {"scale": minimum[0], "min": minimum[1]}))
        else:
            out.append(("other", f"Minimum grade (as listed): {_clip(marks, 200)}", {}))
    elig = [c for c in T.split_multi(row["eligible_countries"]) if C.valid(c)]
    if elig and "ALL" not in T.split_multi(row["eligible_countries"]):
        value, _e = E.clean_value("nationality", {"mode": "allow", "countries": elig[:E.MAX_LIST]})
        if value:
            out.append(("nationality", E.default_label("nationality", value), value))
    elif row["international_eligible"] == "no" and row["country_code"]:
        value = {"mode": "allow", "countries": [row["country_code"]]}
        out.append(("nationality", "Open to nationals of the host country only (the listing says international applicants are not eligible)", value))
    lang = {"ielts_required": "ielts", "toefl_required": "toefl", "other_english": "english"}.get(row["language_req"])
    if lang:
        detail = _clip(row["language_details"], 80)
        out.append(("language", E.default_label("language", {"test": lang, "min": None, "detail": detail}), {"test": lang, "min": None, "detail": detail}))
    field = (row["field_of_study"] or "").strip()
    if field and not _ANY_SUBJECT.search(field):
        out.append(("subject", f"Subject: {_clip(field, 120)}", {"subjects": [_clip(field, 60)]}))
    if (row["min_qualification"] or "").strip():
        out.append(("other", f"Qualification (as listed): {_clip(row['min_qualification'], 300)}", {}))
    review = review or {}
    if review.get("age_policy") == "limited" and (review.get("age_min") is not None or review.get("age_max") is not None):
        value = {"min": review.get("age_min"), "max": review.get("age_max")}
        out.append(("age", E.default_label("age", value), value))
    if (row["eligibility"] or "").strip():
        out.append(("other", f"Other eligibility conditions (as listed): {_clip(row['eligibility'], 400)}", {}))
    return out


def documents_from(row):
    """[(category, label)] for each kind of document the listing's text mentions. Empty when the text is a placeholder."""
    text = (row["required_documents"] or "").strip()
    if not text or text in PLACEHOLDER_DOCUMENTS:
        return []
    return [(cat, K.DOC_LABEL[cat]) for cat, rx in _DOC_PATTERNS if rx.search(text)]


def import_listing(user_id, listing_id):
    """(opportunity_id, created, error). Only published listings can be imported; the same listing is never imported twice for one user."""
    if not isinstance(listing_id, int) or isinstance(listing_id, bool):
        return None, False, "Choose a valid listing."
    row = real_db().execute("SELECT * FROM opportunities WHERE id = ? AND status = 'published'", (listing_id,)).fetchone()   # public data: always the site database
    if not row:
        return None, False, "That listing could not be found."
    db = get_db()                                                                                                           # the user's own rows
    from . import local
    local.allow_source(db, listing_id)
    existing = db.execute("SELECT id FROM mgr_opportunities WHERE user_id = ? AND source_opportunity_id = ?", (user_id, listing_id)).fetchone()
    if existing:
        return existing["id"], False, ""
    if row["kind"] == "scholarship":
        category = "scholarship"
    else:
        category = "research_internship" if row["job_category"] == "internship" else "university_job"
    url = row["application_url"] or row["official_source_url"] or ""
    fields = {"category": category, "title": row["title"][:160], "organization": (row["organization"] or "")[:160], "country_code": row["country_code"] or "",
              "application_url": url if re.match(r"^https?://", url or "") else "", "deadline_date": row["deadline_date"], "deadline_time": row["deadline_time"] or "",
              "deadline_tz": row["deadline_tz"] or "", "deadline_utc": deadline_to_utc(row["deadline_date"], row["deadline_time"] or "", row["deadline_tz"] or "") if row["deadline_date"] else None,
              "notes": "Imported from the Scholar Career listing. Check every detail on the official website before you rely on it.", "status": "not_started",
              "description": (row["summary"] or "").strip()[:1500],
              "source_url": row["official_source_url"] if re.match(r"^https?://", row["official_source_url"] or "") else "",
              "requirements_text": (row["eligibility"] or "").strip()[:4000]}
    oid = S.create_opportunity(user_id, fields, source_id=listing_id)
    if oid is None:
        return None, False, f"You can keep up to {S.MAX_OPPORTUNITIES} opportunities."
    reviews = R.load([listing_id]) if row["kind"] == "scholarship" else {}
    for kind, label, value in requirements_from(row, reviews.get(listing_id)):
        S.add_requirement(user_id, oid, kind, label, value, source="imported")
    for cat, label in documents_from(row):
        S.add_required_doc(user_id, oid, cat, label)
    # Imported requirements are a copy of what the listing states; the user decides when the list is complete.
    return oid, True, ""


def missing_fields(opp):
    """What the student still needs to fill in, from the stored record (never guessed). `opp` is workspace.opp_public()."""
    out = []
    if not opp.get("deadline_date"):
        out.append("deadline")
    if not opp.get("application_url"):
        out.append("application link")
    if not opp.get("country_code"):
        out.append("country")
    return out
