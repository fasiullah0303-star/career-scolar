import logging
import os
import secrets
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

from flask import Flask, g, render_template, request
from flask_compress import Compress
from werkzeug.middleware.proxy_fix import ProxyFix

from . import countries as C
from . import taxonomy as T
from .db import close_db, connect, query
from .security import THEME_JS, apply_security_headers, check_csrf, csrf_token, current_admin, gtm_container_id
from .utils import _is_local_host, human_date, iso_utc, normalize_site_url, render_text

BASE_DIR = Path(__file__).resolve().parent.parent


class DBErrorHandler(logging.Handler):
    """Stores ERROR log records so the admin can see them under System."""

    def __init__(self, path):
        super().__init__(level=logging.ERROR)
        self.path = path

    def emit(self, record):
        try:
            conn = connect(self.path)
            path = ""
            try:
                path = request.path
            except RuntimeError:
                pass
            conn.execute(
                "INSERT INTO system_errors (level, message, path, created_at) VALUES (?, ?, ?, ?)",
                (record.levelname, self.format(record)[:4000], path, iso_utc()),
            )
            conn.commit()
            conn.close()
        except Exception:  # never let logging break a request
            pass


def load_settings():
    if "settings" not in g:
        g.settings = {r["key"]: r["value"] for r in query("SELECT key, value FROM settings")}
    return g.settings


