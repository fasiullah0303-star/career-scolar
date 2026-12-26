"""Opportunity queries: public filtering, status, enrichment and saving."""

import re
from datetime import datetime, timedelta

from . import countries as C
from . import sources as SRC
from . import taxonomy as T
from . import verification as V
from .db import execute, query
from .utils import (parse_iso, dedupe_key, deadline_to_utc, days_until, whole_days_left, human_date, iso_utc, parse_date,
                    plain_text, slugify, utcnow)

PAGE_SIZE = 12

# ---------------------------------------------------------------- status

def open_state(row, now_iso=None):
    """'upcoming', 'open', 'closing', 'closed' or 'unknown' for a listing."""
    now_iso = now_iso or iso_utc()
    today = now_iso[:10]
    if row["opens_date"] and row["opens_date"] > today:
        return "upcoming"
    if row["deadline_utc"]:
        if row["deadline_utc"] < now_iso:
            return "closed"
        left = days_until(row["deadline_utc"])
        return "closing" if left is not None and left <= 14 else "open"
    if row["rolling"]:
        return "open"
    return "unknown"


STATE_LABELS = {
    "upcoming": "Opening soon",
    "open": "Open",
    "closing": "Closing soon",
    "closed": "Closed",
    "unknown": "Deadline not announced",
}


# Stand-in text stored for listings whose official page we have not read for a document list. It must not be shown as if it
# were the list: the detail page says plainly that no list was confirmed.
PLACEHOLDER_DOCUMENTS = (
    "The official page lists the documents to submit. Read it before you start.",
    "The official page lists what you must submit. Read it before you start.",
)


_FACT_TEXT = {"yes": "Covered", "partial": "Partly covered", "no": "Not covered", "not_stated": "Not stated", "lump_sum": "One-off sum"}


def _funding_facts(d):
    """The structured funding facts and the label computed from them (see funding.py). Scholarships only."""
    d["funding_facts"], d["funding_label"], d["funding_rows"] = None, "", []
    if d["kind"] != "scholarship":
        return
    from . import funding as F
    f = F.for_listing(d["id"])
    if not f:
        return
    d["funding_facts"] = f
    d["funding_label"] = F.display(f)
    living = _FACT_TEXT[f["covers_living"]] + (f" ({f['living_amount']}{' ' + f['living_period'] if f['living_period'] else ''})" if f["living_amount"] else "")
    d["funding_rows"] = [("Tuition", _FACT_TEXT[f["covers_tuition"]]), ("Living allowance", living),
                         ("Travel", _FACT_TEXT[f["covers_travel"]]), ("Insurance", _FACT_TEXT[f["covers_insurance"]])]


def quick_answer(d):
    """One factual paragraph for the top of a listing page, built only from the listing's own fields.
    Anything the listing does not state is written as "not specified": nothing is guessed or implied."""
    org, country = (d.get("organization") or "").strip(), d.get("country_name") or ""
    where = f" in {d['city']}, {country}" if d.get("city") and country else (f" in {country}" if country else "")
    if d["deadline_date"]:
        when = d["deadline_human"] + (f", {d['deadline_time']} {d['tz_label']}".rstrip() if d.get("deadline_time") else "")
        deadline = ("closed on " if d["state"] == "closed" else "applications close on ") + when
    elif d["opens_date"]:
        deadline = f"applications open on {d['opens_human']}; the closing date is not announced yet"
    elif d["rolling"]:
        deadline = "rolling applications, no fixed closing date"
    else:
        deadline = "not announced yet"
    checked = f"{d['verified_human']}" if d["verification_status"] != "awaiting" and d["verified_human"] else "not checked yet"
    if d["kind"] == "scholarship":
        codes = T.split_multi(d["funding_types"])
        known = {"fully_funded": "Fully funded", "partially_funded": "Partially funded", "tuition_waiver": "Tuition-fee-waiver"}
        funding = next((known[c] for c in known if c in codes), d["funding"][0] if d["funding"] else "")
        if d.get("funding_label"):                      # the label computed from the structured facts wins over the stored tag
            funding = d["funding_label"] if d["funding_label"] != "Funding details not stated" else ""
        who = ("all nationalities" if d["eligible_all"] else
               (", ".join(d["eligible_names"][:6]) + (f" and {len(d['eligible_names']) - 6} more" if len(d["eligible_names"]) > 6 else ""))
               if d["eligible_names"] else
               "international students, as the official page states" if d.get("international_eligible") == "yes" else
               "not open to international applicants, as the official page states" if d.get("international_eligible") == "no" else "not specified")
        return (f"{funding + ' scholarship' if funding else 'Scholarship'}{' from ' + org if org else ''}{where}. "
                + ("" if funding else ("Funding details are not stated on the official page. " if d.get("funding_label") else "Funding: not specified. "))
                + f"Level: {', '.join(d['levels']) or 'not specified'}. Deadline: {deadline}. Status: {d['state_label']}. "
                  f"Open to: {who}. Last checked: {checked}.")
    text = (d.get("salary_text") or "").strip() if d.get("salary_verified") else ""
    if not text:
        pay = "not specified"
    elif re.search(r"\bunpaid\b|\bno (stipend|salary|pay)\b", text, re.I):
        pay = "unpaid, as the source states"
    else:
        pay = "stated by the source (see Salary and benefits)"
    head = "Research internship or student programme" if d["job_category"] == "internship" else f"{d['category_label']} post"
    return (f"{head}{' at ' + org if org else ''}{where}. Pay: {pay}. Deadline: {deadline}. Status: {d['state_label']}. "
            f"Last checked: {checked}.")


NOT_STATED = "Not stated. Check the official page."


