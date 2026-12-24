"""Features that help visitors find more and come back: related links, site search, the deadline
calendar, calendar files, landing pages for common searches, and the most viewed listings.

Everything here reads real data. Landing-page text is original editorial copy; it describes how to
use a kind of opportunity and never states facts about a specific listing that the listing doesn't hold.
"""
import json
from datetime import datetime, timedelta
from pathlib import Path

from . import countries as C
from . import opportunities as O
from . import taxonomy as T
from .db import query
from .utils import iso_utc, parse_date, utcnow

# ---------------------------------------------------------------- related guides and listings

GUIDES_BY_NEED = {
    "phd": ["finding-a-phd-supervisor-and-writing-the-first-email", "writing-a-research-proposal", "choosing-referees-and-reference-letters"],
    "scholarship": ["writing-a-statement-of-purpose", "scholarship-document-checklist", "choosing-referees-and-reference-letters"],
    "language": ["language-tests-ielts-toefl-and-alternatives"],
    "faculty": ["applying-for-postdoc-and-faculty-jobs-checklist", "writing-a-cover-letter-for-academic-jobs", "building-an-academic-cv-that-is-easy-to-scan"],
    "job": ["how-to-write-a-cv-for-a-job-application", "writing-a-cover-letter-for-academic-jobs", "preparing-for-a-scholarship-or-job-interview"],
    "internship": ["research-internships-for-students-how-to-find-and-apply", "building-an-academic-cv-that-is-easy-to-scan", "writing-a-motivation-letter-that-answers-the-question"],
}


def _guides_by_slugs(slugs, limit):
    if not slugs:
        return []
    rows = query("SELECT slug, title, summary, category, lang FROM guides WHERE status = 'published' AND slug IN (%s)"
                 % ",".join("?" * len(slugs)), slugs)
    order = {s: i for i, s in enumerate(slugs)}
    return sorted(rows, key=lambda r: order.get(r["slug"], 99))[:limit]


def related_guides(opp, limit=3):
    """Guides that help with the next step for this listing, most relevant first."""
    wanted = []
    if opp["kind"] == "scholarship":
        if "phd" in (opp.get("education_levels") or "") or "postdoc" in (opp.get("education_levels") or ""):
            wanted += GUIDES_BY_NEED["phd"]
        wanted += GUIDES_BY_NEED["scholarship"]
        if opp.get("language_req") in ("ielts_required", "toefl_required", "other_english", "unknown"):
            wanted.insert(1, GUIDES_BY_NEED["language"][0])
    elif opp.get("job_category") == "internship":
        wanted += GUIDES_BY_NEED["internship"]
    elif opp.get("job_category") in ("faculty", "postdoc"):
        wanted += GUIDES_BY_NEED["faculty"]
    else:
        wanted += GUIDES_BY_NEED["job"]
    wanted = list(dict.fromkeys(wanted))
    found = _guides_by_slugs(wanted, limit)
    if len(found) < limit:
        have = [g["slug"] for g in found] or [""]
        more = query("SELECT slug, title, summary, category, lang FROM guides WHERE status = 'published' AND lang = 'en' "
                     "AND category = ? AND slug NOT IN (%s) ORDER BY published_at DESC LIMIT ?" % ",".join("?" * len(have)),
                     ["scholarship" if opp["kind"] == "scholarship" else "career", *have, limit - len(found)])
        found += more
    return found


JOB_GUIDES = {"applying-for-postdoc-and-faculty-jobs-checklist", "writing-a-cover-letter-for-academic-jobs",
              "how-to-write-a-cv-for-a-job-application", "building-a-research-profile-orcid-google-scholar",
              "building-an-academic-cv-that-is-easy-to-scan"}
INTERNSHIP_GUIDES = {"research-internships-for-students-how-to-find-and-apply"}
PHD_GUIDES = {"finding-a-phd-supervisor-and-writing-the-first-email", "writing-a-research-proposal"}


def _open_rows(where, params, order, limit):
    rows = query(f"SELECT * FROM opportunities WHERE status = 'published' AND (deadline_utc IS NULL OR deadline_utc >= ?) "
                 f"AND {where} ORDER BY {order} LIMIT ?", [iso_utc(), *params, limit])
    return [O.enrich(r) for r in rows]


SOONEST = "CASE WHEN deadline_utc IS NULL THEN 1 ELSE 0 END, deadline_utc ASC, id DESC"


def related_listings(guide, limit=3):
    """Open listings a reader of this guide is likely to apply to next."""
    slug = guide["slug"]
    if slug in INTERNSHIP_GUIDES:
        items = _open_rows("kind = 'job' AND job_category = 'internship'", [], SOONEST, limit)
    elif slug in JOB_GUIDES:
        items = _open_rows("kind = 'job'", [], SOONEST, limit)
    elif slug in PHD_GUIDES:
        items = _open_rows("kind = 'scholarship' AND education_levels LIKE '%,phd,%'", [], SOONEST, limit)
    elif guide["category"] == "career":
        items = _open_rows("kind = 'job'", [], SOONEST, limit)
    else:
        items = _open_rows("kind = 'scholarship'", [], SOONEST, limit)
    if len(items) < limit:
        have = [o["id"] for o in items] or [0]
        items += _open_rows("id NOT IN (%s)" % ",".join("?" * len(have)), have, SOONEST, limit - len(items))
    return items


