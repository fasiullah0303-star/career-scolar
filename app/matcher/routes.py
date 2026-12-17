"""Pages and JSON endpoints of the Smart Scholarship Matcher. Matching itself is in engine.py."""
from flask import Blueprint, abort, current_app, jsonify, render_template, request, url_for

from .. import countries as C
from .. import opportunities as O
from .. import taxonomy as T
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


def _discover_on():
    from ..scholar_ai import usage
    return usage.setting("matcher_discover") == "yes"


def _app_page(template, title, description, path, **ctx):
    from flask import make_response
    html = render_template(template, meta=_meta(title, description, path), **ctx)
    return _private(make_response(html))


def _destinations():
    """Countries that host at least one published scholarship, most listings first (real data)."""
    rows = query("SELECT country_code, COUNT(*) n FROM opportunities WHERE kind = 'scholarship' AND status = 'published' "
                 "AND country_code IS NOT NULL GROUP BY country_code ORDER BY n DESC, country_code LIMIT 16")
    return [(r["country_code"], C.name(r["country_code"])) for r in rows if C.name(r["country_code"])]


@bp.route("/profile")
def profile():
    return _app_page("matcher/profile.html", "Build your scholarship profile | Scholar Career",
                     "Answer a few questions so Scholar Career can match you with scholarships.", "/scholarship-matcher/profile",
                     countries=C.ordered(), degrees=DEGREE_OPTIONS, destinations=_destinations())


@bp.route("/results")
def results():
    return _app_page("matcher/results.html", "Your scholarship matches | Scholar Career", "Scholarships matched to your profile.",
                     "/scholarship-matcher/results", countries=C.ordered(), funding_types=T.FUNDING_TYPES, levels=T.LEVEL_GROUPS)


@bp.route("/dashboard")
def dashboard():
    return _app_page("matcher/dashboard.html", "Your scholarship dashboard | Scholar Career", "Your matches, saved scholarships and deadlines.",
                     "/scholarship-matcher/dashboard")


@bp.route("/compare")
def compare():
    return _app_page("matcher/compare.html", "Compare scholarships | Scholar Career", "Compare two or three scholarships side by side.",
                     "/scholarship-matcher/compare")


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
    opp = _scholarship_or_404(opp_id)
    from flask import make_response
    from . import review as R
    html = render_template("matcher/detail.html", o=opp, review=R.load([opp_id]).get(opp_id) or R.default(), meta=_meta(f"{opp['title']}: eligibility check | Scholar Career",
                           f"Check your profile against {opp['title']}.", f"/scholarship-matcher/scholarship/{opp_id}"))
    return _private(make_response(html))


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


@bp.route("/discover/profile")
def discover_profile():
    return _dc_page("matcher/discover_profile.html", "My profile", "Your education, grades, languages and preferences, kept on your device.",
                    "/scholarship-matcher/discover/profile", page="profile")


@bp.route("/discover/saved")
def discover_saved():
    return _dc_page("matcher/discover_saved.html", "Saved scholarships", "The scholarships you saved on this device.", "/scholarship-matcher/discover/saved", page="saved")


@bp.route("/discover/compare")
def discover_compare():
    return _dc_page("matcher/discover_compare.html", "Compare scholarships", "Compare two or three scholarships side by side.",
                    "/scholarship-matcher/discover/compare", page="compare")


@bp.route("/discover/alerts")
def discover_alerts():
    return _dc_page("matcher/discover_alerts.html", "Deadline alerts", "Deadline countdowns and reminders for your saved scholarships.",
                    "/scholarship-matcher/discover/alerts", page="alerts")


def _ai_ready():
    from ..scholar_ai import usage
    return usage.configured()


