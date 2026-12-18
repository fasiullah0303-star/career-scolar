"""Eligibility assessment: the requirements a user entered (or imported) against the user's own profile.

Nothing is invented. The only requirements assessed are the rows the user entered or that were copied from a public listing; the engine never adds one.
Each requirement gets one of three results:
  pass     GREEN   the profile (or the user's own confirmation) shows the requirement is met
  fail     RED     the profile shows a stated requirement is not met
  unknown  YELLOW  the profile lacks the information, the comparison is not safe, or the requirement is free text

METHOD (documented in docs/scholar-manager-eligibility.md, version METHOD_VERSION)
  verified = number of requirements that are GREEN, total = number of requirements. The page shows "verified of total": there is no
  percentage chance and no weighting. A YELLOW requirement is never counted as met.
  Overall result:
    not_eligible  at least one requirement is RED
    confirmed     every requirement is GREEN from profile data, none rests on the user's own say-so, and the user marked the list as complete
    estimated     no RED, at least one GREEN, and the result is not "confirmed" (some YELLOW, a self-confirmed item, or an incomplete list)
    unknown       nothing could be checked yet
  Never a promise of acceptance: the provider decides (config.DISCLAIMER)."""
import hashlib
import json

from ..matcher import grading
from ..matcher.rules import AGE_BOUNDS, LADDER
from .. import countries as C

METHOD_VERSION = "1"
PASS, FAIL, UNKNOWN = "pass", "fail", "unknown"

# The student sees exactly three words for one requirement. Missing information is "Needs Confirmation", never "Does Not Meet"; unknown is never "Meets".
RESULT_LABEL = {PASS: "Meets Requirement", FAIL: "Does Not Meet", UNKNOWN: "Needs Confirmation"}
BASIS_LABEL = {"profile": "Confirmed from your profile", "self_confirmed": "Confirmed by you (not checked by Scholar Manager)"}
OVERALL_LABEL = {"not_eligible": "Does not meet requirements", "confirmed": "Meets all requirements", "estimated": "Needs confirmation", "unknown": "Add requirements to check"}
OVERALL_EXPLAIN = {
    "not_eligible": "At least one requirement is not met according to your profile.",
    "confirmed": "Every requirement is met according to your profile, and you marked the requirement list as complete.",
    "estimated": "Nothing is clearly unmet, but some requirements still need your confirmation, or the list is not marked complete. Treat this as an estimate.",
    "unknown": "No requirement could be checked yet. Add the requirements from the official page.",
}
EDU_LEVELS = (("school", "School (Matric / Grade 9-10)"), ("intermediate", "Intermediate (Grade 11-12 / A-levels)"), ("bachelors", "Bachelor's degree"),
              ("masters", "Master's degree"), ("phd", "PhD"))
EDU_LABEL = dict(EDU_LEVELS)
LANG_TESTS = (("ielts", "IELTS"), ("toefl", "TOEFL"), ("english", "Any accepted English test"), ("other", "Other language"))
LANG_LABEL = dict(LANG_TESTS)
MAX_LIST = 12


# ---------------------------------------------------------------- reading a requirement from user input

def _num(v, lo, hi):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if lo <= f <= hi else None


def _opt_int(v, lo, hi):
    if v in (None, ""):
        return None, True
    try:
        i = int(v)
    except (TypeError, ValueError):
        return None, False
    return (i, True) if lo <= i <= hi else (None, False)


