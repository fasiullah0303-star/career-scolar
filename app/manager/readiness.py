"""Application readiness, always derived from real records (never stored, never decorative).

Precedence (the first line that applies decides the state; every reason is still listed so the page can explain all of them):
  submitted                the status says the application was sent (Submitted, Under Review, Interview, Accepted, Rejected)
  not_started              no requirements, no required documents and no tasks exist yet
  requirements_incomplete  a requirement is not met (RED), no requirements are entered, the list is not marked complete, the official application
                           link is missing, or tasks other than "Submit" are still open
  documents_incomplete     a required document is missing, not attached, or expired
  needs_review             a requirement is unverified (YELLOW), or an attached document is flagged for review
  ready_to_apply           none of the above
"Ready to apply" never means the application was sent: Scholar Manager never submits anything to a provider."""
from . import config as K

NON_BLOCKING_TASKS = ("submit",)


def compute(opp, assessment, req_docs, tasks):
    """opp: opportunity row; assessment: eligibility.assess() result; req_docs: service.list_required_docs(); tasks: service.list_tasks()."""
    if opp["status"] in K.SENT_STATUSES:
        return {"state": "submitted", "label": K.READY_LABEL["submitted"], "reasons": [], "blockers": [], "ready": False,
                "summary": "The application was sent. Scholar Manager does not receive updates from the provider: keep the status up to date yourself."}
    if opp["status"] == "withdrawn":
        return {"state": None, "label": "Withdrawn", "reasons": [], "blockers": [], "ready": False, "summary": "You withdrew this application."}
    reasons, blockers = [], []

    def add(cat, text, blocker=False):
        reasons.append({"category": cat, "text": text})
        if blocker:
            blockers.append(text)

    if not assessment["total"] and not req_docs and not [t for t in tasks if not t["auto"]]:
        return {"state": "not_started", "label": K.READY_LABEL["not_started"], "ready": False, "blockers": [],
                "reasons": [{"category": "requirements", "text": "Nothing has been set up yet. Add the requirements and documents from the official page."}],
                "summary": "Add the requirements and required documents from the official page to begin."}

    # requirements and application information
    if not assessment["total"]:
        add("requirements", "No eligibility requirements have been entered.")
    for x in assessment["results"]:
        if x["result"] == "fail":
            add("requirements", f"Not met: {x['label']}", True)
    if assessment["total"] and not opp["requirements_complete"]:
        add("requirements", "The requirement list is not marked as complete.")
    if not opp["application_url"]:
        add("review", "The official application link is not saved yet. Add it so you can open the application page.")
    open_tasks = [t for t in tasks if t["status"] == "open" and t["auto_key"] not in NON_BLOCKING_TASKS and not str(t["auto_key"] or "").startswith("req:")]
    for t in open_tasks:
        if not (t["auto_key"] or "").startswith("doc:") and t["auto_key"] != "eligibility":
            add("requirements", f"Task not done: {t['title']}" + (" (overdue)" if t["overdue"] else ""), t["overdue"])
    if "eligibility" in [t["auto_key"] for t in open_tasks]:
        add("requirements", "Your eligibility result is not saved yet. Open Eligibility Check and run it for this opportunity.")

    # documents
    for d in req_docs:
        if not d["required"]:
            continue
        if d["status"] in ("missing", "available"):
            add("documents", f"{d['label']}: " + ("not attached yet (one is in your vault)" if d["status"] == "available" else "not uploaded yet"), True)
        elif d["status"] == "expired":
            add("documents", f"{d['label']}: the attached document has expired", True)

    # review
    for x in assessment["results"]:
        if x["result"] == "unknown":
            add("review", f"Unverified: {x['label']}")
    for d in req_docs:
        if d["status"] == "needs_review":
            add("review", f"{d['label']}: the attached document needs your review")

    cats = [r["category"] for r in reasons]
    if "requirements" in cats:
        state = "requirements_incomplete"
    elif "documents" in cats:
        state = "documents_incomplete"
    elif "review" in cats:
        state = "needs_review"
    else:
        state = "ready_to_apply"
    summary = {"requirements_incomplete": "Some requirements or application details are still open.",
               "documents_incomplete": "A required document is missing or expired.",
               "needs_review": "Everything is in place, but some items still need your review.",
               "ready_to_apply": "Every requirement is verified, every required document is attached and every task is done. You can apply on the official website."}[state]
    return {"state": state, "label": K.READY_LABEL[state], "reasons": reasons, "blockers": blockers, "ready": state == "ready_to_apply", "summary": summary}