@bp.route("/discover/<int:opp_id>")
def discover_detail(opp_id):
    opp = _scholarship_or_404(opp_id)
    apply_url = opp["application_url"] or opp["official_source_url"] or ""
    checked = opp["verified_human"] if opp["verification_status"] in ("verified", "partially_verified") else ""
    return _dc_page("matcher/discover_detail.html", opp["title"], f"Funding, who can apply, deadline and how to apply for {opp['title']}.",
                    f"/scholarship-matcher/discover/{opp_id}", o=opp, apply_url=apply_url, checked=checked,
                    can_remind=bool(opp["deadline_utc"]) and opp["state"] != "closed", reminder_days=RM.DAYS)


# ---------------------------------------------------------------- JSON

def _json_body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _int(v, default, lo, hi):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return default


@bp.post("/api/match")
def api_match():
    """Body: {"profile": {...}} plus either
         "ids": [scholarship ids]            -> those scholarships only (detail and comparison pages), or
         "filters", "sort", "page", "per_page" -> one ranked page of results (the results page, "Load more").
    Eligibility is always computed here, never in the browser."""
    if rate_limited("matcher", 120, 10):
        return jsonify(error="Too many requests. Please wait a few minutes and try again."), 429
    body = _json_body()
    ids = body.get("ids")
    if ids is not None and (not isinstance(ids, list) or len(ids) > 50 or not all(isinstance(i, int) and not isinstance(i, bool) for i in ids)):
        return jsonify(error="Invalid scholarship list."), 400
    if body.get("profile") is None and ids:
        # Facts only (comparison page without a profile): no eligibility is computed or shown.
        results = engine.match({}, ids, with_facts=True)
        for r in results:
            for k in ("status", "status_label", "status_reason", "category", "category_label", "checks", "breakdown", "confidence", "score_label", "score_explanation"):
                r[k] = None
            r["score"] = None
        return jsonify(results=results, summary=None, disclaimer=K.DISCLAIMER)
    profile, errors = validate_profile(body.get("profile"))
    if errors:
        return jsonify(error="Some profile answers need fixing.", fields=errors), 400
    if ids:
        results = engine.match(profile, ids, with_facts=True)
        return jsonify(results=results, summary=engine.summary(results), disclaimer=K.DISCLAIMER, score_note=K.SCORE_NOTE)
    sort = body.get("sort") if isinstance(body.get("sort"), str) and body.get("sort") in engine.SORTS else "best"
    out = engine.page_of(profile, body.get("filters"), sort, _int(body.get("page"), 1, 1, 10000), _int(body.get("per_page"), 20, 1, engine.MAX_PER_PAGE))
    if out["page"] == 1 and not body.get("filters") and sort == "best":
        # One count per fresh match run (not per filter change or page): a number only, no profile.
        execute("INSERT INTO matcher_events (created_at, event, results) VALUES (?, 'match_run', ?)", (iso_utc(), out["summary"]["total"]))
        from ..scholar_ai import usage
        usage.prune_if_due()
    out.update(disclaimer=K.DISCLAIMER, score_note=K.SCORE_NOTE)
    return jsonify(out)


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


@bp.get("/api/stats")
def api_stats():
    """Real counts of the open scholarships on the site, for the dashboard charts."""
    opps = [o for o in engine.load_scholarships() if o["state"] != "closed"]
    country, level, funding = {}, {}, {}
    for o in opps:
        if o["country_name"]:
            country[o["country_name"]] = country.get(o["country_name"], 0) + 1
        for name in o["levels"]:
            level[name] = level.get(name, 0) + 1
        for name in o["funding"]:
            funding[name] = funding.get(name, 0) + 1
    top = lambda d, n=None: [{"label": k, "n": v} for k, v in sorted(d.items(), key=lambda kv: -kv[1])[:n]]
    resp = jsonify(open=len(opps), countries=top(country, 10), levels=top(level), funding=top(funding))
    resp.headers["Cache-Control"] = "public, max-age=600"
    return resp


@bp.get("/api/scholarship/<int:opp_id>")
def api_scholarship(opp_id):
    o = _scholarship_or_404(opp_id)
    return jsonify({k: o[k] for k in ("id", "title", "organization", "country_name", "deadline_human", "path", "official_source_url", "application_url")}
                   | {"funding": o["funding"], "levels": o["levels"]})
