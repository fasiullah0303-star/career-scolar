#!/usr/bin/env python3
"""Batch 16: RMIT, Sheffield Hallam, Vaasa scholarships and four internship programmes, read on official pages on 13 Dec 2026.
Run: python3 build_batch16.py -> writes batch16.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, schol, intern

items = []
FUND = ["partially_funded", "tuition_waiver", "merit", "university"]

# ---------------------------------------------------------------- RMIT Future Leaders
RF = "https://www.rmit.edu.au/scholarships/international-scholarships/future-leaders-scholarship"
items.append(schol(
    slug="rmit-university-future-leaders-scholarship-pakistan-india-subcontinent-20-percent",
    url=RF, title="RMIT University Future Leaders Scholarship for Pakistan and South Asia (20% Tuition, Automatic)",
    org="RMIT University", cc="AU", city="Melbourne", levels=["undergrad", "bs", "masters", "ms"], funding=FUND,
    field="Eligible Bachelor degrees and Masters by Coursework programs at RMIT University in Melbourne",
    minq="Citizen of India, Sri Lanka, Bangladesh, Bhutan, Nepal or Pakistan with an RMIT offer in an eligible Bachelor or Masters by Coursework program",
    duration="Duration of the eligible program as outlined in the offer letter",
    coverage="A 20% tuition fee reduction for the duration of the eligible program.",
    summary="RMIT gives citizens of Pakistan, India, Sri Lanka, Bangladesh, Bhutan and Nepal a 20% tuition fee reduction on eligible Bachelor and Masters by Coursework programs in Melbourne. No scholarship application is required; it is assessed with your RMIT application.",
    paras=["The Future Leaders Scholarship at RMIT University supports students from India, Sri Lanka, Bangladesh, Bhutan, Nepal or Pakistan who want to study a Bachelor or Master by Coursework program at RMIT in Melbourne, Australia. The value is a 20% tuition fee reduction for the duration of the eligible program as outlined in your offer letter. RMIT says that in 2025 it awarded 4,616 scholarships to international students, including 3,750 Future Leaders scholarships.",
           "To qualify you must be a citizen of one of those six countries (including dual citizenship with a passport from one of them), hold a valid student visa or plan to apply for one before your program starts, and hold an offer letter to start from the 2026 intakes onwards in an eligible Bachelor degree or Masters by Coursework program. You must not be an existing student who commences another program within the same study level, and you should not be receiving any other RMIT-funded scholarship or an Australia Awards scholarship covering tuition fees.",
           "No scholarship application is required. You check that your program is eligible and apply to study at RMIT; if you are successful, your offer letter sets out the scholarship. The terms say successful applicants must take part in event coordination for RMIT's Open Day, and that the scholarship will not be applied to the next calendar year of enrolment, and will be cancelled, if you do not maintain satisfactory academic progress."],
    orginfo="RMIT University is a public university in Melbourne, Australia.",
    elig=["You must be a citizen of India, Sri Lanka, Bangladesh, Bhutan, Nepal or Pakistan (dual citizens holding one of these passports count).", "You must hold a valid student visa or plan to apply for one before your program begins.", "You must hold an offer letter to start from the 2026 intakes onwards in an eligible Bachelor degree or Masters by Coursework program.", "You must not be an existing student starting another program at the same study level.", "You should not hold another RMIT-funded scholarship or an Australia Awards scholarship covering tuition fees."],
    docs="No scholarship application is needed. The page lists only the RMIT application to study.",
    how=["Check that your program is eligible for the scholarship.", "Submit an application to study at RMIT as an international student.", "If you are successful, your offer letter sets out the scholarship."],
    dates="- Scholarship application: none required\n- Applies to offers for 2026 intakes onwards",
    lang="Not specified on the scholarship page beyond the English level required by the program. Students with an RMIT English packaged offer are eligible once they meet the required English level.",
    deadline_note="Rolling. There is no scholarship application and no closing date on the page; it applies when you receive an offer for an eligible program starting from 2026 intakes onwards.",
    notes="Value, eligible countries, eligibility, no-application rule and terms read on the official RMIT Future Leaders Scholarship page on 13 Dec 2026. The page gives no closing date.", rolling=True,
    meta_title="RMIT Future Leaders Scholarship Pakistan 20% Fee Cut",
    meta_desc="Automatic 20% tuition reduction for Pakistani and South Asian students on eligible RMIT Bachelor and Masters by Coursework programs in Melbourne.",
    tips=["Check the eligible program list before you apply to RMIT.", "Successful applicants must help with RMIT's Open Day event coordination, according to the terms.", "The scholarship is not applied after a year if you do not keep satisfactory academic progress."],
    qa=[("Can Pakistani students apply?", "Yes. The page lists Pakistan among India, Sri Lanka, Bangladesh, Bhutan and Nepal for citizens, including dual citizens holding one of these passports."),
        ("How much is the scholarship?", "A 20% tuition fee reduction for the duration of the eligible program."),
        ("Do I need to apply for the scholarship?", "No. No scholarship application is required; you apply to study at RMIT and the offer letter shows the scholarship."),
        ("Which programs qualify?", "Bachelor degrees and Masters by Coursework programs at RMIT in Melbourne."),
        ("Is there a deadline?", "The page gives no scholarship deadline."),
        ("Can I hold it with another RMIT scholarship?", "No. You should not be receiving any other RMIT-funded scholarship or an Australia Awards scholarship covering tuition fees.")],
    cycle="RMIT states that offers from the 2026 intakes onwards are covered and may update terms."))

# ---------------------------------------------------------------- RMIT DSC bursary
RD = "https://www.rmit.edu.au/scholarships/international-scholarships/college-of-design-and-social-context-student-bursary"
items.append(schol(
    slug="rmit-university-college-of-design-and-social-context-student-bursary-2027-aud-5000",
    url=RD, title="RMIT College of Design and Social Context Student Bursary 2027 (AUD 5,000, International)",
    org="RMIT University", cc="AU", city="Melbourne", levels=["undergrad", "bs", "masters", "ms"], funding=["partially_funded", "merit", "university"],
    field="Courses in the RMIT College of Design and Social Context (excluding Master by Research and PhD)",
    minq="Australian-equivalent GPA of 2.0, 60% average or ATAR 60 in the qualifying qualification at the time of application",
    duration="One-off payment towards future tuition fees",
    coverage="AUD 5,000 one-off payment towards future tuition fees, paid after the first census date into the student's university account.",
    summary="RMIT offers a one-off AUD 5,000 tuition bursary to commencing international students in College of Design and Social Context courses in Semester 1 or 2 2027. Submit the expression of interest by 19 February 2027 for Semester 1; availability is first come, first served.",
    paras=["The College of Design and Social Context Student Bursary at RMIT University gives financial assistance to international students who study in the college. The total value is AUD 5,000, paid as a one-off payment towards future tuition fees into the student's university account after the first census date. The page says the bursary is made available from 19 October 2026 and applications are open.",
           "To qualify you must be an international student holding or planning to apply for a student visa, hold a full or conditional offer and be a commencing student in any College of Design and Social Context course (excluding Master by Research or PhD) in the Semester 1 or Semester 2 2027 intake. You need an Australian-equivalent GPA of 2.0, a 60% average or ATAR 60 in your qualifying qualification at the time of application, must not be an existing RMIT student (including RMIT Vietnam), and must not receive another RMIT-funded scholarship or external sponsorship covering tuition fees.",
           "You choose your degree, apply to RMIT, then submit a scholarship expression of interest. Applications are open until 19 February 2027 for Semester 1 2027 and the Semester 2 2027 closing date is to be announced. The page says availability is limited and awarded first come, first served; to secure it you must accept your offer and pay a deposit within 14 days of the offer letter. The bursary cannot be deferred to the next intake, is based on academic merit and is revoked if you lose your student visa."],
    orginfo="RMIT University is a public university in Melbourne, Australia.",
    elig=["You must be an international student holding a valid student visa or planning to apply for one before your degree begins.", "You must hold a full or conditional offer and be commencing in Semester 1 or 2 2027 in a College of Design and Social Context course (excluding Master by Research and PhD).", "You need an Australian-equivalent GPA of 2.0, a 60% average or ATAR 60 in your qualifying qualification at the time of application.", "You must not be an existing RMIT student, including RMIT Vietnam students.", "You must not receive another RMIT-funded scholarship or external sponsorship covering tuition fees."],
    docs="An online scholarship expression of interest (EOI) with your RMIT application. The page does not list other documents. Not specified by the official source.",
    how=["Choose a College of Design and Social Context degree open to international students.", "Submit your application to study at RMIT.", "Submit the scholarship EOI by 19 February 2027 for Semester 1 2027, then accept your offer and pay the deposit within 14 days of the offer letter."],
    dates="- Applications open: from 19 October 2026\n- Semester 1 2027 closing date: 19 February 2027\n- Semester 2 2027 closing date: to be announced",
    lang="Not specified on the bursary page beyond the English level required by the course.", deadline="2027-02-19",
    deadline_note="Applications for Semester 1 2027 close on 19 February 2027; the Semester 2 2027 closing date is to be announced. The page says the bursary is limited and first come, first served.",
    notes="Value, eligibility, terms and the 19 February 2027 closing date read on the official RMIT bursary page on 13 Dec 2026. The Semester 2 2027 date is not yet published.",
    meta_title="RMIT Design and Social Context Bursary 2027 AUD 5,000",
    meta_desc="AUD 5,000 bursary for commencing international students in RMIT Design and Social Context courses, 2027. Semester 1 closes 19 February 2027.",
    tips=["Accept your offer and pay the deposit within 14 days of your offer letter to secure the bursary.", "The bursary cannot be deferred to the next intake.", "It is limited and awarded first come, first served, so apply early."],
    qa=[("Can Pakistani students apply?", "The page is for international students holding or planning to apply for a student visa and names no country restriction."),
        ("How much is the bursary?", "AUD 5,000, paid once after the first census date as a payment towards future tuition fees."),
        ("What is the deadline?", "19 February 2027 for Semester 1 2027; the Semester 2 2027 date is to be announced."),
        ("Which courses qualify?", "Any College of Design and Social Context course, excluding Master by Research and PhD."),
        ("What grades do I need?", "An Australian-equivalent GPA of 2.0, a 60% average or ATAR 60 at the time of application."),
        ("Can it be deferred?", "No. The bursary cannot be deferred to the next intake.")],
    cycle="RMIT opens the bursary for each Semester 1 and Semester 2 intake."))

# ---------------------------------------------------------------- Sheffield Hallam VC's award
SH = "https://www.shu.ac.uk/funding/scholarships-and-bursaries/vice-chancellors-awards"
items.append(schol(
    slug="sheffield-hallam-university-vice-chancellors-award-south-asia-2027-gbp-3000",
    url=SH, title="Sheffield Hallam University Vice-Chancellor's Award for South Asia 2027 (GBP 3,000, Automatic)",
    org="Sheffield Hallam University", cc="GB", city="Sheffield", levels=["undergrad", "bs", "masters", "ms"], funding=FUND,
    field="Full-time taught postgraduate and taught undergraduate courses starting in January or September 2027",
    minq="Domiciled in a listed country, self-financing, entering a full-time taught course and studying at Sheffield Hallam for the first time",
    duration="First year of study",
    coverage="A tuition bursary of GBP 3,000 for students from South Asia (India, Bangladesh, Pakistan, Sri Lanka and Nepal) for their first year.",
    summary="Sheffield Hallam gives self-financing students from South Asia, including Pakistan, an automatic GBP 3,000 first-year tuition bursary for full-time taught courses starting in January or September 2027. It is confirmed in your offer letter, with a GBP 8,000 prepayment.",
    paras=["The Vice-Chancellor's Award for international students at Sheffield Hallam University is an automatic tuition bursary for students from selected regions on courses starting in January 2027 and September 2027. For students from South Asia, which the page defines as India, Bangladesh, Pakistan, Sri Lanka and Nepal, the amount is GBP 3,000 for the first year of study. The award is discounted pro rata for postgraduate courses with fewer than 180 credits.",
           "To be eligible you must be domiciled in one of the listed countries, self-financing your tuition fees, entering a full-time taught postgraduate or a full-time taught undergraduate course starting in January 2027 or September 2027, and studying at Sheffield Hallam for the first time. You can only receive one award or scholarship, and your fee cannot also be discounted by another arrangement such as a corporate contract or partnership discount. Decisions on eligibility are at the university's discretion and are final.",
           "Awards are applied automatically and confirmed in your offer letter, so there is no separate application. If you receive an award you still need to meet any academic conditions in your offer, pay your deposit and pay the remaining prepayment, which totals GBP 8,000 including the deposit."],
    orginfo="Sheffield Hallam University is a public university in Sheffield, England.",
    elig=["You must be domiciled in Pakistan, India, Bangladesh, Sri Lanka or Nepal (the South Asia amount), or another listed country for other amounts.", "You must be self-financing your tuition fees.", "You must be entering a full-time taught postgraduate course or a full-time taught undergraduate course starting in January 2027 or September 2027.", "You must be studying at Sheffield Hallam for the first time.", "You can only receive one award, and your fee cannot be discounted by another arrangement."],
    docs="No scholarship application is needed. The award is applied automatically and confirmed in your offer letter.",
    how=["Apply for a full-time taught course at Sheffield Hallam starting in January 2027 or September 2027.", "Receive your offer letter, which confirms any Vice-Chancellor's Award.", "Meet your offer conditions, pay your deposit and pay the remaining prepayment (GBP 8,000 in total including the deposit)."],
    dates="- Application: none required\n- Applies to courses starting in January 2027 and September 2027",
    lang="Not specified on the award page. The English language requirement of your course applies.",
    deadline_note="Rolling. There is no separate application and the page gives no closing date; the award is applied automatically for courses starting in January or September 2027.",
    notes="Value, eligible countries, eligibility and conditions read on the official Sheffield Hallam Vice-Chancellor's Award page on 13 Dec 2026. The page gives no closing date.", rolling=True,
    meta_title="Sheffield Hallam VC's Award South Asia 2027 GBP 3,000",
    meta_desc="Automatic GBP 3,000 first-year bursary for South Asian students including Pakistan on full-time taught courses at Sheffield Hallam in 2027.",
    tips=["The award is not a separate application; it appears in your offer letter.", "You still need to pay the GBP 8,000 prepayment including your deposit.", "You can only keep one scholarship or award."],
    qa=[("Can Pakistani students apply?", "Yes. South Asia on the page includes Pakistan, and the awards are for self-financing students domiciled in the listed countries."),
        ("How much is the award?", "GBP 3,000 for students from South Asia for their first year of study."),
        ("Do I need to apply?", "No. Vice-Chancellor's Awards are applied automatically and confirmed in your offer letter."),
        ("Which intakes qualify?", "Courses starting in January 2027 or September 2027."),
        ("Is there a prepayment?", "Yes. If you receive an award you still pay the remaining prepayment, GBP 8,000 in total including your deposit."),
        ("Can I combine it with another award?", "No. You can only receive one award or scholarship.")],
    cycle="Sheffield Hallam publishes the Vice-Chancellor's Award for each intake year."))

# ---------------------------------------------------------------- Vaasa
VA = "https://www.uwasa.fi/en/education/apply/general-information-about-applying/financing-your-studies"
items.append(schol(
    slug="university-of-vaasa-international-excellence-scholarship-masters-2027-eur-4000",
    url=VA, title="University of Vaasa International Excellence Scholarship 2027 (EUR 4,000, Master's Programmes)",
    org="University of Vaasa", cc="FI", city="Vaasa", levels=["masters", "ms"], funding=FUND,
    field="International master's programmes at the University of Vaasa for the autumn 2027 intake",
    minq="GPA of at least 4/5 (ECTS scale or equivalent) and payment of the remaining tuition within 60 days of the acceptance offer",
    duration="First year of master's study; a second-year Academic Achievement Scholarship of EUR 4,000 is available on conditions",
    coverage="EUR 4,000 off the first-year tuition fee of EUR 14,000, so the first year costs EUR 10,000.",
    summary="The University of Vaasa gives master's applicants with a GPA of at least 4/5 a EUR 4,000 reduction on the EUR 14,000 first-year tuition fee for autumn 2027. Choose the scholarship option in your programme application; rolling admission closes on 31 March 2027.",
    paras=["Each international master's programme at the University of Vaasa offers an International Excellence Scholarship worth EUR 4,000 to applicants for the autumn 2027 intake who have a GPA of at least 4/5 (converted to the ECTS scale) or equivalent in their grading system and who pay the remaining EUR 10,000 of first-year tuition within 60 days of receiving the acceptance email. Tuition for 2027 master's programmes is EUR 14,000 per academic year, so the scholarship brings the first-year fee to EUR 10,000.",
           "You cannot receive both the International Excellence Scholarship and the EUR 5,000 early bird discount, which is open to everyone who pays within 35 days. All first-year scholarships include a conditional second-year Academic Achievement Scholarship of EUR 4,000 for students who complete at least 60 ECTS by 31 July of the first year. Students who are not exempt from tuition fees (for example EU/EEA citizens or permanent residents) pay the fee.",
           "You apply for the scholarship by choosing the scholarship option in the application form to the programme. For the programme page read, rolling admission for the 2027 master's programmes runs from 30 October 2026 to 31 March 2027 at 23:59, and the joint application runs from 7 January 2027 at 08:00 to 21 January 2027 at 15:00. Students are told about any scholarship together with the admission results; the deadline for full tuition payment is 31 July 2027."],
    orginfo="The University of Vaasa is a public university in Vaasa, Finland.",
    elig=["You must apply to an international master's programme at the University of Vaasa for the autumn 2027 intake and choose the scholarship option in the application form.", "You must have a GPA of at least 4/5 on the ECTS scale or an equivalent.", "You must pay the remaining EUR 10,000 of first-year tuition within 60 days of the acceptance email.", "You cannot receive both this scholarship and the 35-day early bird discount.", "You must be a student required to pay tuition fees (non-EU/EEA students without a tuition fee exemption)."],
    docs="The programme application with its enclosures. The scholarship option is chosen in the same application form. Not specified by the official source for further documents.",
    how=["Choose an international master's programme at the University of Vaasa.", "Submit the programme application, selecting the scholarship option, in rolling admission by 31 March 2027 at 23:59 or in the joint application by 21 January 2027 at 15:00.", "If admitted with the scholarship, pay the remaining EUR 10,000 within 60 days of the acceptance email."],
    dates="- Rolling admission: 30 October 2026 to 31 March 2027 at 23:59\n- Joint application: 7 January 2027 at 08:00 to 21 January 2027 at 15:00\n- Full tuition payment deadline: 31 July 2027",
    lang="Programme-specific English language requirements apply. The scholarship page does not state them.", deadline="2027-03-31",
    deadline_note="The programme page shows rolling admission for 2027 closing on 31 March 2027 at 23:59, and a joint application round closing on 21 January 2027 at 15:00. Rolling admission may close earlier if the intake is full.",
    notes="Scholarship value, conditions and tuition read on the official University of Vaasa financing page on 13 Dec 2026; application periods read on the Artificial Intelligence and Analytics programme page. The scholarship page itself gives no separate closing date.",
    meta_title="Vaasa International Excellence Scholarship 2027",
    meta_desc="EUR 4,000 first-year tuition reduction for Vaasa master's applicants with a GPA of 4/5 or higher, autumn 2027. Rolling admission closes 31 March 2027.",
    tips=["The scholarship excludes the EUR 5,000 early bird discount, so compare the two.", "Pay the remaining tuition within 60 days of the acceptance email.", "Rolling admission can close early if the intake is full."],
    qa=[("Can Pakistani students apply?", "Yes. The scholarship is for fee-paying master's applicants with a GPA of at least 4/5 or equivalent; the page names no country restriction."),
        ("How much is the scholarship?", "EUR 4,000, reducing first-year tuition from EUR 14,000 to EUR 10,000."),
        ("What GPA is required?", "At least 4/5 on the ECTS scale or an equivalent in your grading system."),
        ("What is the deadline?", "Rolling admission closes on 31 March 2027 at 23:59 and the joint application closes on 21 January 2027 at 15:00."),
        ("Can I combine it with the early bird discount?", "No. You cannot receive both the 35-day early bird discount and the International Excellence Scholarship."),
        ("Is there a second-year scholarship?", "Yes. An Academic Achievement Scholarship of EUR 4,000 is available if you complete at least 60 ECTS by 31 July of your first year.")],
    cycle="The University of Vaasa publishes its scholarship table for each autumn intake.", org_type="university"))

# ================================================================ INTERNSHIPS
# ---------------------------------------------------------------- John Innes Centre
JIC = "https://jic.ac.uk/training-careers/summer-schools/international-undergraduate/"
items.append(intern(
    slug="john-innes-centre-international-undergraduate-summer-school-2027-norwich",
    url=JIC, app_url="https://opportunities.jic.ac.uk/summerProgramme/apply.asp?adm=x",
    title="John Innes Centre International Undergraduate Summer School 2027 (Norwich, 8 Weeks, Stipend and Accommodation)",
    org="John Innes Centre (with The Sainsbury Laboratory and the Earlham Institute)", otype="other", cc="GB", city="Norwich",
    salary="", salary_verified=0,
    summary="An eight-week funded summer research placement in plant and microbial science at the John Innes Centre in Norwich, from 28 June to 20 August 2027, for undergraduates in the middle years of their degree. Applications close on 15 January 2027.",
    overview="The International Undergraduate Summer School lets undergraduates from around the world spend eight weeks at the John Innes Centre, partnering with fellow Norwich Research Park institutes The Sainsbury Laboratory and the Earlham Institute. The 2027 school runs from 28 June to 20 August 2027, and the application deadline is 15 January 2027. Students experience plant and microbial science in a laboratory project and gain insight into research across microbiology, cell biology, biochemistry, chemistry, genetics, molecular biology and computational and mathematical biology.\n\nAccommodation and a stipend or contribution to living costs are provided; the page does not state the amount. One afternoon each week is given to training events such as science communication, programming, field studies and presentation skills, and the programme ends with a two-day conference on the North Norfolk coast where students present their work. The 2027 project list is published on the page, grouped by research area with the senior scientist for each project, and applicants choose from those projects.\n\nThe FAQ says the school is for undergraduates in the middle year or years of their degree (not their first or final year) and that participants must be present for the whole eight weeks, with a good understanding of spoken and written English. The application-site FAQ, which may describe earlier years, adds that the programme is open to undergraduates worldwide, that selection uses the personal statement, CV and referee's supporting statement, and that help with travel and visas is available for students from outside the EU after acceptance.",
    orginfo="The John Innes Centre is an independent research institute in Norwich, England, working on plant and microbial science. It runs the summer school with The Sainsbury Laboratory and the Earlham Institute on Norwich Research Park.",
    elig=["You must be an undergraduate in the middle year or years of your degree; first-year and final-year students are not eligible.", "You must be able to attend all eight weeks, 28 June to 20 August 2027.", "You need a good understanding of spoken and written English.", "The application-site FAQ says the programme is open to undergraduates worldwide, and that medical students are not eligible.", "You choose projects from the published 2027 project list."],
    docs=["The online application form on the John Innes application site.", "A personal statement and CV, and a referee's supporting statement, according to the application-site FAQ (which may describe earlier years)."],
    how=["Read the 2027 project list and the FAQs on the John Innes Centre page.", "Complete the online application, choosing projects from the list, before 15 January 2027.", "Ask your referee to submit the supporting statement; selected students are then helped with travel and visa arrangements."],
    dates="- Application deadline: 15 January 2027\n- Summer school: 28 June to 20 August 2027",
    lang="A good understanding of spoken and written English is essential, especially for laboratory health and safety.",
    dnote="The John Innes Centre gives 15 January 2027 as the application deadline for the 2027 summer school.",
    notes="Dates, deadline, benefits, project list and eligibility read on the official John Innes Centre summer school and FAQ pages on 13 Dec 2026. The stipend amount is not stated. Some details come from the application-site FAQ, which may describe earlier years.",
    mt="John Innes Centre Summer School 2027 Norwich Stipend",
    md="Eight-week funded plant science summer school at the John Innes Centre, Norwich, 28 June to 20 August 2027. Deadline: 15 January 2027.",
    tips=["First-year and final-year undergraduates are not eligible.", "You must be present for all eight weeks.", "Choose projects from the published 2027 list; the stipend amount is not stated."],
    qa=[("Can Pakistani students apply?", "The programme is open to undergraduates worldwide according to the application-site FAQ, if they are in the middle year or years of their degree."),
        ("Is it paid?", "Accommodation and a stipend or contribution to living costs are provided. The amount is not specified by the official source."),
        ("What is the deadline?", "15 January 2027."),
        ("When does it run?", "28 June to 20 August 2027."),
        ("Who is not eligible?", "First-year and final-year undergraduates, and medical students according to the application-site FAQ."),
        ("Is visa help available?", "The application-site FAQ says help with visas is available once you are accepted, and some travel costs can be supported for students from outside the EU.")],
    cycle="The John Innes Centre runs the summer school every year and publishes new project lists and dates.", deadline="2027-01-15"))

# ---------------------------------------------------------------- UN Secretariat
UNW = "https://www.un.org/en/academic-impact/work4un-un-interns"
items.append(intern(
    slug="united-nations-secretariat-internship-programme-new-york-geneva-vienna-unpaid",
    url=UNW, app_url="https://careers.un.org/",
    title="United Nations Secretariat Internship Programme (New York, Geneva, Vienna and Other Offices, Unpaid)",
    org="United Nations Secretariat", otype="other", cc="US", city="New York (headquarters); posts also in Geneva, Vienna and other offices",
    salary="Not remunerated. The page says UN interns are not paid and that travel, insurance, accommodation, living expenses and visas are the intern's or sponsor's responsibility.", salary_verified=1,
    summary="The UN Secretariat advertises unpaid internships year-round, mainly in New York, Geneva, Vienna and Nairobi, for graduate students, final-year bachelor's students and recent graduates. Each vacancy has its own closing date on the UN Careers portal.",
    overview="The United Nations internship programme is for current students and recent graduates who want first-hand experience of the Organization's work. Interns work with UN professionals, are exposed to high-level conferences and global campaigns and contribute to analytical work. Internships last for at least two months and can last as long as six months, and interns may earn academic credit depending on their university.\n\nApplicants must be enrolled in a Master's or PhD programme, be in the final year of a Bachelor's programme, or be within one year after graduating from a Bachelor's, Master's or PhD programme. They must be proficient in English or French and must not be a child or sibling of a UN Secretariat staff member. The page states that UN interns are not paid and that all costs of travel, insurance, accommodation, living expenses, visas and global medical insurance are for the intern or the sponsoring institution.\n\nInternship vacancies are published year-round on the Job Openings page of the United Nations Careers website. Major locations include New York, Geneva, Vienna, Nairobi, Addis Ababa, Bangkok, Beirut and Santiago, plus UN sub-regional offices. All applications go through Inspira, the UN human resources system, and each vacancy has its own deadline.",
    orginfo="The United Nations Secretariat is the administrative arm of the United Nations, headquartered in New York with offices in Geneva, Vienna, Nairobi and elsewhere.",
    elig=["You must be enrolled in a Master's or PhD programme, in the final year of a Bachelor's programme, or within one year after graduating from a Bachelor's, Master's or PhD.", "You must be proficient in English or French.", "You must not be a child or sibling of a UN Secretariat staff member.", "The page names no nationality restriction. Visas and costs are your responsibility."],
    docs=["An online application through Inspira, the UN staff selection system.", "The page does not list further documents. Not specified by the official source."],
    how=["Search internship vacancies on the Job Openings page of the United Nations Careers website.", "Create a profile and apply through Inspira before the closing date shown on the vacancy.", "If selected, arrange your own visa, insurance, travel and accommodation."],
    dates="- Application deadline: set in each internship vacancy on the UN Careers portal\n- Duration: at least two months, up to six months",
    lang="Proficiency in English or French is required.",
    dnote="The UN publishes internship vacancies year-round, each with its own closing date on the UN Careers portal; the programme page gives no single deadline.",
    notes="Eligibility, duration, unpaid status, locations and the Inspira application route read on the official United Nations Academic Impact page on 13 Dec 2026. The UN Careers portal and the UN internship FAQ could not be read by the research tool, so vacancy dates are not listed.",
    mt="UN Secretariat Internship Programme Unpaid NY Geneva Vienna",
    md="Unpaid UN Secretariat internships of 2 to 6 months in New York, Geneva, Vienna and other offices. Apply through Inspira; vacancies are posted year-round.",
    tips=["UN interns are not paid, so plan visa, insurance and living costs before applying.", "Check each vacancy on the UN Careers portal for its own deadline.", "You can apply to more than one vacancy; read each posting's requirements."],
    qa=[("Can Pakistani students apply?", "The page names no nationality restriction. Applicants must meet the study-status and language criteria, and are responsible for their own visa."),
        ("Is the internship paid?", "No. The page says UN interns are not paid."),
        ("How long is it?", "At least two months and up to six months."),
        ("Where do I apply?", "Through Inspira, the UN human resources system, following the Job Openings page of the UN Careers website."),
        ("Who is eligible?", "Master's or PhD students, final-year Bachelor's students, and graduates within one year of graduating, who are proficient in English or French."),
        ("When is the deadline?", "Each vacancy has its own closing date; the programme page gives no single deadline.")],
    cycle="The UN Secretariat advertises internship vacancies year-round."))

# ---------------------------------------------------------------- UN language services
DG = "https://www.un.org/dgacm/en/content/internships"
items.append(intern(
    slug="united-nations-language-services-internships-dgacm-unpaid-two-months",
    url=DG, app_url=DG,
    title="United Nations Language Services Internships (Department for General Assembly and Conference Management, Unpaid)",
    org="United Nations, Department for General Assembly and Conference Management (DGACM)", otype="other", cc="US", city="New York (locations vary by posting)",
    salary="Not remunerated. The page says internships in a United Nations language service are unpaid.", salary_verified=1,
    summary="UN language services offer two-month internships to university students and recent graduates with the right language combinations. Openings are usually organised in January-February and July-August and advertised at least three months ahead on the UN Careers portal.",
    overview="Many of the United Nations language services offer internships to university students and recent graduates with the desired language combinations and academic background. Interns gain first-hand experience of the UN's work and of language professionals' work, with hands-on knowledge of a particular area of expertise. Language internships usually last two months and, like all internships at the United Nations, are unpaid. The page says the number of openings is extremely limited and selection is highly competitive.\n\nApplicants must be enrolled in a graduate programme, be in the final academic year of a first university degree, or have graduated with a university degree and start within one year of graduating. They must also usually have an excellent command of at least two official UN languages other than their main language. Language internships are listed under separate openings for each official language: Arabic, Chinese, English, French, Russian or Spanish.\n\nInternships are usually organised in January-February and July-August each year and are advertised at least three months in advance on the United Nations Careers portal under the Internship category, Public Information and Conference Management job network, Language job family. You register in Inspira and submit a cover note and Personal History Profile with three references; incomplete applications are not reviewed.",
    orginfo="The Department for General Assembly and Conference Management (DGACM) provides conference and language services to the United Nations, including translation, interpretation and editing.",
    elig=["You must be enrolled in a graduate programme, be in the final year of a first university degree, or have graduated and start within one year of graduating.", "You usually need an excellent command of at least two official UN languages other than your main language.", "Openings are listed by official language: Arabic, Chinese, English, French, Russian or Spanish.", "Applications must be in English or French unless a posting sets a specific task in another language.", "The page names no nationality restriction. Internships are unpaid."],
    docs=["A cover note or letter stating your degree, graduation date, IT skills and reasons for your interest.", "A Personal History Profile in Inspira with all past work experience, IT skills and three references."],
    how=["Search the UN Careers portal with Category: Internship, Job Network: Public Information and Conference Management and Job Family: Language.", "Register and create a profile in Inspira.", "Submit the cover note and Personal History Profile before the deadline shown on the opening."],
    dates="- Internships usually run: January-February and July-August\n- Openings advertised: at least three months in advance\n- Application deadline: set in each opening on the UN Careers portal",
    lang="An excellent command of at least two official UN languages other than your main language is usually required. Applications are submitted in English or French.",
    dnote="Each language internship opening on the UN Careers portal has its own deadline; the DGACM page gives no single deadline.",
    notes="Eligibility, language requirements, timing, unpaid status and application steps read on the official DGACM internships page on 13 Dec 2026. Locations are not named on the page; each posting shows its location.",
    mt="UN Language Services Internships DGACM Unpaid 2 Months",
    md="Unpaid two-month UN language internships in six official languages. Openings are posted on the UN Careers portal ahead of January and July starts.",
    tips=["Check the exact language combination in each opening before applying.", "Internships are unpaid, so plan visa and living costs.", "Look for new openings at least three months before a January or July start."],
    qa=[("Can Pakistani students apply?", "The page names no nationality restriction, but applicants usually need an excellent command of at least two UN official languages other than their main language."),
        ("Is it paid?", "No. Internships in a United Nations language service are unpaid."),
        ("How long is it?", "Language internships usually last two months."),
        ("When are internships held?", "Usually January-February and July-August, advertised at least three months ahead."),
        ("How do I apply?", "Create a profile in Inspira and submit a cover note and Personal History Profile for a posted opening."),
        ("Which languages are covered?", "Arabic, Chinese, English, French, Russian and Spanish.")],
    cycle="Language internships are advertised ahead of each January-February and July-August round."))

# ---------------------------------------------------------------- WBG Pioneers
WB = "https://www.worldbank.org/ext/en/careers/talent-programs/wbg-pioneers"
items.append(intern(
    slug="world-bank-group-pioneers-internship-program-washington-paid",
    url=WB, app_url="https://worldbankgroup.csod.com/ux/ats/careersite/1/home?c=worldbankgroup",
    title="World Bank Group Pioneers Internship Program (Paid, Washington, DC and Country Offices)",
    org="World Bank Group", otype="other", cc="US", city="Washington, DC (and country offices worldwide)",
    salary="", salary_verified=0,
    summary="WBG Pioneers is the World Bank Group's paid internship program for final-year undergraduate and postgraduate students, with cycles in January-February and July-August. Applicants must be citizens of a WBG member country and fluent in English.",
    overview="WBG Pioneers is the World Bank Group's internship program for undergraduate and postgraduate students, offering structured learning and practical experience on real project assignments. The page says participants contribute to ongoing World Bank Group workstreams, work across technical and corporate functions, collaborate with teams in Washington, DC and country offices worldwide, and receive mentoring. Areas include investment and portfolio management, human development (public health, education, nutrition and population), social sciences, urban planning, natural resources management, private sector development and corporate support.\n\nThe program is paid: the page says participants earn a competitive hourly salary, without stating the rate. It lists a Spring/Summer cycle (January-February) and a Winter/Fall cycle (July-August); the page does not say whether these are application windows or start months. Student tracks are Undergraduate (final-year student) and Postgraduate (currently pursuing a master's degree or PhD).\n\nRequirements listed are fluency in English, between 0 and 6 years of professional experience, citizenship of a World Bank Group member country and commitment to the Group's mission and values. Applicants submit a resume (maximum 2 pages), a cover letter (maximum 1 page) and proof of eligibility such as transcripts or an enrolment letter, and may apply for a maximum of three positions. No-fee internships also need an official university letter.",
    orginfo="The World Bank Group is an international financial institution headquartered in Washington, DC, with offices around the world.",
    elig=["You must be a final-year undergraduate, or a student pursuing a master's degree or PhD.", "You must be a citizen of a World Bank Group member country; the page does not list the countries.", "You need fluency in English and between 0 and 6 years of professional experience.", "You must show commitment to the World Bank Group's mission and values.", "You may apply for a maximum of three positions."],
    docs=["A resume of no more than 2 pages highlighting academic and professional experience.", "A cover letter of no more than 1 page.", "Proof of eligibility: transcripts or an enrolment letter confirming your educational track.", "For no-fee internships only, an official university letter confirming the internship meets academic requirements or that you receive a university stipend."],
    how=["Open the World Bank Group careers site and search open internship positions.", "Apply to up to three positions with your resume, cover letter and proof of eligibility.", "Join the Talent Network to hear about future cycles."],
    dates="- Spring/Summer cycle: January-February (as listed on the page)\n- Winter/Fall cycle: July-August (as listed on the page)\n- Application deadline: set in each posting on the World Bank Group careers site",
    lang="Fluency in English is required.",
    dnote="The page lists a January-February and a July-August cycle without application dates; each posting on the careers site has its own deadline.",
    notes="Program description, eligibility, cycles and application materials read on the official World Bank Group WBG Pioneers page on 13 Dec 2026. The hourly rate, application windows and member-country list are not stated on the page. The careers site that holds postings could not be read by the research tool.",
    mt="World Bank Group Pioneers Paid Internship Program",
    md="Paid World Bank Group internship for final-year undergraduate and master's or PhD students from member countries. Cycles: January and July.",
    tips=["The page limits you to three applications, so choose positions carefully.", "Citizenship of a World Bank Group member country is required.", "Keep the resume to two pages and the cover letter to one page."],
    qa=[("Can Pakistani students apply?", "Applicants must be citizens of a World Bank Group member country. The page does not list the countries, so check the postings."),
        ("Is it paid?", "Yes. The page says participants earn a competitive hourly salary; the rate is not stated."),
        ("Who can apply?", "Final-year undergraduates, and students pursuing a master's degree or PhD, with 0 to 6 years of experience."),
        ("When are the cycles?", "A Spring/Summer cycle in January-February and a Winter/Fall cycle in July-August."),
        ("How many positions can I apply for?", "A maximum of three."),
        ("Where is it based?", "Washington, DC and country offices worldwide.")],
    cycle="The World Bank Group runs WBG Pioneers in two cycles each year."))

for it in items:
    assert it["verification_status"] == "verified"
out = pathlib.Path(__file__).with_name("batch16.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