def clean_value(kind, raw):
    """(value, error). `raw` is what the form or API sent for this kind of requirement; only whitelisted keys survive."""
    raw = raw if isinstance(raw, dict) else {}
    if kind == "education_level":
        v = str(raw.get("min") or "")
        return ({"min": v}, "") if v in EDU_LABEL else ({}, "Choose the minimum completed qualification.")
    if kind == "min_grade":
        scale, mn = str(raw.get("scale") or ""), _num(raw.get("min"), 0, 100)
        if scale not in grading.SCALES or mn is None or not grading.valid_grade(scale, mn):
            return {}, "Choose a grading system and a minimum that fits it."
        return {"scale": scale, "min": mn}, ""
    if kind in ("nationality", "country"):
        mode = "deny" if raw.get("mode") == "deny" else "allow"
        codes = raw.get("countries")
        codes = [str(c).upper() for c in codes[:MAX_LIST]] if isinstance(codes, list) else []
        codes = [c for c in dict.fromkeys(codes) if C.valid(c) or (c == "ALL" and mode == "allow")]
        return ({"mode": mode, "countries": codes}, "") if codes else ({}, "Choose at least one country.")
    if kind == "age":
        lo, ok1 = _opt_int(raw.get("min"), 0, 120)
        hi, ok2 = _opt_int(raw.get("max"), 0, 120)
        if not (ok1 and ok2) or (lo is None and hi is None) or (lo is not None and hi is not None and lo > hi):
            return {}, "Enter a valid minimum and/or maximum age."
        return {"min": lo, "max": hi}, ""
    if kind == "subject":
        subs = raw.get("subjects")
        subs = [str(s).strip()[:60] for s in subs[:MAX_LIST]] if isinstance(subs, list) else []
        subs = [s for s in dict.fromkeys(subs) if s]
        return ({"subjects": subs}, "") if subs else ({}, "Enter at least one subject or degree.")
    if kind == "language":
        test = str(raw.get("test") or "")
        if test not in LANG_LABEL:
            return {}, "Choose the language or test."
        hi = {"ielts": 9, "toefl": 120}.get(test)
        mn = _num(raw.get("min"), 0, hi) if hi and raw.get("min") not in (None, "") else None
        if hi and raw.get("min") not in (None, "") and mn is None:
            return {}, f"Enter a minimum score between 0 and {hi}."
        return {"test": test, "min": mn, "detail": str(raw.get("detail") or "").strip()[:80]}, ""
    if kind == "experience":
        typ = "research" if raw.get("type") == "research" else "work"
        yrs, ok = _opt_int(raw.get("years"), 0, 60)
        return ({"type": typ, "years": yrs}, "") if ok else ({}, "Enter the years of experience as a whole number.")
    if kind == "other":
        return {}, ""
    return {}, "Unknown requirement type."


def default_label(kind, v):
    """A readable sentence made only from the values the user entered."""
    if kind == "education_level":
        return f"Completed {EDU_LABEL.get(v.get('min'), '')} or higher"
    if kind == "min_grade":
        return f"Minimum {grading.SCALES[v['scale']][0]}: {v['min']:g}"
    if kind in ("nationality", "country"):
        names = ", ".join("any country" if c == "ALL" else (C.name(c) or c) for c in v.get("countries", []))
        what = "Nationality" if kind == "nationality" else "Country of residence"
        return f"{what} {'not in' if v.get('mode') == 'deny' else 'one of'}: {names}"
    if kind == "age":
        lo, hi = v.get("min"), v.get("max")
        return "Age " + (f"{lo} to {hi}" if lo is not None and hi is not None else (f"at least {lo}" if lo is not None else f"at most {hi}"))
    if kind == "subject":
        return "Subject: " + ", ".join(v.get("subjects", []))
    if kind == "language":
        t = LANG_LABEL.get(v.get("test"), "")
        return f"{t}" + (f" minimum {v['min']:g}" if v.get("min") is not None else "") + (f" ({v['detail']})" if v.get("detail") else "")
    if kind == "experience":
        return f"{'Research' if v.get('type') == 'research' else 'Work'} experience" + (f": {v['years']}+ years" if v.get("years") is not None else "")
    return ""


# ---------------------------------------------------------------- one requirement

def _r(result, why, action="", evidence=None, basis="profile"):
    return {"result": result, "explanation": why, "action": action, "evidence": evidence or [], "basis": basis}


def _education(v, p):
    done, need = p.get("completed"), v.get("min")
    if done not in LADDER or need not in LADDER:
        return _r(UNKNOWN, "Your highest completed qualification is not in your profile.", "Add it to your profile.")
    mine = EDU_LABEL.get(done, done.title())
    if LADDER[done] >= LADDER[need]:
        return _r(PASS, f"You completed {mine}, which meets the required {EDU_LABEL[need]}.", evidence=[f"Profile: highest completed qualification is {mine}."])
    if LADDER[done] + 1 == LADDER[need] and (p.get("current_status") == "studying" or p.get("results_awaited")):
        return _r(UNKNOWN, f"You may qualify once you finish your current studies or your results arrive (required: {EDU_LABEL[need]}).",
                  "Check the provider's rule for applicants who have not graduated yet.")
    return _r(FAIL, f"Required: {EDU_LABEL[need]}. Your profile shows {mine} as your highest completed qualification.", "Check whether another qualification of yours counts.")


def _grade(v, p):
    scale, mn = v["scale"], v["min"]
    label = grading.SCALES[scale][0]
    if p.get("grade") is None or not p.get("grading_scale"):
        return _r(UNKNOWN, f"Your result is not in your profile (required: {label} {mn:g}).", "Add your grade and its grading system to your profile.")
    if p["grading_scale"] != scale:
        return _r(UNKNOWN, f"Your result is on a different grading system ({grading.SCALES[p['grading_scale']][0]}) than the requirement ({label}), so it was not compared.",
                  "Ask the provider how your grade is converted, or enter the result they use.")
    mine = f"{p['grade']:g}"
    if grading.compare(p["grading_scale"], p["grade"], (scale, mn)) == PASS:
        return _r(PASS, f"Your {label} of {mine} meets the minimum of {mn:g}.", evidence=[f"Profile: {label} {mine}."])
    return _r(FAIL, f"Your {label} of {mine} is below the minimum of {mn:g}.", "Check whether the provider accepts other results (for example a recent semester).",
              [f"Profile: {label} {mine}."])