def most_viewed(limit=5):
    return _open_rows("view_count > 0", [], "view_count DESC, id DESC", limit)


# ---------------------------------------------------------------- site search

def search(q, limit=24):
    q = (q or "").strip()[:100]
    if len(q) < 2:
        return [], []
    like = f"%{q}%"
    match, params = O.text_match(q, ("title", "organization", "summary", "field_of_study", "city", "overview"))
    rel, rel_params = O.relevance(q)
    rows = query(
        f"SELECT * FROM opportunities WHERE status = 'published' AND {match} "
        "ORDER BY CASE WHEN deadline_utc IS NULL OR deadline_utc >= ? THEN 0 ELSE 1 END, "
        f"{rel} DESC, published_date DESC LIMIT ?",
        (*params, iso_utc(), *rel_params, limit),
    )
    guides = query(
        "SELECT slug, title, summary, category, lang FROM guides WHERE status = 'published' AND (title LIKE ? OR summary LIKE ? OR body LIKE ?) "
        "ORDER BY (CASE WHEN title LIKE ? THEN 0 ELSE 1 END), published_at DESC LIMIT 12",
        (like, like, like, like),
    )
    return [O.enrich(r) for r in rows], guides


# ---------------------------------------------------------------- deadline calendar

def _kind_sql(kind):
    """Extra SQL for the deadlines tabs: scholarships, jobs (university jobs, not internships) or internships."""
    return {"scholarship": " AND kind = 'scholarship'", "job": " AND kind = 'job' AND COALESCE(job_category, '') != 'internship'",
            "internship": " AND kind = 'job' AND job_category = 'internship'"}.get(kind, "")


def deadlines_by_month(kind=""):
    rows = query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc IS NOT NULL AND deadline_utc >= ?" + _kind_sql(kind)
                 + " ORDER BY deadline_utc ASC", (iso_utc(),))
    months = {}
    for r in rows:
        o = O.enrich(r, light=True)   # the calendar rows show title, place and days left only
        d = parse_date(o["deadline_date"])
        key = d.strftime("%Y-%m")
        months.setdefault(key, {"label": d.strftime("%B %Y"), "items": []})["items"].append(o)
    undated = query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc IS NULL" + _kind_sql(kind) + " ORDER BY published_date DESC")
    return list(months.values()), [O.enrich(r, light=True) for r in undated]


# ---------------------------------------------------------------- calendar files

def _ics_escape(text):
    return (text or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line):
    out, raw = [], line.encode("utf-8")
    while len(raw) > 73:
        cut = 73
        while (raw[cut] & 0xC0) == 0x80:  # don't split a UTF-8 character
            cut -= 1
        out.append(raw[:cut].decode("utf-8"))
        raw = raw[cut:]
    out.append(raw.decode("utf-8"))
    return "\r\n ".join(out)


def ics_for(opp, site_url):
    """An iCalendar file with the deadline and a reminder a week before."""
    d = parse_date(opp["deadline_date"])
    stamp = utcnow().strftime("%Y%m%dT%H%M%SZ")
    url = site_url + opp["path"]
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Scholar Career//Deadlines//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             "BEGIN:VEVENT", f"UID:opportunity-{opp['id']}@career-scholar", f"DTSTAMP:{stamp}"]
    if opp.get("deadline_time") and opp.get("deadline_utc"):
        start = datetime.strptime(opp["deadline_utc"][:19], "%Y-%m-%dT%H:%M:%S")
        lines += [f"DTSTART:{(start - timedelta(hours=1)).strftime('%Y%m%dT%H%M%SZ')}", f"DTEND:{start.strftime('%Y%m%dT%H%M%SZ')}"]
    else:
        lines += [f"DTSTART;VALUE=DATE:{d.strftime('%Y%m%d')}", f"DTEND;VALUE=DATE:{(d + timedelta(days=1)).strftime('%Y%m%d')}"]
    desc = f"{opp['organization']}. Check the official page before you apply: {opp['application_url'] or opp['official_source_url']} — Details: {url}"
    lines += [f"SUMMARY:{_ics_escape('Deadline: ' + opp['title'])}", f"DESCRIPTION:{_ics_escape(desc)}", f"URL:{url}",
              "BEGIN:VALARM", "TRIGGER:-P7D", "ACTION:DISPLAY", f"DESCRIPTION:{_ics_escape('One week left: ' + opp['title'])}", "END:VALARM",
              "END:VEVENT", "END:VCALENDAR"]
    return "\r\n".join(_fold(l) for l in lines) + "\r\n"


def google_calendar_url(opp, site_url):
    from urllib.parse import urlencode
    d = parse_date(opp["deadline_date"])
    return "https://calendar.google.com/calendar/render?" + urlencode({
        "action": "TEMPLATE",
        "text": "Deadline: " + opp["title"],
        "dates": f"{d.strftime('%Y%m%d')}/{(d + timedelta(days=1)).strftime('%Y%m%d')}",
        "details": f"{opp['organization']}. Details and official link: {site_url}{opp['path']}",
    })


# ---------------------------------------------------------------- landing pages for common searches

