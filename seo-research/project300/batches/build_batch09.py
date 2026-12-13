#!/usr/bin/env python3
"""Batch 09 of the 300-opportunity project: 3 VU Amsterdam PhD posts, 6 Lund University doctoral posts, Sciences Po Emile Boutmy scholarship.
Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch09.py -> writes batch09.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, VISA

items = []

# =================================================================== VU AMSTERDAM
VU_INFO = "Vrije Universiteit Amsterdam (VU Amsterdam) is a public research university in Amsterdam, the Netherlands. "
VU = "https://workingat.vu.nl/vacancies/"
VU_LANG = "Good communication skills in English are required. The advert and application are in English."
VU_CHECK = "The advert says a Certificate of Good Conduct (VOG) and/or an assessment may be part of the application procedure, and that a diploma is always requested at the time of onboarding."
PHD_SAL = "EUR 3,204 (first year) to EUR 4,051 (fourth year) gross per month, based on full-time employment"

items.append(acad_job(
    slug="vu-amsterdam-phd-climate-resilience-land-use-change-europe-1367339",
    url=VU + "phd-position-in-modelling-climate-resilience-and-land-use-change-in-europe-amsterdam-1367339",
    title="PhD Position in Modelling Climate Resilience and Land-Use Change in Europe, Vrije Universiteit Amsterdam",
    org="Vrije Universiteit Amsterdam, Institute for Environmental Studies (IVM)", city="Amsterdam",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="EUR 3,204 (PhD scale 85.0) to EUR 4,051 (PhD scale 85.3) gross per month, for full-time employment of 1.0 FTE",
    summary=("VU Amsterdam's Institute for Environmental Studies is hiring a PhD candidate to model how European agricultural land use recovers from repeated climate extremes, within the NatuRISE project. "
             "EUR 3,204 to 4,051 a month. Apply by 7 January 2027."),
    paras=["As droughts, heatwaves and floods intensify, European agriculture faces growing pressure. This PhD at the Institute for Environmental Studies (IVM) of VU Amsterdam investigates what land-use models gain when they account for the timing of extremes, landscape water retention and the time agricultural systems need to recover. The PhD candidate joins the Environmental Geography department and works closely with colleagues in Environmental Economics.",
           "You first use historical observations to identify land-use responses to climate extremes across Europe, combining satellite time series, climate records and agricultural data. You then develop and test a spatial model of recovery and adaptation, taking water availability into account, and examine how policies and institutions shape farmers' adaptation options. In the final part you work with the European NatuRISE project to assess where nature restoration could strengthen resilience. The thesis consists of four scientific papers.",
           "The post is for 1.0 FTE. The contract initially lasts 1 year and can be extended by 3 years. The intended start date is March or April 2027. The advert says applications are reviewed on a rolling basis and strongly encourages early applications."],
    org_info=VU_INFO + "This post is in the Environmental Geography department of the Institute for Environmental Studies, part of the Faculty of Science.",
    req=["A university master's degree in spatial, environmental or earth sciences, such as physical geography, climate science, geo-information, landscape ecology or agricultural sciences.",
         "Experience, from your master's thesis or a research project, of using GIS or environmental modelling to investigate spatial patterns in environmental data or model results.",
         "Interest in developing and evaluating spatial environmental models and in how policies can improve climate adaptation.",
         "Ability to work across disciplines and to explain findings clearly in English, in writing and in discussion. You can also contribute to teaching.",
         "The advert invites anyone who recognises themselves in the profile to apply, even without meeting every requirement."],
    docs=["A CV that lists, at the end, the names and contact details of two referees.", "A cover letter of 1 to 2 pages outlining your background and how you envision your contribution in terms of research.",
          "A copy of your master's thesis or a related research project.", VU_CHECK],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button by 7 January 2027 with the documents listed above. Applications by email are not considered.",
         "Applications are reviewed on a rolling basis, and strong candidates may be invited for interview before the closing date.", "Expect a diploma and reference check as part of the process."],
    dates="- Application deadline: 7 January 2027 (reviewed on a rolling basis)\n- Intended start date: March or April 2027\n- Contract: 1 year, extendable by 3 years",
    lang=VU_LANG, deadline="2027-01-07", deadline_note="The advert gives 7 January 2027 as the closing date and says applications are reviewed on a rolling basis.",
    notes=("Duties, profile, salary scale, contract, start date, documents and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The advert names an assistant professor for questions; no contact details are repeated here. It does not mention visa sponsorship."),
    meta_title="PhD in Climate Resilience and Land-Use Modelling | VU",
    meta_desc="Four-year PhD on climate resilience and land-use change in Europe at VU Amsterdam, EUR 3,204 to 4,051 a month. Deadline: 7 January 2027.",
    tips=["The deadline is close, and applications are reviewed on a rolling basis, so apply early.", "Include a copy of your master's thesis or a related research project.", "Experience with GIS or environmental modelling is part of the profile."],
    deadline_text="7 January 2027.", degree_q="Do I need a Master's degree?",
    degree_a="Yes, a university master's degree in spatial, environmental or earth sciences, for example physical geography, climate science, geo-information, landscape ecology or agricultural sciences.",
    contract_a="One year first, with the possibility of a 3-year extension, for four years in total.",
    extra_faq=[("Is teaching part of the job?", "The advert says you can also contribute to teaching during your PhD.")]))

items.append(acad_job(
    slug="vu-amsterdam-phd-ai-early-detection-cardiometabolic-diseases-oral-health-1359175",
    url=VU + "phd-ai-for-early-detection-of-cardiometabolic-diseases-using-oral-health-data-amsterdam-1359175",
    title="PhD: AI for Early Detection of Cardiometabolic Diseases Using Oral Health Data, Vrije Universiteit Amsterdam (ACTA)",
    org="Vrije Universiteit Amsterdam, Academic Centre for Dentistry Amsterdam (ACTA)", city="Amsterdam",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="EUR 3,204 gross per month in the first year to EUR 4,051 in the fourth year, based on a full-time appointment of 38 hours a week",
    summary=("A four-year PhD at ACTA in Amsterdam to develop and clinically validate multimodal AI models that screen for cardiometabolic disease using oral health data. "
             "EUR 3,204 to 4,051 a month. The vacancy lists 1 March 2027 as the closing date."),
    paras=["The Academic Centre for Dentistry Amsterdam (ACTA), the joint dental faculty of the University of Amsterdam and VU Amsterdam, is hiring a PhD candidate to develop and clinically validate AI-based screening models for the early detection of cardiometabolic diseases using oral and systemic health data. The models integrate retrospective and prospective data from multiple sources, and the PhD also assesses how usable they are in clinical practice.",
           "ACTA develops and validates a multimodal AI model that is a core component of a virtual assistant, and contributes to its clinical validation and implementation in dental settings. You work in a multidisciplinary team and may contribute to educational activities, including supervising bachelor's and master's theses.",
           "The post is a 4-year full-time PhD: an initial 1-year contract that is extended by 3 years after a positive evaluation. The preferred start date is 1 March 2027. Applications are reviewed on a rolling basis and remain open until the position is filled, with first-round interviews on 26 or 29 January 2027."],
    org_info="ACTA is the joint Faculty of Dentistry of the University of Amsterdam and Vrije Universiteit Amsterdam in the Netherlands.",
    req=["An MSc in (Medical) Informatics, Technical Medicine, Artificial Intelligence, Data Science, Computer Science or a closely related discipline, preferably with experience in health and biomedical applications.",
         "Experience in developing, validating, implementing and evaluating AI models, including machine learning, deep learning, generative AI and multimodal approaches, preferably in healthcare.",
         "Proficiency in Python, R or a similar data science environment.",
         "The ability to explain complex technical concepts to both health professionals and AI specialists.",
         "Excellent written and spoken English, strong analytical and organisational skills, and affinity with supervising bachelor's and master's students.",
         "An advantage: a background in dentistry, oral health or cardiometabolic health, experience with large-scale healthcare data, and scientific writing."],
    docs=["A detailed CV.", "A cover letter of at most 1 page describing your background, motivation and skills.", "Transcripts with all grades from your BSc and MSc studies.",
          "Your MSc thesis, or a draft if it is not finished.", "Your diploma(s).", "The names and contact details of two academic references.", VU_CHECK],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button with the documents listed above. The vacancy page lists 1 March 2027 as the closing date, and applications are reviewed on a rolling basis.",
         "The initial selection for first-round interviews is on 15 January 2027, first-round interviews are on 26 or 29 January 2027 and second-round interviews on 5 February 2027."],
    dates="- Closing date shown on the vacancy: 1 March 2027 (applications open until the position is filled)\n- Initial selection: 15 January 2027\n- First-round interviews: 26 or 29 January 2027\n- Second-round interviews: 5 February 2027\n- Preferred start date: 1 March 2027",
    lang="Excellent written and spoken English is required. The advert and application are in English.", deadline="2027-03-01",
    deadline_note="The vacancy lists 1 March 2027 as its closing date, but the text says applications are reviewed on a rolling basis and stay open until the position is filled, with initial selection on 15 January 2027. Apply early.",
    notes=("Duties, profile, salary, contract, documents, interview dates and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The advert names a researcher for questions; no contact details are repeated here. It does not mention visa sponsorship."),
    meta_title="PhD in AI for Cardiometabolic Disease Screening | ACTA",
    meta_desc="Four-year PhD on AI screening for cardiometabolic disease using oral health data, ACTA Amsterdam, EUR 3,204 to 4,051. Closing date: 1 March 2027.",
    tips=["Initial selection for interviews is on 15 January 2027, so applying early helps.", "Include BSc and MSc transcripts, your MSc thesis (or a draft) and your diploma(s).", "Python or R skills and AI model development experience are central to the profile."],
    deadline_text="The vacancy lists 1 March 2027 as the closing date, but applications are reviewed on a rolling basis and the first interview selection is on 15 January 2027.",
    degree_q="Do I need a Master's degree?", degree_a="Yes, an MSc in medical informatics, technical medicine, artificial intelligence, data science, computer science or a closely related discipline.",
    contract_a="Four years full-time: an initial 1-year contract, extended by 3 years after a positive evaluation.",
    extra_faq=[("Do I need a dental background?", "No. A background in dentistry or oral health is listed as an advantage, not a requirement.")]))

items.append(acad_job(
    slug="vu-amsterdam-phd-experimental-physics-first-antimatter-molecule-samurai-1050718",
    url=VU + "phd-in-experimental-physics-how-do-you-make-the-first-antimatter-molecule-amsterdam-1050718",
    title="PhD in Experimental Physics: How Do You Make the First Antimatter Molecule?, Vrije Universiteit Amsterdam",
    org="Vrije Universiteit Amsterdam, Department of Physics and Astronomy (LaserLaB)", city="Amsterdam",
    cat="other", qual="masters", exp="fresh", emp=["full_time", "part_time"],
    salary="EUR 3,204 minimum to EUR 4,051 maximum gross per month on a full-time basis, depending on education and experience (the post is for at least 0.8 FTE)",
    summary=("A four-year experimental PhD in the Molecular Ions group at VU Amsterdam's LaserLaB, using lasers and ion traps to study how H2+ forms and falls apart. "
             "EUR 3,204 to 4,051 a month. The vacancy lists 28 February 2027 as the closing date."),
    paras=["In the NWO Vidi project SAMURAI, the PhD candidate studies collisions that formed the first molecules after the Big Bang, one quantum state at a time. Instead of colliding atoms, lasers prepare a hydrogen molecule at the moment of collision and the fragments are imaged as it falls apart. The aim is the first spectroscopic observation of excited electronic states of H2+, and steps towards the first measurement of radiative association next to a crystal of laser-cooled Be+ ions.",
           "Duties include exciting H2 with two tunable extreme-ultraviolet lasers built in the lab, imaging fragments with velocity-map imaging, trapping H2+ ions and using millimetre waves and magnetic fields to control how they come apart, and comparing the data with quantum-defect theory and scattering calculations. You develop skills in lasers, nonlinear optics, ultrahigh vacuum, electronics, CAD and scientific programming, and present at international conferences.",
           "The post is for at least 0.8 FTE. The contract initially lasts 1 year, with the possibility of extension. The advert asks for candidates who want to spend four years on an open question, and it considers applications until the position is filled."],
    org_info=VU_INFO + "This post is in the Quantum Metrology and Laser Applications group (Molecular Ions group) of the Department of Physics and Astronomy, Faculty of Science.",
    req=["An MSc degree, or one close to completion, in physics, physical chemistry or a related field.",
         "Affinity with quantum mechanics and atomic, molecular and optical physics, and an interest in lasers and electronics.",
         "A good command of spoken and written English.",
         "Curiosity, enjoyment of building things that work, and a willingness to work in a team."],
    docs=["A detailed CV.", "A cover letter of at most 1 page describing your background, motivation and skills.", "Transcripts with all grades from your BSc and MSc studies.",
          "Your MSc thesis, or a draft if it is not finished.", "Your diploma(s).", "The names and contact details of two references."],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button with the documents listed above. The vacancy page lists 28 February 2027 as the closing date.",
         "The advert says applications are considered until the position is filled."],
    dates="- Closing date shown on the vacancy: 28 February 2027 (applications considered until the position is filled)\n- Contract: at least 0.8 FTE, initially 1 year with the possibility of extension\n- Start date: Not specified by the official source.",
    lang=VU_LANG, deadline="2027-02-28",
    deadline_note="The vacancy lists 28 February 2027 as its closing date, and the text says applications are considered until the position is filled. Apply early.",
    notes=("Project, duties, profile, salary, FTE, contract, documents and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The advert gives no start date and does not mention visa sponsorship. The group leader named on the advert is an academic; no contact details are repeated here."),
    meta_title="PhD in Experimental Physics: Antimatter Molecule | VU",
    meta_desc="Four-year experimental PhD on H2+ molecular ions and lasers at VU Amsterdam, EUR 3,204 to 4,051 a month. Closing date: 28 February 2027.",
    tips=["Applications are considered until the position is filled, so apply early.", "Hands-on interest in lasers, vacuum systems and electronics matters as much as theory.", "Include BSc and MSc transcripts and your MSc thesis or a draft."],
    deadline_text="The vacancy lists 28 February 2027 as the closing date, and applications are considered until the position is filled.",
    degree_q="Do I need a Master's degree?", degree_a="You need an MSc degree, or be close to completing one, in physics, physical chemistry or a related field.",
    contract_a="At least 0.8 FTE, initially for 1 year with the possibility of extension. The advert asks for candidates who want to spend four years on the project.",
    extra_faq=[("Is this an experimental or a theory post?", "It is experimental, with theory alongside: you work in the lab and can also contribute to the theory if you like.")]))

# =================================================================== LUND UNIVERSITY
LU_INFO = "Lund University, founded in 1666, has around 46,000 students and 8,500 staff in Lund, Helsingborg and Malmo in Sweden. "
LUV = "https://lu.varbi.com/en/what:job/jobID:"
LU_NOSAL = "The vacancy page does not state the monthly salary."

items.append(acad_job(
    slug="lund-university-doctoral-students-economics-2027-994-989787",
    url=LUV + "989787/",
    title="Doctoral Students in Economics, Lund University School of Economics and Management",
    org="Lund University, Department of Economics", city="Lund",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="Not specified by the official source.",
    salary_known=False,
    summary=("Lund University's Department of Economics recruits doctoral students for a four-year PhD starting 1 September 2027. The number of places is not fixed, and the department has funded four to eight a year. Apply by 15 January 2027."),
    paras=["The Department of Economics at Lund University School of Economics and Management is recruiting doctoral students for its PhD programme. The holder's primary obligation is to complete the doctoral studies. Doctoral students are expected to be present at the department, take part in research seminars and present their work. A position can include limited teaching or other departmental work of at most 20%.",
           "The positions are for a PhD degree, so total employment cannot exceed four years of full-time study at the doctoral level. The exact number of positions has not been decided; in recent years the department has financed four to eight new PhD students a year. The planned starting date is 1 September 2027.",
           "Selection is based on the applicant's ability to benefit from the programme: previous studies, standardised tests, potential for independent research and other skills, with particular attention to thesis work and to coursework in the methodological core of economics. Recommendation letters and interviews may also be used."],
    org_info=LU_INFO + "Lund University School of Economics and Management is one of its eight faculties and holds the EQUIS, AMBA and AACSB accreditations.",
    req=["A second-cycle degree, or at least 240 higher education credits including at least 60 credits at second-cycle level, or equivalent knowledge acquired in Sweden or abroad.",
         "Documented qualifications worth at least 90 credits in economics and independent projects (degree projects) worth at least 15 credits in economics.",
         "Proof of English ability, such as TOEFL or IELTS, unless you are a native English speaker or have previously taken an academic degree taught in English.",
         "GRE or GMAT results are not required, but applicants are encouraged to include them if available."],
    docs=["A completed form with complementary information, found on the department's PhD application page.", "Copies of exam certificates and a short CV.",
          "Certified test results where applicable (GRE, GMAT, TOEFL, IELTS).", "A description of at most 1,000 words of the research topics you are interested in and why you want to study at the department.",
          "At least one and at most two independent projects (essays) worth the equivalent of 15 credits in economics.",
          "Recommendations from two teachers or researchers with a PhD in economics or equivalent experience, completed in the Refensa reference system by 15 January 2027."],
    how=["Complete the application on the Lund University job portal, and upload your documents as PDFs in the final step of the application.",
         "Ask two referees to complete the reference form in Refensa no later than 15 January 2027.", "Send any documents that cannot be sent electronically to the registry office, quoting the record number PA2026/3293."],
    dates="- Application deadline: 15 January 2027\n- Referee responses due in Refensa: 15 January 2027\n- Planned starting date: 1 September 2027",
    lang="Proof of English ability is required unless you are a native speaker or hold an academic degree taught in English.", deadline="2027-01-15",
    deadline_note="The vacancy page gives 15 January 2027 as the last day for applications, and referees must respond by the same date.",
    notes=("Duties, eligibility, assessment, documents, starting date and deadline read on the official Lund University vacancy page on 13 Dec 2026. "
           "The page leaves the monthly salary and the number of positions blank. The director of doctoral studies is named on the page for questions; no contact details are repeated here. The page does not mention visa sponsorship."),
    meta_title="Doctoral Students in Economics | Lund University",
    meta_desc="Four-year PhD positions in economics at Lund University School of Economics and Management, starting September 2027. Deadline: 15 January 2027.",
    tips=["Referees must respond in Refensa by 15 January 2027, so ask them early.", "You need at least 90 credits in economics and independent projects worth at least 15 credits.", "GRE or GMAT results are optional, while an English test may be required."],
    deadline_text="15 January 2027.", degree_q="Do I need a Master's degree?",
    degree_a="You need a second-cycle degree, or at least 240 credits including 60 at second-cycle level, or equivalent knowledge, plus at least 90 credits in economics and 15 credits of independent projects in economics.",
    contract_a="A PhD takes four years of full-time study at the doctoral level, extended accordingly if departmental work such as teaching is included.",
    extra_faq=[("How many places are available?", "The exact number has not been decided. The department has financed four to eight new PhD students each year recently.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-msca-doctoral-student-dc3-galectin-9-fragment-screening-994872",
    url=LUV + "994872/",
    title="Doctoral Student in Molecular Biophysics (MSCA LLIMIT, DC3: Galectin-9 Inhibitor Fragment Screening), Lund University",
    org="Lund University, Department of Chemistry (Centre for Molecular Protein Science)", city="Lund",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary=("A four-year MSCA doctoral network position at Lund University, leading to a joint PhD with the University of Ljubljana. Two years in Lund, then two in Ljubljana, working on fragment screening for galectin-9 inhibitors. "
             "Open to any nationality that meets MSCA rules. Apply by 15 January 2027."),
    paras=["This position is part of the EU-funded MSCA doctoral network LLIMIT, which trains 14 doctoral candidates in immunomodulatory glycoscience across seven academic institutions in Slovenia, France, Italy, Germany and Sweden. The project, DC3, is titled 'Discovery of non-carbohydrate galectin-9 inhibitors using crystallographic and biophysical fragment screening'. It leads towards a joint PhD between Lund University (supervisor Prof. Derek Logan) and the University of Ljubljana (supervisor Prof. Tihomir Tomasic). The first two years are in Lund and the third and fourth years in Ljubljana.",
           "You design a fragment library and screen it using weak affinity chromatography, run a crystallographic fragment screening campaign with the FragMAX platform at the MAX IV synchrotron, expand fragments into larger molecules and test the compounds in immunological in vitro cell assays. The project involves two secondments at biotech companies in Lund. EU rules require you to devote 100% of your time to the research project, so there are no teaching duties.",
           "The employment is full-time and fixed-term, starting as soon as possible after the evaluation is completed in spring 2027. Third-cycle studies at the Faculty of Science are four years of full-time study. The salary is paid according to MSCA rules."],
    org_info=LU_INFO + "The position sits in the Centre for Molecular Protein Science at the Department of Chemistry.",
    req=["A second-cycle qualification, or at least 240 credits including 60 at second-cycle level, or equivalent knowledge.",
         "At least 120 credits in a relevant subject, generally chemistry but possibly molecular sciences, mathematics, life sciences or physics, and documented English proficiency (about CEFR B2, for example IELTS Academic overall 6.0).",
         "Theoretical knowledge of experimental structural biology, in particular protein crystallography, and a good ability to work independently.",
         "At the time of recruitment you must not have been awarded a doctorate, and must not have lived or carried out your main activity in Sweden for more than 12 months in the 3 years before the first day of employment (MSCA mobility rule).",
         "The position is open to candidates of any nationality who meet the MSCA requirements for doctoral candidates."],
    docs=["A CV and a personal letter explaining your interest and how the project matches your background.", "Copies of study certificates and diplomas proving eligibility.",
          "At least three references.", "Certificates evidencing met admission requirements and assessment criteria, and a statement evidencing met mobility criteria.",
          "A critical summary of the named research article, of at most 2,500 characters, with one figure and full references.", "Other documents you wish to be considered, such as transcripts."],
    how=["Submit your application in English through the Lund University portal before 15 January 2027, with the subject 'Application for DC 3 position'.",
         "Attach the documents listed above. The advert names the research article to summarise.", "Candidates are evaluated, and the employment starts as soon as possible after the evaluation in spring 2027."],
    dates="- Application deadline: 15 January 2027\n- Evaluation completed: spring 2027\n- Contract: four years full-time, two in Lund and two in Ljubljana",
    lang="Very good spoken and written English is required. Documented proficiency of about CEFR B2 is needed, for example IELTS Academic overall 6.0.", deadline="2027-01-15",
    deadline_note="The advert asks you to apply before 15 January 2027 through the Lund University portal.",
    notes=("Project, duties, requirements including the MSCA mobility rule, documents and deadline read on the official Lund University vacancy page on 13 Dec 2026. "
           "The page does not state the salary beyond saying it follows MSCA rules, and it does not mention visa sponsorship. Supervisors are named on the advert; no contact details are repeated here."),
    meta_title="MSCA Doctoral Student: Galectin-9 Screening | Lund",
    meta_desc="Four-year MSCA doctoral network PhD in molecular biophysics at Lund and Ljubljana, any nationality meeting MSCA rules. Deadline: 15 January 2027.",
    tips=["Check the MSCA mobility rule: you must not have lived or worked mainly in Sweden for more than 12 months in the last 3 years.", "The application needs a critical summary of a named research article, at most 2,500 characters.", "Put 'Application for DC 3 position' in the subject line."],
    deadline_text="15 January 2027.", degree_q="Do I need a Master's degree?",
    degree_a="You need a second-cycle qualification or equivalent knowledge, at least 120 credits in a relevant subject and documented English proficiency.",
    contract_a="Four years full-time: two years at Lund University and two years at the University of Ljubljana, with two secondments at biotech companies in Lund.",
    extra_faq=[("Do I need to live in Sweden already?", "No. The MSCA mobility rule says the opposite: you must not have lived or worked mainly in Sweden for more than 12 months in the 3 years before employment starts.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-msca-doctoral-student-dc4-design-synthesis-galectin-9-inhibitors-994752",
    url=LUV + "994752/",
    title="Doctoral Student in Chemistry (MSCA LLIMIT, DC4: Design and Synthesis of Galectin-9 Inhibitors), Lund University",
    org="Lund University, Department of Chemistry (Faculty of Engineering, LTH)", city="Lund",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary=("A four-year MSCA doctoral network PhD in medicinal and carbohydrate chemistry at Lund University, designing and synthesising galectin-9 inhibitors. "
             "Open to any nationality that meets MSCA rules. Apply by 15 January 2027."),
    paras=["This position is part of the EU-funded MSCA doctoral network LLIMIT, which trains 14 doctoral candidates in immunomodulatory glycoscience. The project, DC4, is titled 'Design and synthesis galectin-9 inhibitors'. The doctoral candidate carries out PhD thesis work at the Department of Chemistry at Lund University under Prof. Ulf Nilsson and Prof. Derek Logan, with external supervisors at the University of Ljubljana and RG Discovery AB in Lund.",
           "The research is to design, synthesise and test new lectin inhibitors with high affinity, selectivity, oral availability and optimised pharmacokinetic and ADMET properties, using knowledge-based and de novo design. You take part in the network's training activities and in work placements in the laboratories of participating academic and industrial teams.",
           "The employment is full-time and fixed-term, starting 1 February 2027 or as agreed. Third-cycle studies at LTH (Lund University's Faculty of Engineering) are four years of full-time study. The salary is paid according to MSCA rules."],
    org_info=LU_INFO + "The position sits in the Department of Chemistry, which serves both the Faculty of Science and the Faculty of Engineering, LTH.",
    req=["A second-cycle qualification, or at least 240 credits including 60 at second-cycle level, or equivalent knowledge.",
         "The specific entry requirement of 120 credits, usually in chemistry but possibly molecular sciences, mathematics, life sciences, materials science or physics.",
         "A completed MSc or equivalent, with not more than 4 years of full-time-equivalent research experience since, and courses in advanced theoretical and advanced practical organic chemistry (or equivalent).",
         "Very good knowledge of English, spoken and written, and good ability to work independently, communicate and cooperate.",
         "At the time of recruitment you must not have been awarded a doctorate, and must not have lived or carried out your main activity in Sweden for more than 12 months in the 3 years before the first day of employment (MSCA mobility rule).",
         "The position is open to candidates of any nationality who meet the MSCA requirements for doctoral candidates."],
    docs=["A CV and a cover letter explaining your interest and how the project matches your background.", "Copies of study certificates and degree certificates confirming that you meet the admission requirements.",
          "At least three references.", "Certificates evidencing met admission requirements and assessment criteria, and a statement evidencing met mobility criteria.",
          "Answers to the question appended to the advert.", "A critical summary of the named research article, of at most 2,500 characters, with one figure and full references.",
          "Other documents you wish to be considered, such as transcripts."],
    how=["Submit your application in English through the Lund University portal before 15 January 2027, with the subject 'Application for DC4 position'.",
         "Attach the documents listed above, including the critical summary of the named research article."],
    dates="- Application deadline: 15 January 2027\n- First day of employment: 1 February 2027 or as agreed\n- Contract: four years full-time",
    lang="Very good spoken and written English is required. The advert and application are in English.", deadline="2027-01-15",
    deadline_note="The advert asks you to apply before 15 January 2027 through the Lund University portal.",
    notes=("Project, duties, requirements including the MSCA mobility rule, documents, start date and deadline read on the official Lund University vacancy page on 13 Dec 2026. "
           "The page does not state the salary beyond saying it follows MSCA rules, and it does not mention visa sponsorship. Supervisors are named on the advert; no contact details are repeated here."),
    meta_title="MSCA Doctoral Student: Galectin-9 Chemistry | Lund",
    meta_desc="Four-year MSCA doctoral network PhD in chemistry designing galectin-9 inhibitors at Lund, any nationality meeting MSCA rules. Deadline: 15 January 2027.",
    tips=["Check the MSCA mobility rule before applying.", "Put 'Application for DC4 position' in the subject line.", "Prepare a critical summary of the named research article, at most 2,500 characters with one figure."],
    deadline_text="15 January 2027.", degree_q="Do I need a Master's degree?",
    degree_a="Yes, a completed MSc or equivalent, with 120 credits in chemistry or a related subject and courses in advanced organic chemistry, and not more than 4 years of research experience since.",
    contract_a="Four years of full-time doctoral studies, starting 1 February 2027 or as agreed.",
    extra_faq=[("Is it related to the other Lund MSCA vacancy?", "Yes. DC3 (molecular biophysics) and DC4 (chemistry) are separate vacancies in the same LLIMIT network, and each has its own application.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-phd-student-political-science-3612-2027",
    url=LUV + "999027/",
    title="PhD Student in Political Science, Lund University (Starting September 2027)",
    org="Lund University, Department of Political Science", city="Lund",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary=("Lund University's Department of Political Science recruits a PhD student for a four-year salaried doctoral programme starting 1 September 2027. Applications close on 7 February 2027."),
    paras=["The PhD programme in political science at Lund University comprises 240 credits, equivalent to four years of full-time study, and ends with the public defence of a printed doctoral thesis. The appointed doctoral student receives a salary from the university for four years, and the primary obligation is to complete the studies. The position may involve departmental duties, such as teaching, of up to 20 per cent, in which case the appointment is extended accordingly.",
           "The department's key research fields include democracy and democratisation, power and administration, diplomacy, peace and conflict, intelligence analysis, political psychology, gender, environmental policy and welfare. The educational environment is described as strongly international, and the main language of the PhD programme is English, although non-Swedish speaking students are expected to acquire basic Swedish skills during the employment.",
           "Applicants are ranked on the quality of their submitted thesis and research reflection, grades from previous studies and personal suitability. Interviews are held with a shortlist in the final stages. The starting date is 1 September 2027 or by agreement."],
    org_info=LU_INFO + "The post is in the Department of Political Science of the Faculty of Social Sciences.",
    req=["A second-cycle qualification, or at least 240 credits including 60 at second-cycle level, or equivalent knowledge acquired in Sweden or abroad.",
         "At least 60 credits in the main field of political science, or equivalent knowledge.",
         "An independently written thesis of at least 15 second-cycle credits in political science or an equivalent discipline, examined and graded by the time of application.",
         "Proficiency in written and spoken English, high motivation and the ability to work independently under time constraints."],
    docs=["A cover letter of at most 1,000 words in Swedish or English.", "A CV showing your eligibility for the programme.", "Degree and grade certificates.",
          "A thesis corresponding to at least 15 second-cycle credits in political science or an equivalent discipline, with a bachelor's thesis optional in addition.",
          "A brief research plan of at most 2,000 words including references.", "The names and contact information of two references, preferably active in academia. Letters of reference are not required at application stage."],
    how=["Submit your application through the Lund University recruitment portal. Only complete applications are considered, and no documents can be added after the deadline.", "Applicants on the shortlist are interviewed in the final stage of the admission process."],
    dates="- Application deadline: 7 February 2027\n- Starting date: 1 September 2027, or by agreement",
    lang="Proficiency in written and spoken English is required. The main language of the PhD programme is English.", deadline="2027-02-07",
    deadline_note="The Lund University vacancy list shows 7 February 2027 as the last application date.",
    notes=("Duties, requirements, assessment, documents and starting date read on the official Lund University vacancy page on 13 Dec 2026; the last application date is taken from the university's vacancy listing. "
           "The page leaves the monthly salary blank and does not mention visa sponsorship. The head of PhD studies is named on the page; no contact details are repeated here."),
    meta_title="PhD Student in Political Science | Lund University",
    meta_desc="Four-year salaried PhD position in political science at Lund University, starting 1 September 2027. Deadline: 7 February 2027.",
    tips=["Documents cannot be added after the deadline, so submit a complete application.", "The research plan can be at most 2,000 words, and the cover letter at most 1,000 words.", "Non-Swedish speakers are expected to learn basic Swedish during the employment."],
    deadline_text="7 February 2027.", degree_q="Do I need a Master's degree?",
    degree_a="You need a second-cycle qualification or equivalent, at least 60 credits in political science and a graded thesis of at least 15 second-cycle credits.",
    contract_a="Four years of full-time doctoral studies, extended accordingly if departmental duties such as teaching are included.",
    extra_faq=[("Do I need to speak Swedish?", "No, the programme language is English, but non-Swedish speaking students are expected to learn basic Swedish during the employment.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-phd-position-media-and-communication-studies-3489-2027",
    url=LUV + "995305/",
    title="PhD Position in Media and Communication Studies, Lund University (Department of Communication)",
    org="Lund University, Department of Communication", city="Lund",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary=("Lund University's Department of Communication offers a four-year PhD position in media and communication studies, with a research proposal of your own. Applications close on 28 February 2027."),
    paras=["The Department of Communication at Lund University is an interdisciplinary, international environment for teaching and research covering journalism, media and communication studies and strategic communication. Its research profile areas include audiences, diversity and digital media cultures, crisis communication and social resilience, organisational communication, political communication, media and democracy, and security and psychological defence.",
           "The principal duty is to pursue doctoral studies, including independent research and doctoral-level coursework. Teaching and other departmental duties of up to 20% may be included. The position is limited to four years, or up to five years after an extension due to 20% departmental service.",
           "Applicants submit a doctoral research proposal of at most five pages on an idea relevant to the department's research areas. Significant weight is placed on the master's dissertation and the proposed project, and consideration is given to backgrounds in media and communication studies, strategic communication or journalism."],
    org_info=LU_INFO + "The post is in the Department of Communication of the Faculty of Social Sciences.",
    req=["A second-cycle qualification, or at least 240 credits including 60 at second-cycle level, or equivalent knowledge.",
         "At least 30 second-cycle credits in media and communication studies, or equivalent knowledge such as strategic communication.",
         "An independent research project of at least 15 second-cycle credits.",
         "Enough English to engage with research literature, take doctoral-level courses and take part in seminars."],
    docs=["A CV with certified copies of degree certificates, academic transcripts and other relevant certificates.", "A copy of the master's dissertation and, where applicable, other scholarly publications.",
          "A personal statement describing your background, interest and intentions for doctoral education.", "A doctoral research proposal of at most five pages including references.", "Contact details for two referees."],
    how=["Apply through the Lund University recruitment portal by 28 February 2027 with the documents listed above.", "Appointment may only be made for an applicant who has been admitted to doctoral education."],
    dates="- Application deadline: 28 February 2027\n- Contract: four years (up to five with 20% departmental service)\n- Start date: Not specified by the official source.",
    lang="Sufficient English to engage with research literature, undertake doctoral courses and participate in seminars is required.", deadline="2027-02-28",
    deadline_note="The Lund University vacancy list shows 28 February 2027 as the last application date.",
    notes=("Duties, requirements, assessment and documents read on the official Lund University vacancy page on 13 Dec 2026; the last application date is taken from the university's vacancy listing. "
           "The page does not state a salary or start date, and does not mention visa sponsorship. The head of department and the director of doctoral studies are named on the page; no contact details are repeated here."),
    meta_title="PhD in Media and Communication Studies | Lund",
    meta_desc="Four-year PhD in media and communication studies at Lund University's Department of Communication. Deadline: 28 February 2027.",
    tips=["Your master's dissertation and the proposed project carry significant weight.", "The research proposal is at most five pages including references.", "You need at least 30 second-cycle credits in media and communication studies."],
    deadline_text="28 February 2027.", degree_q="Do I need a Master's degree?",
    degree_a="You need a second-cycle qualification or equivalent, at least 30 second-cycle credits in media and communication studies and an independent project of at least 15 credits.",
    contract_a="Four years, or up to five years with 20% departmental service.",
    extra_faq=[("Do I propose my own project?", "Yes. You submit a doctoral research proposal of at most five pages on an idea relevant to the department's research areas.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-doctoral-student-media-communication-children-digital-media-digirights-3454",
    url=LUV + "994380/",
    title="Doctoral Student in Media and Communication: Children and Digital Media (DigiRights), Lund University",
    org="Lund University, Department of Communication", city="Lund",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary=("A four-year doctoral position in the Swedish Research Council-funded DigiRights project at Lund University, studying how children aged 8 to 16 experience their digital rights. "
             "Swedish fieldwork ability is required. Apply by 28 February 2027."),
    paras=["Digital Childhoods: Rights, Regulations and Resistance (DigiRights) examines how children understand and experience their digital rights amid new policies such as school smartphone bans, screen time guidelines and age limits on social media. The project is a collaboration between Lund University and the University of Southampton and is funded by the Swedish Research Council. It positions children as active participants and rights holders, guided by the UN Convention on the Rights of the Child.",
           "The doctoral researcher uses participatory, qualitative and creative methods with children aged 8 to 16 in the Swedish context, with particular emphasis on children from underrepresented groups. Duties include data collection, analysis, research communication and engagement with stakeholders, and data collection may need travel and overnight stays across Sweden. Training in specialised methods and in research ethics from a children's rights perspective is provided.",
           "The position is limited to four years, or up to five years with departmental duties of 20%. The recruitment timeline in the advert is: application deadline 28 February 2027, online interviews in May, a decision in June and a start on 30 August 2027."],
    org_info=LU_INFO + "The post is in the Department of Communication of the Faculty of Social Sciences.",
    req=["A second-cycle qualification, or at least 240 credits including 60 at second-cycle level, or equivalent knowledge.",
         "At least 30 second-cycle credits in media and communication studies, or equivalent knowledge, and an independent project of at least 15 second-cycle credits.",
         "A proven ability to conduct fieldwork in Swedish.",
         "Sufficient English to engage with research literature and take part in doctoral courses and seminars. Excellent English, relevant knowledge of children's media culture and experience of working with children are desirable.",
         "A police record extract is required from the candidate who is offered the position."],
    docs=["A CV with certified copies of degree certificates, academic transcripts and other relevant documents.", "A copy of the master's thesis and any other scholarly publications.",
          "A personal statement on your background, interest and motivation.", "A dissertation proposal of at most five pages showing how your research addresses the aims and scope of DigiRights, stating how AI was used in preparing the application if it was.", "Contact details for two referees."],
    how=["Apply through the Lund University recruitment portal by 28 February 2027 with the documents listed above.", "Online interviews are held in May and a decision is announced in June 2027.",
         "The candidate who is offered the position must provide a police record extract before the employment is finalised."],
    dates="- Application deadline: 28 February 2027\n- Interviews (online): May 2027\n- Decision: June 2027\n- Start date: 30 August 2027",
    lang="Sufficient English is required, and a proven ability to conduct fieldwork in Swedish is also required.", deadline="2027-02-28",
    deadline_note="The advert gives 28 February 2027 as the application deadline.",
    notes=("Project, duties, requirements, documents, recruitment timeline and deadline read on the official Lund University vacancy page on 13 Dec 2026. "
           "The page does not state a salary and does not mention visa sponsorship. Swedish-language fieldwork ability is a requirement, which limits the post to applicants who can work in Swedish."),
    meta_title="Doctoral Student: Children and Digital Media | Lund",
    meta_desc="Four-year funded doctoral post in the DigiRights project on children's digital rights at Lund University. Deadline: 28 February 2027.",
    tips=["The advert requires a proven ability to conduct fieldwork in Swedish.", "If AI helped prepare the application, the advert asks you to say how.", "A police record extract is needed if you are offered the post."],
    deadline_text="28 February 2027.", degree_q="Do I need a Master's degree?",
    degree_a="You need a second-cycle qualification or equivalent, 30 second-cycle credits in media and communication studies and an independent project of at least 15 credits.",
    contract_a="Four years, or up to five years with 20% departmental duties, starting on 30 August 2027.",
    extra_faq=[("Do I need to speak Swedish?", "Yes for fieldwork: the advert requires a proven ability to conduct fieldwork in Swedish, in addition to English.")],
    country="SE"))

# =================================================================== SCIENCES PO BOUTMY
BOUT = "https://www.sciencespo.fr/students/en/fees-funding/bursaries-financial-aid/emile-boutmy-scholarship/"
items.append(base(
    kind="scholarship", slug="sciences-po-emile-boutmy-scholarship-undergraduate-college-2027",
    title="Sciences Po Émile Boutmy Scholarship for Non-EU Undergraduate Students (Fall 2027 Entry)",
    organization="Sciences Po", organization_type="university", country_code="FR", city="Paris",
    education_levels=["undergrad"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown",
    field_of_study="Sciences Po Undergraduate College programme (all subjects offered)",
    min_qualification="First-time applicant from outside the EU, household not taxed in the EU, who is admitted to the Sciences Po undergraduate programme",
    duration="First year, with the amount set at admission and adjusted each year",
    funding_coverage="A tuition fee exemption of either EUR 9,500 or a total exemption, as determined at admission.",
    summary="Sciences Po's Émile Boutmy Scholarship waives EUR 9,500 or all tuition fees for the best non-EU undergraduate applicants. Applicants from foreign secondary schools must apply by 13 January 2027.",
    overview=("Sciences Po created the Émile Boutmy scholarship, named after its founder, to welcome the best international students from outside the European Union. At undergraduate level it entitles recipients to either a total exemption or an exemption of EUR 9,500 from tuition fees. The amount is set at admission and adjusted each year in line with any increase in tuition fees. It is awarded to students arriving for their first year, and it is automatically renewed if the student continues to the Master's level at Sciences Po.\n\n"
              "The scholarship is awarded on merit and according to the profile sought for the programme. Allocation is tied to the admissions process, and the criteria for excellence are evaluated solely as part of the review of the application. You cannot apply for the scholarship alone: you must apply to the Undergraduate College and be admitted. It cannot be combined with other scholarships awarded by Sciences Po and its partners, but it can be combined with external scholarships.\n\n"
              "Applicants from foreign secondary schools must tick that they are applying for the Boutmy scholarship in the Financial information section of their Sciences Po application. The page gives 13 January 2027 as the deadline for these applicants, with results in April. The master's deadlines on the same page (18 October and 29 November) have already passed."),
    organization_info="Sciences Po is a university-level institution for the social sciences in Paris, France.",
    eligibility=("- You must be a first-time applicant to Sciences Po from a non-European Union state, and your household must not file taxes within the EU. Sciences Po looks at the tax residence of your parents, not only your own.\n"
                 "- You must be admitted to the undergraduate or master's programme; this listing covers the Undergraduate College.\n"
                 "- Not eligible: Swiss and Norwegian applicants, candidates with dual citizenship including an EU citizenship, exchange students, students already enrolled at Sciences Po, and candidates who apply through the French admission procedure for undergraduates from French schools under different rules.\n"
                 "- If you defer your admission, the scholarship is lost, and you cannot apply for it the following year.\n"
                 "- If you do not validate your academic year, the scholarship is lost."),
    required_documents="A complete Sciences Po undergraduate application with the Boutmy scholarship selected in the Financial information section, including all requested documents and any required language test, by the scholarship deadline. Only complete files are considered.",
    application_procedure=("1. Apply to the Sciences Po Undergraduate College through the online application platform as an applicant from a foreign secondary school.\n"
                           "2. Indicate that you are applying for the Émile Boutmy scholarship in the Financial information section of the application.\n"
                           "3. Attach your language test results if applicable, and make sure your application is complete by 13 January 2027.\n"
                           "4. Results are announced in April. The scholarship cannot be requested after admission."),
    important_dates="- Deadline, undergraduate applicants from foreign secondary schools: 13 January 2027 (results in April)\n- Deadline, undergraduate applicants from French secondary schools: 1 April 2027\n- Master's deadlines: 18 October and 29 November (already passed)",
    language_details="You must provide the applicable language test results by the scholarship application deadline. The page does not name the tests for this scholarship.",
    official_source_url=BOUT, application_url=BOUT,
    deadline_date="2027-01-13", deadline_note="The page gives 13 January 2027 for undergraduate applicants from foreign secondary schools. Applicants from French secondary schools have a separate 1 April 2027 deadline, and no requests are accepted after the deadline.",
    verification_notes="Eligibility, exclusions, amounts, application method and the undergraduate and master's deadlines read on the official Sciences Po scholarship page on 13 Dec 2026. The master's deadlines on the page have passed, so this listing covers the undergraduate deadline only.",
    recurring=1, next_cycle_note="Sciences Po publishes the Émile Boutmy scholarship every year with new deadlines.",
    meta_title="Sciences Po Émile Boutmy Scholarship 2027",
    meta_description="Sciences Po waives EUR 9,500 or all tuition for top non-EU undergraduate applicants. Deadline: 13 January 2027.",
    applicant_notes=("- You cannot apply for the scholarship after you are admitted, so tick the box in your application.\n"
                     "- Your parents' tax residence outside the EU decides eligibility.\n"
                     "- Language test results must reach Sciences Po by the scholarship deadline.\n"
                     "- Deferring your admission loses the scholarship."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a first-time applicant from outside the EU whose household does not file taxes in the EU, and you are admitted to the programme.\n"
         "Q: How much is it worth?\nA: A tuition fee exemption of EUR 9,500 or a total exemption, set at admission.\n"
         "Q: What is the deadline?\nA: 13 January 2027 for undergraduate applicants from foreign secondary schools. Results come in April.\n"
         "Q: Is IELTS required?\nA: You must provide the applicable language test results by the deadline. The page does not name the tests for this scholarship.\n"
         "Q: Can I apply for the scholarship only?\nA: No. You must apply to Sciences Po and be admitted before the scholarship is considered.\n"
         "Q: Is it automatic?\nA: No. You must indicate that you are applying in the Financial information section of your application.")))

out = pathlib.Path(__file__).with_name("batch09.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