def apply_glance(d):
    """The "Can I apply?" box at the top of a listing: a few plain rows taken only from the listing's own structured fields.
    A row the listing does not hold says it is not stated; nothing is guessed, inferred or filled in from similar listings.
    Each row may link to the full section further down the page."""
    def row(label, value, href="", more=""):
        return {"label": label, "value": value or NOT_STATED, "missing": not value, "href": href, "more": more}

    rows = []
    if d["kind"] == "scholarship":
        if d["eligible_all"]:
            who = "All nationalities"
        elif d["eligible_names"]:
            names = d["eligible_names"]
            who = "Students from " + ", ".join(names[:5]) + (f" and {len(names) - 5} more" if len(names) > 5 else "")
        elif d.get("international_eligible") == "yes":
            who = "International students can apply"
        elif d.get("international_eligible") == "no":
            who = "Not open to international applicants"
        else:
            who = ""
        rows.append(row("Who can apply", who, "#eligibility", "Full eligibility" if who else ""))
        rows.append(row("Degree level", ", ".join(d["levels"])))
        grades = plain_text(d.get("min_marks") or "", 120)
        if grades:                                      # most official pages state no grade, so an empty row would only repeat "Not stated"
            rows.append(row("Grades needed", grades))
        qual = plain_text(d.get("min_qualification") or "", 140)
        if qual:
            rows.append(row("Other requirements", qual, "#eligibility", "Read all"))
        lang = d["language_label"] if d.get("language_req") not in (None, "", "unknown") else ""
        rows.append(row("English or language test", lang, "#language" if d.get("language_details") else "", "Details" if d.get("language_details") else ""))
        rows.append(row("What it pays for", d.get("funding_label") or ", ".join(d["funding"]), "#funding", "What is covered" if d.get("funding_coverage") else ""))
    else:
        qual = d["qualification_label"] if d.get("qualification") and d["qualification"] != "other" else ""
        exp = d["experience_label"] if d.get("experience_level") and d["experience_level"] != "unknown" else ""
        who = "All nationalities" if d["eligible_all"] else (("Students from " + ", ".join(d["eligible_names"][:5])) if d["eligible_names"] else "")
        rows.append(row("Who can apply", who, "#eligibility"))
        rows.append(row("Education needed", qual))
        rows.append(row("Experience needed", exp))
        pay = plain_text(d.get("salary_text") or "", 120) if d.get("salary_verified") else ""
        rows.append(row("Pay", pay, "#funding"))
    if d.get("required_documents") and not d.get("docs_unconfirmed"):
        rows.append(row("Documents", "A document list is given", "#documents", "See the list"))
    return rows


def _deadline_value(d):
    """The deadline as one plain phrase for the summary box and the questions: the date (with its time zone when the
    official page gives a time), "rolling", the opening date, or "Not specified"."""
    if d["deadline_date"]:
        when = d["deadline_human"] + (f", {d['deadline_time']} {d['tz_label']}".rstrip() if d.get("deadline_time") else "")
        return when + (" (closed)" if d["state"] == "closed" else "")
    if d["opens_date"]:
        return f"Opens {d['opens_human']}; closing date not announced yet"
    if d["rolling"]:
        return "Rolling applications, no fixed closing date"
    return ""


def _row(label, value, href="", note="", missing=None):
    return {"label": label, "value": value or "Not specified", "href": href, "note": note,
            "missing": (not value) if missing is None else missing}


def summary_rows(d):
    """The rows of the Opportunity summary box, from the listing's own fields. A value the listing does not hold is
    written "Not specified" (and flagged `missing`); nothing is guessed. Rows are label/value pairs, in a fixed order, so
    every listing of a kind is comparable."""
    scholarship = d["kind"] == "scholarship"
    where = d["country_name"] + (f", {d['city']}" if d.get("city") and d["country_name"] else "") if d["country_name"] else ""
    if d.get("other_country_names"):
        where = (where + " + " if where else "") + ", ".join(d["other_country_names"])
    can_apply = bool(d.get("application_url")) and d["state"] != "closed"
    src_kind = SRC.kind(d["official_source_url"])[1] if d.get("official_source_url") else ""
    rows = [_row("Opportunity", d["title"]),
            _row("Host country" if scholarship else "Location", where),
            _row("Organisation", d.get("organization"))]
    if scholarship:
        who = []
        if d["eligible_all"]:
            who.append("Open to all nationalities")
        elif d["eligible_names"]:
            names = d["eligible_names"]
            who.append("Open to " + ", ".join(names[:5]) + (f" and {len(names) - 5} more" if len(names) > 5 else ""))
        if d.get("min_qualification"):
            who.append("Minimum qualification: " + d["min_qualification"])
        if d["international_eligible"] in ("yes", "no"):
            who.append("International applicants: " + T.label(T.INTL_ELIGIBLE, d["international_eligible"]))
        rows += [_row("Funding type", d.get("funding_label") or ", ".join(d["funding"])),
                 _row("Education level", ", ".join(d["levels"])),
                 _row("Eligibility", "; ".join(who))]
    else:
        pay = (d.get("salary_text") or "").strip() if d.get("salary_verified") else ""
        qual = d["qualification_label"] if d.get("qualification") and d["qualification"] != "other" else ""
        exp = d["experience_label"] if d.get("experience_level") and d["experience_level"] != "unknown" else ""
        kind_text = d["category_label"] if d["job_category"] == "internship" else " · ".join(x for x in (d["category_label"], ", ".join(d["employment"])) if x)
        rows += [_row("Type", kind_text),
                 _row("Pay", plain_text(pay, 160)),
                 _row("Education level", qual),
                 _row("Eligibility", "; ".join(x for x in (("Experience: " + exp) if exp else "",
                                                           ("Open to " + ", ".join(d["eligible_names"][:5])) if d["eligible_names"] else
                                                           ("Open to all nationalities" if d["eligible_all"] else "")) if x))]
    rows.append(_row("Deadline", _deadline_value(d)))
    rows.append(_row("Status", d["state_label"], missing=False))
    if d.get("official_source_url"):
        rows.append(_row("Official source", d["official_source_url"].split("//", 1)[-1].split("/", 1)[0].removeprefix("www."),
                         href=d["official_source_url"], note=src_kind))
    else:
        rows.append(_row("Official source", ""))
    if can_apply:
        rows.append(_row("Official application link", "Official application page", href=d["application_url"]))
    elif d["state"] == "closed":
        rows.append(_row("Official application link", "Applications are closed", missing=False))
    else:
        rows.append(_row("Official application link", ""))      # no application page on record: "Not specified"
    checked = d["verification_status"] != "awaiting" and bool(d["verified_human"])
    rows.append(_row("Last verified", d["verified_human"] if checked else "", note=("· " + d["verification_state_label"]) if checked else "· Not verified yet"))
    return rows