def _intl_or(country):
    name = C.name(country)
    return ("(international_eligible = 'yes' OR country_code = ? OR other_countries LIKE ? OR is_worldwide = 1 "
            "OR eligibility LIKE ? OR overview LIKE ? OR applicant_notes LIKE ?)",
            [country, f"%,{country},%", f"%{name}%", f"%{name}%", f"%{name}%"])


LANDINGS = {
    "scholarships-for-international-students": {
        "title": "Scholarships for international students",
        "h1": "Scholarships open to international students",
        "meta": "Open scholarships that accept applicants from other countries, with deadlines, funding and official links to apply.",
        "where": lambda: ("international_eligible = 'yes'", []),
        "intro": [
            "This page collects open scholarships that accept applicants from outside the host country. Each one links to the official call, with the deadline and when it was last checked.",
            "\"International\" rarely means every country. Many awards list eligible nationalities, so read the eligibility section of each listing and confirm on the official page that your country is included before you start your documents.",
        ],
        "faq": [
            ("Do I need an English test?", "Usually, but not always. Some universities accept a letter confirming that your previous degree was taught in English, and some accept other tests. A listing only says a test is not required when the official source says so."),
            ("Do I need my degree certificates attested or translated?", "Many scholarships only ask for scanned documents when you apply and want certified, attested or translated copies later, for the offer or the visa. Read the call and plan for it before the deadline."),
            ("Which scholarships are fully funded?", "Use the \"Fully funded\" filter. \"Fully funded\" means different things to different funders, so check what the listing says is covered: tuition, a monthly stipend, travel and health insurance."),
        ],
        "guides": ["scholarship-document-checklist", "language-tests-ielts-toefl-and-alternatives", "writing-a-statement-of-purpose"],
        "kind": "scholarship",
    },
    "fully-funded-scholarships": {
        "title": "Fully funded scholarships",
        "h1": "Fully funded scholarships",
        "meta": "Open fully funded scholarships for bachelor's, master's and PhD study, with what each one covers, deadlines and official links.",
        "where": lambda: ("funding_types LIKE ?", ["%,fully_funded,%"]),
        "intro": [
            "A fully funded scholarship usually covers tuition and a living allowance, and often travel and health insurance too. There is no single definition, so every listing below shows the funding details stated by the funder, not our summary of what \"fully funded\" should mean.",
            "Fully funded awards are the most competitive. Apply to a balanced list: a few ambitious choices, several realistic ones, and programmes where your profile matches the stated priorities.",
        ],
        "faq": [
            ("Does fully funded include flights?", "Sometimes. Some funders pay a return ticket, others a one-off travel allowance, and some nothing. The funding section of each listing says what the official source states."),
            ("Can I work while on a fully funded scholarship?", "That depends on the funder's rules and your visa. Some scholarships limit outside work; some student visas limit hours. Check both before you plan your budget."),
        ],
        "guides": ["scholarship-types-fully-funded-partial-and-more", "budgeting-for-study-abroad", "common-scholarship-application-mistakes"],
        "kind": "scholarship",
    },
    "masters-scholarships": {
        "title": "Master's scholarships",
        "h1": "Scholarships for master's degrees",
        "meta": "Open scholarships for master's, MS and MPhil study, with deadlines, funding and official application links.",
        "where": lambda: ("(education_levels LIKE ? OR education_levels LIKE ? OR education_levels LIKE ?)", ["%,masters,%", "%,ms,%", "%,mphil,%"]),
        "intro": [
            "These scholarships fund master's, MS and MPhil study. Many are tied to a specific programme, such as an Erasmus Mundus joint master's, while others fund any eligible course at a university.",
            "For most master's scholarships the statement of purpose and references carry the most weight after your grades. Tailor each statement to the programme and give referees at least a month.",
        ],
        "faq": [
            ("Do I need an admission letter before applying?", "It varies. Some scholarships require an offer first, others let you apply for the course and the scholarship together. The \"How to apply\" section of each listing explains the order."),
            ("Is work experience required?", "Some government schemes ask for it; most university scholarships don't. Check the eligibility section of each listing."),
        ],
        "guides": ["writing-a-statement-of-purpose", "choosing-a-country-and-university-for-masters", "choosing-referees-and-reference-letters"],
        "kind": "scholarship",
    },
    "phd-scholarships": {
        "title": "PhD scholarships",
        "h1": "PhD scholarships and fellowships",
        "meta": "Open PhD scholarships and doctoral fellowships with deadlines, funding and official links, plus guidance on supervisors and research proposals.",
        "where": lambda: ("education_levels LIKE ?", ["%,phd,%"]),
        "intro": [
            "These scholarships and fellowships fund doctoral study. For many of them the most important step comes before the application: finding a supervisor whose research matches yours and who is willing to support your application.",
            "Read each listing for whether you apply to the funder, the university or a specific advertised project, and whether a research proposal is required.",
        ],
        "faq": [
            ("Should I contact a supervisor before applying?", "For most research-based PhDs, yes. A short, specific email that shows you have read their work is the usual first step."),
            ("How long should a research proposal be?", "Follow the programme's limit. Many ask for two to five pages; some give a template."),
        ],
        "guides": ["finding-a-phd-supervisor-and-writing-the-first-email", "writing-a-research-proposal", "choosing-referees-and-reference-letters"],
        "kind": "scholarship",
    },
    "undergraduate-scholarships": {
        "title": "Undergraduate scholarships",
        "h1": "Scholarships for bachelor's degrees",
        "meta": "Open scholarships for undergraduate, bachelor's and BS study, with deadlines and official links.",
        "where": lambda: ("(education_levels LIKE ? OR education_levels LIKE ?)", ["%,undergrad,%", "%,bs,%"]),
        "intro": [
            "These scholarships fund bachelor's and BS degrees. Undergraduate awards often look at school results, entrance tests and a personal statement, and some also consider financial need.",
            "Check the age limit and the education system rules: some funders need your intermediate or A-level results to be converted or verified.",
        ],
        "faq": [
            ("Can I apply before my final results?", "Often yes, with predicted or current results, but you will need the final certificates before the offer is confirmed."),
        ],
        "guides": ["writing-a-motivation-letter-that-answers-the-question", "scholarship-document-checklist", "budgeting-for-study-abroad"],
        "kind": "scholarship",
    },
    "scholarships-in-europe": {
        "title": "Scholarships in Europe",
        "h1": "Scholarships to study in Europe",
        "meta": "Open scholarships at universities and programmes in Europe, including joint master's degrees that run in several countries, with deadlines and official links.",
        "where": lambda: _in_countries(EUROPE),
        "intro": [
            "These open scholarships are for study at universities in Europe, including joint programmes such as Erasmus Mundus that move between several European countries. Each listing links to the official call with its deadline.",
            "Tuition, living costs and visa rules differ a lot between European countries. Check what each scholarship covers, and whether the host country asks you to show proof of funds for the visa even when tuition is free.",
        ],
        "faq": [
            ("Is study in Europe free for international students?", "Some public universities charge little or no tuition, for example in Germany, but many countries charge students from outside the EU. Living costs and visa requirements apply everywhere, so funding still matters."),
            ("What is Erasmus Mundus?", "Erasmus Mundus Joint Master's programmes are run by groups of European universities. Students study in at least two countries, and the programmes award scholarships that are listed on each programme's own website."),
        ],
        "guides": ["writing-a-statement-of-purpose", "scholarship-document-checklist", "first-month-abroad-checklist"],
        "kind": "scholarship",
    },
    # Audience pages. They exist only while enough open, checked listings state who may apply: below
    # "min_open" the address redirects to the international students page (the old behaviour), and the page is
    # left out of the sitemap and the internal links. Eligibility comes from eligible_countries, which is filled
    # only from the official page's own wording.
    "scholarships-for-pakistani-students": {
        "title": "Scholarships for Pakistani students",
        "h1": "Scholarships Pakistani students can apply for",
        "meta": "Open scholarships whose official page names Pakistan, or says applicants of all nationalities may apply, with deadlines and official links.",
        "where": lambda: ("(eligible_countries LIKE ? OR eligible_countries LIKE ?) AND verification_status IN ('verified', 'partially_verified')",
                          ["%,PK,%", "%,ALL,%"]),
        "min_open": 8, "fallback": "scholarships-for-international-students",
        "intro": [
            "Every scholarship below has an official page that either names Pakistan among the eligible countries or says that applicants of all nationalities may apply. A listing whose official page is silent about nationality is not shown here, so this page is shorter than the list of scholarships for international students.",
            "Eligible on nationality does not mean you will qualify: degree level, grades, field, age and the host country's visa rules still apply. Open the eligibility section of each listing, then confirm everything on the official page before you start your documents.",
        ],
        "faq": [
            ("What does \"all nationalities\" mean?", "It means the official page does not limit the award by nationality. You still have to meet the other conditions, such as degree level, grades and field, and some awards exclude citizens of the host country or of the EU."),
            ("Why is a scholarship I know about not on this page?", "It may be closed, not added yet, or its official page may not say which nationalities can apply. We do not guess eligibility, so a listing joins this page only after its official page names Pakistan or all nationalities."),
            ("Are all of these awards free of repayment?", "No. Some awards are partly loans, for example half grant and half loan. The funding section of each listing says what the official source states about repayment."),
        ],
        "guides": ["scholarships-for-pakistani-students-how-to-plan", "scholarship-document-checklist", "language-tests-ielts-toefl-and-alternatives"],
        "kind": "scholarship",
    },
    "scholarships-for-indian-students": {
        "title": "Scholarships for Indian students",
        "h1": "Scholarships Indian students can apply for",
        "meta": "Open scholarships whose official page names India, or says applicants of all nationalities may apply, with deadlines and official links.",
        "where": lambda: ("(eligible_countries LIKE ? OR eligible_countries LIKE ?) AND verification_status IN ('verified', 'partially_verified')",
                          ["%,IN,%", "%,ALL,%"]),
        "min_open": 8, "fallback": "scholarships-for-international-students",
        "intro": [
            "Every scholarship below has an official page that either names India among the eligible countries or says that applicants of all nationalities may apply. A listing whose official page is silent about nationality is not shown here, so this page is shorter than the list of scholarships for international students.",
            "Eligible on nationality does not mean you will qualify: degree level, grades, field, age and the host country's visa rules still apply. Open the eligibility section of each listing, then confirm everything on the official page before you start your documents.",
        ],
        "faq": [
            ("What does \"all nationalities\" mean?", "It means the official page does not limit the award by nationality. You still have to meet the other conditions, such as degree level, grades and field, and some awards exclude citizens of the host country or of the EU."),
            ("Why is a scholarship I know about not on this page?", "It may be closed, not added yet, or its official page may not say which nationalities can apply. We do not guess eligibility, so a listing joins this page only after its official page names India or all nationalities."),
            ("Are all of these awards free of repayment?", "No. Some awards are partly loans, for example half grant and half loan. The funding section of each listing says what the official source states about repayment."),
        ],
        "guides": ["scholarship-document-checklist", "how-to-check-a-scholarship-is-real", "language-tests-ielts-toefl-and-alternatives"],
        "kind": "scholarship",
    },
    "scholarships-without-ielts": {
        "title": "Scholarships without IELTS",
        "h1": "Scholarships where IELTS is not required",
        "meta": "Open scholarships where the official source says IELTS is not required, or no language test is needed, with deadlines and official links.",
        "where": lambda: ("language_req IN ('ielts_not_required', 'none')", []),
        "intro": [
            "These scholarships say on their official pages that IELTS is not required, or that no language test is needed. A listing only appears here when the official source says so; we never guess.",
            "\"No IELTS\" usually still means you must prove your English in another way, such as a letter confirming that your previous degree was taught in English, or another accepted test. Read the language section of each listing and the official page.",
        ],
        "faq": [
            ("Can I get a scholarship without any English test?", "Sometimes. Many universities accept a medium-of-instruction letter from your previous university. Others accept tests such as TOEFL, PTE or Duolingo. The official page decides, so check it before you apply."),
            ("What is a medium-of-instruction letter?", "A letter from your university stating that your degree was taught in English. Ask your registrar's office; some universities issue it on request for a small fee."),
        ],
        "guides": ["language-tests-ielts-toefl-and-alternatives", "scholarship-document-checklist"],
        "kind": "scholarship",
    },
}


