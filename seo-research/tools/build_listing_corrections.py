"""Round-3 listing corrections (verified 8 Dec 2026 against the official pages).

Edits seed/opportunities.json in place and writes seed/listing_corrections.json: one {slug, field, old, new} row for every
field that changed, so databases that already hold the old text can be updated safely (bootstrap.apply_data_fixes only
changes a field that still holds exactly `old`; a value edited in the admin panel is never touched).

Sources read on 8 Dec 2026
  RELIC  https://www.relic-ma.eu/copia-de-degree-policy  (admissions), https://www.relic-ma.eu/programme,
         https://www.relic-ma.eu/_files/ugd/efdc59_78bda62f8f13452ea59d37bc2ab54893.pdf  (RELIC Joint Student Admission)
  TIGP   https://tigp.sinica.edu.tw/pages/3127 (programme), https://tigpsip.apps.sinica.edu.tw/index.php (application site),
         https://tigp.sinica.edu.tw/archives/7a31198da5269cc7 (instructions PDF), .../086a8da664c3795b (account PDF)
Jobs and internships: only wording that repeats what the header already says is removed or rewritten, using text already in
the listing ("The role:" and "Duration:" lines). Nothing is added that the listing did not already state.

Run from the repository root:  python3 seo-research/tools/build_listing_corrections.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app import countries as C  # noqa: E402
from app import taxonomy as T  # noqa: E402
SEED = ROOT / "seed" / "opportunities.json"
OUT = ROOT / "seed" / "listing_corrections.json"
VERIFIED = "2026-12-08T00:00:00Z"

RELIC = "relic-erasmus-mundus-joint-master-in-responsible-leadership-in-cultura"
TIGP = "tigp-international-internship-program-tigp-iip-2027-academia-sinica"

RELIC_NEW = {
    "summary": ("Two-year Erasmus Mundus joint master with study periods in the Netherlands, India and Poland (English track) or "
                "Mexico and Spain (Spanish–English track). Scholarships pay EUR 1,400 a month and cover participation costs, "
                "insurance and tuition. Apply by 28 February 2027."),
    "overview": (
        "RELIC is a two-year international Erasmus Mundus Joint Master on responsible leadership in cultural and religious heritage, "
        "delivered by a consortium of universities in the Netherlands, Poland, Cyprus, Spain, India and Mexico. Mobility is mandatory "
        "and built into the curriculum, and credits are recognised across the partner institutions. This page covers the 2027–2029 intake.\n\n"
        "All students start together at the University of Groningen (Netherlands), then follow one of two pathways:\n\n"
        "- English track: Groningen, then Sree Sankaracharya University of Sanskrit in Kalady (India) in semester 2, then "
        "Jagiellonian University in Kraków (Poland) in semester 3. Taught entirely in English; focus on religion, culture and the environment.\n"
        "- Spanish–English track: Groningen, then Universidad de Guanajuato (Mexico) in semester 2, then Universitat Autònoma de "
        "Barcelona (Spain) in semester 3. Taught in English in Groningen and Cyprus and in Spanish in Mexico and Spain; focus on "
        "community engagement, law, technology and culture.\n\n"
        "At the start of semester 4 both tracks meet for a two-week compulsory Intensive Immersion Course (5 ECTS) at The Cyprus Institute. "
        "The rest of the semester is the master's thesis (20 ECTS) and an optional internship or applied training (5 ECTS), which can be "
        "done at any partner institution. Each thesis is supervised jointly by academics from at least two partners.\n\n"
        "Who it is for: graduates in religious studies, cultural heritage, anthropology, history, law and related fields who want to work "
        "in heritage policy, governance and community-based practice."),
    "eligibility": (
        "- Bachelor's degree (or an equivalent qualification at EQF level 6) in a relevant field, for example religious studies, cultural "
        "heritage, anthropology, sociology, history, archaeology, art history, philosophy, cultural studies, law, political science, "
        "public administration, geography or social work. Other fields may be considered if the background clearly connects to the programme.\n"
        "- Strong academic record: a final grade of at least Second Class Upper Division (2:1) or an average of at least 75% (or equivalent).\n"
        "- For an Erasmus Mundus scholarship you must have finished your Bachelor's degree and hold the diploma when you apply. "
        "Self-funded applicants may apply in their final year if they finish before the programme starts.\n"
        "- You cannot receive an Erasmus Mundus scholarship if you already had an Erasmus+ EMJM, EMMC/EMJMD or PhD-level grant, "
        "or if you hold another EU-funded grant during your studies. Erasmus+ mobility grants for Bachelor's or Master's studies do not count against you.\n"
        "- English proof is required from all applicants (see Language requirements). Spanish–English track applicants also need Spanish proof."),
    "language_req": "other_english",
    "language_details": (
        "Accepted English tests, with certificates no older than two years: IELTS overall 7 with no band below 6.5; TOEFL iBT 100 with "
        "writing 25, reading 24, listening 22 and speaking 25; C1 Advanced 185; C2 Proficiency 185. Other tests are not accepted. "
        "Exemptions exist, for example for a Dutch VWO diploma or a degree taught entirely in English in the countries the admissions page lists. "
        "For the Spanish–English track you also need DELE C1 or C2 (APTO), SIELE C1 with no component below B2, or TELC Español C1, unless exempt."),
    "min_qualification": "Bachelor's degree (EQF level 6) in a relevant field",
    "field_of_study": "Cultural and religious heritage, religious studies, heritage law and governance, ecology and sustainability, digital heritage",
    "funding_types": ",fully_funded,tuition_waiver,",
    "funding_coverage": (
        "Erasmus Mundus scholarship (24 months): EUR 1,400 per month for living expenses, full coverage of programme participation costs, "
        "health insurance for the scholarship period and a full tuition fee waiver.\n\n"
        "All admitted students, including self-funded ones, receive a full participation fee waiver. Participation fees cover enrolment, "
        "tuition and full insurance. Accommodation, living costs, travel and mobility costs and visa fees are not covered by the waiver. "
        "Applicants with no scholarship therefore pay for their own living and travel costs."),
    "required_documents": (
        "Upload these as PDF files, in English or with a certified translation (all attachments together at most 25 MB; name files Surname_DocumentType):\n"
        "- The completed RELIC online application form\n"
        "- Copy of the photo page of a valid passport\n"
        "- Curriculum vitae in English (Europass format recommended)\n"
        "- Bachelor's degree certificate, and any other degree certificates. Applicants who have not graduated yet cannot receive the Erasmus Mundus scholarship\n"
        "- Academic transcripts: official records of courses and grades, as complete as possible at the time you apply\n"
        "- If you have not graduated yet: a list of courses still to complete (with credits), an explanation of the grading system and a writing sample such as your Bachelor's thesis or a research paper\n"
        "- Proof of English language proficiency, and of Spanish if you apply for the Spanish–English track, or evidence of an exemption\n"
        "- Motivation letter in English, maximum 750 words: your background, why RELIC fits your goals, how you will use it in your work or research, and your preferred mobility pathway\n"
        "- One letter of recommendation, preferably from your Bachelor's thesis supervisor or another academic who knows your work\n"
        "- Optional: proof of socio-economic vulnerability (for example proof of a grant for disadvantaged students, refugee or asylum-seeker status, "
        "membership of an Indigenous community or a government-issued proof of low income)"),
    "application_procedure": (
        "1. Applications open on 15 January 2027 and close on 28 February 2027. There is one deadline for scholarship and self-funded applicants.\n"
        "2. Read the admissions page and the RELIC Joint Student Admission PDF, then prepare the documents listed above.\n"
        "3. Complete RELIC's online application form and attach all documents. The admissions page does not publish a separate link to the form, "
        "so use the admissions page when the call opens, or write to relic-ma@rug.nl.\n"
        "4. Selection weighs academic background (60%), the motivation letter (20%), the reference (10%) and additional experience (10%), "
        "with up to 10% extra points for socio-economic vulnerability. The outcome is one of: Erasmus Mundus scholarship, reserve list, "
        "self-funded admission, conditional admission or not selected.\n"
        "5. Selected applicants must confirm within 15 days and then sign the Student Agreement with the RELIC consortium."),
    "organization_info": (
        "RELIC is coordinated by the University of Groningen, which also represents the consortium in the Student Agreement. "
        "The partner institutions named on the programme page are Sree Sankaracharya University of Sanskrit (India), Jagiellonian University (Poland), "
        "Universidad de Guanajuato (Mexico), Universitat Autònoma de Barcelona (Spain) and The Cyprus Institute."),
    "important_dates": (
        "- Applications open: 15 January 2027\n"
        "- Application deadline: 28 February 2027, for both scholarship and self-funded applicants (the page gives no closing time)\n"
        "- Admission outcomes: dates not announced on the page yet\n"
        "- After an offer: confirm within 15 days"),
    "official_source_url": "https://www.relic-ma.eu/programme",
    "verification_notes": ("Admissions page, programme page and the RELIC Joint Student Admission PDF read on the official site (relic-ma.eu) on 8 Dec 2026. "
                           "No separate application-portal link is published there."),
    "last_verified_at": VERIFIED,
}

TIGP_NEW = {
    "summary": ("Two-month paid summer research internship at Academia Sinica in Taiwan for overseas final-year undergraduates, master's "
                "students and graduates. Stipend of NTD 30,000 a month. Apply from 15 December 2026 to 15 January 2027."),
    "overview": (
        "The Taiwan International Internship Program (TIIP) is a pre-doctoral research training programme run by the Taiwan International "
        "Graduate Program (TIGP) at Academia Sinica, Taipei. Overseas students get hands-on research training and scientific experience at "
        "Academia Sinica and partner universities, with the chance to learn Chinese.\n\n"
        "Each intern works with one host mentor (principal investigator) chosen from the host mentor list. The internship lasts two months and "
        "runs in one of three cohorts: 1 May to 30 June, 1 June to 31 July, or 1 July to 31 August. Some host mentors work outside Taipei, "
        "in which case the host arranges off-campus accommodation."),
    "eligibility": (
        "- Overseas students who are in the final year of an undergraduate degree, are master's students, or hold a B.S. or master's degree.\n"
        "- Not eligible: students in a Ph.D. programme, people who took part in the TIIP before, and current employees or research assistants at Academia Sinica.\n"
        "- You need a passport number before you apply.\n"
        "- Choose one host mentor from the mentor list when you apply."),
    "salary_text": ("Stipend of NTD 30,000 per month (before tax). Half of the cheapest economy round-trip airfare from your hometown to Taipei is "
                    "reimbursed (at most NTD 15,000 when interns in a batch travel from the same place). On-campus accommodation is arranged at an "
                    "affordable price. Foreign students who already live in Taiwan do not receive an airfare reimbursement."),
    "salary_verified": 1,
    "application_procedure": (
        "1. From 15 December 2026, open the application website and click Create Account. Create one account only: several accounts with different "
        "email addresses invalidate your application.\n"
        "2. Read the instructions for the online application, fill in the form and select one host mentor.\n"
        "3. Upload the required documents. Your two referees submit their letters through the website, not on paper.\n"
        "4. Submit before 15 January 2027, 23:59 Taiwan time (GMT+8). Only online applications are accepted, and the office cannot return mailed documents.\n"
        "5. Results are posted on the application website by the beginning of March 2027, and admitted interns are told by email."),
    "important_dates": (
        "- Application opens: 15 December 2026. This is also when the Create Account button appears on the application website.\n"
        "- Application deadline: 15 January 2027, 23:59 Taiwan time (GMT+8)\n"
        "- Results: posted by the beginning of March 2027\n"
        "- Internship (not the application): two months, in one of three cohorts, 1 May to 30 June, 1 June to 31 July or 1 July to 31 August\n"
        "- Good to know: an earlier version of this listing said the account button would appear on 1 January 2027. No current official page "
        "says that; the application website, the instructions PDF and the programme page all give 15 December 2026."),
    "organization_info": ("The Taiwan International Graduate Program (TIGP) is run at Academia Sinica, 128 Academia Road, Section 2, Nankang, "
                          "Taipei 115014, Taiwan. Questions about the internship go to tiip@gate.sinica.edu.tw."),
    "official_source_url": "https://tigp.sinica.edu.tw/pages/3127",
    "verification_notes": ("Programme page (tigp.sinica.edu.tw), application website (tigpsip.apps.sinica.edu.tw) and the two instruction PDFs "
                           "read on 8 Dec 2026."),
    "last_verified_at": VERIFIED,
}


def sentence(text):
    text = (text or "").strip()
    return text if not text or text[-1] in ".!?" else text + "."


def paragraph(overview, label):
    m = re.search(rf"(?:^|\n\n){label}: ([^\n]+)", overview or "")
    return m.group(1).strip() if m else ""


def job_rewrites(x):
    """Wording changes for a listing whose text follows the importer's template; {} when it does not."""
    out = {}
    org, city = x["organization"], x.get("city") or ""
    ov = x["overview"] or ""
    first, _, rest = ov.partition("\n\n")
    if re.fullmatch(r"[^\n]+ is recruiting for this (job|internship)( in [^\n]+)?\.", first) and rest:
        out["overview"] = rest
        role, duration = paragraph(ov, "The role"), paragraph(ov, "Duration")
        if role and len(role) <= 200:
            kind = {"faculty": "Faculty", "postdoc": "Postdoctoral", "research_software": "Research software",
                    "technical": "Technical", "administration": "Administrative", "other": "University"}.get(x.get("job_category"), "")
            place = ", ".join(p for p in (city, C.name(x["country_code"]) if x.get("country_code") else "") if p)
            lead = f"{kind} post in {place}." if kind and place and x.get("job_category") != "internship" else (f"Research internship in {place}." if place and x.get("job_category") == "internship" else "")
            summ = (lead + " " if lead else "") + sentence(role)
            if duration and len(summ) + len(duration) <= 235:
                summ += " " + sentence("Duration: " + duration)
            m = re.search(r"Apply by (\d{1,2} \w+ \d{4})\.\s*$", x["summary"])
            if m:
                summ += f" Apply by {m.group(1)}."
            out["summary"] = summ
    info = (x.get("organization_info") or "").strip()
    if re.fullmatch(r"[^\n]+ is based in [^\n]+\.", info) or info == org + ".":
        out["organization_info"] = ""
    return out


def main():
    data = json.loads(SEED.read_text(encoding="utf-8"))
    rows = []

    def set_field(x, field, new):
        old = x.get(field)
        if old == new or (not old and not new):
            return
        rows.append({"slug": x["slug"], "field": field, "old": old if not isinstance(old, list) else None, "new": new})
        x[field] = new

    for x in data:
        if x["slug"] == RELIC:
            for f, v in RELIC_NEW.items():
                if f == "funding_types":
                    rows.append({"slug": x["slug"], "field": f, "old": ",fully_funded,government,", "new": v})
                    x[f] = ["fully_funded", "tuition_waiver"]
                else:
                    set_field(x, f, v)
        elif x["slug"] == TIGP:
            for f, v in TIGP_NEW.items():
                set_field(x, f, v)
        elif x["kind"] == "job":
            for f, v in job_rewrites(x).items():
                set_field(x, f, v)
    # the old application_url of RELIC stays: the admissions page is where the call is run
    SEED.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(rows), "field corrections for", len({r["slug"] for r in rows}), "listings")


if __name__ == "__main__":
    main()
