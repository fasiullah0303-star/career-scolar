"""Preference score, 0 to 100. It never affects eligibility (see engine.py) and is not a probability.

A factor counts only when it applies: the student stated a preference AND the scholarship record states the fact needed to
compare it. A factor that does not apply is dropped, never scored as zero or as a free half point. The weights of the factors
that do apply are rescaled to add up to exactly 100, so the per-factor points always sum to the score."""
import re

from .. import taxonomy as T
from . import grading
from .config import FACTOR_LABELS, MIN_FACTORS_FOR_HIGH_LABEL, NOT_SCORED_LABEL, PREFERENCE_BANDS, WEIGHTS

_TOKEN = re.compile(r"[a-z]{4,}")
_ALL_SUBJECTS = ("any subject", "all subject", "all fields", "any field", "all disciplines")
_FUNDING_TEXT = {"stipend": ("stipend", "living allowance", "monthly allowance"), "accommodation": ("accommodation", "housing"),
                 "travel": ("travel", "airfare", "flight")}
_DEGREE_CODES = {"school": {"grade9", "matric"}, "intermediate": {"inter1", "inter2"}, "undergrad": {"undergrad", "bs"},
                 "masters": {"masters", "ms", "mphil"}, "phd": {"phd"}, "postdoc": {"postdoc"}}


def _tokens(text):
    return set(_TOKEN.findall((text or "").lower()))


def factor_country(opp, profile):
    want = set(profile.get("countries") or [])
    if not want or not opp.get("country_code"):
        return None
    have = {opp.get("country_code")} | set(T.split_multi(opp.get("other_countries")))
    return (1.0, "The study country is one you chose.") if want & have else (0.0, "The study country is not one you chose.")


def factor_education(opp, profile):
    levels, want = set(T.split_multi(opp.get("education_levels"))), profile.get("desired_degree")
    if not levels or not want:
        return None
    return (1.0, "It covers the degree level you want.") if levels & _DEGREE_CODES.get(want, set()) else (0.0, "It covers other degree levels.")


def factor_academic(opp, profile):
    """Only when the student gave a grade and the record states a minimum on the same grading system."""
    minimum = grading.parse_minimum(opp.get("min_marks"))
    if minimum is None or profile.get("grade") is None:
        return None
    res = grading.compare(profile.get("grading_scale"), profile.get("grade"), minimum)
    if res == "pass":
        return 1.0, "Your result meets the stated minimum."
    if res == "fail":
        return 0.0, "Your result is below the stated minimum."
    return None


# Subjects that are close enough to count as the same field. Anything not in a group must share a word with the listing.
RELATED = [
    {"computer science", "computing", "software", "informatics", "artificial intelligence", "machine learning", "data science", "ai", "data", "cybersecurity", "information technology", "robotics"},
    {"engineering", "mechanical", "electrical", "civil", "mechatronics", "aerospace", "energy", "technology"},
    {"business", "management", "economics", "finance", "marketing", "accounting", "entrepreneurship"},
    {"medicine", "health", "public health", "nursing", "biomedical", "pharmacy", "life sciences", "biology"},
    {"environment", "sustainability", "climate", "water", "agriculture", "earth sciences", "geography"},
    {"social sciences", "politics", "international relations", "sociology", "law", "development", "humanities", "education"},
    {"mathematics", "statistics", "physics", "chemistry", "natural sciences", "science"},
]


def subject_scope(opp):
    """("all" | "list" | "unknown", text): what the record says about the subjects it accepts."""
    field = (opp.get("field_of_study") or "").strip()
    if not field:
        return "unknown", ""
    if any(w in field.lower() for w in _ALL_SUBJECTS):
        return "all", field
    return "list", field