# Topic pages for university jobs and research internships. Same rules as the scholarship pages above: a page lists only
# open listings, is shown to search engines only with enough of them (landing_min), and `match` says whether one listing
# belongs on it (used for the "Browse similar opportunities" links on that listing's own page).
_JOBS_HUB = ("public.jobs", "All university jobs")
_RESEARCH_ASSISTANT_TITLES = ("research assistant", "research associate", "research officer")
LANDINGS.update({
    "lecturer-and-faculty-jobs": {
        "title": "Lecturer and faculty jobs",
        "h1": "Lecturer, professor and faculty jobs",
        "meta": "Open lecturer, professor and other faculty posts at universities, with closing dates, requirements and official application links.",
        "where": lambda: ("job_category = 'faculty'", []),
        "match": lambda o: o["job_category"] == "faculty",
        "intro": [
            "These are open teaching and faculty posts at universities: lecturers, assistant and associate professors and professors. Every listing links to the university's own advert, with the closing date and when we last checked it.",
            "Academic adverts differ a lot in what they ask for. Read the listing's eligibility and required documents, then confirm both on the official page before you apply: a post may ask for a research statement, a teaching statement or sample publications.",
        ],
        "faq": [
            ("What do academic job applications usually include?", "Most ask for a CV, a cover letter and the names of referees. Many add a research statement, a teaching statement or a publication list. The required documents section of each listing, and the official advert, say exactly what to send."),
            ("Do I need a PhD to apply for a lecturer post?", "Often yes, but not always: some teaching-focused or professional posts accept a master's degree with experience. The minimum qualification shown on each listing comes from the official advert."),
            ("Can I apply from another country?", "Many universities accept applications from abroad and some interview online, but visa and work-permit rules differ by country and employer. Check the advert and the university's guidance for international staff."),
        ],
        "guides": ["applying-for-postdoc-and-faculty-jobs-checklist", "writing-a-cover-letter-for-academic-jobs", "building-an-academic-cv-that-is-easy-to-scan"],
        "kind": "job", "hub": _JOBS_HUB,
    },
    "postdoc-and-research-positions": {
        "title": "Postdoctoral and research positions",
        "h1": "Postdoctoral and research positions",
        "meta": "Open postdoctoral and research staff positions at universities and institutes, with closing dates, duration and official application links.",
        "where": lambda: ("job_category = 'postdoc'", []),
        "match": lambda o: o["job_category"] == "postdoc",
        "intro": [
            "These are open postdoctoral and research positions, listed in the \"Postdoctoral and research\" category: fixed-term research posts for people who have completed a PhD, and some research staff roles. Each listing links to the official advert.",
            "Duration, funding source and the research group matter as much as the title. The listing shows the contract length and requirements the advert states; where it does not state something, the listing says so instead of guessing.",
        ],
        "faq": [
            ("How is a postdoctoral position different from a research assistant job?", "A postdoc is a fixed-term research post for someone who has finished a PhD, usually centred on producing research and publications. Research assistant posts are usually for people without a doctorate and are often tied to one project."),
            ("How long does a postdoctoral contract last?", "Commonly one to three years, sometimes with an extension, but it depends on the funder and the country. A listing shows the duration when the official advert states it."),
            ("Should I email the research group before applying?", "Follow the advert. Some groups welcome a short message first and some ask you to apply only through the portal. If questions are invited, send a brief email with your CV and one specific question."),
        ],
        "guides": ["applying-for-postdoc-and-faculty-jobs-checklist", "building-a-research-profile-orcid-google-scholar", "choosing-referees-and-reference-letters"],
        "kind": "job", "hub": _JOBS_HUB,
    },
    "research-assistant-and-associate-jobs": {
        "title": "Research assistant and associate jobs",
        "h1": "Research assistant, associate and officer jobs",
        "meta": "Open research assistant, research associate and research officer posts at universities, with closing dates and official application links.",
        "where": lambda: ("(" + " OR ".join("lower(title) LIKE ?" for _ in _RESEARCH_ASSISTANT_TITLES) + ") AND COALESCE(job_category, '') != 'internship'",
                          [f"%{t}%" for t in _RESEARCH_ASSISTANT_TITLES]),
        "match": lambda o: o["job_category"] != "internship" and any(t in (o["title"] or "").lower() for t in _RESEARCH_ASSISTANT_TITLES),
        "intro": [
            "These open posts have \"research assistant\", \"research associate\" or \"research officer\" in the title. They support a research project or a laboratory, and the employer's own advert is linked from every listing.",
            "The same title can mean different work at different universities, so read the role description and the listed qualifications. Pay is shown only when the official advert states it.",
        ],
        "faq": [
            ("What does a research assistant do?", "Usually supports a research project: collecting and analysing data, running experiments or surveys, reviewing literature and writing up methods. Duties differ, so read the role description in the advert."),
            ("Do I need a master's degree?", "It varies. Some posts accept a bachelor's degree with relevant experience and others ask for a master's. The qualification on each listing comes from the official advert."),
            ("Are these posts paid?", "Employment posts are normally paid, but the amount is not always published. When the official advert does not state the salary, the listing says it is not specified."),
        ],
        "guides": ["how-to-write-a-cv-for-a-job-application", "writing-a-cover-letter-for-academic-jobs", "preparing-for-a-scholarship-or-job-interview"],
        "kind": "job", "hub": _JOBS_HUB,
    },
    "university-administrative-jobs": {
        "title": "University administrative jobs",
        "h1": "University administration and management jobs",
        "meta": "Open administrative and management posts at universities, with closing dates, requirements and official application links.",
        "where": lambda: ("job_category = 'administration'", []),
        "match": lambda o: o["job_category"] == "administration",
        "intro": [
            "These are open non-teaching posts at universities, listed in the \"Administration and management\" category: roles that keep a university running beside teaching and research. Each listing links to the employer's own advert.",
            "Check the language requirements and the contract type on each listing, then confirm them on the official page: many administrative posts work in the local language and some are limited to residents or people with a work permit.",
        ],
        "faq": [
            ("What kinds of administrative jobs are listed?", "Posts outside teaching and research, such as in research administration, student services, finance, communications or management. Each listing names the role and the employer."),
            ("Do administrative posts require the local language?", "Often yes, because many universities work in the local language day to day. The language section of a listing and the official advert say which languages are needed."),
            ("How can I check that a job offer is genuine?", "Apply only through the university's own careers page, never pay a fee to be considered, and be careful with offers that arrive by chat or personal email. Our guide on spotting fake offers explains the warning signs."),
        ],
        "guides": ["how-to-write-a-cv-for-a-job-application", "preparing-for-a-scholarship-or-job-interview", "spotting-fake-job-and-scholarship-offers"],
        "kind": "job", "hub": _JOBS_HUB,
    },
    "summer-research-programs": {
        "title": "Summer research programmes",
        "h1": "Summer research programmes and internships",
        "meta": "Open summer research programmes and internships for students, with deadlines, funding details and official application links.",
        "where": lambda: ("job_category = 'internship' AND (lower(title) LIKE ? OR lower(summary) LIKE ?)", ["%summer%", "%summer%"]),
        "match": lambda o: o["job_category"] == "internship" and "summer" in ((o["title"] or "") + " " + (o["summary"] or "")).lower(),
        "intro": [
            "These open research programmes and internships mention summer in their title or summary. They place students in a university or research institute for a few weeks or months, and every listing links to the programme's official page.",
            "Summer programmes usually take applications months ahead. Funding differs: some pay a stipend, some cover only part of the costs and some are unpaid, so read each listing's funding section and confirm it on the official page.",
        ],
        "faq": [
            ("When do summer research programmes accept applications?", "Many close between winter and early spring, but dates vary a lot by programme. Each listing shows its deadline from the official page, and our timeline guide explains how to plan backwards from it."),
            ("Do summer research programmes pay a stipend?", "Some do, some cover only part of the costs and some do not pay. Each listing says what the official page states about funding, and says so when it does not state it."),
            ("Can international students apply?", "Many programmes accept international applicants, but some are limited to citizens, residents or students of partner universities. Check the eligibility section of each listing."),
        ],
        "guides": ["summer-research-internships-abroad-timeline-for-international-students", "research-internships-for-students-how-to-find-and-apply", "writing-a-statement-of-purpose"],
        "kind": "job", "hub": ("public.research_internships", "All research internships"),
    },
})

