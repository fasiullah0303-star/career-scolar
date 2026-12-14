"""Runs every rule on every published scholarship and returns ranked, explained results.

Two separate things are produced and they never mix:
  * eligibility (status): decided only by the rules in rules.py from the scholarship record and the profile;
  * preference (score): how well the scholarship fits what the student asked for (scoring.py).
A preference score can never change a status."""
from .. import opportunities as O
from .. import taxonomy as T
from ..db import query
from . import config as K
from . import review as R
from . import rules, scoring


def _status(by, opp):
    """(status, reason). `by` maps check id to pass/fail/unknown."""
    if any(v == K.FAIL for v in by.values()):
        return K.NOT_ELIGIBLE, "A stated requirement is not met."
    core_unknown = [i for i in K.CORE_CHECKS if by[i] == K.UNKNOWN]
    if len(core_unknown) >= 2:
        return K.INSUFFICIENT, "Several key requirements are not stated in our records."
    if core_unknown:
        return K.NEEDS_VERIFICATION, "One key requirement is not stated in our records."
    if opp["verification_status"] != "verified":
        # A record that has not been checked against the official source can never be called a match.
        return K.NEEDS_VERIFICATION, "This listing has not been fully checked against the official source."
    review_done = (opp.get("review") or {}).get("completion") == "complete"
    if review_done and all(by[i] == K.PASS for i in K.DETAIL_CHECKS):
        return K.ELIGIBLE, "All requirements in our complete, verified record are met."
    return K.LIKELY, "The main requirements are met; some details are still unconfirmed."


def evaluate(opp, profile):
    """One scholarship against one profile. `opp` is an enriched record (see opportunities.enrich), with an optional "review"."""
    checks = []
    for cid, label, fn in rules.CHECKS:
        result, detail = fn(opp, profile)
        checks.append({"id": cid, "label": label, "result": result, "detail": detail})
    by = {c["id"]: c["result"] for c in checks}
    status, why = _status(by, opp)
    pref = scoring.preference(opp, profile)
    counts = {k: sum(1 for c in checks if c["result"] == k) for k in (K.PASS, K.UNKNOWN, K.FAIL)}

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
        # preference (never eligibility)
        "score": pref["score"], "score_label": pref["label"], "score_basis": pref["basis"], "score_explanation": pref["explanation"],
        "breakdown": pref["breakdown"],
        # eligibility
        "status": status, "status_label": K.STATUS_LABELS[status], "status_reason": why,
        "category": status, "category_label": K.CATEGORY_LABELS[status],
        "confidence": {"confirmed": counts[K.PASS], "unknown": counts[K.UNKNOWN], "failed": counts[K.FAIL], "total": len(checks)},
        "checks": checks,
    }


def load_scholarships(ids=None):
    sql = "SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published'"
    args = ()
    if ids:
        sql += " AND id IN (%s)" % ",".join("?" * len(ids))
        args = tuple(ids)
    reviews = R.load(ids)
    out = []
    for row in query(sql, args):
        o = O.enrich(row, light=True)
        o["review"] = reviews.get(o["id"]) or R.default()
        out.append(o)
    return out


def facts(opp):
    """Extra record text for the comparison page. Empty values stay empty: the page prints "Not specified"."""
    return {"organization": opp["organization"], "coverage": (opp["funding_coverage"] or "").strip(),
            "qualification": (opp["min_qualification"] or "").strip(), "marks": (opp["min_marks"] or "").strip(),
            "language": opp["language_label"], "language_details": (opp["language_details"] or "").strip(),
            "international": T.label(T.INTL_ELIGIBLE, opp["international_eligible"])}


_TIER = {s: i for i, s in enumerate(K.STATUS_ORDER)}


def _best_key(r):
    # eligibility tier first, then preference score (unscored last), then nearest deadline, then id (so paging is stable)
    return (_TIER[r["category"]], -(r["score"] if r["score"] is not None else -1), r["deadline"] or "9999-12-31", r["id"])


SORTS = {
    "best": _best_key,
    "score": lambda r: (-(r["score"] if r["score"] is not None else -1), r["id"]),
    "deadline": lambda r: (r["deadline"] or "9999-12-31", r["id"]),
    "verified": lambda r: (tuple(-ord(c) for c in (r["verified"] or "")), r["id"]),
    "funded": lambda r: (0 if "fully_funded" in r["funding_codes"] else 1, -(r["score"] if r["score"] is not None else -1), r["id"]),
}


def match(profile, ids=None, with_facts=False):
    """All scholarships evaluated and ranked (the default order)."""
    results = []
    for o in load_scholarships(ids):
        r = evaluate(o, profile)
        if with_facts:
            r["facts"] = facts(o)
        results.append(r)
    results.sort(key=_best_key)
    return results


def summary(results):
    out = {k: 0 for k in K.STATUS_ORDER}
    for r in results:
        out[r["category"]] += 1
    out["total"] = len(results)
    return out


def _passes(r, f):
    cat = f.get("category") or ""
    if cat == "" and r["category"] == K.NOT_ELIGIBLE:
        return False
    if cat and cat != "all" and r["category"] != cat:
        return False
    if f.get("country") and r["country_code"] != f["country"]:
        return False
    if f.get("degree") and not set(str(f["degree"]).split(",")) & set(r["level_codes"]):
        return False
    if f.get("subject") and str(f["subject"]).lower() not in r["subject"].lower():
        return False
    if f.get("funding") and f["funding"] not in r["funding_codes"]:
        return False
    dl = f.get("deadline")
    if dl == "none" and r["deadline"]:
        return False
    if dl in ("30", "90") and (r["days_left"] is None or r["days_left"] > int(dl)):
        return False
    if f.get("min_score") and (r["score"] is None or r["score"] < f["min_score"]):
        return False
    return True


def clean_filters(raw):
    """Whitelisted, typed filters from the request. Unknown keys are dropped."""
    raw = raw if isinstance(raw, dict) else {}
    f = {}
    for k in ("country", "degree", "subject", "funding", "deadline", "category"):
        v = raw.get(k)
        f[k] = str(v)[:80] if isinstance(v, (str, int)) and not isinstance(v, bool) else ""
    if f["deadline"] not in ("", "30", "90", "none"):
        f["deadline"] = ""
    if f["category"] not in ("", "all") + K.STATUS_ORDER:
        f["category"] = ""
    try:
        f["min_score"] = max(0, min(100, int(raw.get("min_score") or 0)))
    except (TypeError, ValueError):
        f["min_score"] = 0
    return f


MAX_PER_PAGE = 50


def page_of(profile, filters=None, sort="best", page=1, per_page=20):
    """One page of ranked results plus counts for the whole (unfiltered) set. Sorting is total (ends in the id), so a
    result never appears on two pages and never goes missing between pages while the data is unchanged."""
    allr = match(profile)
    f = clean_filters(filters)
    rows = [r for r in allr if _passes(r, f)]
    rows.sort(key=SORTS.get(sort, _best_key))
    per_page = max(1, min(MAX_PER_PAGE, per_page))
    pages = max(1, -(-len(rows) // per_page))
    page = max(1, min(page, pages))
    chunk = rows[(page - 1) * per_page: page * per_page]
    countries = sorted({(r["country_code"], r["country"]) for r in allr if r["country_code"] and r["country"]}, key=lambda x: x[1])
    return {"results": chunk, "total": len(rows), "page": page, "per_page": per_page, "pages": pages, "has_more": page < pages,
            "summary": summary(allr), "countries": [{"code": c, "name": n} for c, n in countries]}
