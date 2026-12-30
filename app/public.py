"""Public pages: home, discovery, details, guides, static pages, SEO files."""

import json
import os
import re
from urllib.parse import urlencode

from flask import (Blueprint, Response, abort, current_app, flash, jsonify, redirect, render_template,
                   request, send_from_directory, url_for)
from markupsafe import Markup
from werkzeug.datastructures import MultiDict

from . import countries as C
from . import growth as GR
from . import opportunities as O
from . import compare as CP
from . import schema as SC
from . import seo
from . import taxonomy as T
from .db import execute, query
from .security import rate_limited
from .utils import listing_path, clean, encode_path, human_date, iso_utc, plain_text, valid_email

bp = Blueprint("public", __name__)


TITLE_MAX = 60  # search results show about this many characters of a title


def fit_title(title, brand="Scholar Career"):
    """Keep a generated title inside what search results display.

    A long "Name | Organisation" tail is swapped for the site name, then dropped,
    and only as a last resort is the name itself cut, at a word boundary."""
    if len(title) <= TITLE_MAX:
        return title
    head, sep, _tail = title.rpartition(" | ")
    if not sep:
        head = title
    if len(head) > TITLE_MAX and " (" in head:
        head = head.rsplit(" (", 1)[0]  # a long bracket such as "(Member and Non-Member State)" goes first
    if len(head) + len(brand) + 3 <= TITLE_MAX:
        return f"{head} | {brand}"
    if len(head) <= TITLE_MAX:
        return head
    window = head[:TITLE_MAX]
    breaks = [window.rfind(sep) for sep in (": ", " \u2013 ", " - ", ", ")]
    if max(breaks) >= 28:  # a natural break keeps the name whole and needs no ellipsis
        return window[:max(breaks)]
    cut = head[:TITLE_MAX - 1].rsplit(" ", 1)[0].rstrip(" ,;:-|(")
    return cut + "\u2026"


def page_meta(title, description, path=None, noindex=False, og_type="website", fit=True):
    site = current_app.config["SITE_URL"]
    return {
        "title": fit_title(title) if fit else title,
        "description": plain_text(description, 158),
        "canonical": site + encode_path(path if path is not None else request.path),
        "noindex": noindex,
        "og_type": og_type,
    }


def index_unchecked_imports():
    row = query("SELECT value FROM settings WHERE key = 'import_index_unchecked'", one=True)
    return bool(row) and row["value"] == "yes"


def json_ld(data):
    # Escape "<" so the JSON can never close the script element.
    return Markup(json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))


# ---------------------------------------------------------------- home

@bp.route("/")
def home():
    site = current_app.config["SITE_URL"]
    from . import load_settings
    settings = load_settings()
    ld = json_ld({
        "@context": "https://schema.org",
        "@graph": [SC.organization(site, settings, logo_url=site + url_for("static", filename="img/logo-512.png", v=None), full=True),
                   SC.website(site, settings)],
    })
    from .alerts import smtp_configured
    listing = _home_listing()
    prefer = ["scholarship-types-fully-funded-partial-and-more", "writing-a-motivation-letter-that-answers-the-question",
              "scholarship-document-checklist", "language-tests-ielts-toefl-and-alternatives",
              "writing-a-statement-of-purpose", "how-to-check-a-scholarship-is-real"]
    rows = query("SELECT slug, title, summary, category, LENGTH(body) AS body_len FROM guides WHERE status = 'published'")
    order = {slug: i for i, slug in enumerate(prefer)}
    guides = sorted(rows, key=lambda g: (order.get(g["slug"], 99), g["title"]))[:6]
    photo = os.path.exists(os.path.join(current_app.static_folder, "img", "editor.jpg"))
    from .cv_themes import THEMES
    return render_template(
        "home.html",
        cv_theme_count=len(THEMES),
        meta=page_meta("Scholar Career: Scholarships, Jobs and Research Internships",
                       "Find scholarships, university jobs and research internships from official sources around the world. "
                       "Filter by country, degree and funding, see real deadlines, and apply on the official website.", "/",
                       noindex=bool(request.args)),
        countries=GR.country_breakdown()[:8],
        landing_links=GR.landing_links(),
        guides=guides,
        n_guides=len(rows),
        alerts_on=smtp_configured(),
        editor_photo=photo,
        ld=ld,
        **listing,
    )


HOME_TYPES = [("all", "All", "grid"), ("scholarship", "Scholarships", "cap"), ("job", "Jobs", "briefcase"), ("internship", "Internships", "laptop")]
HOME_FUNDING = ["fully_funded", "partially_funded", "research", "tuition_waiver"]