# What each answer-first question is about, so a derived question is not added next to a hand-written one that already covers it.
_FAQ_TOPICS = {
    "deadline": ("deadline", "last date", "close"),
    "who": ("who can", "eligib", "can pakistani", "can students from", "nationalit"),
    "language": ("ielts", "english", "language", "toefl"),
    "documents": ("document",),
    "apply": ("how can", "how do", "how to apply", "how to"),
    "pay": ("salary", "stipend", "paid", "pay "),
}


def _procedure_steps(text):
    """The numbered steps stored in application_procedure, without their numbers."""
    steps = []
    for line in (text or "").splitlines():
        line = re.sub(r"^[\s\-•*]*(\d+[.)])?\s*", "", line).strip()
        if line:
            steps.append(line)
    return steps


def _apply_answer(d):
    """How to apply, in the listing's own words: its first stored application steps and where the application is made.
    Empty when the listing holds no steps, so no generic "use the official page" answer is produced."""
    steps = _procedure_steps(d.get("application_procedure"))
    if not steps:
        return ""
    picked, size = [], 0
    for step in steps[:3]:
        text = plain_text(step, 300)
        if not text.endswith((".", "!", "?", "…")):
            text += "."
        # stop before a step that points at "above"/"below" (it means the page, which an FAQ answer is read apart from)
        if picked and (size + len(text) > 420 or re.search(r"\b(above|below)\b", text, re.I)):
            break
        picked.append(text)
        size += len(text) + 1
    answer = " ".join(picked)
    if len(steps) > len(picked):
        answer += f" The Application process section on this page lists all {len(steps)} steps."
    host = SRC.host(d["application_url"])
    return answer if not host or host in answer else answer + f" The application is made on {host}."


def _is_bare_deadline(question, answer, d):
    """True when a hand-written deadline answer is only the date (e.g. "13 January 2027.") and that date is the
    listing's own deadline, so it can be written as a full sentence from the same stored date."""
    a = answer.strip().rstrip(".")
    if "deadline" not in question.lower() or not d.get("deadline_date") or len(re.findall(r"\w+", a)) > 3:
        return False
    try:
        return datetime.strptime(a, "%d %B %Y").date().isoformat() == d["deadline_date"]
    except ValueError:
        return False


def derived_faqs(d):
    """Answer-first questions whose answers are the listing's own stored facts, in the words students search with.
    A question is added only when the listing states the answer; nothing is guessed (no stipend or accommodation
    answer exists without a recorded one). Hand-written questions on the listing are kept and come first."""
    out = []
    when = _deadline_value(d)
    if d["deadline_date"] and d["state"] != "closed":
        out.append(("deadline", "What is the application deadline?",
                    f"The deadline is {when}. Deadlines can change, so confirm it on the official page before you apply."))
    elif d["deadline_date"]:
        out.append(("deadline", "What was the application deadline?",
                    f"The last call closed on {when.replace(' (closed)', '')}." + (f" {d['next_cycle_note']}" if d.get("recurring") and d.get("next_cycle_note") else "")))
    elif when:
        out.append(("deadline", "What is the application deadline?", when + "."))
    else:
        out.append(("deadline", "What is the application deadline?",
                    "The deadline is not announced on the pages we checked. The official page is the place to look for it."))
    if d["kind"] == "scholarship":
        if d["eligible_all"]:
            out.append(("who", "Can international students apply?",
                        "The official page says applicants of all nationalities may apply. Read the eligibility section for any other condition."))
        elif "Pakistan" in d["eligible_names"]:
            out.append(("who", "Can Pakistani students apply?",
                        "Yes. Pakistan is among the nationalities the official page names as eligible. Check the eligibility section for the other conditions."))
        if d["language_req"] == "ielts_required":
            out.append(("language", "Is an IELTS score required?", "Yes. The listing records IELTS as required. The Language requirements section gives the details we hold."))
        elif d["language_req"] == "ielts_not_required":
            out.append(("language", "Is an IELTS score required?", "No. The listing records that IELTS is not required. The official page says which other proof of English, if any, it accepts."))
        elif d["language_req"] == "none":
            out.append(("language", "Is a language test required?", "No language test is required according to the listing."))
        elif d["language_req"] == "toefl_required":
            out.append(("language", "Is an English test required?", "Yes. The listing records TOEFL as required."))
    else:
        text = plain_text((d.get("salary_text") or "").strip(), 220) if d.get("salary_verified") else ""
        if text:   # "not stated" is not an answer worth a question of its own; the summary box already says "Not specified"
            out.append(("pay", "What pay or support does the listing state?", f"As stated by the source: {text}"))
    docs = [re.sub(r"^[\s\-•*\d.)]+", "", ln).strip() for ln in (d.get("required_documents") or "").splitlines()]
    docs = [x for x in docs if x]
    if docs and not d["docs_unconfirmed"] and d["kind"] == "scholarship":
        out.append(("documents", "What documents are required?", "; ".join(docs[:6]).rstrip(".") + ("; and more, see Required documents." if len(docs) > 6 else ".")
                    + " The official application page has the final list."))
    if d.get("application_url") and d["state"] != "closed":
        how = _apply_answer(d)
        if how:
            out.append(("apply", "How can students apply?" if d["kind"] == "scholarship" else "How do I apply?", how))
    return out


def all_faqs(d):
    """Hand-written questions first, then the derived ones for topics they do not already answer."""
    written = [(q, a) for q, a in d["faqs"]]
    deadline = next((a for topic, _q, a in derived_faqs(d) if topic == "deadline"), "")
    written = [(q, deadline if deadline and _is_bare_deadline(q, a, d) else a) for q, a in written]
    covered = set()
    for q, _a in written:
        for topic, words in _FAQ_TOPICS.items():
            if any(w in q.lower() for w in words):
                covered.add(topic)
    return written + [(q, a) for topic, q, a in derived_faqs(d) if topic not in covered]


def no_vacancy_ids():
    """ids of programme pages that say no vacancy is open (see opportunity_flags), cached for the request."""
    from flask import g, has_app_context
    if not has_app_context():
        return set()
    if not hasattr(g, "_no_vacancy"):
        try:
            g._no_vacancy = {r["opportunity_id"] for r in query("SELECT opportunity_id FROM opportunity_flags WHERE no_vacancy = 1")}
        except Exception:      # the table is created by a migration; an old database without it simply has no flags
            g._no_vacancy = set()
    return g._no_vacancy


