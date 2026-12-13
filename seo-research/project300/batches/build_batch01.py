#!/usr/bin/env python3
"""Batch 01 of the 300-opportunity project. Every fact below was read on the official page named in official_source_url on 13 Dec 2026.
Run: python3 build_batch01.py  -> writes batch01.json"""
import json, pathlib

VERIFIED = "2026-12-13T00:00:00Z"
PUB_NOTE = "Added and checked on 13 December 2026. The official page does not show its own publication date."


def base(**kw):
    d = {"status": "published", "verification_status": "verified", "last_verified_at": VERIFIED,
         "published_date": "2026-12-13", "published_note": PUB_NOTE, "international_eligible": "yes"}
    d.update(kw)
    return d


items = []

# ---------------------------------------------------------------- 1. St Andrews
items.append(base(
    kind="scholarship", slug="st-andrews-st-leonards-masters-scholarship-international-2027",
    title="St Leonard's Masters Scholarship for International Students, University of St Andrews (2027 Entry)",
    organization="University of St Andrews", organization_type="university", country_code="GB", city="St Andrews, Scotland",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "merit", "need", "university"],
    language_req="unknown", field_of_study="One-year taught Master's programmes (MLitt, MSc, MRes, MPP) and the first year of some integrated research Master's programmes",
    min_qualification="Overseas fee status and an application to a full-time eligible Master's programme; first-class GPA is one of several ways to qualify, not the only one",
    duration="One year",
    funding_coverage="Depends on the award: Global Widening Participation (full tuition fees, a £18,000 stipend and a standard room reservation, accommodation fees not included); Leadership (75% tuition fee reduction plus an employability allowance of up to £2,000); Excellence (25% or 50% tuition fee reduction plus an employability allowance).",
    summary="One application can be considered for several St Andrews Master's awards for overseas-fee students. Awards range from a 25% fee reduction to full tuition plus a £18,000 stipend. Applications close on 3 February 2027.",
    overview=("The St Leonard's Masters Scholarship scheme is the University of St Andrews' main route to funding for new Master's students who pay overseas fees. You do not need to meet every criterion. The official page says you must meet at least one of them, and they cover academic results, leadership, non-academic achievement and financial need.\n\n"
              "A single application is used for several named awards, including the R&A Ransome, Valerie Graeme Smith and Worsfold Otago scholarships. If more awards are added to the scheme after you apply, you are considered for them automatically.\n\n"
              "You can apply as soon as you have submitted your course application. You do not have to wait for an offer of a place. Successful candidates are told in the week commencing 22 March 2027."),
    organization_info="The University of St Andrews is a university in Fife, Scotland, in the United Kingdom.",
    eligibility=("- You must hold Overseas fee status. The page says there are no restrictions based on country of citizenship.\n"
                 "- You must have applied for a full-time Master's programme that the scheme covers: one-year taught Masters (MLitt, MSc, MRes, MPP), one-year Masters research programmes (MSc (Res), MSt (Res)), or the first year of the iPhD, MPhil (taught) or MFA.\n"
                 "- It is not available for doctoral degrees, postgraduate certificates or diplomas, or online programmes.\n"
                 "- Your programme must start in September 2027, January 2028, or August 2027 for the Master of Public Policy only.\n"
                 "- You must meet at least one of the listed criteria: a case for financial need, earlier needs-based funding, coming from a socio-economically disadvantaged area, evidence of a first-class GPA, a record of academic excellence with leadership potential, or non-academic achievement such as music, theatre, sport or civic work."),
    required_documents=("- A submitted course application at St Andrews (you then get login details for the My Application portal within up to three working days)\n"
                        "- The scholarship application form in the portal\n"
                        "- One academic reference and one personal reference (a holding document with the referee's name can be uploaded if the reference will be sent directly to pgscholarships@st-andrews.ac.uk before the deadline)\n"
                        "- Household income details in pounds sterling with the exchange rate you used, only if you want to be considered for need-based awards. The page says no evidence of income is required for this scholarship."),
    application_procedure=("1. Apply for your chosen Master's programme at the University of St Andrews.\n"
                           "2. Wait for the My Application login details, which can take up to three working days.\n"
                           "3. Log in, go to Scholarships and Funding, and search the catalogue for St Leonard's Masters Scholarship (International).\n"
                           "4. Complete the form, including the financial funding tool if you want a need-based award, and upload or arrange your two references.\n"
                           "5. Submit before the closing date of 3 February 2027."),
    important_dates=("- Application period opened: 17 August 2026\n- Application closes: 3 February 2027 (the page gives no closing time)\n- Notification: week commencing 22 March 2027\n- Programme start: August 2027 (MPP only), September 2027 or January 2028"),
    language_details="Not specified by the official source on this scholarship page. English-language requirements are set by each programme's admission page, so check the course you apply to.",
    official_source_url="https://www.st-andrews.ac.uk/study/scholarships/scholarships-catalogue/postgraduate-scholarships/st-leonards-masters-scholarship-international/",
    application_url="https://www.st-andrews.ac.uk/study/scholarships/scholarships-catalogue/postgraduate-scholarships/st-leonards-masters-scholarship-international/",
    deadline_date="2027-02-03", deadline_note="The official page states the date but no closing time. Aim to submit a day or two early.",
    verification_notes="Dates, award values, eligibility, references and how-to-apply steps read on the official St Andrews scholarship page on 13 Dec 2026. English-language rules are not on that page.",
     recurring=1, next_cycle_note="The scheme runs every year. Check the official page for the next intake's dates.",
    meta_title="St Leonard's Masters Scholarship 2027 | St Andrews",
    meta_description="Awards from a 25% fee cut to full tuition plus a £18,000 stipend for overseas-fee Master's students at St Andrews. Apply by 3 Feb 2027.",
    applicant_notes=("- The scholarship is for overseas-fee students only. Check your fee status before you spend time on the form.\n"
                     "- Need-based awards depend on the household income you enter. If you leave it out, you are not eligible for need-based awards.\n"
                     "- Accommodation fees are not covered. Even the full award only reserves a standard room.\n"
                     "- Funding is for the first year only of research Master's routes such as the iPhD, MPhil (taught) and MFA."),
    faq=("Q: Can Pakistani students apply?\nA: The official page says there are no country restrictions, but you must hold Overseas fee status. Whether a Pakistani applicant has that status is decided by the university's fee-status rules, so check it with St Andrews.\n"
         "Q: Is the scholarship fully funded?\nA: Only the Global Widening Participation award is full tuition plus an £18,000 stipend. The Leadership award is a 75% tuition reduction and the Excellence award is a 25% or 50% reduction.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on the scholarship page. English-language requirements depend on the Master's programme you apply for.\n"
         "Q: Do I need an offer before I apply?\nA: No. You can apply once your course application is submitted and you have received your portal login.\n"
         "Q: Do I need work experience?\nA: Not specified by the official source. The listed criteria cover academic, leadership, non-academic and financial-need grounds.\n"
         "Q: Does it provide accommodation?\nA: It does not fund accommodation. A standard room can be reserved, but the fees are not included.")))

