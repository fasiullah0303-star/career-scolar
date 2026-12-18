"""Deterministic next actions, alerts and summaries from the user's real records. No AI and no invented facts: every line is built from a row.
The dashboard uses it directly, and the AI assistant is only given these facts to explain (and falls back to them when no AI provider is available)."""
from . import config as K
from . import service as S
from . import workspace as W
from .validators import today

ACTIVE = ("planning", "not_started", "in_progress", "ready_to_apply")


def _when(left):
    if left is None:
        return ""
    if left < 0:
        return f"the deadline passed {-left} day{'s' if left != -1 else ''} ago"
    if left == 0:
        return "the deadline is today"
    return f"the deadline is in {left} day{'s' if left != 1 else ''}"


def summarize(cards):
    """The five dashboard numbers, each counted from the cards (which are built from rows)."""
    active = [c for c in cards if c["status"] in ACTIVE]
    return {"total": len(cards), "ready_to_apply": sum(1 for c in cards if c["readiness"] == "ready_to_apply"),
            "in_progress": sum(1 for c in cards if c["status"] == "in_progress"),
            "pending_tasks": sum(c["progress"]["open"] for c in active),
            "upcoming_deadlines": sum(1 for c in active if c["days_left"] is not None and 0 <= c["days_left"] <= 30)}


def next_actions(cards, limit=6):
    """Ordered by urgency: closest deadline first, blocked applications before clean ones."""
    items = []
    for c in cards:
        if c["status"] not in ACTIVE:
            continue
        left = c["days_left"]
        urgency = (0 if left is None else (1000 - min(left, 999) if left >= 0 else 2000)) + 50 * len(c["blockers"])
        if c["readiness"] == "ready_to_apply":
            text = f"{c['title']} is ready. Apply on the official website before {c['deadline_human'] or 'its deadline'}, then set the status to Submitted."
            kind, urgency = "apply", urgency + 100
        elif c["reasons"]:
            text = f"{c['title']}: {c['reasons'][0]['text']}" + (f" ({_when(left)})" if left is not None and left <= 30 else "")
            kind = "fix"
        else:
            text = f"{c['title']}: add its requirements and required documents."
            kind = "setup"
        items.append({"urgency": urgency, "opportunity_id": c["id"], "kind": kind, "text": text})
    items.sort(key=lambda i: -i["urgency"])
    return [{k: v for k, v in i.items() if k != "urgency"} for i in items[:limit]]


def alerts(cards, lead=7):
    out = []
    for c in cards:
        if c["status"] not in ACTIVE:
            continue
        left = c["days_left"]
        if left is not None and left < 0:
            out.append({"severity": "high", "opportunity_id": c["id"], "text": f"{c['title']}: {_when(left)}. Update the status, or edit the deadline if it changed."})
        elif left is not None and left <= lead and c["readiness"] != "ready_to_apply":
            out.append({"severity": "high", "opportunity_id": c["id"], "text": f"{c['title']}: {_when(left)} and it is not ready ({c['readiness_label']})."})
        elif left is not None and left <= lead:
            out.append({"severity": "normal", "opportunity_id": c["id"], "text": f"{c['title']}: {_when(left)}."})
        if c["documents"]["missing"]:
            out.append({"severity": "normal", "opportunity_id": c["id"], "text": f"{c['title']}: {c['documents']['missing']} required document{'s' if c['documents']['missing'] != 1 else ''} missing or expired."})
        if c["progress"]["overdue"]:
            out.append({"severity": "high", "opportunity_id": c["id"], "text": f"{c['title']}: {c['progress']['overdue']} overdue task{'s' if c['progress']['overdue'] != 1 else ''}."})
    out.sort(key=lambda a: a["severity"] != "high")
    return out


def overview(user_id):
    rows = S.list_opp_rows(user_id, sort="deadline")
    cards = W.all_cards(user_id, rows)
    prefs = S.get_prefs(user_id)
    focus = next((c for c in cards if c["status"] in ACTIVE and c["eligibility"]["total"]), None) or next((c for c in cards if c["eligibility"]["total"]), None)
    docs = S.vault_by_category(user_id)
    counts = {cat: len(v) for cat, v in docs.items()}
    needed = {}
    for c in cards:
        if c["status"] in ACTIVE:
            for d in S.list_required_docs(user_id, c["id"], docs):
                if d["required"]:
                    needed.setdefault(d["category"], []).append(d["status"])
    doc_summary = [{"category": cat, "label": K.DOC_LABEL[cat], "in_vault": counts.get(cat, 0), "needed_by": len(needed.get(cat, [])),
                    "missing": sum(1 for s in needed.get(cat, []) if s in ("missing", "available", "expired"))} for cat in K.DOC_CATEGORY_KEYS]
    reminders = [r for r in S.list_reminders(user_id, "pending")][:5]
    tasks = [t for t in S.list_tasks(user_id, status="open") if any(c["id"] == t["opportunity_id"] and c["status"] in ACTIVE for c in cards)]
    return {"summary": summarize(cards), "opportunities": cards[:8], "next_actions": next_actions(cards), "alerts": alerts(cards, prefs["deadline_lead"])[:8],
            "focus": focus, "documents": doc_summary, "tasks": tasks[:6], "reminders": reminders, "profile_gaps": S.profile_gaps(S.get_profile(user_id)), "today": today()}


def fact_sheet(user_id):
    """The plain-text facts the AI assistant may talk about, built from rows. Document names and categories only: never file contents."""
    ov = overview(user_id)
    cards = W.all_cards(user_id, S.list_opp_rows(user_id, sort="deadline"))
    s = ov["summary"]
    lines = [f"Today: {ov['today']}.", f"Opportunities: {s['total']} total, {s['ready_to_apply']} ready to apply, {s['in_progress']} in progress, "
             f"{s['pending_tasks']} open tasks, {s['upcoming_deadlines']} deadlines in the next 30 days."]
    if not cards:
        lines.append("The user has not added any opportunity yet.")
    for c in cards[:15]:
        lines.append(f"- [{c['id']}] {c['title']} ({c['organization'] or 'no organization'}, {c['category_label']}). Status: {c['status_label']}. Readiness: {c['readiness_label']}. "
                     f"Deadline: {c['deadline_human'] or 'not set'}" + (f" ({_when(c['days_left'])})" if c['days_left'] is not None else "") + ". "
                     f"Eligibility: {c['eligibility']['overall_label']}, {c['eligibility']['verified']} of {c['eligibility']['total']} requirements verified, "
                     f"{c['eligibility']['unmet']} not met, {c['eligibility']['unverified']} unverified. Tasks: {c['progress']['done']} of {c['progress']['total']} done. "
                     f"Documents: {c['documents']['ready']} of {c['documents']['required']} required attached.")
        for r in c["reasons"]:
            lines.append(f"    reason: {r['text']}")
    return "\n".join(lines)
