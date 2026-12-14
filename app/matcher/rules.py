"""Hard eligibility rules. Each rule looks at one scholarship record and one profile and returns
(result, detail) where result is pass / fail / unknown. A rule never guesses: when the record does not say, it is unknown."""
from .. import countries as C
from .. import taxonomy as T
from . import grading
from .config import FAIL, PASS, UNKNOWN

DEGREE_CODES = {"school": {"grade9", "matric"}, "intermediate": {"inter1", "inter2"}, "undergrad": {"undergrad", "bs"},
                "masters": {"masters", "ms", "mphil"}, "phd": {"phd"}, "postdoc": {"postdoc"}}
LADDER = {"none": -1, "school": 0, "intermediate": 1, "bachelors": 2, "masters": 3, "phd": 4}
# The lowest completed qualification a student normally needs before starting each degree.
PREREQ = {"school": "none", "intermediate": "school", "undergrad": "intermediate", "masters": "bachelors", "phd": "bachelors", "postdoc": "phd"}
AGE_BOUNDS = {"under18": (0, 17), "18-24": (18, 24), "25-34": (25, 34), "35plus": (35, 120)}


def _confirmed(opp):
    return (opp.get("review") or {}).get("completion") == "complete"


def check_deadline(opp, profile):
    state = opp["state"]
    if state == "closed":
        return FAIL, "The application deadline has passed."
    if state == "unknown":
        return UNKNOWN, "No deadline has been announced."
    if state == "upcoming":
        return PASS, "Applications have not opened yet; check the opening date."
    return PASS, "Applications are open." if state != "closing" else "Applications are open, closing soon."


def check_degree(opp, profile):
    levels = set(T.split_multi(opp.get("education_levels")))
    want = profile.get("desired_degree")
    if not levels:
        return UNKNOWN, "The listing does not state which degree levels it covers."
    if not want:
        return UNKNOWN, "No desired degree in your profile."
    if levels & DEGREE_CODES.get(want, set()):
        return PASS, "The scholarship covers the degree you want."
    return FAIL, "The scholarship is for other degree levels than the one you want."


def check_nationality(opp, profile):
    """Nationality is PASS only when the record itself proves it: an explicit eligible list that includes the student, or ALL.
    "Open to international students" is not proof: such listings often exclude whole regions (for example EU/EEA nationals),
    and the free-text restriction is not machine-readable. Those cases stay UNKNOWN, so they are never shown as eligible."""
    nat = profile.get("nationality")
    if not nat:
        return UNKNOWN, "No nationality in your profile."
    eligible = set(T.split_multi(opp.get("eligible_countries")))
    if "ALL" in eligible:
        return PASS, "Open to applicants of any nationality."
    if eligible:
        names = ", ".join(C.name(c) for c in sorted(eligible) if C.name(c))
        if nat in eligible:
            return PASS, "Your nationality is on the eligible list."
        return FAIL, f"The eligible nationalities listed are: {names}."
    intl = opp.get("international_eligible")
    if intl == "no":
        if nat == opp.get("country_code"):
            return PASS, "The listing is for nationals of the host country, which you are."
        return FAIL, "The listing says international applicants are not eligible."
    if intl == "yes":
        return UNKNOWN, "Open to international applicants, but the list of eligible nationalities is not published. Check the official page for your country."
    return UNKNOWN, "The listing does not say which nationalities may apply."


def check_qualification(opp, profile):
    """Whether the student's completed qualification is normally enough for the degree level. This uses the
    student's own level, never the scholarship's free-text requirement (that is shown separately to verify).
    A student still studying, or waiting for results, who is exactly one step short gets 'unknown', never a pass."""
    want, done = profile.get("desired_degree"), profile.get("completed")
    if want not in PREREQ or done not in LADDER:
        return UNKNOWN, "Not enough information in your profile."
    need = PREREQ[want]
    if LADDER[done] >= LADDER[need]:
        return PASS, "Your completed qualification is normally enough to start this degree level."
    if LADDER[done] + 1 == LADDER[need] and (profile.get("current_status") == "studying" or profile.get("results_awaited")):
        return UNKNOWN, "You may qualify once you finish your current studies or your results arrive."
    return FAIL, "This degree level normally needs a higher completed qualification."