def create_app(test_config=None):
    app = Flask(__name__, instance_path=str(BASE_DIR / "instance"))
    env_name = os.environ.get("APP_ENV", "development")
    secret = os.environ.get("SECRET_KEY")
    if not secret:
        if env_name == "production":
            raise RuntimeError("SECRET_KEY must be set in production.")
        secret = secrets.token_urlsafe(32)
    site_url = normalize_site_url(os.environ.get("SITE_URL"), env_name)
    # The site is served over https when APP_ENV=production, and also when SITE_URL is a public https address:
    # a live site that only forgot to set APP_ENV must still get Secure cookies and HSTS.
    https_site = env_name == "production" or (site_url.startswith("https://") and not _is_local_host(urlsplit(site_url).hostname))
    app.config.update(
        SECRET_KEY=secret,
        ENV_NAME=env_name,
        HTTPS_SITE=https_site,
        # "allow" (default) or "block": whether AI model-training crawlers (GPTBot, Google-Extended, ClaudeBot) may read
        # the public pages. AI search crawlers are always allowed. See seo.robots_txt.
        AI_TRAINING_CRAWLERS="block" if os.environ.get("AI_TRAINING_CRAWLERS", "").strip().lower() == "block" else "allow",
        DATABASE=os.environ.get("DATABASE_PATH", str(BASE_DIR / "instance" / "career_scholar.db")),
        SITE_URL=site_url,
        # Google Tag Manager container. Set GTM_ID to another container, or to an empty value to switch GTM off.
        GTM_ID=os.environ.get("GTM_ID", "GTM-PD6ZQF8P"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=https_site,
        SESSION_COOKIE_NAME="cs_session",
        # 30 days for student accounts; an admin login is limited to 8 hours in security.current_admin
        PERMANENT_SESSION_LIFETIME=timedelta(days=30),
        MAX_CONTENT_LENGTH=512 * 1024,
        BACKUP_DIR=os.environ.get("BACKUP_DIR", str(BASE_DIR / "backups")),
    )
    # Send HTML, CSS, JS and SVG compressed (brotli or gzip): the 3D hero script is about 500 KB raw, 130 KB gzipped.
    app.config.update(
        COMPRESS_MIMETYPES=["text/html", "text/css", "text/plain", "application/javascript", "text/javascript",
                            "application/json", "application/xml", "image/svg+xml"],
        COMPRESS_ALGORITHM=["br", "gzip"],
        COMPRESS_MIN_SIZE=1024,
    )
    if test_config:
        app.config.update(test_config)
    Compress(app)

    if os.environ.get("TRUST_PROXY", "1") == "1":
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    logging.basicConfig(level=logging.INFO)
    handler = DBErrorHandler(app.config["DATABASE"])
    handler.setFormatter(logging.Formatter("%(message)s"))
    app.logger.addHandler(handler)

    app.teardown_appcontext(close_db)

    def _page_exists(endpoint, args):
        """True when the page behind a matched route really exists (so a redirect never ends in a 404)."""
        from . import growth as GR
        from . import opportunities as O
        from .db import query as q
        if endpoint == "public.scholarship_detail":
            return bool(O.get_by_slug("scholarship", args["slug"]))
        if endpoint == "public.job_detail":
            return bool(O.get_by_slug("job", args["slug"]))
        if endpoint == "public.guide":
            return bool(q("SELECT 1 FROM guides WHERE slug = ? AND status = 'published'", (args["slug"],), one=True))
        if endpoint == "public.country_page":
            return bool(GR.country_from_slug(args["country_slug"]))
        return not endpoint.endswith((".static", ".og_image", ".art")) and not args

    @app.before_request
    def _before():
        # /scholarships/ or /jobs/some-slug/ (trailing slash) is the same page as the version without the slash:
        # send it there with a permanent redirect instead of a 404, but only when that page exists as a route.
        path = request.path
        site = urlsplit(app.config["SITE_URL"])
        if (request.method in ("GET", "HEAD") and site.scheme == "https" and site.hostname and not site.hostname.startswith("www.")
                and (request.host or "").split(":")[0].lower() == "www." + site.hostname):
            # www.<site> reaches this app only once its DNS record and Railway custom domain exist; when it does, it must not
            # become a second copy of every page. One permanent hop to the canonical host, same path and query.
            from flask import redirect as _redirect
            return _redirect(f"{site.scheme}://{site.netloc}{path}" + ("?" + request.query_string.decode() if request.query_string else ""), 301)
        if request.method in ("GET", "HEAD") and len(path) > 1 and path.endswith("/") and not path.startswith("/admin"):
            stripped = path.rstrip("/")
            try:
                endpoint, args = app.url_map.bind("").match(stripped, method=request.method)
            except Exception:
                endpoint = None
            if endpoint and _page_exists(endpoint, args):
                from flask import redirect as _redirect
                target = stripped + ("?" + request.query_string.decode() if request.query_string else "")
                return _redirect(target, 301)
        check_csrf()

    # Static files: URLs built with url_for('static', ...) get ?v=<content hash>, so they can be cached for a year
    # and still update the moment a file changes. Unversioned static URLs (fonts, images named in CSS) get a shorter life.
    _static_versions = {}

    @app.url_defaults
    def _version_static(endpoint, values):
        if endpoint != "static" or "v" in values or not values.get("filename"):
            return
        name = values["filename"]
        full = os.path.join(app.static_folder, name)
        try:
            st = os.stat(full)
        except OSError:
            return
        key = (name, st.st_mtime_ns, st.st_size)
        ver = _static_versions.get(key)
        if ver is None:
            import hashlib
            with open(full, "rb") as fh:
                ver = hashlib.md5(fh.read()).hexdigest()[:10]
            _static_versions[key] = ver
        values["v"] = ver

    @app.after_request
    def _static_cache(response):
        if request.endpoint == "static" and response.status_code in (200, 304):
            if request.args.get("v"):
                response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
            elif request.path.startswith("/static/fonts/"):
                response.headers["Cache-Control"] = "public, max-age=31536000"
            else:
                response.headers["Cache-Control"] = "public, max-age=86400"
        return response

    @app.after_request
    def _html_validators(response):
        """Public HTML pages (and sitemap.xml / robots.txt) get a weak ETag of their own body and `Cache-Control: no-cache`, so a repeat visit or a crawler
        revalidates and receives an empty 304 when nothing changed. `no-cache` means a cache must ask first: nothing is
        served stale, so per-visitor or changing content stays correct. Left alone: admin and API paths, any response that
        sets a cookie, anything that already chose its own Cache-Control (static files, sitemap, images, downloads)."""
        if (request.method in ("GET", "HEAD") and response.status_code == 200
                and response.mimetype in ("text/html", "application/xml", "text/xml", "text/plain")
                and not request.path.startswith(("/admin", "/api/")) and not response.is_streamed
                and "Set-Cookie" not in response.headers and "Cache-Control" not in response.headers):
            import hashlib
            response.set_etag(hashlib.sha256(response.get_data()).hexdigest()[:32], weak=True)
            response.headers["Cache-Control"] = "no-cache"
            response.make_conditional(request)
        return response

    @app.after_request
    def _ai_bot_log(response):
        """One log line per visit by a known AI crawler or assistant: bot name, status and path only (no address, no
        cookies). Search the host's logs for "ai_bot_visit" to see which of them are reaching the site."""
        try:
            agent = (request.headers.get("User-Agent") or "").lower()
            if request.method == "GET" and request.endpoint != "static":
                from .seo import ai_bot_tokens
                bot = next((b for b in ai_bot_tokens() if b in agent), None)
                if bot:
                    app.logger.info("ai_bot_visit bot=%s status=%s path=%s", bot, response.status_code, request.path)
                    from . import visibility
                    # Paths that match no page are counted as one "(no such page)" so made-up addresses cannot fill the table.
                    path = request.path if request.endpoint else "(no such page)"
                    visibility.record("crawler" if response.status_code < 400 else "crawler_error", bot, path)
            if request.method == "GET" and response.status_code == 200 and request.endpoint and not request.endpoint.startswith(("static", "admin.")):
                from . import visibility
                src = visibility.assistant_for(request.headers.get("Referer"), request.args.get("utm_source", ""))
                if src:
                    visibility.record("referral", src, request.path)
        except Exception:  # logging must never break a page
            pass
        return response

    @app.after_request
    def _after(response):
        try:
            settings = load_settings()
        except Exception:
            settings = {}
        try:
            ep = request.endpoint or ""
            if request.method == "GET" and response.status_code == 200 and not ep.startswith(("admin.", "static")) and not request.path.startswith("/api/"):
                from .autoimport import maybe_run_daily
                maybe_run_daily(app, settings)
        except Exception:
            app.logger.exception("Could not start the daily import")
        return apply_security_headers(response, settings)

    @app.context_processor
    def _inject():
        settings = load_settings()
        return dict(
            csrf_token=csrf_token,
            settings=settings,
            site_url=app.config["SITE_URL"],
            T=T,
            C=C,
            current_admin=current_admin,
            render_text=render_text,
            human_date=human_date,
            now_year=iso_utc()[:4],
            alerts_on=_alerts_on(),
            gtm_id=gtm_container_id(),
            theme_js=THEME_JS,
        )

    def _alerts_on():
        from .alerts import smtp_configured
        return smtp_configured()

    app.jinja_env.filters["text"] = render_text
    app.jinja_env.filters["human_date"] = human_date

    from .admin import bp as admin_bp
    from .public import bp as public_bp
    from .matcher.routes import bp as matcher_bp
    from .scholar_ai.routes import bp as scholar_ai_bp
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(matcher_bp)
    app.register_blueprint(scholar_ai_bp)
    from .manager import register as register_manager
    register_manager(app)

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("error.html", code=400, title="Something went wrong with that request",
                               message=getattr(e, "description", "")), 400

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("error.html", code=404, title="We couldn't find that page",
                               message="The link may be old, or the listing may have been removed."), 404

    @app.errorhandler(429)
    def too_many(_e):
        return render_template("error.html", code=429, title="Too many attempts",
                               message="Please wait a few minutes and try again."), 429

    @app.errorhandler(500)
    def server_error(e):
        app.logger.error("500 error: %s", e)
        return render_template("error.html", code=500, title="Something went wrong on our side",
                               message="The problem has been logged. Please try again shortly."), 500

    from .cli import register
    register(app)

    # Database setup, first-start content and first admin (safe with several workers).
    from . import bootstrap
    bootstrap.run(app, C)
    from .persistence import log_startup_warnings
    log_startup_warnings(app)   # production only: a log line when the database or the backups look like they are not on a volume
    return app