def _country_rule(v, p, field, noun):
    mine = p.get(field)
    if not mine:
        return _r(UNKNOWN, f"Your {noun} is not in your profile.", f"Add your {noun} to your profile.")
    codes = set(v.get("countries", []))
    inside = "ALL" in codes or mine in codes
    name = C.name(mine) or mine
    if v.get("mode") == "deny":
        return _r(FAIL, f"The requirement excludes applicants from {name}.", evidence=[f"Profile: {noun} {name}."]) if inside else \
            _r(PASS, f"{name} is not on the excluded list.", evidence=[f"Profile: {noun} {name}."])
    return _r(PASS, f"{name} is on the eligible list.", evidence=[f"Profile: {noun} {name}."]) if inside else \
        _r(FAIL, f"{name} is not on the eligible list.", "Check the official page: lists differ for some regions.", [f"Profile: {noun} {name}."])


def _age(v, p):
    mine = AGE_BOUNDS.get(p.get("age_range") or "")
    lo, hi = v.get("min"), v.get("max")
    if not mine:
        return _r(UNKNOWN, "Your age range is not in your profile.", "Add your age range to your profile.")
    a, b = mine
    low, high = (lo if lo is not None else 0), (hi if hi is not None else 120)
    if a >= low and b <= high:
        return _r(PASS, "Your age range is inside the stated limit.", evidence=[f"Profile: age range {p['age_range']}."])
    if b < low or a > high:
        return _r(FAIL, "Your age range is outside the stated limit.", evidence=[f"Profile: age range {p['age_range']}."])
    return _r(UNKNOWN, "Your age range only partly overlaps the limit, so your exact age decides.", "Check your exact age against the limit.")


def _subject(v, p):
    mine = [s.lower() for s in p.get("subjects") or []]
    if not mine:
        return _r(UNKNOWN, "No subject in your profile.", "Add your subject or degree to your profile.")
    for want in v.get("subjects", []):
        w = want.lower()
        for s in mine:
            if s in w or w in s or any(t in w for t in s.split() if len(t) > 3):
                return _r(PASS, f"Your profile lists \"{s}\", which matches \"{want}\".", evidence=[f"Profile: subject {s}."])
    return _r(UNKNOWN, "Subject names rarely match word for word, so a missing match is not treated as a failure.", "Check that your degree counts for this requirement.")


def _language(v, p):
    test, mn = v.get("test"), v.get("min")
    if test in ("ielts", "toefl"):
        name = LANG_LABEL[test]
        status, score = p.get(f"{test}_status"), p.get(f"{test}_score")
        if status == "have":
            if score is None:
                return _r(UNKNOWN, f"Your profile says you have {name} but not the score.", f"Add your {name} score to your profile.")
            if mn is None:
                return _r(UNKNOWN, f"You have {name} ({score:g}), but the requirement states no minimum score.", "Check the minimum score on the official page.")
            return _r(PASS, f"Your {name} score of {score:g} meets the minimum of {mn:g}.", evidence=[f"Profile: {name} {score:g}."]) if score >= mn else \
                _r(FAIL, f"Your {name} score of {score:g} is below the minimum of {mn:g}.", "Check whether a retake or another test is accepted.", [f"Profile: {name} {score:g}."])
        if status == "planned":
            return _r(UNKNOWN, f"{name} is required and you plan to take it.", f"Take {name} and add the score to your profile.")
        return _r(UNKNOWN, f"{name} is required and your profile has no {name} result. Some providers waive it, so this is not marked as failed.",
                  f"Take {name}, or check whether the provider accepts other proof of English.")
    if test == "english":
        have = [LANG_LABEL[t] for t in ("ielts", "toefl") if p.get(f"{t}_status") == "have"]
        if have:
            return _r(UNKNOWN, f"You have {', '.join(have)}. Which tests and scores are accepted is not compared.", "Confirm the accepted tests and scores on the official page.")
        if p.get("english_medium"):
            return _r(UNKNOWN, "English-medium study may satisfy this requirement.", "Confirm that the provider accepts it.")
        return _r(UNKNOWN, "No English test or English-medium study in your profile.", "Add your test result, or check what proof the provider accepts.")
    return _r(UNKNOWN, "Other languages are not checked against your profile.", "Confirm it yourself once you have checked the requirement.")


