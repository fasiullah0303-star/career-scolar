"""Pages and JSON endpoints of the Smart Scholarship Matcher. Matching itself is in engine.py."""
from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request, url_for

from .. import countries as C
from .. import opportunities as O
from ..db import execute, query
from ..security import rate_limited
from ..utils import iso_utc
from . import config as K
from . import discover as D
from . import engine
from . import palette as PL
from . import reminders as RM
from .validators import DEGREE_OPTIONS, validate_profile

bp = Blueprint("matcher", __name__, url_prefix="/scholarship-matcher")


def _meta(title, description, path, noindex=True):
    from ..public import page_meta
    return page_meta(title, description, path=path, noindex=noindex)


def _private(response):
    """Pages that depend on a visitor's own browser data: not indexed, not cached by shared caches."""
    response.headers["X-Robots-Tag"] = "noindex, follow"
    return response


@bp.route("")
def index():
    samples = [o for o in O.verified(12) if o["kind"] == "scholarship"][:3]
    from .. import load_settings
    from .. import schema as SC
    from ..public import json_ld
    site = current_app.config["SITE_URL"]
    title = "Smart Scholarship Matcher"
    desc = ("Find scholarships that match your education, nationality, grades, subject and study destination. "
            "Free, no account needed, and every result links to the official source.")
    ld = json_ld({"@context": "https://schema.org", "@graph": [
        SC.webpage(site, "/scholarship-matcher", title, desc, load_settings()),
        SC.breadcrumb(site, [("Home", "/"), (title, "/scholarship-matcher")], "/scholarship-matcher")]})
    return render_template("matcher/index.html", samples=samples, ld=ld, open_count=O.open_count("scholarship"), disclaimer=K.DISCLAIMER,
                           nav=_NAV, page="landing", countries=C.ordered(), degrees=DEGREE_OPTIONS, destinations=_destinations(), ai_ready=_ai_ready(), smtp_ready=_smtp_ready(),
                           meta=_meta("Smart Scholarship Matcher | Scholar Career",
                                      "Find scholarships that match your education, nationality, grades, subject and study destination. "
                                      "Free, no account needed, and every result links to the official source.",
                                      "/scholarship-matcher", noindex=False))


def _app_page(template, title, description, path, **ctx):
    from flask import make_response
    html = render_template(template, meta=_meta(title, description, path), **ctx)
    return _private(make_response(html))


def _destinations():
    """Countries that host at least one published scholarship, most listings first (real data)."""
    rows = query("SELECT country_code, COUNT(*) n FROM opportunities WHERE kind = 'scholarship' AND status = 'published' "
                 "AND country_code IS NOT NULL GROUP BY country_code ORDER BY n DESC, country_code LIMIT 16")
    return [(r["country_code"], C.name(r["country_code"])) for r in rows if C.name(r["country_code"])]


# Common subject names offered while typing; the student can still type anything else.
_SUBJECTS = ("Accounting", "Agriculture", "Architecture", "Artificial Intelligence", "Biology", "Biomedical Sciences", "Business", "Chemistry",
             "Civil Engineering", "Climate and Environment", "Computer Science", "Cybersecurity", "Data Science", "Development Studies", "Economics",
             "Education", "Electrical Engineering", "Energy", "Engineering", "Finance", "History", "Humanities", "Information Technology",
             "International Relations", "Law", "Life Sciences", "Machine Learning", "Management", "Marketing", "Mathematics", "Mechanical Engineering",
             "Media and Communication", "Medicine", "Nursing", "Pharmacy", "Physics", "Political Science", "Psychology", "Public Health",
             "Public Policy", "Robotics", "Social Sciences", "Software Engineering", "Sociology", "Statistics", "Sustainability")
_UNIVERSITY_WORDS = ("universit", "institut", "college", "school", "academy", "polytechnic", "eth ", "epfl", "kaust")


def _university_names():
    """Universities and institutes named by published scholarships (real records only)."""
    rows = query("SELECT organization, MAX(country_code) AS country_code FROM opportunities WHERE kind = 'scholarship' AND status = 'published' "
                 "AND organization != '' GROUP BY organization ORDER BY organization")
    return [{"t": r["organization"], "flag": (r["country_code"] or "").lower()} for r in rows
            if any(w in r["organization"].lower() + " " for w in _UNIVERSITY_WORDS)][:400]


