"""Builds the full picture of one opportunity (or all of them) from real records: details, requirements, eligibility, documents, tasks, readiness."""
from datetime import date

from .. import countries as C
from . import checklist as CL
from . import config as K
from . import readiness as RD
from . import service as S


def opp_public(row):
    left = S.days_left(row)
    return {"id": row["id"], "title": row["title"], "organization": row["organization"], "category": row["category"], "category_label": dict(K.CATEGORIES)[row["category"]],
            "country_code": row["country_code"], "country": C.name(row["country_code"]) or "", "application_url": row["application_url"], "notes": row["notes"],
            "deadline_date": row["deadline_date"], "deadline_time": row["deadline_time"], "deadline_tz": row["deadline_tz"], "deadline_human": S.deadline_human(row),
            "days_left": left, "status": K.canon(row["status"]), "status_label": K.STATUS_LABEL[row["status"]], "status_help": K.STATUS_HELP[K.canon(row["status"])],
            "description": row["description"], "source_url": row["source_url"], "requirements_text": row["requirements_text"], "requirements_complete": bool(row["requirements_complete"]),
            "source_opportunity_id": row["source_opportunity_id"], "created_at": row["created_at"], "updated_at": row["updated_at"], "status_changed_at": row["status_changed_at"]}


def build(user_id, row, profile=None, vault=None, sync=True):
    """Everything for one opportunity. With sync=True the generated checklist is brought up to date first (a few writes only when something changed)."""
    oid = row["id"]
    profile = profile if profile is not None else S.get_profile(user_id)
    vault = vault if vault is not None else S.vault_by_category(user_id)
    reqs = S.list_requirements(user_id, oid)
    assessment = S.live_assessment(user_id, oid, profile=profile, requirements=reqs, row=row)
    req_docs = S.list_required_docs(user_id, oid, vault)
    if sync:
        CL.sync(user_id, row, assessment, req_docs)
    tasks = S.list_tasks(user_id, oid)
    ready = RD.compute(row, assessment, req_docs, tasks)
    last = S.last_assessment(user_id, oid)
    if last:
        last["stale"] = last["input_hash"] != assessment["input_hash"]
    docs_missing = [d for d in req_docs if d["required"] and d["status"] in ("missing", "available", "expired")]
    return {"opportunity": opp_public(row), "requirements": reqs, "assessment": assessment, "last_assessment": last, "required_documents": req_docs,
            "documents": {"required": len([d for d in req_docs if d["required"]]), "ready": len([d for d in req_docs if d["required"] and d["status"] in ("uploaded", "needs_review", "have")]),
                          "missing": len(docs_missing),
                          "suggested": len([d for d in req_docs if d["required"] and d["status"] == "available"])},
            "tasks": tasks, "progress": CL.progress(tasks), "readiness": ready, "disclaimer": K.DISCLAIMER}


def card(user_id, row, profile, vault):
    """The compact version used in lists and the overview."""
    full = build(user_id, row, profile, vault)
    o = full["opportunity"]
    p = full["progress"]
    return {**o, "readiness": full["readiness"]["state"], "readiness_label": full["readiness"]["label"], "eligibility": {k: full["assessment"][k] for k in ("overall", "overall_label", "verified", "total", "unmet", "unverified")},
            "progress": p, "documents": full["documents"], "blockers": full["readiness"]["blockers"], "reasons": full["readiness"]["reasons"]}


def all_cards(user_id, rows):
    profile, vault = S.get_profile(user_id), S.vault_by_category(user_id)
    return [card(user_id, r, profile, vault) for r in rows]
