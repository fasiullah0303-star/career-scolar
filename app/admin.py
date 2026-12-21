"""Admin dashboard: protected by login, CSRF and rate limiting."""

import csv
import io
import re
from urllib.parse import urlparse
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import (Blueprint, Response, abort, flash, redirect, render_template, request, session,
                   url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from . import content_export as CE
from . import countries as C
from . import opportunities as O
from . import sources as SRC
from . import taxonomy as T
from . import verification as V
from .db import execute, query
from .security import audit, current_admin, login_required, rate_limited
from .utils import (clean, deadline_to_utc, iso_utc, parse_date, slugify, utcnow, valid_email,
                    valid_https_url)

bp = Blueprint("admin", __name__, url_prefix="/admin")

FILTERS = [
    ("all", "All"),
    ("pending", "Pending approval"),
    ("published", "Published"),
    ("rejected", "Rejected"),
    ("expired", "Expired"),
    ("featured", "Featured"),
    ("needs_verification", "Needs verification"),
    ("reverify", "Re-verification due"),
    ("duplicate", "Duplicate detected"),
]


# ---------------------------------------------------------------- auth

@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_admin():
        return redirect(url_for("admin.dashboard"))
    error = ""
    if request.method == "POST":
        if rate_limited("admin_login", 5, 15, record=False):
            error = "Too many attempts from your network. Please wait 15 minutes and try again."
        else:
            email = clean(request.form.get("email"), 254).lower()
            password = request.form.get("password", "")
            user = query("SELECT * FROM admin_users WHERE email = ?", (email,), one=True)
            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session.permanent = True
                session["admin_id"] = user["id"]
                session["admin_at"] = utcnow().timestamp()
                execute("UPDATE admin_users SET last_login_at = ? WHERE id = ?", (iso_utc(), user["id"]))
                audit("login", "admin", user["id"])
                nxt = request.args.get("next", "")
                if not nxt.startswith("/admin") or "//" in nxt:
                    nxt = url_for("admin.dashboard")
                return redirect(nxt)
            rate_limited("admin_login", 5, 15)  # record the failed attempt
            error = "That email and password don't match an admin account."
    return render_template("admin/login.html", error=error)


@bp.post("/logout")
@login_required
def logout():
    audit("logout", "admin", current_admin()["id"])
    session.clear()
    return redirect(url_for("admin.login"))


@bp.get("/export-content")
@login_required
def export_content():
    """Download the public content (listings, guides, funding notes) as one JSON file. Read-only."""
    data = CE.build()
    audit("export_content", "content", None, ", ".join(f"{t}={len(r)}" for t, r in data["tables"].items()))
    return Response(CE.to_json(data), mimetype="application/json",
                    headers={"Content-Disposition": "attachment; filename=content-export.json", "Cache-Control": "no-store"})


@bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    errors = {}
    if request.method == "POST":
        user = query("SELECT * FROM admin_users WHERE id = ?", (current_admin()["id"],), one=True)
        current = request.form.get("current", "")
        new = request.form.get("new", "")
        if not check_password_hash(user["password_hash"], current):
            errors["current"] = "Your current password is not correct."
        if len(new) < 12:
            errors["new"] = "Use at least 12 characters."
        if new != request.form.get("confirm", ""):
            errors["confirm"] = "The two new passwords don't match."
        if not errors:
            execute("UPDATE admin_users SET password_hash = ? WHERE id = ?", (generate_password_hash(new), user["id"]))
            audit("password_change", "admin", user["id"])
            flash("Password changed.", "success")
            return redirect(url_for("admin.account"))
    admins = query("SELECT email, created_at, last_login_at FROM admin_users ORDER BY id")
    return render_template("admin/account.html", errors=errors, admins=admins)


# ---------------------------------------------------------------- dashboard

@bp.route("/")
@login_required
def dashboard():
    now = iso_utc()
    stats = {
        "published": query("SELECT COUNT(*) n FROM opportunities WHERE status='published' AND (deadline_utc IS NULL OR deadline_utc >= ?)", (now,), one=True)["n"],
        "pending": query("SELECT COUNT(*) n FROM opportunities WHERE status='pending'", one=True)["n"],
        "needs": query("SELECT COUNT(*) n FROM opportunities WHERE status='needs_verification' OR verification_status != 'verified'", one=True)["n"],
        "expired": query("SELECT COUNT(*) n FROM opportunities WHERE status='published' AND deadline_utc < ?", (now,), one=True)["n"],
        "duplicates": query("SELECT COUNT(*) n FROM opportunities WHERE status='duplicate'", one=True)["n"],
        "reports": query("SELECT COUNT(*) n FROM reports WHERE status='open'", one=True)["n"],
        "messages": query("SELECT COUNT(*) n FROM messages WHERE handled=0", one=True)["n"],
        "subscribers": query("SELECT COUNT(*) n FROM subscribers", one=True)["n"],
        "errors": query("SELECT COUNT(*) n FROM system_errors WHERE created_at >= ?", (iso_utc(utcnow().replace(hour=0, minute=0, second=0)),), one=True)["n"],
    }
    closing = O.closing_soon(14, 8)
    top = [O.enrich(r) for r in query("SELECT * FROM opportunities WHERE status='published' ORDER BY view_count DESC LIMIT 8")]
    from flask import current_app
    from . import load_settings
    from .alerts import readiness
    checks = readiness(load_settings(), current_app.config["SITE_URL"])
    return render_template("admin/dashboard.html", stats=stats, closing=closing, top=top, checks=checks)


# ---------------------------------------------------------------- opportunities

@bp.route("/opportunities")
@login_required
def opportunities():
    kind = request.args.get("kind", "")
    f = request.args.get("f", "all")
    q = clean(request.args.get("q"), 100)
    where, params = ["1=1"], []
    if kind in ("scholarship", "job"):
        where.append("kind = ?")
        params.append(kind)
    cat = request.args.get("cat", "")
    if cat in T.codes(T.JOB_CATEGORIES):
        where.append("job_category = ?")
        params.append(cat)
    else:
        cat = ""
    now = iso_utc()
    if f == "expired":
        where.append("status = 'published' AND deadline_utc < ?")
        params.append(now)
    elif f == "featured":
        where.append("featured = 1")
    elif f == "needs_verification":
        where.append("(status = 'needs_verification' OR verification_status != 'verified')")
    elif f in ("pending", "published", "rejected", "duplicate"):
        where.append("status = ?")
        params.append(f)
    if q:
        where.append("(title LIKE ? OR organization LIKE ?)")
        params += [f"%{q}%", f"%{q}%"]
    if f == "reverify":
        # Open listings never checked, partly checked or last checked more than REVERIFY_DAYS ago: the oldest first.
        rows = [r for r in V.due(500) if (not kind or r["kind"] == kind) and (not cat or r["job_category"] == cat)
                and (not q or q.lower() in (r["title"] + " " + r["organization"]).lower())]
    else:
        rows = query(f"SELECT * FROM opportunities WHERE {' AND '.join(where)} ORDER BY updated_at DESC LIMIT 500", params)
    return render_template("admin/opportunities.html", rows=[O.enrich(r) for r in rows], kind=kind, f=f, q=q, cat=cat, filters=FILTERS)


def _form_to_data(form, kind, stored=None):
    """Validate the opportunity form. Returns (data, errors)."""
    errors = {}
    g = lambda k, n=500: clean(form.get(k), n)
    long = lambda k: clean(form.get(k), 8000)
    data = {"kind": kind}
    data["title"] = g("title", 200)
    data["organization"] = g("organization", 200)
    if len(data["title"]) < 5:
        errors["title"] = "Add the full title as the official source writes it."
    if len(data["organization"]) < 2:
        errors["organization"] = "Add the university, government body or employer."
    data["organization_type"] = g("organization_type", 40)
    cc = g("country_code", 2).upper()
    data["country_code"] = cc if C.valid(cc) else None
    if cc and not C.valid(cc):
        errors["country_code"] = "Choose a country from the list."
    data["other_countries"] = T.join_multi([c.upper() for c in form.getlist("other_countries")], set(C.NAMES))
    data["eligible_countries"] = T.join_multi([c.upper() for c in form.getlist("eligible_countries")], set(C.NAMES) | {"ALL"})
    data["city"] = g("city", 120)
    data["is_worldwide"] = 1 if form.get("is_worldwide") else 0
    data["is_remote"] = 1 if form.get("is_remote") else 0
    data["featured"] = 1 if form.get("featured") else 0
    if not data["country_code"] and not data["is_worldwide"]:
        errors["country_code"] = "Choose a country, or tick Worldwide."

    data["education_levels"] = T.join_multi(form.getlist("education_levels"), T.codes(T.EDU_LEVELS))
    data["funding_types"] = T.join_multi(form.getlist("funding_types"), T.codes(T.FUNDING_TYPES))
    lang = g("language_req", 40)
    data["language_req"] = lang if lang in T.codes(T.LANGUAGE_REQS) else "unknown"
    for k, cap in (("field_of_study", 400), ("min_qualification", 400), ("min_marks", 200), ("duration", 400)):
        data[k] = g(k, cap)
    data["funding_coverage"] = long("funding_coverage")
    intl = g("international_eligible", 10)
    data["international_eligible"] = intl if intl in T.codes(T.INTL_ELIGIBLE) else "unknown"

    cat = g("job_category", 40)
    data["job_category"] = cat if cat in T.codes(T.JOB_CATEGORIES) else ""
    qual = g("qualification", 40)
    data["qualification"] = qual if qual in T.codes(T.QUALIFICATIONS) else ""
    exp = g("experience_level", 40)
    data["experience_level"] = exp if exp in T.codes(T.EXPERIENCE_LEVELS) else ""
    data["employment_types"] = T.join_multi(form.getlist("employment_types"), T.codes(T.EMPLOYMENT_TYPES))
    data["fresh_graduate"] = 1 if form.get("fresh_graduate") else 0
    data["salary_text"] = g("salary_text", 600)
    data["salary_verified"] = 1 if form.get("salary_verified") and data["salary_text"] else 0

    if kind == "scholarship" and not data["education_levels"]:
        errors["education_levels"] = "Tick at least one education level."
    if kind == "job" and not data["job_category"]:
        errors["job_category"] = "Choose a job category."

    data["summary"] = g("summary", 300)
    for k in ("overview", "organization_info", "eligibility", "required_documents", "application_procedure",
              "important_dates", "language_details", "applicant_notes", "faq"):
        data[k] = long(k)
    if len(data["summary"]) < 20:
        errors["summary"] = "Write a one or two sentence summary (at least 20 characters)."

    for k in ("official_source_url", "application_url"):
        data[k] = g(k, 600)
        # A link that is already stored (some official sites only answer on http) can be kept as it is; a new or changed
        # link must be https.
        if data[k] and not valid_https_url(data[k]) and not (data[k] == (stored or {}).get(k) and _legacy_http(data[k])):
            errors[k] = "Use a full https:// link copied from the official site."
    if not data["official_source_url"]:
        errors["official_source_url"] = "Every listing needs its official source."

    for k in ("published_date", "opens_date", "deadline_date"):
        v = g(k, 10)
        data[k] = v if parse_date(v) else None
        if v and not parse_date(v):
            errors[k] = "Use the date picker (YYYY-MM-DD)."
    data["published_note"] = g("published_note", 200)
    t = g("deadline_time", 5)
    data["deadline_time"] = t if (len(t) == 5 and t[2] == ":") else ""
    tz = g("deadline_tz", 40)
    data["deadline_tz"] = tz if _known_zone(tz) else ""
    if data["deadline_time"] and not data["deadline_tz"]:
        errors["deadline_tz"] = "Choose the time zone the official source uses for this time."
    data["deadline_note"] = g("deadline_note", 300)
    data["rolling"] = 1 if form.get("rolling") else 0
    data["recurring"] = 1 if form.get("recurring") else 0
    data["next_cycle_note"] = g("next_cycle_note", 300)

    v = g("verification_status", 30)
    data["verification_status"] = v if v in T.codes(T.VERIFICATION) else "awaiting"
    data["verification_notes"] = long("verification_notes")
    lv = g("last_verified_at", 10)
    data["last_verified_at"] = (lv + "T00:00:00Z") if parse_date(lv) else None
    if data["verification_status"] == "awaiting":
        # A date is the day a person compared the listing with its source. "Not checked yet" has no such day, so the
        # pre-filled date of a new form is never stored as if it were a check.
        data["last_verified_at"] = None
    if data["verification_status"] != "awaiting" and data["last_verified_at"] and data["last_verified_at"][:10] > iso_utc()[:10]:
        errors["last_verified_at"] = "The check date cannot be in the future."
    if data["verification_status"] == "verified" and not data["last_verified_at"]:
        errors["last_verified_at"] = "Add the date you checked the official source."
    sec = long("secondary_sources")
    data["secondary_sources"] = sec
    bad = SRC.validate_secondary(sec)
    if bad:
        errors["secondary_sources"] = bad
    st = g("status", 30)
    data["status"] = st if st in T.codes(T.STATUSES) else "pending"
    if data["status"] == "published" and data["verification_status"] == "awaiting":
        errors["status"] = "Check the official source before publishing (set verification first)."
    data["source_type"] = "manual"
    data["confidence"] = None
    data["meta_title"] = g("meta_title", 70)
    data["meta_description"] = g("meta_description", 160)
    return data, errors


def _legacy_http(url):
    return len(url) <= 600 and re.match(r"^http://[^\s<>\"']+$", url) is not None


def _known_zone(tz):
    """A zone from the dropdown, or any valid IANA zone a listing already stores. Never silently dropped, so saving a
    listing in the admin panel cannot blank or change its stored time zone."""
    if not tz:
        return False
    if tz in T.codes(T.TIMEZONES):
        return True
    try:
        ZoneInfo(tz)
    except (ZoneInfoNotFoundError, ValueError):
        return False
    return True


def _tell_indexnow_guide(slug):
    try:
        from . import indexnow
        indexnow.after_guide_saved(slug)
    except Exception:
        pass


def _admin_email():
    admin = current_admin()
    return admin["email"] if admin else ""


def _form_defaults(kind):
    return {"kind": kind, "status": "pending", "verification_status": "awaiting", "language_req": "unknown",
            "international_eligible": "unknown", "last_verified_at": iso_utc()}


@bp.route("/opportunities/new/<kind>", methods=["GET", "POST"])
@login_required
def opportunity_new(kind):
    if kind not in ("scholarship", "job"):
        abort(404)
    errors, dupes, opp = {}, [], _form_defaults(kind)
    if kind == "job" and request.args.get("category") in T.codes(T.JOB_CATEGORIES):
        opp["job_category"] = request.args["category"]
        if opp["job_category"] == "internship":
            opp["employment_types"] = ",internship,"
    if request.method == "POST":
        data, errors = _form_to_data(request.form, kind)
        _, dupes = O.find_duplicates(data)
        if dupes and not request.form.get("confirm_duplicate"):
            errors["_duplicate"] = "Possible duplicate"
        if not errors:
            if dupes:
                data["status"] = "duplicate"
            new_id = O.save(data)
            V.log_form_change(new_id, {}, data, _admin_email())
            audit("create", "opportunity", new_id, data["title"])
            flash("Saved." + (" It was marked as a duplicate for review." if dupes else ""), "success")
            return redirect(url_for("admin.opportunity_edit", opp_id=new_id))
        opp = data
    return render_template("admin/opportunity_form.html", opp=opp, kind=kind, errors=errors, dupes=dupes, is_new=True)


@bp.route("/opportunities/<int:opp_id>", methods=["GET", "POST"])
@login_required
def opportunity_edit(opp_id):
    row = query("SELECT * FROM opportunities WHERE id = ?", (opp_id,), one=True)
    if not row:
        abort(404)
    opp, errors, dupes = dict(row), {}, []
    opp["last_verified_at"] = (opp["last_verified_at"] or "")[:10]
    if request.method == "POST":
        data, errors = _form_to_data(request.form, row["kind"], stored=dict(row))
        _, dupes = O.find_duplicates(data, opp_id)
        if dupes and not request.form.get("confirm_duplicate") and data["status"] == "published":
            errors["_duplicate"] = "Possible duplicate"
        if not errors:
            O.save(data, opp_id)
            V.log_form_change(opp_id, dict(row), data, _admin_email())
            audit("update", "opportunity", opp_id, data["title"])
            flash("Changes saved.", "success")
            return redirect(url_for("admin.opportunity_edit", opp_id=opp_id))
        opp = dict(data, id=opp_id, slug=row["slug"], view_count=row["view_count"])
        opp["last_verified_at"] = (opp["last_verified_at"] or "")[:10]
    vstate = V.describe(row["verification_status"], row["last_verified_at"], O.open_state(row))
    return render_template("admin/opportunity_form.html", opp=opp, kind=row["kind"], errors=errors, dupes=dupes, is_new=False,
                           vlog=V.history(opp_id), vstate=vstate, vage=V.age_days(row["last_verified_at"]), reverify_days=V.REVERIFY_DAYS,
                           today=iso_utc()[:10])


@bp.post("/opportunities/<int:opp_id>/verify")
@login_required
def opportunity_verify(opp_id):
    """Record that a person compared this listing with its official source today (or on the day they give).
    It changes the verification status and date, adds a line to the history and nothing else: the listing's text,
    its status and its 'last updated' date stay as they are."""
    row = query("SELECT id, title, official_source_url FROM opportunities WHERE id = ?", (opp_id,), one=True)
    if not row:
        abort(404)
    if not request.form.get("confirm"):
        flash("Tick the box to confirm you compared this listing with the official source.", "error")
        return redirect(url_for("admin.opportunity_edit", opp_id=opp_id) + "#verify")
    checked_on = clean(request.form.get("checked_on"), 10) or iso_utc()[:10]
    err = V.record(opp_id, checked_on, clean(request.form.get("outcome"), 30), clean(request.form.get("note"), 500),
                   row["official_source_url"], _admin_email())
    if err:
        flash(err, "error")
    else:
        audit("verify", "opportunity", opp_id, row["title"])
        flash(f"Verification recorded for {checked_on}.", "success")
    return redirect(url_for("admin.opportunity_edit", opp_id=opp_id) + "#verify")


@bp.post("/opportunities/<int:opp_id>/status")
@login_required
def opportunity_status(opp_id):
    row = query("SELECT id, title, verification_status FROM opportunities WHERE id = ?", (opp_id,), one=True)
    if not row:
        abort(404)
    status = request.form.get("status", "")
    if status not in T.codes(T.STATUSES):
        abort(400)
    if status == "published" and row["verification_status"] == "awaiting":
        flash("Verify this listing against the official source before publishing it.", "error")
    else:
        execute("UPDATE opportunities SET status = ?, updated_at = ? WHERE id = ?", (status, iso_utc(), opp_id))
        O._tell_indexnow(opp_id)
        audit("status:" + status, "opportunity", opp_id, row["title"])
        flash(f"Status set to {T.label(T.STATUSES, status)}.", "success")
    return redirect(request.form.get("back") if (request.form.get("back") or "").startswith("/admin") else url_for("admin.opportunities"))


@bp.post("/opportunities/<int:opp_id>/delete")
@login_required
def opportunity_delete(opp_id):
    row = query("SELECT id, title FROM opportunities WHERE id = ?", (opp_id,), one=True)
    if not row:
        abort(404)
    if request.form.get("confirm") != "delete":
        flash("Type delete to confirm.", "error")
        return redirect(url_for("admin.opportunity_edit", opp_id=opp_id))
    gone = query("SELECT kind, slug, job_category FROM opportunities WHERE id = ?", (opp_id,), one=True)
    execute("DELETE FROM opportunities WHERE id = ?", (opp_id,))
    try:
        from . import indexnow
        from .utils import listing_path
        indexnow.after_removed(listing_path(gone["kind"], gone["job_category"], gone["slug"]))
    except Exception:
        pass
    audit("delete", "opportunity", opp_id, row["title"])
    flash("Listing deleted.", "success")
    return redirect(url_for("admin.opportunities"))


# ---------------------------------------------------------------- guides

@bp.route("/guides")
@login_required
def guides():
    return render_template("admin/guides.html", rows=query("SELECT * FROM guides ORDER BY updated_at DESC"))


@bp.route("/guides/new", methods=["GET", "POST"])
@bp.route("/guides/<int:guide_id>", methods=["GET", "POST"])
@login_required
def guide_edit(guide_id=None):
    row = query("SELECT * FROM guides WHERE id = ?", (guide_id,), one=True) if guide_id else None
    if guide_id and not row:
        abort(404)
    guide = dict(row) if row else {"category": "scholarship", "status": "draft"}
    errors = {}
    if request.method == "POST":
        guide = {
            "title": clean(request.form.get("title"), 200),
            "category": request.form.get("category") if request.form.get("category") in T.codes(T.GUIDE_CATEGORIES) else "scholarship",
            "summary": clean(request.form.get("summary"), 300),
            "body": clean(request.form.get("body"), 40000),
            "status": "published" if request.form.get("status") == "published" else "draft",
            "author_note": clean(request.form.get("author_note"), 300),
            "meta_description": clean(request.form.get("meta_description"), 160),
            "lang": "en",  # the site is published in English only
            "editor_note": clean(request.form.get("editor_note"), 2000),
        }
        if len(guide["title"]) < 5:
            errors["title"] = "Add a clear title."
        if len(guide["body"]) < 200:
            errors["body"] = "A guide should have at least a few paragraphs (200+ characters)."
        if not errors:
            now = iso_utc()
            if row:
                published_at = row["published_at"] or (now if guide["status"] == "published" else None)
                execute("UPDATE guides SET title=?, category=?, summary=?, body=?, status=?, author_note=?, meta_description=?, lang=?, editor_note=?, published_at=?, updated_at=? WHERE id=?",
                        (guide["title"], guide["category"], guide["summary"], guide["body"], guide["status"], guide["author_note"], guide["meta_description"], guide["lang"], guide["editor_note"], published_at, now, guide_id))
                audit("update", "guide", guide_id, guide["title"])
                _tell_indexnow_guide(row["slug"])
            else:
                slug, n = slugify(guide["title"]), 2
                base = slug
                while query("SELECT 1 FROM guides WHERE slug = ?", (slug,), one=True):
                    slug, n = f"{base}-{n}", n + 1
                guide_id = execute("INSERT INTO guides (slug, title, category, summary, body, status, author_note, meta_description, lang, editor_note, published_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                                   (slug, guide["title"], guide["category"], guide["summary"], guide["body"], guide["status"], guide["author_note"], guide["meta_description"], guide["lang"], guide["editor_note"], now if guide["status"] == "published" else None, now))
                audit("create", "guide", guide_id, guide["title"])
                _tell_indexnow_guide(slug)
            flash("Guide saved.", "success")
            return redirect(url_for("admin.guide_edit", guide_id=guide_id))
        if row:
            guide.update(id=row["id"], slug=row["slug"])
    return render_template("admin/guide_form.html", guide=guide, errors=errors)


@bp.post("/guides/<int:guide_id>/delete")
@login_required
def guide_delete(guide_id):
    if request.form.get("confirm") != "delete":
        flash("Type delete to confirm.", "error")
        return redirect(url_for("admin.guide_edit", guide_id=guide_id))
    gone = query("SELECT slug FROM guides WHERE id = ?", (guide_id,), one=True)
    execute("DELETE FROM guides WHERE id = ?", (guide_id,))
    if gone:
        try:
            from . import indexnow
            indexnow.after_removed(f"/guides/{gone['slug']}")
        except Exception:
            pass
    audit("delete", "guide", guide_id)
    flash("Guide deleted.", "success")
    return redirect(url_for("admin.guides"))


# ---------------------------------------------------------------- inbox

@bp.route("/reports", methods=["GET", "POST"])
@login_required
def reports():
    if request.method == "POST":
        rid = request.form.get("id", "")
        if rid.isdigit():
            execute("UPDATE reports SET status = 'resolved' WHERE id = ?", (int(rid),))
            audit("resolve", "report", int(rid))
        return redirect(url_for("admin.reports"))
    rows = query("SELECT r.*, o.title, o.kind, o.slug, o.id AS oid FROM reports r JOIN opportunities o ON o.id = r.opportunity_id "
                 "ORDER BY r.status = 'resolved', r.created_at DESC LIMIT 300")
    return render_template("admin/reports.html", rows=rows)


@bp.route("/messages", methods=["GET", "POST"])
@login_required
def messages():
    if request.method == "POST":
        mid = request.form.get("id", "")
        if mid.isdigit():
            execute("UPDATE messages SET handled = 1 WHERE id = ?", (int(mid),))
        return redirect(url_for("admin.messages"))
    return render_template("admin/messages.html", rows=query("SELECT * FROM messages ORDER BY handled, created_at DESC LIMIT 300"))


@bp.route("/subscribers")
@login_required
def subscribers():
    rows = query("SELECT * FROM subscribers ORDER BY created_at DESC")
    if request.args.get("format") == "csv":
        audit("export", "subscribers")
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["email", "interests", "consent_at"])
        for r in rows:
            w.writerow([r["email"], r["interests"], r["consent_at"]])
        return Response(buf.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=career-scholar-subscribers.csv"})
    from .alerts import smtp_configured
    last = query("SELECT * FROM alert_sends ORDER BY id DESC LIMIT 1", one=True)
    return render_template("admin/subscribers.html", rows=rows, smtp=smtp_configured(), last=last)


# ---------------------------------------------------------------- settings and system

SETTING_FIELDS = [
    ("site_name", "Site name", 80),
    ("tagline", "Tagline", 120),
    ("owner_name", "Owner or company name (shown on About and legal pages)", 120),
    ("contact_email", "Public contact email", 254),
    ("postal_address", "Postal address (optional, recommended for AdSense review)", 300),
    ("adsense_publisher_id", "AdSense publisher ID (ca-pub-…) — leave empty until AdSense approves the site", 40),
    ("ga_measurement_id", "Google Analytics 4 measurement ID (G-…) — optional", 20),
    ("search_console_token", "Google Search Console HTML-tag verification token — optional", 100),
    ("bing_verification_token", "Bing Webmaster Tools meta-tag verification code (msvalidate.01) — optional", 100),
    ("editor_name", "Editor's name (shown on guides and the About page as the person responsible for content)", 120),
    ("editor_bio", "Editor's short bio (one or two sentences: background and why you run the site)", 400),
    ("contact_whatsapp", "WhatsApp number for readers to contact you, with country code (e.g. +92 300 1234567) — optional", 30),
    ("whatsapp_url", "WhatsApp channel link (https://whatsapp.com/channel/…) — optional", 300),
    ("telegram_url", "Telegram channel link (https://t.me/…) — optional", 300),
    ("facebook_url", "Facebook page link — optional", 300),
]


@bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings_page():
    errors = {}
    values = {r["key"]: r["value"] for r in query("SELECT key, value FROM settings")}
    if request.method == "POST":
        new = {k: clean(request.form.get(k), n) for k, _, n in SETTING_FIELDS}
        if new["contact_email"] and not valid_email(new["contact_email"]):
            errors["contact_email"] = "Enter a valid email address."
        if new["adsense_publisher_id"] and not (new["adsense_publisher_id"].startswith("ca-pub-") and new["adsense_publisher_id"][7:].isdigit()):
            errors["adsense_publisher_id"] = "The ID looks like ca-pub-1234567890123456."
        if new["ga_measurement_id"] and not (new["ga_measurement_id"].startswith("G-") and new["ga_measurement_id"][2:].isalnum()):
            errors["ga_measurement_id"] = "The ID looks like G-XXXXXXXXXX."
        if new["search_console_token"] and not all(ch.isalnum() or ch in "-_" for ch in new["search_console_token"]):
            errors["search_console_token"] = "Paste only the content value from the meta tag."
        if new["bing_verification_token"] and not all(ch.isalnum() or ch in "-_" for ch in new["bing_verification_token"]):
            errors["bing_verification_token"] = "Paste only the content value from the meta tag."
        for k in ("whatsapp_url", "telegram_url", "facebook_url"):
            if new.get(k) and not valid_https_url(new[k]):
                errors[k] = "Use a full https:// link."
        if not errors:
            for k, v in new.items():
                execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (k, v))
            audit("update", "settings")
            flash("Settings saved.", "success")
            return redirect(url_for("admin.settings_page"))
        values.update(new)
    return render_template("admin/settings.html", fields=SETTING_FIELDS, values=values, errors=errors)


@bp.route("/automation", methods=["GET", "POST"])
@login_required
def automation():
    from . import autoimport as AI
    errors = {}
    keys = ["import_enabled", "import_publish", "import_feeds", "import_google_queries", "expire_delete_days", "expire_scope", "import_keep_days",
            "ai_write_enabled", "ai_write_per_run", "weekly_digest", "import_index_unchecked"]
    values = {k: AI.setting(k) for k in keys}
    if request.method == "POST":
        new = {k: (request.form.get(k) or "").strip() for k in keys}
        new["import_feeds"] = new["import_feeds"][:4000]
        new["import_google_queries"] = new["import_google_queries"][:2000]
        for k in ("import_enabled", "import_publish", "ai_write_enabled", "weekly_digest", "import_index_unchecked"):
            new[k] = "yes" if new[k] == "yes" else "no"
        new["expire_scope"] = new["expire_scope"] if new["expire_scope"] in ("none", "imported", "all") else "none"
        for k, lo, hi in (("expire_delete_days", 0, 365), ("import_keep_days", 7, 365), ("ai_write_per_run", 0, 30)):
            if not new[k].isdigit() or not lo <= int(new[k]) <= hi:
                errors[k] = f"Enter a whole number from {lo} to {hi}."
        _s, problems = AI.parse_sources(new["import_feeds"])
        if problems:
            errors["import_feeds"] = " ".join(problems[:3])
        _q, problems = AI.parse_queries(new["import_google_queries"])
        if problems:
            errors["import_google_queries"] = " ".join(problems[:3])
        if not errors:
            for k, v in new.items():
                AI.put_setting(k, v)
            audit("update", "automation")
            flash("Automation settings saved.", "success")
            return redirect(url_for("admin.automation"))
        values.update(new)
    import os
    from . import aiwrite
    return render_template("admin/automation.html", v=values, errors=errors, last_run=AI.setting("import_last_run"),
                           ai_ready=aiwrite.configured(), ai_model=aiwrite.model_name(),
                           ai_written=query("SELECT COUNT(*) n FROM opportunities WHERE ai_written_at IS NOT NULL", one=True)["n"],
                           ai_waiting=query("SELECT COUNT(*) n FROM opportunities WHERE source_type = 'import' AND ai_written_at IS NULL AND ai_attempts < 3", one=True)["n"],
                           report=AI.setting("import_last_report"),
                           google_ready=bool(os.environ.get("GOOGLE_CSE_KEY") and os.environ.get("GOOGLE_CSE_CX")),
                           imported=query("SELECT COUNT(*) n FROM opportunities WHERE source_type = 'import'", one=True)["n"],
                           pending_imported=query("SELECT COUNT(*) n FROM opportunities WHERE source_type = 'import' AND status = 'pending'", one=True)["n"])


@bp.post("/automation/run")
@login_required
def automation_run():
    from flask import current_app
    from . import autoimport as AI
    AI.start_background(current_app._get_current_object())
    audit("run", "automation")
    flash("The import started in the background. Reload this page in a minute to see the result.", "success")
    return redirect(url_for("admin.automation"))


@bp.post("/automation/prune")
@login_required
def automation_prune():
    from . import autoimport as AI
    if AI.setting("expire_scope", "none") == "none":
        flash("Nothing was removed: the setting is \"Never delete\", so closed listings stay online. "
              "Choose another option below to delete them.", "success")
        return redirect(url_for("admin.automation"))
    n = AI.prune_expired()
    audit("prune", "automation", None, f"{n} deleted")
    flash(f"{n} expired listing{'s' if n != 1 else ''} deleted.", "success")
    return redirect(url_for("admin.automation"))


@bp.route("/ai-visibility")
@login_required
def ai_visibility():
    """What this server saw from AI crawlers and AI assistants (counters only; see visibility.py for what that can and cannot say)."""
    from . import indexnow
    from . import visibility as VIS
    days = request.args.get("days", "30")
    days = int(days) if days in ("7", "30", "90") else 30
    data = VIS.report(days)
    if request.args.get("format") == "csv":
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["since", "kind", "source", "path", "hits"])
        for r in query("SELECT kind, source, path, SUM(hits) AS hits FROM ai_visits WHERE day >= ? GROUP BY kind, source, path ORDER BY kind, hits DESC", (data["since"],)):
            w.writerow([data["since"], r["kind"], r["source"], r["path"], r["hits"]])
        return Response(buf.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment; filename=scholar-career-ai-visibility.csv"})
    return render_template("admin/ai_visibility.html", data=data, days=days, indexnow=indexnow.status(), today=iso_utc()[:10])


@bp.route("/quality")
@login_required
def quality():
    from . import quality as Q
    found = Q.data_issues()
    groups = {sev: [i for i in found if i["severity"] == sev] for sev in (Q.ERROR, Q.WARN, Q.REVIEW, Q.INFO)}
    return render_template("admin/quality.html", groups=groups, counts=Q.summary(found), checked=iso_utc())


@bp.route("/system")
@login_required
def system():
    errors = query("SELECT * FROM system_errors ORDER BY created_at DESC LIMIT 100")
    log = query("SELECT a.*, u.email FROM audit_log a LEFT JOIN admin_users u ON u.id = a.admin_id ORDER BY a.created_at DESC LIMIT 100")
    migrations = query("SELECT * FROM schema_migrations ORDER BY version")
    from .persistence import describe_current_app
    return render_template("admin/system.html", errors=errors, log=log, migrations=migrations, storage=describe_current_app())


@bp.route("/matcher", methods=["GET", "POST"])
@login_required
def matcher_admin():
    """Matcher and Scholar AI: real counts from our own tables, and the AI settings. No student data is stored, so none is shown."""
    from .scholar_ai import usage
    from .scholar_ai.provider import AIError
    from .scholar_ai import openrouter_client, orchestrator
    models = None
    backup_check = None
    if request.method == "POST" and request.form.get("action") == "models":
        try:
            models = usage.provider().list_models()
        except AIError as exc:
            flash(exc.message, "error")
    elif request.method == "POST" and request.form.get("action") == "backup_models":   # public list, no key, no cost
        backup_check = openrouter_client.model_report(usage.backup_models() or openrouter_client.parse_models(request.form.get("ai_backup_models", "")))
        if not backup_check:
            flash("No free backup model is configured yet.", "error")
    elif request.method == "POST" and request.form.get("action") == "backup_quota":   # a read-only call that costs nothing
        try:
            status = orchestrator.refresh_backup_quota()
            flash("Backup allowance read: %s of %s free requests used today." % (status["used"], status["limit"]) if status and status["limit"] is not None else "The backup did not report an allowance.", "success")
        except AIError as exc:
            flash(exc.message, "error")
        return redirect(url_for("admin.matcher_admin"))
    elif request.method == "POST":
        model = clean(request.form.get("ai_model"), 80)
        daily, hourly = request.form.get("ai_daily_limit", ""), request.form.get("ai_hourly_ip_limit", "")
        enabled = "yes" if request.form.get("ai_enabled") == "yes" else "no"
        # Blank retention fields mean "leave as they are" (older forms do not send them).
        keep = request.form.get("data_retention_days", "").strip() or str(usage.retention_days())
        chat_keep = request.form.get("chat_retention_days", "").strip() or str(usage.chat_retention_days())
        lo, hi = usage.RETENTION_RANGE
        if not (daily.isdigit() and hourly.isdigit()) or not re.fullmatch(r"[A-Za-z0-9._:/-]*", model):
            flash("Limits must be whole numbers and the model name may use letters, digits and . _ : / - only.", "error")
            return redirect(url_for("admin.matcher_admin"))
        if not (keep.isdigit() and lo <= int(keep) <= hi) or not (chat_keep.isdigit() and (int(chat_keep) == 0 or lo <= int(chat_keep) <= hi)):
            flash(f"Retention must be between {lo} and {hi} days (browser conversations may also be 0 for 'never remove').", "error")
            return redirect(url_for("admin.matcher_admin"))
        backup_text = request.form.get("ai_backup_models")
        backup_limit = request.form.get("ai_backup_daily_limit", "").strip() or usage.setting("ai_backup_daily_limit")
        backup_on = "yes" if request.form.get("ai_backup_enabled") == "yes" else "no"
        typed = [p for p in re.split(r"[,\s]+", backup_text or "") if p]
        if backup_text is not None and (len(typed) != len(openrouter_client.parse_models(backup_text)) or not str(backup_limit).isdigit()):
            flash("Backup models must be free models (ids ending in :free, or openrouter/free), at most 4, and the backup limit a whole number. Paid models are never accepted.", "error")
            return redirect(url_for("admin.matcher_admin"))
        verified = None   # True: found in Groq's live list. False: not found. None: could not be checked.
        if model and usage.provider().configured():
            try:
                verified = model in usage.provider().list_models()
            except AIError:
                verified = None
        if verified is False:
            flash(f"Groq does not list the model \"{model}\" for your key, so it was not saved. Use 'Check available models' to see the current list.", "error")
            return redirect(url_for("admin.matcher_admin"))
        for key, value in (("ai_model", model), ("ai_daily_limit", daily), ("ai_hourly_ip_limit", hourly), ("ai_enabled", enabled), ("data_retention_days", keep), ("chat_retention_days", chat_keep),
                           *((("ai_backup_models", ", ".join(openrouter_client.parse_models(backup_text))),) if backup_text is not None else ()),
                           ("ai_backup_daily_limit", str(backup_limit)), *((("ai_backup_enabled", backup_on),) if backup_text is not None else ())):
            execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value))
        audit("update", "matcher_settings", detail=f"model={model or 'none'} verified={verified} daily={daily} hourly={hourly} enabled={enabled} keep={keep} chat_keep={chat_keep}")
        if model and verified is None:
            flash("Settings saved, but the model could not be checked against Groq's live list (is GROQ_API_KEY set and Groq reachable?). Chats will fail if the name is wrong.", "error")
        else:
            flash("Scholar AI settings saved.", "success")
        return redirect(url_for("admin.matcher_admin"))
    day = iso_utc()[:10]
    since = iso_utc(utcnow() - __import__("datetime").timedelta(days=30))
    ai = query("SELECT status, COUNT(*) n, SUM(prompt_tokens) pt, SUM(completion_tokens) ct FROM ai_usage_log WHERE created_at >= ? GROUP BY status", (since,))
    errors = query("SELECT error_code, COUNT(*) n FROM ai_usage_log WHERE created_at >= ? AND status != 'ok' GROUP BY error_code ORDER BY n DESC", (since,))
    runs = query("SELECT COUNT(*) n FROM matcher_events WHERE event = 'match_run' AND created_at >= ?", (since,), one=True)["n"]
    open_n = query("SELECT COUNT(*) n FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?)", (iso_utc(),), one=True)["n"]
    expired = query("SELECT id, title, deadline_date FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND deadline_utc < ? ORDER BY deadline_utc DESC LIMIT 25", (iso_utc(),))
    expired_n = query("SELECT COUNT(*) n FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND deadline_utc < ?", (iso_utc(),), one=True)["n"]
    gaps = {label: query(f"SELECT COUNT(*) n FROM opportunities WHERE kind = 'scholarship' AND status = 'published' AND {cond}", one=True)["n"]
            for label, cond in (("No deadline", "deadline_date IS NULL AND rolling = 0"), ("No list of eligible nationalities", "eligible_countries = ''"),
                                ("No minimum marks", "min_marks = ''"), ("No field of study", "field_of_study = ''"),
                                ("Not fully verified", "verification_status != 'verified'"))}
    return render_template("admin/matcher.html", ai=ai, errors=errors, runs=runs, open_n=open_n, expired=expired, expired_n=expired_n, gaps=gaps,
                           used_today=usage.used_today(), daily=usage.daily_limit(), hourly=usage.hourly_ip_limit(), model=usage.model(),
                           model_setting=usage.setting("ai_model"), enabled=usage.setting("ai_enabled"), key_set=usage.provider().configured(), models=models,
                           retention=usage.retention_days(), chat_retention=usage.chat_retention_days(), blockers=usage.blockers(),
                           providers=orchestrator.admin_status(), backup_models=", ".join(usage.backup_models()), backup_limit=usage.backup_daily_limit(),
                           backup_enabled=usage.setting("ai_backup_enabled"), backup_key_set=openrouter_client.OpenRouterProvider().configured(), backup_check=backup_check)