# The old matcher pages are gone: Discover is the only matcher. These URLs stay only so old bookmarks and shared links keep working
# (permanent redirects to the page that replaced them; the targets never redirect, so a loop cannot happen).
_MOVED = (("/profile", "matcher.discover_profile"), ("/results", "matcher.discover_page"), ("/dashboard", "matcher.discover_page"), ("/compare", "matcher.discover_compare"))


def _moved(endpoint):
    def view():
        return redirect(url_for(endpoint), 301)
    return view


for _path, _target in _MOVED:
    bp.add_url_rule(_path, endpoint="moved_" + _path.strip("/"), view_func=_moved(_target))


@bp.route("/assistant")
def assistant():
    from ..scholar_ai import usage
    return _app_page("matcher/assistant.html", "Scholar AI | Scholar Career", "Ask Scholar AI about scholarships, eligibility and applications.",
                     "/scholarship-matcher/assistant", ai_ready=usage.configured(), chat_retention_days=usage.chat_retention_days())


def _scholarship_or_404(opp_id):
    row = query("SELECT * FROM opportunities WHERE id = ? AND kind = 'scholarship' AND status = 'published'", (opp_id,), one=True)
    if not row:
        abort(404)
    return O.enrich(row)


@bp.route("/scholarship/<int:opp_id>")
def detail(opp_id):
    """The old eligibility page. The eligibility check now lives on the Discover detail page."""
    return redirect(_scholarship_or_404(opp_id)["path"], 301)


# ---------------------------------------------------------------- Discover (the student-first experience; see discover.py)

_NAV = (("discover", "discover_page", "Discover", "grid"), ("profile", "discover_profile", "My Profile", "users"), ("saved", "discover_saved", "Saved", "bookmark"),
        ("compare", "discover_compare", "Compare", "layers"), ("alerts", "discover_alerts", "Alerts", "bell"))


_PALETTE_PAGES = (("discover", "matcher.discover_page", "Discover Scholarships", "grid", "discover home find search matches recommended"),
                  ("profile", "matcher.discover_profile", "My Profile", "users", "profile account me about cgpa education"),
                  ("saved", "matcher.discover_saved", "Saved Scholarships", "bookmark", "saved bookmarks favourites favorites shortlist"),
                  ("compare", "matcher.discover_compare", "Compare Scholarships", "layers", "compare comparison side by side"),
                  ("alerts", "matcher.discover_alerts", "Deadline Alerts", "bell", "alerts deadlines reminders notifications"),
                  ("guides", "public.guides", "Scholarship Guides", "book", "guides articles how to apply tips"))


def _dc_page(template, title, description, path, page="discover", **ctx):
    return _app_page(template, title + " | Scholar Career", description, path, nav=_NAV, palette_pages=_PALETTE_PAGES, page=page, countries=C.ordered(), degrees=DEGREE_OPTIONS,
                     destinations=_destinations(), ai_ready=_ai_ready(), smtp_ready=_smtp_ready(), **ctx)


@bp.route("/discover")
def discover_page():
    return _dc_page("matcher/discover.html", "Discover scholarships", "Scholarships that fit your profile, with the official link to apply.",
                    "/scholarship-matcher/discover")


def profile_form_context():
    """Everything the shared profile form needs (also used by Scholar Manager's "My profile")."""
    return {"countries": C.ordered(), "degrees": DEGREE_OPTIONS, "destinations": _destinations(),
            "suggestions": {"universities": _university_names(), "institution": _university_names(), "subjects": list(_SUBJECTS),
                            "research_interests": list(_SUBJECTS), "graduation_year": [str(y) for y in range(2030, 2009, -1)],
                            "other_language": ["HSK (Chinese)", "Goethe-Zertifikat (German)", "TestDaF (German)", "DELF or DALF (French)",
                                               "DELE (Spanish)", "CILS (Italian)", "JLPT (Japanese)", "TOPIK (Korean)", "TORFL (Russian)"]}}