def enrich(row, light=False):
    """Turn a DB row into a dict with display-ready values. `light` skips the three most expensive parts (quick answer,
    summary box rows, FAQs), which only a listing's own page shows; list pages of 450 rows do not need them."""
    d = dict(row)
    d["docs_unconfirmed"] = (d.get("required_documents") or "").strip() in PLACEHOLDER_DOCUMENTS
    d["state"] = open_state(row)
    d["state_label"] = STATE_LABELS[d["state"]]
    d["no_vacancy"] = d["id"] in no_vacancy_ids() and d["state"] in ("open", "closing", "unknown")
    if d["no_vacancy"]:
        d["state_label"] = "Programme page: no current vacancy"
    d["country_name"] = C.name(d["country_code"]) if d["country_code"] else ""
    d["country_flag"] = C.flag(d["country_code"])
    d["other_country_names"] = [C.name(c) for c in T.split_multi(d["other_countries"]) if C.name(c)]
    eligible = T.split_multi(d.get("eligible_countries"))
    d["eligible_all"] = "ALL" in eligible
    d["eligible_codes"] = [c for c in eligible if c != "ALL"]
    d["eligible_names"] = [C.name(c) for c in eligible if c != "ALL" and C.name(c)]
    d["levels"] = [T.label(T.EDU_LEVELS, c) for c in T.split_multi(d["education_levels"])]
    d["funding"] = [T.label(T.FUNDING_TYPES, c) for c in T.split_multi(d["funding_types"])]
    d["employment"] = [T.label(T.EMPLOYMENT_TYPES, c) for c in T.split_multi(d["employment_types"])]
    d["language_label"] = T.label(T.LANGUAGE_REQS, d["language_req"])
    d["category_label"] = T.label(T.JOB_CATEGORIES, d["job_category"])
    d["experience_label"] = T.label(T.EXPERIENCE_LEVELS, d["experience_level"])
    d["qualification_label"] = T.label(T.QUALIFICATIONS, d["qualification"])
    d["verification_label"] = T.label(T.VERIFICATION, d["verification_status"])
    d["verification_short"] = T.VERIFICATION_SHORT.get(d["verification_status"], "")
    # A publication date is a date that has happened. A later date is an opening or scheduled date and must not be
    # shown as "Published" (nor sent as datePosted); use opens_date for it.
    if d["published_date"] and d["published_date"] > iso_utc()[:10]:
        d["published_date"] = None
    d["published_human"] = human_date(d["published_date"])
    d["deadline_human"] = human_date(d["deadline_date"])
    d["opens_human"] = human_date(d["opens_date"])
    d["verified_human"] = human_date((d["last_verified_at"] or "")[:10])
    d["tz_label"] = T.tz_display(d["deadline_tz"])
    d["all_subjects"] = d["kind"] == "scholarship" and any(w in (d["field_of_study"] or "").lower() for w in ("all subject", "any subject", "all field", "any field", "all discipline"))
    left = days_until(d["deadline_utc"])
    d["days_left"] = whole_days_left(d["deadline_utc"])
    # When the deadline really ends. A date-only deadline runs to the end of that day anywhere on Earth (UTC-12), so a listing
    # can still be open on the morning after the printed date; say so instead of leaving a visitor to guess.
    end = parse_iso(d["deadline_utc"]) if d.get("deadline_utc") else None
    d["cutoff_human"] = f"{end.day} {end.strftime('%b %Y, %H:%M')} UTC" if end else ""
    d["date_only"] = not d.get("deadline_time")          # "anywhere on Earth" applies only to a date-only deadline
    d["cutoff_note"] = ("" if not end or d.get("deadline_time") else "Date-only deadline: it ends at the close of that day anywhere on Earth")
    d["path"] = f"/{'scholarships' if d['kind'] == 'scholarship' else ('internships' if d['job_category'] == 'internship' else 'jobs')}/{d['slug']}"
    d["excerpt"] = d["summary"] or plain_text(d["overview"], 180)
    d["faqs"] = parse_faq(d.get("faq"))
    # "Page last updated" is a real content change (see migration 013), never the day the row was imported.
    d["updated_human"] = human_date((d.get("content_modified_at") or "")[:10]) if d.get("content_modified_at") else ""
    d["verified_days"] = V.age_days(d["last_verified_at"])
    d["reverify_days"] = V.REVERIFY_DAYS
    d["verification_state"], d["verification_state_label"] = V.describe(d["verification_status"], d["last_verified_at"], d["state"])
    d["secondary_source_list"] = SRC.parse_secondary(d.get("secondary_sources"))
    d["official_source_host"] = SRC.host(d.get("official_source_url"))
    d["official_source_kind"] = SRC.kind(d.get("official_source_url"))[1] if d.get("official_source_url") else ""
    d["official_deep"] = SRC.is_deep_link(d.get("official_source_url"))
    d["application_host"] = SRC.host(d.get("application_url"))
    if not light:
        _funding_facts(d)
        d["quick_answer"] = quick_answer(d)
        d["summary_rows"] = summary_rows(d)
        d["apply_glance"] = apply_glance(d)
        d["faq_all"] = all_faqs(d)
    return d


# ---------------------------------------------------------------- public listing

def _like_code(column, code):
    return f"{column} LIKE ?", f"%,{code},%"


# ---------------------------------------------------------------- free-text search

# Words that say nothing about which listing someone wants.
STOPWORDS = {"a", "an", "and", "the", "of", "in", "for", "to", "at", "on", "with", "by", "from", "or", "no", "without",
             "scholarship", "scholarships", "programme", "program", "programs", "programmes", "study", "funded",
             "students", "student", "international", "waiver", "free", "jobs", "job", "opportunities"}
