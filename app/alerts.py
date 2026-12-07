"""Weekly email alerts: new opportunities for each subscriber, sent over SMTP.

Configure with environment variables (any SMTP provider works, e.g. Brevo, Mailgun, Zoho, Gmail SMTP):
  SMTP_HOST, SMTP_PORT (default 587), SMTP_USER, SMTP_PASSWORD, ALERTS_FROM ("Scholar Career <alerts@yourdomain>")
Then run `flask --app wsgi send-alerts` once a week (Railway: a cron service with that command).
Every email has a one-click unsubscribe link; nothing is sent without SMTP settings.
"""
import hashlib
import hmac
import os
import smtplib
from datetime import timedelta
from email.message import EmailMessage
from email.utils import formataddr, make_msgid

from flask import current_app

from . import opportunities as O
from .db import execute, query
from .utils import iso_utc, parse_date, utcnow


def smtp_configured():
    return all(os.environ.get(k) for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "ALERTS_FROM"))


def unsubscribe_token(sub_id, email):
    key = current_app.config["SECRET_KEY"].encode("utf-8")
    sig = hmac.new(key, f"unsub|{sub_id}|{email.lower()}".encode("utf-8"), hashlib.sha256).hexdigest()[:24]
    return f"{sub_id}-{sig}"


def subscriber_from_token(token):
    sub_id, _, sig = (token or "").partition("-")
    if not sub_id.isdigit() or not sig:
        return None
    row = query("SELECT * FROM subscribers WHERE id = ?", (int(sub_id),), one=True)
    if not row or not hmac.compare_digest(unsubscribe_token(row["id"], row["email"]), token):
        return None
    return row


def new_items_since(since_iso):
    rows = query("SELECT * FROM opportunities WHERE status = 'published' AND created_at >= ? "
                 "AND (deadline_utc IS NULL OR deadline_utc >= ?) ORDER BY CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc ASC",
                 (since_iso, iso_utc()))
    return [O.enrich(r) for r in rows]


def _render(items, unsub_url, site):
    lines = ["New opportunities on Scholar Career this week:", ""]
    html = ['<div style="font-family:Arial,sans-serif;color:#14213D;max-width:600px">',
            '<h2 style="color:#10233F;margin:0 0 6px">New opportunities this week</h2>',
            '<p style="color:#64748B;margin:0 0 18px">Each one links to its official source. Always confirm details before you apply.</p>']
    for o in items:
        dl = f"Deadline {o['deadline_human']}" if o["deadline_human"] else ("Rolling" if o["rolling"] else "Deadline not announced")
        where = o["country_name"] or "Worldwide"
        lines += [f"- {o['title']}", f"  {o['organization']} · {where} · {dl}", f"  {site}{o['path']}", ""]
        html.append(f'<div style="border:1px solid #E2E8F0;border-radius:10px;padding:12px 14px;margin:0 0 10px">'
                    f'<a href="{site}{o["path"]}" style="color:#10233F;font-weight:bold;text-decoration:none">{_esc(o["title"])}</a>'
                    f'<div style="color:#64748B;font-size:13px;margin-top:4px">{_esc(o["organization"])} · {_esc(where)} · {_esc(dl)}</div></div>')
    lines += ["", f"Unsubscribe: {unsub_url}"]
    html.append(f'<p style="color:#64748B;font-size:12px;margin-top:18px">You get this because you joined the alert list on Scholar Career. '
                f'<a href="{unsub_url}" style="color:#047857">Unsubscribe</a></p></div>')
    return "\n".join(lines), "".join(html)