# ---------------------------------------------------------------- eligibility data completion (Matcher)

ELIG_PER_PAGE = 40


@bp.route("/eligibility")
@login_required
def eligibility_queue():
    """Every published scholarship with the eligibility facts it still lacks. Nothing is filled in automatically."""
    from .matcher import review as R
    f = request.args.get("f", "all")
    f = f if f in ("all", "pending", "in_progress", "complete", "ready") else "all"
    q = clean(request.args.get("q"), 80)
    try:
        page = max(1, int(request.args.get("page", "1")))
    except ValueError:
        page = 1
    reviews = R.load()
    rows = []
    for o in query("SELECT * FROM opportunities WHERE kind = 'scholarship' AND status = 'published' ORDER BY title"):
        if q and q.lower() not in (o["title"] + " " + o["organization"]).lower():
            continue
        rev = reviews.get(o["id"]) or R.default()
        miss = R.missing(o, rev)
        ready = not R.blockers(o, rev)
        if f in ("pending", "in_progress", "complete") and rev["completion"] != f:
            continue
        if f == "ready" and not (ready and rev["completion"] != "complete"):
            continue
        rows.append({"o": o, "rev": rev, "missing": miss, "ready": ready})
    # least complete first, so the work that matters most is at the top
    rows.sort(key=lambda r: (r["rev"]["completion"] == "complete", -len(r["missing"]), r["o"]["title"]))
    total = len(rows)
    counts = {"all": 0, "pending": 0, "in_progress": 0, "complete": 0}
    for o in query("SELECT id FROM opportunities WHERE kind = 'scholarship' AND status = 'published'"):
        counts["all"] += 1
        counts[(reviews.get(o["id"]) or R.default())["completion"]] += 1
    pages = max(1, -(-total // ELIG_PER_PAGE))
    page = min(page, pages)
    return render_template("admin/eligibility.html", rows=rows[(page - 1) * ELIG_PER_PAGE: page * ELIG_PER_PAGE], total=total, page=page, pages=pages,
                           f=f, q=q, counts=counts, R=R)


@bp.route("/eligibility/<int:opp_id>", methods=["GET", "POST"])
@login_required
def eligibility_review(opp_id):
    from .matcher import review as R
    row = query("SELECT * FROM opportunities WHERE id = ? AND kind = 'scholarship'", (opp_id,), one=True)
    if not row:
        abort(404)
    rev = R.load([opp_id]).get(opp_id) or R.default()
    if request.method == "POST":
        new, err = R.parse_form(request.form)
        if err is None and new["completion"] == "complete":
            blockers = R.blockers(row, new)
            if blockers:
                err = "This review cannot be marked complete yet: " + "; ".join(blockers) + ". Fix the listing fields first, or leave it in progress."
        if err:
            flash(err, "error")
            rev = {**rev, **(new or {})}
        else:
            R.save(opp_id, new, current_admin()["id"])
            audit("update", "eligibility_review", opp_id, detail=f"completion={new['completion']} age_policy={new['age_policy']}")
            flash("Eligibility review saved.", "success")
            return redirect(url_for("admin.eligibility_review", opp_id=opp_id))
    return render_template("admin/eligibility_review.html", o=row, rev=rev, missing=R.missing(row, rev), blockers=R.blockers(row, rev), R=R)