@bp.route("/discover/profile")
def discover_profile():
    extra = profile_form_context()
    del extra["countries"], extra["degrees"], extra["destinations"]          # _dc_page adds these itself
    return _dc_page("matcher/discover_profile.html", "My profile", "Your education, grades, languages and preferences, kept on your device.",
                    "/scholarship-matcher/discover/profile", page="profile", **extra)


@bp.route("/discover/saved")
def discover_saved():
    return _dc_page("matcher/discover_saved.html", "Saved scholarships", "The scholarships you saved on this device.", "/scholarship-matcher/discover/saved", page="saved")


@bp.route("/discover/compare")
def discover_compare():
    # A shared link names the scholarships to compare (?ids=12,15). Only numbers are passed on to the page.
    ids = [p for p in request.args.get("ids", "").split(",") if p.isdecimal() and len(p) <= 9]
    return _dc_page("matcher/discover_compare.html", "Compare scholarships", "Compare two or three scholarships side by side.",
                    "/scholarship-matcher/discover/compare", page="compare", shared_ids=",".join(list(dict.fromkeys(ids))[:3]))


@bp.route("/discover/alerts")
def discover_alerts():
    return _dc_page("matcher/discover_alerts.html", "Deadline alerts", "Deadline countdowns and reminders for your saved scholarships.",
                    "/scholarship-matcher/discover/alerts", page="alerts")


def _ai_ready():
    from ..scholar_ai import usage
    return usage.configured()


@bp.route("/discover/<int:opp_id>")
def discover_detail(opp_id):
    """One page per scholarship: the main listing page also shows how it fits the student (see detail-fit.js), so this address redirects."""
    opp = _scholarship_or_404(opp_id)
    return redirect(opp["path"], 301)


# ---------------------------------------------------------------- JSON

def _json_body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _int(v, default, lo, hi):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return default


def _id_list(v, limit=50):
    if not isinstance(v, list) or len(v) > limit or not all(isinstance(i, int) and not isinstance(i, bool) for i in v):
        return None
    return list(dict.fromkeys(v))


@bp.post("/api/discover")
def api_discover():
    """One endpoint for the whole Discover experience. Body: {"profile": {...}} plus ONE of
         (nothing)              -> {"results": [cards], "total", "page", "has_more", "countries", "summary"}   (filters, sort, page)
         "id": n                -> the note, real match and requirement lists for one scholarship (detail page)
         "ids": [n...]          -> cards for those scholarships in that order (saved, recently viewed)
         "similar_to": n        -> up to 4 similar scholarships
         "compare": [n, n, n]   -> cards and record facts side by side
    Eligibility and match are computed here only. No status or verification field ever leaves this endpoint."""
    if rate_limited("matcher", 120, 10):
        return jsonify(error="Too many requests. Please wait a few minutes and try again."), 429
    body = _json_body()
    raw = body.get("profile") if isinstance(body.get("profile"), dict) else {}
    profile, errors = validate_profile(D.quick_profile(raw, {}))
    anonymous = bool(errors)          # no usable profile yet: cards without a match percentage
    list_modes = [k for k in ("ids", "similar_to", "compare") if body.get(k) is not None]
    if anonymous and body.get("id") is None and not list_modes:
        return jsonify(error="Please choose your nationality and the degree you want.", fields=errors), 400
    if anonymous:
        profile = {}
    if body.get("id") is not None:
        oid = body.get("id")
        if not isinstance(oid, int) or isinstance(oid, bool):
            return jsonify(error="Invalid scholarship."), 400
        info = D.about(oid, profile)
        if info is None:
            return jsonify(error="Scholarship not found."), 404
        return jsonify(info)
    if body.get("ids") is not None:
        ids = _id_list(body["ids"])
        if ids is None:
            return jsonify(error="Invalid scholarship list."), 400
        return jsonify(results=D.cards_for(ids, profile))
    if body.get("similar_to") is not None:
        oid = body["similar_to"]
        if not isinstance(oid, int) or isinstance(oid, bool):
            return jsonify(error="Invalid scholarship."), 400
        return jsonify(results=D.similar(oid, profile))
    if body.get("compare") is not None:
        ids = _id_list(body["compare"], 3)
        if not ids or len(ids) < 2:
            return jsonify(error="Choose two or three scholarships to compare."), 400
        return jsonify(items=D.compare(ids, profile))
    sort = body.get("sort") if body.get("sort") in D.SORTS else "best"
    out = D.discover(profile, body.get("filters"), _int(body.get("page"), 1, 1, 10000), sort=sort)
    if out["page"] == 1 and not body.get("filters") and sort == "best":
        execute("INSERT INTO matcher_events (created_at, event, results) VALUES (?, 'match_run', ?)", (iso_utc(), out["total"]))
        from ..scholar_ai import usage
        usage.prune_if_due()                   # the daily housekeeping (data retention) is triggered by a normal fresh match run
    return jsonify(out)


