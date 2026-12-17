"""Per-scholarship deadline reminders by email.

No account: a visitor gives an email address, ticks consent, and chooses how many days before the deadline to be reminded. Each reminder
is one row in deadline_reminders and is sent at most once: the send is CLAIMED (sent_at set) before the email goes out and released only
if sending fails, so two overlapping runs can never email the same reminder twice. Without SMTP settings nothing is sent and the
command says so instead of failing. Every email has a one-click unsubscribe link."""
import hashlib
import hmac
import os
import re
import smtplib
from datetime import timedelta
from email.message import EmailMessage
from email.utils import make_msgid

from flask import current_app

from .. import opportunities as O
from ..alerts import _esc, smtp_configured
from ..db import execute, get_db, query
from ..utils import iso_utc, utcnow

DAYS = (1, 3, 7, 14, 30)
EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,255}\.[^@\s]{2,}$")
MAX_PER_EMAIL = 50


def token(rid, email):
    key = current_app.config["SECRET_KEY"].encode("utf-8")
    return f"{rid}-" + hmac.new(key, f"reminder|{rid}|{email.lower()}".encode("utf-8"), hashlib.sha256).hexdigest()[:24]


def from_token(tok):
    rid, _, sig = (tok or "").partition("-")
    if not rid.isdigit() or not sig:
        return None
    row = query("SELECT * FROM deadline_reminders WHERE id = ?", (int(rid),), one=True)
    return row if row and hmac.compare_digest(token(row["id"], row["email"]), tok) else None


def add(email, opp_id, days_before):
    """(ok, message). The scholarship must exist, be published and still have an upcoming deadline."""
    email = (email or "").strip().lower()
    if not EMAIL_RE.match(email) or len(email) > 254:
        return False, "Please enter a valid email address."
    if days_before not in DAYS:
        return False, "Choose how many days before the deadline."
    row = query("SELECT * FROM opportunities WHERE id = ? AND kind = 'scholarship' AND status = 'published'", (opp_id,), one=True)
    if not row or not row["deadline_utc"] or row["deadline_utc"] <= iso_utc():
        return False, "This scholarship has no upcoming deadline to remind you about."
    if query("SELECT COUNT(*) n FROM deadline_reminders WHERE email = ? AND sent_at IS NULL", (email,), one=True)["n"] >= MAX_PER_EMAIL:
        return False, "That is the most reminders one email address can have."
    get_db().execute("INSERT OR IGNORE INTO deadline_reminders (email, opportunity_id, days_before, consent_at, created_at) VALUES (?, ?, ?, ?, ?)",
                     (email, opp_id, days_before, iso_utc(), iso_utc()))
    get_db().commit()
    return True, "Reminder set. We will email you once, %d day%s before the deadline." % (days_before, "" if days_before == 1 else "s")


def due(now=None):
    now = now or utcnow()
    rows = query("SELECT r.*, o.deadline_utc FROM deadline_reminders r JOIN opportunities o ON o.id = r.opportunity_id "
                 "WHERE r.sent_at IS NULL AND o.status = 'published' AND o.deadline_utc IS NOT NULL AND o.deadline_utc > ? ORDER BY o.deadline_utc, r.id",
                 (iso_utc(now),))
    out = []
    for r in rows:
        if r["deadline_utc"] <= iso_utc(now + timedelta(days=r["days_before"])):
            out.append(r)
    return out


def _message(row, opp, site):
    unsub = f"{site}/scholarship-matcher/reminders/{token(row['id'], row['email'])}"
    left = opp["days_left"]
    when = "today" if left == 0 else "in %d day%s" % (left, "" if left == 1 else "s")
    link = opp["application_url"] or opp["official_source_url"] or ""
    text = (f"Reminder: the deadline for {opp['title']} is {opp['deadline_human']} ({when}).\n\n"
            f"Check the requirements and apply on the official website: {link or site + opp['path']}\n"
            f"Details on Scholar Career: {site}{opp['path']}\n\nUnsubscribe: {unsub}\n")
    html = (f'<div style="font-family:Arial,sans-serif;color:#14213D;max-width:600px"><h2 style="margin:0 0 8px">Deadline reminder</h2>'
            f'<p><strong>{_esc(opp["title"])}</strong> closes on {_esc(opp["deadline_human"])} ({_esc(when)}).</p>'
            f'<p><a href="{_esc(link or site + opp["path"])}">Apply on the official website</a> · <a href="{_esc(site + opp["path"])}">Details</a></p>'
            f'<p style="color:#64748B;font-size:12px">You asked for this one reminder. <a href="{_esc(unsub)}">Unsubscribe</a></p></div>')
    msg = EmailMessage()
    msg["Subject"] = f"Deadline {when}: {opp['title'][:80]}"
    msg["From"] = os.environ["ALERTS_FROM"]
    msg["To"] = row["email"]
    msg["Message-ID"] = make_msgid()
    msg["List-Unsubscribe"] = f"<{unsub}>"
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")
    return msg


def send_due(dry_run=False, echo=print):
    """Send every reminder that has come due. Returns the number sent (or that would be sent)."""
    site = current_app.config["SITE_URL"]
    _cleanup()
    rows = due()
    if not rows:
        echo("No reminders are due.")
        return 0
    if not dry_run and not smtp_configured():
        raise RuntimeError("Set SMTP_HOST, SMTP_USER, SMTP_PASSWORD and ALERTS_FROM to send reminder emails. %d reminder(s) are waiting." % len(rows))
    sent, server = 0, None
    try:
        if not dry_run:
            server = smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", "587")), timeout=30)
            server.starttls()
            server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        for r in rows:
            if dry_run:
                echo(f"would send a reminder for scholarship {r['opportunity_id']} ({r['days_before']} days before)")
                sent += 1
                continue
            db = get_db()
            claimed = db.execute("UPDATE deadline_reminders SET sent_at = ? WHERE id = ? AND sent_at IS NULL", (iso_utc(), r["id"])).rowcount
            db.commit()
            if not claimed:                                  # another run took it
                continue
            opp = O.enrich(query("SELECT * FROM opportunities WHERE id = ?", (r["opportunity_id"],), one=True), light=True)
            try:
                server.send_message(_message(r, opp, site))
                sent += 1
            except Exception:                                # release the claim so the next run retries
                db.execute("UPDATE deadline_reminders SET sent_at = NULL WHERE id = ?", (r["id"],))
                db.commit()
                echo(f"Could not send reminder {r['id']}; it will be retried.")
    finally:
        if server:
            try:
                server.quit()
            except Exception:
                pass
    echo(f"{'Would send' if dry_run else 'Sent'} {sent} reminder email(s).")
    return sent


def _cleanup():
    """Reminders for a deadline that passed more than a week ago are of no use: the email address is not kept."""
    execute("DELETE FROM deadline_reminders WHERE opportunity_id IN (SELECT id FROM opportunities WHERE deadline_utc < ?)",
            (iso_utc(utcnow() - timedelta(days=7)),))