def _home_listing():
    """The opportunities section on the home page: type tabs, filters, sort and pages, all from the database."""
    t = request.args.get("type", "all")
    t = t if t in {c for c, _l, _i in HOME_TYPES} else "all"
    kind = {"scholarship": "scholarship", "job": "job", "internship": "job"}.get(t)
    extra = []
    if t == "job":
        extra.append(("COALESCE(job_category, '') != 'internship'", []))
    elif t == "internship":
        extra.append(("job_category = 'internship'", []))
    args = MultiDict([(k, v) for k, v in request.args.items(multi=True)
                      if k in ("country", "lv", "funding", "deadline_before", "org", "sort")])
    page = request.args.get("page", "1")
    page = int(page) if page.isdigit() else 1
    items, total, active = O.search(kind, args, page, extra=extra, default_sort="mixed" if t == "all" else "featured")
    pages = max(1, -(-total // O.PAGE_SIZE))
    page = min(page, pages)
    country = (request.args.get("country") or "").upper()
    return {
        "items": items, "total": total, "active": active, "page": page, "pages": pages, "type": t,
        "types": HOME_TYPES, "home_funding": [(c, T.label(T.FUNDING_TYPES, c)) for c in HOME_FUNDING],
        "args": request.args, "sort": request.args.get("sort") or "featured",
        "country_value": country if C.valid(country) else "",
        "first": (page - 1) * O.PAGE_SIZE + 1 if total else 0, "last": min(page * O.PAGE_SIZE, total),
        "url_without": _url_without,
    }


# ---------------------------------------------------------------- discovery

def _url_without(key=None, value=None, **replace):
    """Current URL minus one filter (and minus page), optionally replacing values."""
    items = [(k, v) for k, v in request.args.items(multi=True)
             if k != "page" and k not in replace and not (k == key and (value is None or v == value))]
    items += [(k, v) for k, v in replace.items() if v not in (None, "")]
    return request.path + ("?" + urlencode(items) if items else "")


INTERNSHIP_PRESET = ("category", "internship")


def _discover(kind, variant=None):
    page = request.args.get("page", "1")
    page = int(page) if page.isdigit() else 1
    args = request.args
    if variant == "internship":
        # Research internships are jobs in the "internship" category; the category is fixed on this page.
        args = MultiDict([(k, v) for k, v in request.args.items(multi=True) if k != "category"] + [INTERNSHIP_PRESET])
    extra = []
    if kind == "job" and variant is None and not request.args.getlist("category"):
        # University jobs; research internships have their own page and tab.
        extra.append(("COALESCE(job_category, '') != 'internship'", []))
    items, total, active = O.search(kind, args, page, extra=extra)
    if variant == "internship":
        active = [a for a in active if a[0] != "category"]
    pages = max(1, -(-total // O.PAGE_SIZE))
    if page > pages and total:
        abort(404)
    # Filtered or paginated result pages are not indexed; the clean list is.
    noindex = bool(active) or page > 1 or request.args.get("sort")
    country = (request.args.get("country") or "").upper()
    copy = {
        "scholarship": ("Scholarships from official sources | Scholar Career",
                        "Find open scholarships for intermediate, bachelor's, master's and PhD students, with deadlines, "
                        "eligibility and language requirements checked against official sources."),
        "job": ("University jobs: faculty, postdoc and research posts | Scholar Career",
                "Find university jobs, postdoctoral posts and technical roles with closing dates and official application links."),
        "internship": ("Research internships for students | Scholar Career",
                       "Summer research fellowships and student programmes at universities and research centres, with deadlines "
                       "and official application links."),
    }[variant or kind]
    ld = None
    if not noindex:  # only the clean, indexable list describes itself; filtered and paged lists stay quiet
        from . import load_settings
        site = current_app.config["SITE_URL"]
        hub_path, hub_name = {"scholarship": ("/scholarships", "Scholarships"), "job": ("/jobs", "University jobs"),
                              "internship": ("/internships", "Research internships")}[variant or kind]
        hub_list = SC.item_list(site, hub_name, items)
        hub_list["numberOfItems"] = total
        ld = json_ld({"@context": "https://schema.org", "@graph": [
            SC.webpage(site, hub_path, copy[0].split(" | ")[0], copy[1], load_settings(), page_type="CollectionPage"),
            SC.breadcrumb(site, [("Home", "/"), (hub_name, hub_path)], hub_path), hub_list]})
    return render_template(
        "discover.html",
        ld=ld,
        kind=kind,
        variant=variant or kind,
        items=items,
        total=total,
        page=page,
        pages=pages,
        active=active,
        args=request.args,
        country_value=country if (C.valid(country) or country == "WW") else "",
        nat_sel=(request.args.get("nat") or "").upper() if C.valid((request.args.get("nat") or "").upper()) else "",
        url_without=_url_without,
        meta=page_meta(copy[0], copy[1], noindex=noindex),
    )


@bp.route("/scholarships")
def scholarships():
    return _discover("scholarship")


@bp.route("/jobs")
def jobs():
    return _discover("job")


@bp.route("/internships")
def research_internships():
    return _discover("job", variant="internship")


@bp.route("/research-internships")
def research_internships_old():
    """The old address. Permanent redirect, keeping any filters."""
    return redirect(url_for("public.research_internships", **request.args.to_dict(flat=False)), 301)


@bp.route("/internships/<slug>")
def internship_detail(slug):
    opp = O.get_by_slug("job", slug)
    if opp and opp["job_category"] != "internship":
        return redirect(f"/jobs/{slug}", 301)
    return _detail("job", slug)


@bp.route("/archive")
def archive():
    return redirect(url_for("public.scholarships", state="closed"))


# Categories that are real employment vacancies. "internship" (summer schools, student fellowships, research
# programmes for students) is deliberately absent: Google's job-posting rules are for jobs, not for programmes.
JOBPOSTING_CATEGORIES = {"faculty", "postdoc", "research_software", "technical", "administration", "other"}


# Pay and reference number are added to a JobPosting only when the listing's own verified text states them in one plain,
# unambiguous form. Anything more complicated (several pay scales, "first year ... fourth year", no unit) is left out.
_PAY_CURRENCIES = {"EUR", "GBP", "USD", "CAD", "AUD", "NZD", "CHF", "SEK", "NOK", "DKK", "SGD", "JPY"}
_PAY_UNITS = {"month": "MONTH", "annum": "YEAR", "year": "YEAR", "week": "WEEK", "hour": "HOUR"}
_AMOUNT = r"\d{1,3}(?:,\d{3})*(?:\.\d+)?"
_PAY = re.compile(rf"^(?P<from>From\s+)?(?P<cur>[A-Z]{{3}})\s(?P<a>{_AMOUNT})(?:\s+to\s+(?P=cur)\s(?P<b>{_AMOUNT}))?(?:\s+gross)?\s+per\s+(?P<per>month|annum|year|week|hour)\b")
_REFERENCE = re.compile(r"\bReference number\s+([A-Z0-9][A-Z0-9/\-]{3,})")


def _number(text):
    n = float(text.replace(",", ""))
    return int(n) if n == int(n) else n


def _base_salary(opp):
    """schema.org MonetaryAmount from verified salary text such as "EUR 2,300 gross per month" or "GBP 43,099 to GBP 59,390
    per annum"; None for anything else (the pay is then simply not marked up)."""
    text = (opp.get("salary_text") or "").strip()
    m = _PAY.match(text) if opp.get("salary_verified") and text else None
    if not m or m["cur"] not in _PAY_CURRENCIES:
        return None
    value = {"@type": "QuantitativeValue", "unitText": _PAY_UNITS[m["per"]]}
    low = _number(m["a"])
    if m["b"]:
        high = _number(m["b"])
        if high <= low:
            return None
        value.update(minValue=low, maxValue=high)
    elif m["from"]:
        value["minValue"] = low
    else:
        value["value"] = low
    return {"@type": "MonetaryAmount", "currency": m["cur"], "value": value}


def _job_reference(opp):
    """The employer's own reference number when the listing quotes it as "Reference number X"; else None."""
    for key in ("important_dates", "overview"):
        m = _REFERENCE.search(opp.get(key) or "")
        if m:
            return m.group(1)
    return None


def _job_posting(opp):
    """schema.org JobPosting for a genuine, open, verified employment vacancy, else None.

    Every value comes from the listing: nothing is invented. A post needs a verified publication date
    (datePosted), a deadline (validThrough), a country, a verified status and a vacancy category."""
    if (opp["kind"] != "job" or opp["job_category"] not in JOBPOSTING_CATEGORIES or opp["state"] == "closed"
            or opp["verification_status"] != "verified" or not (opp["published_date"] and opp["deadline_utc"] and opp["country_code"])):
        return None
    address = {"@type": "PostalAddress", "addressCountry": opp["country_code"]}
    if opp["city"]:
        address["addressLocality"] = opp["city"]
    posting = {
        "@type": "JobPosting",
        "title": opp["title"],
        "description": opp["overview"] or opp["summary"],
        "datePosted": opp["published_date"],
        "validThrough": opp["deadline_utc"],
        "hiringOrganization": {"@type": "Organization", "name": opp["organization"]},
        "jobLocation": {"@type": "Place", "address": address},
    }
    types = {"full_time": "FULL_TIME", "part_time": "PART_TIME", "contract": "TEMPORARY"}
    emp = [types[t] for t in T.split_multi(opp["employment_types"]) if t in types]
    if emp:
        posting["employmentType"] = emp
    salary = _base_salary(opp)
    if salary:
        posting["baseSalary"] = salary
    reference = _job_reference(opp)
    if reference:
        posting["identifier"] = {"@type": "PropertyValue", "name": opp["organization"], "value": reference}
    return posting


def _detail_description(opp):
    """Meta description of a listing page. A recurring programme that has closed says so and, when known,
    when the next call is expected, instead of repeating text that invites people to apply now."""
    if opp["state"] == "closed" and opp["recurring"]:
        note = opp["next_cycle_note"] or "Check the official page for the next call."
        return f"The call with the deadline {opp['deadline_human']} has closed. {note} {opp['summary']}".strip()
    return opp["meta_description"] or opp["summary"] or opp["overview"]


def _detail(kind, slug):
    opp = O.get_by_slug(kind, slug)
    if not opp:
        abort(404)
    O.count_view(opp["id"])
    site = current_app.config["SITE_URL"]
    # Same section as the visible breadcrumb in detail.html: research internships sit under /research-internships.
    if kind == "scholarship":
        section, section_path = "Scholarships", "/scholarships"
    elif opp["job_category"] == "internship":
        section, section_path = "Research internships", "/internships"
    else:
        section, section_path = "Jobs & Internships", "/jobs"
    from . import load_settings
    settings = load_settings()
    checked = opp["verification_status"] != "awaiting"  # "last reviewed" only for a listing that was compared with its source
    page = SC.webpage(site, opp["path"], opp["title"], opp["meta_description"] or opp["summary"], settings,
                      modified=opp["content_modified_at"], published=opp["published_date"], reviewed=opp["last_verified_at"] if checked else None)
    page.update(SC.listing_properties(opp))
    graph = [
        page,
        SC.breadcrumb(site, [("Home", "/"), (section, section_path), (opp["title"], opp["path"])], opp["path"]),
    ]
    posting = _job_posting(opp)
    if posting:
        graph.append(posting)
    if opp["faq_all"]:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in opp["faq_all"]]})
    ld = json_ld({"@context": "https://schema.org", "@graph": graph})
    title = opp["meta_title"] or f"{opp['title']} | {opp['organization']}"
    # Imported listings nobody has checked yet stay out of search results until they are
    # checked (or the owner switches this on), so the site never promotes unchecked text.
    unchecked = opp["source_type"] == "import" and opp["verification_status"] == "awaiting" and not index_unchecked_imports()
    can_remind = bool(opp["deadline_date"]) and opp["state"] != "closed"
    return render_template(
        "detail.html",
        opp=opp,
        related=O.related(opp),
        hubs=GR.hubs_for(opp),
        guides_for=GR.related_guides(opp),
        gcal=GR.google_calendar_url(opp, site) if can_remind else "",
        can_remind=can_remind,
        share_url=site + opp["path"],
        og_image=url_for("public.og_image", kind=opp["kind"], slug=opp["slug"]),
        report_reasons=REPORT_REASONS,
        ld=ld,
        meta=page_meta(title, _detail_description(opp),
                       noindex=(opp["state"] == "closed" and not opp["recurring"]) or unchecked, og_type="article",
                       fit=not opp["meta_title"]),
    )


@bp.route("/scholarships/<slug>")
def scholarship_detail(slug):
    return _detail("scholarship", slug)


@bp.route("/jobs/<slug>")
def job_detail(slug):
    opp = O.get_by_slug("job", slug)
    if opp and opp["job_category"] == "internship":
        return redirect(f"/internships/{slug}", 301)   # internships live under /internships
    return _detail("job", slug)


@bp.route("/saved")
def saved():
    return render_template("saved.html", meta=page_meta("Saved opportunities | Scholar Career",
                           "Opportunities you saved on this device, with their deadlines.", noindex=True))


@bp.route("/api/suggest")
def api_suggest():
    """Up to 8 suggestions while typing in the search box: open listings first, then guides."""
    q = (request.args.get("q") or "").strip()[:80]
    if len(q) < 2:
        return jsonify([])
    match, params = O.text_match(q)
    rel, rel_params = O.relevance(q)
    # On a category page, only that category is suggested ("Jobs" suggests jobs).
    kind = request.args.get("kind") or ""
    only = {"scholarship": " AND kind = 'scholarship'", "job": " AND kind = 'job' AND COALESCE(job_category, '') != 'internship'",
            "internship": " AND kind = 'job' AND job_category = 'internship'"}.get(kind, "")
    rows = query(f"SELECT * FROM opportunities WHERE status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?) AND {match}{only} "
                 f"ORDER BY {rel} DESC, published_date DESC LIMIT 6", (iso_utc(), *params, *rel_params))
    out = []
    for r in rows:
        o = O.enrich(r)
        label = "Scholarship" if o["kind"] == "scholarship" else ("Internship" if o["job_category"] == "internship" else "Job")
        out.append({"title": o["title"], "url": o["path"], "type": label,
                    "meta": ", ".join(x for x in (o["organization"], o["country_name"]) if x)})
    for g in query("SELECT slug, title FROM guides WHERE status = 'published' AND title LIKE ? ORDER BY published_at DESC LIMIT 2",
                   (f"%{q}%",)) if not only else []:
        out.append({"title": g["title"], "url": f"/guides/{g['slug']}", "type": "Guide", "meta": ""})
    resp = jsonify(out[:8])
    resp.headers["Cache-Control"] = "public, max-age=300"
    return resp


@bp.route("/api/opportunities")
def api_opportunities():
    ids = (request.args.get("ids") or "").split(",")
    items = O.by_ids(ids)
    return jsonify([
        {k: o[k] for k in ("id", "kind", "title", "organization", "country_name", "country_flag", "path",
                           "state", "state_label", "deadline_human", "deadline_utc", "days_left")}
        for o in items
    ])


# ---------------------------------------------------------------- reports, contact, alerts

REPORT_REASONS = [
    ("deadline", "Deadline or dates are wrong"),
    ("closed", "The opportunity has closed"),
    ("link", "A link is broken or wrong"),
    ("details", "Eligibility or funding details are wrong"),
    ("scam", "This looks like a scam"),
    ("other", "Something else"),
]


@bp.post("/report/<int:opp_id>")
def report(opp_id):
    opp = query("SELECT id, kind, slug, job_category FROM opportunities WHERE id = ? AND status = 'published'", (opp_id,), one=True)
    if not opp:
        abort(404)
    back = listing_path(opp["kind"], opp["job_category"], opp["slug"])
    reason = request.form.get("reason", "")
    if reason not in {r for r, _ in REPORT_REASONS}:
        flash("Please choose what is wrong with this listing.", "error")
        return redirect(back + "#report")
    email = clean(request.form.get("email"), 254)
    if email and not valid_email(email):
        flash("That email address doesn't look right. Leave it empty if you prefer.", "error")
        return redirect(back + "#report")
    if rate_limited("report", 5, 60):
        abort(429)
    execute("INSERT INTO reports (opportunity_id, reason, details, email, created_at) VALUES (?, ?, ?, ?, ?)",
            (opp_id, reason, clean(request.form.get("details"), 2000), email, iso_utc()))
    flash("Thank you. We'll check this listing against the official source.", "success")
    return redirect(back + "#report")


CONTACT_TOPICS = ("Problem with a listing", "Partnership", "Feedback", "Other")


@bp.route("/contact", methods=["GET", "POST"])
def contact():
    errors, form = {}, {}
    if request.method == "POST":
        form = {k: clean(request.form.get(k), 4000 if k == "body" else 200) for k in ("name", "email", "subject", "body", "topic")}
        if form["topic"] not in CONTACT_TOPICS:
            form["topic"] = "Other"
        if not form["name"]:
            errors["name"] = "Please tell us your name."
        if not valid_email(form["email"]):
            errors["email"] = "Please enter an email address we can reply to, like name@example.com."
        if not form["subject"]:
            errors["subject"] = "Please add a short subject."
        if len(form["body"]) < 10:
            errors["body"] = "Please write a little more so we can help (at least 10 characters)."
        if not errors:
            if rate_limited("contact", 5, 60):
                abort(429)
            execute("INSERT INTO messages (name, email, subject, body, created_at) VALUES (?, ?, ?, ?, ?)",
                    (form["name"], form["email"], "[" + form["topic"] + "] " + form["subject"], form["body"], iso_utc()))
            flash("Thanks, your message has been received. We usually reply within a few working days.", "success")
            return redirect(url_for("public.contact"))
    from . import load_settings
    site = current_app.config["SITE_URL"]
    blurb = "Send a question, a correction or a partnership enquiry to Scholar Career."
    ld = json_ld({"@context": "https://schema.org", "@graph": [
        SC.webpage(site, "/contact", "Contact Scholar Career", blurb, load_settings(), page_type="ContactPage"),
        SC.breadcrumb(site, [("Home", "/"), ("Contact", "/contact")], "/contact")]})
    return render_template("contact.html", ld=ld, errors=errors, form=form,
                           meta=page_meta("Contact Scholar Career", blurb))


@bp.post("/alerts")
def alerts():
    email = clean(request.form.get("email"), 254)
    interests = [v for v in request.form.getlist("interest") if v in {"scholarship", "job"}]
    back = request.form.get("back") or ""
    # Only same-site paths, so the form can't be used to redirect people elsewhere.
    target = back if re.fullmatch(r"/[A-Za-z0-9/_\-]*", back) else url_for("public.home") + "#alerts"
    if not valid_email(email):
        flash("Please enter a valid email address for alerts.", "error")
        return redirect(target)
    if request.form.get("consent") != "yes":
        flash("Please tick the box to agree to receive opportunity alerts.", "error")
        return redirect(target)
    if rate_limited("alerts", 5, 60):
        abort(429)
    now = iso_utc()
    execute(
        "INSERT INTO subscribers (email, interests, consent_at, created_at) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(email) DO UPDATE SET interests = excluded.interests, consent_at = excluded.consent_at",
        (email.lower(), ",".join(interests), now, now),
    )
    from .alerts import smtp_configured
    if smtp_configured():
        flash("You're subscribed. You'll get one email a week with new opportunities, and every email has an unsubscribe link.", "success")
    else:
        flash("You're on the list for weekly opportunity emails. You can unsubscribe at any time from any email.", "success")
    return redirect(target)


# ---------------------------------------------------------------- guides

@bp.route("/guides")
def guides():
    category = request.args.get("category", "")
    if category in T.codes(T.GUIDE_CATEGORIES):
        rows = query("SELECT * FROM guides WHERE status = 'published' AND category = ? ORDER BY published_at DESC", (category,))
    else:
        category = ""
        rows = query("SELECT * FROM guides WHERE status = 'published' ORDER BY published_at DESC")
    title = {"scholarship": "Scholarship guides", "career": "Career guides"}.get(category, "Guides")
    ld = None
    if not category:
        from . import load_settings
        site = current_app.config["SITE_URL"]
        ld = json_ld({"@context": "https://schema.org", "@graph": [
            SC.webpage(site, "/guides", "Guides", "Practical, original guides on finding scholarships, preparing applications "
                       "and applying for university jobs.", load_settings(), page_type="CollectionPage"),
            SC.breadcrumb(site, [("Home", "/"), ("Guides", "/guides")], "/guides"),
            SC.item_list(site, "Guides", [{"path": f"/guides/{g['slug']}", "title": g["title"]} for g in rows])]})
    return render_template("guides.html", ld=ld, guides=rows, category=category, heading=title,
                           meta=page_meta(f"{title} | Scholar Career",
                                          "Practical, original guides on finding scholarships, preparing applications and applying for university jobs.",
                                          noindex=bool(category)))


@bp.route("/guides/<slug>")
def guide(slug):
    if slug in MOVED_GUIDES:
        return redirect(url_for("public.guide", slug=MOVED_GUIDES[slug]), 301)
    row = query("SELECT * FROM guides WHERE slug = ? AND status = 'published'", (slug,), one=True)
    if not row:
        abort(404)
    others = query("SELECT slug, title, summary, category, lang FROM guides WHERE status = 'published' AND id != ? AND lang = ? "
                   "ORDER BY (category = ?) DESC, published_at DESC LIMIT 3", (row["id"], row["lang"], row["category"]))
    site = current_app.config["SITE_URL"]
    from . import load_settings
    editor = (load_settings().get("editor_name") or "").strip()
    image = site + url_for("public.og_image", kind="guide", slug=row["slug"])
    article = {"@type": "Article", "headline": row["title"],
               "description": row["summary"], "image": image, "inLanguage": row["lang"],
               "author": {"@type": "Person", "name": editor} if editor else {"@type": "Organization", "name": "Scholar Career"},
               "publisher": {"@type": "Organization", "name": "Scholar Career", "url": site + "/"},
               "mainEntityOfPage": site + f"/guides/{row['slug']}"}
    # Real dates only: the publication date the guide carries, and a modification date once its text has really changed.
    for key, value in (("datePublished", row["published_at"]), ("dateModified", row["content_modified_at"])):
        real = SC.real_day(value)
        if real:
            article[key] = real
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": site + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": site + "/guides"},
        {"@type": "ListItem", "position": 3, "name": row["title"], "item": site + f"/guides/{row['slug']}"}]}
    ld = json_ld({"@context": "https://schema.org", "@graph": [article, crumbs]})
    return render_template("guide.html", guide=row, body=O.link_only_live_listings(row["body"]), others=others, ld=ld, listings_for=GR.related_listings(row),
                           share_url=site + f"/guides/{row['slug']}", og_image=url_for("public.og_image", kind="guide", slug=row["slug"]),
                           meta=page_meta(f"{row['title']} | Scholar Career", row["meta_description"] or row["summary"], og_type="article"))


