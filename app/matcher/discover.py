"""The student-facing layer of the Scholarship Matcher ("Discover").

The engine (engine.py, rules.py) stays the single source of truth: it decides pass / fail / unknown for every requirement and it
never guesses. This module only decides what a student SHOULD SEE, and it turns the engine's five internal statuses into three
quiet outcomes:

    show               the scholarship fits what the student asked for
    show with a note   it fits, and ONE thing is worth checking before applying (a note is written only when it can change the decision)
    hide               a stated requirement is not met, the deadline has passed, or the record is not trustworthy enough to show

A student never sees a status, a score, a percentage or a "verified / unverified" label here. The quality gate below keeps records
that have not been checked against the official source out of the list instead of labelling them.

Nothing here invents a requirement: every note is built from the stored record or from the engine's own check text."""
from .. import taxonomy as T
from .. import verification as V
from . import config as K
from . import engine, scoring
from .validators import DEGREE_OPTIONS

PAGE_SIZE = 12
MAX_PAGE_SIZE = 24
STALE_RANK_DAYS = 180    # a record last checked longer ago than this is shown after the fresher ones
STALE_HIDE_DAYS = 365    # ... and is not shown at all after this long
SOON_DAYS = 14
DEGREE_LABEL = dict(DEGREE_OPTIONS)
_CORE_UNKNOWN_TIER = {K.ELIGIBLE: 0, K.LIKELY: 0, K.NEEDS_VERIFICATION: 1, K.INSUFFICIENT: 2}


def _age(opp):
    return V.age_days(opp.get("last_verified_at"))


def visible(opp, result):
    """The quality gate and the hide rule. False means the student does not see this scholarship in Discover."""
    if result["category"] == K.NOT_ELIGIBLE:                      # a stated requirement is not met, or the deadline has passed
        return False
    if opp["verification_status"] not in ("verified", "partially_verified"):   # never checked against the official source
        return False
    age = _age(opp)
    if age is None or age > STALE_HIDE_DAYS:                       # no check date, or a very old one
        return False
    return True


def funding_label(result):
    """One short benefit label for the card: the strongest funding type the record states."""
    codes = result["funding_codes"]
    for code, label in (("fully_funded", "Fully funded"), ("partially_funded", "Partial funding"), ("tuition_waiver", "Tuition waiver")):
        if code in codes:
            return label
    return result["funding"][0] if result["funding"] else ""


def deadline_text(opp, result):
    if opp.get("rolling"):
        return "Rolling applications"
    if result["deadline_human"]:
        left = result["days_left"]
        if left is not None and 0 <= left <= 60:
            return "%s \u00b7 %s day%s left" % (result["deadline_human"], left, "" if left == 1 else "s")
        return result["deadline_human"]
    return "See the official site"


def _check(result, cid):
    for c in result["checks"]:
        if c["id"] == cid:
            return c
    return {"result": K.UNKNOWN, "detail": ""}


def note_for(opp, result, profile):
    """At most ONE short note, and only when it can change what the student does. Written from the stored record and the engine's own
    check text. Order of importance: who may apply, language test, details not yet published."""
    if _check(result, "nationality")["result"] == K.UNKNOWN:
        if opp.get("international_eligible") == "yes":
            return "Open to international applicants. Check on the official site that applicants from your country can apply."
        return "The official site decides which nationalities can apply. Check it before you start."
    lang = _check(result, "language")
    req = opp.get("language_req") or "unknown"
    if lang["result"] == K.UNKNOWN and req not in ("unknown", "none", "ielts_not_required") and lang["detail"]:
        return lang["detail"]
    if opp["verification_status"] == "partially_verified":
        return "Some details are not published yet. Confirm them on the official site."
    return ""


def why_line(result, profile):
    """'Fits: Master's \u00b7 United Kingdom \u00b7 Computer Science', built only from preferences the student gave and the record states."""
    fits = {b["factor"]: b["fit"] for b in result["breakdown"]}
    parts = []
    degree = DEGREE_LABEL.get(profile.get("desired_degree") or "")
    if degree and fits.get("education", 0) >= 0.99:
        parts.append(degree.split(" (")[0])
    if fits.get("country", 0) >= 0.99 and result["country"]:
        parts.append(result["country"])
    if fits.get("field", 0) >= 0.8 and profile.get("subjects"):
        parts.append(profile["subjects"][0])
    return "Fits: " + " \u00b7 ".join(parts) if parts else ""


