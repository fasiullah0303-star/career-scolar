"""CSRF protection, rate limiting, admin sessions and security headers."""

import hmac
import os
import re
import secrets
from datetime import timedelta
from functools import wraps

from flask import abort, current_app, g, redirect, request, session, url_for

from .db import execute, query
from .utils import iso_utc, utcnow

# ---------------------------------------------------------------- CSRF

def csrf_token():
    token = session.get("_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf"] = token
    return token


def check_csrf():
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return   # every state-changing method (POST, PUT, PATCH, DELETE) needs the token
    # The header first: a script that sends it (the Manager's uploads) never makes the server parse a large body just to find the token.
    sent = request.headers.get("X-CSRF-Token", "") or request.form.get("_csrf", "")
    expected = session.get("_csrf", "")
    if not expected or not hmac.compare_digest(sent, expected):
        abort(400, description="Your form session expired. Please reload the page and try again.")


# ---------------------------------------------------------------- rate limiting

def client_ip():
    # Behind a trusted proxy (Render, Railway, Nginx) ProxyFix sets remote_addr.
    return request.remote_addr or "unknown"


def rate_limited(bucket, limit, window_minutes, record=True):
    """True when this IP has used up `limit` actions in the window."""
    ip = client_ip()
    since = iso_utc(utcnow() - timedelta(minutes=window_minutes))
    row = query(
        "SELECT COUNT(*) AS n FROM rate_events WHERE bucket = ? AND ip = ? AND at >= ?",
        (bucket, ip, since), one=True,
    )
    if row["n"] >= limit:
        return True
    if record:
        execute("INSERT INTO rate_events (bucket, ip, at) VALUES (?, ?, ?)", (bucket, ip, iso_utc()))
    return False


def prune_rate_events():
    execute("DELETE FROM rate_events WHERE at < ?", (iso_utc(utcnow() - timedelta(days=2)),))


# ---------------------------------------------------------------- admin auth

ADMIN_SESSION_HOURS = 8


