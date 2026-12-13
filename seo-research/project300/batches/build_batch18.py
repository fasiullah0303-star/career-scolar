#!/usr/bin/env python3
"""Batch 18: Tampere tuition scholarship, two Max Planck institute internships and seven Inria research internships,
all read on official pages on 13 Dec 2026. Run: python3 build_batch18.py -> writes batch18.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, schol, intern, VISA

items = []

# ---- reuse the Inria helper from batch 14 (same wording rules, same disclosures)
_src = pathlib.Path(__file__).with_name("build_batch14.py").read_text(encoding="utf-8")
_seg = _src[_src.index("BASE_URL ="):_src.index("items.append(inria_intern(")]
ns = dict(acad_job=acad_job, base=base, faq=faq, bullets=bullets, steps=steps, VISA=VISA)
exec(_seg, ns)
inria_intern = ns["inria_intern"]
ns["CENTRES"].update({
    "saclay": "The vacancy page places the team at the Inria Saclay Center, created in 2008 at the heart of the Paris-Saclay cluster, which works with the Université Paris-Saclay and the Institut Polytechnique de Paris.",
    "toulouse": "The vacancy page places the internship within the ELISE team at IRIT on the University of Toulouse campus, and gives the Inria Saclay-Île-de-France Research Centre, established in 2008 with 40 project teams and 44 nationalities among its staff, as the Inria centre.",
})
ns["INRIA_LANG"].update({
    "10692": "The vacancy page lists good communication skills in English and says fluent English is a must.",
    "10779": "The vacancy page lists a good level of spoken and written English as a valued skill.",
})

# ================================================================ Tampere University tuition fee scholarship
FUND = ["partially_funded", "tuition_waiver", "merit", "university"]
items.append(schol(
    slug="tampere-university-tuition-fee-scholarship-masters-2027-50-percent",
    url="https://www.tuni.fi/en/tau/financial-matters/tuition-fees-and-scholarships",
    app_url="https://www.tuni.fi/en/tau/masters-programmes/applying",
    title="Tampere University Tuition Fee Scholarship for Fee-Paying Master's Applicants (2027 Admission, 50% of Tuition)",
    org="Tampere University", cc="FI", city="Tampere", levels=["masters", "ms"], funding=FUND,
    field="English-taught master's programmes at Tampere University (scholarships are not awarded in all programmes)",
    minq="Highly selective; awarded on an overall academic assessment of the application, educational documents and the scholarship letter where the programme asks for one",
    duration="Programme duration, at most the normative two academic years for a master's degree",
    coverage="50% of the tuition fees for the programme duration. The page gives the 2027 master's tuition fee as EUR 12,000 per academic year.",
    summary="Tampere University awards a small number of 50% tuition fee scholarships to the strongest fee-paying applicants to English-taught master's programmes. You apply through your admission application on Studyinfo.fi between 14 December 2026 and 7 January 2027.",
    paras=["Tampere University offers tuition fee scholarships to a limited number of the best-performing fee-paying applicants. Fee-paying students are citizens of countries outside the European Union, the European Economic Area and Switzerland who study in English-taught bachelor's or master's programmes. The page calls the scholarship highly selective: only individual scholarships are awarded each year, they are not awarded in all programmes, and in the 2026 admission a total of nine were awarded across all bachelor's and master's programmes. A scholarship awarded at admission covers 50% of the tuition fees for the programme duration.",
           "There is no separate scholarship form. You apply for the scholarship as part of your application for admission, in the same online application on Studyinfo.fi, during the application period. The admissions committee evaluates all the information in your application, including your educational documents, and the scholarship application letter where the programme requires one, in an overall academic assessment. The decision on the scholarship is communicated together with the information on admission. Scholarships are not available in the open university route or in transfer applications. A student found guilty of plagiarism is not eligible.",
           "For the master's programmes the application period runs from 14 December 2026 at 8.00 to 7 January 2027 at 23.59 (UTC+2), and attachments must be uploaded by 14 January 2027. Admission results are published on 23 March 2027, and the deadline to accept the study place in order to take advantage of the possible scholarship is 31 May 2027. The page lists a 100 euro application fee. Fee-paying students who are not awarded a scholarship can use an early bird offer of a 2,000 euro reduction on the first-year tuition fee. The bachelor's application dates were not read for this listing."],
    orginfo="Tampere University is a public university in Tampere, Finland.",
    elig=["You must be a fee-paying student: a citizen of a country outside the EU, EEA or Switzerland applying to an English-taught master's programme.", "You must apply for the programme during the master's application period and apply for the scholarship within the same online application on Studyinfo.fi.", "The scholarship is not awarded in all programmes and is not available in the open university route or in transfer applications.", "Selection is on an overall academic assessment; a student found guilty of plagiarism is not eligible.", "The total duration of the scholarship may not exceed the normative duration of the degree (two academic years for a master's degree)."],
    docs="The documents required for admission, including educational documents, uploaded to the Studyinfo.fi application by 14 January 2027, and a scholarship application letter where the programme asks for one. Not specified by the official source beyond this.",
    how=["Choose an English-taught master's programme at Tampere University and check that you are a fee-paying student.", "Fill in the online application on Studyinfo.fi between 14 December 2026 and 7 January 2027 and apply for the scholarship in the same application.", "Pay the application fee by the deadline in the email from Studyinfo.fi and upload all attachments by 14 January 2027.", "Wait for the admission results on 23 March 2027; the scholarship decision comes with the admission decision."],
    dates="- Application period: 14 December 2026 (8.00) to 7 January 2027 (23.59), UTC+2\n- Attachment deadline: 14 January 2027 (23.59), UTC+2\n- Admission results: 23 March 2027\n- Deadline to accept the study place to take advantage of the possible scholarship: 31 May 2027 (23.59), UTC+3",
    lang="Not specified on the scholarship page. The language requirements of your master's programme apply.",
    deadline_note="The deadline is the end of the master's application period (7 January 2027, 23.59 UTC+2). Attachments are due by 14 January 2027. The bachelor's application dates were not read.",
    notes="Value, selection, how to apply, tuition figures and the master's admission dates read on the official Tampere University tuition fees and scholarships page and the master's application page on 13 Dec 2026. The listing covers the master's application period only; bachelor's dates were not read. The page does not give the number of scholarships for 2027 (nine in the 2026 admission).",
    meta_title="Tampere University 50% Tuition Scholarship 2027",
    meta_desc="Apply with your master's application on Studyinfo.fi by 7 January 2027 for a 50% tuition fee scholarship at Tampere University, Finland.",
    deadline="2027-01-07",
    tips=["Apply for the scholarship inside the same Studyinfo.fi admission application; there is no separate form.", "Competition is very strong: the page says nine scholarships were awarded across all programmes in the 2026 admission.", "If you are not awarded a scholarship, the early bird offer reduces the first-year fee by EUR 2,000."],
    qa=[("Can Pakistani students apply?", "Yes. The scholarship is for fee-paying students, who are citizens of countries outside the EU, EEA and Switzerland, and the page names no country restriction."),
        ("How much is the scholarship?", "A scholarship awarded at admission covers 50% of the tuition fees for the programme duration. The page gives the 2027 master's tuition fee as EUR 12,000 per academic year."),
        ("How do I apply?", "Apply in the same online application on Studyinfo.fi that you use to apply for admission, during the application period."),
        ("What is the deadline?", "The master's application period ends on 7 January 2027 at 23.59 (UTC+2). Attachments are due by 14 January 2027."),
        ("How many scholarships are there?", "The page says only individual scholarships are awarded each year and gives nine for the 2026 admission across all bachelor's and master's programmes. It does not give a 2027 number."),
        ("What if I do not get the scholarship?", "Fee-paying students who were not awarded a scholarship can use the early bird offer, a EUR 2,000 reduction on first-year tuition for accepting and paying within 21 days.")],
    cycle="Tampere University awards tuition fee scholarships at each year's admission; the 2027 round is the one open now."))

# ================================================================ Max Planck Institute for Astrophysics (Garching) internships
items.append(intern(
    slug="max-planck-institute-for-astrophysics-garching-student-internship",
    url="https://www.mpa-garching.mpg.de/428417/Internships", title="Max Planck Institute for Astrophysics Student Internship, Garching (Theoretical Astrophysics, Minimum Four Weeks)",
    org="Max Planck Institute for Astrophysics (MPA)", otype="other", cc="DE", city="Garching",
    salary="", salary_verified=0,
    summary="The Max Planck Institute for Astrophysics near Munich takes university students for internships of at least four weeks in theoretical astrophysics. Applications are accepted at any time, and the institute asks for them three to four months before your start.",
    overview=("The Max Planck Institute for Astrophysics (MPA) offers internships to university students who are interested in astrophysics. The page notes that applications far outnumber the internships the institute can supervise, and that the institute works mainly on theoretical problems. The general requirements are above-average school-leaving or bachelor's marks (to be attached as PDF certificates), an interest in astrophysics, good computing and programming skills, and a minimum time schedule of four weeks. The institute does not accept applications for shorter periods.\n\n"
              "Applications should be written in English and include a cover letter that states your expectations and any research field you are interested in, your preferred period for the internship, and your certificates where available. You send the application through the institute's encrypted application portal. The page asks you to contact the institute at least three to four months before you would like to begin because of the large pool of applications, and says it does not send rejection letters or feedback; you only hear back if you are admitted.\n\n"
              "The same page states that enquiries and applications for internships, Bachelor's and Master's theses are accepted at any time, so this listing is rolling and has no fixed closing date. The page does not state whether the internship is paid, and it gives no visa or housing information."),
    orginfo="The Max Planck Institute for Astrophysics (MPA) is a research institute of the Max Planck Society in Garching near Munich, Germany, working mainly on theoretical astrophysics.",
    elig=["You must be a university student interested in astrophysics; the page also lists high school (Abitur) marks or bachelor marks higher than average.", "You need good computing and programming skills and an interest in theoretical problems.", "The internship must last at least four weeks; shorter periods are not accepted.", "Your application must be written in English and include a cover letter, your preferred period and certificates as PDF files.", "Nationality: the page names no restriction. Visa and work-permit support: Not specified by the official source."],
    docs=["A cover letter stating your expectations and any field of interest.", "Your preferred period for the internship.", "Certificates as PDF files (school-leaving or bachelor marks higher than average)."],
    how=["Check that you can commit to at least four weeks and that you have above-average marks and programming skills.", "Write your application in English: a cover letter, your preferred period and your certificates as PDFs.", "Submit it through the institute's application portal, at least three to four months before the preferred start date.", "Wait for a reply; the institute only contacts applicants who are admitted."],
    dates="- Applications: accepted at any time\n- Minimum duration: four weeks\n- Apply at least three to four months before the preferred start",
    lang="The application must be written in English. Not specified by the official source for other language requirements.",
    dnote="Rolling. The page says enquiries and applications for internships are accepted at any time; it asks for them three to four months before your start.",
    notes="Requirements, minimum duration, application route and the rolling-acceptance statement read on the official MPA internships page on 13 Dec 2026. The page does not state remuneration, so the listing leaves salary empty.",
    mt="MPA Garching Student Internship in Astrophysics",
    md="Internships of four weeks or more in theoretical astrophysics at a Max Planck institute in Garching, Germany. Applications accepted at any time.",
    tips=["Apply three to four months before you want to start, because applications far outnumber places.", "You will not receive a rejection letter; the institute only replies if you are admitted.", "Attach your certificates as PDF files."],
    qa=[("Can Pakistani students apply?", "The page names no nationality restriction. You must be a university student with above-average marks, an interest in astrophysics and good programming skills."),
        ("Is the internship paid?", "The page does not state remuneration. Not specified by the official source."),
        ("How long is the internship?", "At least four weeks. The institute does not accept applications for shorter periods."),
        ("What is the deadline?", "There is none. The page says applications are accepted at any time and asks you to apply at least three to four months before your start."),
        ("What language is the application in?", "English."),
        ("How do I apply?", "Send a cover letter, your preferred period and your certificates through the institute's application portal.")],
    cycle="The institute accepts internship applications throughout the year."))

# ================================================================ Max Planck Institute for the Study of Crime, Security and Law (Freiburg)
items.append(intern(
    slug="max-planck-institute-crime-security-law-freiburg-student-internship",
    url="https://www.csl.mpg.de/student-interns-and-lawyers-in-training", title="Max Planck Institute for the Study of Crime, Security and Law Student Internship, Freiburg (Law and Criminology)",
    org="Max Planck Institute for the Study of Crime, Security and Law", otype="other", cc="DE", city="Freiburg",
    salary="", salary_verified=0,
    summary="The Max Planck Institute for the Study of Crime, Security and Law in Freiburg welcomes applications from law students, and from criminology, psychology and sociology students for its criminology department. A stay of at least four weeks is recommended; apply about six months ahead.",
    overview=("The institute offers outstanding law students the opportunity to gain insight into academic work at a research institution through an internship, and offers lawyers-in-training (Rechtsreferendare) the chance to spend their elective station there. The Department of Criminology also invites excellent students of criminology, psychology or sociology to apply. The page says applications are always welcome and asks for a keen interest in criminal law, public law or criminology, shown through other internships, high grades, other activities or experience. Good knowledge of German and English and basic computer skills are listed as further assets.\n\n"
              "A full application is sent by email to the institute's career mailbox and includes a letter of application that says whether you want an internship or an elective station and whether it takes place before, during or after graduation, a tabular CV, university transcripts, a copy of your high school diploma, A-levels or equivalent, proof of completed coursework and previous internships, information about your German language skills, confirmation from your university's examination office that the internship is mandatory (the page offers forms in German and English), and the completed application form. You also state the period you would like to spend at the institute.\n\n"
              "As a rule a stay of at least four weeks is recommended. Because internships at the institute are in high demand, the page asks applicants to apply about six months before the planned start. It does not state a closing date or any remuneration, so this listing is rolling and leaves salary empty."),
    orginfo="The Max Planck Institute for the Study of Crime, Security and Law is a research institute of the Max Planck Society in Freiburg, Germany, with departments of criminology, public law and criminal law.",
    elig=["You must be a law student enrolled at a university, or a Rechtsreferendar looking for an elective station; criminology, psychology and sociology students can apply to the Department of Criminology.", "You need a keen interest in criminal law, public law or criminology, shown by other internships, high grades, other activities or experience.", "Good knowledge of German and English and basic computer skills are listed as assets.", "A stay of at least four weeks is recommended.", "Nationality: the page names no restriction. Visa and work-permit support: Not specified by the official source."],
    docs=["A letter of application stating whether you want an internship or an elective station and when it takes place relative to your graduation.", "A tabular CV and university transcripts.", "A copy of your high school diploma, A-levels or equivalent.", "Proof of completed coursework and previous internships.", "Information about your skills in the German language.", "Confirmation from your university's examination office that the internship is mandatory, and the completed application form from the page."],
    how=["Read the page and decide whether you apply as a student intern or for an elective station.", "Prepare the letter, CV, transcripts, diploma copy, proofs, German language information, examination-office confirmation and application form.", "Email the application to the institute's career mailbox shown on the page, about six months before your planned start.", "State the period you would like to spend at the institute."],
    dates="- Applications: always welcome; no closing date on the page\n- Recommended minimum stay: four weeks\n- Apply about six months before the planned start",
    lang="Good knowledge of German and English is listed as an asset; the application asks for information about your German skills.",
    dnote="Rolling. The page says applications are always welcome and asks you to apply about six months before your planned start; it gives no closing date.",
    notes="Eligibility, application documents, recommended duration and the six-month lead time read on the official institute internship page on 13 Dec 2026. The page does not state remuneration, so the listing leaves salary empty. The contact email on the page is not repeated here.",
    mt="Max Planck Institute Crime, Security and Law Internship",
    md="Student internships and elective stations for law and criminology students at a Max Planck institute in Freiburg, Germany. Apply any time.",
    tips=["Apply about six months before your planned start.", "Mention your German skills clearly, because the page asks for them.", "Include the examination-office confirmation if your internship is mandatory."],
    qa=[("Can Pakistani students apply?", "The page names no nationality restriction. You need to be an enrolled law student, a lawyer-in-training or a criminology, psychology or sociology student, with a strong interest in the field."),
        ("Is the internship paid?", "The page does not state remuneration. Not specified by the official source."),
        ("How long should I stay?", "A stay of at least four weeks is recommended."),
        ("What is the deadline?", "There is none on the page. It says applications are always welcome and asks for them about six months before the planned start."),
        ("Do I need German?", "Good knowledge of German and English is listed as an asset, and the application asks for information about your German language skills."),
        ("How do I apply?", "Send your application by email to the institute's career mailbox shown on the page, with the documents listed there.")],
    cycle="The institute accepts internship applications throughout the year."))

# ================================================================ Inria research internships
items.append(inria_intern(
    ref="10661", slug="inria-internship-world-models-for-networking-saclay-2027",
    title="Research Internship on World Models for Networking, Inria Saclay (Palaiseau, January 2027)",
    team="Saclay centre (Palaiseau)", centre="saclay", city="Palaiseau",
    summary="A two-month research internship at Inria's Saclay centre adapting the LeWorldModel (JEPA) approach to networking problems such as wireless topology and traffic, starting 4 January 2027. Apply by 31 December 2026.",
    paras=["World Models learn an internal representation of a world and predict how it evolves over time and in response to actions, which makes them natural candidates for planning and control. They are hard to train, and the page builds on the Joint-Embedding Predictive Architecture (JEPA) line of work and on LeWorldModel (LeWM), a recent model trained end to end from pixels.",
           "The internship will explore how this approach can be adapted from images to networking problems. Wireless networks are a good fit because their state, such as topology, connectivity and traffic, changes over time and in response to decisions. The work plan is to study the World Model and JEPA literature and reproduce the existing LeWM model, choose a networking application and input representation, adapt and retrain the model on it, and evaluate the results and learned representations.",
           "The candidate profile asks for a solid background in machine learning and deep learning with practical experience in Python and PyTorch, and an interest in networking (wireless is a plus but not required). Familiarity with self-supervised, representation or reinforcement learning is a plus. The remuneration line reads Gratification with no amount. The internship lasts two months from 4 January 2027, and the page gives 31 December 2026 as the deadline."],
    req=["Inria lists the level of qualification as A levels plus two years of higher education or equivalent.", "A solid background in machine learning and deep learning with practical experience in Python and PyTorch.", "An interest in networking; wireless networks are a plus but not required.", "Familiarity with self-supervised learning, representation learning or reinforcement learning is a plus."],
    start="4 January 2027", duration="2 months", deadline="2026-12-31", dl_text="31 December 2026", salary="", salary_known=False,
    meta_title="Inria World Models for Networking Internship 2027",
    meta_desc="Two-month Inria internship at Saclay adapting JEPA world models to networking problems, starting January 2027. Deadline: 31 December 2026.",
    tips=["The deadline is close, so prepare your CV and motivation letter early.", "Practical Python and PyTorch experience is the main requirement."],
    qual_text="A levels + 2 years of higher education or equivalent"))

items.append(inria_intern(
    ref="10662", slug="inria-internship-limiting-information-leakage-llm-network-applications-saclay-2027",
    title="Research Internship on Limiting Information Leakage in LLM-Based Systems for Network Applications, Inria Saclay (2027)",
    team="Saclay centre (Palaiseau)", centre="saclay", city="Palaiseau",
    summary="A two-month research internship at Inria's Saclay centre on modelling and reducing privacy leakage in LLM-based systems used for network applications, starting 4 January 2027. Apply by 31 December 2026.",
    paras=["Large language models are increasingly used to handle user requests that contain personal or sensitive information, and information from the input can be exposed beyond what is needed to answer it. The internship studies how LLM-based systems can complete a request while limiting the exposure of sensitive information, with network applications as the target domain.",
           "The main questions are how the information flows of an LLM-based system can be modelled, how privacy leakage can be formally defined and measured, and which mechanisms reduce leakage while preserving the quality of the result. The work plan covers a literature review on privacy in LLMs and privacy-preserving mechanisms such as differential privacy, defining a threat model and a leakage metric, designing and implementing an approach to reduce leakage, and evaluating it against baselines along a privacy-utility trade-off.",
           "The candidate profile asks for an interest in privacy and security, with knowledge of differential privacy as a plus, experience with LLMs and solid Python skills; knowledge of networking is a plus. The remuneration line reads Gratification with no amount. The internship lasts two months from 4 January 2027, and the deadline is 31 December 2026."],
    req=["Inria lists the level of qualification as A levels plus two years of higher education or equivalent.", "An interest in privacy and security; knowledge of differential privacy is a plus.", "Experience with LLMs and solid Python skills.", "Knowledge of networking is a plus."],
    start="4 January 2027", duration="2 months", deadline="2026-12-31", dl_text="31 December 2026", salary="", salary_known=False,
    meta_title="Inria LLM Privacy Leakage Internship Saclay 2027",
    meta_desc="Two-month Inria internship at Saclay on limiting information leakage in LLM-based network systems, from January 2027. Deadline: 31 December 2026.",
    tips=["The page lists solid Python skills and LLM experience.", "The deadline is close, so prepare your application early."],
    qual_text="A levels + 2 years of higher education or equivalent"))

items.append(inria_intern(
    ref="10692", slug="inria-internship-self-supervised-learning-liver-surgery-clinical-measurements-saclay-2027",
    title="Internship on Self-Supervised Learning to Predict Clinical Measurements in Liver Surgery, Inria Saclay (Palaiseau, 2027)",
    team="Saclay centre (Palaiseau)", centre="saclay", city="Palaiseau",
    summary="A six-month research internship at Inria's Saclay centre applying self-supervised learning to CT and other patient data to predict portal pressure measurements for liver surgery, starting 1 February 2027. Apply by 31 December 2026.",
    paras=["Portal hypertension is a central complication of chronic liver disease and a major risk factor in liver surgery, and a high pressure gradient is strongly associated with post-operative liver failure. Deep learning can predict the invasive measurements usually taken in the operating room from preoperative exams such as CT, biological samples and MRI. Foundation models trained on thousands of CT scans can provide the starting embeddings that represent the patient, and other modalities are combined with them through self-distillation.",
           "The internship is co-supervised by two named research directors and a PhD student, and the team includes clinicians who can explain the clinical questions and how the work could be applied in practice. The main tasks are a literature review on non-invasive prediction of clinical measurements with self-supervised learning, gathering the available data sources from foundation models to segmentation models, combining the data modalities, taking part in group activities, and writing a report and presenting the results to the research group and in the ARTEMIs EU project.",
           "The core competences are computer vision basics (Master level, M1 or M2), programming experience in Python and good communication skills in English; experience with clinical images is a plus, and the page states that fluent English is a must. The remuneration line reads Gratification with no amount. The internship lasts six months from 1 February 2027, and the deadline is 31 December 2026."],
    req=["Inria lists the level of qualification as a graduate degree or equivalent, with Master level or end of engineering studies also valued.", "Computer vision basics at Master level (M1 or M2) and programming experience in Python.", "Good communication skills in English; the page says fluent English is a must.", "Experience working with clinical images is a valuable plus."],
    start="1 February 2027", duration="6 months", deadline="2026-12-31", dl_text="31 December 2026", salary="", salary_known=False,
    meta_title="Inria Liver Surgery AI Internship Saclay 2027",
    meta_desc="Six-month Inria internship at Saclay using self-supervised learning on CT data for liver surgery, from February 2027. Deadline: 31 December 2026.",
    tips=["The page says fluent English is a must.", "The deadline is close, so prepare your CV, motivation letter and grades early."],
    qual_text="Graduate degree or equivalent"))

# 10727: Toulouse (ELISE team at IRIT); the page asks for CV and letter by email to the supervisors as well as the usual Inria online route
_i = inria_intern(
    ref="10727", slug="inria-internship-collaborative-3d-sketching-augmented-reality-elise-toulouse-2027",
    title="Master's Internship on Collaborative 3D Sketching in Augmented Reality, ELISE Team (Toulouse, Spring 2027)",
    team="ELISE team at IRIT (Toulouse)", centre="toulouse", city="Toulouse",
    summary="A six-month Master 2 internship in Toulouse evaluating a framework for collaborative 3D sketching in augmented reality with a user study on Meta Quest 3 headsets, starting 1 March 2027. Apply by 31 January 2027.",
    paras=["Augmented reality facilitates collaborative design by superimposing virtual content onto a physical object, for example when architects view different versions of a building model on a mock-up or textile designers sketch virtual garments on the same mannequin. Conflicts arise when two designers add or change content in the same virtual space, and version-control tools can reduce them.",
           "A conceptual framework has been proposed that lets AR users partially or totally desynchronise their views, and an initial implementation with AR headsets exists for a garment design scenario. Its prescriptive power is limited by the lack of evaluation, so the goal of the internship is to evaluate the framework with a user study. The student works on implementing the framework for Mixed Reality headsets (Meta Quest 3), among other tasks. The page notes that the work may be submitted for publication and could be a starting point for a PhD thesis.",
           "The page seeks a Master 2 student with a background and interest in Human-Computer Interaction and solid programming skills; previous experience with Mixed Reality is encouraged but not required. The internship takes place in spring 2027 within the ELISE team at IRIT on the University of Toulouse campus, with a flexible start date, and the remuneration line reads approximately 660 euros a month. The page lists a duration of six months from 1 March 2027, and the deadline is 31 January 2027."],
    req=["A Master 2 student (Inria lists a graduate degree or equivalent as the level of qualification required).", "A background and interest in Human-Computer Interaction and solid programming skills.", "Previous experience with Mixed Reality is encouraged but not required."],
    start="1 March 2027 (the page says the start date is flexible)", duration="6 months", deadline="2027-01-31", dl_text="31 January 2027",
    salary="Approximately 660 euros a month, as stated on the official vacancy page.", salary_known=True,
    meta_title="Inria AR Collaborative Sketching Internship Toulouse",
    meta_desc="Six-month Master 2 internship in Toulouse on collaborative 3D sketching in augmented reality, about 660 euros a month. Deadline: 31 January 2027.",
    tips=["The page says the start date is flexible.", "The description asks for a CV and a motivation letter explaining how your skills fit the topic."],
    qual_text="Graduate degree or equivalent")
_i["application_procedure"] = steps([
    "Open the official Inria vacancy page and read the description.",
    "Prepare your CV and a motivation letter explaining how your skills and previous experience will let you tackle this topic.",
    "The description asks you to send them to the supervisors named on the page, at the addresses shown there. The page also carries Inria's standard notice that applications must be submitted online on the Inria website, so also use Apply for this position and enter your e-mail address to save your application.",
    "Apply by 31 January 2027."])
_i["faq"] = _i["faq"].replace(
    "Use the Apply for this position button on the official Inria vacancy page and submit online on the Inria website.",
    "The description asks for a CV and a motivation letter sent to the supervisors named on the page, and the page's standard notice says applications must be submitted online on the Inria website using Apply for this position. Confirm the route with the team if you are unsure.")
items.append(_i)

items.append(inria_intern(
    ref="10756", slug="inria-internship-real-time-ct-to-xray-registration-epione-sophia-antipolis-2027",
    title="Master's Internship on Real-Time CT-to-X-Ray Registration for Image-Guided Interventions, Inria Epione (Sophia Antipolis, 2027)",
    team="Epione team (Sophia Antipolis)", centre="cote", city="Sophia Antipolis",
    summary="A six-month Master's research internship in the Epione medical image analysis team at Inria Sophia Antipolis on deep-learning CT-to-fluoroscopy registration for procedures such as TAVI, starting 1 March 2027. Apply by 30 December 2026.",
    paras=["2D X-ray fluoroscopy is a technique of choice for real-time guidance in minimally invasive interventions such as Transcatheter Aortic Valve Implantation (TAVI), and it is often complemented by a preoperative CT that gives detailed 3D anatomical context. The internship builds on an existing method called FluoroPose and investigates new deep-learning strategies for more generalisable and robust CT-to-fluoroscopy registration.",
           "A first objective is to move beyond patient-specific training towards a patient-agnostic framework that generalises to previously unseen patients. The work takes place within the Epione team, which the page describes as a world-leading research group in medical image analysis based at the heart of the Sophia Antipolis technology hub.",
           "The profile asks for an ongoing Master's student in computer vision with advanced programming skills in Python and PyTorch and good writing, relational and communication skills. The page's experience field reads from 3 to 5 years, which does not fit an internship and is flagged in the verification notes. The remuneration line reads Traineeship grant depending on attendance hours, with no amount. The internship lasts six months from 1 March 2027, and the deadline is 30 December 2026."],
    req=["An ongoing Master's student in computer vision (Inria lists Master's or equivalent as the level of qualification required).", "Advanced programming skills in Python and PyTorch.", "Good writing, relational and communication skills."],
    start="1 March 2027", duration="6 months", deadline="2026-12-30", dl_text="30 December 2026", salary="", salary_known=False,
    meta_title="Inria CT-to-X-Ray Registration Internship 2027",
    meta_desc="Six-month Inria Epione internship in Sophia Antipolis on deep-learning CT-to-fluoroscopy registration, from March 2027. Deadline: 30 December 2026.",
    tips=["The page asks for advanced Python and PyTorch skills.", "The page's experience field (3 to 5 years) looks inconsistent with a Master's internship; confirm with the team if unsure."],
    qual_text="Master's or equivalent"))

items.append(inria_intern(
    ref="10757", slug="inria-internship-universal-brain-mri-segmentation-foetus-to-elderly-epione-ucl-2027",
    title="Master's Internship on Universal Brain MRI Segmentation from Foetus to Elderly, Inria Epione with UCL (Sophia Antipolis, 2027)",
    team="Epione team (Sophia Antipolis)", centre="cote", city="Sophia Antipolis",
    summary="A six-month Master's research internship in the Epione team at Inria Sophia Antipolis, with a planned research visit to UCL, extending domain-randomisation brain MRI segmentation to foetal and infant scans, starting 1 March 2027. Apply by 30 December 2026.",
    paras=["Deep-learning methods achieve state-of-the-art results in brain MRI segmentation, but their accuracy drops sharply outside their training domain because of the variability of scanners, sequences and populations. The team's earlier answer is domain randomisation, which trains a segmentation network on synthetic data drawn from a parametric generative model with all parameters randomised. The resulting SynthSeg approach generalises well across contrasts and resolutions in adult brain MRI but performs much worse on children, infants and foetuses.",
           "The project extends domain randomisation to the anatomical and contrast characteristics of foetal and infant brains. Instead of relying on limited foetal-specific atlases, it deforms adult atlases to younger anatomies using non-linear cross-modality methods, and validates the model across imaging domains, age groups and clinical datasets. All developments will be released through the next-generation SynthSeg repository. The position is primarily based in the Epione team at Inria, with a planned research visit to the Hawkes Institute at University College London.",
           "The profile asks for advanced Python programming with experience in both PyTorch and TensorFlow, good writing skills, and good relational and communication skills for working with medical and engineering professionals. The page does not explain visa arrangements for the UCL visit. The remuneration line reads Traineeship grant depending on attendance hours, with no amount. The internship lasts six months from 1 March 2027, and the deadline is 30 December 2026."],
    req=["A Master's student (Inria lists Master's or equivalent as the level of qualification required).", "Advanced programming skills in Python, with experience in both PyTorch and TensorFlow.", "Good writing skills.", "Good relational and communication skills to work with medical and engineering professionals."],
    start="1 March 2027", duration="6 months", deadline="2026-12-30", dl_text="30 December 2026", salary="", salary_known=False,
    meta_title="Inria Brain MRI Segmentation Internship with UCL 2027",
    meta_desc="Six-month Inria internship in Sophia Antipolis on brain MRI segmentation from foetus to elderly, with a UCL visit. Deadline: 30 December 2026.",
    tips=["The page plans a research visit to UCL; it does not describe the arrangements.", "Experience in both PyTorch and TensorFlow is asked for."],
    qual_text="Master's or equivalent"))

items.append(inria_intern(
    ref="10779", slug="inria-internship-nonlinear-subspaces-gaussian-process-surrogates-acumes-sophia-antipolis-2027",
    title="Master's Internship on Nonlinear Subspaces Learning for Gaussian Process Surrogates, Inria Acumes (Sophia Antipolis, 2027)",
    team="Acumes team (Sophia Antipolis)", centre="cote", city="Sophia Antipolis",
    summary="A six-month Master 2 research internship in Inria's Acumes team on nonlinear active subspaces for Gaussian process surrogate models of expensive simulators, starting 1 April 2027. Apply by 1 January 2027.",
    paras=["Numerical simulation is an essential tool for modelling complex physical systems, for example in nuclear safety studies, but simulators are computationally demanding, so the number of available evaluations is limited. A surrogate model, a fast machine-learning approximation trained on a small number of runs, supports sensitivity analysis and uncertainty quantification. The internship focuses on approaches that learn a low-dimensional embedding of the inputs and then fit a Gaussian process on the reduced representation, such as active subspaces.",
           "The goal is to overcome two limitations of active subspaces: enabling nonlinear directions by augmenting the initial variables with a dictionary of nonlinear features, and selecting the number of active directions robustly. The student studies the state of the art, proposes the approaches, develops and analyses them theoretically, validates them on analytical test cases and compares them with existing methods; depending on progress, an application to a nuclear safety test case will be considered. The project is a collaboration between the Acumes team, the CEA Cadarache centre and the ASNR Cadarache centre, and may be followed by a PhD thesis.",
           "The profile asks for a Master 2 or engineering degree in applied mathematics specialising in statistics and data science, knowledge of probability, statistics and data science, good knowledge of Python or R, and experience in IT development. A good level of spoken and written English is valued. The page says start and end dates are flexible, and the remuneration line reads Traineeship grant depending on attendance hours, with no amount. The internship lasts six months from 1 April 2027, and the deadline is 1 January 2027."],
    req=["A Master 2 or engineering degree in applied mathematics, specialising in statistics and data science (Inria lists a graduate degree or equivalent).", "Knowledge of probability, statistics and data science.", "Good knowledge of Python or R and experience in IT development (internships or projects).", "Team-working and communication skills."],
    start="1 April 2027 (the page says start and end dates are flexible)", duration="6 months", deadline="2027-01-01", dl_text="1 January 2027", salary="", salary_known=False,
    meta_title="Inria Gaussian Process Surrogates Internship 2027",
    meta_desc="Six-month Inria Acumes internship in Sophia Antipolis on nonlinear subspaces for Gaussian process surrogates. Deadline: 1 January 2027.",
    tips=["Start and end dates are flexible according to the page.", "The page says the internship might be followed by a PhD in a collaboration with CEA and ASNR."],
    qual_text="Graduate degree or equivalent"))

EXTRA_NOTES = {
    "inria-internship-real-time-ct-to-xray-registration-epione-sophia-antipolis-2027": " The page's level-of-experience field reads from 3 to 5 years, which does not fit an internship; the candidate profile asks for an ongoing Master's student and the listing follows the profile.",
    "inria-internship-universal-brain-mri-segmentation-foetus-to-elderly-epione-ucl-2027": " The page's level-of-experience field reads from 3 to 5 years, which does not fit an internship; the profile asks for a Master's student. The planned research visit to UCL is mentioned without details of visa or funding arrangements.",
    "inria-internship-collaborative-3d-sketching-augmented-reality-elise-toulouse-2027": " The description asks for applications by email to the supervisors while the page's standard notice requires online submission on the Inria website; the listing shows both. The supervisors' email addresses on the page are not repeated here.",
}
for it in items:
    if it["slug"] in EXTRA_NOTES:
        it["verification_notes"] = it["verification_notes"].rstrip() + EXTRA_NOTES[it["slug"]]
for it in items:
    assert it["verification_status"] == "verified"
    assert 20 <= len(it["meta_title"]) <= 60, (it["slug"], len(it["meta_title"]))
    assert 60 <= len(it["meta_description"]) <= 155, (it["slug"], len(it["meta_description"]))
out = pathlib.Path(__file__).with_name("batch18.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
