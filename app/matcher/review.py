"""Admin completion of eligibility data. One optional row per scholarship in `eligibility_review`.

The matcher may call a scholarship Eligible only when an admin has marked its review `complete`, which the server allows
only while the key fields are known (see `blockers`). Nothing here is filled in automatically and nothing is scraped:
an admin reads the official page and types what it says. Unknown stays unknown."""
from .. import taxonomy as T
from ..db import execute, query
from ..utils import iso_utc

COMPLETION = (("pending", "Not started"), ("in_progress", "In progress"), ("complete", "Complete"))
AGE_POLICY = (("unknown", "Not recorded"), ("none", "No age limit on the official page"), ("limited", "Age limit applies"))


def _row_dict(r):
    return {"completion": r["completion"], "age_policy": r["age_policy"], "age_min": r["age_min"], "age_max": r["age_max"],
            "note": r["note"], "reviewed_at": r["reviewed_at"]}


def default():
    return {"completion": "pending", "age_policy": "unknown", "age_min": None, "age_max": None, "note": "", "reviewed_at": None}


def load(ids=None):
    """{opportunity_id: review dict} for the given ids, or for every row when ids is None."""
    sql, args = "SELECT * FROM eligibility_review", ()
    if ids:
        sql += " WHERE opportunity_id IN (%s)" % ",".join("?" * len(ids))
        args = tuple(ids)
    return {r["opportunity_id"]: _row_dict(r) for r in query(sql, args)}


def missing(opp, review=None):
    """Plain-language list of the facts this scholarship record still lacks for a reliable eligibility check."""
    review = review or default()
    out = []
    if not (opp["eligible_countries"] or "").strip():
        out.append("Eligible nationalities (or ALL)")
    if not (opp["education_levels"] or "").strip():
        out.append("Degree levels")
    if (opp["language_req"] or "unknown") == "unknown":
        out.append("Language requirement")
    if not (opp["min_marks"] or "").strip():
        out.append("Minimum marks (or confirm none)")
    if not (opp["min_qualification"] or "").strip():
        out.append("Minimum qualification text")
    if not (opp["field_of_study"] or "").strip():
        out.append("Field of study (or confirm none)")
    if review["age_policy"] == "unknown":
        out.append("Age limit (or confirm none)")
    if not opp["deadline_date"] and not opp["rolling"]:
        out.append("Deadline")
    if not (opp["official_source_url"] or "").strip():
        out.append("Official source URL")
    if opp["verification_status"] != "verified":
        out.append("Verification against the official source")
    return out


def blockers(opp, review):
    """Why this review cannot be marked complete yet. Empty list means it may be."""
    out = []
    if opp["verification_status"] != "verified":
        out.append("the listing is not marked as verified")
    if not (opp["official_source_url"] or "").strip():
        out.append("there is no official source URL")
    if not (opp["eligible_countries"] or "").strip():
        out.append("eligible nationalities are not recorded (enter the countries or ALL)")
    if not (opp["education_levels"] or "").strip():
        out.append("degree levels are not recorded")
    if (opp["language_req"] or "unknown") == "unknown":
        out.append("the language requirement is unknown")
    if review["age_policy"] == "unknown":
        out.append("the age policy is not recorded")
    if review["age_policy"] == "limited" and review["age_min"] is None and review["age_max"] is None:
        out.append("an age limit applies but no minimum or maximum age is entered")
    if not opp["deadline_date"] and not opp["rolling"]:
        out.append("there is no deadline or rolling flag")
    return out


def parse_form(form):
    """(review dict, error). Whole numbers only; min cannot exceed max."""
    comp = form.get("completion", "")
    policy = form.get("age_policy", "")
    if comp not in dict(COMPLETION) or policy not in dict(AGE_POLICY):
        return None, "Choose a valid completion status and age policy."
    nums = {}
    for k in ("age_min", "age_max"):
        v = (form.get(k) or "").strip()
        if v == "":
            nums[k] = None
        elif v.isdigit() and 0 <= int(v) <= 120:
            nums[k] = int(v)
        else:
            return None, "Ages must be whole numbers between 0 and 120."
    if policy != "limited":
        nums = {"age_min": None, "age_max": None}
    if nums["age_min"] is not None and nums["age_max"] is not None and nums["age_min"] > nums["age_max"]:
        return None, "The minimum age cannot be above the maximum age."
    return {"completion": comp, "age_policy": policy, "age_min": nums["age_min"], "age_max": nums["age_max"],
            "note": " ".join((form.get("note") or "").split())[:500], "reviewed_at": None}, None


def save(opp_id, review, admin_id):
    execute("INSERT INTO eligibility_review (opportunity_id, completion, age_policy, age_min, age_max, note, reviewed_at, reviewed_by) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(opportunity_id) DO UPDATE SET completion = excluded.completion, "
            "age_policy = excluded.age_policy, age_min = excluded.age_min, age_max = excluded.age_max, note = excluded.note, "
            "reviewed_at = excluded.reviewed_at, reviewed_by = excluded.reviewed_by",
            (opp_id, review["completion"], review["age_policy"], review["age_min"], review["age_max"], review["note"], iso_utc(), admin_id))


def label(code):
    return dict(COMPLETION).get(code, code)