def _esc(t):
    return (t or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def send_weekly(dry_run=False, echo=print):
    """Send each subscriber the new opportunities that match their interests. Returns (sent, items)."""
    site = current_app.config["SITE_URL"]
    last = query("SELECT sent_at FROM alert_sends ORDER BY id DESC LIMIT 1", one=True)
    since = last["sent_at"] if last else iso_utc(utcnow() - timedelta(days=7))
    items = new_items_since(since)
    if not items:
        echo("No new opportunities since the last alert. Nothing sent.")
        return 0, 0
    if not dry_run and not smtp_configured():
        raise RuntimeError("Set SMTP_HOST, SMTP_USER, SMTP_PASSWORD and ALERTS_FROM to send emails.")
    subs = query("SELECT * FROM subscribers ORDER BY id")
    sent = 0
    server = None
    try:
        if not dry_run:
            server = smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", "587")), timeout=30)
            server.starttls()
            server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        for s in subs:
            wants = set((s["interests"] or "scholarship,job").split(",")) or {"scholarship", "job"}
            mine = [o for o in items if o["kind"] in wants]
            if not mine:
                continue
            unsub = f"{site}/unsubscribe/{unsubscribe_token(s['id'], s['email'])}"
            text, html = _render(mine[:20], unsub, site)
            if dry_run:
                echo(f"would send {len(mine)} items to {s['email']}")
            else:
                msg = EmailMessage()
                msg["Subject"] = f"{len(mine)} new opportunit{'y' if len(mine) == 1 else 'ies'} on Scholar Career"
                msg["From"] = os.environ["ALERTS_FROM"]
                msg["To"] = s["email"]
                msg["Message-ID"] = make_msgid()
                msg["List-Unsubscribe"] = f"<{unsub}>"
                msg.set_content(text)
                msg.add_alternative(html, subtype="html")
                server.send_message(msg)
            sent += 1
    finally:
        if server:
            server.quit()
    if not dry_run:
        execute("INSERT INTO alert_sends (sent_at, recipients, items) VALUES (?, ?, ?)", (iso_utc(), sent, len(items)))
    echo(f"{'Would send' if dry_run else 'Sent'} {sent} emails covering {len(items)} new opportunities.")
    return sent, len(items)


def readiness(settings, site_url):
    """AdSense and growth readiness checks, all computed from real data."""
    now = iso_utc()
    open_n = query("SELECT COUNT(*) n FROM opportunities WHERE status='published' AND (deadline_utc IS NULL OR deadline_utc >= ?)", (now,), one=True)["n"]
    value_n = query("SELECT COUNT(*) n FROM opportunities WHERE status='published' AND (deadline_utc IS NULL OR deadline_utc >= ?) "
                    "AND (applicant_notes != '' OR faq != '')", (now,), one=True)["n"]
    guides = query("SELECT body FROM guides WHERE status='published'")
    long_guides = sum(1 for g in guides if len((g["body"] or "").split()) >= 800)
    soon = query("SELECT COUNT(*) n FROM opportunities WHERE status='published' AND deadline_utc >= ? AND deadline_utc <= ?",
                 (now, iso_utc(utcnow() + timedelta(days=14))), one=True)["n"]
    custom_domain = not any(h in site_url for h in ("railway.app", "localhost", "127.0.0.1", "example.org"))
    checks = [
        ("Custom domain in SITE_URL", custom_domain, "Buy a domain, add it in Railway (Settings, Networking) and set SITE_URL to it."),
        ("Owner name, email and address filled in", bool(settings.get("owner_name") and settings.get("contact_email")), "Settings: owner name and public contact email (address recommended)."),
        ("Editor name and bio", bool(settings.get("editor_name") and settings.get("editor_bio")), "Settings: a real person responsible for the content builds trust with readers and reviewers."),
        ("Google Search Console connected", bool(settings.get("search_console_token")), "Add the verification token in Settings, then submit /sitemap.xml in Search Console."),
        (f"At least 60 open listings (now {open_n})", open_n >= 60, "Add listings every week; aim for 100+ before applying."),
        (f"Half of open listings have notes or FAQs (now {value_n} of {open_n})", open_n > 0 and value_n * 2 >= open_n, "Original notes and FAQs are what make a listing more than a copy of the official page."),
        (f"At least 30 guides of 800+ words (now {long_guides} of {len(guides)})", long_guides >= 30, "Write or expand guides; long, specific guides attract search traffic."),
        (f"Listings closing in the next 14 days: {soon}", soon <= max(5, open_n // 3), "Many listings close soon; add new ones so the site doesn't empty out."),
        ("Email alerts can be sent", smtp_configured(), "Set SMTP_HOST, SMTP_USER, SMTP_PASSWORD and ALERTS_FROM, then schedule send-alerts weekly."),
        ("WhatsApp channel linked", bool(settings.get("whatsapp_url")), "Create a WhatsApp channel and add its link in Settings."),
    ]
    return checks