def check_marks(opp, profile):
    text = (opp.get("min_marks") or "").strip()
    if not text:
        if _confirmed(opp):
            return PASS, "No minimum grade is required (confirmed on the official source)."
        return UNKNOWN, "No minimum grade is recorded for this listing."
    minimum = grading.parse_minimum(text)
    if minimum is None:
        return UNKNOWN, "The minimum grade is stated in a form we cannot compare safely; read the official page."
    if profile.get("grade") is None:
        return UNKNOWN, "Add your result to compare it with the stated minimum."
    res = grading.compare(profile.get("grading_scale"), profile.get("grade"), minimum)
    if res == "unknown":
        return UNKNOWN, "The minimum is on a different grading system than yours, so it was not compared."
    return (PASS, "Your grade meets the stated minimum.") if res == PASS else (FAIL, "Your grade is below the stated minimum.")


def check_language(opp, profile):
    """Only 'no test needed' is a pass. Holding a test is good news, but the minimum score is not compared, so it stays to verify."""
    req = opp.get("language_req") or "unknown"
    have = {t for t in ("ielts", "toefl") if profile.get(f"{t}_status") == "have"}
    planned = {t for t in ("ielts", "toefl") if profile.get(f"{t}_status") == "planned"}
    if req in ("none", "ielts_not_required"):
        return PASS, "No language test is required."
    if req == "ielts_required":
        if "ielts" in have:
            return UNKNOWN, "You have IELTS. The minimum score is not compared; check the official page."
        return UNKNOWN, "IELTS is required." + (" You plan to take it." if "ielts" in planned else " You have not taken it yet.")
    if req == "toefl_required":
        if "toefl" in have:
            return UNKNOWN, "You have TOEFL. The minimum score is not compared; check the official page."
        return UNKNOWN, "TOEFL is required." + (" You plan to take it." if "toefl" in planned else " You have not taken it yet.")
    if req == "other_english":
        if have or profile.get("english_medium"):
            return UNKNOWN, "An English test or English-medium study may satisfy this; confirm which tests are accepted."
        return UNKNOWN, "An English-language test is required."
    return UNKNOWN, "The language requirement is not clearly stated."


def check_subject(opp, profile):
    field = (opp.get("field_of_study") or "").strip()
    if not field:
        if _confirmed(opp):
            return PASS, "No subject restriction (confirmed on the official source)."
        return UNKNOWN, "No subject restriction is recorded for this listing."
    subs = [s.lower() for s in profile.get("subjects") or []]
    if not subs:
        return UNKNOWN, f"Subject: {field}. Add your subject to compare."
    text = field.lower()
    if any(w in text for w in ("any subject", "all subject", "all fields", "any field", "all disciplines")):
        return PASS, "Open to all subjects."
    if any(s in text or any(tok in text for tok in s.split() if len(tok) > 3) for s in subs):
        return PASS, f"Subject: {field}."
    return UNKNOWN, f"Subject restriction listed: {field}. Check that your subject qualifies."


def check_age(opp, profile):
    """Age limits come only from the admin review. Without one, or without the student's age range, the result is unknown."""
    rev = opp.get("review") or {}
    policy = rev.get("age_policy") or "unknown"
    if policy == "none":
        return PASS, "The official source states no age limit."
    if policy != "limited":
        return UNKNOWN, "Age limits are not recorded for this listing."
    lo, hi = rev.get("age_min"), rev.get("age_max")
    mine = AGE_BOUNDS.get(profile.get("age_range") or "")
    lim = f"{'from ' + str(lo) if lo is not None else ''}{' ' if lo is not None and hi is not None else ''}{'up to ' + str(hi) if hi is not None else ''}".strip()
    if not mine:
        return UNKNOWN, f"The listing has an age limit ({lim}). Add your age range to compare."
    a, b = mine
    low, high = (lo if lo is not None else 0), (hi if hi is not None else 120)
    if a >= low and b <= high:
        return PASS, f"Your age range is inside the stated limit ({lim})."
    if b < low or a > high:
        return FAIL, f"Your age range is outside the stated limit ({lim})."
    return UNKNOWN, f"The listing has an age limit ({lim}); your exact age decides."


CHECKS = (
    ("deadline", "Application deadline", check_deadline),
    ("degree", "Degree level", check_degree),
    ("nationality", "Nationality", check_nationality),
    ("qualification", "Your qualification for this level", check_qualification),
    ("marks", "Minimum grade", check_marks),
    ("language", "Language requirement", check_language),
    ("subject", "Subject", check_subject),
    ("age", "Age requirement", check_age),
)
