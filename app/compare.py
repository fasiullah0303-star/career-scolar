"""Comparison tables built from the listings that are open right now.

Every row is a real, published, open listing and links to its own page, which shows its own last-verified date. A
table has one fixed set of columns, so rows can be compared; a value a listing does not hold is "Not specified".

What these pages never do:
* rank or call anything "best" or "top": rows are ordered by deadline (soonest first), and the page says so;
* include a listing that does not meet the stated rule, or guess that it does (a nationality or an IELTS rule counts
  only when the listing records it from the official page);
* hide how many listings were left out of a table that is cut at TABLE_LIMIT rows.
"""

from . import growth as GR
from . import opportunities as O
from . import sources as SRC
from . import taxonomy as T
from .db import query
from .utils import human_date, iso_utc

TABLE_LIMIT = 40
MIN_ROWS = GR.MIN_INDEXABLE  # a comparison with fewer rows is shown to visitors but kept out of search engines

SCHOLARSHIP_COLUMNS = ["title", "country", "organisation", "level", "funding", "eligibility", "deadline", "verified", "source"]
IELTS_COLUMNS = ["title", "country", "organisation", "level", "language", "funding", "deadline", "verified", "source"]
INTERNSHIP_COLUMNS = ["title", "country", "organisation", "qualification", "pay", "deadline", "verified", "source"]

COLUMN_LABELS = {
    "title": "Opportunity", "country": "Country", "organisation": "Organisation", "level": "Education level",
    "funding": "Funding", "eligibility": "Open to", "deadline": "Deadline", "verified": "Last verified",
    "source": "Official source", "language": "Language test", "qualification": "Level", "pay": "Pay",
}

_LEVEL_UNDERGRAD = "(education_levels LIKE '%,undergrad,%' OR education_levels LIKE '%,bs,%')"
_LEVEL_MASTERS = "(education_levels LIKE '%,masters,%' OR education_levels LIKE '%,ms,%' OR education_levels LIKE '%,mphil,%')"