LEVEL_WORDS = {
    "phd": ["phd"], "doctoral": ["phd"], "doctorate": ["phd"], "postdoc": ["postdoc"], "postdoctoral": ["postdoc"],
    "master": ["masters", "ms", "mphil"], "masters": ["masters", "ms", "mphil"], "ms": ["ms", "masters"], "msc": ["ms", "masters"],
    "mphil": ["mphil"], "bachelor": ["undergrad", "bs"], "bachelors": ["undergrad", "bs"], "undergraduate": ["undergrad", "bs"],
    "undergrad": ["undergrad", "bs"], "bs": ["bs", "undergrad"], "bsc": ["bs", "undergrad"], "intermediate": ["inter1", "inter2"],
    "matric": ["matric"],
}
CATEGORY_WORDS = {"faculty": ["faculty"], "lecturer": ["faculty"], "professor": ["faculty"], "teaching": ["faculty"],
                  "postdoc": ["postdoc"], "postdoctoral": ["postdoc"], "internship": ["internship"], "internships": ["internship"],
                  "intern": ["internship"], "technician": ["technical"], "engineer": ["research_software", "technical"]}
FUNDING_WORDS = {"fully": ["fully_funded"], "partial": ["partially_funded"], "partially": ["partially_funded"],
                 "government": ["government"], "merit": ["merit"], "tuition": ["tuition_waiver"]}
COUNTRY_ALIASES = {"uk": "GB", "britain": "GB", "england": "GB", "scotland": "GB", "usa": "US", "us": "US", "america": "US",
                   "turkey": "TR", "turkiye": "TR", "korea": "KR", "uae": "AE", "emirates": "AE", "holland": "NL", "saudi": "SA"}


def _tokens(q):
    words = []
    for raw in (q or "").lower().replace("’", "'").split():
        w = raw.strip(".,;:!?()\"'")
        if w.endswith("'s"):
            w = w[:-2]
        if len(w) >= 2 and w not in STOPWORDS and w not in words:
            words.append(w)
    return words[:6]


def _countries_for(word):
    if word in COUNTRY_ALIASES:
        return [COUNTRY_ALIASES[word]]
    if len(word) < 4:
        return []
    return [code for code, nm in C.NAMES.items() if word in nm.lower()][:5]


def text_match(q, fields=("title", "organization", "summary", "field_of_study", "city")):
    """SQL for a free-text search. Each meaningful word must match the text, the country,
    the education level or the funding type, so "PhD Germany" and "fully funded master's" work."""
    words = _tokens(q)
    if not words:
        phrase = f"%{(q or '').strip()}%"
        return "(" + " OR ".join(f"{f} LIKE ?" for f in fields) + ")", [phrase] * len(fields)
    parts, params = [], []
    for w in words:
        ors = [f"{f} LIKE ?" for f in fields]
        ps = [f"%{w}%"] * len(fields)
        for code in _countries_for(w):
            ors += ["country_code = ?", "other_countries LIKE ?"]
            ps += [code, f"%,{code},%"]
        for lv in LEVEL_WORDS.get(w, []):
            ors.append("education_levels LIKE ?")
            ps.append(f"%,{lv},%")
        for fd in FUNDING_WORDS.get(w, []):
            ors.append("funding_types LIKE ?")
            ps.append(f"%,{fd},%")
        for cat in CATEGORY_WORDS.get(w, []):
            ors.append("job_category = ?")
            ps.append(cat)
        if w == "ielts":
            ors += ["language_req LIKE ?", "language_details LIKE ?"]
            ps += ["%ielts%", "%ielts%"]
        parts.append("(" + " OR ".join(ors) + ")")
        params += ps
    return "(" + " AND ".join(parts) + ")", params


def relevance(q):
    """ORDER BY expression (and its params) that puts title and organisation matches first."""
    words = _tokens(q) or [(q or "").strip()]
    expr, params = [], []
    for w in words[:4]:
        expr.append("CASE WHEN title LIKE ? THEN 3 ELSE 0 END + CASE WHEN organization LIKE ? THEN 2 ELSE 0 END "
                    "+ CASE WHEN summary LIKE ? THEN 1 ELSE 0 END")
        params += [f"%{w}%"] * 3
    return "(" + " + ".join(expr) + ")", params