# ---------------------------------------------------------------- 2. DTU
items.append(base(
    kind="scholarship", slug="dtu-tuition-fee-waiver-non-eu-msc-autumn-2027",
    title="DTU Tuition Fee Waiver for Non-EU/EEA MSc Students (Autumn 2027)",
    organization="Technical University of Denmark (DTU)", organization_type="university", country_code="DK", city="Kongens Lyngby",
    education_levels=["masters", "ms"], funding_types=["tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="DTU MSc programmes (autumn intake)",
    min_qualification="Bachelor's degree with excellent academic performance, assessed on grades, the ranking of your bachelor's university, research, work and teaching experience",
    duration="Two years",
    funding_coverage="Covers the tuition fee for two years. The page does not mention a living allowance, accommodation or travel funding.",
    summary="A limited number of DTU tuition fee waivers go to non-EU/EEA applicants with excellent bachelor's results. Apply for the MSc by 15 January and include a separate personal statement for the waiver.",
    overview=("DTU awards a limited number of tuition fee waivers each year to new MSc students who come from outside the EU/EEA. A waiver covers the tuition fee for two years and is awarded for merit.\n\n"
              "The process has two stages. DTU first assesses your application for admission in the normal way. Only if you are admitted is your waiver statement read and scored separately. If you are awarded a waiver, it is formally granted once you accept your offer of admission.\n\n"
              "Waivers are offered for the autumn intake only. You cannot apply for one for the spring intake."),
    organization_info="DTU is Denmark's technical university, based in Kongens Lyngby near Copenhagen.",
    eligibility=("- You must be a non-EU/EEA applicant to a DTU MSc programme.\n"
                 "- Your application must be in by 15 January, even if you would otherwise be allowed a later deadline.\n"
                 "- You must submit a separate personal statement that clearly says you are applying for the tuition fee waiver. Without it, you are not considered.\n"
                 "- Selection looks at your grades (GPA or equivalent), the ranking of your bachelor's university, research experience or publications, relevant work experience, teaching experience, and awards from academic competitions or other activities."),
    required_documents=("- A complete DTU MSc application with the documents DTU lists for your programme\n"
                        "- A separate personal statement for the waiver. DTU says to focus on your bachelor-level academic achievements, not on why you chose DTU or the programme"),
    application_procedure=("1. Choose an MSc programme at DTU for the autumn intake.\n"
                           "2. Submit the admission application by 15 January.\n"
                           "3. Include the separate waiver personal statement, stating clearly that you apply for the tuition fee waiver.\n"
                           "4. DTU assesses admission first. If you are admitted, the waiver statement is assessed.\n"
                           "5. If you are awarded a waiver, it is granted formally when you accept your offer."),
    important_dates="- Application deadline for admission and waiver consideration: 15 January (autumn 2027 intake)\n- Waiver decisions follow the admission decision. The official page does not give a date.",
    language_details="Not specified by the official source on the waiver page. English-language requirements are part of DTU's MSc admission rules.",
    official_source_url="https://www.dtu.dk/english/education/graduate/application-and-admission/fees-and-funding/tuition-fee-waivers",
    application_url="https://www.dtu.dk/english/education/graduate/application-and-admission/how-to-submit",
    deadline_date="2027-01-15", deadline_note="DTU's official timeline gives 15 January as the yearly non-EU/EEA deadline for the autumn intake and does not print the year. The next occurrence is 15 January 2027.",
    verification_notes="Eligibility, coverage, selection criteria and process read on DTU's waiver page on 13 Dec 2026. DTU's deadlines page lists the same 15 January non-EU/EEA deadline for the autumn intake as a yearly schedule without printing a year; the next one is 15 January 2027.",
     recurring=1, next_cycle_note="Waivers are offered each autumn intake. Check the official page for the next 15 January deadline.",
    meta_title="DTU Tuition Fee Waiver for Non-EU MSc Students",
    meta_description="Two-year tuition fee waivers for non-EU/EEA MSc applicants at DTU, awarded on merit. Apply by 15 January with a separate personal statement.",
    applicant_notes=("- The waiver statement must be a separate document. An application without it is not considered for a waiver.\n"
                     "- Write about your bachelor-level achievements. DTU says motivation for choosing DTU is not what the statement is judged on.\n"
                     "- A waiver covers tuition only. Plan separately for living costs, which the page does not mention."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a non-EU/EEA applicant to a DTU MSc programme. The page's eligibility rule is based on being outside the EU/EEA, not on a named country.\n"
         "Q: Is it fully funded?\nA: No. It is a tuition fee waiver for two years. The page does not mention a living allowance, accommodation or travel funding.\n"
         "Q: What is the deadline?\nA: 15 January. The page does not print the year, so confirm it on DTU's page, which relates to the autumn 2027 intake.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on the waiver page. Check DTU's MSc admission requirements.\n"
         "Q: Can I apply for the spring intake?\nA: No. DTU only offers tuition fee waivers for the autumn intake.\n"
         "Q: Is work experience required?\nA: Not as a condition. Relevant work and teaching experience are listed among the selection criteria.")))

# ---------------------------------------------------------------- 3. Aarhus
items.append(base(
    kind="scholarship", slug="aarhus-university-danish-state-scholarships-non-eu-masters-2027",
    title="Aarhus University Danish State Scholarships for Non-EU/EEA Master's Students (2027)",
    organization="Aarhus University", organization_type="university", country_code="DK", city="Aarhus",
    education_levels=["masters", "ms"], funding_types=["tuition_waiver", "government", "merit"],
    language_req="unknown", field_of_study="Aarhus University Master's programmes; typical scholarships listed for Arts, Natural Sciences and Technical Sciences",
    min_qualification="Academically qualified applicant liable to pay tuition fees; priority goes to applicants with excellent academic qualifications",
    duration="Usually the duration of the Master's programme; the page says monthly grants are typically but not always paid for the whole programme",
    funding_coverage="Varies by faculty. Faculty of Arts: tuition fee waiver plus a monthly grant towards living expenses. Faculty of Natural Sciences: tuition fee waiver. Faculty of Technical Sciences: tuition fee waiver. The page gives no grant amount.",
    summary="Aarhus University considers every on-time non-EU/EEA Master's applicant for a Danish state scholarship, usually one or two per programme. Apply by 15 January for summer admission. No separate scholarship form is needed.",
    overview=("Aarhus University offers a limited number of Danish state scholarships to talented applicants from outside Europe. The university says it has no scholarship funds of its own, and relies on funding from the Danish state for these awards.\n\n"
              "You do not apply separately. When you apply for admission by the deadline, your application is automatically assessed for a scholarship alongside the academic assessment. Typically only one or two scholarships are offered on each Master's programme, and some faculties may focus on selected programmes or applicants from specific countries.\n\n"
              "A scholarship is tied to the Master's programme you were admitted to and cannot be moved to another programme at Aarhus."),
    organization_info="Aarhus University is a public research university in Aarhus, Denmark.",
    eligibility=("- You must be liable to pay tuition fees. EU/EEA/Swiss students cannot apply for these scholarships.\n"
                 "- You must apply for a Master's programme no later than 15 January for summer admission (15 September for winter admission).\n"
                 "- You must be academically qualified for the programme. Among qualified applicants, priority goes to those with excellent academic qualifications.\n"
                 "- The university gives no guarantee, because it has many qualified applicants."),
    required_documents="- The documents for your Aarhus Master's application. The page says not to upload any additional documentation for the scholarship.",
    application_procedure=("1. Apply for a Master's programme at Aarhus University by 15 January for summer admission.\n"
                           "2. Do not send extra scholarship documents. The application is assessed automatically.\n"
                           "3. If selected, the scholarship offer appears with your admission letter in the application system, with a very short deadline to accept.\n"
                           "4. If not selected, you receive a tuition fee notification instead. Awards can still be made during March, so do not decline an admission offer before the final deadline of 1 April."),
    important_dates=("- Application deadline for scholarship consideration: 15 January (summer admission) or 15 September (winter admission)\n- Awards continue through March; final acceptance deadline 1 April (summer admission) or 1 November (winter admission)"),
    language_details="Not specified by the official source on the scholarships page. Language requirements are part of each Master's programme's admission rules.",
    official_source_url="https://masters.au.dk/scholarships-and-grants",
    application_url="https://masters.au.dk/scholarships-and-grants",
    deadline_date="2027-01-15", deadline_note="The page gives 15 January as the yearly deadline for summer admission and does not print the year. The next occurrence is 15 January 2027.",
    verification_notes="Scholarship types, automatic assessment, eligibility, deadlines and the 1 April rule read on the official Aarhus page on 13 Dec 2026. The page gives the deadline as a yearly date without a year; the next 15 January is 15 January 2027.",
     recurring=1, next_cycle_note="The scholarship round repeats every admission cycle. Check the official page for the next deadline.",
    meta_title="Aarhus Danish State Scholarships, Non-EU Master's",
    meta_description="Aarhus University automatically considers on-time non-EU/EEA Master's applicants for Danish state scholarships. Deadline: 15 January.",
    applicant_notes=("- Do not wait for the scholarship result before the final deadline. The page warns that you should not decline an admission offer before 1 April (summer admission) if your decision depends on a waiver.\n"
                     "- A tuition waiver alone does not cover living costs. The page says a student residence permit needs proof that you can support yourself.\n"
                     "- Only one or two scholarships are typically offered per programme, so many qualified applicants will not receive one."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, as non-EU/EEA applicants who are liable to pay tuition fees. The page excludes only EU/EEA/Swiss students.\n"
         "Q: Is it fully funded?\nA: Not always. Natural Sciences and Technical Sciences list a tuition fee waiver. Arts lists a waiver plus a monthly living grant.\n"
         "Q: Is a separate scholarship application needed?\nA: No. Your admission application is assessed automatically. Do not upload extra documents.\n"
         "Q: What is the deadline?\nA: 15 January for summer admission and 15 September for winter admission. The page does not print the year.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on this page. Check the Master's programme's admission requirements.\n"
         "Q: Does it provide accommodation?\nA: Not specified by the official source.")))

# ---------------------------------------------------------------- 4. SDU
items.append(base(
    kind="scholarship", slug="sdu-full-tuition-waiver-scholarship-sonderborg-vejle-2027",
    title="SDU Full Tuition Fee Waiver for Non-EU Students in Sønderborg and Vejle (2027)",
    organization="University of Southern Denmark (SDU)", organization_type="university", country_code="DK", city="Sønderborg and Vejle",
    education_levels=["masters", "ms", "undergrad", "bs"], funding_types=["tuition_waiver", "university"],
    language_req="unknown", field_of_study="MSc programmes in Engineering Physics, Electrical Engineering, Mechanical Engineering, Mechatronics and Software Engineering (Sønderborg); MSc in Artificial Intelligence, Computer Science, Software Engineering and Interactive Technology Engineering (Vejle); selected bachelor programmes in Vejle",
    min_qualification="Non-EU/EEA citizen enrolling in one of the listed programmes",
    duration="Standard programme length: two years for MSc, three years for BSc",
    funding_coverage="A full tuition fee waiver for the standard duration of the programme. It covers 30 ECTS per semester; extra credits above that are not covered. The page lists no living allowance.",
    summary="SDU waives the whole tuition fee for non-EU/EEA students on selected engineering and computing programmes in Sønderborg and Vejle. Apply for admission by 1 February; no separate form is needed.",
    overview=("SDU offers a limited number of scholarships to highly qualified non-EU/EEA citizens. They can only be awarded for specific programmes at the Sønderborg and Vejle campuses, and the official list for admissions up to and including 2027 is made up of engineering, computing and technology programmes.\n\n"
              "The scholarship is a full tuition fee waiver for the standard duration of the programme, two years for a Master's and three years for a bachelor's. The waiver covers 30 ECTS per semester, so any credits you take above that are not covered.\n\n"
              "For the Master's route, the selection includes an interview. The page says interviews normally take place between 19 and 27 February, with invitations sent at short notice after 15 February."),
    organization_info="The University of Southern Denmark is a public university with campuses in several Danish cities, including Sønderborg and Vejle.",
    eligibility=("- You must be a non-EU/EEA citizen.\n"
                 "- You must enrol in one of the listed programmes on the Sønderborg or Vejle campus.\n"
                 "- Students who are eligible for support under the Danish State Educational Grant and Loan Scheme (SU) are not eligible.\n"
                 "- Your application for admission must be submitted no later than 1 February, even if you already have a Danish residence permit."),
    required_documents="- The documents required for admission to your programme. No separate scholarship application is needed. Check the official page for the interview step.",
    application_procedure=("1. Pick an eligible programme in Sønderborg or Vejle.\n"
                           "2. Apply for admission by 1 February. You do not submit a separate scholarship application.\n"
                           "3. If you apply to several eligible programmes, you are invited to only one interview.\n"
                           "4. Watch your email after 15 February for the interview invitation. The interview is a few technical questions on the entry requirements and needs no specific preparation."),
    important_dates="- Application deadline: 1 February\n- Interview invitations: after 15 February\n- Interviews: normally 19 to 27 February",
    language_details="Not specified by the official source on the scholarship page. English-language requirements are part of each programme's admission rules.",
    official_source_url="https://www.sdu.dk/en/uddannelse/fees_and_funding/scholarships",
    application_url="https://www.sdu.dk/en/uddannelse/fees_and_funding/scholarships",
    deadline_date="2027-02-01", deadline_note="The page says 1 February for admissions up to and including 2027 and does not print the year next to the date. The next 1 February is 1 February 2027.",
    verification_notes="Programme list, waiver coverage, SU exclusion, deadline and interview dates read on SDU's scholarship page on 13 Dec 2026. The year next to the 1 February deadline is not printed; the page lists the programmes for admissions up to and including 2027.",
     recurring=1, next_cycle_note="Check the official page for later admission rounds and the programme list.",
    meta_title="SDU Full Tuition Waiver for Non-EU Students",
    meta_description="Full tuition fee waiver for non-EU/EEA students on selected SDU engineering and computing programmes in Sønderborg and Vejle. Deadline: 1 February.",
    applicant_notes=("- Only the programmes on the page's list qualify. Applying to another SDU programme does not give you the waiver.\n"
                     "- The waiver covers tuition only, up to 30 ECTS per semester.\n"
                     "- If you are eligible for Danish SU support, you cannot receive this scholarship."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a non-EU/EEA citizen enrolling in a listed programme. The rule is based on being outside the EU/EEA.\n"
         "Q: Is it fully funded?\nA: It is a full tuition waiver. A living allowance is not mentioned on the page.\n"
         "Q: Do I need to fill in a scholarship form?\nA: No. You apply for admission, and the interview is part of the selection.\n"
         "Q: What is the deadline?\nA: 1 February for admission. The page does not print the year.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on this page.\n"
         "Q: Is work experience required?\nA: Not specified by the official source.")))

# ---------------------------------------------------------------- 5. Alberta
items.append(base(
    kind="scholarship", slug="university-of-alberta-international-entrance-scholarships-2027",
    title="University of Alberta International Entrance Scholarships for Undergraduates (Fall 2027)",
    organization="University of Alberta", organization_type="university", country_code="CA", city="Edmonton, Alberta",
    education_levels=["undergrad", "bs"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Undergraduate degree programmes",
    min_qualification="High school completion with a superior admission average; some awards also look at leadership or financial need",
    duration="Selected awards are paid over four years",
    funding_coverage="Automatic awards: up to CAN $10,000 for top students by admission average, and up to CAN $5,000 for top students from certain regions. Application-based awards listed on the page: up to CAN $120,000 over four years, up to CAN $100,000 over four years (Chinese or Hong Kong citizens with self-declared financial need), up to CAN $56,000 over four years (Augustana Faculty), and up to CAN $15,000 for well-rounded applicants.",
    summary="International undergraduates on a student visa are assessed automatically for awards of up to CAN $10,000 and can apply for larger awards worth up to CAN $120,000 over four years. The application-based deadline is January 10.",
    overview=("The University of Alberta evaluates new undergraduates for some entrance scholarships automatically when they apply for admission. For those awards the admission average at the time of your offer is what counts, and you do not fill in anything extra.\n\n"
              "A second group is application-based. You must apply to an undergraduate degree programme first, then complete a single scholarship application. The page says that, based on your background, experiences, academics and interests, you are assessed for a match to several awards.\n\n"
              "The largest award listed goes to 25 students each year who combine a superior admission average with demonstrated leadership, with up to CAN $120,000 payable over four years."),
    organization_info="The University of Alberta is a public research university in Edmonton, Alberta, Canada.",
    eligibility=("- You must be entering a first year of an undergraduate degree on a student visa permit for the international awards named on the page.\n"
                 "- You must apply to an undergraduate degree programme before you can apply for application-based scholarships.\n"
                 "- Automatic awards are based on your high school admission average at the time of your offer.\n"
                 "- Some awards are restricted: for example, the CAN $100,000 award is for Chinese or Hong Kong citizens with self-declared financial need, and the CAN $56,000 award is for Augustana Faculty students."),
    required_documents="Not specified by the official source on this overview page. Use the scholarship application form linked from the page.",
    application_procedure=("1. Apply to an undergraduate degree programme at the University of Alberta.\n"
                           "2. Complete the single scholarship application form before the January 10 deadline for application-based awards.\n"
                           "3. Automatic awards need no extra step. You are evaluated when you apply for admission."),
    important_dates="- Deadline for application-based scholarships: January 10 (the page does not print the year; treated here as January 2027 for Fall 2027 entry)",
    language_details="Not specified by the official source on this page.",
    official_source_url="https://www.ualberta.ca/en/admissions/tuition-and-scholarships/international-entrance-scholarships/index.html",
    application_url="https://www.ualberta.ca/en/admissions/tuition-and-scholarships/international-entrance-scholarships/index.html",
    deadline_date="2027-01-10", deadline_note="The page says January 10 without a year, so confirm the date on the University of Alberta page before you apply.",
    verification_notes="Award values, automatic versus application-based awards and the January 10 deadline read on the official University of Alberta page on 13 Dec 2026. The page does not print a year next to January 10, and it does not list documents or language rules, so those are marked as not specified.",
     recurring=1, next_cycle_note="Awards are offered each year. Check the official page for the next January 10 deadline.",
    meta_title="University of Alberta International Entrance Scholarships",
    meta_description="International undergraduates are assessed automatically for awards up to CAN $10,000 and can apply for larger ones. Deadline: 10 January.",
    applicant_notes=("- The application form is only open to you after you apply to a degree programme.\n"
                     "- Some awards have nationality or faculty conditions. Read each award's description before you rely on it.\n"
                     "- The January 10 deadline falls soon after the winter holidays, so prepare your form early."),
    faq=("Q: Can Pakistani students apply?\nA: The page names the international awards for students on a student visa permit. Only some awards name a nationality (Chinese or Hong Kong citizens). For the rest, the page does not list Pakistan or exclude it.\n"
         "Q: Is it fully funded?\nA: The largest listed award is up to CAN $120,000 over four years. Others are smaller, and none is described as fully funded.\n"
         "Q: What is the deadline?\nA: January 10 for application-based scholarships. The year is not printed on the page.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on this page.\n"
         "Q: Do I need a separate application?\nA: Only for the application-based awards. Automatic awards use your admission average.\n"
         "Q: Does it provide accommodation?\nA: Not specified by the official source.")))

# ---------------------------------------------------------------- 6. Finnish Scientific Diving Academy internship
items.append(base(
    kind="job", slug="finnish-scientific-diving-academy-onni-talas-internships-2027",
    title="Onni Talas Internships at the Finnish Scientific Diving Academy, Tvärminne (2027)",
    organization="Tvärminne Zoological Station, University of Helsinki (Finnish Scientific Diving Academy)", organization_type="university", country_code="FI", city="Hanko (Tvärminne)",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="Tax-free scholarship of EUR 1,600 per month. The foundation also pays for accommodation and food at the station.", salary_verified=1,
    summary="Two three-month Onni Talas internships assist diving operations and scientific diving courses in Finland. The scholarship is EUR 1,600 a month plus accommodation and food. Apply by 13 January 2027.",
    overview=("In 2027 the Finnish Scientific Diving Academy offers two Onni Talas internships. Interns assist with diving operations: surface support, diving for projects, handling boats, and helping to run the Foundations of Scientific Diving, Occupational Scientific Diver and other programmes.\n\n"
              "Extra dive training courses that develop career direction, such as Divemaster, are part of the internship. Programmes run on weekends and into evenings, and those days count towards the three months of work time.\n\n"
              "The two internship periods are 26 April to 25 June 2027 and 9 August to 8 October 2027."),
    eligibility=("- A student at any level enrolled at a Finnish university.\n"
                 "- A qualified scientific diver (European Scientific Diver or equivalent level).\n"
                 "- Experience as a diver in Baltic Sea conditions, with 70 or more dives.\n"
                 "- Experience in small boat handling."),
    required_documents=("- A one-page letter of interest in English describing your interest, goals and diving skills\n"
                        "- A CV listing courses attended and diving qualifications, with the name and contact details of one referee\n"
                        "- A letter of reference\n"
                        "- Evidence of enrolment"),
    application_procedure=("1. Check that you are enrolled at a Finnish university and meet the diving requirements.\n"
                           "2. Put your letter of interest, CV, reference letter and proof of enrolment in one PDF named intern_2027_ followed by your last name.\n"
                           "3. Send the PDF to the address given on the official page before 13 January 2027."),
    organization_info="Tvärminne Zoological Station is a research station of the University of Helsinki on the Finnish coast.",
    important_dates="- Application deadline: 13 January 2027\n- Internship periods: 26 April to 25 June 2027 and 9 August to 8 October 2027\n- Good to know: Only students enrolled at a Finnish university can apply, and the role needs 70 or more logged dives.",
    official_source_url="https://www.helsinki.fi/en/research-stations/tvarminne-zoological-station/finnish-scientific-diving-academy/internships-finnish-scientific-diving-academy-2027",
    application_url="https://www.helsinki.fi/en/research-stations/tvarminne-zoological-station/finnish-scientific-diving-academy/internships-finnish-scientific-diving-academy-2027",
    deadline_date="2027-01-13", deadline_note="The page gives the date without a closing time.",
    language_details="The letter of interest must be written in English. Not specified by the official source beyond that.",
    verification_notes="Programme, pay, requirements, documents and deadline read on the official University of Helsinki page on 13 Dec 2026. Work authorization rules are not stated.",
     international_eligible="unknown",
    meta_title="Onni Talas Diving Internships 2027 | Tvärminne, Finland",
    meta_description="Two 3-month internships at the Finnish Scientific Diving Academy: EUR 1,600 a month plus lodging, for diver-qualified students. Apply by 13 Jan 2027.",
    applicant_notes=("- This is a niche role. You need a scientific diving qualification and at least 70 dives, and you must already be a student at a Finnish university.\n"
                     "- Weekend and evening programme days count towards the three months of work."),
    faq=("Q: Can Pakistani students apply?\nA: The page does not mention nationality. The requirement is enrolment at a Finnish university, so an international student who is enrolled there and holds the diving qualifications can apply.\n"
         "Q: Is it paid?\nA: It is a tax-free scholarship of EUR 1,600 per month, with accommodation and food paid by the foundation.\n"
         "Q: What is the deadline?\nA: 13 January 2027.\n"
         "Q: Is IELTS required?\nA: No test is mentioned. The letter of interest must be in English.\n"
         "Q: Is work experience required?\nA: You need diving experience: 70 or more dives, Baltic Sea experience and small boat handling.\n"
         "Q: Does it provide accommodation?\nA: Yes, accommodation and food at the station are paid by the foundation.")))

# ---------------------------------------------------------------- 7. TU Delft System Administrator and Lab Manager
items.append(base(
    kind="job", slug="tu-delft-system-administrator-and-lab-manager-eemcs-2027",
    title="System Administrator and Lab Manager, TU Delft (Faculty of EEMCS)",
    organization="Delft University of Technology (TU Delft), Faculty of Electrical Engineering, Mathematics and Computer Science", organization_type="university", country_code="NL", city="Delft",
    job_category="technical", qualification="other", experience_level="unknown", employment_types=["contract", "full_time"],
    salary_text="EUR 3,706 to EUR 5,760 gross per month for a full-time contract (38 hours), Scale 10 of the CAO for Dutch Universities, plus 8% holiday allowance and an 8.3% end-of-year bonus.", salary_verified=1,
    summary="TU Delft's Research Engineering and Infrastructure Team seeks a system administrator and lab manager for AI and computer science research labs. One-year contract with a prospect of permanent, 36 to 40 hours a week. Apply by 15 January 2027.",
    overview=("The role sits in the Research Engineering and Infrastructure Team (REIT) of the Faculty of Electrical Engineering, Mathematics and Computer Science, working closely with the Intelligent Systems department.\n\n"
              "As lab manager you support facilities such as the InsyghtLab: managing hardware and software, supporting audio-visual, robotics and sensing equipment, keeping to health, safety, privacy and data-handling rules, and advising researchers on hardware purchases. As system administrator you deploy and manage Linux and Windows servers, cloud virtual machines and specialised systems, maintain access and security, and give rapid support during demonstrations, teaching and exams.\n\n"
              "You also act as the local technical contact between researchers and central ICT services, keeping documentation and inventories of hardware and software."),
    eligibility=("- Hands-on Linux system administration experience in complex technical environments.\n"
                 "- A relevant HBO or MSc degree, or sufficient relevant professional experience, which can be supported by practical certifications.\n"
                 "- Strong organisational and coordination skills, and the ability to troubleshoot under time pressure.\n"
                 "- Experience with data management, or willingness to learn it.\n"
                 "- You already speak Dutch or are willing to learn it.\n"
                 "- Nice to have: networking and security knowledge, Ansible or pyinfra, scripting, database and backup experience, and specialised research equipment experience."),
    required_documents="- CV\n- Motivational letter of one to two pages (can be addressed to dr. Thomas Abeel)",
    application_procedure=("1. Apply no later than 15 January 2027 through the Apply button on the TU Delft vacancy page.\n"
                           "2. Upload your CV and a one-to-two page motivational letter.\n"
                           "3. TU Delft accepts applications only through that button. Applications sent by email or other channels, including unsolicited ones, are not handled.\n"
                           "4. TU Delft runs a knowledge-security risk assessment during recruitment, based on information that candidates provide."),
    organization_info="TU Delft is a public technical university in Delft, the Netherlands.",
    important_dates="- Application deadline: 15 January 2027\n- Contract: 1 year, temporary with prospect of permanent; 36 to 40 hours per week",
    official_source_url="https://careers.tudelft.nl/job/Delft-System-Administrator-and-Lab-Manager-2628-CD/1378096857/",
    application_url="https://careers.tudelft.nl/job/Delft-System-Administrator-and-Lab-Manager-2628-CD/1378096857/",
    deadline_date="2027-01-15", deadline_note="The page gives the date without a closing time.",
    language_details="The vacancy asks you to speak Dutch already or to be willing to learn it. The page does not state an English test requirement.",
    verification_notes="Duties, requirements, salary, contract and application steps read on the official TU Delft vacancy page on 13 Dec 2026. Visa and work authorization rules are not stated on the page.",
     international_eligible="unknown", experience_level_note="",
    meta_title="System Administrator and Lab Manager | TU Delft EEMCS",
    meta_description="TU Delft vacancy: system administrator and lab manager for AI and computer science research labs. EUR 3,706 to 5,760 a month. Apply by 15 Jan 2027.",
    applicant_notes=("- Work authorization or visa support is not described on the vacancy page. Ask the contact named on the page before you assume sponsorship.\n"
                     "- The contract is for one year with a prospect of becoming permanent, not a permanent post from day one."),
    faq=("Q: Can Pakistani applicants apply?\nA: The vacancy does not restrict nationality, but it does not say whether visa sponsorship is offered. Not specified by the official source.\n"
         "Q: What is the salary?\nA: EUR 3,706 to EUR 5,760 gross per month for a full-time contract, based on Scale 10 of the CAO for Dutch Universities.\n"
         "Q: What is the deadline?\nA: 15 January 2027.\n"
         "Q: Do I need Dutch?\nA: The page says you already speak Dutch or are willing to learn it.\n"
         "Q: What degree is needed?\nA: A relevant HBO or MSc degree, or enough relevant professional experience.\n"
         "Q: How do I apply?\nA: Only through the Apply button on the vacancy page, with a CV and a motivational letter.")))

# ---------------------------------------------------------------- 8. UCD Global Excellence
items.append(base(
    kind="scholarship", slug="ucd-global-excellence-scholarships-2027-28",
    title="UCD Global Excellence Scholarships 2027/28 for International Students",
    organization="University College Dublin (UCD)", organization_type="university", country_code="IE", city="Dublin",
    education_levels=["undergrad", "bs", "masters", "ms"], funding_types=["tuition_waiver", "partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Eligible UCD undergraduate and graduate taught programmes (a programme list is published by UCD; some programmes are excluded)",
    min_qualification="An offer, or conditional offer, for an eligible UCD course and non-EU tuition fee status; selection is for outstanding international students",
    duration="Not specified by the official source. The page says scholarships are not automatically renewed each year.",
    funding_coverage="100% and 50% tuition fee scholarships. The page lists no living allowance, accommodation or travel funding.",
    summary="UCD offers a limited number of 100% and 50% tuition fee scholarships to outstanding non-EU students on undergraduate and taught postgraduate courses. For applicants from Pakistan the deadline is 28 February 2027.",
    overview=("The UCD Global Excellence Scholarships help international students who pay non-EU fees and start a UCD course in September 2027. The awards cover 100% or 50% of tuition. They are for undergraduate and graduate taught programmes only, and some programmes are excluded, so the first job is to check the official eligible-programmes document.\n\n"
              "Deadlines depend on your region. Undergraduate applicants from North America close on 1 February 2027. Undergraduate and graduate taught applicants from the Middle East, Africa and Pakistan, and graduate taught applicants from South Asia, close on 28 February 2027. Everyone else closes on 31 March 2027.\n\n"
              "UCD expects a surge of applications near each deadline and warns that programme applications may take time to process, so it asks you to apply to your programme as early as possible."),
    organization_info="University College Dublin is a university in Dublin, Ireland. The scholarship page calls it the most popular university for international students in Ireland.",
    eligibility=("- You must be classed as non-EU for tuition fee purposes. The scholarship is only open to incoming students on non-EU fees.\n"
                 "- You must first have received an offer, or a conditional offer, to study on an eligible UCD course.\n"
                 "- The award is for undergraduate and graduate taught programmes only, and a list of excluded programmes applies. Check UCD's Eligible Programmes 2027 document.\n"
                 "- The page describes the awards as being for outstanding international students. It does not state a minimum grade or GPA.\n"
                 "- Scholarships are not automatically renewed. Continuing students are reviewed after the academic year under the terms of the original award."),
    required_documents="Not specified by the official source on the overview page. UCD publishes separate Application Instructions 2027 and Terms & Conditions 2027 documents.",
    application_procedure=("1. Apply for your UCD programme as early as possible.\n"
                           "2. Once you hold an offer or conditional offer on an eligible course, follow UCD's Application Instructions 2027 to apply for the scholarship.\n"
                           "3. Submit by the deadline for your region. If you are from Pakistan (or the Middle East or Africa, or a South Asia graduate taught applicant), that is 28 February 2027.\n"
                           "4. Results are shared about seven weeks after each regional deadline through SISWeb."),
    important_dates=("- North America undergraduate: 1 February 2027\n- Middle East, Africa and Pakistan (undergraduate and graduate taught) and South Asia graduate taught: 28 February 2027\n"
                     "- All other regions: 31 March 2027\n- If you are in the 28 February group and do not yet have an offer, submit your programme application by 5 February 2027 so there is time to receive an offer and apply\n"
                     "- Results: about seven weeks after your regional deadline, through SISWeb"),
    language_details="Not specified by the official source on the scholarship page. English-language requirements are set by each UCD programme.",
    official_source_url="https://www.ucd.ie/global/study-at-ucd/scholarshipsfinances/scholarships/globalexcellencescholarships/",
    application_url="https://www.ucd.ie/global/study-at-ucd/scholarshipsfinances/scholarships/globalexcellencescholarships/",
    deadline_date="2027-02-28", deadline_note="This is the date for applicants from Pakistan, the Middle East and Africa, and for South Asia graduate taught applicants. Other regions close on 1 February or 31 March 2027.",
    verification_notes="Funding, regional deadlines, eligibility, offer requirement and results timing read on the official UCD page on 13 Dec 2026. The programme list, application instructions and terms are in separate UCD documents that were not read.",
    recurring=1, next_cycle_note="UCD runs the scholarships every year. Check the official page for the next round.",
    meta_title="UCD Global Excellence Scholarships 2027/28 | Ireland",
    meta_description="100% and 50% tuition fee scholarships for non-EU undergraduate and taught master's students at UCD. Deadline for Pakistan: 28 February 2027.",
    applicant_notes=("- You need an offer or conditional offer first. If you are in the 28 February group and have no offer, the programme application is due by 5 February 2027.\n"
                     "- Check the eligible-programmes list before you apply, because some programmes are excluded.\n"
                     "- The awards cover tuition only as far as the page states, so plan for living costs separately."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. The official page names Pakistan in the 28 February 2027 deadline group, for both undergraduate and graduate taught applicants, provided you are classed as non-EU for fee purposes.\n"
         "Q: Is it fully funded?\nA: Not as described. The scholarships are 100% or 50% tuition fee awards. No living allowance is listed.\n"
         "Q: What is the deadline?\nA: 28 February 2027 for applicants from Pakistan. Without an offer, submit your programme application by 5 February 2027.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on the scholarship page. Each programme sets its own English-language rules.\n"
         "Q: Do I need an offer before I apply?\nA: Yes. You must hold an offer or a conditional offer to an eligible UCD course.\n"
         "Q: Is it for PhD students?\nA: No. The page says it is for undergraduate and graduate taught programmes only.")))

# ---------------------------------------------------------------- 9. Antwerp Master Mind
items.append(base(
    kind="scholarship", slug="university-of-antwerp-master-mind-scholarship-2027-28",
    title="Master Mind Scholarship at the University of Antwerp (2027-28)",
    organization="University of Antwerp (with the Flemish Ministry of Education)", organization_type="university", country_code="BE", city="Antwerp",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "government", "merit"],
    language_req="unknown", field_of_study="Selected University of Antwerp Master's programmes, including Computer Science, Biomedical Sciences, Business Economics, Epidemiology, LL.M. and Electronics and ICT Engineering Technology",
    min_qualification="A high standard of academic performance or potential; a first Master's study with a previous degree from an institution outside Flanders",
    duration="One academic year for a 60 ECTS Master's, two for a 120 ECTS Master's",
    funding_coverage="A one-time grant of EUR 5,375. Non-EEA students also pay only the standard EEA tuition fee (EUR 1,181.40 for 60 credits in 2026-27, subject to annual revision) instead of the higher non-EEA rate. Five scholarships are available each year at the University of Antwerp.",
    summary="A EUR 5,375 grant plus EEA-level tuition fees for outstanding Master's students at the University of Antwerp. Apply with your Master's application by 1 February 2027. The Flemish scheme is under review.",
    overview=("The Flemish Ministry of Education awards Master Mind scholarships to outstanding students for Master's programmes in Flanders and Brussels. At the University of Antwerp, five scholarships are available each year, and each qualifying Master's programme shortlists one or two candidates for the central selection board.\n\n"
              "The page warns that the scheme is under major review and that new conditions were expected in December 2026, so the information is meant for planning and remains subject to confirmation.\n\n"
              "There is no separate scholarship form. You apply for the Master's programme, tick a box in the application and explain why you should be selected in your motivation letter."),
    organization_info="The University of Antwerp is a university in Flanders, Belgium. The Master Mind scholarship is funded by the Flemish Ministry of Education.",
    eligibility=("- You must apply to study one of the qualifying Master's programmes at the University of Antwerp for 2027-2028.\n"
                 "- You should have a high standard of academic performance and/or potential. The university also considers motivation, attitude and maturity, and relevant work experience.\n"
                 "- All nationalities can apply, except for Russian citizens, as stated on the page.\n"
                 "- Your previous degree must come from a higher education institution outside Flanders.\n"
                 "- The scholarship is for a first Master's study. You should not already hold a Master's degree in the same field.\n"
                 "- You must be accepted by the University of Antwerp to receive the scholarship, and you must meet the academic and language requirements of the programme.\n"
                 "- You cannot combine it with another Flemish Government scholarship or an Erasmus Mundus scholarship."),
    required_documents=("- A complete Master's application with all programme documents uploaded before 1 February\n"
                        "- A motivation letter that clearly says why you apply for Master Mind and why you should be selected. Applications without that motivation are not considered\n"
                        "- Recommendation letters are not required\n"
                        "- If shortlisted: hard-copy documents must reach the Registrar's Office before 31 May"),
    application_procedure=("1. Complete your application and upload all documents for the Master's programme before 1 February.\n"
                           "2. Tick the checkbox to apply for the Master Mind scholarship.\n"
                           "3. Explain your Master Mind motivation in the required motivation letter.\n"
                           "4. If shortlisted, you are contacted in early April for an additional screening task, and hard-copy documents are due by 31 May.\n"
                           "5. Final results are communicated in May."),
    important_dates="- Application deadline: 1 February 2027\n- Shortlisted candidates contacted: early April\n- Hard-copy documents if shortlisted: before 31 May\n- Final results: May",
    language_details="Not specified for the scholarship itself. The page says the academic and language requirements of the specific Master's programme must be met.",
    official_source_url="https://www.uantwerpen.be/en/study/scholarships/scholarships-with-uantwerp-participation/master-mind/",
    application_url="https://www.uantwerpen.be/en/study/scholarships/scholarships-with-uantwerp-participation/master-mind/",
    deadline_date="2027-02-01", deadline_note="The page says the scheme is under review and new conditions were expected in December 2026. Re-check the page before you apply.",
    verification_notes="Grant, fee rule, eligibility, programme list, deadline and process read on the official University of Antwerp page on 13 Dec 2026. The page itself says conditions remain subject to confirmation after the Flemish review.",
    recurring=1, next_cycle_note="The scheme is offered yearly. Check the official page for the next round.",
    meta_title="Master Mind Scholarship 2027-28 | University of Antwerp",
    meta_description="A EUR 5,375 grant plus EEA-level tuition for non-EEA Master's students at the University of Antwerp. Deadline 1 February 2027; scheme under review.",
    applicant_notes=("- The Flemish scheme is under review. Conditions on the page may change, so read the current page again before you submit.\n"
                     "- Your Master's application, not a separate form, is what carries the scholarship request.\n"
                     "- Only five scholarships are available at the University of Antwerp each year."),
    faq=("Q: Can Pakistani students apply?\nA: The page says all nationalities can apply except Russian citizens. Your previous degree must be from an institution outside Flanders.\n"
         "Q: Is it fully funded?\nA: No. It is a one-time grant of EUR 5,375 and EEA-level tuition for non-EEA students.\n"
         "Q: What is the deadline?\nA: 1 February 2027 for the complete Master's application.\n"
         "Q: Is IELTS required?\nA: Not specified for the scholarship. You must meet the language requirements of the Master's programme.\n"
         "Q: Do I need recommendation letters?\nA: No. The page says recommendation letters are not required, but the motivation letter must address Master Mind.\n"
         "Q: Is work experience required?\nA: Not required. Relevant work experience is one of the factors the university considers.")))

# ---------------------------------------------------------------- 10. WTO internship programme
items.append(base(
    kind="job", slug="wto-internship-programme-geneva-rolling",
    title="WTO Internship Programme for Postgraduate Students, Geneva",
    organization="World Trade Organization (WTO) Secretariat", organization_type="other", country_code="CH", city="Geneva",
    job_category="internship", qualification="masters", experience_level="student", employment_types=["internship"], fresh_graduate=1,
    salary_text="A daily allowance of CHF 60, including weekends and official holidays in the selected period. The WTO does not pay travel to and from Geneva, and interns arrange their own mandatory Swiss health insurance.", salary_verified=1,
    summary="Postgraduate students and recent graduates from WTO member countries can intern at the WTO in Geneva for up to six months. The allowance is CHF 60 a day. Intake is ongoing, with no fixed deadline.",
    overview=("The WTO Secretariat runs several internship programmes for postgraduate students. The general WTO Internship Programme is open to postgraduate students and recent graduates with a master's or PhD from WTO member and observer countries.\n\n"
              "Assignments are meant to build an understanding of the WTO and trade policy. Many interns work in trade law, trade policy, administration (procurement, finance, human resources), information and external relations, and information management. The division an intern joins decides the exact work, and there are also opportunities in finance, language services, IT and communications.\n\n"
              "Internships last up to a maximum of six months. Selections are based on merit, taking account of eligibility criteria, academic qualifications and expertise."),
    organization_info="The World Trade Organization is an international organisation headquartered in Geneva, Switzerland.",
    eligibility=("- You must be a national of a WTO member state, or of a country or customs territory engaged in accession negotiations.\n"
                 "- You must have completed undergraduate studies in a relevant discipline.\n"
                 "- You must also meet one of these: be enrolled in a master's degree with at least one year completed; have completed a master's and be enrolled in a higher-level postgraduate programme, including doctoral studies; or have completed a master's degree or PhD within the past two years at the time of selection.\n"
                 "- You must be at least 21 years old at the time of the internship."),
    required_documents="Not specified by the official source on the programme page. The online system gives the instructions for the application.",
    application_procedure=("1. Create an application on the WTO external jobs platform.\n"
                           "2. Follow the instructions in the online system. Only candidates selected for interview are contacted.\n"
                           "3. Suitable candidates are kept on a roster for one year, and interns are chosen from that roster.\n"
                           "4. Watch the WTO e-recruitment site for specific internship notices that need particular skills."),
    important_dates="- Intake: ongoing, with no specific recruitment period\n- Roster: suitable applications are kept for one year\n- Duration: up to six months",
    official_source_url="https://www.wto.org/english/thewto_e/vacan_e/iypp_e.htm",
    application_url="https://wto.wd103.myworkdayjobs.com/External",
    rolling=1, deadline_note="Rolling intake with no specific recruitment period. Specific vacancy notices with their own deadlines may appear on the WTO e-recruitment site.",
    language_details="Not specified by the official source on the programme page.",
    verification_notes="Programme scope, eligibility, allowance, duration and how-to-apply read on the official WTO careers page on 13 Dec 2026. The page does not list required documents or language rules.",
    international_eligible="yes",
    meta_title="WTO Internship Programme 2027 | Geneva, Switzerland",
    meta_description="Internships of up to six months at the WTO in Geneva for master's and PhD students from member countries. CHF 60 a day; applications are rolling.",
    applicant_notes=("- Eligibility is by nationality of a WTO member state or accession-negotiating territory. The page does not list the countries, so confirm yours against the WTO member list.\n"
                     "- The allowance is small and travel to Geneva is not paid. Budget for living and insurance costs yourself.\n"
                     "- Because intake is rolling, there is no deadline to wait for, but applications are read from a roster that is kept for one year."),
    faq=("Q: Can Pakistani students apply?\nA: The page says nationals of WTO member states and of countries or territories in accession negotiations are eligible. It does not name individual countries, so check that your country is a WTO member.\n"
         "Q: Is it paid?\nA: Interns receive a daily allowance of CHF 60. Travel to Geneva is not paid, and health insurance is arranged by the intern.\n"
         "Q: What is the deadline?\nA: There is none. Intake is ongoing, though specific notices may carry their own dates.\n"
         "Q: How long does it last?\nA: Up to a maximum of six months.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on this page.\n"
         "Q: Does it provide accommodation?\nA: Not specified by the official source. The allowance is a daily payment, and interns organise their own insurance.")))

for it in items:
    it.pop("experience_level_note", None)

out = pathlib.Path(__file__).with_name("batch01.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
