"""The Scholar Manager pages. Each page is a server-rendered shell (navigation, headings, empty-state text) that the page's script fills with the
user's own data from the JSON API. Private pages: never indexed, never cached."""
from flask import Blueprint, abort, current_app, make_response, render_template

from .. import countries as C
from ..matcher.validators import DEGREE_OPTIONS
from . import config as K
from . import eligibility as E
from . import mail
from . import service as S
from .auth import current_user, login_required, uid

bp = Blueprint("manager", __name__, url_prefix="/scholar-manager")

# key, endpoint, label, icon (icons exist in templates/_icons.html)
NAV = (("overview", "manager.overview", "Overview", "home"), ("opportunities", "manager.opportunities", "My Opportunities", "briefcase"),
       ("eligibility", "manager.eligibility", "Eligibility Check", "shield"), ("documents", "manager.documents", "Documents Vault", "file"),
       ("checklist", "manager.checklist", "Smart Checklist", "list"), ("reminders", "manager.reminders", "Deadlines & Reminders", "bell"),
       ("timeline", "manager.timeline", "Application Timeline", "clock"), ("assistant", "manager.assistant", "AI Assistant", "bulb"),
       ("settings", "manager.settings", "Settings", "sliders"))
TITLES = {k: label for k, _e, label, _i in NAV}
# The three screens a student actually needs, in plain words. Everything else sits under "More" in the side menu.
SIMPLE = (("opportunities", "My list"), ("checklist", "To do"), ("eligibility", "My profile"))
SIMPLE_KEYS = {k for k, _l in SIMPLE}


def _page(section, template=None, **ctx):
    from ..public import page_meta
    title = TITLES.get(section, "Scholar Manager")
    html = render_template(template or f"manager/{section}.html", section=section, nav=NAV, simple=SIMPLE, more=[n for n in NAV if n[0] not in SIMPLE_KEYS], user=current_user(), categories=K.CATEGORIES, statuses=K.STATUSES,
                           meta=page_meta(f"{title} | Scholar Manager", "Be Ready. Apply Smart. Achieve More.", noindex=True),
                           local_mode=current_app.config.get("MANAGER_MODE") == "local", **ctx)
    resp = make_response(html)
    resp.headers["Cache-Control"] = "private, no-store"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@bp.get("/csrf")
def csrf():
    """A form token for the one-click "Add to Scholar Manager" button on public pages (those pages are cached and carry no token of their own).
    Local mode only; the answer is never cached, and another site cannot read it (no CORS headers)."""
    from ..security import csrf_token
    if current_app.config.get("MANAGER_MODE") != "local":
        abort(404)
    resp = make_response({"token": csrf_token()})
    resp.headers["Cache-Control"] = "private, no-store"
    resp.headers["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@bp.route("")
@login_required
def home():
    # Screen 1 of 3: the Manager opens straight on the student's own list.
    return _page("opportunities", countries=C.ordered(), doc_categories=K.DOC_CATEGORIES)


@bp.route("/overview")
@login_required
def overview():
    return _page("overview")


@bp.route("/opportunities")
@login_required
def opportunities():
    return _page("opportunities", countries=C.ordered(), doc_categories=K.DOC_CATEGORIES)


@bp.route("/opportunities/<int:oid>")
@login_required
def opportunity(oid):
    # Local mode: the workspace is in the browser, not on the server, so the page cannot know whether the record exists. The page script asks
    # for it and shows "Opportunity not found" when it does not.
    if current_app.config.get("MANAGER_MODE") != "local" and not S.opp_row(uid(), oid):
        abort(404)
    return _page("opportunities", "manager/opportunity.html", oid=oid, countries=C.ordered(), doc_categories=K.DOC_CATEGORIES, kinds=K.REQUIREMENT_KINDS,
                 edu_levels=E.EDU_LEVELS, lang_tests=E.LANG_TESTS, reminder_kinds=K.REMINDER_KINDS)


@bp.route("/eligibility")
@login_required
def eligibility():
    return _page("eligibility", degrees=DEGREE_OPTIONS, countries=C.ordered())


@bp.route("/documents")
@login_required
def documents():
    return _page("documents", doc_categories=K.DOC_CATEGORIES)


@bp.route("/checklist")
@login_required
def checklist():
    return _page("checklist")


@bp.route("/reminders")
@login_required
def reminders():
    return _page("reminders", reminder_kinds=K.REMINDER_KINDS)


@bp.route("/timeline")
@login_required
def timeline():
    return _page("timeline")


@bp.route("/assistant")
@login_required
def assistant():
    from . import assistant as AS
    return _page("assistant", ai_ready=AS.ai_available())


@bp.route("/settings")
@login_required
def settings():
    return _page("settings", email_ready=mail.available())