COMPARISONS = {
    "fully-funded-scholarships-for-pakistani-students": {
        "title": "Fully funded scholarships open to Pakistani students: comparison table",
        "h1": "Fully funded scholarships open to Pakistani students",
        "meta": "Open fully funded scholarships whose official page names Pakistan or says all nationalities may apply, side by side with level, deadline and official link.",
        "kind": "scholarship", "columns": SCHOLARSHIP_COLUMNS,
        "intro": "One row per open scholarship that is recorded as fully funded and whose official page names Pakistan, or says applicants of all nationalities may apply.",
        "rule": ["The listing's funding type is \"Fully funded\", as the official page describes it.",
                 "The official page names Pakistan among the eligible nationalities, or says all nationalities may apply."],
        "groups": [("Open now", lambda: ("funding_types LIKE ? AND (eligible_countries LIKE ? OR eligible_countries LIKE ?)", ["%,fully_funded,%", "%,PK,%", "%,ALL,%"]))],
        "related": [("Scholarships for Pakistani students", "/scholarships-for-pakistani-students"), ("Fully funded scholarships", "/fully-funded-scholarships")],
        "guides": ["scholarships-for-pakistani-students-how-to-plan", "scholarship-document-checklist"],
        "left_out": "A scholarship whose official page does not say which nationalities may apply is not in this table, because we do not guess eligibility.",
    },
    "international-research-internship-comparison": {
        "title": "International research internships: comparison table",
        "h1": "International research internships compared",
        "meta": "Open research internships and student research programmes side by side with country, host, level, stated pay, deadline and official link.",
        "kind": "job", "columns": INTERNSHIP_COLUMNS,
        "intro": "One row per open research internship or student research programme. Pay is shown only where the official page states it.",
        "rule": ["The listing is a research internship or student programme, not a job vacancy.", "It is published and its deadline has not passed."],
        "groups": [("Open now", lambda: ("job_category = ?", ["internship"]))],
        "related": [("All research internships", "/internships"), ("Summer research programmes", "/summer-research-programs")], "guides": ["research-internships-for-students-how-to-find-and-apply",
                                                         "summer-research-internships-abroad-timeline-for-international-students"],
        "left_out": "Pay is not stated for many programmes, and the table says so instead of estimating it.",
    },
    "european-university-scholarships": {
        "title": "Scholarships at European universities: comparison table",
        "h1": "Scholarships in Europe compared",
        "meta": "Open scholarships hosted in European countries side by side with level, funding, eligibility, deadline and official link.",
        "kind": "scholarship", "columns": SCHOLARSHIP_COLUMNS,
        "intro": "One row per open scholarship hosted in a European country (the United Kingdom and Switzerland included).",
        "rule": ["The host country, or one of the listing's other locations, is in Europe.", "It is published and its deadline has not passed."],
        "groups": [("Open now", lambda: GR._in_countries(GR.EUROPE))],
        "related": [("Scholarships in Europe", "/scholarships-in-europe"), ("Browse by country", "/countries")], "guides": ["choosing-a-country-and-university-for-masters", "budgeting-for-study-abroad"],
        "left_out": "Countries have different tuition rules and living costs, which are not compared here; see each listing and the country page.",
    },
    "undergraduate-vs-masters-scholarships": {
        "title": "Undergraduate and master's scholarships: comparison table",
        "h1": "Undergraduate and master's scholarships compared",
        "meta": "Open undergraduate and master's scholarships in two tables with the same columns, plus counts of how many are fully funded.",
        "kind": "scholarship", "columns": SCHOLARSHIP_COLUMNS,
        "intro": "Two tables with the same columns: open scholarships that include bachelor's students, and open scholarships that include master's students. A scholarship open to both levels appears in both.",
        "rule": ["Undergraduate: the listing's education levels include undergraduate or BS.", "Master's: they include master's, MS or MPhil."],
        "groups": [("Undergraduate scholarships", lambda: (_LEVEL_UNDERGRAD, [])), ("Master's scholarships", lambda: (_LEVEL_MASTERS, []))],
        "related": [("Undergraduate scholarships", "/undergraduate-scholarships"), ("Master's scholarships", "/masters-scholarships")], "guides": ["scholarships-after-intermediate-fsc-a-levels-or-class-12", "choosing-a-country-and-university-for-masters"],
        "left_out": "Counts describe the listings on this site, not every scholarship that exists.",
        "summary": True,
    },
    "ielts-required-vs-not-required-scholarships": {
        "title": "IELTS required vs IELTS not required scholarships: comparison table",
        "h1": "Scholarships by IELTS requirement",
        "meta": "Open scholarships grouped by whether their official page requires IELTS, with level, funding, deadline and official link.",
        "kind": "scholarship", "columns": IELTS_COLUMNS,
        "intro": "Open scholarships whose language requirement is recorded from the official page, in one table per rule. \"IELTS not required\" does not mean that no proof of English is needed: read the language section of each listing. If a table is empty, no open listing records that rule today.",
        "rule": ["The listing records its language rule from the official page: IELTS required, IELTS not required (or no test), or another test or language.", "Listings that do not record a language rule are left out and counted below the tables."],
        "groups": [("IELTS required", lambda: ("language_req = ?", ["ielts_required"])),
                   ("IELTS not required, or no language test", lambda: ("language_req IN ('ielts_not_required', 'none')", [])),
                   ("Another English test or another language", lambda: ("language_req IN ('toefl_required', 'other_english', 'other_language')", []))],
        "related": [("Scholarships without IELTS", "/scholarships-without-ielts")], "guides": ["language-tests-ielts-toefl-and-alternatives", "scholarships-without-ielts-what-no-ielts-really-means"],
        "left_out": "",
        "count_unknown": True,
    },
}


def _eligibility(d):
    if d["eligible_all"]:
        return "All nationalities", "all nationalities"
    names = sorted(d["eligible_names"], key=lambda n: (n != "Pakistan", n))
    if names:
        shown = ", ".join(names[:4]) + (f" +{len(names) - 4} more" if len(names) > 4 else "")
        return shown, shown.lower()
    return "Not specified", "~"


def _deadline(d):
    if d["deadline_date"]:
        return d["deadline_human"], d["deadline_utc"] or d["deadline_date"]
    if d["opens_date"]:
        return f"Opens {d['opens_human']}", "9998"
    if d["rolling"]:
        return "Rolling", "9998"
    return "Not specified", "9999"


def cell(d, column):
    """(text, sort key, href) of one table cell for an enriched listing."""
    ns = "Not specified"
    if column == "title":
        return d["title"], d["title"].lower(), d["path"]
    if column == "country":
        text = d["country_name"] or ns
        return text, text.lower(), ""
    if column == "organisation":
        return d["organization"] or ns, (d["organization"] or "~").lower(), ""
    if column == "level":
        text = ", ".join(d["levels"]) or ns
        return text, text.lower(), ""
    if column == "funding":
        text = ", ".join(d["funding"]) or ns
        return text, text.lower(), ""
    if column == "eligibility":
        text, key = _eligibility(d)
        return text, key, ""
    if column == "language":
        text = d["language_label"] if d["language_req"] != "unknown" else ns
        return text, text.lower(), ""
    if column == "qualification":
        text = d["qualification_label"] if d.get("qualification") and d["qualification"] != "other" else ns
        return text, text.lower(), ""
    if column == "pay":
        raw = (d.get("salary_text") or "").strip() if d.get("salary_verified") else ""
        text = (raw[:80] + "…") if len(raw) > 80 else (raw or ns)
        return text, text.lower(), ""
    if column == "deadline":
        text, key = _deadline(d)
        return text, key, ""
    if column == "verified":
        checked = d["verification_status"] != "awaiting" and d["verified_human"]
        return (d["verified_human"] if checked else "Not verified yet"), ((d["last_verified_at"] or "")[:10] if checked else ""), ""
    if column == "source":
        return d["official_source_host"] or ns, (d["official_source_host"] or "~"), d["official_source_url"]
    raise KeyError(column)


