"""Runs every rule on every open-or-closed published scholarship and returns ranked, explained results."""
from .. import opportunities as O
from .. import taxonomy as T
from ..db import query
from . import config as K
from . import rules, scoring


def evaluate(opp, profile):
    """One scholarship against one profile. `opp` is an enriched record (see opportunities.enrich)."""
    checks = []
    for cid, label, fn in rules.CHECKS:
        result, detail = fn(opp, profile)
        checks.append({"id": cid, "label": label, "result": result, "detail": detail})
    by = {c["id"]: c["result"] for c in checks}

    if any(c["result"] == K.FAIL for c in checks):
        status = K.NOT_ELIGIBLE
    else:
        core_unknown = [i for i in K.CORE_CHECKS if by[i] == K.UNKNOWN]
        if len(core_unknown) >= 2:
            status = K.INSUFFICIENT
        elif core_unknown or opp["verification_status"] != "verified":
            # An unchecked or partly checked listing can never be called eligible.
            status = K.NEEDS_VERIFICATION
        else:
            status = K.ELIGIBLE

    score, reasons = scoring.preference(opp, profile)
    if status == K.NOT_ELIGIBLE:
        category = K.NOT_ELIGIBLE
    elif status == K.ELIGIBLE:
        category = K.STRONG if score >= K.STRONG_MIN_SCORE else K.POSSIBLE
    else:
        category = K.NEEDS_VERIFICATION

    return {
        "id": opp["id"], "slug": opp["slug"], "title": opp["title"], "organization": opp["organization"],
        "country": opp["country_name"], "country_code": opp["country_code"] or "", "flag": opp["country_flag"],
        "levels": opp["levels"], "level_codes": T.split_multi(opp["education_levels"]),
        "funding": opp["funding"], "funding_codes": T.split_multi(opp["funding_types"]),
        "subject": (opp["field_of_study"] or "").strip(),
        "deadline": opp["deadline_date"] or "", "deadline_human": opp["deadline_human"] or "", "days_left": opp["days_left"],
        "state": opp["state"], "state_label": opp["state_label"],
        "official_url": opp["application_url"] or opp["official_source_url"] or "", "source_url": opp["official_source_url"] or "",
        "verified": (opp["last_verified_at"] or "")[:10], "verification": opp["verification_status"],
        "path": opp["path"],
        "score": score, "reasons": [{"factor": f, "fit": fit, "text": t} for f, fit, t in reasons],
        "status": status, "status_label": K.STATUS_LABELS[status], "category": category, "category_label": K.CATEGORY_LABELS[category],
        "checks": checks,
    }


def load_scholarships(ids=None):
    sql = "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published'"
    args = ()
    if ids:
        sql += " AND id IN (%s)" % ",".join("?" * len(ids))
        args = tuple(ids)
    return [O.enrich(r, light=True) for r in query(sql, args)]


_ORDER = {K.STRONG: 0, K.POSSIBLE: 1, K.NEEDS_VERIFICATION: 2, K.NOT_ELIGIBLE: 3}


def facts(opp):
    """Extra record text for the comparison page. Empty values stay empty: the page prints "Not specified"."""
    return {"organization": opp["organization"], "coverage": (opp["funding_coverage"] or "").strip(),
            "qualification": (opp["min_qualification"] or "").strip(), "marks": (opp["min_marks"] or "").strip(),
            "language": opp["language_label"], "language_details": (opp["language_details"] or "").strip(),
            "international": T.label(T.INTL_ELIGIBLE, opp["international_eligible"])}


def match(profile, ids=None, with_facts=False):
    """All scholarships evaluated and ranked: category first, then preference score, then nearest deadline."""
    opps = load_scholarships(ids)
    results = []
    for o in opps:
        r = evaluate(o, profile)
        if with_facts:
            r["facts"] = facts(o)
        results.append(r)
    results.sort(key=lambda r: (_ORDER[r["category"]], -r["score"], r["deadline"] or "9999-12-31"))
    return results


def summary(results):
    out = {k: 0 for k in _ORDER}
    for r in results:
        out[r["category"]] += 1
    out["total"] = len(results)
    return out