def _related(wanted_text, field_text):
    """True when a wanted subject names, or sits in the same group as, a subject the listing accepts."""
    w, f = wanted_text.lower(), field_text.lower()
    if w in f or _tokens(w) & _tokens(f):
        return True
    def has(text, g):
        return re.search(r"(?<![a-z])" + re.escape(g) + r"(?![a-z])", text) is not None
    for group in RELATED:
        if any(has(w, g) for g in group) and any(has(f, g) for g in group):
            return True
    return False


def factor_field(opp, profile):
    """Subjects and research interests are one preference about the field, so they are compared once, not twice."""
    wanted = list(profile.get("subjects") or []) + list(profile.get("research_interests") or [])
    scope, field = subject_scope(opp)
    if not wanted or scope == "unknown":
        return None
    if scope == "all":
        return 1.0, "It is open to all subjects."
    return (1.0, "Your subject matches or is closely related to the subjects it accepts.") if any(_related(w, field) for w in wanted) \
        else (0.0, "Your subject is not among the subjects it accepts.")


def factor_university(opp, profile):
    """Only when the student named preferred universities. A match is a bonus; a different university is a small miss."""
    prefs = [u for u in (profile.get("universities") or []) if len(u) > 2]
    hay = " ".join(str(opp.get(k) or "") for k in ("organization", "title", "organization_info")).lower()
    if not prefs or not hay.strip():
        return None
    return (1.0, "It is offered at or with one of your preferred universities.") if any(u.lower() in hay for u in prefs) \
        else (0.0, "It is not offered at your preferred universities.")


def factor_funding(opp, profile):
    prefs = profile.get("funding") or []
    types = set(T.split_multi(opp.get("funding_types")))
    text = " ".join(str(opp.get(k) or "") for k in ("funding_coverage", "summary", "overview")).lower()
    if not prefs or not (types or text.strip()):
        return None
    hit = 0
    for p in prefs:
        if p == "fully_funded" and "fully_funded" in types:
            hit += 1
        elif p == "tuition" and types & {"fully_funded", "tuition_waiver"}:
            hit += 1
        elif p == "partial" and "partially_funded" in types:
            hit += 1
        elif p in _FUNDING_TEXT and any(w in text for w in _FUNDING_TEXT[p]):
            hit += 1
    return hit / len(prefs), "It matches %d of your %d funding wishes." % (hit, len(prefs))


def factor_language(opp, profile):
    """Only when the record states the requirement. Having no test yet is a real answer (it scores 0), not missing data."""
    req = opp.get("language_req") or "unknown"
    if req == "unknown":
        return None
    if req in ("none", "ielts_not_required"):
        return 1.0, "No language test is needed."
    status = {t: profile.get(f"{t}_status") or "none" for t in ("ielts", "toefl")}
    need = {"ielts_required": "ielts", "toefl_required": "toefl"}.get(req)
    own = [status[need]] if need else list(status.values()) + (["have"] if profile.get("english_medium") else [])
    if "have" in own:
        return 1.0, "You hold an accepted language qualification."
    if "planned" in own:
        return 0.5, "You plan to take the required language test."
    return 0.0, "You still need the required language test."


FACTORS = {"country": factor_country, "education": factor_education, "academic": factor_academic,
           "field": factor_field, "funding": factor_funding, "language": factor_language, "university": factor_university}


def hard_excluded(opp, profile):
    """Why this listing must not be shown at all for this profile ("" when it may be shown). Hard filters run before any score:
    a student who asked only for fully funded awards never sees a listing whose record says it is not fully funded. A listing that
    does not state its funding stays visible (it is marked as unknown, not removed)."""
    funding = profile.get("funding") or []
    types = set(T.split_multi(opp.get("funding_types")))
    if "fully_funded" in funding and not profile.get("include_partial") and types and "fully_funded" not in types:
        return "Not fully funded"
    want = set(profile.get("countries") or [])
    if want and opp.get("country_code") and not (want & ({opp.get("country_code")} | set(T.split_multi(opp.get("other_countries"))))):
        return "Not in a country you chose"
    return ""


UNKNOWN_CAP, UNKNOWN_CAP_AFTER = 80, 2