def current_admin():
    if "admin" in g:
        return g.admin
    admin_id = session.get("admin_id")
    # The session cookie lives long enough for student accounts (30 days); an admin login still ends after ADMIN_SESSION_HOURS.
    if admin_id and utcnow().timestamp() - float(session.get("admin_at") or 0) > ADMIN_SESSION_HOURS * 3600:
        admin_id = None
    g.admin = query("SELECT id, email FROM admin_users WHERE id = ?", (admin_id,), one=True) if admin_id else None
    return g.admin


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_admin():
            return redirect(url_for("admin.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def audit(action, entity, entity_id=None, detail=""):
    admin = current_admin()
    execute(
        "INSERT INTO audit_log (admin_id, action, entity, entity_id, detail, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (admin["id"] if admin else None, action, entity, entity_id, detail[:500], iso_utc()),
    )


# ---------------------------------------------------------------- Google Tag Manager

GTM_ID_RE = re.compile(r"^GTM-[A-Z0-9]{4,12}$")


def gtm_container_id():
    """The Google Tag Manager container ID, or "" when GTM is switched off.

    Set with the GTM_ID environment variable; an empty GTM_ID turns GTM off. A value
    that is not shaped like GTM-XXXXXXX is ignored, so it can never be written into a page.
    """
    value = (current_app.config.get("GTM_ID") or "").strip()
    return value if GTM_ID_RE.match(value) else ""


# ---------------------------------------------------------------- headers

def _load_theme_snippet():
    """The tiny day/night theme script, inlined in <head> (saves a blocking request). Its SHA-256 goes into the CSP."""
    import base64
    import hashlib
    import re
    path = os.path.join(os.path.dirname(__file__), "static", "js", "theme.js")
    try:
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
    except OSError:
        return "", ""
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S).strip()
    digest = base64.b64encode(hashlib.sha256(src.encode("utf-8")).digest()).decode()
    return src, "'sha256-%s'" % digest


THEME_JS, THEME_JS_HASH = _load_theme_snippet()


MONETAG_HOST = "https://5gvci.com"                      # Monetag Push tag (zone 12532599, base.html)
MONETAG_ONCLICK_HOST = "https://al5sm.com"                # Monetag OnClick tag (zone 12533123, base.html)
# SHA-256 of the small inline snippet in base.html that adds the OnClick tag (the exact text between <script> and </script>).
MONETAG_ONCLICK_SNIPPET_HASH = "'sha256-R3ojXjTyka7I5n3ioe9MaV4Hc0r/ooYHI2EHKyp33VQ='"
MONETAG_ONCLICK_API_HOST = "https://255md.com"            # where the OnClick tag asks which ad to open (seen in the browser console)
MONETAG_VIGNETTE_HOST = "https://n6wxm.com"               # Monetag Vignette tag (zone 12533595, base.html)
MONETAG_VIGNETTE_SNIPPET_HASH = "'sha256-lv/0/4s/WFkzI+T0veRngjVUAIyEHKJweA9q+IUV7DQ='"             # the inline snippet in base.html that adds the Vignette tag
MONETAG_VIGNETTE_API_HOST = "https://ldrws.com"           # where the Vignette tag asks which ad to show (seen in the browser console)
MONETAG_MULTITAG_SCRIPT_HOSTS = ["https://quge5.com", "https://auqot.com", "https://ekhay.com", "https://b3mny.com"]   # Multitag (zone 325929) and the format scripts it loads
MONETAG_MULTITAG_CONNECT_HOSTS = ["https://quge5.com", "https://6opo.com", "https://auqot.com", "https://jmosl.com", "https://094kk.com"]   # seen in the browser console
MONETAG_INPAGE_HOST = "https://nap5k.com"                 # Monetag In-Page Push tag (zone 12533756, base.html)
MONETAG_INPAGE_SNIPPET_HASH = "'sha256-4XDQ/dkjmbYMxaoTAIfUFfctTeVG4Et16XCQndLzKHk='"               # the inline snippet in base.html that adds the In-Page Push tag
MONETAG_INPAGE_API_HOST = "https://jhnwr.com"             # where the In-Page Push tag asks which ad to show (seen in the browser console)
MONETAG_PIXEL_HOST = "https://my.rtmark.net"            # Monetag's visitor-id request (gid.js), made by its tag with fetch()
# The Monetag tag writes its whole engine into the page as ONE inline script. Instead of allowing 'unsafe-inline' (which
# would let any injected script run), only that exact script is allowed, by its SHA-256 hash. The hash belongs to Monetag's
# universal.min.js v3.1.647: if Monetag ships a new version the browser console shows a new hash to put here.
MONETAG_INLINE_HASH = "'sha256-qZXLOaBiOd3D4Ypi84lO7EtsJFzqaGjAIHGiXgA/hDM='"


def content_security_policy(settings, gtm_id=""):
    """The Content-Security-Policy header. Google Tag Manager is loaded by /static/js/site.js only after the visitor
    allows analytics, so no inline script and no frame is needed for it: only the hosts the loaded tags talk to."""
    script = ["'self'"] + ([THEME_JS_HASH] if THEME_JS_HASH else [])
    connect = ["'self'"]
    img = ["'self'", "data:"]
    frame = ["'none'"]
    style = ["'self'", "https://fonts.googleapis.com"]
    script += MONETAG_MULTITAG_SCRIPT_HOSTS + [MONETAG_INLINE_HASH, MONETAG_ONCLICK_HOST, MONETAG_ONCLICK_SNIPPET_HASH, MONETAG_VIGNETTE_HOST, MONETAG_VIGNETTE_SNIPPET_HASH, MONETAG_INPAGE_HOST, MONETAG_INPAGE_SNIPPET_HASH]               # Monetag tags (base.html)
    connect += MONETAG_MULTITAG_CONNECT_HOSTS + [MONETAG_PIXEL_HOST, MONETAG_ONCLICK_API_HOST, MONETAG_VIGNETTE_API_HOST, MONETAG_INPAGE_API_HOST]
    if gtm_id or settings.get("ga_measurement_id"):
        script += ["https://www.googletagmanager.com"]
        connect += ["https://*.google-analytics.com", "https://*.analytics.google.com", "https://www.googletagmanager.com"]
        img += ["https://*.google-analytics.com", "https://www.googletagmanager.com"]
    if settings.get("adsense_publisher_id"):
        script += ["https://pagead2.googlesyndication.com", "https://*.googlesyndication.com", "https://*.google.com", "https://*.gstatic.com", "https://*.doubleclick.net", "https://*.adtrafficquality.google"]
        connect += ["https://*.googlesyndication.com", "https://*.google.com", "https://*.doubleclick.net", "https://*.adtrafficquality.google"]
        img += ["https:"]
        style.append("'unsafe-inline'")  # AdSense injects inline styles
        frame = ["https://*.googlesyndication.com", "https://*.doubleclick.net", "https://*.google.com", "https://*.adtrafficquality.google"]
    return "; ".join([
        "default-src 'self'",
        "script-src " + " ".join(script),
        "style-src " + " ".join(style),
        "font-src 'self' https://fonts.gstatic.com",
        "img-src " + " ".join(img),
        "connect-src " + " ".join(connect),
        "frame-src " + " ".join(frame),
        "frame-ancestors 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "object-src 'none'",
    ])


def apply_security_headers(response, settings):
    gtm_id = gtm_container_id()
    response.headers.setdefault("Content-Security-Policy", content_security_policy(settings, gtm_id))
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
    if current_app.config.get("ENV_NAME") == "production":
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    elif current_app.config.get("HTTPS_SITE"):
        # SITE_URL is a public https address but APP_ENV was not set: HSTS for this host only, no subdomains.
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000")
    if request.path.startswith("/admin"):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
    return response