@bp.route("/unsubscribe/<token>", methods=["GET", "POST"])
def unsubscribe(token):
    from .alerts import subscriber_from_token
    sub = subscriber_from_token(token)
    done = False
    if sub and request.method == "POST":
        execute("DELETE FROM subscribers WHERE id = ?", (sub["id"],))
        done = True
    return render_template("unsubscribe.html", sub=sub, done=done, token=token,
                           meta=page_meta("Unsubscribe | Scholar Career", "Stop opportunity alert emails.", noindex=True))


@bp.route("/search")
def site_search():
    q = (request.args.get("q") or "").strip()[:100]
    items, guides = GR.search(q)
    return render_template("search.html", q=q, items=items, guides=guides,
                           meta=page_meta(f"Search{': ' + q if q else ''} | Scholar Career",
                                          "Search scholarships, university jobs, research internships and guides on Scholar Career.", noindex=True))


@bp.route("/deadlines")
def deadlines():
    kind = request.args.get("kind", "")
    kind = kind if kind in ("scholarship", "job", "internship") else ""
    months, undated = GR.deadlines_by_month(kind)
    total = sum(len(m["items"]) for m in months)
    return render_template("deadlines.html", months=months, undated=undated, total=total, kind=kind,
                           meta=page_meta("Scholarship and university job deadlines calendar | Scholar Career",
                                          "Every open scholarship, university job and research internship on Scholar Career, grouped by deadline month, "
                                          "with days left and official links.", noindex=bool(kind)))