def _wanted(name, profile):
    """Did the student state a preference for this factor? (Used to tell "listing does not say" from "nothing to compare".)"""
    return bool({"country": profile.get("countries"), "education": profile.get("desired_degree"), "academic": profile.get("grade") is not None or None,
                 "field": (profile.get("subjects") or []) + (profile.get("research_interests") or []), "funding": profile.get("funding"),
                 "language": profile.get("ielts_status") or profile.get("toefl_status") or profile.get("english_medium"),
                 "university": profile.get("universities")}.get(name))


def label_for(score, basis):
    """The band label for a score. One applicable factor is too little evidence for Excellent or Good."""
    if score is None:
        return NOT_SCORED_LABEL
    for floor, name in PREFERENCE_BANDS:
        if score >= floor:
            if basis < MIN_FACTORS_FOR_HIGH_LABEL and floor >= 70:
                return PREFERENCE_BANDS[2][1]
            return name
    return PREFERENCE_BANDS[-1][1]


def _rescale(parts, total):
    """Whole-number points per factor that add up exactly to the rounded score (largest remainder)."""
    raw = [100 * p / total for p in parts]
    pts = [int(x) for x in raw]
    target = round(sum(raw))
    for i in sorted(range(len(raw)), key=lambda i: raw[i] - pts[i], reverse=True)[: max(0, target - sum(pts))]:
        pts[i] += 1
    return pts, target


def preference(opp, profile, weights=None):
    """Returns {"score": 0-100 or None, "label", "basis", "breakdown": [...], "explanation"}.
    score is None when no factor applies. Each breakdown row: factor, label, weight (share of the 100, after rescaling),
    fit (0 to 1), points (what it adds to the score), text."""
    weights = {k: float(v) for k, v in (weights or WEIGHTS).items() if float(v) > 0}
    rows = []
    for name, fn in FACTORS.items():
        if name not in weights:
            continue
        res = fn(opp, profile)
        if res is not None:
            rows.append((name, weights[name], max(0.0, min(1.0, res[0])), res[1]))
    if not rows:
        return {"score": None, "label": NOT_SCORED_LABEL, "basis": 0, "breakdown": [],
                "explanation": "None of your preferences can be compared with what this listing states, so no score is shown."}
    total = sum(w for _, w, _, _ in rows)
    earned = sum(w * f for _, w, f, _ in rows)
    score = max(0, min(100, round(100 * earned / total)))
    shares = [round(100 * w / total, 1) for _, w, _, _ in rows]
    breakdown = [{"factor": n, "label": FACTOR_LABELS.get(n, n), "weight": shares[i], "fit": round(f, 2), "points": round(shares[i] * f, 1), "text": t}
                 for i, (n, w, f, t) in enumerate(rows)]
    for b in breakdown:
        b["status"] = "match" if b["fit"] >= 0.99 else ("partial" if b["fit"] > 0 else "mismatch")
    scored_names = {b["factor"] for b in breakdown}
    unknown = [{"factor": n, "label": FACTOR_LABELS.get(n, n), "status": "unknown", "text": "The listing does not state this, so it is not counted."}
               for n in FACTORS if n in weights and n not in scored_names and _wanted(n, profile)]
    capped = len(unknown) > UNKNOWN_CAP_AFTER and score > UNKNOWN_CAP
    if capped:
        score = UNKNOWN_CAP
    names = ", ".join(b["label"].lower() for b in breakdown)
    return {"score": score, "label": label_for(score, len(rows)), "basis": len(rows), "breakdown": breakdown, "unknown": unknown, "capped": capped,
            "explanation": ("Capped at %d%% because the listing does not state more than %d of the things you asked about. " % (UNKNOWN_CAP, UNKNOWN_CAP_AFTER) if capped else "") + "Scored on %d applicable factor%s (%s). Factors the listing does not state, or that you left blank, are not counted." % (len(rows), "" if len(rows) == 1 else "s", names)}