def blocker(result):
    """For the detail page only: the first stated requirement that is not met, in the engine's own words."""
    for c in result["checks"]:
        if c["result"] == K.FAIL:
            return c["detail"]
    return ""


def _flag(code):
    from ..public import flag_url
    return flag_url(code) if code else ""


def _short(text, n=140):
    text = " ".join((text or "").split())
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(",;:\u00b7 ") + "\u2026"


def match_block(result, has_profile):
    """The real preference match for one card, straight from scoring.py: the percentage, the factors behind it, and what could not be
    compared. `percent` is None when no factor applies (nothing is invented) or when the student has no profile yet. It is a preference
    fit, never eligibility, and the note says so."""
    if not has_profile or result["score"] is None:
        return {"percent": None, "label": "", "factors": 0, "breakdown": [], "not_counted": [], "note": K.SCORE_NOTE}
    counted = {b["factor"] for b in result["breakdown"]}
    return {"percent": result["score"], "label": result["score_label"], "factors": result["score_basis"],
            "breakdown": [{"factor": b["factor"], "label": b["label"], "fit": b["fit"], "text": b["text"]} for b in result["breakdown"]],
            "not_counted": [lab for key, lab in K.FACTOR_LABELS.items() if key not in counted], "note": K.SCORE_NOTE}


def requirements(result):
    """Eligibility, kept apart from the preference match: what the listing and the student's answers CONFIRM, and what is still unknown.
    A requirement that is not met never reaches a card (the scholarship is hidden), so there is no 'failed' list here."""
    confirmed = [{"label": c["label"], "text": c["detail"]} for c in result["checks"] if c["result"] == K.PASS]
    missing = [{"label": c["label"], "text": c["detail"]} for c in result["checks"] if c["result"] == K.UNKNOWN]
    return confirmed, missing


def card(opp, result, profile, has_profile=True):
    confirmed, missing = requirements(result)
    return {"id": result["id"], "title": result["title"], "organization": result["organization"], "country": result["country"],
            "country_code": result["country_code"], "flag": _flag(result["country_code"]),
            "funding": funding_label(result), "funding_codes": result["funding_codes"], "levels": result["levels"][:3],
            "coverage": _short(opp.get("funding_coverage")),
            "deadline": deadline_text(opp, result), "deadline_date": result["deadline"], "days_left": result["days_left"],
            "soon": result["days_left"] is not None and 0 <= result["days_left"] <= SOON_DAYS, "closed": result["state"] == "closed",
            "note": note_for(opp, result, profile), "why": why_line(result, profile),
            "match": match_block(result, has_profile), "confirmed": confirmed, "missing": missing,
            "url": "/scholarship-matcher/discover/%d" % result["id"], "official_url": result["official_url"]}


def _rank(opp, result):
    stale = 1 if (_age(opp) or 0) > STALE_RANK_DAYS else 0
    return (_CORE_UNKNOWN_TIER.get(result["category"], 2), stale, -(result["score"] if result["score"] is not None else -1),
            result["deadline"] or "9999-12-31", result["id"])


def _score(result):
    return -(result["score"] if result["score"] is not None else -1)


SORTS = {
    "best": _rank,
    "match": lambda o, r: (_score(r), r["deadline"] or "9999-12-31", r["id"]),
    "deadline": lambda o, r: (r["deadline"] or "9999-12-31", _score(r), r["id"]),
    "funded": lambda o, r: (0 if "fully_funded" in r["funding_codes"] else 1, _score(r), r["id"]),
}