def build_filters(kind, args):
    """Translate request args into SQL WHERE parts. Unknown values are ignored.
    kind is "scholarship", "job", or None for every kind (the home page "All" tab)."""
    where = ["status = 'published'"] + (["kind = ?"] if kind else [])
    params = [kind] if kind else []
    active = []
    now = iso_utc()
    today = now[:10]

    q = (args.get("q") or "").strip()[:100]
    if q:
        sql, ps = text_match(q)
        where.append(sql)
        params += ps
        active.append(("q", None, f"“{q}”"))

    country = (args.get("country") or "").upper()
    if country == "WW":
        where.append("is_worldwide = 1")
        active.append(("country", None, "Worldwide"))
    elif C.valid(country):
        where.append("(country_code = ? OR other_countries LIKE ? OR is_worldwide = 1)")
        params += [country, f"%,{country},%"]
        active.append(("country", None, f"{C.flag(country)} {C.name(country)}"))

    org = (args.get("org") or "").strip()[:100]
    if org:
        where.append("organization LIKE ?")
        params.append(f"%{org}%")
        active.append(("org", None, org))

    intl = args.get("intl")
    if intl == "yes":
        where.append("international_eligible = 'yes'")
        active.append(("intl", None, "International applicants eligible"))

    nat = (args.get("nat") or "").upper()
    if nat and C.valid(nat) and kind in ("scholarship", None):
        # A listing that names the nationalities it accepts is hidden when the student's is not among them. A listing that names
        # none stays visible (the page then says "check eligibility"): not knowing is not the same as excluded.
        where.append("(kind != 'scholarship' OR eligible_countries IS NULL OR eligible_countries = '' OR eligible_countries LIKE ? OR eligible_countries LIKE '%,ALL,%')")
        params.append(f"%,{nat},%")
        active.append(("nat", None, f"My nationality: {C.name(nat)}"))

    state = args.get("state", "open")
    if state == "open":
        where.append("(deadline_utc IS NULL OR deadline_utc >= ?)")
        params.append(now)
        where.append("id NOT IN (SELECT opportunity_id FROM opportunity_flags WHERE no_vacancy = 1)")   # a programme page with no vacancy is not "open"
    elif state == "novacancy":
        where.append("id IN (SELECT opportunity_id FROM opportunity_flags WHERE no_vacancy = 1)")
        active.append(("state", None, "Programme pages with no current vacancy"))
    elif state == "closed":
        where.append("deadline_utc IS NOT NULL AND deadline_utc < ?")
        params.append(now)
        active.append(("state", None, "Closed (archive)"))
    elif state == "all":
        active.append(("state", None, "Open and closed"))

    within = args.get("within")
    if within in {"7", "15", "30", "90"}:
        since = (parse_date(today) - timedelta(days=int(within))).isoformat()
        where.append("published_date IS NOT NULL AND published_date >= ?")
        params.append(since)
        active.append(("within", None, T.label(T.PUBLISHED_WITHIN, within)))
    pub_from, pub_to = parse_date(args.get("pub_from")), parse_date(args.get("pub_to"))
    if pub_from:
        where.append("published_date IS NOT NULL AND published_date >= ?")
        params.append(pub_from.isoformat())
        active.append(("pub_from", None, f"Published from {human_date(pub_from)}"))
    if pub_to:
        where.append("published_date IS NOT NULL AND published_date <= ?")
        params.append(pub_to.isoformat())
        active.append(("pub_to", None, f"Published until {human_date(pub_to)}"))

    deadline_before = parse_date(args.get("deadline_before"))
    if deadline_before:
        where.append("deadline_date IS NOT NULL AND deadline_date <= ?")
        params.append(deadline_before.isoformat())
        active.append(("deadline_before", None, f"Deadline by {human_date(deadline_before)}"))

    if kind in ("scholarship", None):
        groups = [g for g in args.getlist("lv") if g in {c for c, _l, _m in T.LEVEL_GROUPS}]
        if groups:
            codes = [m for c, _l, members in T.LEVEL_GROUPS if c in groups for m in members]
            parts = []
            for v in codes:
                sql, p = _like_code("education_levels", v)
                parts.append(sql)
                params.append(p)
            where.append("(" + " OR ".join(parts) + ")")
            active += [("lv", c, l) for c, l, _m in T.LEVEL_GROUPS if c in groups]
        for key, options, column in (
            ("level", T.EDU_LEVELS, "education_levels"),
            ("funding", T.FUNDING_TYPES, "funding_types"),
        ):
            values = [v for v in args.getlist(key) if v in T.codes(options)]
            if values:
                parts = []
                for v in values:
                    sql, p = _like_code(column, v)
                    parts.append(sql)
                    params.append(p)
                where.append("(" + " OR ".join(parts) + ")")
                active += [(key, v, T.label(options, v)) for v in values]
        langs = [v for v in args.getlist("lang") if v in T.codes(T.LANGUAGE_REQS)]
        if langs:
            where.append("language_req IN (%s)" % ",".join("?" * len(langs)))
            params += langs
            active += [("lang", v, T.label(T.LANGUAGE_REQS, v)) for v in langs]
        field = (args.get("field") or "").strip()[:80]
        if field:
            where.append("field_of_study LIKE ?")
            params.append(f"%{field}%")
            active.append(("field", None, f"Field: {field}"))
    if kind == "job":
        cats = [v for v in args.getlist("category") if v in T.codes(T.JOB_CATEGORIES)]
        if cats:
            where.append("job_category IN (%s)" % ",".join("?" * len(cats)))
            params += cats
            active += [("category", v, T.label(T.JOB_CATEGORIES, v)) for v in cats]
        types = [v for v in args.getlist("type") if v in T.codes(T.EMPLOYMENT_TYPES)]
        if types:
            parts = []
            for v in types:
                sql, p = _like_code("employment_types", v)
                parts.append(sql)
                params.append(p)
            where.append("(" + " OR ".join(parts) + ")")
            active += [("type", v, T.label(T.EMPLOYMENT_TYPES, v)) for v in types]
        exp = [v for v in args.getlist("experience") if v in T.codes(T.EXPERIENCE_LEVELS)]
        if exp:
            where.append("experience_level IN (%s)" % ",".join("?" * len(exp)))
            params += exp
            active += [("experience", v, T.label(T.EXPERIENCE_LEVELS, v)) for v in exp]
        qual = [v for v in args.getlist("qualification") if v in T.codes(T.QUALIFICATIONS)]
        if qual:
            where.append("qualification IN (%s)" % ",".join("?" * len(qual)))
            params += qual
            active += [("qualification", v, T.label(T.QUALIFICATIONS, v)) for v in qual]
        mode = args.get("mode")
        if args.get("remote") == "1":
            mode = "remote"                      # older links
        if mode == "remote":
            where.append("is_remote = 1")
            active.append(("mode", "remote", "Work mode: remote"))
        elif mode == "onsite":
            where.append("COALESCE(is_remote, 0) = 0")
            active.append(("mode", "onsite", "Work mode: on site"))
        if args.get("fresh") == "1":
            where.append("fresh_graduate = 1")
            active.append(("fresh", None, "Fresh graduates"))
        if args.get("salary") == "1":
            where.append("salary_verified = 1 AND salary_text != ''")
            active.append(("salary", None, "Salary stated"))
    return where, params, active, q


EMPLOYER_CAP = 3


def search(kind, args, page=1, extra=None, default_sort=None):
    """One page of listings. `extra` is a list of (sql, params) added to the filters."""
    where, params, active, q = build_filters(kind, args)
    for sql, ps in extra or []:
        where.append(sql)
        params += list(ps)
    sort = args.get("sort") or ("match" if q else (default_sort or "recent"))
    if sort == "updated":
        order = "updated_at DESC, id DESC"
        order_params = []
    elif sort == "featured":
        order = "featured DESC, CASE WHEN published_date IS NULL THEN 1 ELSE 0 END, published_date DESC, id DESC"
        order_params = []
    elif sort == "deadline":
        order = "CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc ASC, id DESC"
        order_params = []
    elif sort == "match" and q:
        rel, order_params = relevance(q)
        order = f"{rel} DESC, CASE WHEN deadline_utc IS NULL OR deadline_utc >= '{iso_utc()}' THEN 0 ELSE 1 END, published_date DESC"
    elif sort == "mixed":
        # Round robin across scholarships, jobs and internships, so the first page shows all three.
        grp = "CASE WHEN kind = 'scholarship' THEN 0 WHEN job_category = 'internship' THEN 2 ELSE 1 END"
        order = (f"ROW_NUMBER() OVER (PARTITION BY {grp} ORDER BY featured DESC, CASE WHEN published_date IS NULL THEN 1 ELSE 0 END, published_date DESC, id DESC), "
                 f"{grp}, id DESC")
        order_params = []
    else:
        recent = "CASE WHEN published_date IS NULL THEN 1 ELSE 0 END, published_date DESC, id DESC"
        if kind == "job":
            # One employer must not fill a whole page: after EMPLOYER_CAP listings from the same employer, its others come later.
            order = f"(ROW_NUMBER() OVER (PARTITION BY organization ORDER BY {recent})) > {EMPLOYER_CAP}, {recent}"
        else:
            order = recent
        order_params = []
    where_sql = " AND ".join(where)
    total = query(f"SELECT COUNT(*) AS n FROM opportunities WHERE {where_sql}", params, one=True)["n"]
    page = max(1, page)
    rows = query(
        f"SELECT * FROM opportunities WHERE {where_sql} ORDER BY {order} LIMIT ? OFFSET ?",
        params + order_params + [PAGE_SIZE, (page - 1) * PAGE_SIZE],
    )
    return [enrich(r) for r in rows], total, active