def landing_links():
    """Landing pages that have open listings right now, for internal links: (title, path, count)."""
    out = []
    for slug, spec in LANDINGS.items():
        n = landing_count(spec)
        if n and n >= spec.get("min_open", 1):
            out.append((spec["title"], "/" + slug, n))
    return out


def landing_min(spec):
    """Open listings a landing page needs before it is shown to search engines (country pages use the default)."""
    return spec.get("min_open", MIN_INDEXABLE)


# "Open now" for country pages and counts: a closing date still ahead, or a rolling programme. A listing with no date at all (for
# example a cycle that has not opened yet) and a programme page with no current vacancy are NOT counted as open.
OPEN_NOW = ("((deadline_utc >= ?) OR (deadline_utc IS NULL AND rolling = 1)) "
            "AND id NOT IN (SELECT opportunity_id FROM opportunity_flags WHERE no_vacancy = 1)")


def _open_country_counts():
    """{country code: counts} for every country that has a page. A listing counts for its own country and for
    each "other country" it names, exactly like country_items() and the sitemap do, so a country that has a page
    can never be missing from the lists that link to it."""
    rows = query("SELECT country_code, other_countries, kind, job_category FROM opportunities WHERE status = 'published' "
                 f"AND {OPEN_NOW}", (iso_utc(),))
    by = {}
    for r in rows:
        for code in {r["country_code"], *T.split_multi(r["other_countries"])}:
            if code and C.valid(code) and country_from_slug(country_slug(code)) == code:
                c = by.setdefault(code, {"code": code, "name": C.name(code), "slug": country_slug(code), "scholarship": 0, "job": 0, "internship": 0})
                # internships are counted on their own, so "jobs" really means jobs
                c["internship" if (r["kind"] == "job" and r["job_category"] == "internship") else r["kind"]] += 1
    return by