@bp.route("/calendar/<int:opp_id>.ics")
def calendar_file(opp_id):
    row = query("SELECT * FROM opportunities WHERE id = ? AND status = 'published'", (opp_id,), one=True)
    if not row:
        abort(404)
    opp = O.enrich(row)
    if not opp["deadline_date"] or opp["state"] == "closed":
        abort(404)
    resp = Response(GR.ics_for(opp, current_app.config["SITE_URL"]), mimetype="text/calendar")
    resp.headers["Content-Disposition"] = f'attachment; filename="deadline-{opp["slug"][:60]}.ics"'
    return resp


def _landing(spec, items, path, extra=None):
    site = current_app.config["SITE_URL"]
    indexable = len(items) >= GR.landing_min(spec)
    graph = [{"@type": "ItemList", "name": spec["h1"], "numberOfItems": len(items),
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": site + o["path"], "name": o["title"]}
                                  for i, o in enumerate(items[:30])]}]
    crumbs = [("Home", "/")] + ([("Countries", "/countries")] if (extra or {}).get("country") else []) + [(spec["title"], path)]
    from . import load_settings
    graph.append(SC.breadcrumb(site, crumbs, path))
    graph.insert(0, SC.webpage(site, path, spec["h1"], spec["meta"], load_settings(), page_type="CollectionPage",
                               modified=max([O.changed_at(o) for o in items if O.changed_at(o)], default=None)))
    if spec.get("faq"):
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in spec["faq"]]})
    guides = GR._guides_by_slugs(spec.get("guides", []), 3)
    return render_template("landing.html", spec=spec, items=items, guides=guides, extra=extra or {},
                           compare_links=CP.related_for_landing(path.strip("/")),
                           countries=GR.countries_with_listings(), links=[l for l in GR.landing_links() if l[1] != path],
                           ld=json_ld({"@context": "https://schema.org", "@graph": graph}),
                           meta=page_meta(f"{spec['title']} | Scholar Career", spec["meta"], path, noindex=not indexable))


