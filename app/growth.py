"""Features that help visitors find more and come back: related links, site search, the deadline
calendar, calendar files, landing pages for common searches, and the most viewed listings.

Everything here reads real data. Landing-page text is original editorial copy; it describes how to
use a kind of opportunity and never states facts about a specific listing that the listing doesn't hold.
"""
from datetime import datetime, timedelta

from . import countries as C
from . import opportunities as O
from .db import query
from .utils import iso_utc, parse_date, utcnow

# ---------------------------------------------------------------- related guides and listings

GUIDES_BY_NEED = {
    "phd": ["finding-a-phd-supervisor-and-writing-the-first-email", "writing-a-research-proposal", "choosing-referees-and-reference-letters"],
    "scholarship": ["writing-a-statement-of-purpose", "scholarship-document-checklist", "choosing-referees-and-reference-letters"],
    "language": ["language-tests-ielts-toefl-and-alternatives"],
    "pakistan": ["scholarships-for-pakistani-students-how-to-plan", "hec-degree-attestation-and-documents-for-scholarships"],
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
    rows = query(
        "SELECT * FROM opportunities WHERE status = 'published' AND (title LIKE ? OR organization LIKE ? OR summary LIKE ? "
        "OR field_of_study LIKE ? OR city LIKE ? OR overview LIKE ?) "
        "ORDER BY CASE WHEN deadline_utc IS NULL OR deadline_utc >= ? THEN 0 ELSE 1 END, "
        "(CASE WHEN title LIKE ? THEN 0 ELSE 1 END), published_date DESC LIMIT ?",
        (like, like, like, like, like, like, iso_utc(), like, limit),
    )
    guides = query(
        "SELECT slug, title, summary, category, lang FROM guides WHERE status = 'published' AND (title LIKE ? OR summary LIKE ? OR body LIKE ?) "
        "ORDER BY (CASE WHEN title LIKE ? THEN 0 ELSE 1 END), published_at DESC LIMIT 12",
        (like, like, like, like),
    )
    return [O.enrich(r) for r in rows], guides


# ---------------------------------------------------------------- deadline calendar

def deadlines_by_month():
    rows = query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc IS NOT NULL AND deadline_utc >= ? "
                 "ORDER BY deadline_utc ASC", (iso_utc(),))
    months = {}
    for r in rows:
        o = O.enrich(r)
        d = parse_date(o["deadline_date"])
        key = d.strftime("%Y-%m")
        months.setdefault(key, {"label": d.strftime("%B %Y"), "items": []})["items"].append(o)
    undated = query("SELECT * FROM opportunities WHERE status = 'published' AND deadline_utc IS NULL ORDER BY published_date DESC")
    return list(months.values()), [O.enrich(r) for r in undated]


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
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Career Scholar//Deadlines//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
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
    "scholarships-for-pakistani-students": {
        "title": "Scholarships for Pakistani students",
        "h1": "Scholarships open to students from Pakistan",
        "meta": "Open scholarships that accept applicants from Pakistan, with deadlines, funding and official links, plus a step-by-step plan for Pakistani applicants.",
        "where": lambda: _intl_or("PK"),
        "intro": [
            "This page collects open scholarships that either name Pakistan as an eligible country or accept international applicants without a country restriction. Each one links to the official call, and we label how carefully we checked it.",
            "Pakistani applicants usually need a few things that other applicants don't: degrees and transcripts attested by the Higher Education Commission (HEC) when a funder or embassy asks for it, a passport valid well beyond the programme, and sometimes a nomination through a Pakistani body. Some programmes, such as Stipendium Hungaricum, also ask you to apply through HEC as the sending partner. Start these steps early, because attestation and passport renewals can take weeks.",
        ],
        "faq": [
            ("Do I need HEC attestation to apply?", "Many scholarships only ask for scanned degrees at the application stage and want attested copies later, for the offer or the visa. Read the call: if it says \"attested\" or \"verified by HEC\", plan for it before the deadline."),
            ("Is IELTS always required for Pakistani students?", "No. Some universities accept a letter confirming that your previous degree was taught in English, and some accept other tests. We only mark a test as not required when the official source says so."),
            ("Which scholarships are fully funded?", "Use the \"Fully funded\" filter. \"Fully funded\" means different things to different funders, so check what the listing says is covered: tuition, a monthly stipend, travel and health insurance."),
        ],
        "guides": ["scholarships-for-pakistani-students-how-to-plan", "hec-degree-attestation-and-documents-for-scholarships", "language-tests-ielts-toefl-and-alternatives"],
        "kind": "scholarship",
    },
    "scholarships-for-indian-students": {
        "title": "Scholarships for Indian students",
        "h1": "Scholarships open to students from India",
        "meta": "Open scholarships that accept applicants from India, with deadlines, funding and official links.",
        "where": lambda: _intl_or("IN"),
        "intro": [
            "These open scholarships either name India as an eligible country or accept international applicants without a country restriction. Each listing links to the official call and shows the deadline in a date you can plan around.",
            "Indian applicants are often asked for certified copies of degree certificates and mark sheets, a passport valid beyond the programme, and an English test or a medium-of-instruction letter. Check whether a funder needs a nomination from an Indian ministry or university before you start.",
        ],
        "faq": [
            ("Can I apply to several scholarships at once?", "Yes, unless a call says otherwise. Keep a tracker with deadlines, documents and referees so applications don't clash."),
            ("Are these scholarships only for Indian citizens?", "Most are open to several countries. The listing's eligibility section says who can apply; always confirm on the official page."),
        ],
        "guides": ["writing-a-statement-of-purpose", "scholarship-document-checklist", "language-tests-ielts-toefl-and-alternatives"],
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
}

