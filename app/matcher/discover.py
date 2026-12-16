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
from . import engine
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


def card(opp, result, profile):
    return {"id": result["id"], "title": result["title"], "organization": result["organization"], "country": result["country"],
            "country_code": result["country_code"], "flag": _flag(result["country_code"]),
            "funding": funding_label(result), "levels": result["levels"][:3],
            "coverage": _short(opp.get("funding_coverage")),
            "deadline": deadline_text(opp, result), "days_left": result["days_left"],
            "soon": result["days_left"] is not None and 0 <= result["days_left"] <= SOON_DAYS,
            "note": note_for(opp, result, profile), "why": why_line(result, profile),
            "url": "/scholarship-matcher/discover/%d" % result["id"], "official_url": result["official_url"]}


def _rank(opp, result):
    stale = 1 if (_age(opp) or 0) > STALE_RANK_DAYS else 0
    return (_CORE_UNKNOWN_TIER.get(result["category"], 2), stale, -(result["score"] if result["score"] is not None else -1),
            result["deadline"] or "9999-12-31", result["id"])


def discover(profile, filters=None, page=1, per_page=PAGE_SIZE):
    """{"results": [card...], "total", "page", "has_more", "countries"}: only scholarships the student should see, best first.
    `total` counts what is visible, never what was hidden."""
    f = engine.clean_filters(filters)
    f["category"] = ""
    f["min_score"] = 0
    shown = []
    for opp in engine.load_scholarships():
        result = engine.evaluate(opp, profile)
        if visible(opp, result):
            shown.append((opp, result))
    countries = sorted({(r["country_code"], r["country"]) for _o, r in shown if r["country_code"] and r["country"]}, key=lambda x: x[1])
    rows = [(o, r) for o, r in shown if engine._passes(r, f)]
    rows.sort(key=lambda x: _rank(*x))
    per_page = max(1, min(MAX_PAGE_SIZE, per_page))
    pages = max(1, -(-len(rows) // per_page))
    page = max(1, min(page, pages))
    chunk = rows[(page - 1) * per_page: page * per_page]
    return {"results": [card(o, r, profile) for o, r in chunk], "total": len(rows), "page": page, "has_more": page < pages,
            "countries": [{"code": c, "name": n} for c, n in countries]}


def about(opp_id, profile):
    """What the detail page needs for one scholarship and this student: the note, the why-line and, when a stated requirement is
    not met, the plain reason. Works even for a scholarship Discover would not list (a saved or shared link)."""
    for opp in engine.load_scholarships([opp_id]):
        result = engine.evaluate(opp, profile)
        return {"note": note_for(opp, result, profile), "why": why_line(result, profile), "blocker": blocker(result),
                "listed": visible(opp, result)}
    return None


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