def _landing_view(slug):
    spec = GR.LANDINGS[slug]
    items = GR.landing_items(spec)
    if len(items) < spec.get("min_open", 0):
        # An audience page without enough listings that state eligibility sends visitors to the international students
        # page. The redirect is temporary (302): the page comes back as soon as enough open listings state eligibility.
        return redirect("/" + spec["fallback"], 302)
    return _landing(spec, items, "/" + slug)


for _slug in GR.LANDINGS:
    bp.add_url_rule(f"/{_slug}", "landing_" + _slug.replace("-", "_"), (lambda sl: lambda: _landing_view(sl))(_slug))


@bp.route("/<keyfile>.txt")
def indexnow_key_file(keyfile):
    """The IndexNow ownership file: /<key>.txt contains the key. Served only while IndexNow is switched on."""
    from . import indexnow
    if not indexnow.enabled() or keyfile != indexnow.key():
        abort(404)
    return Response(indexnow.key(), mimetype="text/plain", headers={"Cache-Control": "public, max-age=3600"})


# ---------------------------------------------------------------- comparison tables

def _compare_faq(page):
    spec = page["spec"]
    return [("How are the listings in this table chosen?", " ".join(spec["rule"]) + " " + (spec.get("left_out") or "")),
            ("Is this a ranking?", "No. The rows are ordered by deadline, soonest first, and nothing is scored or called best. Compare the columns that matter to you, "
                                   "then open each listing and read the official page before you apply.")]