def discover(profile, filters=None, page=1, per_page=PAGE_SIZE, sort="best"):
    """{"results": [card...], "total", "page", "has_more", "countries"}: only scholarships the student should see, best first.
    `total` counts what is visible, never what was hidden."""
    f = engine.clean_filters(filters)
    f["category"] = ""
    f["min_score"] = 0
    shown = []
    for opp in engine.load_scholarships():
        result = engine.evaluate(opp, profile)
        if visible(opp, result) and not (profile and scoring.hard_excluded(opp, profile)):
            shown.append((opp, result))
    countries = sorted({(r["country_code"], r["country"]) for _o, r in shown if r["country_code"] and r["country"]}, key=lambda x: x[1])
    rows = [(o, r) for o, r in shown if engine._passes(r, f)]
    rows.sort(key=lambda x: SORTS.get(sort, _rank)(*x))
    per_page = max(1, min(MAX_PAGE_SIZE, per_page))
    pages = max(1, -(-len(rows) // per_page))
    page = max(1, min(page, pages))
    chunk = rows[(page - 1) * per_page: page * per_page]
    soon = sum(1 for _o, r in shown if r["days_left"] is not None and 0 <= r["days_left"] <= 30)
    full = sum(1 for _o, r in shown if "fully_funded" in r["funding_codes"])
    return {"results": [card(o, r, profile) for o, r in chunk], "total": len(rows), "page": page, "has_more": page < pages,
            "countries": [{"code": c, "name": n} for c, n in countries],
            "summary": {"visible": len(shown), "closing_soon": soon, "fully_funded": full}}


def cards_for(ids, profile):
    """Cards for specific scholarships (saved, recently viewed, compare), in the order asked. Unlike discover() this does not hide
    anything: a saved scholarship the student can no longer match is still shown, with `closed` set when its deadline has passed.
    Without a profile there is no match percentage."""
    has = bool(profile)
    by_id = {}
    for opp in engine.load_scholarships(list(ids)):
        by_id[opp["id"]] = (opp, engine.evaluate(opp, profile))
    return [dict(card(o, r, profile, has), blocker=blocker(r) if has else "") for i in ids if i in by_id for o, r in [by_id[i]]]


def similar(opp_id, profile, limit=4):
    """Scholarships like this one, from stored record facts only: same country, shared degree level, shared funding type, overlapping
    subject words. No AI, no guessing. Open and visible to this student only."""
    base = next(iter(engine.load_scholarships([opp_id])), None)
    if base is None:
        return []
    b_levels, b_fund = set(T.split_multi(base["education_levels"])), set(T.split_multi(base["funding_types"]))
    b_words = {w for w in (base["field_of_study"] or "").lower().replace(",", " ").split() if len(w) > 3}
    scored = []
    for opp in engine.load_scholarships():
        if opp["id"] == opp_id:
            continue
        result = engine.evaluate(opp, profile)
        if not visible(opp, result) or result["state"] == "closed" or (profile and scoring.hard_excluded(opp, profile)):
            continue
        pts = (2 if base["country_code"] and opp["country_code"] == base["country_code"] else 0) \
            + len(b_levels & set(T.split_multi(opp["education_levels"]))) + len(b_fund & set(T.split_multi(opp["funding_types"]))) \
            + (1 if b_words & {w for w in (opp["field_of_study"] or "").lower().replace(",", " ").split() if len(w) > 3} else 0)
        if pts >= 3:
            scored.append((-pts, _rank(opp, result), opp, result))
    scored.sort(key=lambda x: (x[0], x[1]))
    return [card(o, r, profile, bool(profile)) for _p, _k, o, r in scored[:limit]]


def compare(ids, profile):
    """Side-by-side facts for 2 to 3 scholarships. Empty values stay empty: the page prints 'Not published'."""
    out = []
    for c in cards_for(ids[:3], profile):
        opp = next(iter(engine.load_scholarships([c["id"]])))
        out.append(dict(c, facts=engine.facts(opp)))
    return out


def about(opp_id, profile):
    """What the detail page needs for one scholarship and this student: the note, the why-line, the real match and, when a stated
    requirement is not met, the plain reason. Works even for a scholarship Discover would not list (a saved or shared link)."""
    for opp in engine.load_scholarships([opp_id]):
        result = engine.evaluate(opp, profile)
        confirmed, missing = requirements(result)
        return {"note": note_for(opp, result, profile), "why": why_line(result, profile), "blocker": blocker(result),
                "listed": visible(opp, result), "match": match_block(result, bool(profile)), "confirmed": confirmed, "missing": missing,
                "eligibility": eligibility_block(result) if profile else None}
    return None


def eligibility_block(result):
    """The eligibility check for the detail page: the engine's own status, the reason, and every individual check with its plain detail.
    Nothing is added or softened here; `Eligible` only ever appears when the engine says so from verified information."""
    return {"status": result["status"], "category": result["category_label"], "label": result["status_label"], "reason": result["status_reason"],
            "confirmed": result["confidence"]["confirmed"], "total": result["confidence"]["total"],
            "checks": [{"label": c["label"], "result": c["result"], "detail": c["detail"]} for c in result["checks"]]}


NEW_DAYS = 14
DEADLINE_DAYS = 30


def _added(opp):
    """The day a scholarship was listed: its published date, else the day it was added to the site."""
    return (opp.get("published_date") or (opp.get("created_at") or "")[:10] or "")


def status(profile, saved_ids, today=None):
    """The live numbers behind the Dynamic Island, all computed from stored data:
      new_matches  visible matches for this profile that were listed in the last NEW_DAYS days (None without a profile)
      deadlines    the student's SAVED scholarships whose deadline is within DEADLINE_DAYS days
      saved        how many saved scholarships still exist, and which of them have closed
    Nothing is estimated, and a missing profile gives None (the page shows an invitation, not a number)."""
    from datetime import timedelta
    from ..utils import utcnow
    today = today or utcnow().strftime("%Y-%m-%d")
    since = (utcnow() - timedelta(days=NEW_DAYS)).strftime("%Y-%m-%d") if today == utcnow().strftime("%Y-%m-%d") else today
    saved_ids = list(dict.fromkeys(saved_ids))[:50]
    has = bool(profile)
    new, deadlines, closed, found = [], [], [], 0
    wanted = set(saved_ids)
    for opp in engine.load_scholarships():
        result = engine.evaluate(opp, profile)
        if opp["id"] in wanted:
            found += 1
            if result["state"] == "closed":
                closed.append({"id": opp["id"], "title": result["title"], "url": "/scholarship-matcher/discover/%d" % opp["id"]})
            elif result["days_left"] is not None and 0 <= result["days_left"] <= DEADLINE_DAYS:
                deadlines.append({"id": opp["id"], "title": result["title"], "days_left": result["days_left"], "deadline": result["deadline_human"],
                                  "url": "/scholarship-matcher/discover/%d" % opp["id"]})
        if has and visible(opp, result) and result["state"] != "closed" and _added(opp) >= since:
            new.append((_rank(opp, result), {"id": opp["id"], "title": result["title"], "country": result["country"],
                                              "percent": result["score"], "url": "/scholarship-matcher/discover/%d" % opp["id"]}))
    new.sort(key=lambda x: x[0])
    deadlines.sort(key=lambda d: (d["days_left"], d["id"]))
    return {"has_profile": has, "days": NEW_DAYS,
            "new_matches": {"count": len(new), "items": [x[1] for x in new[:3]]} if has else None,
            "deadlines": {"count": len(deadlines), "items": deadlines[:5], "window": DEADLINE_DAYS},
            "saved": {"total": found, "closed": closed[:5], "closed_count": len(closed)}}


def quick_profile(stored, quick):
    """Profile for the quick search bar. The student's saved profile (if any) is kept; the bar's answers are laid over it. When the
    highest qualification is not known it is set to the usual prerequisite of the wanted degree (rules.PREREQ). That assumption is
    private to the matcher: it lets the qualification check pass, it never makes a scholarship fail or appear eligible, and it is
    never displayed or stated as the student's fact."""
    base = dict(stored) if isinstance(stored, dict) else {}
    for k in ("nationality", "desired_degree"):
        if quick.get(k):
            base[k] = quick[k]
    if quick.get("country"):
        base["countries"] = [quick["country"]]
    if quick.get("subject"):
        base["subjects"] = [quick["subject"]]
    if not base.get("completed"):
        from . import rules
        base["completed"] = rules.PREREQ.get(base.get("desired_degree") or "", "")
    return base