@bp.post("/api/discover/search")
def api_discover_search():
    """Command palette: real scholarship search plus country / funding shortcuts. Body: {"q": "..."}"""
    if rate_limited("matcher", 120, 10):
        return jsonify(error="Too many requests. Please wait a few minutes and try again."), 429
    q = _json_body().get("q")
    if not isinstance(q, str):
        return jsonify(error="Type something to search."), 400
    return jsonify(PL.search(q))


@bp.post("/api/discover/status")
def api_discover_status():
    """Dynamic Island: live counts from the stored data. Body: {"profile": {...}, "saved": [ids]}"""
    if rate_limited("island", 240, 10):
        return jsonify(error="Too many requests. Please wait a few minutes and try again."), 429
    body = _json_body()
    ids = _id_list(body.get("saved") if body.get("saved") is not None else [])
    if ids is None:
        return jsonify(error="Invalid scholarship list."), 400
    raw = body.get("profile") if isinstance(body.get("profile"), dict) else {}
    profile, errors = validate_profile(D.quick_profile(raw, {}))
    return jsonify(D.status({} if errors else profile, ids))


@bp.post("/api/discover/profile")
def api_discover_profile():
    """Check a profile with the same rules as the matcher profile form and return the cleaned version. Nothing is stored on the server:
    the browser keeps it (localStorage), and the profile never goes into a URL."""
    if rate_limited("matcher", 120, 10):
        return jsonify(error="Too many requests. Please wait a few minutes and try again."), 429
    profile, errors = validate_profile(_json_body().get("profile"))
    if errors:
        return jsonify(error="Some answers need fixing.", fields=errors), 400
    return jsonify(profile=profile)


@bp.post("/api/discover/reminder")
def api_discover_reminder():
    """Body: {"id": scholarship id, "email": "...", "days_before": 7, "consent": true}. One email, once, before the deadline."""
    if rate_limited("reminder", 10, 60):
        return jsonify(error="Too many reminders from this connection. Please try again later."), 429
    body = _json_body()
    oid, days = body.get("id"), body.get("days_before")
    if not isinstance(oid, int) or isinstance(oid, bool) or not isinstance(days, int) or isinstance(days, bool) or not isinstance(body.get("email"), str):
        return jsonify(error="Please check the reminder details."), 400
    if body.get("consent") is not True:
        return jsonify(error="Please tick the box to agree to receive this one reminder email."), 400
    ok, msg = RM.add(body["email"], oid, days)
    return (jsonify(message=msg, email_ready=_smtp_ready()) if ok else (jsonify(error=msg), 400))


def _smtp_ready():
    from ..alerts import smtp_configured
    return smtp_configured()


@bp.route("/reminders/<tok>", methods=["GET", "POST"])
def reminder_unsubscribe(tok):
    row = RM.from_token(tok)
    done = False
    if row and request.method == "POST":
        execute("DELETE FROM deadline_reminders WHERE id = ?", (row["id"],))
        done = True
    return _app_page("matcher/reminder_unsubscribe.html", "Stop a deadline reminder | Scholar Career", "Cancel a deadline reminder email.",
                     "/scholarship-matcher/reminders", row=row, done=done, tok=tok)


@bp.get("/api/scholarship/<int:opp_id>")
def api_scholarship(opp_id):
    o = _scholarship_or_404(opp_id)
    return jsonify({k: o[k] for k in ("id", "title", "organization", "country_name", "deadline_human", "path", "official_source_url", "application_url")}
                   | {"funding": o["funding"], "levels": o["levels"]})