def country_breakdown():
    """Countries with open listings, with separate scholarship and job counts."""
    return sorted(_open_country_counts().values(), key=lambda c: (-(c["scholarship"] + c["job"] + c["internship"]), c["name"]))


# Countries counted as "Europe" for the Europe page (geographic Europe, including the UK and Switzerland).
EUROPE = ["AL", "AD", "AT", "BY", "BE", "BA", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IS", "IE",
          "IT", "XK", "LV", "LI", "LT", "LU", "MT", "MD", "MC", "ME", "NL", "MK", "NO", "PL", "PT", "RO", "SM", "RS", "SK",
          "SI", "ES", "SE", "CH", "UA", "GB", "VA"]


def _in_countries(codes):
    marks = ", ".join("?" for _ in codes)
    others = " OR ".join("other_countries LIKE ?" for _ in codes)
    return f"(country_code IN ({marks}) OR {others})", [*codes, *[f"%,{c},%" for c in codes]]


COUNTRY_NOTES = {
    "GB": "Most taught master's degrees in the United Kingdom last one year full time, which keeps total costs lower than two-year programmes. Large funded schemes for international students include Chevening (the UK government's scholarship) and Commonwealth Scholarships for citizens of eligible Commonwealth countries, alongside university awards such as Gates Cambridge and the Clarendon Fund at Oxford.",
    "DE": "Public universities in most German states charge little or no tuition for many programmes, although a semester contribution applies and some states charge non-EU students. For a student visa you normally need to prove you can cover living costs, so funding still matters. DAAD is Germany's main scholarship organisation.",
    "CH": "Swiss universities charge comparatively modest tuition, but living costs are among the highest in Europe. Funded routes for international applicants are strongest at doctoral and postdoctoral level, including the Swiss Government Excellence Scholarships.",
    "NL": "Dutch master's programmes last one or two years. Tuition for students from outside the EU is high, so most funded routes are university scholarships or joint programmes such as Erasmus Mundus that include Dutch partners.",
    "HU": "Hungary's Stipendium Hungaricum programme, run by the Tempus Public Foundation, funds full degrees for students from partner countries. Applicants usually apply on the programme's portal and are also nominated by their home country's sending partner.",
    "HK": "Hong Kong's universities offer funded research degrees, and the Hong Kong PhD Fellowship Scheme supports outstanding doctoral students at local universities.",
    "SA": "Saudi universities, including KAUST, offer funded graduate fellowships that typically cover tuition and living support for admitted students. Read each call for the exact package.",
    "US": "In the United States, PhD students are commonly funded through university fellowships and teaching or research assistantships, while master's funding is more limited. The Fulbright programme, run in many countries through a local commission or the US embassy, funds graduate study for international students.",
    "DK": "Danish universities charge tuition to students from outside the EU and EEA, so funded routes are mostly university scholarships and joint programmes such as Erasmus Mundus.",
    "PK": "Scholarships within Pakistan are offered by the Higher Education Commission, provincial endowment funds and universities. Many are need-based or merit-based and have strict document requirements, so read each call carefully.",
    "IN": "Scholarships in India are offered by central and state governments, universities and private foundations. Many require domicile or category certificates; check what each call asks for.",
    "CA": "Canadian universities fund many research master's and PhD students through university awards and supervisor funding. Coursework master's degrees are more often self-funded.",
}