def parse_faq(text):
    """Turn "Q: ...\nA: ..." blocks into [(question, answer)]. Lines without a prefix continue the answer."""
    pairs, q, a = [], None, []
    for raw in (text or "").replace("\r", "").split("\n"):
        line = raw.strip()
        if line[:2].upper() == "Q:":
            if q and a:
                pairs.append((q, " ".join(a).strip()))
            q, a = line[2:].strip(), []
        elif line[:2].upper() == "A:":
            a.append(line[2:].strip())
        elif line and q is not None:
            a.append(line)
    if q and a:
        pairs.append((q, " ".join(a).strip()))
    return pairs


def count(kind, pairs):
    """Number of open published listings matching filter pairs, e.g. [("level", "phd")]."""
    from werkzeug.datastructures import MultiDict
    where, params, _active, _q = build_filters(kind, MultiDict(pairs))
    return query(f"SELECT COUNT(*) AS n FROM opportunities WHERE {' AND '.join(where)}", params, one=True)["n"]


def verified(limit=6):
    """Open listings whose details were confirmed against the official source, soonest deadline first."""
    rows = query(
        "SELECT * FROM opportunities WHERE status = 'published' AND verification_status = 'verified' "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?) "
        "ORDER BY CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc ASC, id DESC LIMIT ?",
        (iso_utc(), limit),
    )
    return [enrich(r) for r in rows]


def internships(limit=6):
    rows = query(
        "SELECT * FROM opportunities WHERE kind = 'job' AND status = 'published' AND job_category = 'internship' "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?) "
        "ORDER BY CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc ASC, id DESC LIMIT ?",
        (iso_utc(), limit),
    )
    return [enrich(r) for r in rows]


def latest(kind, limit=6):
    rows = query(
        "SELECT * FROM opportunities WHERE kind = ? AND status = 'published' "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?) "
        "ORDER BY CASE WHEN published_date IS NULL THEN 1 ELSE 0 END, published_date DESC, id DESC LIMIT ?",
        (kind, iso_utc(), limit),
    )
    return [enrich(r) for r in rows]


def closing_soon(days=30, limit=6):
    now = utcnow()
    rows = query(
        "SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc >= ? AND deadline_utc <= ? "
        "ORDER BY deadline_utc ASC LIMIT ?",
        (iso_utc(now), iso_utc(now + timedelta(days=days)), limit),
    )
    return [enrich(r) for r in rows]


def country_counts(limit=12):
    now = iso_utc()
    rows = query(
        "SELECT country_code, SUM(kind = 'scholarship') AS s, SUM(kind = 'job') AS j, COUNT(*) AS n "
        "FROM opportunities WHERE status = 'published' AND country_code IS NOT NULL "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?) "
        "GROUP BY country_code ORDER BY n DESC, country_code LIMIT ?",
        (now, limit),
    )
    return [{"code": r["country_code"], "name": C.name(r["country_code"]), "flag": C.flag(r["country_code"]),
             "n": r["n"], "kind": "scholarship" if r["s"] >= r["j"] else "job"} for r in rows]


def level_counts():
    now = iso_utc()
    rows = query(
        "SELECT education_levels FROM opportunities WHERE kind = 'scholarship' AND status = 'published' "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?)", (now,),
    )
    counts = {c: 0 for c, _ in T.EDU_LEVELS}
    for r in rows:
        for c in T.split_multi(r["education_levels"]):
            if c in counts:
                counts[c] += 1
    return [{"code": c, "label": label, "n": counts[c]} for c, label in T.EDU_LEVELS]


def funding_counts():
    now = iso_utc()
    rows = query(
        "SELECT funding_types FROM opportunities WHERE kind = 'scholarship' AND status = 'published' "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?)", (now,),
    )
    counts = {c: 0 for c, _ in T.FUNDING_TYPES}
    for r in rows:
        for c in T.split_multi(r["funding_types"]):
            if c in counts:
                counts[c] += 1
    return counts


def open_count(kind):
    return query(
        "SELECT COUNT(*) AS n FROM opportunities WHERE kind = ? AND status = 'published' "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?)", (kind, iso_utc()), one=True,
    )["n"]


def get_by_slug(kind, slug):
    row = query("SELECT * FROM opportunities WHERE kind = ? AND slug = ? AND status = 'published'", (kind, slug), one=True)
    return enrich(row) if row else None


def related(opp, limit=3):
    """Open listings that share something real with this one: country, education level, funding type
    or job category. Listings with nothing in common are never shown as related."""
    rows = query(
        "SELECT * FROM opportunities WHERE kind = ? AND status = 'published' AND id != ? "
        "AND (deadline_utc IS NULL OR deadline_utc >= ?) LIMIT 300",
        (opp["kind"], opp["id"], iso_utc()),
    )
    levels = set(T.split_multi(opp.get("education_levels")))
    funding = set(T.split_multi(opp.get("funding_types"))) & {"fully_funded", "partially_funded", "government", "university"}
    countries = {opp.get("country_code")} | set(T.split_multi(opp.get("other_countries")))
    countries.discard(None)
    scored = []
    for r in rows:
        score = 0
        if r["country_code"] in countries or countries & set(T.split_multi(r["other_countries"])):
            score += 3
        if levels & set(T.split_multi(r["education_levels"])):
            score += 2
        if funding & set(T.split_multi(r["funding_types"])):
            score += 1
        if opp.get("job_category") and r["job_category"] == opp.get("job_category"):
            score += 2
        if score:
            scored.append((score, r["deadline_utc"] or "9999", r))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [enrich(r) for _s, _d, r in scored[:limit]]


