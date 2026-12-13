#!/usr/bin/env python3
"""Batch 08 of the 300-opportunity project: 3 University of Twente vacancies, DESY Summer Student Programme 2027, ISTA scientific internships.
Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch08.py -> writes batch08.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, VISA

items = []

# =================================================================== UNIVERSITY OF TWENTE
UT = "https://utwentecareers.nl/en/vacancies/"
UT_INFO = "The University of Twente is a public research university in Enschede, the Netherlands."
UT_LANG = "An excellent command of English is required. The advert and application are in English."
UT_BMS = " This post is in the Faculty of Behavioural, Management and Social Sciences."

items.append(acad_job(
    slug="twente-phd-health-technology-assessment-heart-failure-cardiaccare-home-2681",
    url=UT + "2681/phd-project-in-health-technology-assessment-evaluating-digital-innovations-in-heart-failure-management/",
    title="PhD in Health Technology Assessment of Digital Heart Failure Care, University of Twente",
    org="University of Twente, Faculty of Behavioural, Management and Social Sciences", city="Enschede",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="EUR 3,059 (first year) to EUR 3,881 (fourth year) gross per month, based on full-time employment of 38 to 40 hours a week",
    summary=("The University of Twente is hiring a PhD candidate to evaluate the cost-effectiveness of home-based heart failure care in the CardiacCare@Home consortium. "
             "Four years, EUR 3,059 to 3,881 a month. Apply by 7 February 2027."),
    paras=["The Health Technology and Services Research (HTSR) section of the University of Twente is looking for a PhD candidate to join the CardiacCare@Home (CC@H) consortium. In CC@H, researchers work with clinicians, patients and industry to develop technology for home-based monitoring of cardiac function and for rehabilitation at home. The aim is to detect worsening heart function early so that treatment can change quickly and hospital re-admission can be prevented.",
           "In this project you develop an individual-level dynamic simulation model to assess the cost-effectiveness, budget impact and required care capacity of the CC@H care pathway compared with usual care. The results are meant to inform financing and implementation decisions on this care pathway in the Netherlands. The consortium runs for six years and includes technology partners, care organisations, two technical universities, three university medical centres and three universities of applied sciences.",
           "The position is full-time for four years, with a qualifier in the first year, and allows partial work from home. The advert gives September 2027 as the start date. You follow a training programme within the Twente Graduate School."],
    org_info=UT_INFO + UT_BMS,
    req=["A completed or soon-to-be-completed quantitative master's degree, for example in Health Economics, Econometrics, Industrial Engineering, Applied Mathematics or Statistics, Computer Sciences, Medical Informatics or a closely related quantitative discipline.",
         "Affinity with statistical or mathematical modelling and some programming experience, preferably in R.",
         "Good team spirit and willingness to work in an interdisciplinary environment.",
         "Willingness to do independent research and to build writing and publication skills.",
         "Good communication skills and an excellent command of English. Dutch proficiency is desirable."],
    docs=["The advert text does not list the documents to upload. Follow the instructions in the application that opens from the Apply now button on the vacancy page."],
    how=["Read the advert on the University of Twente careers site.", "Use the Apply now button on the vacancy page by 7 February 2027.",
         "Screening is part of the selection procedure, and the first interview round takes place on 18 February 2027."],
    dates="- Application deadline: 7 February 2027\n- First interview round: 18 February 2027\n- Start date: September 2027\n- Contract: full-time for four years, with a qualifier in the first year",
    lang=UT_LANG + " Dutch proficiency is desirable but not stated as required.", deadline="2027-02-07",
    deadline_note="The vacancy page shows 7 February 2027 as the closing date.",
    notes=("Duties, profile, salary, contract, start date, interview date and closing date read on the official University of Twente vacancy page on 13 Dec 2026. "
           "The advert text does not list the application documents or mention visa sponsorship."),
    meta_title="PhD in Health Technology Assessment | Twente",
    meta_desc="Four-year PhD on home-based heart failure care at the University of Twente, EUR 3,059 to 3,881 a month. Deadline: 7 February 2027.",
    tips=["The first year includes a qualifier, so read the contract terms carefully.", "R programming experience is preferred.", "First interviews are on 18 February 2027, so apply well before the deadline."],
    deadline_text="7 February 2027.", degree_q="Do I need a Master's degree?",
    degree_a="Yes, a quantitative master's degree that you hold or will shortly obtain, for example in health economics, econometrics, industrial engineering, applied mathematics or statistics, computer science or medical informatics.",
    contract_a="Four years full-time, with a qualifier in the first year.",
    extra_faq=[("Do I need to speak Dutch?", "No. The advert says an excellent command of English is required and that Dutch proficiency is desirable.")]))

items.append(acad_job(
    slug="twente-phd-rethinking-how-people-and-goods-move-in-climate-neutral-cities-2675",
    url=UT + "2675/phd-position-rethinking-how-people-and-goods-move-in-climate-neutral-cities/",
    title="PhD in Operations Research for Climate-Neutral Urban Transport (Mobility Reset), University of Twente",
    org="University of Twente, Industrial Engineering and Management Sciences", city="Enschede",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="EUR 3,204 (first year) to EUR 4,051 (fourth year) gross per month, based on full-time employment of 38 to 40 hours a week",
    summary=("A four-year PhD at the University of Twente on optimisation and simulation models for climate-neutral city transport, in the NWA project Mobility Reset. "
             "EUR 3,204 to 4,051 a month. Apply before 1 February 2027."),
    paras=["In cities, passenger and freight transport exist side by side but are optimised separately, which leads to redundant trips and empty vehicle kilometres. In the NWA project Mobility Reset, seven universities, eleven cooperation partners and more than 300 corporate and public partners work on how people and organisations access cities. Within it, the University of Twente develops transition pathways towards climate-neutral cities by 2050.",
           "In this PhD you build optimisation and simulation models that look at all urban movements of people and goods together, and use them to design and test avoid-shift-improve strategies, for example through multi-criteria network design and multi-agent systems with decentralised scheduling. You work together with a second PhD candidate in the Department of Civil Engineering and Management who studies how people and organisations change their behaviour. You test your ideas with the municipalities of Almere, Amsterdam, Den Haag, Eindhoven and Vijfheerenlanden.",
           "The position is full-time for four years, with a qualifier in the first year, and allows partial work from home. You publish in international journals, present at conferences, contribute to education and write a PhD dissertation. The advert does not state a start date."],
    org_info=UT_INFO + " This post is in the Industrial Engineering and Management Sciences section of the Faculty of Behavioural, Management and Social Sciences.",
    req=["A master's degree, or one obtained shortly, in Industrial Engineering, Operations Research, Applied Mathematics, Econometrics, Computer Science or a related field.",
         "A strong background in operations research, with experience in optimisation, simulation or agent-based modelling.",
         "Good programming skills, for example in Python, Java or C++.",
         "Interest in how people and organisations make transport decisions, and the motivation to build this into your models.",
         "The ability to work independently and in an interdisciplinary team, and enjoyment in working with municipalities and practitioners.",
         "Good communication skills and an excellent command of English. Dutch is an advantage but not required.",
         "If you did not complete secondary and tertiary education in English: an IELTS certificate (overall band score of at least 6.5), a TOEFL iBT certificate (score of at least 90) or a Cambridge CAE-C (CPE) certificate."],
    docs=["A cover letter of at most 2 pages A4, explaining your motivation and how your operations research background fits the position.",
          "A CV with publications, if any.", "A list of courses with grades from your bachelor's and master's programmes.",
          "Your master's thesis or another writing sample.",
          "An IELTS (6.5 overall), TOEFL iBT (90) or Cambridge CAE-C/CPE certificate, if you did not complete secondary and tertiary education in English."],
    how=["Read the advert on the University of Twente careers site.", "Apply before 1 February 2027 using the Apply now button, with the documents listed above.",
         "Screening is part of the selection procedure."],
    dates="- Apply before: 1 February 2027 (the vacancy page shows 31 January 2027)\n- Contract: full-time for four years, with a qualifier in the first year\n- Start date: Not specified by the official source.",
    lang=UT_LANG + " Applicants who did not study in English must add an IELTS (overall 6.5), TOEFL iBT (90) or Cambridge CAE-C/CPE certificate.",
    deadline="2027-01-31",
    deadline_note="The advert asks you to apply before 1 February 2027 and the vacancy page shows 31 January 2027, so treat 31 January as the last day.",
    notes=("Duties, profile, salary, contract, documents, English-test scores and closing date read on the official University of Twente vacancy page on 13 Dec 2026. "
           "The advert does not give a start date or mention visa sponsorship."),
    meta_title="PhD in Urban Transport Optimisation | Twente",
    meta_desc="Four-year PhD in operations research for climate-neutral city transport at Twente, EUR 3,204 to 4,051 a month. Deadline: 31 January 2027.",
    tips=["The cover letter must not exceed 2 pages A4.", "Add a list of courses with grades and a writing sample such as your master's thesis.",
          "If your secondary and tertiary education was not in English, add the IELTS, TOEFL or Cambridge certificate described in the advert."],
    deadline_text="Apply before 1 February 2027. The vacancy page shows 31 January 2027, so plan to submit by 31 January.",
    degree_q="Do I need a Master's degree?",
    degree_a="Yes, a master's degree (or one obtained shortly) in industrial engineering, operations research, applied mathematics, econometrics, computer science or a related field.",
    contract_a="Four years full-time, with a qualifier in the first year.",
    extra_faq=[("Is an English test required?", "Only if you did not complete secondary and tertiary education in English. Then add IELTS with an overall band of at least 6.5, TOEFL iBT of at least 90 or a Cambridge CAE-C (CPE) certificate.")]))

items.append(acad_job(
    slug="twente-postdoc-fluid-dynamics-soft-matter-on-chip-fret-imaging-lnp-2660",
    url=UT + "2660/postdoc-in-fluid-dynamics-and-soft-matter-on-chip-fret-imaging-of-lnp-self-assembly/",
    title="Postdoc in Fluid Dynamics and Soft Matter: On-Chip FRET Imaging of LNP Self-Assembly, University of Twente",
    org="University of Twente, Faculty of Electrical Engineering, Mathematics and Computer Science", city="Enschede",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="EUR 4,422 to EUR 5,760 gross per month, depending on experience and qualifications, for full-time employment of 40 hours a week",
    summary=("The University of Twente's BIOS/Lab on a Chip group seeks an experimental postdoc to image how lipid nanoparticles form on a microfluidic chip, within the NANOSPRESSO-NL consortium. "
             "Two years, EUR 4,422 to 5,760 a month. Apply before 19 January 2027."),
    paras=["Within the NANOSPRESSO-NL consortium, the postdoc investigates how local mixing, mass transport and solvent composition decide when and where lipid nanoparticles form when a lipid solution in ethanol meets water in a microchannel. The insight is meant to support microfluidic processes for decentralised production of lipid nanoparticle medicines, including mRNA formulations.",
           "The central task is to take the group's existing on-chip Förster resonance energy transfer (FRET) imaging to the next level. You develop and validate advanced fluorescence and confocal imaging methods, quantitative image analysis and carefully controlled microfluidic experiments, and you design, build and troubleshoot chips and optical set-ups. You can add simulations, for example of microfluidic flows in Basilisk or of molecular interactions with molecular dynamics.",
           "You also take primary responsibility for the day-to-day scientific guidance of a PhD researcher during the final two years of their thesis. The role is a full-time postdoctoral position for two years in the BIOS/Lab on a Chip group, with collaboration across the consortium, in particular with scientists at SINTEF in Norway."],
    org_info=UT_INFO + " This post is in the Faculty of Electrical Engineering, Mathematics and Computer Science.",
    req=["A PhD in fluid dynamics, soft matter physics, (applied) physics, physical chemistry, chemical engineering or a closely related discipline.",
         "A proven hands-on experimental track record: you can design, assemble, optimise and troubleshoot complex laboratory set-ups.",
         "Proven hands-on expertise in confocal and fluorescence microscopy, including optical alignment, measurement optimisation and quantitative image analysis.",
         "A microfluidics background is highly desirable, ideally including chip design, fabrication, operation and microscale transport.",
         "Interest in lipid self-assembly, soft matter or phase separation. Experience with FRET imaging or lipid nanoparticles is a strong advantage.",
         "Ability and motivation to supervise a PhD researcher closely on a day-to-day basis.",
         "Independence, experimental creativity, a collaborative mindset and excellent scientific communication skills in English."],
    docs=["A cover letter explaining your specific interest and outlining your prior experience on the research topic.",
          "A curriculum vitae with a list of publications.",
          "The names and email addresses of at least two references who are willing to send a recommendation letter on your behalf."],
    how=["Read the advert on the University of Twente careers site.", "Use the Apply now button before 19 January 2027 and upload the documents listed above.",
         "The interview process includes a scientific presentation on your previous work.", "Screening is part of the procedure."],
    dates="- Apply before: 19 January 2027 (the vacancy page shows 18 January 2027)\n- Contract: full-time for two years\n- Start date: Not specified by the official source.",
    lang=UT_LANG, deadline="2027-01-18",
    deadline_note="The advert asks you to apply before 19 January 2027 and the vacancy page shows 18 January 2027, so treat 18 January as the last day.",
    notes=("Duties, profile, salary, contract, documents and closing date read on the official University of Twente vacancy page on 13 Dec 2026. "
           "The advert names an associate professor for informal enquiries; no contact details are repeated here. It does not give a start date or mention visa sponsorship."),
    meta_title="Postdoc in Fluid Dynamics and Soft Matter | Twente",
    meta_desc="Two-year experimental postdoc on on-chip FRET imaging of lipid nanoparticles, University of Twente, EUR 4,422 to 5,760 a month. Deadline: 18 January 2027.",
    tips=["Hands-on confocal and fluorescence microscopy experience is a core requirement.", "The interview includes a scientific presentation on your previous work.",
          "The role includes close supervision of a PhD researcher for their last two years."],
    deadline_text="Apply before 19 January 2027. The vacancy page shows 18 January 2027, so plan to submit by 18 January.",
    degree_q="Is a PhD required?",
    degree_a="Yes, a PhD in fluid dynamics, soft matter physics, applied physics, physical chemistry, chemical engineering or a closely related discipline.",
    contract_a="Two years full-time.",
    extra_faq=[("Do I need modelling skills?", "No. The advert says an interest in modelling is welcome, and experience with CFD (for example Basilisk) or molecular dynamics is a plus rather than a requirement.")]))

# =================================================================== DESY SUMMER STUDENTS
DESY = "https://summerstudents.desy.de/"
items.append(base(
    kind="job", slug="desy-summer-student-programme-2027-hamburg-zeuthen",
    title="DESY Summer Student Programme 2027 (Hamburg and Zeuthen, Germany)",
    organization="DESY (Deutsches Elektronen-Synchrotron)", organization_type="other", country_code="DE", city="Hamburg and Zeuthen (near Berlin)",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="EUR 28.50 per day, with free DESY Hostel accommodation and at least partial reimbursement of travel costs", salary_verified=1,
    summary=("DESY's 2027 Summer Student Programme is a 7.5-week research placement for physics and related students at DESY in Hamburg or Zeuthen, from 20 July to 9 September 2027. "
             "Paid per day, with free hostel accommodation. Apply by 31 January 2027."),
    overview=("Each summer DESY, a large international research laboratory, invites undergraduate students in physics or related disciplines such as scientific computing and engineering to gain first-hand research experience. The 2027 programme runs for 7.5 weeks, from 20 July to 9 September 2027, at the DESY sites in Hamburg and Zeuthen, which is close to Berlin. Fields include photon science, elementary particle physics and astroparticle physics.\n\n"
              "Selected students join the daily work of a research group. Projects include practical work on detectors or other experimental equipment, physics data analysis, software development, theory and scientific computing. A series of lectures in English and visits to scientific facilities on and around the campus are also planned. Students are expected to work 39 hours a week, including project work and lectures.\n\n"
              "DESY provides DESY Hostel accommodation free of cost for the full programme, a salary of EUR 28.50 per day and at least partial reimbursement of travel costs. Successful participants receive a certificate stating that the work is equivalent to 10 ECTS points. The page says the large majority of projects are for physics students."),
    organization_info="DESY is a large international research laboratory with sites in Hamburg and Zeuthen, working in photon science, elementary particle physics and astroparticle physics.",
    eligibility=("- You must have completed at least three years of full-time university studies in physics, a related natural science discipline or computing by summer 2027.\n"
                 "- The main target groups are students about to obtain their Bachelor's degree and students who hold a Bachelor's degree and are enrolled in a Master's programme. Applicants who already have, or will have by summer 2027, a Master's degree cannot be accepted.\n"
                 "- You must not have been at DESY as a summer student before.\n"
                 "- You must be enrolled at your university for the whole programme period because of German rules for paid internships.\n"
                 "- Applications from students enrolled at Russian or Belarusian universities are not accepted, whatever their citizenship.\n"
                 "- You need a good working knowledge of English and some basic computing skills.\n"
                 "- You must take part for the full period, 20 July to 9 September 2027. The dates cannot be changed.\n"
                 "- Applicants from non-EU/EEA countries need a work permit for Germany; they must upload extra documents (see required documents)."),
    required_documents=("- PDF 1 (all applicants): a concise CV of 1 to 2 pages, including whether you are enrolled at a university and, if you will start a new degree such as a master's, when; plus your university grade certificates (transcripts, degree certificates or records of credits).\n"
                        "- PDF 2 (applicants from non-EU/EEA countries only): a copy of your valid passport (or proof of a passport application), a university certificate of enrolment covering the full programme period, and the mandatory Declaration of Certificate of Enrolment signed and stamped by your university.\n"
                        "- In the online form: a motivation statement of at most 1,000 characters, three preferred research areas in order of priority, and the name and email address of a referee.\n"
                        "- Your referee uploads a reference letter by 16 February 2027."),
    application_procedure=("1. Check the participation conditions and make sure you meet them, including the full programme period of 20 July to 9 September 2027.\n"
                           "2. Read about the research areas and choose three in order of preference.\n"
                           "3. Ask your referee for permission, then fill in the online application form with your motivation statement and your referee's details.\n"
                           "4. Upload PDF 1 and, if you are from a non-EU/EEA country, PDF 2. Incomplete applications are not considered.\n"
                           "5. Your referee receives an email and must upload the reference letter by 16 February 2027.\n"
                           "6. Applicants may be contacted about specific projects in February and March, and all are notified of the outcome by the end of March 2027."),
    important_dates="- Online application: expected to open on 18 December 2026 and close on 31 January 2027\n- Reference letter deadline: 16 February 2027\n- Outcome: all applicants notified by the end of March 2027\n- Programme: 20 July to 9 September 2027",
    language_details="A good working knowledge of English is required. Lectures are given in English.",
    official_source_url=DESY, application_url=DESY + "application/",
    deadline_date="2027-01-31",
    deadline_note="The programme page gives 31 January 2027 as the application deadline. The application page says the online form is expected to open on 18 December 2026.",
    verification_notes=("Programme period, conditions, documents, selection timeline, working hours, accommodation and daily salary read on the official DESY Summer Student pages for 2027 on 13 Dec 2026. "
                        "The page says the form is expected to open on 18 December 2026, so check that it is open before you start. The amount of travel reimbursement is not specified."),
    meta_title="DESY Summer Student Programme 2027 | Germany",
    meta_description="Paid 7.5-week research placement at DESY in Hamburg or Zeuthen, 20 July to 9 September 2027, with free hostel. Deadline: 31 January 2027.",
    applicant_notes=("- You must be available for the full period, 20 July to 9 September 2027.\n"
                     "- You must stay enrolled at your university for the whole period, and Master's graduates are not accepted.\n"
                     "- Non-EU/EEA applicants must upload a second PDF with their passport and signed enrolment declaration.\n"
                     "- Ask your referee early, because the reference letter is due on 16 February 2027."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Applications from non-EU/EEA countries are accepted. You need a work permit for Germany and must upload a passport copy, a certificate of enrolment for the full programme period and a signed declaration from your university.\n"
         "Q: Is it paid?\nA: Yes. The page lists a salary of EUR 28.50 per day, free hostel accommodation and at least partial reimbursement of travel costs.\n"
         "Q: What is the deadline?\nA: 31 January 2027. The online form is expected to open on 18 December 2026, and the reference letter is due by 16 February 2027.\n"
         "Q: Who is eligible?\nA: Students with at least three years of full-time university study in physics, a related natural science or computing by summer 2027, who are about to get a Bachelor's degree or hold one and are in a Master's programme. Master's graduates cannot be accepted.\n"
         "Q: How long is the programme?\nA: 7.5 weeks, from 20 July to 9 September 2027, and attendance for the full period is mandatory.\n"
         "Q: Do I need to speak German?\nA: No. The page asks for a good working knowledge of English, and lectures are in English.")))

# =================================================================== ISTA SCIENTIFIC INTERNSHIPS
ISTA = "https://phd.ista.ac.at/scientific-internships/"
items.append(base(
    kind="job", slug="ista-scientific-internships-natural-sciences-cs-mathematics-year-round",
    title="ISTA Scientific Internships (Natural Sciences, Computer Science, Mathematics; Year-Round)",
    organization="Institute of Science and Technology Austria (ISTA)", organization_type="other", country_code="AT", city="Klosterneuburg",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="Minimum EUR 1,583 gross per month", salary_verified=1,
    summary=("ISTA in Austria takes scientific interns from any country for 2 months to 1 year, with an employment contract and a minimum salary of EUR 1,583 gross a month. "
             "Applications are accepted year-round by contacting a research group directly."),
    overview=("The Institute of Science and Technology Austria (ISTA) appoints scientific interns throughout the year. Students from any country who are pursuing or have obtained a bachelor's or master's degree in the natural or computer sciences, mathematics or a related discipline can apply. An internship can last from 2 months to 1 year.\n\n"
              "Candidates are selected by the head of a research group (a Professor or Assistant Professor) or by staff scientists, and each appointment depends on sufficient funds for the intern's salary and on formal approval by the Academic Affairs division. Interns have an employment contract with ISTA and receive a minimum salary of EUR 1,583 gross per month. You cannot be employed as a scientific intern if you are employed or funded elsewhere. ISTA does not charge any application fee.\n\n"
              "There is no central application form or deadline. You find a research group whose topics match your profile and email its leader or a staff scientist directly. ISTA recommends applying at least four months before your desired start date, because registration in the application portal must be completed at least two months before the start."),
    organization_info="The Institute of Science and Technology Austria (ISTA) is a research institute and graduate school in Klosterneuburg, Austria, working in the natural sciences, mathematics and computer science.",
    eligibility=("- You must be a student or recent graduate of a bachelor's or master's degree in the natural sciences, computer science, mathematics or a related discipline. Students from any country can apply.\n"
                 "- You must be available for at least 2 months.\n"
                 "- You need an interest in the work of at least one ISTA research group and a good command of English, ISTA's working language.\n"
                 "- You cannot hold the internship if you are employed or funded elsewhere.\n"
                 "- ISTA's Research Security Policy applies: it does not host short-term stays of people affiliated, now or in the past 12 months, with institutions sanctioned under EU regulations, and the same restrictions apply to people currently based in countries with increased research-security risks if they plan to work in a research area with such risks. ISTA says this does not reflect on nationality, qualifications or expertise.\n"
                 "- If you are not from an EU/EEA country or Switzerland, you need a visa to work and live in Austria; ISTA sends instructions after an offer."),
    required_documents=("- An email to the research group leader or staff scientist with a short introduction to your background and your motivation to work with them.\n"
                        "- Your CV as a PDF, listing relevant experience and education history.\n"
                        "- Your possible internship dates; the start date must be at least 2 months ahead.\n"
                        "- If the group is interested, further information through ISTA's application portal."),
    application_procedure=("1. Browse the ISTA research groups and the list of staff scientists, and choose the group that matches your profile.\n"
                           "2. Email the group leader or staff scientist directly with your introduction, CV and possible dates.\n"
                           "3. If they want to host you, they or their assistant contact you and ask for further information through the application portal.\n"
                           "4. Only complete applications are considered, and ISTA replies only to selected candidates.\n"
                           "5. Your registration in the portal must be completed at least 2 months before the start date, so apply at least 4 months ahead."),
    important_dates="- Applications: accepted continuously, with no central deadline\n- Recommended: apply at least 4 months before the desired start date\n- Duration: 2 months to 1 year",
    language_details="A good command of English, ISTA's working language, is required.",
    official_source_url=ISTA, application_url=ISTA,
    rolling=1, deadline_note="Applications are accepted on a continuous basis and there is no central deadline. ISTA recommends applying at least four months before your desired start date.",
    verification_notes=("Eligibility, duration, salary, application steps, fee statement, visa information and research-security rules read on the official ISTA Graduate School page on 13 Dec 2026. "
                        "Internships depend on each group's funding and approval, so not every group takes interns. The page lists a contact address for administrative questions; it is not repeated here."),
    meta_title="ISTA Scientific Internships | Austria, Year-Round",
    meta_description="Paid 2-month to 1-year scientific internships at ISTA in Austria from EUR 1,583 gross a month. Contact a research group directly any time of year.",
    applicant_notes=("- Contact the research group directly. There is no central form.\n"
                     "- Apply at least four months ahead of your desired start date.\n"
                     "- Not all groups can accept interns, so match your profile to the group's topics.\n"
                     "- The page says an internship does not improve or guarantee admission to the ISTA PhD programme."),
    faq=("Q: Can Pakistani students apply?\nA: The page says students from any country can apply, subject to ISTA's Research Security Policy. If you are not from the EU/EEA or Switzerland you will need a visa, and ISTA sends instructions after an offer.\n"
         "Q: Is it paid?\nA: Yes. Interns have an employment contract with ISTA and receive a minimum salary of EUR 1,583 gross per month.\n"
         "Q: What is the deadline?\nA: There is none. Applications are accepted on a continuous basis. ISTA recommends applying at least four months before your desired start date.\n"
         "Q: How long is an internship?\nA: From 2 months to 1 year.\n"
         "Q: How do I apply?\nA: Email a research group leader or staff scientist with a short introduction, your CV as a PDF and possible dates. If they want to host you, they will ask for more information through the application portal.\n"
         "Q: Is there an application fee?\nA: No. The page says ISTA does not charge any processing or application fees for any of its programmes.")))

# =================================================================== SCHOLARSHIPS
NOTT = "https://www.nottingham.ac.uk/pgstudy/funding/developing-solutions-masters-scholarship"
items.append(base(
    kind="scholarship", slug="nottingham-developing-solutions-masters-scholarship-2027-28",
    title="University of Nottingham Developing Solutions Masters Scholarship (September 2027)",
    organization="University of Nottingham", organization_type="university", country_code="GB", city="Nottingham",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown",
    field_of_study="Full-time master's courses (including MRes) in the Faculties of Engineering, Medicine and Health Sciences, Science and Social Sciences",
    min_qualification="An offer for a full-time master's course starting in September 2027, overseas fee status, and domicile in Africa, India or a listed Commonwealth country",
    duration="One year",
    funding_coverage="A tuition fee scholarship of 50% or 100% of full-time master's tuition fees for one year. It is deducted from your fees and not paid to you.",
    summary="Nottingham's Developing Solutions Masters Scholarship covers 50% or 100% of one-year master's tuition for students from Africa, South Asia and listed Commonwealth countries, including Pakistan. Apply by 14 April 2027 after you hold an offer.",
    overview=("Developing Solutions is the University of Nottingham's flagship master's scholarship, founded in 2001, for students from African, South Asian and other selected Commonwealth countries. It is for international students who want to contribute to the development of economic, environmental, structural, social or political systems in their home country.\n\n"
              "The university offers scholarships that cover 50% or 100% of full-time master's tuition fees for one year. The award is deducted from the fees you are charged and is not paid to you directly. If you apply for a two-year master's, the scholarship is awarded for the first year only, so you need to be able to cover the remaining fees.\n\n"
              "Applicants are judged first on their vision and tangible plan for a specific solution that would help their home country, and how it links to the course they want to study. Applications that show this are then looked at against more traditional scholarship criteria, including reasons for studying at Nottingham and noteworthy achievements. The university contacts applicants by the end of May 2027."),
    organization_info="The University of Nottingham is a public research university in Nottingham, England.",
    eligibility=("- You must be domiciled in Africa, India or one of the listed Commonwealth countries. Pakistan is on the official list, together with Bangladesh, Sri Lanka, Nepal, Maldives, Malaysia and others.\n"
                 "- You must be classed as an overseas student for fee purposes.\n"
                 "- You must hold an offer for a full-time master's course (including MRes) starting in September 2027 in the Faculty of Engineering, Medicine and Health Sciences, Science or Social Sciences.\n"
                 "- You are not eligible if you are a current student or graduate of the University of Nottingham, are currently studying in the UK, or have been awarded an undergraduate or postgraduate degree outside your home country. If that study was in a listed Developing Solutions country, the application is considered case by case.\n"
                 "- International scholarships cannot be combined with other University scholarships; the single highest-value award applies."),
    required_documents="Not specified by the official source as a list. You answer the scholarship questions in the NottinghamHub scholarships section within strict word limits, after you hold an offer. MRes offer holders email the scholarships team for instructions.",
    application_procedure=("1. Apply for a full-time master's course at Nottingham for 2027/28 and receive an offer.\n"
                           "2. Apply for the scholarship in the scholarships section of NottinghamHub. If you hold an MRes offer, email the scholarships team for instructions.\n"
                           "3. Answer the questions within the word limits. Responses over the limit may not be reviewed.\n"
                           "4. You do not need to accept your offer before applying, but an award is made only to students who accept their offer.\n"
                           "5. The university contacts you by the end of May 2027 with the outcome."),
    important_dates="- Application deadline: 14 April 2027\n- Outcome: by the end of May 2027\n- Course start: September 2027",
    language_details="Not specified on the scholarship page. The English language requirements of your master's course apply.",
    official_source_url=NOTT, application_url=NOTT,
    deadline_date="2027-04-14", deadline_note="The scholarship page gives Wednesday 14 April 2027 as the application deadline. You must hold an offer before you apply.",
    verification_notes="Award value, eligible-country list (Pakistan included), eligibility, exclusions, application steps, assessment criteria and outcome date read on the official University of Nottingham scholarship page on 13 Dec 2026.",
    recurring=1, next_cycle_note="Nottingham runs the scheme every year and updates the page for each intake.",
    meta_title="Nottingham Developing Solutions Scholarship 2027",
    meta_description="Nottingham covers 50% or 100% of master's tuition for students from Pakistan, India and Africa. Deadline: 14 April 2027.",
    applicant_notes=("- Get your course offer first, because you cannot apply for the scholarship without one.\n"
                     "- The strongest applications set out a specific plan to solve a problem in the applicant's home country.\n"
                     "- Keep every answer within the stated word count.\n"
                     "- For a two-year course the award covers the first year only."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Pakistan is on the official list of eligible countries, together with Bangladesh, India, Sri Lanka, Nepal and all African nations. You must be domiciled in an eligible country and classed as an overseas student.\n"
         "Q: How much does it cover?\nA: 50% or 100% of full-time master's tuition fees for one year, deducted from your fees.\n"
         "Q: What is the deadline?\nA: 14 April 2027. You must hold a course offer before you apply.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your master's course has its own English requirements.\n"
         "Q: Can I apply for a two-year master's?\nA: Yes, but the scholarship applies to the first year of tuition only.\n"
         "Q: When are results announced?\nA: The university says it will contact applicants by the end of May 2027.")))

EXE = "https://www.exeter.ac.uk/study/funding/award/?id=5911"
items.append(base(
    kind="scholarship", slug="exeter-excellence-scholarships-postgraduate-taught-2027-28-round-1",
    title="University of Exeter Excellence Scholarships for Master's Study (Round 1, September 2027)",
    organization="University of Exeter", organization_type="university", country_code="GB", city="Exeter",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown",
    field_of_study="Campus-based taught master's degrees in the listed departments, including Computer Science, Mathematics and Statistics, Physics and Astronomy, Finance and Accounting, Law, Education and Social and Political Sciences",
    min_qualification="The equivalent of a UK upper second class degree (2:1), International fee status and an offer for an eligible taught master's starting in September 2027",
    duration="One year",
    funding_coverage="A GBP 15,000 reduction in first-year International tuition fees. It does not recur in later years.",
    summary="Exeter offers 150 Excellence Scholarships of GBP 15,000 off first-year fees to international master's offer holders starting in September 2027. Round 1 closes on 28 January 2027.",
    overview=("The University of Exeter is offering 150 Exeter Excellence Postgraduate Taught Scholarships worth GBP 15,000 for entry in 2027/28. They support outstanding international students joining a campus-based taught master's degree in the departments the page lists across science, health, humanities, arts and social sciences.\n\n"
              "The scholarships are awarded as a reduction in first-year International tuition fees and do not recur in later years. They are intended for self-funded students and cannot be combined with any other University of Exeter scholarship. Some programmes are excluded, for example the One Planet MBA, postgraduate certificates and diplomas, and fully online or distance learning courses.\n\n"
              "Recipients are selected on academic merit, based on the information in your master's application, and on your academic and career ambitions, a clear plan for making the most of the study opportunity and a sense of social responsibility. This page is for Round 1, with a deadline of 28 January 2027 and outcomes by 25 February 2027."),
    organization_info="The University of Exeter is a public research university in Exeter, England.",
    eligibility=("- You must have International fee status, including any EU applicants who must pay International fees in 2027/28. The page states no nationality restriction.\n"
                 "- You must already hold an offer, conditional or unconditional, for an eligible taught master's degree at Exeter beginning in September 2027.\n"
                 "- You must be able to show the equivalent of a UK upper second class degree (2:1), or be able to achieve it.\n"
                 "- The scholarships are intended for self-funded students.\n"
                 "- Ineligible: One Planet MBA, MRes Economics, MRes Finance (Pathway to PhD), MSc Island Biodiversity and Conservation, some clinical and education doctorates, law programmes delivered by the University of Law, MiPDAL, postgraduate certificates and diplomas, degree apprenticeships and fully online or distance learning programmes."),
    required_documents="A completed scholarship webform with a personal statement of no more than 300 words, answering two questions of up to 150 words each: your personal aspirations and how Exeter helps you reach them, and how you would contribute to the Exeter community as an Exeter Scholar.",
    application_procedure=("1. Apply for an eligible taught master's degree for September 2027 and receive an offer.\n"
                           "2. Complete the scholarship webform with your personal statement of no more than 300 words.\n"
                           "3. Submit it by 11:59 pm GMT on 28 January 2027 for Round 1.\n"
                           "4. Offer holders who apply in Round 1 are told the outcome by the end of 25 February 2027."),
    important_dates="- Round 1 deadline: 28 January 2027, 11:59 pm GMT\n- Round 1 outcome: by the end of 25 February 2027\n- Course start: September 2027",
    language_details="Not specified on the scholarship page. The English language requirements of your master's programme apply.",
    official_source_url=EXE, application_url=EXE,
    deadline_date="2027-01-28", deadline_note="Round 1 closes on Thursday 28 January 2027 at 11:59 pm GMT. The page title says Round 1 only; check the Exeter funding pages for later rounds.",
    verification_notes="Number and value of awards, eligible programmes and exclusions, eligibility, selection criteria, application form content and Round 1 dates read on the official University of Exeter award page on 13 Dec 2026. The page does not state the dates of any later round.",
    recurring=1, next_cycle_note="Exeter publishes its Excellence Scholarships for each intake year.",
    meta_title="Exeter Excellence Scholarships Master's 2027-28",
    meta_description="150 awards of GBP 15,000 off master's tuition fees at Exeter for international offer holders. Round 1 deadline: 28 January 2027.",
    applicant_notes=("- You need a programme offer before you can use the scholarship webform.\n"
                     "- Keep the personal statement within 300 words in total.\n"
                     "- The award is a first-year fee reduction only and cannot be combined with another Exeter scholarship.\n"
                     "- Check that your programme is not on the ineligible list."),
    faq=("Q: Can Pakistani students apply?\nA: The page requires International fee status and an offer, and states no nationality restriction. Pakistani applicants with International fee status can apply.\n"
         "Q: How much is it worth?\nA: GBP 15,000 off first-year International tuition fees, for one year only.\n"
         "Q: What is the deadline?\nA: Round 1 closes at 11:59 pm GMT on 28 January 2027, and outcomes are due by 25 February 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your master's programme has its own English requirements.\n"
         "Q: How many scholarships are there?\nA: The page says 150.\n"
         "Q: Do I need an offer first?\nA: Yes. You must already hold an offer for an eligible master's degree starting in September 2027.")))

YORK = "https://www.york.ac.uk/study/postgraduate-taught/funding/international/york-international-masters-scholarship/"
items.append(base(
    kind="scholarship", slug="york-international-masters-scholarship-2027-entry",
    title="York International Masters Scholarship (University of York, September 2027)",
    organization="University of York", organization_type="university", country_code="GB", city="York",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "university"],
    language_req="unknown",
    field_of_study="Full-time, campus-based taught postgraduate courses at the University of York",
    min_qualification="An offer for, or an application to, a full-time taught master's at York starting in September 2027, at the overseas fee rate",
    duration="One year of study (the page says the amount is for each year of study)",
    funding_coverage="GBP 8,000 for students domiciled in or nationals of Pakistan, India, Bangladesh and other listed countries (GBP 5,000 for Canada, the UAE, the USA, Saudi Arabia, Bahrain, Kuwait and Qatar).",
    summary="York gives international taught-master's students a GBP 5,000 to 8,000 scholarship automatically. Students from Pakistan receive GBP 8,000. You must hold an offer or have applied by 31 August 2027.",
    overview=("The University of York is offering the York International Masters Scholarship to international postgraduate taught students to help them excel. All eligible students receive it automatically, so there is no separate application. The amount depends on your country: GBP 8,000 for students domiciled in or nationals of Pakistan and the other listed countries, and GBP 5,000 for Canada, the UAE, the USA, Saudi Arabia, Bahrain, Kuwait and Qatar.\n\n"
              "To be eligible, you need a conditional or unconditional offer to study at York, or to have applied by 31 August 2027, pay fees at the overseas rate, and plan to study a full-time postgraduate taught course on the York campus starting in September 2027. Students with a 100% tuition fee scholarship or full sponsorship are not eligible, and several pathways and course types are excluded.\n\n"
              "Once you receive your scholarship letter you must accept the scholarship and your admission offer by the date in your offer email. The page says York will start issuing scholarships for 2027 entry shortly, so confirm the current position when you apply."),
    organization_info="The University of York is a public research university in York, England.",
    eligibility=("- You must be domiciled in or a national of an eligible country. Pakistan is on the official list and receives GBP 8,000.\n"
                 "- You must hold a conditional or unconditional offer to study at York, or have applied by 31 August 2027.\n"
                 "- You must pay fees at the overseas fee rate; any fee assessment must be completed by 31 August 2027.\n"
                 "- You must plan to study a full-time postgraduate taught course on the York campus starting in September 2027.\n"
                 "- You are not eligible if you hold a 100% tuition fee scholarship or are fully sponsored, or if you are a partnership student.\n"
                 "- Not eligible: Hull York Medical School, the University of York International Pathway College, distance and online courses, part-time courses, Kaplan International College London, Public Policy (MA) (Mundus MAPP), Graduate Diploma Law, LLM Professional Legal Practice, postgraduate research courses, PG Dip and PGCert courses, and courses with the same Home and International fee."),
    required_documents="No separate application form is required. You need an offer or an application for a York taught master's course, and you must accept the scholarship and admission offers by the date in your offer email.",
    application_procedure=("1. Apply for a full-time taught master's course at York starting in September 2027.\n"
                           "2. Eligible offer holders receive the scholarship automatically and are sent a scholarship letter.\n"
                           "3. Accept the scholarship offer using the link in the letter, and accept your York offer, by the deadline in your offer email.\n"
                           "4. If York asks you to attend a credibility interview, the scholarship depends on the result."),
    important_dates="- Offer or application and fee assessment: by 31 August 2027\n- Accept scholarship and offer: by the date in your offer email\n- Course start: September 2027",
    language_details="Not specified on the scholarship page. The English language requirements of your course apply.",
    official_source_url=YORK, application_url=YORK,
    deadline_date="2027-08-31", deadline_note="You must hold an offer or have applied by 31 August 2027 and complete any fee assessment by then. York advises early application because it can withdraw the scholarship for new applicants at any time.",
    verification_notes="Eligible countries (Pakistan included), amounts, eligibility, exclusions, automatic award and acceptance steps read on the official University of York page on 13 Dec 2026. The page says scholarships for 2027 entry will start to be issued shortly.",
    recurring=1, next_cycle_note="York updates the scholarship for each entry year.",
    meta_title="York International Masters Scholarship 2027",
    meta_description="Automatic GBP 8,000 master's scholarship at York for students from Pakistan, India and others. Offer or application needed by 31 August 2027.",
    applicant_notes=("- You do not apply separately; you are considered once you hold an offer.\n"
                     "- Accept both the scholarship and your admission offer by the date in your offer email.\n"
                     "- York can withdraw the scholarship for new applicants at any time, so apply early.\n"
                     "- The scholarship is lost if you defer your place."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Pakistan is on the official list, and students domiciled in or nationals of Pakistan are eligible for GBP 8,000, provided they pay overseas fees.\n"
         "Q: Do I need to apply for the scholarship?\nA: No. All eligible postgraduate offer holders receive it automatically.\n"
         "Q: What is the deadline?\nA: You must hold an offer or have applied by 31 August 2027, and complete any fee assessment by then.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your course has its own English requirements.\n"
         "Q: Which courses are excluded?\nA: Part-time, online and distance courses, research courses, PG Dip and PGCert courses, and several pathways such as Hull York Medical School and Kaplan International College London.\n"
         "Q: Can I defer my place?\nA: If you defer your place at York, you cannot keep your scholarship.")))

UVA = "https://www.uva.nl/en/masters/masters-programmes/computational-science/scholarships"
items.append(base(
    kind="scholarship", slug="uva-amsterdam-merit-scholarship-msc-computational-science-2027",
    title="Amsterdam Merit Scholarship for MSc Computational Science (University of Amsterdam, September 2027)",
    organization="University of Amsterdam", organization_type="university", country_code="NL", city="Amsterdam",
    education_levels=["masters"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown",
    field_of_study="MSc Computational Science (joint degree), Faculty of Science",
    min_qualification="Non-EU/EEA and non-Swiss nationality, top 10% of graduates of your class, and a complete application to the master's programme",
    duration="One year, with a second year possible for two-year programmes",
    funding_coverage="A grant of EUR 26,125, paid in monthly instalments. It is not a tuition fee waiver: the recipient still pays the full tuition fee, with the option of monthly instalments.",
    summary="The University of Amsterdam awards one Amsterdam Merit Scholarship of EUR 26,125 for the September 2027 start of the MSc Computational Science. Non-EU/EEA students apply by 15 January 2027.",
    overview=("The Amsterdam Merit Scholarship (AMS) is a University of Amsterdam scholarship for excellent students from outside the EU/EEA and Switzerland. For the September 2027 start of the MSc Computational Science, only one AMS of EUR 26,125 will be awarded. The scholarship cannot be used as a tuition fee waiver, so the recipient still pays the full tuition fee, with the possibility of paying it in monthly instalments, and the grant is paid in monthly instalments.\n\n"
              "The Faculty of Science selects on academic excellence and promise, shown by your academic records (students in the top 10% of their class, which the page says generally means a GPA of 3.5 on a 4-point scale, first class honours or 8+ on the Dutch scale), the academic quality of your institution, a motivation letter of at most 500 words and your CV, including extracurricular activities.\n\n"
              "You apply by ticking the UvA scholarship box on your master's programme application form. Selection takes place in March, and applicants are told in April whether they were selected. For a two-year programme the scholarship continues in the second year if you complete at least 40 ECTS in the first year and meet the faculty's progress requirements."),
    organization_info="The University of Amsterdam (UvA) is a public research university in Amsterdam, the Netherlands.",
    eligibility=("- You must not have EU/EEA or Swiss nationality. Pakistani applicants are therefore not excluded by nationality.\n"
                 "- You must not be eligible for support under the Dutch system of study grants and loans, or for the reduced tuition fee for EEA students at the UvA.\n"
                 "- You must not receive a full-coverage scholarship for the same period of study.\n"
                 "- You must submit a complete application to the master's programme and be, or expect to be, admitted for the first time to a UvA MSc programme.\n"
                 "- You must be able to meet the conditions for a Dutch visa, if applicable.\n"
                 "- You must have completed your previous academic programme no longer than 3 years ago.\n"
                 "- You must have enough funds to cover all other costs.\n"
                 "- You should be in the top 10% of your graduating class. Failing any requirement or criterion makes you ineligible."),
    required_documents="A complete application to the MSc programme in which you tick the box to be considered for a UvA scholarship, a motivation letter of at most 500 words and a CV including extracurricular activities. Your academic records are assessed as part of the application.",
    application_procedure=("1. Check the admission requirements and application procedure of the MSc Computational Science.\n"
                           "2. Submit a complete master's application and tick the box that asks whether you want to be considered for a UvA scholarship.\n"
                           "3. Include a motivation letter of no more than 500 words and a CV with extracurricular activities.\n"
                           "4. Apply for the scholarship by 15 January 2027. Selection takes place in March and you are told in April."),
    important_dates="- Scholarship application deadline: 15 January 2027\n- Selection: March 2027\n- Outcome: April 2027\n- Course start: September 2027",
    language_details="Not specified on the scholarship page. The master's programme has its own English requirements.",
    official_source_url=UVA, application_url=UVA,
    deadline_date="2027-01-15", deadline_note="The page gives 15 January as the application deadline for the September 2027 start. Check the programme's own admission page for its application procedure.",
    verification_notes="Award amount, number of awards, eligibility, selection criteria, deadline, selection and notification months, and two-year rules read on the official UvA MSc Computational Science scholarships page on 13 Dec 2026. Other UvA faculties publish their own AMS deadlines on their pages; this listing covers only this programme page.",
    recurring=1, next_cycle_note="The UvA runs the Amsterdam Merit Scholarship every year with faculty-specific deadlines.",
    meta_title="Amsterdam Merit Scholarship, MSc Computational Science",
    meta_description="One UvA Amsterdam Merit Scholarship of EUR 26,125 for non-EU/EEA master's students in Computational Science. Deadline: 15 January 2027.",
    applicant_notes=("- Only one award is available for this programme, so competition is high.\n"
                     "- You must still pay full tuition fees; the grant is paid in monthly instalments.\n"
                     "- Keep your motivation letter within 500 words.\n"
                     "- You must have finished your last academic programme no more than 3 years ago."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if they do not hold EU/EEA or Swiss nationality and meet the other conditions, such as admission to the programme and finishing their last degree within 3 years.\n"
         "Q: How much is the scholarship?\nA: EUR 26,125, paid in monthly instalments. It does not replace tuition fees, which you still pay.\n"
         "Q: What is the deadline?\nA: 15 January 2027. Selection is in March and results are sent in April.\n"
         "Q: How many awards are there?\nA: One AMS for the September 2027 start of this programme.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. The master's programme has its own English requirements.\n"
         "Q: How do I apply?\nA: Tick the UvA scholarship box on your master's application form and include a motivation letter of at most 500 words and a CV.")))

UTSU = "https://www.utwente.nl/en/education/scholarship-finder/university-of-twente-scholarship/"
items.append(base(
    kind="scholarship", slug="university-of-twente-scholarship-uts-master-2027-28",
    title="University of Twente Scholarship (UTS) for Non-EU/EEA Master's Students (2027/28)",
    organization="University of Twente", organization_type="university", country_code="NL", city="Enschede",
    education_levels=["masters"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown",
    field_of_study="Qualifying master's programmes at the University of Twente, from Applied Mathematics and Computer Science to Sustainable Energy Technology (not ITC programmes)",
    min_qualification="Admission to a qualifying UT master's programme starting in September 2027, non-EU/EEA status, and a position in the best 5 to 10 percent of your graduation class",
    duration="One year, with a possible second year for two-year programmes",
    funding_coverage="EUR 3,000 to EUR 22,000 for one year, as a contribution to study-related costs. It is not paid against tuition fees and is not a full scholarship.",
    summary="The University of Twente Scholarship gives excellent non-EU/EEA master's students EUR 3,000 to 22,000 for one year. Apply by 1 April 2027 after you are admitted.",
    overview=("The University of Twente Scholarship (UTS) is for excellent students from non-EU/EEA countries applying for a master's programme at the University of Twente. It is worth EUR 3,000 to EUR 22,000 for one year. The page says it is meant as compensation for study-related costs and that no costs, such as tuition fees, are paid on your behalf. It is not a full scholarship, and you must be sure you can pay the remaining costs.\n\n"
              "For a two-year programme, a recipient can receive an additional UTS of the same amount for the second year, provided they reach an average grade of 7 out of 10 and at least 50% of the European credits by the end of the third quartile of the first year. UTS recipients on programmes starting in September 2027 can also be considered for the Kipaji Scholarship, which has its own requirements.\n\n"
              "The scholarship application is separate from your admission application. You must first be provisionally admitted to a qualifying master's programme, then apply with your student number. The page says the application form opens on 15 October 2026 and closes on 1 April 2027 at 16:00 CET, with results announced in the first week of May 2027."),
    organization_info="The University of Twente is a public research university in Enschede, the Netherlands.",
    eligibility=("- You must be from a non-EU/EEA country on the official list of eligible countries. Pakistan is on that list.\n"
                 "- You must have been (provisionally) admitted to a qualifying UT master's programme starting in September 2027 and have a student number.\n"
                 "- You must meet the general English language test requirement you provided in your academic application.\n"
                 "- You must meet the conditions for a Dutch entry visa, if applicable, and not be eligible for a Dutch study loan.\n"
                 "- You must belong to the best 5 to 10 percent of your graduation class at your home university.\n"
                 "- You must not have graduated from a UT (under)graduate programme. The UTS is not available to current UT students, EU/EEA students, ITC master's students, pre-master's students, or students who pay the statutory tuition fee.\n"
                 "- You can receive only one UT scholarship."),
    required_documents="Your UT student number and an admission (provisional) letter for a qualifying master's programme. The page does not list further documents; the scholarship form on the UT site shows what to submit.",
    application_procedure=("1. Apply for a qualifying master's programme at the University of Twente and obtain a (conditional) admission letter. Results can take up to 8 weeks.\n"
                           "2. Open the scholarship application form with your student number.\n"
                           "3. Submit it by 16:00 CET on 1 April 2027.\n"
                           "4. Results are announced in the first week of May 2027."),
    important_dates="- Application form opens: 15 October 2026, 09:00 CET\n- Application deadline: 1 April 2027, 16:00 CET\n- Results: first week of May 2027",
    language_details="You must meet the general English language test requirement of your master's programme. The scholarship page lists no separate test.",
    official_source_url=UTSU, application_url=UTSU,
    deadline_date="2027-04-01", deadline_note="The form closes at 16:00 CET on 1 April 2027 for programmes starting in September 2027. You need an admission letter first, which can take up to 8 weeks.",
    verification_notes="Award value, eligibility, exclusions, second-year rules, dates and the eligible-country list (Pakistan included) read on the official University of Twente scholarship page on 13 Dec 2026. The eligible-country list is shown as a long list on the page.",
    recurring=1, next_cycle_note="The University of Twente publishes the Scholarship each admission year with a new deadline.",
    meta_title="University of Twente Scholarship (UTS) 2027-28",
    meta_description="University of Twente awards EUR 3,000 to 22,000 to excellent non-EU/EEA master's students. Deadline: 1 April 2027.",
    applicant_notes=("- Apply for admission as early as possible, because you need an admission letter before the scholarship form.\n"
                     "- The scholarship is not a full scholarship, and tuition fees are not paid on your behalf.\n"
                     "- Only students in the best 5 to 10 percent of their class should apply.\n"
                     "- The second-year amount depends on your first-year grade average and credits."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Pakistan is on the official list of eligible countries, provided you do not pay the statutory tuition fee and are not an EU/EEA or current UT student.\n"
         "Q: How much is the scholarship?\nA: EUR 3,000 to EUR 22,000 for one year. It is a contribution to study-related costs, not a full scholarship.\n"
         "Q: What is the deadline?\nA: 1 April 2027 at 16:00 CET. The form opened on 15 October 2026.\n"
         "Q: Do I need to be admitted first?\nA: Yes. You must be provisionally admitted to a qualifying master's programme before you can apply.\n"
         "Q: Is IELTS required?\nA: You must meet the general English test requirement of your programme. The scholarship page lists no separate test.\n"
         "Q: Can I get it for a second year?\nA: On a two-year programme you can receive an additional UTS for year two if you reach an average grade of 7 and at least 50% of the credits by the third quartile of year one.")))

WES = "https://registrar.uwo.ca/student_finances/scholarships_awards/admission/national_scholarship_program.html"
items.append(base(
    kind="scholarship", slug="western-university-international-presidents-entrance-scholarships-2027-28",
    title="Western University International President's Entrance Scholarships (Undergraduate, 2027-28)",
    organization="Western University", organization_type="university", country_code="CA", city="London, Ontario",
    education_levels=["undergrad"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown",
    field_of_study="Undergraduate programmes at Western's main campus (the page lists no field restriction)",
    min_qualification="Outstanding academic performance, a nomination from your school, an application to Western's main campus and full-time registration",
    duration="Four years",
    funding_coverage="Three International President's Entrance Scholarships of $100,000 each, plus the Neen Hodgins President's International Entrance Scholarship of up to $100,000, paid at $25,000 per academic year for four years.",
    summary="Western University in Canada offers entrance awards of up to $100,000 for international undergraduates through its National Scholarship Program. Your school must nominate you, and the deadline is 14 February 2027.",
    overview=("Western's National Scholarship Program recognises all-round excellence: outstanding academic performance, creative and innovative thought, a passion for learning, achievement in activities such as the arts and athletics, and a commitment to community service. Most National Scholarships are only for Canadian citizens and permanent residents, but the page lists scholarships specifically for international students: three International President's Entrance Scholarships of $100,000 each and one Neen Hodgins President's International Entrance Scholarship of up to $100,000, payable at $25,000 per academic year for four years.\n\n"
              "A school nomination is required. Each school can nominate up to five students, and the page says schools may include international students among their nominees. Nominees apply through the online application for international (visa) students, with a transcript provided by the school and a reference letter from the school. International applicants are considered only for the international scholarships.\n\n"
              "The scholarships are available only at Western's main campus, and you must also apply for admission to Western's main campus and register as a full-time student. The online application for the 2027-28 year opened in mid-November 2026 and closes on 14 February 2027 at 11:59 pm EST. The page gives dollar amounts without naming the currency; Western is a Canadian university."),
    organization_info="Western University is a public research university in London, Ontario, Canada.",
    eligibility=("- You must apply as an international (visa) student; international applicants are considered only for the international scholarships.\n"
                 "- Your school must nominate you. Each school may nominate up to five students, and the nomination is for the program as a whole rather than for a specific scholarship.\n"
                 "- You must apply for admission to Western's main campus and register as a full-time student.\n"
                 "- You should show outstanding academic performance, creative and innovative thought, achievement in areas such as the arts and athletics, and a commitment to community service.\n"
                 "- The National Scholarship Program is not available at Western's affiliated campuses, and Faculty Entrance Scholarships are only available in the faculty that awards them."),
    required_documents=("- The online National Scholarship application for international (visa) students.\n"
                        "- A school nomination.\n"
                        "- A transcript, provided by your school.\n"
                        "- A reference letter from your school.\n"
                        "- A supplemental application form, only if you also want to be considered for the Beryl Ivey Continuing Entrance Scholarship or the Neen Hodgins National Entrance Scholarship."),
    application_procedure=("1. Ask your school about its nomination process and secure its nomination.\n"
                           "2. Apply for admission to Western's main campus.\n"
                           "3. Complete the online National Scholarship application for international students, which asks for your application reference.\n"
                           "4. Make sure your school sends the transcript and reference letter, and submit everything by 11:59 pm EST on 14 February 2027."),
    important_dates="- Application available: mid-November 2026\n- Application deadline: 14 February 2027, 11:59 pm EST",
    language_details="Not specified on the scholarship page. Western's English proficiency requirements for admission apply.",
    official_source_url=WES, application_url=WES,
    deadline_date="2027-02-14", deadline_note="The page gives 14 February 2027 at 11:59 pm EST as the deadline for the online application and all supporting documents.",
    verification_notes="Scholarship list and values, school-nomination rule, international applicant rules, checklist and deadline read on the official Western University Registrar page for 2027-28 on 13 Dec 2026. The page does not name the currency of the dollar amounts and does not state a language test for the scholarship itself.",
    recurring=1, next_cycle_note="Western runs the National Scholarship Program every year with a new deadline.",
    meta_title="Western University International Entrance Scholarships",
    meta_description="Entrance awards of up to $100,000 for international undergraduates at Western University, Canada. Deadline: 14 February 2027.",
    applicant_notes=("- Your school must nominate you, so speak to your counsellor well before the deadline.\n"
                     "- Only international (visa) applicants use the international application and are assessed for the international awards.\n"
                     "- Your school must supply the transcript and reference letter.\n"
                     "- You must also apply for admission to Western's main campus."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, as international (visa) students, through a school nomination. The page lists scholarships specifically for international students and does not limit them by country.\n"
         "Q: How much are the scholarships worth?\nA: Three International President's Entrance Scholarships are $100,000 each. The Neen Hodgins President's International Entrance Scholarship is up to $100,000, paid at $25,000 per academic year for four years.\n"
         "Q: What is the deadline?\nA: 14 February 2027 at 11:59 pm EST.\n"
         "Q: Do I need a school nomination?\nA: Yes. Each school can nominate up to five students for the program.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Western's admission requirements apply.\n"
         "Q: Which level is this for?\nA: First-year undergraduate entrance at Western's main campus.")))

WAT = "https://uwaterloo.ca/future-students/financing/science"
items.append(base(
    kind="scholarship", slug="waterloo-faculty-of-science-international-student-scholarships-2027",
    title="University of Waterloo Faculty of Science International Student Scholarships (Undergraduate, 2027)",
    organization="University of Waterloo", organization_type="university", country_code="CA", city="Waterloo, Ontario",
    education_levels=["undergrad"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown",
    field_of_study="Undergraduate programmes in Waterloo's Faculty of Science, excluding the Waterloo Medical Sciences/SGU Doctor of Medicine pathway",
    min_qualification="International fee-paying (visa) student who has applied for admission to a Faculty of Science undergraduate programme; offer of admission needed before an award",
    duration="Four years for the renewable awards; one award for the others",
    funding_coverage="10 renewable scholarships with a total value of $80,000 each ($20,000 a year for four years) and 5 scholarships of $25,000 each.",
    summary="Waterloo's Faculty of Science offers up to $1.3 million in awards to international undergraduates: 10 renewable awards worth $80,000 each and 5 of $25,000. Apply in the applicant portal by 15 February 2027.",
    overview=("To support international students in its Faculty of Science, the University of Waterloo provides up to $1.3 million in scholarships. There are 10 renewable scholarships worth $80,000 in total each, paid as $20,000 a year for four years, and 5 scholarships worth $25,000 each. The page gives dollar amounts without naming the currency; Waterloo is a Canadian university.\n\n"
              "To be eligible, you must be an international fee-paying (visa) student who has applied for admission to an undergraduate programme in the Faculty of Science. Awards are based on academic achievement, the impact a scholarship will have on your studies, and what motivates you to become a scientist. Scholarships are awarded only after you have received an offer of admission to a Faculty of Science programme. The renewable scholarships depend on keeping an 80% overall cumulative average each term.\n\n"
              "You apply through the Waterloo applicant portal, where the application appears from late December. The deadline is 15 February 2027."),
    organization_info="The University of Waterloo is a public research university in Waterloo, Ontario, Canada.",
    eligibility=("- You must be an international fee-paying (visa) student. The page states no nationality restriction.\n"
                 "- You must have applied for admission to an undergraduate programme in Waterloo's Faculty of Science (excluding the Waterloo Medical Sciences/SGU Doctor of Medicine pathway).\n"
                 "- Awards are made only after you receive an offer of admission to a Faculty of Science programme.\n"
                 "- To keep a renewable scholarship, you must maintain an 80% overall cumulative average each term."),
    required_documents="Not specified by the official source as a list. You complete the scholarship application in the Waterloo applicant portal after you apply for admission.",
    application_procedure=("1. Apply for admission to an undergraduate programme in Waterloo's Faculty of Science.\n"
                           "2. Open the Waterloo applicant portal and find the scholarship application, which appears from late December.\n"
                           "3. Submit the application by 15 February 2027.\n"
                           "4. Scholarships are awarded only once you have an offer of admission."),
    important_dates="- Application opens in the portal: late December 2026\n- Application deadline: 15 February 2027",
    language_details="Not specified on the scholarship page. Waterloo's English proficiency requirements for admission apply.",
    official_source_url=WAT, application_url=WAT,
    deadline_date="2027-02-15", deadline_note="The page gives 15 February 2027 as the application deadline. The application appears in the applicant portal in late December.",
    verification_notes="Award numbers and values, eligibility, selection basis, renewal condition, application route and deadline read on the official University of Waterloo page on 13 Dec 2026. The page does not name the currency and does not list required documents.",
    recurring=1, next_cycle_note="Waterloo publishes these awards every year with a new deadline.",
    meta_title="Waterloo Science International Scholarships 2027",
    meta_description="Waterloo Faculty of Science offers 15 awards of $25,000 to $80,000 for international undergraduates. Deadline: 15 February 2027.",
    applicant_notes=("- You must apply for admission to a Faculty of Science programme first.\n"
                     "- The portal application appears in late December, so check it regularly.\n"
                     "- Renewable awards require an 80% overall cumulative average each term.\n"
                     "- The page offers a tips article for international applicants on the Faculty of Science website."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are an international fee-paying (visa) student who has applied to a Faculty of Science undergraduate programme. The page states no nationality restriction.\n"
         "Q: How much are the awards?\nA: There are 10 renewable scholarships worth $80,000 each ($20,000 a year for four years) and 5 scholarships of $25,000 each.\n"
         "Q: What is the deadline?\nA: 15 February 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Waterloo's admission English requirements apply.\n"
         "Q: How do I apply?\nA: Use the scholarship application in the Waterloo applicant portal after applying for admission. It appears from late December.\n"
         "Q: What do I need to keep a renewable scholarship?\nA: An 80% overall cumulative average each term.")))

KUL = "https://www.kuleuven.be/scholarships/year/2027-2028/science-fee-waiver"
items.append(base(
    kind="scholarship", slug="ku-leuven-faculty-of-science-fee-waiver-2027-2028",
    title="KU Leuven Faculty of Science Fee Waiver (Master's, 2027-2028)",
    organization="KU Leuven", organization_type="university", country_code="BE", city="Leuven",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "university"],
    language_req="unknown",
    field_of_study="Ten Faculty of Science master's programmes, including Astronomy and Astrophysics, Biology, Chemistry, Mathematics, Physics, Statistics and Data Science and Sustainable Development",
    min_qualification="Nationality of an eligible country, application for admission to an eligible master's programme, and meeting that programme's admission requirements",
    duration="The entire master's programme",
    funding_coverage="A partial tuition fee waiver. Non-EEA students from eligible countries pay EUR 5,368.60 for the 2027-2028 academic year.",
    summary="KU Leuven's Faculty of Science gives eligible non-EEA master's students, including Pakistani nationals, a partial fee waiver so that tuition is EUR 5,368.60 a year. Register by 1 March 2027.",
    overview=("To make its programmes more accessible, the KU Leuven Faculty of Science offers partial tuition fee waivers to students from a range of non-EEA countries. Eligible students pay EUR 5,368.60 in the 2027-2028 academic year, and the page says they receive a reduction in fees for the entire master's programme. The number of waivers is unlimited: every student who meets the requirements receives one.\n\n"
              "The list of eligible nationalities is based on the OECD-DAC list of ODA recipients. Least developed and low-income countries receive the waiver automatically (Procedure 1). Lower middle-income countries, which include Pakistan, India, Sri Lanka, Vietnam and the Philippines, use Procedure 2: you must register for the waiver between 1 October 2026 and 1 March 2027, and you must submit it before you start your master's programme.\n\n"
              "There is no selection procedure. If you have registered, are accepted into an eligible programme and hold an eligible nationality, the waiver is applied automatically when you receive your invoice."),
    organization_info="KU Leuven is a public research university in Leuven, Belgium.",
    eligibility=("- You must hold the nationality of an eligible country. Pakistan is listed under Procedure 2 (lower middle-income countries).\n"
                 "- You must meet the admission requirements of one of the eligible master's programmes: Astronomy and Astrophysics; Biophysics, Biochemistry and Biotechnology; Biology; Chemistry; Geography; Geology; Mathematics; Physics; Statistics and Data Science; Sustainable Development.\n"
                 "- Under Procedure 2 you must register for the waiver before the deadline and before you start the master's programme; once started, you can no longer apply.\n"
                 "- The waiver is for non-EEA students."),
    required_documents="Procedure 2: proof that you have submitted an application for admission to KU Leuven (or, for students in Flanders, proof of enrolment in or a diploma from a Flemish programme that gives direct access). Procedure 1 needs no extra documents.",
    application_procedure=("1. Apply for admission to an eligible Faculty of Science master's programme at KU Leuven.\n"
                           "2. If your nationality is listed under Procedure 2, register for the waiver with the online form between 1 October 2026 and 1 March 2027 and attach proof of your admission application.\n"
                           "3. If you are admitted and eligible, the waiver is applied automatically when you receive your tuition invoice. There is no separate notification."),
    important_dates="- Registration opens: 1 October 2026\n- Procedure 2 registration deadline: 1 March 2027\n- Procedure 1 (least developed and low-income countries): no deadline",
    language_details="Not specified on the scholarship page. Each master's programme has its own English requirements.",
    official_source_url=KUL, application_url=KUL,
    deadline_date="2027-03-01", deadline_note="Pakistan falls under Procedure 2, which has a registration deadline of 1 March 2027. Procedure 1 countries have no deadline.",
    verification_notes="Fee amount, eligible programmes, eligible-nationality lists (Pakistan under Procedure 2), procedures, documents and registration dates read on the official KU Leuven scholarships page for 2027-2028 on 13 Dec 2026.",
    recurring=1, next_cycle_note="KU Leuven publishes the waiver for each academic year.",
    meta_title="KU Leuven Faculty of Science Fee Waiver 2027-28",
    meta_description="KU Leuven Science gives eligible non-EEA master's students, including Pakistanis, a fee waiver. Deadline: 1 March 2027.",
    applicant_notes=("- Pakistani applicants use Procedure 2 and must register for the waiver; it is not automatic.\n"
                     "- Register before you start your master's programme, because you cannot apply afterwards.\n"
                     "- This is a partial waiver, not a full scholarship: you still pay EUR 5,368.60 a year.\n"
                     "- Do not email the university to ask whether you will receive the waiver, as the page asks."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Pakistan is on the official list of eligible nationalities under Procedure 2, which requires registration by 1 March 2027.\n"
         "Q: How much will I pay?\nA: Eligible non-EEA students pay EUR 5,368.60 for the 2027-2028 academic year.\n"
         "Q: What is the deadline?\nA: 1 March 2027 for Procedure 2 countries such as Pakistan.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Each programme has its own English requirements.\n"
         "Q: Is there a selection process?\nA: No. Everyone who registers, is admitted to an eligible programme and holds an eligible nationality receives the waiver.\n"
         "Q: Which programmes qualify?\nA: Ten Faculty of Science master's programmes, including Physics, Chemistry, Mathematics, Biology, and Statistics and Data Science.")))

MAU = "https://mau.se/en/education/scholarships/"
items.append(base(
    kind="scholarship", slug="malmo-university-masters-scholarship-autumn-2027",
    title="Malmö University Master's Scholarship (Non-EU/EEA Students, Autumn 2027)",
    organization="Malmö University", organization_type="university", country_code="SE", city="Malmö",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown",
    field_of_study="English-taught master's programmes at Malmö University",
    min_qualification="Admission to your first-choice English-taught master's programme through the first admissions round, and an obligation to pay tuition fees in Sweden",
    duration="One year, continuing for the second year of a two-year programme if progression criteria are met",
    funding_coverage="Partial or up to the full tuition fee. It does not cover living expenses.",
    summary="Malmö University gives a limited number of master's scholarships covering part or all of the tuition fee to non-EU/EEA students. Apply in the first admissions round, which closes on 15 January 2027.",
    overview=("Each year Malmö University offers a limited number of scholarships to qualified master's students from outside the EU/EEA and Switzerland who must pay tuition fees. They cover partial or up to the full tuition fee but not living expenses, and are awarded on academic merit, experience and motivation. Students admitted to a two-year programme keep the scholarship for the second year if they complete the first year and meet the progression criteria (at least 22.5 credits a semester and 45 credits an academic year).\n\n"
              "To be eligible, you must have applied in the first admissions round, ranked an English-taught Malmö master's programme first, been admitted to that first choice, and be required to pay tuition fees in Sweden. Admitted students are told how to apply for the scholarship after the notification of selection results. Selection is based on previous academic excellence, the experience in your CV and your ability to motivate social engagement through your chosen programme.\n\n"
              "The university's admissions page gives the first admission round for autumn 2027 as 16 October to 15 January. Applicants offered a scholarship are notified by the end of April. The scholarship page itself is not dated to a year, and the deadline to pay tuition fees is 10 May."),
    organization_info="Malmö University is a public university in Malmö, Sweden.",
    eligibility=("- You must be required to pay tuition fees for university studies in Sweden, which generally applies to students from outside the EU/EEA and Switzerland.\n"
                 "- You must have applied in the first admissions round.\n"
                 "- You must have chosen an English-taught master's programme at Malmö University as your first choice (ranked 1 of 4) on University Admissions.\n"
                 "- You must have been admitted to your first-choice programme.\n"
                 "- You must pay the application fee to University Admissions."),
    required_documents="The master's application through University Admissions, with the application fee paid. Admitted students receive instructions for the scholarship application after the selection results. The page says selection draws on your academic record and the experience described in your CV.",
    application_procedure=("1. Apply to a Malmö University English-taught master's programme through University Admissions in the first admissions round and rank it first. Pay the application fee.\n"
                           "2. Wait for the notification of selection results. Admitted students then receive instructions for the scholarship application.\n"
                           "3. Applicants offered a scholarship are notified by the end of April; others are not notified individually.\n"
                           "4. Pay the tuition fee by the deadline of 10 May if you are not awarded a scholarship."),
    important_dates="- First admission round for autumn 2027: 16 October 2026 to 15 January 2027\n- Scholarship decisions: by the end of April 2027\n- Tuition fee payment deadline: 10 May",
    language_details="Not specified on the scholarship page. English-taught master's programmes have their own English requirements.",
    official_source_url=MAU, application_url=MAU,
    deadline_date="2027-01-15", deadline_note="The scholarship requires you to apply in the first admissions round for autumn 2027, which closes on 15 January 2027 according to Malmö's admissions page.",
    verification_notes="Scholarship terms, eligibility, selection basis and notification timing read on the official Malmö University scholarships page, and the 16 October to 15 January first-round dates read on its admissions page, on 13 Dec 2026. The scholarship page does not name the intake year, so the listing applies the autumn 2027 admission round.",
    recurring=1, next_cycle_note="Malmö University offers the scholarship every year.",
    meta_title="Malmö University Master's Scholarship Autumn 2027",
    meta_description="Malmö University tuition fee scholarships for non-EU/EEA master's students. Apply in the first round. Deadline: 15 January 2027.",
    applicant_notes=("- Rank a Malmö English-taught master's programme as your first choice and apply in the first round.\n"
                     "- Only a few scholarships are granted each year, so plan how to pay your tuition if you do not receive one.\n"
                     "- Admitted students receive scholarship instructions after the selection results.\n"
                     "- The tuition fee payment deadline is 10 May."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are required to pay tuition fees in Sweden, apply in the first admissions round, rank an English-taught Malmö master's programme first and are admitted to it.\n"
         "Q: How much does it cover?\nA: Partial or up to the full tuition fee. It does not cover living expenses.\n"
         "Q: What is the deadline?\nA: The first admission round for autumn 2027 closes on 15 January 2027. Decisions come by the end of April.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your programme has its own English requirements.\n"
         "Q: How do I apply?\nA: Apply through University Admissions with the programme ranked first. Admitted students then receive scholarship instructions.\n"
         "Q: Is it renewed for a two-year programme?\nA: Yes, if you complete the first year and meet the progression criteria of at least 22.5 credits a semester and 45 credits an academic year.")))

# =================================================================== ESO SUMMER RESEARCH PROGRAMME
ESO = "https://www.eso.org/sci/meetings/2027/SummerResearch2027.html"
items.append(base(
    kind="job", slug="eso-summer-research-programme-2027-garching",
    title="ESO Summer Research Programme 2027 (Garching, Germany)",
    organization="ESO (European Southern Observatory)", organization_type="other", country_code="DE", city="Garching (near Munich)",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="", salary_verified=0,
    summary=("A fully funded six-week research placement at ESO Headquarters in Garching, from 28 June to 6 August 2027, for STEM students who have not yet started a PhD. "
             "Open to any nationality, with priority for ESO member states, Chile and Australia. Apply by 31 January 2027."),
    overview=("For six weeks in summer 2027, the European Southern Observatory (ESO) hosts its Summer Research Programme at its headquarters in Garching, Germany. The fully funded programme gives university students interested in astronomy and astrophysics, who have not yet started a PhD, research experience alongside astronomers based at ESO. Projects cover areas such as planets, galaxies and cosmology, and there is a series of lectures, a mini-workshop, a planetarium visit, an ELT instrumentation visit and social activities. The programme runs from 28 June to 6 August 2027 and you must be able to attend all six weeks.\n\n"
              "ESO covers travel costs to and from Garching and arranges accommodation in a shared apartment, with electricity, heating and internet included. Students receive an allowance intended to cover that accommodation and basic living expenses. The page says the net amount varies with the accommodation and personal circumstances, so the amount is not specified by the official source. Successful students must obtain any visa they need to work in Germany.\n\n"
              "The page says applications are accepted from students of any nationality, but selection gives priority to students with the nationality of an ESO member state, Chile or Australia. Applicants choose one of seven research projects, upload a motivation letter, a CV and a short research plan, and arrange for one reference letter through the ESO Recruitment Portal."),
    organization_info="ESO is an intergovernmental astronomy organisation with its headquarters in Garching, Germany, that operates observatories such as the VLT and ALMA and is building the ELT.",
    eligibility=("- You must be a university student in a STEM field who has not yet started a PhD programme and has completed at least two years of your degree by 30 June 2027.\n"
                 "- The programme is open to students of any nationality. Final selection gives priority to students with the nationality of an ESO member state, Chile or Australia; the country of your university is not considered.\n"
                 "- Eligible degrees include astronomy, physical science, computer science, IT, engineering, statistics or maths. You are expected to have some knowledge of physics, programming and data analysis, and preferably astronomy.\n"
                 "- You must be proficient in spoken and written English and able to attend the full six weeks, 28 June to 6 August 2027.\n"
                 "- If you need a visa to work in Germany, you are responsible for obtaining it. ESO Human Resources provides documents for the visa request."),
    required_documents=("- A motivation letter of at most one page, covering your motivation for the programme and for the chosen project.\n"
                        "- A CV with your highest qualification to date, programming languages and level, astronomical software experience, other technical skills, and workshops or conferences attended.\n"
                        "- A research plan of at most half a page describing a past research project and the skills you gained; if you have no experience, you must still upload a PDF explaining this.\n"
                        "- One reference letter from a lecturer or professor, requested through the portal and submitted before the deadline."),
    application_procedure=("1. Check the eligibility requirements and review the seven research projects. Choose one project to apply for; you can name a second as an alternative.\n"
                           "2. Ask your referee for agreement to write a letter before the deadline.\n"
                           "3. Open the application for your first-choice project in the ESO Recruitment Portal and press Apply now.\n"
                           "4. Enter your referee's name and email so the portal sends them the invitation to upload the letter.\n"
                           "5. Upload your motivation letter, CV and research plan and submit by 23:59 CET on 31 January 2027. Applications sent by email are not considered.\n"
                           "6. Results and interview requests follow in late March 2027, and offers must be accepted by mid April 2027."),
    important_dates="- Applications open: 7 December 2026\n- Application and reference letter deadline: 31 January 2027, 23:59 CET\n- Results and interview requests: late March 2027\n- Accept offers by: mid April 2027\n- Programme: 28 June to 6 August 2027",
    language_details="Proficiency in spoken and written English, the working language of the programme, is required.",
    official_source_url=ESO, application_url="https://www.eso.org/sci/meetings/2027/SummerResearch2027/application_procedure.html",
    deadline_date="2027-01-31", deadline_note="The official eligibility page gives 31 January 2027 at 23:59 CET as the deadline for the form and the reference letter.",
    verification_notes=("Programme dates, eligibility and priority rules, funding items, application steps, documents and key dates read on the official ESO Summer Research Programme 2027 pages on 13 Dec 2026. "
                        "The allowance amount is not specified by the official source. Priority is given to students from ESO member states, Chile and Australia, which makes the programme more competitive for other nationalities."),
    meta_title="ESO Summer Research Programme 2027 | Garching",
    meta_description="Six-week funded astronomy research placement at ESO in Garching, 28 June to 6 August 2027. Deadline: 31 January 2027.",
    applicant_notes=("- Priority goes to students from ESO member states, Chile and Australia, so applicants from other countries face stronger competition.\n"
                     "- You can apply for one project only. Name a second project in your motivation letter if you like.\n"
                     "- Ask your referee early, because the letter must arrive before the 31 January deadline.\n"
                     "- You must have completed at least two years of your degree by 30 June 2027 and not yet started a PhD."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. The page says applications are accepted from students of any nationality, although final selection gives priority to nationals of ESO member states, Chile and Australia. You are responsible for obtaining any visa for Germany.\n"
         "Q: Is it paid?\nA: The programme is fully funded: ESO covers travel and arranges accommodation, and students receive an allowance for living costs. The amount is not specified by the official source.\n"
         "Q: What is the deadline?\nA: 31 January 2027 at 23:59 CET, for both the form and the reference letter.\n"
         "Q: Who can apply?\nA: STEM students who have not yet started a PhD and have completed at least two years of their degree by 30 June 2027.\n"
         "Q: How many projects can I apply for?\nA: One. You can mention interest in a second project in your motivation letter.\n"
         "Q: How long is the programme?\nA: Six weeks, from 28 June to 6 August 2027, in Garching, and you must attend all of it.")))

out = pathlib.Path(__file__).with_name("batch08.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