def _group_rows(spec, where_params, limit=TABLE_LIMIT):
    where, params = where_params
    items = GR._open_rows(f"kind = ? AND {where}", [spec["kind"], *params], GR.SOONEST, limit)
    total = query("SELECT COUNT(*) n FROM opportunities WHERE status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?) "
                  f"AND kind = ? AND {where}", [iso_utc(), spec["kind"], *params], one=True)["n"]
    return items, total


def build(slug):
    """The data of one comparison page, or None for an unknown slug."""
    spec = COMPARISONS.get(slug)
    if not spec:
        return None
    columns = spec["columns"]
    groups, all_items = [], []
    for label, where in spec["groups"]:
        items, total = _group_rows(spec, where())
        wh, pa = where()
        fully = query("SELECT COUNT(*) n FROM opportunities WHERE status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?) "
                      f"AND kind = ? AND funding_types LIKE '%,fully_funded,%' AND {wh}", [iso_utc(), spec["kind"], *pa], one=True)["n"]
        groups.append({"label": label, "total": total, "shown": len(items), "fully_funded": fully,
                       "rows": [[cell(d, c) for c in columns] for d in items], "items": items})
        all_items += items
    seen = {}
    for d in all_items:
        seen.setdefault(d["id"], d)
    out = {"slug": slug, "spec": spec, "columns": [(c, COLUMN_LABELS[c]) for c in columns], "groups": groups,
           "unique": list(seen.values()), "today": human_date(iso_utc()[:10]),
           "n_rows": len(seen)}
    if spec.get("count_unknown"):
        out["unknown_language"] = query(
            "SELECT COUNT(*) n FROM opportunities WHERE status = 'published' AND kind = 'scholarship' AND (deadline_utc IS NULL OR deadline_utc >= ?) "
            "AND language_req NOT IN ('ielts_required', 'ielts_not_required')", [iso_utc()], one=True)["n"]
    if spec.get("summary"):
        out["summary"] = [{"label": g["label"].replace(" scholarships", ""), "open": g["total"], "fully": g["fully_funded"],
                           "next": next((d["deadline_human"] for d in g["items"] if d["deadline_date"]), "Not specified")} for g in groups]
    return out


# The landing pages a visitor arrives on, and the comparison tables that answer the same question. Before this, each
# table had a single link, from the /compare index; now it is also linked from the pages that cover the same ground.
RELATED_TO_LANDING = {
    "scholarships-for-international-students": ["european-university-scholarships", "ielts-required-vs-not-required-scholarships"],
    "fully-funded-scholarships": ["fully-funded-scholarships-for-pakistani-students", "european-university-scholarships"],
    "undergraduate-scholarships": ["undergraduate-vs-masters-scholarships"],
    "masters-scholarships": ["undergraduate-vs-masters-scholarships"],
    "scholarships-in-europe": ["european-university-scholarships"],
    "scholarships-for-pakistani-students": ["fully-funded-scholarships-for-pakistani-students", "ielts-required-vs-not-required-scholarships"],
    "scholarships-for-indian-students": ["ielts-required-vs-not-required-scholarships"],
    "scholarships-without-ielts": ["ielts-required-vs-not-required-scholarships"],
    "summer-research-programs": ["international-research-internship-comparison"],
}


def related_for_landing(landing_slug):
    """[(path, title)] of the comparison tables that belong beside a landing page; only tables that are indexable today."""
    out = []
    for slug in RELATED_TO_LANDING.get(landing_slug, []):
        page = build(slug)
        if page and indexable(page):
            out.append(("/compare/" + slug, page["spec"]["h1"]))
    return out


def indexable(page):
    """A comparison is indexed only when its table has enough real rows."""
    return page["n_rows"] >= MIN_ROWS


def entries():
    """[(slug, spec, n_rows, newest change: a listing added or edited)] for the index page and the sitemap, in a fixed order."""
    out = []
    for slug, spec in COMPARISONS.items():
        page = build(slug)
        newest = max((O.changed_at(d) for d in page["unique"] if O.changed_at(d)), default=None)
        out.append((slug, spec, page["n_rows"], newest))
    return out
