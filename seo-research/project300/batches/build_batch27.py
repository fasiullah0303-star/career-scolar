#!/usr/bin/env python3
"""Batch 27: research and UN internships (WashU McKelvey, Cold Spring Harbor Laboratory, CWI Amsterdam, UNICRI, IRMCT)
read on official pages on 13 Dec 2026.
Run: python3 build_batch27.py -> writes batch27.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, schol, intern, VISA

items = []

# ================================================================ WashU McKelvey
items.append(intern(
    slug="washu-mckelvey-international-student-research-internship-summer-2027",
    url="https://engineering.washu.edu/academics/undergraduate-research/international-student-research-internship-program.html",
    app_url="https://gradadmit.wustl.edu/apply/",
    title="WashU McKelvey International Student Research Internship, St. Louis (Summer 2027; Applications Close 18 January 2027)",
    org="Washington University in St. Louis, McKelvey School of Engineering", otype="university", cc="US", city="St. Louis, Missouri",
    salary="USD 3,000 stipend for a 10-week internship, plus free on-campus housing and public transport passes in St. Louis. Interns pay for international health insurance, round-trip airfare, visa fees, food and incidentals.",
    salary_verified=1,
    summary="Washington University's McKelvey School of Engineering hosts international bachelor's students for a funded 10-week summer 2027 research internship with a small set of listed faculty. It pays a USD 3,000 stipend and housing. Applications close 18 January 2027.",
    overview=("The International Student Research Internship Program is designed for students currently enrolled at an international university to take part in engineering research at Washington University in St. Louis during the summer months, May through August. Interns conduct independent research on projects led by faculty, work closely with faculty, postdocs and graduate students, join weekly lectures and learning lunches, attend workshops on the graduate school application process and take part in social events and field trips around St. Louis.\n\n"
              "Positions for summer 2027 are limited to a small number of participating McKelvey faculty, and applications are accepted only for a position with the faculty and labs listed on the page: Hong Chen (medical ultrasound), Song Hu (in vivo optical imaging and fibre devices), Abhinav Jha (computational imaging), Rohit Pappu (intrinsically disordered proteins and biomolecular condensates), Barani Raman (olfactory coding), Vijay Ramani (electrochemical energy technologies), Srikanth Singamaneni (organic and plasmonic nanomaterials), Francisco Lagunas Vargas (scanning transmission electron microscopy), Joshua Yuan (biopolymers, electrocatalysis and synthetic biology), Fuzhong Zhang (synthetic biology tools) and Chao Zhou (biomedical optical imaging devices). Several of them ask for specific backgrounds, so read each lab description before applying.\n\n"
              "Applications are welcome from students who are enrolled full-time in a bachelor's degree programme at an international university in their penultimate year, have adequate training in the subject area and strong motivation for research, and are not US citizens or US permanent residents. Applications must be received by 18 January 2027. Virtual interviews may be held to assess English communication skills and academic preparation. Based on a 10-week internship, the School funds a USD 3,000 stipend, free on-campus housing (or off-campus housing if the dates do not match) and public transport passes; interns buy mandatory international health insurance and pay their own airfare, visa fees, food and incidentals. Once selected, the School and the Office of International Students and Scholars help interns obtain the DS-2019 form and a J-1 intern visa."),
    orginfo="Washington University in St. Louis is a private research university in Missouri, United States; the McKelvey School of Engineering is its engineering school.",
    elig=["You must be enrolled full-time in a bachelor's degree programme at an international university, in your penultimate year of undergraduate study.",
          "You need adequate training and background in the subject area of the internship, and strong motivation and interest in research.",
          "You must not be a US citizen or a permanent resident of the United States.",
          "You can apply only for a position with one of the participating faculty and labs listed on the page for summer 2027.",
          "You need an English language proficiency score; the page points to the university's international office page on accepted tests, minimum scores and exemptions for J-1 visitors.",
          "Visa: selected interns are helped to obtain the DS-2019 and a J-1 intern visa and must pay the visa fees."],
    docs=["A resume of no more than two pages.", "A personal statement of no more than one page covering your interests, objectives for the summer, background and preparation.", "An unofficial transcript.",
          "One or two letters of reference; one is required and must come from a professor at your current institution.", "An English language proficiency score."],
    how=["Read the list of participating faculty and choose the lab whose project and required background fit you.",
         "Open the application link on the programme page and create your application.",
         "Upload your resume, personal statement, unofficial transcript, language score and reference letters.",
         "Submit all materials by 18 January 2027.",
         "If shortlisted, you may be invited to a virtual interview about your English communication and academic preparation.",
         "If selected, complete the DS-2019 and J-1 intern visa process with the help of the School and the international office, and buy health insurance and flights."],
    dates="- 18 January 2027: all application materials due\n- Summer 2027 (May through August): internship period, 10 weeks\n- Notification date: Not specified by the official source.",
    lang="An English language proficiency score is required; accepted tests, minimum scores and exemptions for J-1 visitors are on the university's international office page.",
    dnote="Applications must be received by 18 January 2027; the page gives no notification date.",
    notes="Programme description, participating faculty, eligibility, application materials, 18 January 2027 deadline, funding and visa support read on the official WashU McKelvey International Student Research Internship Program page on 13 Dec 2026. The application link on that page leads to the university's graduate admissions application portal; the page does not state the application fee or the notification date.",
    mt="WashU International Student Research Internship 2027",
    md="Funded 10-week summer 2027 research internship at WashU McKelvey Engineering for international bachelor's students. Apply by 18 January 2027.",
    deadline="2027-01-18",
    tips=["Applications are accepted only for the listed faculty: choose a lab whose description matches your training and mention it in your statement.",
          "You must be in your penultimate bachelor's year, so check your enrolment year against the 2027 summer dates.",
          "One reference must come from a professor at your current institution, so ask early.",
          "Check the university's English proficiency page for accepted tests and J-1 exemptions before you apply.",
          "The stipend covers part of the cost: budget for international health insurance, airfare, visa fees and food."],
    qa=[("When is the deadline?", "Applications must be received by 18 January 2027."),
        ("Is the internship paid?", "Yes. Based on a 10-week internship, the School funds a USD 3,000 stipend, free on-campus housing and public transport passes; interns pay for health insurance, airfare, visa fees, food and incidentals."),
        ("Who is eligible?", "Full-time bachelor's students in their penultimate year at an international university, with adequate training and strong research motivation, who are not US citizens or permanent residents."),
        ("Can students from Pakistan apply?", "The page welcomes students from international universities and excludes only US citizens and permanent residents; it sets no country list."),
        ("Which labs can I apply to?", "Only the participating faculty listed on the page for summer 2027, in areas such as imaging, nanomaterials, synthetic biology, protein biophysics and energy technology."),
        ("What visa do interns get?", "The School and the international office help selected interns obtain a DS-2019 form and a J-1 intern visa; interns pay the visa fees.")],
    cycle="The programme runs each summer; the page lists the 2027 faculty and the 18 January 2027 deadline.",
    ))

# ================================================================ CSHL URP
items.append(intern(
    slug="cold-spring-harbor-laboratory-undergraduate-research-program-summer-2027",
    url="https://www.cshl.edu/education/undergraduate-research-program/",
    app_url="https://cshl.embark.com/apply/urp2027",
    title="Cold Spring Harbor Laboratory Undergraduate Research Program 2027: Paid Summer Research (Applications Close 15 January 2027)",
    org="Cold Spring Harbor Laboratory (CSHL)", otype="other", cc="US", city="Cold Spring Harbor, New York",
    salary="USD 7,000 stipend; room and board are covered.",
    salary_verified=1,
    summary="Cold Spring Harbor Laboratory takes about 20 undergraduate sophomores and juniors for a paid summer 2027 research programme on Long Island, with a USD 7,000 stipend plus room and board. Foreign applicants must be at a US college or a partner university. Closes 15 January 2027.",
    overview=("The Undergraduate Research Program at Cold Spring Harbor Laboratory gives undergraduate scientists the chance to carry out first-rate research. Participants work on an ongoing project in one of the Laboratory's labs, with research areas including molecular biology and cancer, genetics and genomics, plant biology and quantitative biology. The page says about 20 students come to the Laboratory each summer, and the 2027 programme runs from Monday 7 June to Saturday 7 August. Besides lab work, participants attend workshops (for example on Python programming), seminars on research topics, responsible conduct of research and career development, and present two research talks to the whole scientific community; they also prepare a research abstract and scientific report.\n\n"
              "Current sophomores and juniors, or the equivalent, are eligible, and students must be returning to an undergraduate programme after the summer; first-year students are considered only in exceptional cases with prior independent research experience. The page says students of any nationality are eligible, but it also states that foreign students are eligible only if they are currently enrolled full-time at a US college or university on a student visa or, in limited cases, if they attend a foreign university that has a pre-existing agreement with the Laboratory. There is no minimum GPA, though successful applicants generally have around 3.5 or higher in science and math courses, and TOEFL or IELTS scores are not required.\n\n"
              "Students receive a stipend of USD 7,000, and room and board are covered; participants live in cabins on the campus and eat in the Blackford Dining Hall. Applications must be submitted online by 15 January at 11:59 pm Pacific time, including two recommendation letters from professors, and late applications are not reviewed. Notification of application status is sent by the end of March."),
    orginfo="Cold Spring Harbor Laboratory is a private non-profit research and education institution on Long Island, New York, United States.",
    elig=["You must be a current sophomore or junior (or the equivalent) returning to an undergraduate programme after the summer; first-year students only in exceptional cases with prior independent research experience.",
          "The page says students of any nationality are eligible.",
          "Foreign students are eligible only if currently enrolled full-time at a US college or university on a student visa, or in limited cases if they attend a foreign university with a pre-existing agreement with the Laboratory.",
          "You should have a strong academic background in a science; engineering, chemistry, computer science, maths or physics students are also encouraged to apply.",
          "There is no minimum GPA, but successful applicants generally have about 3.5 or higher in science and maths courses.",
          "TOEFL or IELTS scores are not required."],
    docs=["The online application form with a personal statement of no more than 500 words covering your career interests, how the programme helps your goals, and your research experience and activities.",
          "Two recommendation letters from professors, preferably in maths or science, uploaded online by your referees by the deadline; no more than two are accepted.",
          "A grade summary on a 4.0 scale; official transcripts are not required."],
    how=["Check that you will be a sophomore or junior this academic year and that your enrolment meets the rules for foreign students.",
         "Complete the online application and write your personal statement of 500 words or fewer.",
         "Ask two professors to upload recommendation letters well before the deadline; letters are not accepted after it.",
         "Submit your application by 15 January 2027, 11:59 pm Pacific time.",
         "Wait for notification of application status, sent by the end of March."],
    dates="- 15 January 2027, 11:59 pm Pacific time: application and recommendation letters due\n- End of March 2027: notification of application status\n- 7 June to 7 August 2027: programme dates",
    lang="TOEFL or IELTS scores are not required for the programme.",
    dnote="Applications, including recommendation letters, are due 15 January 2027 at 11:59 pm Pacific time (16 January 2027, 07:59 UTC); late applications are not reviewed.",
    notes="Programme dates, eligibility (including the rules for foreign students), application materials, deadline, stipend and housing read on the official CSHL Undergraduate Research Program page on 13 Dec 2026. The page states both that students of any nationality are eligible and that foreign students must be enrolled at a US college on a student visa (or at a partner foreign university in limited cases); both statements are repeated on the listing.",
    mt="CSHL Undergraduate Research Program 2027 Summer Stipend",
    md="Paid summer 2027 research at Cold Spring Harbor Laboratory with a USD 7,000 stipend, room and board. Apply by 15 January 2027.",
    deadline="2027-01-15",
    tips=["Foreign students: check that you attend a US college on a student visa (or a partner university) before applying, because that is how the page limits eligibility.",
          "Referees need time: the page says most need at least a month and letters are not accepted after the deadline.",
          "The deadline is 11:59 pm Pacific time, which is 07:59 UTC on 16 January.",
          "Look at the faculty research areas and name a few labs of interest in your personal statement.",
          "You must be returning to your undergraduate degree after the summer."],
    qa=[("When is the deadline?", "15 January 2027 at 11:59 pm Pacific time (16 January 2027, 07:59 UTC); late applications are not reviewed."),
        ("Is it paid?", "Yes. Students receive a stipend of USD 7,000, and room and board are covered."),
        ("Can international students apply?", "The page says students of any nationality are eligible, but foreign students must currently be enrolled full-time at a US college or university on a student visa, or in limited cases at a foreign university with a pre-existing agreement with the Laboratory."),
        ("Do I need IELTS or TOEFL?", "No. The page says TOEFL or IELTS scores are not required."),
        ("Who can apply by year of study?", "Current sophomores and juniors, or the equivalent, who return to an undergraduate programme after the summer."),
        ("When are results announced?", "Notification of application status is sent by the end of March 2027.")],
    cycle="The programme runs every summer with a January application deadline; the 2027 programme runs from 7 June to 7 August.",
    ))

# ================================================================ CWI Amsterdam
items.append(intern(
    slug="cwi-amsterdam-research-internship-programme-for-phd-students",
    url="https://www.cwi.nl/en/jobs/internships-for-phd-students-mfx/",
    title="CWI Amsterdam Research Internship for PhD Students in Mathematics and Computer Science (Up to Three Months, EUR 1,200 per Month)",
    org="Centrum Wiskunde & Informatica (CWI)", otype="other", cc="NL", city="Amsterdam",
    salary="Monthly stipend of EUR 1,200 for daily expenses; travel to Amsterdam is paid and accommodation (a small studio or equivalent) is arranged and covered by the programme.",
    salary_verified=1,
    summary="CWI, the Dutch national institute for mathematics and computer science, hosts PhD students from universities outside the Netherlands for internships of up to three months. It pays travel, covers accommodation and gives EUR 1,200 a month. Applications go to a host researcher.",
    overview=("CWI describes its internship as an opportunity to work with leading researchers on the frontier of mathematics and computer science, in a stimulating and interdisciplinary environment that links fundamental research to applications in science, industry and society. The programme offers an internship of up to three months under the supervision of a CWI researcher who is willing to host you. The page says your travel to Amsterdam will be paid, your accommodation near CWI is fully arranged and covered by the programme (depending on availability a small studio apartment or equivalent), and you will receive a monthly stipend of EUR 1,200 to help cover daily expenses.\n\n"
              "CWI is looking for motivated mathematics and computer science students who are in a sufficiently advanced phase of their PhD studies, and you must be enrolled in a PhD programme outside the Netherlands. The page strongly encourages women, people of colour, LGBTQIA+ individuals, people with disabilities and members of other under-recognised groups to apply.\n\n"
              "An application starts with contacting a CWI researcher to act as your host: you identify a suitable host by browsing the research groups on the CWI website, outline the topic you want to pursue and why you want to pursue it with that person at CWI, and include your CV and possibly a letter of reference from your own PhD supervisor. The page states no application deadline or cycle, so the listing is rolling. Depending on your nationality you may need a visa to enter the Netherlands, and the page warns that the process can be long, so plan the timing of the internship accordingly."),
    orginfo="Centrum Wiskunde & Informatica is the Dutch national research institute for mathematics and computer science, located in Amsterdam, the Netherlands.",
    elig=["You must be enrolled in a PhD programme outside the Netherlands.",
          "You should be in a sufficiently advanced phase of your PhD studies, in mathematics or computer science.",
          "A CWI researcher must be willing to host you before you apply, because the application begins by contacting a host.",
          "Visa: depending on your nationality you may need a visa for the Netherlands; the embassy in your country of residence can guide you, and processing can take long.",
          "Nationality: the page names no restriction."],
    docs=["A brief outline of the topic you would like to collaborate on, sent to a potential host at CWI.", "Your CV.", "Optionally, a letter of reference from your own PhD supervisor."],
    how=["Browse the CWI research groups and find a researcher whose work matches your topic.",
         "Email that researcher a brief outline of what you would like to collaborate on, say why you want to do it with them at CWI, and attach your CV and, if you can, a reference letter from your PhD supervisor.",
         "If the host agrees, coordinate the internship with CWI; questions can go to the internship mailbox given on the page.",
         "Start the visa process early if your nationality requires one."],
    dates="- Applications: contact a host at any time; the page gives no deadline\n- Duration: up to three months",
    lang="Not specified by the official source.",
    dnote="Rolling: the page gives no deadline; every application begins by contacting a CWI researcher who is willing to host you.",
    notes="Programme offer, eligibility, application route and visa note read on the official CWI Internships for PhD students page on 13 Dec 2026. The page does not state an application deadline, language requirements or the number of places.",
    mt="CWI Amsterdam Research Internship for PhD Students",
    md="Up to three months at CWI Amsterdam for PhD students enrolled outside the Netherlands: EUR 1,200 monthly stipend, travel and housing paid.",
    tips=["Find your host first: the programme works only if a CWI researcher agrees to supervise you.",
          "Explain in the email why you want this topic with this researcher at CWI, not only what the topic is.",
          "Check your visa needs early because processing may take long depending on your nationality.",
          "The programme is for PhD students: master's students are not covered by this page.",
          "A reference from your own PhD supervisor may strengthen your application."],
    qa=[("Is the CWI internship paid?", "Yes. CWI pays your travel to Amsterdam, arranges and covers your accommodation, and gives a monthly stipend of EUR 1,200."),
        ("Who is eligible?", "Mathematics and computer science students in a sufficiently advanced phase of their PhD, enrolled in a PhD programme outside the Netherlands."),
        ("How long is the internship?", "Up to three months."),
        ("How do I apply?", "Contact a CWI researcher who could host you, outline your proposed topic, and include your CV and possibly a reference letter from your PhD supervisor."),
        ("Is there a deadline?", "The page gives none, so the listing is rolling."),
        ("Can Pakistani PhD students apply?", "The page names no nationality restriction, but you may need a visa, which the page says can take a long time.")],
    cycle="The page describes a standing programme with no application cycle.",
    ))

# ================================================================ UNICRI
items.append(intern(
    slug="unicri-internship-programme-united-nations-crime-and-justice-research-institute",
    url="https://unicri.org/institute/join_us/jobs/internships",
    app_url="https://www.unicri.org/institute/join_us/jobs/vacancies/",
    title="UNICRI Internship Programme: Unpaid Two to Six Month Internships at the UN Interregional Crime and Justice Research Institute",
    org="United Nations Interregional Crime and Justice Research Institute (UNICRI)", otype="other", cc="IT", city="Rome",
    salary="UN interns are not paid. Travel, insurance, accommodation, visas and living expenses are borne by the intern or the sponsoring institution.",
    salary_verified=1,
    summary="UNICRI accepts unpaid interns on an ad hoc basis through open vacancies on the UN Careers portal. You must be in or have finished graduate school, or be in the final year of a first degree. Internships last two to six months, full time, and can be hybrid.",
    overview=("The United Nations Interregional Crime and Justice Research Institute accepts unpaid interns on an ad hoc basis. The purpose of its programme is to give students from diverse academic backgrounds an educational experience through practical work assignments in the international environment of the United Nations, while the Institute benefits from the assistance of qualified students in various fields. Fields of study may include international relations, international law, social and political sciences, psychology, economics and public administration.\n\n"
              "At the time of application you must be enrolled in or have completed a graduate programme (a second university degree or equivalent, or higher) or be enrolled in or have completed the final academic year of a first university degree programme (minimum bachelor's level or equivalent). Children and siblings of United Nations staff members are not eligible. The minimum duration is two months, which may be extended to a maximum of six, and the programme is full time, five days a week under the supervision of an experienced staff member. The work is done on the premises of the assigned office or remotely or hybrid: the open vacancy read on 13 December 2026, for example, was a hybrid Public Information Intern post with premises in Rome.\n\n"
              "Applications are submitted exclusively through the UN Careers portal, where you must create an Inspira profile, and no applications are accepted after the deadline stated in each internship vacancy. You must be fluent in English or French, hold valid major medical insurance and a medical certificate, and obtain your own visa. UN interns receive no salary or emoluments, and the programme is not meant to lead to employment: interns cannot apply for Professional-category posts in the UN Secretariat for six months after the internship."),
    orginfo="The United Nations Interregional Crime and Justice Research Institute is a United Nations research and training institute on crime prevention and justice.",
    elig=["You must be enrolled in or have completed a graduate programme, or be enrolled in or have completed the final academic year of a first university degree programme.",
          "You must be fluent in at least one of English or French; other UN official languages are an asset.",
          "You must not be a child or sibling of a United Nations staff member.",
          "You must provide proof of valid major medical insurance and a medical certificate of good health.",
          "You must obtain your own visa in your nationality or residence country; the page sets no nationality restriction."],
    docs="Not specified by the official source on the programme page; each internship vacancy states the documents it needs, and applications go through your UN Careers portal profile.",
    how=["Check the UNICRI vacancies page for an open internship and note its deadline.",
         "Create a profile in the UN recruitment portal (Inspira) at careers.un.org.",
         "Apply to the internship vacancy before its deadline; late applications are not accepted.",
         "Confirm your registration and application through the two confirmation emails.",
         "If selected, provide health insurance proof and a medical certificate, and arrange your visa, travel and accommodation."],
    dates="- Applications: through internship vacancies, each with its own deadline on the UN Careers portal\n- Duration: minimum two months, up to six months, full time",
    lang="Fluency in English or French; knowledge of other UN official languages is an asset.",
    dnote="Rolling: UNICRI accepts interns on an ad hoc basis; each vacancy on the UN Careers portal carries its own deadline.",
    notes="Eligibility, duration, costs, languages and application procedure read on the official UNICRI Internship Programme page on 13 Dec 2026, and the vacancies page (which listed a hybrid Public Information Intern post with Rome premises, deadline 13 December 2026) was read the same day. The page does not state a stipend or the number of places.",
    mt="UNICRI Internship Programme | Unpaid UN Internships",
    md="Unpaid two to six month UN internships at UNICRI for graduate and final-year students. Apply through open vacancies on the UN Careers portal.",
    tips=["Check the vacancies page often: internship posts are advertised one at a time, each with its own deadline.",
          "Create your Inspira profile before a vacancy opens so you can apply the day it is posted.",
          "Budget for the whole stay: UN interns are not paid and cover their own costs.",
          "Check whether a vacancy is hybrid or on site, because that changes your visa and travel needs.",
          "You cannot apply for Professional-level UN Secretariat posts for six months after the internship."],
    qa=[("Is the UNICRI internship paid?", "No. The page says UN interns are not paid and that travel, insurance, accommodation, visas and living costs are borne by the intern or sponsoring institution."),
        ("Who can apply?", "People enrolled in or who have completed a graduate programme, or the final year of a first degree, who are fluent in English or French."),
        ("How long does an internship last?", "At least two months and up to six months, full time."),
        ("How do I apply?", "Through the UN Careers portal with an Inspira profile, to an open internship vacancy."),
        ("Is there a deadline?", "Each vacancy has its own deadline and no applications are accepted after it."),
        ("Can I work remotely?", "The page says the work may be on the office premises, remote or hybrid, depending on the vacancy.")],
    cycle="The page describes a standing programme; internships follow individual vacancies.",
    ))

# ================================================================ IRMCT
items.append(intern(
    slug="irmct-internship-programme-the-hague-united-nations-criminal-tribunals",
    url="https://www.irmct.org/en/recruitment/internship/internship-programme/progamme-guidelines",
    app_url="https://www.irmct.org/en/recruitment/internship/internship-programme/internship-postings",
    title="IRMCT Internship Programme, The Hague: Three to Six Month Legal and Non-Legal Internships at the UN Residual Mechanism for Criminal Tribunals",
    org="International Residual Mechanism for Criminal Tribunals (IRMCT)", otype="other", cc="NL", city="The Hague",
    salary="IRMCT cannot pay interns or reimburse expenses. A competitive Sir Richard May Trust award can part-fund internships for law students and recent graduates from developing countries; it does not cover the full cost.",
    salary_verified=1,
    summary="The UN Residual Mechanism for Criminal Tribunals offers unpaid three to six month legal and non-legal internships at its Hague and Arusha branches. Apply through Inspira to open postings, about six months before your start date. A trust may part-fund interns from developing countries.",
    overview=("The International Residual Mechanism for Criminal Tribunals, created by the UN Security Council in 2010 as the successor of the ICTY and ICTR, runs an internship programme at its branches in The Hague and Arusha. Legal internships, in the Office of the President or the Office of the Prosecutor, give insight into the work of an international judicial institution; non-legal internships are limited to the Registry, which covers areas such as court support services, victims and witnesses support, archives, external relations, human resources, procurement and administrative support. The number and nature of internships depends on the Mechanism's needs, so selection takes place on an ongoing basis, and internships generally last from three to six months.\n\n"
              "Applicants must be at least 18 and proficient in written and oral English (French and, for the branches, local languages are an asset). You should be enrolled in the final academic year of a first university degree, be enrolled in a graduate programme, or have graduated and be in the early stages of your career; there is no age limit. For legal internships the page prefers graduates specialising in international criminal law, public international law, international humanitarian law, human rights law or criminal law. You need sufficient financial means for living expenses and repatriation, health insurance and travel and third-party liability insurance.\n\n"
              "The Mechanism cannot remunerate interns or reimburse expenses. The Sir Richard May Trust runs a competitive awards round, generally in February and September, to help fund internships for law students and recent law graduates from developing countries who are interns or have been offered an internship at an international criminal tribunal, but the award will not fully support an awardee. All applications must be made through the UN Inspira portal to active vacancy notices; the Mechanism cannot accept applications by email, and you are advised to apply about six months before your proposed start date. The internship postings page showed no open vacancy when it was read on 13 December 2026."),
    orginfo="The International Residual Mechanism for Criminal Tribunals is a United Nations international court institution with branches in The Hague, Netherlands, and Arusha, Tanzania.",
    elig=["You must be at least 18 years old; there is no age limit.",
          "You must be enrolled in the final academic year of a first university degree, be enrolled in a graduate programme, or have graduated and be in the early stages of your career (proof of your degree is needed if selected).",
          "You must be proficient in written and oral English; French and other languages are an asset.",
          "You need enough funds for living expenses and repatriation, health insurance covering the internship plus one month, and travel and third-party liability insurance.",
          "You must be responsible for your own visa and travel documents; the Mechanism's internship office can give guidance and supporting documents.",
          "Children and siblings of United Nations staff members are not eligible.",
          "The page sets no nationality restriction."],
    docs=["A completed application in Inspira with every section filled in; incomplete applications are not considered.", "Where the vacancy requires them: two letters of recommendation, university transcripts including courses and grades, and a written work sample of no more than ten pages.",
          "The Preference and Availability form and the Intern Acceptance and Undertaking form, where requested."],
    how=["Read the programme guidelines and the legal or non-legal internship page that matches your studies.",
         "Check the internship postings page for an active vacancy in The Hague or Arusha and read its notice carefully.",
         "Apply through the UN Inspira portal, completing every section and indicating your preferred internship period at the start of your cover letter.",
         "Apply roughly six months before your preferred start date.",
         "If you are selected, arrange your visa, insurance and funds, and complete the acceptance and undertaking form."],
    dates="- Applications: ongoing, to active vacancy notices through the UN Inspira portal\n- Advised timing: about six months before the proposed start date\n- Duration: three months minimum, six months maximum\n- Sir Richard May Trust awards: generally decided in February and September",
    lang="Proficiency in written and oral English is required; French and other languages are an asset.",
    dnote="Rolling: selection is ongoing; apply to an active vacancy notice, about six months before your preferred start date. No vacancy was shown on the postings page when it was read on 13 December 2026.",
    notes="Programme guidelines, legal and non-legal internship pages, terms and conditions, Sir Richard May Trust page and the postings page read on the official IRMCT website on 13 Dec 2026. The Office of the Prosecutor page also carried an outdated COVID-19 vaccination note that is not repeated here. The postings page showed no open vacancy.",
    mt="IRMCT Internship Programme | The Hague Legal Internships",
    md="Unpaid three to six month legal and non-legal internships at the UN Residual Mechanism for Criminal Tribunals in The Hague. Apply through Inspira.",
    tips=["Apply about six months before your proposed start date, as the page advises.",
          "State your preferred internship period at the start of your cover letter and rank the sections if you apply to several.",
          "If you are from a developing country and studying law, look at the Sir Richard May Trust awards, decided generally in February and September.",
          "Every section of the Inspira application must be complete or it will not be considered.",
          "Budget for your own living costs, insurance and repatriation: the Mechanism cannot pay or reimburse you."],
    qa=[("Is the IRMCT internship paid?", "No. The Mechanism cannot remunerate interns or reimburse expenses, but the Sir Richard May Trust can part-fund law students and graduates from developing countries."),
        ("Who is eligible?", "Applicants aged 18 or over who are in the final year of a first degree, in a graduate programme, or recent graduates early in their careers, proficient in English."),
        ("How long are the internships?", "Generally three months minimum and six months maximum."),
        ("Where do I apply?", "Only through the UN Inspira portal to active vacancy notices; applications by email are not accepted."),
        ("When should I apply?", "About six months before your proposed starting date."),
        ("Are there non-law internships?", "Yes. Non-legal internships are limited to the Registry, which covers areas such as administration, archives, external relations and court support.")],
    cycle="The page describes a standing programme with ongoing selection; the Trust awards run twice a year.",
    ))

for it in items:
    assert it["verification_status"] == "verified"
    assert 20 <= len(it["meta_title"]) <= 60, (it["slug"], len(it["meta_title"]))
    assert 60 <= len(it["meta_description"]) <= 155, (it["slug"], len(it["meta_description"]))
    assert len(it["summary"]) <= 300, (it["slug"], "summary", len(it["summary"]))
    assert len(it.get("deadline_note") or "") <= 300, (it["slug"], "deadline_note", len(it.get("deadline_note") or ""))
    assert len(it.get("next_cycle_note") or "") <= 300, (it["slug"], "next_cycle_note")
    assert len(it.get("salary_text") or "") <= 600, (it["slug"], "salary_text")
    assert len(it.get("published_note") or "") <= 200, (it["slug"], "published_note")
out = pathlib.Path(__file__).with_name("batch27.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
