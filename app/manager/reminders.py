"""Email for the reminders a user created in Scholar Manager (in-app reminders need nothing here).

Only reminders that are pending and due today or earlier, for users who turned on email reminders AND confirmed their address, are sent: one email per
user listing them. The send is claimed first (email_sent_at set, only if still empty) and released if sending fails, so overlapping runs never send
twice. Run `flask --app wsgi manager-send-reminders` daily from a cron job. Separate from the anonymous per-scholarship reminders in matcher/reminders.py."""
from ..db import get_db
from ..utils import iso_utc
from . import mail
from .validators import today


def due_by_user():
    rows = get_db().execute(
        "SELECT r.id, r.user_id, r.title, r.remind_at, r.priority, u.email, o.title AS opp FROM mgr_reminders r "
        "JOIN users u ON u.id = r.user_id AND u.status = 'active' AND u.email_verified_at IS NOT NULL "
        "JOIN mgr_preferences p ON p.user_id = r.user_id AND p.email_reminders = 1 "
        "LEFT JOIN mgr_opportunities o ON o.id = r.opportunity_id AND o.user_id = r.user_id "
        "WHERE r.status = 'pending' AND r.email_sent_at IS NULL AND r.remind_at <= ? ORDER BY r.user_id, r.remind_at, r.id", (today(),)).fetchall()
    out = {}
    for r in rows:
        out.setdefault(r["user_id"], {"email": r["email"], "items": []})["items"].append(r)
    return out


def send_due(dry_run=False, echo=print):
    groups = due_by_user()
    if not groups:
        echo("No reminders are due.")
        return 0
    if not dry_run and not mail.available():
        raise RuntimeError("Set SMTP_HOST, SMTP_USER, SMTP_PASSWORD and ALERTS_FROM to send reminder emails. %d user(s) are waiting." % len(groups))
    db, sent = get_db(), 0
    for uid, g in groups.items():
        if dry_run:
            echo(f"would email user {uid}: {len(g['items'])} reminder(s)")
            sent += len(g["items"])
            continue
        claimed = []
        for r in g["items"]:
            if db.execute("UPDATE mgr_reminders SET email_sent_at = ? WHERE id = ? AND email_sent_at IS NULL", (iso_utc(), r["id"])).rowcount:
                claimed.append(r)
        db.commit()
        if not claimed:
            continue
        lines = ["These Scholar Manager reminders are due:", ""]
        for r in claimed:
            lines.append(f"- {r['title']}" + (f" ({r['opp']})" if r["opp"] else "") + f" - {r['remind_at']}" + (" [high priority]" if r["priority"] == "high" else ""))
        lines += ["", "Open Scholar Manager to mark them done. Turn these emails off under Settings."]
        try:
            mail.send(g["email"], f"{len(claimed)} Scholar Manager reminder{'s' if len(claimed) != 1 else ''} due", "\n".join(lines))
            sent += len(claimed)
        except Exception:
            for r in claimed:
                db.execute("UPDATE mgr_reminders SET email_sent_at = NULL WHERE id = ?", (r["id"],))
            db.commit()
            echo(f"Could not email user {uid}; the reminders will be retried.")
    echo(f"{'Would send' if dry_run else 'Sent'} {sent} reminder(s).")
    return sent
