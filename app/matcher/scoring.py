"""Preference score, 0 to 100. Never affects eligibility: see engine.py."""
import re

from .. import taxonomy as T
from .config import WEIGHTS

_TOKEN = re.compile(r"[a-z]{4,}")
_FUNDING_TEXT = {"stipend": ("stipend", "living allowance", "monthly allowance"), "accommodation": ("accommodation", "housing"),
                 "travel": ("travel", "airfare", "flight")}


def _tokens(text):
    return set(_TOKEN.findall((text or "").lower()))


def _frac(hits, total):
    return hits / total if total else 0.0


def factor_country(opp, profile):
    want = set(profile.get("countries") or [])
    if not want:
        return None
    have = {opp.get("country_code")} | set(T.split_multi(opp.get("other_countries")))
    return (1.0, "Study country matches your preference.") if want & have else (0.0, "The scholarship is in a country you did not choose.")


def factor_subject(opp, profile):
    subs = profile.get("subjects") or []
    if not subs:
        return None
    field = (opp.get("field_of_study") or "")
    if not field.strip():
        return 0.5, "No subject is stated, so the scholarship may suit many subjects."
    mine = set().union(*[_tokens(s) for s in subs])
    theirs = _tokens(field)
    if any(w in field.lower() for w in ("any subject", "all subject", "all fields", "any field")):
        return 1.0, "Open to all subjects."
    return (1.0, "Subject matches your preference.") if mine & theirs else (0.0, "Subject differs from your preference.")


def factor_funding(opp, profile):
    prefs = profile.get("funding") or []
    if not prefs:
        return None
    types = set(T.split_multi(opp.get("funding_types")))
    text = " ".join(str(opp.get(k) or "") for k in ("funding_coverage", "summary", "overview")).lower()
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
    frac = _frac(hit, len(prefs))
    return frac, ("Funding matches %d of your %d wishes." % (hit, len(prefs)))


def factor_degree(opp, profile):
    return None if not profile.get("desired_degree") else (1.0, "Degree level matches.")


def factor_language(opp, profile):
    have = profile.get("ielts_status") == "have" or profile.get("toefl_status") == "have" or profile.get("english_medium")
    req = opp.get("language_req") or "unknown"
    if req in ("none", "ielts_not_required"):
        return 1.0, "No language test is needed."
    if req == "unknown":
        return 0.5, "Language requirement is not stated."
    return (1.0, "You already hold an English-language qualification.") if have else (0.3, "You still need a language test.")


def factor_research(opp, profile):
    interests = profile.get("research_interests") or []
    if not interests:
        return None
    mine = set().union(*[_tokens(s) for s in interests])
    theirs = _tokens(" ".join(str(opp.get(k) or "") for k in ("field_of_study", "summary", "overview", "title")))
    return (1.0, "Research interests overlap with the scholarship.") if mine & theirs else (0.0, "No overlap with your research interests.")


FACTORS = {"country": factor_country, "subject": factor_subject, "funding": factor_funding, "degree": factor_degree,
           "language": factor_language, "research": factor_research}


def preference(opp, profile, weights=None):
    """(score 0-100, [reason, ...]). Factors the profile leaves blank are dropped and the others rescaled."""
    weights = weights or WEIGHTS
    earned = total = 0.0
    reasons = []
    for name, fn in FACTORS.items():
        res = fn(opp, profile)
        if res is None:
            continue
        frac, why = res
        total += weights[name]
        earned += weights[name] * frac
        reasons.append((name, round(frac, 2), why))
    return (round(100 * earned / total) if total else 0), reasons