@bp.route("/compare")
def compare_index():
    site = current_app.config["SITE_URL"]
    from . import load_settings
    rows = CP.entries()
    graph = [SC.webpage(site, "/compare", "Comparison tables", "Side-by-side tables of open scholarships and research internships, built from the listings on Scholar Career.",
                        load_settings(), page_type="CollectionPage"),
             SC.breadcrumb(site, [("Home", "/"), ("Comparison tables", "/compare")], "/compare"),
             SC.item_list(site, "Comparison tables", [{"path": f"/compare/{slug}", "title": spec["title"]} for slug, spec, _n, _u in rows])]
    return render_template("compare_index.html", rows=rows, ld=json_ld({"@context": "https://schema.org", "@graph": graph}),
                           meta=page_meta("Comparison tables for scholarships and research internships | Scholar Career",
                                          "Side-by-side tables of open scholarships and research internships with level, funding, eligibility, deadline and official link."))


@bp.route("/compare/<slug>")
def compare_page(slug):
    page = CP.build(slug)
    if not page:
        abort(404)
    site, path, spec = current_app.config["SITE_URL"], f"/compare/{slug}", page["spec"]
    from . import load_settings
    faq = _compare_faq(page)
    graph = [SC.webpage(site, path, spec["h1"], spec["meta"], load_settings(), page_type="CollectionPage",
                        modified=max([O.changed_at(d) for d in page["unique"] if O.changed_at(d)], default=None)),
             SC.breadcrumb(site, [("Home", "/"), ("Comparison tables", "/compare"), (spec["title"], path)], path),
             SC.item_list(site, spec["h1"], [{"path": d["path"], "title": d["title"]} for d in page["unique"]]),
             {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    return render_template("compare.html", page=page, spec=spec, faq=faq, guides=GR._guides_by_slugs(spec.get("guides", []), 3),
                           ld=json_ld({"@context": "https://schema.org", "@graph": graph}),
                           meta=page_meta(spec["title"] + " | Scholar Career", spec["meta"], path, noindex=not CP.indexable(page)))


# Pages that were replaced when the site became worldwide; old links keep working.
# (The Pakistan and India pages are in GR.LANDINGS now; they redirect to the international page themselves
# until enough listings state eligibility, see _landing_view.)
MOVED_LANDINGS = {}
MOVED_GUIDES = {"pakistan-se-bahar-scholarship-kaise-hasil-karein": "scholarships-for-pakistani-students-how-to-plan"}

for _old, _new in MOVED_LANDINGS.items():
    bp.add_url_rule(f"/{_old}", "moved_" + _old.replace("-", "_"), (lambda n: lambda: redirect("/" + n, 301))(_new))


@bp.route("/opportunities-in/<country_slug>")
def country_page(country_slug):
    code = GR.country_from_slug(country_slug)
    if not code:
        abort(404)
    name = C.name(code)
    items = GR.country_items(code)
    spec = {
        "title": f"Scholarships and university jobs in {name}",
        "h1": f"Opportunities in {name}",
        "meta": f"Open scholarships, university jobs and research internships based in {name}, with deadlines and official application links.",
        "intro": [f"These open scholarships, university jobs and research internships are based in {name}, or list {name} among their study or work locations. Each listing links to its official source."]
        + ([GR.COUNTRY_NOTES[code]] if code in GR.COUNTRY_NOTES else []),
        "faq": [],
        "guides": ["choosing-a-country-and-university-for-masters", "budgeting-for-study-abroad", "first-month-abroad-checklist"],
        "kind": "any",
    }
    guide = GR.country_guide(country_slug)
    if guide:
        spec["sections"] = guide["sections"]
        spec["links"] = guide["links"]
        spec["faq"] = [(f["q"], f["a"]) for f in guide["faq"]]
    return _landing(spec, items, f"/opportunities-in/{country_slug}", {"country": code, "country_name": name, "from_items": GR.open_to_students_from(code)})


@bp.route("/countries")
def countries():
    rows = GR.country_breakdown()
    from . import load_settings
    site = current_app.config["SITE_URL"]
    ld = json_ld({"@context": "https://schema.org", "@graph": [
        SC.webpage(site, "/countries", "Scholarships and university jobs by country", "Open scholarships, university jobs and "
                   "research internships by the country where you would study or work.", load_settings(), page_type="CollectionPage"),
        SC.breadcrumb(site, [("Home", "/"), ("Countries", "/countries")], "/countries"),
        SC.item_list(site, "Countries with open listings", [{"path": f"/opportunities-in/{r['slug']}", "title": r["name"]} for r in rows])]})
    return render_template("countries.html", ld=ld, rows=rows, regions=[l for l in GR.landing_links() if l[1] == "/scholarships-in-europe"],
                           meta=page_meta("Scholarships and university jobs by country | Scholar Career",
                                          "Browse open scholarships, university jobs and research internships by the country where you would study or work.",
                                          "/countries"))


@bp.route("/blog")
def blog():
    return redirect(url_for("public.guides"), 301)


@bp.route("/career-guides")
def career_guides():
    return redirect(url_for("public.guides", category="career"), 301)


# ---------------------------------------------------------------- static pages

STATIC_PAGES = {
    "about": ("About Scholar Career", "Who runs Scholar Career, how listings are checked, and what the site does and does not do."),
    "faq": ("Frequently asked questions", "Answers about how Scholar Career checks listings, applying, deadlines and costs."),
    "privacy": ("Privacy Policy", "What Scholar Career collects, why, how long it is kept and your rights."),
    "terms": ("Terms and Conditions", "The terms for using Scholar Career: what the site offers, how to use it, what we do not guarantee, and how to contact us about a problem."),
    "disclaimer": ("Disclaimer", "Scholar Career lists opportunities from official sources but does not award scholarships or jobs."),
    "cookies": ("Cookie Policy", "Which cookies and similar technologies Scholar Career uses, why each is used, and how to change your choice at any time."),
    "editorial": ("How listings are checked", "How Scholar Career researches, writes, checks and corrects its listings and guides, and how advertising is kept separate."),
    "copyright": ("Copyright Policy", "How Scholar Career handles copyright, images and takedown requests, and how to report content you believe should be removed."),
}


def _static(name):
    title, desc = STATIC_PAGES[name]
    photo = os.path.exists(os.path.join(current_app.static_folder, "img", "editor.jpg"))
    from . import load_settings
    site = current_app.config["SITE_URL"]
    ld = json_ld({"@context": "https://schema.org", "@graph": [
        SC.webpage(site, f"/{name}", title, desc, load_settings(), page_type="AboutPage" if name == "about" else "WebPage",
                   modified=seo.printed_date(name)),
        SC.breadcrumb(site, [("Home", "/"), (title, f"/{name}")], f"/{name}")]})
    return render_template(f"pages/{name}.html", ld=ld, meta=page_meta(f"{title} | Scholar Career", desc), page_title=title,
                           editor_photo=photo)


for _name in STATIC_PAGES:
    bp.add_url_rule(f"/{_name}", _name, (lambda n: lambda: _static(n))(_name))


FLAG_DIR = None
MONO_STOP = {"of", "the", "and", "for", "in", "at", "de", "&", "-", "–", "university", "universität", "programme", "program"}


def flag_url(code):
    """URL of the SVG flag for an ISO country code, or "" when there is none."""
    global FLAG_DIR
    if FLAG_DIR is None:
        import os
        FLAG_DIR = os.path.join(current_app.static_folder, "flags")
    code = (code or "").lower()
    if len(code) != 2 or not code.isalpha():
        return ""
    import os
    return url_for("static", filename=f"flags/{code}.svg") if os.path.exists(os.path.join(FLAG_DIR, code + ".svg")) else ""


def org_mono(name):
    """Initials and a stable colour class for an organisation, used instead of logos we don't have."""
    words = re.findall(r"[A-Za-zÀ-ÿ0-9]+", name or "")
    acronym = next((w for w in words[:3] if 2 <= len(w) <= 5 and w.isupper()), None)
    if acronym:
        text = acronym[:4]
    else:
        keep = [w for w in words if w.lower() not in MONO_STOP] or words or ["?"]
        text = "".join(w[0] for w in keep[:2]).upper()
    shade = sum(ord(c) for c in (name or "")) % 8
    return {"text": text, "cls": f"mono-{shade}"}


@bp.app_context_processor
def _art_helpers():
    from . import art as A

    def art_url(seed, text="", default="cap"):
        motif = A.motif_for(text, default)
        seed = re.sub(r"[^a-z0-9-]", "", (seed or "x").lower())[:100] or "x"
        photo = A.photo_for(seed, motif)
        if photo:
            return url_for("static", filename="photos/" + photo)
        return url_for("public.art", motif=motif, seed=seed)
    return {"art_url": art_url, "flag_url": flag_url, "org_mono": org_mono}


@bp.route("/og/<kind>/<slug>.png")
def og_image(kind, slug):
    """Per-page share image for link previews (WhatsApp, Facebook, X, LinkedIn)."""
    from . import share_image as SI
    if kind not in ("scholarship", "job", "guide") or not re.fullmatch(r"[a-z0-9-]{1,200}", slug):
        abort(404)
    if kind == "guide":
        row = query("SELECT * FROM guides WHERE slug = ? AND status = 'published'", (slug,), one=True)
        if not row:
            abort(404)
        key = f"guide|{slug}|{row['updated_at']}|v4"
        label = T.label(T.GUIDE_CATEGORIES, row["category"])
        draw = lambda: SI.render(label, row["title"], row["summary"], "", "Free guide on Scholar Career")
    else:
        opp = O.get_by_slug(kind, slug)
        if not opp:
            abort(404)
        key = f"{kind}|{slug}|{opp['updated_at']}|{opp['state']}|v4"
        label = "Scholarship" if kind == "scholarship" else ("Research internship" if opp["job_category"] == "internship" else "University job")
        where = opp["country_name"] or "Worldwide"
        if opp["deadline_date"]:
            dl = f"Deadline: {opp['deadline_human']}" + ("" if opp["state"] == "closed" else (f" · {opp['days_left']} days left" if opp["days_left"] else ""))
        elif opp["opens_date"]:
            dl = f"Opens {opp['opens_human']}"
        else:
            dl = "Deadline: see the official source"
        if opp["state"] == "closed":
            dl += " · Closed"
        draw = lambda: SI.render(label, opp["title"], f"{opp['organization']} · {where}", dl,
                                 f"{opp['verification_label']} against the official source", urgent=opp["state"] == "closing")
    png = SI.cached_png(os.path.join(current_app.instance_path, "og-cache"), key, draw)
    resp = Response(png, mimetype="image/png")
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return resp


@bp.route("/favicon.ico")
def favicon():
    """Browsers and crawlers ask for /favicon.ico whatever the page's <link> says; serve the same mark as the SVG icon."""
    resp = send_from_directory(current_app.static_folder, "img/favicon.ico", mimetype="image/x-icon")
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return resp


@bp.route("/art/<motif>/<seed>.svg")
def art(motif, seed):
    from . import art as A
    if not re.fullmatch(r"[a-z0-9-]{1,120}", seed):
        abort(404)
    resp = Response(A.cover_svg(seed, motif), mimetype="image/svg+xml")
    resp.headers["Cache-Control"] = "public, max-age=604800"
    return resp


@bp.route("/photo-credits")
def photo_credits():
    from . import art as A
    return render_template("pages/photo_credits.html", meta=page_meta(
        "Photo credits | Scholar Career", "Authors, licences and sources of the photographs used on Scholar Career."),
        page_title="Photo credits", credits=A.photo_credits())


@bp.route("/cv-builder")
def cv_builder():
    from .cv_themes import CATEGORIES, DEFAULT_THEME, THEMES
    from . import load_settings
    site = current_app.config["SITE_URL"]
    count = len(THEMES)                                           # the same number the page shows: every theme in the gallery
    blurb = (f"Build a clean CV in your browser, pick one of {count} professional themes including an ATS-friendly one, "
             "and save it as an A4 PDF. Nothing you type is uploaded.")
    ld = json_ld({"@context": "https://schema.org", "@graph": [
        SC.webpage(site, "/cv-builder", "Free CV builder", blurb, load_settings()),
        SC.breadcrumb(site, [("Home", "/"), ("CV Builder", "/cv-builder")], "/cv-builder"),
        SC.web_application(site, "/cv-builder", "Scholar Career CV Builder", blurb)]})
    return render_template("cv_builder.html", ld=ld, themes=THEMES, categories=CATEGORIES, default_theme=DEFAULT_THEME, meta=page_meta(
        f"Free CV builder with {count} professional themes | Scholar Career", blurb))


@bp.route("/cost-calculator")
def cost_calculator():
    from . import load_settings
    site = current_app.config["SITE_URL"]
    blurb = ("Add up tuition, living costs, visa, insurance and flights for a degree abroad, subtract what a scholarship pays, "
             "and see what you still need to find. Free, and nothing you type is uploaded.")
    ld = json_ld({"@context": "https://schema.org", "@graph": [
        SC.webpage(site, "/cost-calculator", "Study abroad cost calculator", blurb, load_settings()),
        SC.breadcrumb(site, [("Home", "/"), ("Cost calculator", "/cost-calculator")], "/cost-calculator"),
        SC.web_application(site, "/cost-calculator", "Scholar Career Study Abroad Cost Calculator", blurb)]})
    return render_template("cost_calculator.html", ld=ld, meta=page_meta(
        "Study abroad cost calculator | Scholar Career", blurb))


@bp.route("/calculator")
def calculator():
    from . import load_settings
    site = current_app.config["SITE_URL"]
    blurb = "A free, simple online calculator: add, subtract, multiply, divide and work out percentages on your phone or computer."
    ld = json_ld({"@context": "https://schema.org", "@graph": [
        SC.webpage(site, "/calculator", "Simple calculator with percentage", blurb, load_settings()),
        SC.breadcrumb(site, [("Home", "/"), ("Calculator", "/calculator")], "/calculator"),
        SC.web_application(site, "/calculator", "Scholar Career Calculator", blurb)]})
    return render_template("calculator.html", ld=ld, meta=page_meta("Simple calculator with percentage | Scholar Career", blurb))


# ---------------------------------------------------------------- SEO files

@bp.route("/robots.txt")
def robots():
    return Response(seo.robots_txt(current_app.config["SITE_URL"], current_app.config.get("AI_TRAINING_CRAWLERS", "allow")),
                    mimetype="text/plain")


@bp.route("/sitemap.xml")
def sitemap():
    entries = seo.build_entries(STATIC_PAGES, include_unchecked=index_unchecked_imports(), redirected_guides=MOVED_GUIDES)
    parts = seo.sitemap_parts(entries)
    site = current_app.config["SITE_URL"]
    if len(parts) > 1:      # only a site with more than MAX_URLS pages gets an index
        return Response(seo.render_sitemap_index(site, len(parts), seo.latest(m for _p, m in entries)), mimetype="application/xml")
    return Response(seo.render_sitemap(site, entries), mimetype="application/xml")


@bp.route("/sitemap-<int:part>.xml")
def sitemap_part(part):
    entries = seo.build_entries(STATIC_PAGES, include_unchecked=index_unchecked_imports(), redirected_guides=MOVED_GUIDES)
    parts = seo.sitemap_parts(entries)
    if len(parts) < 2 or not 1 <= part <= len(parts):
        abort(404)
    return Response(seo.render_sitemap(current_app.config["SITE_URL"], parts[part - 1]), mimetype="application/xml")


@bp.route("/llms.txt")
def llms():
    from . import load_settings
    body = seo.llms_txt(current_app.config["SITE_URL"], STATIC_PAGES, load_settings(),
                        include_unchecked=index_unchecked_imports(), redirected_guides=MOVED_GUIDES)
    resp = Response(body, mimetype="text/plain")
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


@bp.route("/ads.txt")
def ads_txt():
    pub = query("SELECT value FROM settings WHERE key = 'adsense_publisher_id'", one=True)
    pub = (pub["value"] if pub else "").strip()
    if not pub:
        abort(404)
    pub = pub.replace("ca-", "")
    return Response(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n", mimetype="text/plain")
