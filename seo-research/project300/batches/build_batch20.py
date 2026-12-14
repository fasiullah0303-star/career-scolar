#!/usr/bin/env python3
"""Batch 20: Erasmus Mundus Joint Master scholarships (2027 intake), read on official pages on 13 Dec 2026.
Run: python3 build_batch20.py -> writes batch20.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, schol, intern, VISA

items = []

EM_FUND = ["fully_funded", "government", "merit"]

# ---- EMJMD_MARKER: more Erasmus Mundus items are appended below this line ----
# ================================================================ MULTIPHASE (Saint-Etienne, Turin, Munich)
items.append(schol(
    slug="multiphase-erasmus-mundus-joint-master-multiphase-systems-emjm-scholarship-2027",
    url="https://multiphase-master.eu/scholarships/scholarships-article", app_url="https://multiphase-master.eu/apply-multiphase/important-dates",
    title="MULTIPHASE Erasmus Mundus Joint Master: EMJM and Consortium Scholarships, 2027 Application Campaign",
    org="MULTIPHASE Erasmus Mundus Joint Master Consortium (study cities Saint-Étienne, Turin and Munich)", cc="FR", city="Saint-Étienne",
    levels=["masters", "ms"], funding=EM_FUND,
    field="Multiphase systems and sustainable processes (two-year Erasmus Mundus MSc in chemical, aerospace, mechanical, civil, physics and materials-related engineering)",
    minq="A Bachelor of Science or Bachelor of Engineering or equivalent from an accredited university, with a CGPA of at least 65 percent of the maximum scale and a diploma not older than 31 January 2024; Bachelor of Technology degrees are not accepted",
    duration="24 months (two years)",
    coverage="The EMJM scholarship is EUR 1,400 per month with free health and accident insurance and a waiver of the participation fees; the consortium scholarship cuts a self-funded student's fees from EUR 9,000 to EUR 2,000 for two years. About 22 EMJM scholarships are awarded on average per edition.",
    summary="MULTIPHASE awards on average 22 EMJM scholarships per edition at EUR 1,400 a month with a fee waiver. Applications for the 2027 campaign close on 31 January 2027 at 23:59 Paris time.",
    paras=["MULTIPHASE is an Erasmus Mundus Joint Master in multiphase systems, with study at partner universities in Saint-Étienne, Turin and Munich, including the Technical University of Munich. The programme says applications for the 2027 campaign are open, the Application Guide has been updated, and the application period ends on 31 January 2027 at 11:59 PM Paris time. Its calendar shows the start of the EMJM scholarship application as 16 November 2026, with interviews for shortlisted applicants in March 2027 and the admission list at the end of March 2027.",
           "The EMJM scholarship goes to the best selected students and consists of EUR 1,400 per month, free health and accident insurance and a waiver of the participation fees; on average 22 are awarded per edition. A student must be enrolled in the master, have a first higher education degree at enrolment and not have benefited from a previous Erasmus Mundus Joint Masters scholarship or another EU-funded scholarship for the same course. Self-funded students pay EUR 9,000 for two years, and the 10 best self-funded applicants per edition on average get a consortium scholarship reducing their fees to EUR 2,000 for the two years. The page does not give the nationality rules for scholarship allocation.",
           "The entry requirements are demanding: at least a Bachelor of Science or Bachelor of Engineering or equivalent, with Bachelor of Technology degrees not accepted whatever their selectivity, content and duration, a CGPA of at least 65 percent of the scale maximum, a diploma issued no earlier than 31 January 2024, and a state-accredited, internationally recognised university. English must reach a strong B2, shown by IELTS 6.5, TOEFL iBT 88 on the old scale or 4.5 on the new scale, or PTE Academic 65, and results can be provided until 11 April. The selection has four steps: administrative evaluation, academic evaluation, oral interview and final selection. Allow weeks to translate and notarise documents and obtain reference letters."],
    orginfo="MULTIPHASE is an Erasmus Mundus Joint Master delivered by a consortium of universities in France, Italy and Germany, with study in Saint-Étienne, Turin and Munich.",
    elig=["You need at least a Bachelor of Science or Bachelor of Engineering or equivalent; Bachelor of Technology degrees are not accepted and other Bachelor degrees are not eligible.", "Your CGPA must be at least 65 percent of the grading scale maximum, and your diploma must not be older than 31 January 2024.", "Your degree must come from a state-accredited and internationally recognised university.", "You need IELTS 6.5, TOEFL iBT 88 (old scale) or 4.5 (new scale), or PTE Academic 65; the test result can be provided until 11 April.", "You must not have benefited from a previous Erasmus Mundus Joint Masters scholarship."],
    docs="Documents needed include translated and notarised degree documents and transcripts, reference letters and an English test certificate, as set out in the programme's Application Guide, which was not read in full for this listing.",
    how=["Read the revised Application Guide and entry requirements, and check that your degree is a BSc or BEng, not a BTech.", "Start early on translating and notarising documents, collecting reference letters and booking your English test.", "Submit the application online before 31 January 2027, 11:59 PM Paris time.", "If shortlisted, join the oral interview in March 2027; provide your English test result by 11 April if it is still pending."],
    dates="- EMJM scholarship application start: 16 November 2026 (another page says 2 November 2026)\n- Information webinars: 8 December 2026 and 6 January 2027\n- End of applications: 31 January 2027, 11:59 PM Paris time\n- Interview invitations: March 2027\n- Admission list: end of March 2027\n- English test results accepted until 11 April 2027",
    lang="A strong B2 is required: IELTS 6.5, TOEFL iBT 88 (old scale) or 4.5 (new scale), or PTE Academic 65. Native English speakers from listed countries with an English-taught degree are exempt. Test results can be provided until 11 April.",
    deadline_note="31 January 2027 at 11:59 PM Paris time is the end of applications on the calendar; the opening date is shown as 16 November 2026 on one page and 2 November 2026 on another.",
    notes="Scholarship terms, fees, entry requirements, calendar and selection steps read on the official MULTIPHASE scholarships, how-much-does-it-cost, entry requirements, general procedure and home pages on 13 Dec 2026. The Application Guide was not read, so document details and the scholarship allocation rules are not stated.",
    meta_title="MULTIPHASE Erasmus Mundus Scholarship 2027 Campaign",
    meta_desc="MULTIPHASE EMJM scholarships: EUR 1,400 monthly, free insurance and a fee waiver. Applications close 31 January 2027, 11:59 PM Paris time.",
    deadline="2027-01-31",
    tips=["Bachelor of Technology degrees are not accepted, so check your degree title before applying.", "Start translating and notarising documents weeks ahead; the programme warns it takes time.", "Your English test result can arrive as late as 11 April if you are shortlisted for an interview."],
    qa=[("Can Pakistani students apply?", "The page does not exclude any nationality, but Bachelor of Technology degrees are not accepted and only a BSc, BEng or equivalent qualifies."),
        ("How much is the EMJM scholarship?", "EUR 1,400 per month with free health and accident insurance and a waiver of participation fees."),
        ("What is the deadline?", "31 January 2027 at 11:59 PM Paris time."),
        ("How many EMJM scholarships are awarded?", "On average 22 per edition, and on average the 10 best self-funded students get a consortium scholarship."),
        ("What CGPA do I need?", "At least 65 percent of the maximum of your grading scale."),
        ("What English score is needed?", "IELTS 6.5, TOEFL iBT 88 on the old scale or 4.5 on the new scale, or PTE Academic 65.")],
    cycle="The page describes the 2027 application campaign closing on 31 January 2027."))

# ================================================================ RE:ANIMA (Lusofona, LUCA, IADT) Animation
items.append(schol(
    slug="reanima-erasmus-mundus-joint-master-animation-scholarship-2027-call",
    url="https://www.reanima.eu/application/scholarships", app_url="https://www.reanima.eu/application/application-requirements",
    title="RE:ANIMA Erasmus Mundus Joint Master in Animation: Scholarship, 2027 Call (EUR 1,400 Monthly)",
    org="RE:ANIMA Consortium (Lusófona University, LUCA School of Arts, Dún Laoghaire Institute of Art, Design and Technology)", cc="BE", city="Genk",
    levels=["masters", "ms"], funding=EM_FUND,
    field="Animation and the creative arts (two-year European Joint Master in animation, with semesters in Genk, Dublin and Lisbon)",
    minq="A BA or Master's degree in animation or a related discipline at EQF level 6 or above, or a degree in another field with relevant professional experience in animation",
    duration="24 months (four semesters)",
    coverage="An Erasmus Mundus scholarship covers the total tuition fee, which is EUR 15,000 for the four semesters for self-funded students, and a monthly allowance of EUR 1,400 for the academic activities and up to 24 months, to cover installation, travel and subsistence.",
    summary="RE:ANIMA offers between 15 and 18 Erasmus Mundus scholarships per intake covering tuition and EUR 1,400 a month. Submissions for the current call close on 27 January 2027 at 23:59 WET.",
    paras=["RE:ANIMA is a European Joint Master in animation and the creative arts promoted by Lusófona University in Lisbon, LUCA School of Arts in Genk and the Dún Laoghaire Institute of Art, Design and Technology in Dublin. Students spend the first semester in Genk, the second in Dublin and the third in Lisbon, and the fourth at one of the consortium schools, with a maximum of 21 students selected per intake. The page says the call is open and the deadline for submission is 27 January 2027 at 23:59 WET.",
           "Candidates are eligible for an Erasmus Mundus scholarship awarded on the basis of excellence, with between 15 and 18 scholarships available depending on the intake. The scholarship covers the total tuition fee and a monthly allowance of EUR 1,400 for the academic activities and up to 24 months. Self-funded students pay a tuition fee of EUR 15,000 for the four semesters, which excludes travel, visas and living costs. Students who already obtained an EMJM or an Erasmus Mundus Master or Joint Doctorate scholarship are not eligible for another, and Erasmus+ scholarship holders cannot take another EU-funded scheme for the same course.",
           "RE:ANIMA is open to European and non-European students, so Pakistani applicants can apply. The application is online with a copy of your passport, a photo, two recommendation letters, your diploma with certified English translation, a CV focused on animation, a motivation letter of up to 1,500 characters, a project concept of up to 400 words for a short film or expanded animation project, a portfolio of up to 12 pages with a showreel of up to two minutes, and an English certificate. The minimum is B2: IELTS 6.0, TOEFL iBT 79, Duolingo 110 and other listed tests are accepted, and a degree taught in English in listed countries counts."],
    orginfo="RE:ANIMA is a European Joint Master in animation promoted by universities in Portugal, Belgium and Ireland, with semesters in Genk, Dublin and Lisbon.",
    elig=["You need a BA or Master's degree related to animation and film production at EQF level 6 or above; other fields are accepted with relevant professional experience in animation.", "You need English at B2, for example IELTS 6.0, TOEFL iBT 79 or Duolingo 110, or an English-taught degree from a listed country.", "You must not have already obtained an EMJM or Erasmus Mundus Master or Joint Doctorate scholarship.", "You must submit the online application by 27 January 2027 at 23:59 WET; applications by post are not accepted.", "RE:ANIMA is open to European and non-European students."],
    docs="Passport or ID copy, recent headshot, two recommendation letters, final diploma with certified English translation if needed, CV, motivation letter of up to 1,500 characters, project concept of up to 400 words with up to two images, a portfolio PDF of up to 12 pages with a showreel of up to two minutes, and certified copies of an English certificate.",
    how=["Read the application requirements and prepare your portfolio, showreel and project concept.", "Collect your diploma with translation, two recommendation letters, CV and English certificate.", "Submit the online application form before 27 January 2027, 23:59 WET; postal applications are not accepted.", "Check the programme site for the selection steps after the deadline."],
    dates="- Call open; deadline for submission: 27 January 2027, 23:59 WET\n- Semester 1: Genk, Belgium\n- Semester 2: Dublin, Ireland\n- Semester 3: Lisbon, Portugal\n- Semester 4: one of the consortium schools",
    lang="English at B2 is required: IELTS 6.0, TOEFL iBT 79, TOEIC Listening and Reading 605 with Speaking 160 and Writing 150, Cambridge CAE or FCE grade A to C, or Duolingo English Test 110, or an English-language degree from a listed inner-circle country.",
    deadline_note="27 January 2027 at 23:59 WET is the submission deadline given on the RE:ANIMA home page.",
    notes="Call deadline, scholarship terms, requirements, fees and partners read on the official RE:ANIMA home, scholarships, application requirements and tuition fees pages on 13 Dec 2026. The page does not state the start date of the studies.",
    meta_title="RE:ANIMA Erasmus Mundus Animation Scholarship 2027",
    meta_desc="RE:ANIMA Erasmus Mundus scholarship: tuition covered plus EUR 1,400 monthly. Submissions close 27 January 2027, 23:59 WET.",
    deadline="2027-01-27",
    tips=["The portfolio, showreel and project concept take time, so start them well before the deadline.", "Check whether your degree taught in English qualifies you for an English test waiver.", "Between 15 and 18 scholarships are available per intake, so competition is strong."],
    qa=[("Can Pakistani students apply?", "RE:ANIMA says it is open to European and non-European students with a relevant BA degree or professional experience in animation."),
        ("How much is the scholarship?", "It covers the total tuition fee and a monthly allowance of EUR 1,400 for up to 24 months."),
        ("What is the deadline?", "27 January 2027 at 23:59 WET."),
        ("How many scholarships are available?", "Between 15 and 18 per intake, and a maximum of 21 students are selected per intake."),
        ("What IELTS score is needed?", "IELTS 6.0, or another accepted B2 test such as TOEFL iBT 79."),
        ("Where will I study?", "Semester 1 in Genk, semester 2 in Dublin, semester 3 in Lisbon and semester 4 at one of the consortium schools.")],
    cycle="The page gives the current call deadline as 27 January 2027."))


# ================================================================ EMLDS (NOVA Lisbon, Cattolica, Zaragoza)
items.append(schol(
    slug="emlds-erasmus-mundus-joint-master-linguistic-data-science-scholarship-2027-2029",
    url="https://emlds.fcsh.unl.pt/whentoapply/", app_url="https://emlds.fcsh.unl.pt/for-applicants/application-submission/",
    title="EMLDS Erasmus Mundus Joint Master in Linguistic Data Science: EMJM Scholarship, 2027-2029 Cohort",
    org="EMLDS Consortium (NOVA University Lisbon, Università Cattolica del Sacro Cuore, University of Zaragoza)", cc="PT", city="Lisbon",
    levels=["masters", "ms"], funding=EM_FUND,
    field="Linguistic data science: linguistics, computer science, data science and language technologies (two-year, four-semester English-taught joint master)",
    minq="A completed bachelor's degree of at least 180 ECTS from a recognised higher education institution by the application deadline, with the diploma or an official certificate of completion listing all grades",
    duration="24 months (four semesters, 2027-2029 cohort)",
    coverage="EMJM scholarship holders are exempt from tuition fees (EUR 18,000 for the four semesters for self-funded students); 15 scholarships are awarded for the 2027-2029 cohort. The pages read do not state the monthly allowance, so confirm it with the programme.",
    summary="EMLDS awards 15 EMJM scholarships for its 2027-2029 cohort, with tuition exempt. The scholarship-only call runs from 24 November 2026 to 29 January 2027, 23:59 WET.",
    paras=["The European Master in Linguistic Data Science (EMLDS) is an English-taught joint master that brings together linguistics, computer science and data science to address language data, artificial intelligence and language technologies. The consortium pages name NOVA University Lisbon, Università Cattolica del Sacro Cuore and the University of Zaragoza among the universities, and applications go through the Inforestudante platform of NOVA University Lisbon. EMLDS offers 25 places for the 2027-2029 cohort, and the 15 highest-ranked applicants receive an EMJM scholarship.",
           "The current call is exclusively for candidates applying for an Erasmus Mundus Joint Master scholarship: it opens on 24 November 2026 at 00:00 WET and closes on 29 January 2027 at 23:59 WET, and a separate call for self-funded applicants is to be announced in early 2027. Scholarship holders are exempt from tuition fees, while self-funded students pay EUR 18,000 for the four semesters, and the participation costs cover classes, administrative support, enrolment, examinations, the final diploma and insurance but not travel, visas, accommodation or living costs. The pages read do not state the monthly allowance, so confirm the full scholarship value with the programme before relying on it.",
           "Applicants need a completed bachelor's degree of at least 180 ECTS by the deadline, English at CEFR B2 (IELTS 6.5, TOEFL iBT 86 or 4.5 on the current scale, or Cambridge 173; native speakers and those with an English-medium degree supply a certificate from their university) and a CV, a motivation letter of up to 500 words, two signed recommendation letters addressed to EMLDS and transcripts that include an official conversion of grades to a 0 to 100 scale. Selection ranks academic merit and relevant experience at 40 percent, the motivation letter at 35 percent and the recommendation letters at 25 percent, and the committee may call interviews. You can submit only one application, and enrolment is conditional on signing a Student Agreement."],
    orginfo="EMLDS is a joint master delivered by universities in Portugal, Italy and Spain, with applications handled through NOVA University Lisbon's platform.",
    elig=["You need a completed bachelor's degree of at least 180 ECTS from a recognised institution by the application deadline, with a final diploma or official certificate (provisional certificates are not accepted).", "You need English at CEFR B2, such as IELTS 6.5 or TOEFL iBT 86, or a Medium of Instruction certificate if your degree was taught in English.", "Your transcript and diploma must include the grading scale and an official conversion to a 0 to 100 scale, or an alternative method accepted by the programme.", "You can submit only one application, and the call is exclusively for EMJM scholarship candidates.", "Enrolment is conditional on signing the Student Agreement."],
    docs="Passport or ID, bachelor's diploma and transcript (English, Portuguese, Spanish, Italian, French or German) with grades converted to a 0 to 100 scale, an up-to-date CV in English, a motivation letter of up to 500 words, proof of English proficiency and two signed recommendation letters addressed to EMLDS, all uploaded as PDFs.",
    how=["Register on the Inforestudante platform of NOVA University Lisbon as a new user for a degree application.", "Select the Master in Linguistic Data Science and complete every section of the application.", "Upload all required PDFs, then seal and submit the application before 29 January 2027, 23:59 WET.", "Wait for any interview request and the final results, whose dates are still to be announced."],
    dates="- Call opens: 24 November 2026, 00:00 WET\n- Call closes: 29 January 2027, 23:59 WET\n- Interviews: if and when requested by the Joint Admissions Committee\n- Final results and acceptance dates: to be announced\n- Self-funded call: to be announced in early 2027",
    lang="English at CEFR B2 is required: IELTS 6.5, TOEFL iBT 86 on the 0 to 120 scale (4.5 on the 1 to 6 scale) or Cambridge English 173. Native speakers and applicants with an English-medium degree are exempt from the test but must provide a Medium of Instruction certificate.",
    deadline_note="29 January 2027 at 23:59 WET is the closing date of the scholarship call shown on the EMLDS timeline page.",
    notes="Call dates, places, fees, eligibility, language minimums, documents and selection criteria read on the official EMLDS timeline, costs and funding, how-to-apply, home and consortium pages on 13 Dec 2026. The monthly allowance and the nationality rules for scholarship allocation are not stated on those pages.",
    meta_title="EMLDS Erasmus Mundus Scholarship 2027-2029 Cohort",
    meta_desc="EMLDS awards 15 EMJM scholarships for the 2027-2029 cohort with tuition exempt. Scholarship call closes 29 January 2027, 23:59 WET.",
    deadline="2027-01-29",
    tips=["Ask your university for a grade conversion to the 0 to 100 scale early; it is required on transcripts.", "Recommendation letters must be signed and addressed to the EMLDS programme.", "Remember that you can submit only one application, so check every document first."],
    qa=[("Can Pakistani students apply?", "The pages read do not restrict nationality; the call is open to candidates with a recognised 180 ECTS bachelor's degree and English at B2."),
        ("How many scholarships are there?", "15 EMJM scholarships for the 2027-2029 cohort, among 25 places."),
        ("What is the deadline?", "29 January 2027 at 23:59 WET."),
        ("What does the scholarship cover?", "Scholarship holders are exempt from tuition fees; the pages read do not state the monthly allowance."),
        ("What English score is needed?", "IELTS 6.5 or TOEFL iBT 86, or equivalent, unless your degree was English-medium."),
        ("Is there a separate call for self-funded students?", "Yes, a subsequent call for self-funded candidates is to be announced in early 2027.")],
    cycle="The page describes the 2027-2029 cohort, with the scholarship call closing on 29 January 2027."))

# ================================================================ MSc European Forestry (UEF-coordinated)
items.append(schol(
    slug="msc-european-forestry-erasmus-mundus-joint-master-scholarship-2027-start-august",
    url="https://sites.uef.fi/europeanforestry/emjmd-scholarships-and-fees/", app_url="https://sites.uef.fi/europeanforestry/how-to-apply/",
    title="MSc European Forestry Erasmus Mundus Joint Master: EMJM Scholarships and Fee Waivers, Studies Starting August 2027",
    org="MSc European Forestry Consortium (application round run by the University of Eastern Finland)", cc="FI", city="Joensuu",
    levels=["masters", "ms"], funding=EM_FUND,
    field="European forestry (two-year Erasmus Mundus Joint Master, with mobility across several European consortium countries)",
    minq="A Bachelor's or higher degree in forestry or a related field, of at least 3 years of full-time study, from an internationally recognised university, with good grades",
    duration="24 months (course begins in August 2027)",
    coverage="EMJM scholarships cover student participation costs, including the consortium fees and full insurance, plus EUR 1,400 per month for a maximum of 24 months. Programme-specific waivers of 50 percent or 100 percent of the consortium fees may go to the best non-EU/EEA applicants without an EMJM scholarship.",
    summary="MSc European Forestry's EMJM scholarships cover participation costs and EUR 1,400 a month for up to 24 months. The call for studies starting in August 2027 runs from 2 December 2026 to 13 January 2027.",
    paras=["The MSc European Forestry programme is a two-year Erasmus Mundus Joint Master with mobility across consortium countries in Europe, and the University of Eastern Finland runs the application round through the national Studyinfo service. The next course begins in August 2027, and the call is open from 2 December 2026 to 13 January 2027. All applications are automatically considered for EMJM scholarships and the possible programme-specific fee waivers, so you do not apply for them separately.",
           "An EMJM scholarship includes participation costs, which cover the consortium fees and full insurance, and a monthly subsistence allowance of EUR 1,400 for a maximum of 24 months. Non-EU and EEA students otherwise pay annual consortium fees of EUR 9,000, and in the 2027 application round the consortium may grant a number of programme-specific fee waivers of 50 percent or 100 percent for the best non-EU/EEA applicants without an EMJM scholarship, decided during selection. Students who already benefited from an Erasmus Mundus Master's scholarship are not eligible for a second one. Student union and Kela health care fees apply to everyone, and the programme says one can live on about EUR 600 to 700 per month.",
           "You need a bachelor's or higher degree in forestry or a related field of at least three years from an internationally recognised university, and an English test with no waivers: TOEFL iBT 5.0 with 4.5 in writing and speaking for tests on or after 21 January 2026 (95 for earlier tests), IELTS Academic 7.0 with at least 6.0 in speaking and writing, or Cambridge C1 Advanced grade C, unless you completed an English-taught degree in the listed countries. The application also needs a degree certificate and transcript, a CV, a passport photo, a passport or ID copy and a three-minute motivation video whose recording deadline is 20 January 2027 at 23:59 Helsinki time. Results will be published by 31 May 2027."],
    orginfo="MSc European Forestry is an Erasmus Mundus Joint Master delivered by a consortium of European universities, with the University of Eastern Finland running the application round.",
    elig=["You need a bachelor's or higher degree in forestry or a related field, of at least 3 years of full-time study, from an internationally recognised university.", "You need IELTS Academic 7.0 with at least 6.0 in speaking and writing, or TOEFL iBT 5.0 with 4.5 in writing and speaking (tests on or after 21 January 2026), or an English-taught degree from a listed country; no waivers are given otherwise.", "Applicants who have not finished their degree can be admitted conditionally if they deliver certified degree documents by 30 July 2027.", "Students who already received an Erasmus Mundus Master's scholarship are not eligible for another.", "You do not apply for scholarships or waivers separately; all applications are considered automatically."],
    docs="Bachelor's degree certificate and official transcript (with English translation if needed), English language certificate, a certificate of name change if relevant, CV, one passport-size photo, a passport or ID copy and a three-minute motivation video recorded after you submit the Studyinfo application.",
    how=["Read the admission requirements for 2027 and check your degree and English test against them.", "Prepare scanned PDFs of your degree certificate, transcript, English certificate, CV and passport copy.", "Submit the application on Studyinfo between 2 December 2026 and 13 January 2027.", "Record and submit your three-minute motivation video by 20 January 2027 at 23:59 Helsinki time, after submitting the application."],
    dates="- Application call: 2 December 2026 to 13 January 2027\n- Motivation video recording deadline: 20 January 2027, 23:59 Helsinki time\n- Results: published by 31 May 2027 at the latest\n- Degree certificates for conditional admission: by 30 July 2027\n- Course begins: August 2027",
    lang="English is required with no waivers for other cases: TOEFL iBT 5.0 with writing and speaking 4.5 (tests from 21 January 2026) or 95 with writing 22 and speaking 23 (earlier tests); IELTS Academic 7.0 with speaking and writing 6.0; Cambridge C1 Advanced grade C with writing 162; or an English-taught degree in listed countries. Tests must be completed from 2 December 2024.",
    deadline_note="13 January 2027 is the closing date of the call on the how-to-apply page; the page does not state an hour, and the motivation video deadline is later, on 20 January 2027.",
    notes="Call dates, scholarship terms, fees, waivers, admission requirements and documents read on the official MSc European Forestry how-to-apply, fees and scholarships, and admission requirements pages on 13 Dec 2026. The page does not state the number of scholarships or the hour of the call deadline.",
    meta_title="MSc European Forestry EMJM Scholarships, August 2027",
    meta_desc="EMJM scholarships for the MSc European Forestry pay EUR 1,400 monthly with participation costs. Call closes 13 January 2027.",
    deadline="2027-01-13",
    tips=["The motivation video must be recorded after you submit the Studyinfo application, and by 20 January 2027.", "There is no separate scholarship form; every application is considered automatically.", "The English requirement has no waivers beyond the listed English-taught degree rule."],
    qa=[("Can Pakistani students apply?", "The programme welcomes students from all over the world with a forestry or related bachelor's degree; non-EU/EEA students pay consortium fees unless they get a scholarship or waiver."),
        ("How much is the EMJM scholarship?", "Participation costs plus EUR 1,400 per month for a maximum of 24 months."),
        ("What is the deadline?", "13 January 2027, with a separate motivation video deadline on 20 January 2027 at 23:59 Helsinki time."),
        ("Do I apply separately for the scholarship?", "No. All applications are automatically considered for EMJM scholarships and any programme fee waivers."),
        ("What IELTS score is needed?", "IELTS Academic 7.0 with at least 6.0 in speaking and writing."),
        ("When are results published?", "At the latest on 31 May 2027.")],
    cycle="The page describes the course beginning in August 2027, with the call open from 2 December 2026 to 13 January 2027."))

# ================================================================ EDU_MIG (Schwabisch Gmuend, Gavle, Calabria)
items.append(schol(
    slug="edu-mig-erasmus-mundus-master-education-migration-diversity-scholarship-2027",
    url="https://www.edumig.org/copy-of-experience", app_url="https://www.edumig.org/",
    title="EDU_MIG Erasmus Mundus Master in Education, Migration and Diversity: Scholarships, 2027 Application Round",
    org="EDU_MIG Consortium (University of Education Schwäbisch Gmünd, University of Gävle, University of Calabria)", cc="DE", city="Schwäbisch Gmünd",
    levels=["masters", "ms"], funding=EM_FUND,
    field="Education, migration and diversity (two-year interdisciplinary Erasmus Mundus Master across Germany, Sweden, Italy, Türkiye and Benin)",
    minq="A 3- or 4-year bachelor's degree or equivalent in a related field such as social sciences, history, cultural studies, educational sciences or applied linguistics, with a final grade of at least C+, obtained within the last 5 years",
    duration="24 months (two years)",
    coverage="Scholarship holders receive EUR 1,400 per month for 24 months, with health insurance covered and no tuition fees. Self-funded non-European students pay EUR 1,500 per term.",
    summary="EDU_MIG's Erasmus Mundus scholarships pay EUR 1,400 a month for 24 months with no tuition fees, for about 10 non-EU and 7 EU students a year. The scholarship round opens on 15 December 2026 and closes on 15 February 2027.",
    paras=["EDU_MIG is a new Erasmus Mundus Master in Education, Migration and Diversity run by the University of Education Schwäbisch Gmünd in Germany, the University of Gävle in Sweden and the University of Calabria in Italy, with partners in Türkiye and Benin. It offers 25 places a year to international students, a majority funded with Erasmus Mundus scholarships, and students are enrolled at Schwäbisch Gmünd for the 24 months with exchange-student status at the other universities.",
           "Each year the programme can award scholarships to about 10 non-EU citizens and 7 EU citizens, depending on applications. A scholarship holder receives EUR 1,400 per month for 24 months, health insurance is covered and there are no tuition fees. The page says the programme can accept only two candidates from one country and that it can offer more scholarships to applicants from targeted regions such as Sub-Saharan Africa and the Middle East. Students who already benefited from an EMJM scholarship are not eligible, and self-funded places are filled in a later round from 1 April to 31 May 2027.",
           "The scholarship application period for 2027 is 15 December 2026 to 15 February 2027; the portal text on the page still says the application period is closed because the call has not opened yet. You need a recognised bachelor's degree with a final grade of at least C+, English at CEFR C1 (IELTS Academic 7.0, TOEFL iBT 95, Cambridge 180, UNIcert III or Pearson GSE 76) or equivalent evidence, a motivation letter of up to two pages, certified diplomas and transcripts, proof of nationality, a high school diploma and transcripts, and two reference letters. Candidates are ranked on first degree grade, motivation letter and relevant experience, and the highest-ranked are interviewed online."],
    orginfo="EDU_MIG is an Erasmus Mundus Master delivered by three core universities in Germany, Sweden and Italy with partners in Türkiye and Benin, and students are enrolled at the University of Education Schwäbisch Gmünd.",
    elig=["You need a recognised 3- or 4-year bachelor's degree or equivalent in a field related to education, migration and diversity, with a final grade of at least C+.", "Your last degree should have been obtained within 5 years, or you explain why in your motivation letter; if you already hold a master's degree you must justify a new one.", "You need English at CEFR C1, for example IELTS Academic 7.0 or TOEFL iBT 95, or one of the alternative qualifications listed.", "Students who already received an Erasmus Mundus Joint Master scholarship are not eligible.", "Only two candidates from the same country can be accepted."],
    docs="Motivation letter of up to 2 pages, certified bachelor's or master's degree or transcript, high school diploma and transcripts, proof of nationality (passport copy), proof of English at CEFR C1, an updated CV and two reference letters. Certified English translations are needed for languages other than English, French, German, Italian and Swedish.",
    how=["Read the entry requirements and check your degree field, final grade and English level.", "Prepare the motivation letter, certified documents, passport copy, CV and two reference letters.", "Submit the scholarship application between 15 December 2026 and 15 February 2027.", "Prepare for an online interview if you are among the highest-ranked applicants."],
    dates="- Scholarship application period: 15 December 2026 to 15 February 2027\n- Online interviews with selected candidates: after the application period\n- Self-funded application period: 1 April to 31 May 2027\n- Appeals: within one month of the selection result",
    lang="English at CEFR C1 is required: IELTS Academic 7.0, TOEFL iBT 95, Cambridge English scale 180, UNIcert Level III or Pearson GSE 76, with the test completed within two years, or equivalent evidence such as an English-language degree.",
    deadline_note="15 February 2027 is the end of the scholarship application period; the page does not state an hour or time zone, and the call opens on 15 December 2026.",
    notes="Application timeline, scholarship terms, entry requirements, documents, language levels and selection criteria read on the official EDU_MIG home and applications pages on 13 Dec 2026. The page still says 'the application period is closed' before the 15 December 2026 opening, and gives the self-funded start as 1 April on one page and 15 April on another.",
    meta_title="EDU_MIG Erasmus Mundus Scholarship 2027 Round",
    meta_desc="EDU_MIG Erasmus Mundus scholarships pay EUR 1,400 monthly with no tuition fees. Scholarship round ends 15 February 2027.",
    deadline="2027-02-15",
    tips=["The call opens on 15 December 2026, so prepare your documents before it opens.", "Only two candidates per country can be accepted, so a strong, specific motivation letter matters.", "If you applied for a scholarship but were not accepted, you can be considered in the later self-funded round."],
    qa=[("Can Pakistani students apply?", "The programme welcomes international students and says it can offer more scholarships to targeted regions; the page limits acceptance to two candidates per country."),
        ("How much is the scholarship?", "EUR 1,400 per month for 24 months, with health insurance covered and no tuition fees."),
        ("What is the deadline?", "15 February 2027, with the scholarship round opening on 15 December 2026."),
        ("How many scholarships are there?", "About 10 for non-EU and 7 for EU citizens each year, depending on applications."),
        ("What English level is needed?", "CEFR C1, for example IELTS Academic 7.0 or TOEFL iBT 95."),
        ("Is there a second round?", "Yes, for self-funded students from 1 April to 31 May 2027, and unsuccessful scholarship applicants can be considered.")],
    cycle="The page describes the 2027 application round, with the scholarship period from 15 December 2026 to 15 February 2027."))

for it in items:
    assert it["verification_status"] == "verified"
    assert 20 <= len(it["meta_title"]) <= 60, (it["slug"], len(it["meta_title"]))
    assert 60 <= len(it["meta_description"]) <= 155, (it["slug"], len(it["meta_description"]))
out = pathlib.Path(__file__).with_name("batch20.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
