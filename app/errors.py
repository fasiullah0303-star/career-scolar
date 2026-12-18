"""Branded error pages for the application.

What this module can and cannot do
  * It answers errors the *application* produces or catches: 400, 403, 404, 405, 413, 429, 500, 503 (and 502/504 when the app itself
    raises them). The page is standalone: it needs no database, no site settings, no analytics and no session, so it still renders when
    the database is the thing that failed. If even that fails, a hardcoded page is sent.
  * It cannot replace Railway's own "Application failed to respond" page. That page is produced by Railway's edge when this process is not
    reachable at all (crashed, still starting, worker killed). It is handled at the edge instead: see docs/error-pages.md.

Nothing technical reaches the visitor. The traceback goes to the log with a short reference (SC-XXXXXXXX) that the visitor can quote.
"""
import os
import secrets
import sqlite3
from pathlib import Path

from flask import current_app, jsonify, make_response, request
from werkzeug.exceptions import HTTPException

# Only messages written by our own code may be shown from an exception. Everything else uses the text below.
SAFE_DESCRIPTIONS = {"Your form session expired. Please reload the page and try again."}

PAGES = {
    400: ("Something went wrong with that request", "The page may have expired. Reload it and try again.", "reload"),
    403: ("You don't have access to this page", "If you think this is a mistake, go back to the home page and try again.", None),
    404: ("We couldn't find that page", "The link may be old, mistyped, or the listing may have been removed.", None),
    405: ("That action isn't available here", "Please go back and use the buttons on the page.", None),
    408: ("That took too long", "Your connection may have dropped. Please try again.", "reload"),
    413: ("That upload is too large", "Please choose a smaller file and try again.", None),
    429: ("Too many attempts", "Please wait a few minutes and try again.", "reload"),
    500: ("Something went wrong on our side", "It's not you. We've logged the problem and are looking into it. Please try again shortly.", "reload"),
    502: ("We couldn't reach part of our service", "This is usually brief. Please try again in a moment.", "reload"),
    503: ("We'll be right back", "Scholar Career is briefly unavailable. Your saved data is safe. Please try again in a few minutes.", "reload"),
    504: ("That took longer than expected", "The service is busy. Please try again in a moment.", "reload"),
}
RETRY_AFTER = {429: 60, 502: 15, 503: 30, 504: 15}

# Server-side failures of the database that mean "come back shortly", not "there is a bug".
_DB_UNAVAILABLE = ("locked", "unable to open", "disk i/o", "readonly", "no space", "disk is full", "busy")

# Last resort: written without the database, templates or static files. It styles itself (this response carries its own CSP).
_FALLBACK = (
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<meta name="robots" content="noindex"><title>Scholar Career: please try again</title><style>'
    'body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0B1220;color:#fff;font-family:system-ui,Segoe UI,Arial,sans-serif;text-align:center;padding:24px}'
    'main{max-width:30rem}h1{font-size:1.7rem;margin:.4em 0}p{color:#C7D2EA;line-height:1.6}'
    'a{display:inline-block;margin:6px;padding:12px 22px;border-radius:12px;background:#1769FF;color:#fff;text-decoration:none;font-weight:700}'
    'a.g{background:transparent;border:1px solid #3B4B70}b{color:#FFC247;letter-spacing:.12em;font-size:.8rem}</style></head><body><main>'
    '<b>SCHOLAR CAREER</b><h1>Something went wrong on our side</h1><p>It&rsquo;s not you. Please try again in a moment.</p>'
    '<a href="/">Back to Home</a><a class="g" href="javascript:location.reload()">Try Again</a></main></body></html>'
)
_FALLBACK_CSP = "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"


def reference():
    return "SC-" + secrets.token_hex(4).upper()


def wants_json():
    """API calls (and scripts that ask for JSON) get JSON, so existing front-end code keeps reading `error`."""
    if "/api/" in request.path + "/":
        return True
    best = request.accept_mimetypes.best_match(["text/html", "application/json"])
    return best == "application/json" and request.accept_mimetypes[best] > request.accept_mimetypes["text/html"]


