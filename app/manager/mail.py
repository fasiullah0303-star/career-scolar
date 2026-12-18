"""One small helper to send a plain-text email with the SMTP settings the site already uses (see alerts.smtp_configured)."""
import os
import smtplib
from email.message import EmailMessage
from email.utils import make_msgid

from ..alerts import smtp_configured


def available():
    return smtp_configured()


def send(to, subject, text):
    """Send one email. Raises RuntimeError when SMTP is not configured; other errors propagate so the caller can decide."""
    if not smtp_configured():
        raise RuntimeError("Email is not configured on this server.")
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = os.environ["ALERTS_FROM"]
    msg["To"] = to
    msg["Message-ID"] = make_msgid()
    msg.set_content(text)
    server = smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", "587")), timeout=30)
    try:
        server.starttls()
        server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        server.send_message(msg)
    finally:
        try:
            server.quit()
        except Exception:
            pass