_COUNTRY_GUIDES = None


def country_guide(slug):
    """The original text for a country page (seed/country_guides.json): three sections, three questions and a few
    official links, all written from the country's official pages. Returns {} for a country without one."""
    global _COUNTRY_GUIDES
    if _COUNTRY_GUIDES is None:
        path = Path(__file__).resolve().parent.parent / "seed" / "country_guides.json"
        try:
            _COUNTRY_GUIDES = {g["slug"]: g for g in json.loads(path.read_text(encoding="utf-8"))}
        except (OSError, ValueError, KeyError):
            _COUNTRY_GUIDES = {}
    return _COUNTRY_GUIDES.get(slug, {})


def country_slug(code):
    return C.name(code).lower().replace(" ", "-").replace("(", "").replace(")", "").replace("'", "").replace("ô", "o")


def country_from_slug(slug):
    for code, _name in C.COUNTRIES:
        if country_slug(code) == slug:
            return code
    return None


def landing_items(spec, limit=60):
    where, params = spec["where"]()
    return _open_rows(f"kind = ? AND {where}", [spec["kind"], *params], SOONEST, limit)


def landing_count(spec, limit=60):
    """How many open listings landing_items() would return, without loading or enriching them."""
    where, params = spec["where"]()
    row = query("SELECT COUNT(*) AS n FROM (SELECT 1 FROM opportunities WHERE status = 'published' "
                "AND (deadline_utc IS NULL OR deadline_utc >= ?) AND kind = ? AND " + where + " LIMIT ?)",
                [iso_utc(), spec["kind"], *params, limit], one=True)
    return row["n"]