def _experience(v, p):
    field = "research_experience" if v.get("type") == "research" else "work_experience"
    kind = "research" if v.get("type") == "research" else "work"
    if not p.get(field):
        return _r(UNKNOWN, f"Your profile does not record {kind} experience.", f"Add your {kind} experience to your profile, or confirm it yourself.")
    if v.get("years") is not None:
        return _r(UNKNOWN, f"Your profile records {kind} experience but not how many years ({v['years']} required).", "Confirm the length of your experience yourself.")
    return _r(PASS, f"Your profile records {kind} experience.", evidence=[f"Profile: {kind} experience."])


EVALUATORS = {
    "education_level": _education, "min_grade": _grade, "age": _age, "subject": _subject, "language": _language, "experience": _experience,
    "nationality": lambda v, p: _country_rule(v, p, "nationality", "nationality"),
    "country": lambda v, p: _country_rule(v, p, "residence", "country of residence"),
}
DOC_HINTS = {"education_level": ("degree", "transcript"), "min_grade": ("transcript",), "language": ("language_certificate",)}


def evaluate_requirement(req, profile, docs_by_cat=None):
    """One requirement row (a dict with id, kind, label, value, self_confirmed) against one profile."""
    kind, v = req["kind"], req.get("value") or {}
    fn = EVALUATORS.get(kind)
    out = fn(v, profile) if fn else _r(UNKNOWN, "This is a free-text condition. Scholar Manager cannot check it against your profile.",
                                       "Read it on the official page, then confirm it yourself if you meet it.")
    if req.get("self_confirmed"):
        if out["result"] == UNKNOWN:
            out = _r(PASS, "You confirmed that you meet this requirement. Scholar Manager did not check it.", basis="self_confirmed")
        elif out["result"] == FAIL:
            out["explanation"] += " You marked this as met, but your profile says otherwise: update your profile if it is out of date."
    for cat in DOC_HINTS.get(kind, ()):
        titles = (docs_by_cat or {}).get(cat) or []
        if titles and out["result"] != PASS:
            out["evidence"].append("In your vault: " + ", ".join(titles[:3]) + ". Scholar Manager does not read documents, so check them yourself.")
    out["result_label"] = RESULT_LABEL[out["result"]]
    out["basis_label"] = BASIS_LABEL.get(out["basis"], "") if out["result"] != UNKNOWN else "Estimate: this could not be confirmed"
    ev = out["evidence"][0] if out["evidence"] else ""
    out["student"] = ev.replace("Profile: ", "", 1).rstrip(".") if ev.startswith("Profile:") else ("Confirmed by you" if out["basis"] == "self_confirmed" and out["result"] == PASS else "Not in your profile")
    return {"id": req.get("id"), "kind": kind, "label": req["label"], **out}


# ---------------------------------------------------------------- the whole assessment

def input_hash(profile, requirements, complete):
    blob = json.dumps({"p": profile, "r": [(r.get("id"), r["kind"], r.get("value"), bool(r.get("self_confirmed"))) for r in requirements], "c": bool(complete)},
                      sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:24]


def assess(requirements, profile, complete=False, docs_by_cat=None):
    """requirements: list of dicts (id, kind, label, value, self_confirmed). Returns the overall result and one entry per requirement."""
    results = [evaluate_requirement(r, profile or {}, docs_by_cat) for r in requirements]
    total = len(results)
    n = {k: sum(1 for x in results if x["result"] == k) for k in (PASS, FAIL, UNKNOWN)}
    self_only = any(x["basis"] == "self_confirmed" for x in results)
    if n[FAIL]:
        overall = "not_eligible"
    elif total and n[PASS] == total and complete and not self_only:
        overall = "confirmed"
    elif n[PASS]:
        overall = "estimated"
    else:
        overall = "unknown"
    if total == 0:
        why = "No requirements have been added to this opportunity yet. Add the requirements from the official page to check them."
    else:
        why = OVERALL_EXPLAIN[overall]
        if overall == "estimated" and n[PASS] == total and not complete:
            why = "Every requirement you entered is met, but you have not marked the list as complete, so this is only an estimate (more requirements may exist on the official page)."
    missing = []
    for x in results:
        if x["result"] != PASS and x["action"] and x["action"] not in missing:
            missing.append(x["action"])
    return {"method_version": METHOD_VERSION, "overall": overall, "overall_label": OVERALL_LABEL[overall], "explanation": why,
            "verified": n[PASS], "unmet": n[FAIL], "unverified": n[UNKNOWN], "total": total, "results": results, "recommendations": missing,
            "requirements_complete": bool(complete), "input_hash": input_hash(profile or {}, requirements, complete)}
