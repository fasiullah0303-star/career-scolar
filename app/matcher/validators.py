"""Server-side validation of the student profile. The browser form is a convenience; every value is checked again here.
Only whitelisted fields survive, so nothing unexpected can reach the matcher or the AI prompt."""
import re

from .. import countries as C
from .grading import SCALES, valid_grade

COMPLETED = ("none", "school", "intermediate", "bachelors", "masters", "phd")
CURRENT_LEVELS = ("matric", "intermediate", "undergrad", "masters", "phd", "other")
CURRENT = ("studying", "graduated", "working")
DESIRED = ("school", "intermediate", "undergrad", "masters", "phd", "postdoc")
DEGREE_OPTIONS = [("school", "School level (Matric / Grade 9-10)"), ("intermediate", "Intermediate (Grade 11-12 / A-levels)"), ("undergrad", "Bachelor's"),
                  ("masters", "Master's"), ("phd", "PhD"), ("postdoc", "Postdoctoral")]
FUNDING_PREFS = ("fully_funded", "tuition", "partial", "stipend", "accommodation", "travel")
TEST_STATUS = ("have", "planned", "none")
AGE_RANGES = ("", "under18", "18-24", "25-34", "35plus")
LANGS = ("en", "ur", "hi", "ar", "other")
MAX_TEXT, MAX_LIST = 80, 8
_CLEAN = re.compile(r"[^\w\s,.&'()/+-]", re.U)


def _text(v, n=MAX_TEXT):
    return _CLEAN.sub("", str(v or "")).strip()[:n]


# "Any" means no preference: it never filters and never counts against a listing. It can be ticked (the "any" list) or simply typed.
ANY_FIELDS = ("countries", "subjects", "research_interests", "universities", "funding")
ANY_WORDS = {"any", "all", "any university", "any universities", "any subject", "any field", "any country", "any research topic", "anything", "no preference"}


def _list(v, n=MAX_LIST):
    items = v if isinstance(v, list) else []
    out = []
    for x in items[:n]:
        t = _text(x, 60)
        if t and t not in out:
            out.append(t)
    return out


def _country(v):
    v = str(v or "").upper()
    return v if C.valid(v) else ""


def _score(v, lo, hi):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if lo <= f <= hi else None


def validate_profile(raw):
    """(profile, errors). `errors` maps a field to a plain-language message; profile holds only clean values."""
    raw = raw if isinstance(raw, dict) else {}
    errors, p = {}, {}
    p["nationality"] = _country(raw.get("nationality"))
    if not p["nationality"]:
        errors["nationality"] = "Choose your nationality."
    p["residence"] = _country(raw.get("residence"))
    age = str(raw.get("age_range") or "")
    p["age_range"] = age if age in AGE_RANGES else ""
    lang = str(raw.get("language") or "en")
    p["language"] = lang if lang in LANGS else "en"

    comp = str(raw.get("completed") or "")
    if comp not in COMPLETED:
        errors["completed"] = "Choose the highest qualification you have completed."
    p["completed"] = comp if comp in COMPLETED else ""
    cur = str(raw.get("current_status") or "graduated")
    p["current_status"] = cur if cur in CURRENT else "graduated"
    level = str(raw.get("current_level") or "")
    p["current_level"] = level if level in CURRENT_LEVELS and p["current_status"] == "studying" else ""
    # Not an error on the server: profiles saved in a browser before this field existed must keep working. The form asks for it.
    p["results_awaited"] = bool(raw.get("results_awaited"))
    des = str(raw.get("desired_degree") or "")
    if des not in DESIRED:
        errors["desired_degree"] = "Choose the degree you want to study."
    p["desired_degree"] = des if des in DESIRED else ""
    year = raw.get("graduation_year")
    try:
        year = int(year)
        p["graduation_year"] = year if 1980 <= year <= 2040 else None
    except (TypeError, ValueError):
        p["graduation_year"] = None
    p["institution"] = _text(raw.get("institution"))

    scale = str(raw.get("grading_scale") or "")
    p["grading_scale"] = scale if scale in SCALES else ""
    grade = raw.get("grade")
    if grade in (None, ""):
        p["grade"] = None
    elif valid_grade(p["grading_scale"], grade):
        p["grade"] = float(grade)
    else:
        p["grade"] = None
        errors["grade"] = "Enter a grade that fits the grading system you chose." if p["grading_scale"] else "Choose a grading system first."
    # Marks out of a total (Matric, Intermediate) arrive already as a percentage; the total is kept so the form can show the marks again.
    total = _score(raw.get("marks_total"), 1, 10000)
    p["marks_total"] = total if p["grading_scale"] == "percentage" and p["grade"] is not None else None
    p["achievements"] = _text(raw.get("achievements"), 200)
    p["research_experience"] = bool(raw.get("research_experience"))
    p["work_experience"] = bool(raw.get("work_experience"))

    p["countries"] = [c for c in (_country(x) for x in (raw.get("countries") or [])[:MAX_LIST]) if c]
    p["subjects"] = _list(raw.get("subjects"))
    p["universities"] = _list(raw.get("universities"))
    p["research_interests"] = _list(raw.get("research_interests"))
    ticked = raw.get("any") if isinstance(raw.get("any"), list) else []
    typed = [k for k in ("subjects", "research_interests", "universities") if any(x.strip().strip(".!").lower() in ANY_WORDS for x in p[k])]
    p["any"] = [k for k in ANY_FIELDS if k in ticked or k in typed]
    p["include_partial"] = bool(raw.get("include_partial"))
    p["funding"] = [f for f in (raw.get("funding") or []) if f in FUNDING_PREFS] if isinstance(raw.get("funding"), list) else []

    for k in p["any"]:
        p[k] = []

    for test in ("ielts", "toefl"):
        st = str(raw.get(f"{test}_status") or "none")
        p[f"{test}_status"] = st if st in TEST_STATUS else "none"
        sc = _score(raw.get(f"{test}_score"), 0, 9 if test == "ielts" else 120)
        p[f"{test}_score"] = sc if p[f"{test}_status"] == "have" else None
        if p[f"{test}_status"] == "have" and raw.get(f"{test}_score") not in (None, "") and sc is None:
            errors[f"{test}_score"] = "Enter a score in the valid range for this test."
    p["other_language"] = _text(raw.get("other_language"))
    p["english_medium"] = bool(raw.get("english_medium"))
    return p, errors