def maintenance_on():
    """MAINTENANCE_MODE=1 in the host's variables, or a file named `maintenance` next to the database (switch it with `touch`/`rm`, no redeploy)."""
    if os.environ.get("MAINTENANCE_MODE", "").strip().lower() in ("1", "true", "yes", "on"):
        return True
    try:
        return (Path(current_app.config["DATABASE"]).parent / "maintenance").exists()
    except Exception:
        return False


def _consent_context(status):
    """Cookie-banner and analytics switches for client errors (404 and friends), so those pages behave like every other page of the site:
    analytics only after the visitor agrees. Never used for 5xx or maintenance: those pages must not touch the database or Google at all."""
    if status >= 500:
        return {}
    try:
        from . import load_settings
        from .security import gtm_container_id
        return dict(consent_on=True, settings=load_settings(), gtm_id=gtm_container_id())
    except Exception:       # settings unreadable: show the plain page, never fail while reporting an error
        return {}


def _build(status, ref, message=None):
    title, text, action = PAGES.get(status) or PAGES[500 if status >= 500 else 400]
    text = message or text
    if wants_json():
        resp = jsonify(error=title if message is None else message, code=status, reference=ref)
        resp.status_code = status
    else:
        try:
            tpl = current_app.jinja_env.get_template("errors/page.html")   # rendered directly: no context processors, so no database access
            html = tpl.render(code=status, title=title, message=text, reference=ref if status >= 500 else "", action=action,
                              notfound=status == 404, maintenance=status == 503, **_consent_context(status))
            resp = make_response(html, status)
            resp.headers["Content-Type"] = "text/html; charset=utf-8"
        except Exception:
            current_app.logger.exception("error page could not be rendered (ref %s)", ref)
            resp = make_response(_FALLBACK, status)
            resp.headers["Content-Type"] = "text/html; charset=utf-8"
            resp.headers["Content-Security-Policy"] = _FALLBACK_CSP
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    resp.headers["X-App-Error"] = "1"      # marks "this error came from the app itself", so an edge fallback (docs/edge) leaves it alone
    if status in RETRY_AFTER:
        resp.headers["Retry-After"] = str(RETRY_AFTER[status])
    return resp


def _is_db_unavailable(exc):
    if not isinstance(exc, sqlite3.Error):
        return False
    return any(s in str(exc).lower() for s in _DB_UNAVAILABLE)


def register(app):
    @app.errorhandler(HTTPException)
    def http_error(e):
        status = e.code or 500
        ref = reference()
        if status >= 500:
            app.logger.error("HTTP %s ref=%s %s %s", status, ref, request.method, request.path)
        desc = getattr(e, "description", "")
        return _build(status, ref, desc if desc in SAFE_DESCRIPTIONS else None)

    @app.errorhandler(Exception)
    def unhandled(e):
        ref = reference()
        unavailable = _is_db_unavailable(e)
        status = 503 if unavailable else 500
        # The full traceback stays in the server log. The visitor only ever sees the reference.
        app.logger.error("%s ref=%s %s %s: %s", status, ref, request.method, request.path, type(e).__name__, exc_info=e)
        return _build(status, ref)

    @app.before_request
    def maintenance():
        if request.path in ("/healthz", "/readyz") or request.path.startswith(("/static/", "/admin")):
            return None            # health checks and the admin area stay reachable so you can switch maintenance off and check the site
        if maintenance_on():
            return _build(503, reference())
        return None

    @app.get("/healthz")
    def healthz():
        """Liveness: the process is up. No database, no template, so it answers even while the database is unavailable."""
        resp = make_response("ok", 200)
        resp.headers["Content-Type"] = "text/plain; charset=utf-8"
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/readyz")
    def readyz():
        """Readiness: the database answers. Use for monitoring; use /healthz for the host's restart check."""
        from .db import query
        try:
            query("SELECT 1")
            code, body = 200, "ready"
        except Exception:
            code, body = 503, "not ready"
        resp = make_response(body, code)
        resp.headers["Content-Type"] = "text/plain; charset=utf-8"
        resp.headers["Cache-Control"] = "no-store"
        return resp