def country_items(code, limit=60):
    """Open listings that are STUDIED or WORKED in this country (its own country or a named other location)."""
    rows = query(f"SELECT * FROM opportunities WHERE status = 'published' AND {OPEN_NOW} AND (country_code = ? OR other_countries LIKE ?) "
                 f"ORDER BY {SOONEST} LIMIT ?", [iso_utc(), code, f"%,{code},%", limit])
    return [O.enrich(r) for r in rows]


def open_to_students_from(code, limit=30):
    """Open scholarships that name this country among the nationalities they accept (listings open to everyone are not repeated here)."""
    rows = query(f"SELECT * FROM opportunities WHERE status = 'published' AND kind = 'scholarship' AND {OPEN_NOW} "
                 f"AND eligible_countries LIKE ? AND eligible_countries NOT LIKE '%,ALL,%' ORDER BY {SOONEST} LIMIT ?",
                 [iso_utc(), f"%,{code},%", limit])
    return [O.enrich(r) for r in rows]


def countries_with_listings():
    return [{"code": c["code"], "name": c["name"], "slug": c["slug"], "n": c["scholarship"] + c["job"] + c["internship"]} for c in country_breakdown()]


MIN_INDEXABLE = 3  # pages with fewer open listings are shown to visitors but kept out of search engines


def hubs_for(opp, limit=8):
    """Hub pages a listing belongs to, as (label, path): its countries, level, funding and the other landing
    pages it fits. Only hubs with enough open listings to be indexed are returned, so a listing never links to a
    thin page."""
    out = []
    codes = list(dict.fromkeys(c for c in [opp["country_code"], *T.split_multi(opp["other_countries"])] if c))
    counts = _open_country_counts()
    for code in codes[:2]:
        c = counts.get(code)
        if c and c["scholarship"] + c["job"] + c["internship"] >= MIN_INDEXABLE:
            out.append((f"Opportunities in {c['name']}", f"/opportunities-in/{c['slug']}"))
    wanted = []
    if opp["kind"] == "scholarship":
        eligible = set(T.split_multi(opp.get("eligible_countries")))
        if opp["verification_status"] in ("verified", "partially_verified"):  # audience pages first: they answer the most specific search
            if eligible & {"PK", "ALL"}:
                wanted.append("scholarships-for-pakistani-students")
            if eligible & {"IN", "ALL"}:
                wanted.append("scholarships-for-indian-students")
        levels, funding = set(T.split_multi(opp["education_levels"])), set(T.split_multi(opp["funding_types"]))
        if levels & {"masters", "ms", "mphil"}:
            wanted.append("masters-scholarships")
        if "phd" in levels:
            wanted.append("phd-scholarships")
        if levels & {"undergrad", "bs"}:
            wanted.append("undergraduate-scholarships")
        if "fully_funded" in funding:
            wanted.append("fully-funded-scholarships")
        if set(codes) & set(EUROPE):
            wanted.append("scholarships-in-europe")
        if opp["language_req"] in ("ielts_not_required", "none"):
            wanted.append("scholarships-without-ielts")
        if opp["international_eligible"] == "yes":
            wanted.append("scholarships-for-international-students")
    else:
        wanted += [slug for slug, spec in LANDINGS.items() if spec["kind"] == "job" and spec.get("match") and spec["match"](opp)]
    for slug in wanted:
        if landing_count(LANDINGS[slug]) >= landing_min(LANDINGS[slug]):
            out.append((LANDINGS[slug]["title"], "/" + slug))
    return out[:limit]