COUNTRY_NOTES = {
    "GB": "Most taught master's degrees in the United Kingdom last one year full time, which keeps total costs lower than two-year programmes. Large funded schemes for international students include Chevening (the UK government's scholarship) and Commonwealth Scholarships for citizens of eligible Commonwealth countries, alongside university awards such as Gates Cambridge and the Clarendon Fund at Oxford.",
    "DE": "Public universities in most German states charge little or no tuition for many programmes, although a semester contribution applies and some states charge non-EU students. For a student visa you normally need to prove you can cover living costs, so funding still matters. DAAD is Germany's main scholarship organisation.",
    "CH": "Swiss universities charge comparatively modest tuition, but living costs are among the highest in Europe. Funded routes for international applicants are strongest at doctoral and postdoctoral level, including the Swiss Government Excellence Scholarships.",
    "NL": "Dutch master's programmes last one or two years. Tuition for students from outside the EU is high, so most funded routes are university scholarships or joint programmes such as Erasmus Mundus that include Dutch partners.",
    "HU": "Hungary's Stipendium Hungaricum programme, run by the Tempus Public Foundation, funds full degrees for students from partner countries. Applicants usually apply on the programme's portal and are also nominated by their home country's sending partner.",
    "HK": "Hong Kong's universities offer funded research degrees, and the Hong Kong PhD Fellowship Scheme supports outstanding doctoral students at local universities.",
    "SA": "Saudi universities, including KAUST, offer funded graduate fellowships that typically cover tuition and living support for admitted students. Read each call for the exact package.",
    "US": "In the United States, PhD students are commonly funded through university fellowships and teaching or research assistantships, while master's funding is more limited. For Pakistani students, the Fulbright programme is administered by the United States Educational Foundation in Pakistan (USEFP).",
    "DK": "Danish universities charge tuition to students from outside the EU and EEA, so funded routes are mostly university scholarships and joint programmes such as Erasmus Mundus.",
    "PK": "Scholarships within Pakistan are offered by the Higher Education Commission, provincial endowment funds and universities. Many are need-based or merit-based and have strict document requirements, so read each call carefully.",
    "IN": "Scholarships in India are offered by central and state governments, universities and private foundations. Many require domicile or category certificates; check what each call asks for.",
    "CA": "Canadian universities fund many research master's and PhD students through university awards and supervisor funding. Coursework master's degrees are more often self-funded.",
}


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


def country_items(code, limit=60):
    return _open_rows("(country_code = ? OR other_countries LIKE ?)", [code, f"%,{code},%"], SOONEST, limit)


def countries_with_listings():
    rows = query("SELECT country_code, COUNT(*) AS n FROM opportunities WHERE status = 'published' AND country_code IS NOT NULL "
                 "AND (deadline_utc IS NULL OR deadline_utc >= ?) GROUP BY country_code ORDER BY n DESC", (iso_utc(),))
    return [{"code": r["country_code"], "name": C.name(r["country_code"]), "slug": country_slug(r["country_code"]), "n": r["n"]} for r in rows]


MIN_INDEXABLE = 3  # pages with fewer open listings are shown to visitors but kept out of search engines