_LISTING_LINK = re.compile(r"\[([^\]]+)\]\(/(scholarships|jobs|internships)/([A-Za-z0-9_\-]+)(?:#[^)\s]*)?\)")


def link_only_live_listings(body):
    """Guide text names listings with links such as [Name](/internships/some-slug). Once a call has closed and its listing has
    left the site, that path answers 404, so the link is shown as plain text instead. A listing that is still on the site
    (open, or closed but kept for reference) keeps its link. Nothing in the stored guide changes: a listing that comes back
    gets its link back the next time the page is built."""
    found = {m.group(3) for m in _LISTING_LINK.finditer(body or "")}
    if not found:
        return body
    slugs = sorted(found)
    rows = query("SELECT slug, kind FROM opportunities WHERE status = 'published' AND slug IN (%s)" % ",".join("?" * len(slugs)), slugs)
    kinds = {r["slug"]: r["kind"] for r in rows}

    def keep_or_unlink(m):
        want = "scholarship" if m.group(2) == "scholarships" else "job"
        return m.group(0) if kinds.get(m.group(3)) == want else m.group(1)

    return _LISTING_LINK.sub(keep_or_unlink, body)


def by_ids(ids):
    ids = [int(i) for i in ids if str(i).isdigit()][:50]
    if not ids:
        return []
    rows = query(
        "SELECT * FROM opportunities WHERE status = 'published' AND id IN (%s)" % ",".join("?" * len(ids)), ids,
    )
    return [enrich(r) for r in rows]


def _value(row, key):
    try:
        return row[key]
    except (KeyError, IndexError):
        return None


def changed_at(row):
    """The last time a list page that shows this listing really changed because of it: when the listing was added or
    when a reader-visible part of it was edited, whichever is later. (A listing's own page uses `content_modified_at`
    alone: being created is not a modification of that page.) Returns an ISO timestamp or None."""
    values = [v for v in (_value(row, "created_at"), _value(row, "content_modified_at")) if v]
    return max(values) if values else None


def count_view(opp_id):
    execute("UPDATE opportunities SET view_count = view_count + 1 WHERE id = ?", (opp_id,))


# ---------------------------------------------------------------- saving (admin + seed)

FIELDS = [
    "kind", "title", "organization", "organization_type", "country_code", "other_countries", "city",
    "is_worldwide", "is_remote", "education_levels", "funding_types", "language_req", "field_of_study",
    "min_qualification", "min_marks", "duration", "funding_coverage", "international_eligible",
    "job_category", "qualification", "experience_level", "employment_types", "fresh_graduate",
    "salary_text", "salary_verified", "summary", "overview", "organization_info", "eligibility",
    "required_documents", "application_procedure", "important_dates", "language_details",
    "official_source_url", "application_url", "published_date", "published_note", "opens_date",
    "deadline_date", "deadline_time", "deadline_tz", "deadline_note", "rolling",
    "verification_status", "verification_notes", "last_verified_at", "status", "source_type",
    "confidence", "meta_title", "meta_description", "applicant_notes", "faq", "featured",
    "recurring", "next_cycle_note", "eligible_countries", "secondary_sources",
]


def unique_slug(title, kind, exclude_id=None):
    base = slugify(title)
    slug, n = base, 2
    while True:
        row = query("SELECT id FROM opportunities WHERE slug = ?", (slug,), one=True)
        if not row or row["id"] == exclude_id:
            return slug
        slug = f"{base}-{n}"
        n += 1


def find_duplicates(data, exclude_id=None):
    key = dedupe_key(data["title"], data["organization"], data.get("country_code"))
    rows = query(
        "SELECT id, title, organization, status FROM opportunities WHERE (dedupe_key = ? "
        "OR (application_url != '' AND application_url = ?)) AND id != ?",
        (key, data.get("application_url") or "", exclude_id or 0),
    )
    return key, rows


NULLABLE = {"country_code", "published_date", "opens_date", "deadline_date", "last_verified_at", "confidence"}
DEFAULTS = {
    "is_worldwide": 0, "is_remote": 0, "fresh_graduate": 0, "salary_verified": 0, "rolling": 0, "featured": 0, "recurring": 0,
    "language_req": "unknown", "international_eligible": "unknown", "verification_status": "awaiting",
    "status": "pending", "source_type": "manual",
}


def save(data, opp_id=None):
    """Insert or update. Returns the id. `data` must already be validated."""
    now = iso_utc()
    data = dict(data)
    for col in FIELDS:
        if data.get(col) is None and col not in NULLABLE:
            data[col] = DEFAULTS.get(col, "")
    data["deadline_utc"] = deadline_to_utc(data.get("deadline_date"), data.get("deadline_time", ""), data.get("deadline_tz", ""))
    key, _ = find_duplicates(data, opp_id)
    data["dedupe_key"] = key
    cols = FIELDS + ["deadline_utc", "dedupe_key"]
    if opp_id:
        sets = ", ".join(f"{c} = ?" for c in cols)
        execute(f"UPDATE opportunities SET {sets}, updated_at = ? WHERE id = ?",
                [data.get(c) for c in cols] + [now, opp_id])
        _tell_indexnow(opp_id)
        return opp_id
    data["slug"] = data.get("slug") or unique_slug(data["title"], data["kind"])
    cols_all = cols + ["slug", "discovered_at", "created_at", "updated_at"]
    data.update(discovered_at=data.get("discovered_at") or now, created_at=now, updated_at=now)
    new_id = execute(
        f"INSERT INTO opportunities ({', '.join(cols_all)}) VALUES ({', '.join('?' * len(cols_all))})",
        [data.get(c) for c in cols_all],
    )
    _tell_indexnow(new_id)
    return new_id


def _tell_indexnow(opp_id):
    """A saved listing may be a new or changed public page. A no-op unless IndexNow is switched on; never raises."""
    try:
        from . import indexnow
        indexnow.after_listing_saved(opp_id)
    except Exception:
        pass
