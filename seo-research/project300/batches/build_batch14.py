#!/usr/bin/env python3
"""Batch 14: internships and scholarships read on official pages on 13 Dec 2026.
Run: python3 build_batch14.py -> writes batch14.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, schol, intern, VISA

items = []

# ------------------------------------------------------------------ WMO internship programme (Geneva and regional offices)
items.append(intern(
    slug="wmo-internship-programme-geneva-stipend-2027", url="https://wmo.int/jobs/wmo-internships",
    title="WMO Internship Programme, Geneva (CHF 1,500 Monthly Stipend, Students and Recent Graduates)",
    org="World Meteorological Organization (WMO)", otype="other", cc="CH", city="Geneva",
    salary="Interns recruited in Geneva receive a stipend of CHF 1,500 per month; remote interns CHF 300 per month; regional office interns a 10% daily subsistence allowance for 30 days a month.",
    summary="The World Meteorological Organization offers 3 to 12 month internships in Geneva, regional offices or remotely. Students and recent graduates apply to individual postings on the WMO recruitment site; Geneva interns receive CHF 1,500 a month.",
    overview=("The WMO Internship Programme looks for interns from around the world and offers students and recent graduates a range of opportunities in meteorology, climatology, operational hydrology, related geophysical sciences and public international administration. It has agreements with universities and academic institutions that specialise in areas relevant to WMO's work.\n\n"
              "The programme is open to students and recent graduates who are interested in an area related to WMO's core activities and who are approaching the end of their studies and preparing a thesis, need an internship to complete their studies, have graduated recently and are aged between 21 and 35 with less than two years of relevant work experience, hold a scholarship for an internship placement in an international organisation, or are sponsored by a governmental or non-governmental entity or an academic institution. Interns are employed for a minimum of three months and a maximum of twelve months.\n\n"
              "Interns recruited in Geneva receive a stipend of CHF 1,500 per month. Interns in WMO regional or sub-regional offices receive a 10% daily subsistence allowance for 30 days a month, and remote interns receive CHF 300 per month. If a Member State or university funds the intern, the sending entity's allowance rate applies. Health and accident insurance is covered for interns outside Switzerland; Swiss-based interns must take out insurance and WMO adds the cost to the stipend. Openings are advertised individually on the WMO recruitment site, each with its own details."),
    orginfo="The World Meteorological Organization (WMO) is a specialised agency of the United Nations for weather, climate and water, with its secretariat in Geneva, Switzerland.",
    elig=["You must be a student approaching the end of studies, a student who needs an internship to complete studies, or a recent graduate aged 21 to 35 with less than two years of relevant work experience.", "Applicants holding an internship scholarship, or sponsored by a governmental or non-governmental entity or an academic institution, are also eligible.", "You must be interested in an area related to WMO's core activities.", "A working knowledge of English, spoken and written, is essential; a second UN language (Arabic, Chinese, French, Russian or Spanish) is desirable.", "The programme page gives no nationality restriction; individual postings may add requirements."],
    docs="Not specified on the programme page. Each internship posting on the WMO recruitment site lists what to submit.",
    how=["Read the WMO internship page and the eligibility groups.", "Open the WMO recruitment site through the 'View current openings' link and find an internship posting that matches your field.", "Apply to the posting by its stated deadline, following the instructions in that posting."],
    dates="- Application deadline: set in each internship posting on the WMO recruitment site\n- Duration: 3 to 12 months\n- Annual leave: 2.5 days per month of internship",
    lang="Working knowledge of English (oral and written) is essential; a second UN language is desirable.",
    dnote="WMO advertises internships as individual postings on its recruitment site. The programme page gives no single deadline, and the postings themselves could not be read here.",
    notes="Eligibility groups, stipend rates, duration, leave and insurance read on the official WMO internships page on 13 Dec 2026. Individual postings on WMO's recruitment site (a script-based page) were not readable, so current vacancies and closing dates are not stated.",
    mt="WMO Internship Programme Geneva | CHF 1,500 Stipend",
    md="WMO internships in Geneva with a CHF 1,500 monthly stipend for students and recent graduates, 3 to 12 months. Apply to current postings.",
    tips=["Check each posting's own deadline on the WMO recruitment site.", "Recent graduates must be aged 21 to 35 with under two years of relevant experience.", "Do not send your application through multiple routes."],
    qa=[("Can Pakistani students apply?", "The programme page does not restrict nationality. You need to fit one of the listed student, recent-graduate or sponsored groups, and each posting may add conditions."),
        ("Is the WMO internship paid?", "Yes. Geneva interns receive CHF 1,500 a month, remote interns CHF 300 a month and regional-office interns a 10% daily subsistence allowance."),
        ("How long is the internship?", "A minimum of three months and a maximum of twelve."),
        ("How do I apply?", "Use the 'View current openings' link on the WMO internships page and apply to an individual internship posting."),
        ("What age limit applies?", "Recent graduates must be between 21 and 35 with under two years of relevant work experience."),
        ("Which languages are needed?", "Working English is essential; a second UN language is desirable.")],
    cycle="WMO advertises internship postings throughout the year."))

# ------------------------------------------------------------------ MPI for Behavioral Economics (Bonn) student internships
items.append(intern(
    slug="max-planck-institute-behavioral-economics-bonn-student-internship-summer-2027", url="https://www.econ.mpg.de/10833/Internships-Science",
    title="Max Planck Institute for Behavioral Economics Student Internship, Bonn (Summer Semester 2027)",
    org="Max Planck Institute for Behavioral Economics (formerly Research on Collective Goods)", otype="other", cc="DE", city="Bonn",
    salary="Remuneration in line with the federal guidelines for internships; the amount is not stated on the page.",
    summary="The Max Planck Institute for Behavioral Economics in Bonn offers research internships of up to twelve weeks to law, economics, psychology and sociology students from the fifth semester. The deadline for the summer semester is 31 December.",
    overview=("The institute offers a limited number of internships for students. The requirements are an interest in the institute's areas of research, the capacity to work on projects independently and an above-average academic track record. Students of law, economics, psychology, sociology and neighbouring courses of study may apply as of the fifth semester of their bachelor's or master's course. You indicate on the application form which research group you would like to join.\n\n"
              "Interns gain insight into a current research project and may take part in presentations, seminars and internal courses. A voluntary internship lasts a maximum of twelve weeks; for mandatory internships you specify the required duration and include a document proving the requirement. Remuneration follows the federal guidelines for internships, and the page does not give an amount.\n\n"
              "The page states application deadlines of 31 December for the following summer semester and 30 June for the winter semester. This listing uses 31 December 2026 as the next deadline under that rule. A full application includes a cover letter, a CV, copies of relevant certificates and a relevant seminar paper (an extract of at most ten pages), sent by email to the institute's personnel office at the address on the page."),
    orginfo="The Max Planck Institute for Behavioral Economics, formerly the Max Planck Institute for Research on Collective Goods, is a research institute of the Max Planck Society in Bonn, Germany.",
    elig=["You must be a student of law, economics, psychology, sociology or a neighbouring subject, in the fifth semester or later of a bachelor's or master's course.", "You need an interest in the institute's research areas, the ability to work on projects independently and an above-average academic record.", "Voluntary internships last at most twelve weeks; mandatory internships need proof of the requirement and the required duration.", "The page gives no nationality restriction. Visa and work-permit sponsorship are not specified by the official source."],
    docs=["A cover letter.", "A CV.", "Copies of relevant certificates.", "A relevant seminar paper (an extract of at most ten pages).", "For mandatory internships, a document proving the requirement and the required duration."],
    how=["Choose the research group you want to join and note it on your application.", "Prepare a cover letter, CV, certificates and a seminar paper extract of at most ten pages.", "Email the full application to the institute's personnel office, at the address on the page, by 31 December 2026."],
    dates="- Deadline for the following summer semester: 31 December\n- Deadline for the winter semester: 30 June\n- Duration: at most 12 weeks for voluntary internships",
    lang="Not specified on the internship page.",
    dnote="The page gives 31 December as the deadline for the following summer semester and 30 June for the winter semester. This listing uses 31 December 2026.",
    notes="Eligibility, duration, documents, remuneration rule and the standing deadlines read on the official institute internship page on 13 Dec 2026. The page does not state the year of the deadline; 31 December 2026 follows from its rule for the following summer semester. Bonn confirmed on the institute home page.",
    mt="MPI Behavioral Economics Bonn Student Internship 2027",
    md="Research internships of up to 12 weeks at a Max Planck institute in Bonn for law, economics and psychology students. Deadline: 31 December 2026.",
    tips=["The deadline rule is 31 December for the summer semester and 30 June for the winter semester.", "Include a seminar paper extract of at most ten pages.", "Name the research group you want on the application form."],
    qa=[("Can Pakistani students apply?", "The page names no nationality restriction. You must study law, economics, psychology, sociology or a neighbouring subject and be in at least the fifth semester."),
        ("Is the internship paid?", "Remuneration follows the federal guidelines for internships. The page does not state an amount."),
        ("How long can the internship last?", "A voluntary internship lasts at most twelve weeks."),
        ("What is the deadline?", "31 December for the following summer semester, and 30 June for the winter semester. This listing uses 31 December 2026."),
        ("What should my application include?", "A cover letter, CV, copies of relevant certificates and a seminar paper extract of at most ten pages."),
        ("How do I apply?", "Send the full application by email to the institute's personnel office at the address on the internship page.")],
    cycle="The institute accepts applications twice a year: 31 December for the summer semester and 30 June for the winter semester.",
    deadline="2026-12-31"))

# ------------------------------------------------------------------ Inria research internships (jobs.inria.fr, read 13 Dec 2026)
BASE_URL = "https://jobs.inria.fr/public/classic/en/offres/2026-"
ABOUT = ("Inria is the French national institute for research in digital science and technology. "
         "On its vacancy pages it describes its role as supporting the French government in national research and innovation strategies in the digital field. ")
CENTRES = {
    "cote": "The vacancy page places the position at the Centre Inria d'Université Côte d'Azur, which it describes as active in artificial intelligence, data science, IT system security, robotics, network engineering, digital biology, computational neuroscience and health data.",
    "grenoble": "The vacancy page places the team at the Centre Inria de l'Université Grenoble Alpes, with almost 600 people in 23 research teams and 9 research support departments on three Grenoble campuses, working closely with Université Grenoble Alpes, CNRS, CEA and INRAE.",
    "rennes": "The vacancy page places the team at the Inria Centre at Rennes University, which it describes as having more than thirty research teams within a rich research and innovation ecosystem.",
    "lille": "The vacancy page places the team at the Inria centre at the University of Lille, created in 2008, which employs 360 people including 305 scientists in 16 research teams.",
    "paris": "The vacancy page places the team at Inria in Paris.",
    "bordeaux": "The vacancy page places the team at Inria in Bordeaux.",
}
ZRR = ("The page says the position is likely to be in a restricted area (ZRR) under French decree 2011-1425 on protecting national scientific and technical potential: entry is authorised by the unit director after a favourable ministerial decision, "
       "and an unfavourable decision would cancel the appointment.")
DOCS_NOTE = "The vacancy page does not list the required documents. The online application form on the Inria website shows what must be uploaded. Not specified by the official source."
DOCS_CVCL = "A CV and a cover letter, submitted online on the Inria website."
DIVERSITY = "The page states that, as part of Inria's diversity policy, all Inria positions are accessible to people with disabilities."


INRIA_LANG = {
    "10776": "The vacancy page lists good written and oral communication skills in both French and English among the skills required.",
    "10745": "The vacancy page asks for good reading and writing skills in English, particularly for scientific literature, and says French is appreciated but not required.",
    "10649": "The vacancy page asks for good English communication skills.",
    "10713": "The vacancy page says the main communication language is English.",
    "10525": "The vacancy page lists the languages as French and/or English.",
}


def inria_intern(*, ref, slug, title, team, centre, city, summary, paras, req, start, duration, deadline, dl_text, salary, salary_known,
                 meta_title, meta_desc, tips, docs=None, qual_text="Master's or equivalent"):
    url = BASE_URL + ref
    return acad_job(
        slug=slug, url=url, title=title, org=f"Inria, {team}", city=city, cat="internship", qual="student", exp="student", emp=["internship"],
        salary=salary, salary_known=salary_known, summary=summary, paras=paras, org_info=ABOUT + CENTRES[centre],
        req=list(req) + ([INRIA_LANG[ref]] if ref in INRIA_LANG else []) + [ZRR], docs=[docs or DOCS_NOTE],
        how=["Open the official Inria vacancy page and select Apply for this position.",
             "Submit your application online on the Inria website. The page warns that applications collected through other channels may not be processed, and that you must enter your e-mail address to save your application.",
             f"Apply by {dl_text}."],
        dates=f"- Application deadline: {dl_text}\n- Start date: {start}\n- Duration: {duration}",
        lang=INRIA_LANG.get(ref, "Not specified on the vacancy page."), deadline=deadline,
        deadline_note=f"The Inria vacancy page gives {dl_text} as the deadline to apply.",
        notes=("Title, team, tasks, level, duration, start date, remuneration line and deadline read on the official Inria vacancy page on 13 Dec 2026. "
               "The page names supervisors; no personal contact details are repeated here."),
        meta_title=meta_title, meta_desc=meta_desc, tips=list(tips) + [DIVERSITY],
        deadline_text=f"{dl_text}, as shown on the official Inria vacancy page.",
        degree_q="What level of study is required?", degree_a=f"Inria lists the level of qualification required as: {qual_text}. The page classifies the post as an internship (research).",
        contract_a=f"{duration}, starting {start}.",
        extra_faq=[("Does the security procedure affect international applicants?",
                    "The page says the position is likely to be in a restricted area (ZRR), that entry requires a favourable ministerial decision and that an unfavourable decision would cancel the appointment. "
                    "It does not explain how this applies to particular nationalities, so confirm the position with the recruiting team before you plan a move.")],
        country="FR", org_type="other",
        apply_a="Use the Apply for this position button on the official Inria vacancy page and submit online on the Inria website.")


items.append(inria_intern(
    ref="10776", slug="inria-internship-bci-neuroimaging-signal-processing-nerv-paris-2027",
    title="Master's Internship in Signal Processing of Brain-Computer Interface (BCI) Neuroimaging Data, Inria NERV (Paris, 2027)",
    team="NERV team (Paris)", centre="paris", city="Paris",
    summary="A six-month research internship at Inria's NERV team in Paris for a Master 2 student to run brain-computer interface experiments and analyse EEG data in Python, starting 18 January 2027. Apply by 31 January 2027.",
    paras=["As part of the Inria Quadrant Program (PIQ) UPLIFT project, the NERV team is looking for a Master 2 intern to conduct brain-computer interface (BCI) experiments and analyse the extracted data to identify parameters for customising or optimising the processing chain. Subjects modulate their brain activity to control an external device while brain data are recorded with electroencephalography (EEG) and analysed offline to train AI classification algorithms.",
           "The intern is supervised by the R&D engineer in charge of the project and contributes to a motor-imagery experiment campaign of about 60 sessions between January and June, then to the in-depth analysis of the collected data. The work covers assisting with the experiments (welcoming participants, setting up equipment, checking signals, collecting data), offline analysis pipelines in Python (feature stability, learning curves, functional coherence over time, time-window parameters) and writing technical and scientific documentation.",
           "The page lists good proficiency in Python and its scientific packages (NumPy, SciPy, scikit-learn, Matplotlib or Seaborn), knowledge of signal processing and basic to intermediate statistics, and good software practices such as git. It gives no remuneration figure. The internship starts on 18 January 2027 and lasts six months, and the application deadline is 31 January 2027."],
    req=["A Master 2 student (Inria lists Master's or equivalent as the level of qualification required).", "Good proficiency in Python and its scientific packages, knowledge of signal processing, and basic to intermediate statistics.", "Good software practices, including version control with git; experience with physiological signals such as EEG is a plus."],
    start="18 January 2027", duration="6 months", deadline="2027-01-31", dl_text="31 January 2027", salary="", salary_known=False,
    meta_title="Inria BCI Neuroimaging Internship Paris 2027",
    meta_desc="Six-month Inria internship in Paris analysing EEG data from brain-computer interface experiments. Deadline: 31 January 2027.",
    tips=["The page asks for Python skills and signal-processing knowledge.", "The experiment campaign runs between January and June, with about 60 sessions."]))

items.append(inria_intern(
    ref="10810", slug="inria-internship-neural-network-hybrid-mechanistic-models-vaccine-sistm-bordeaux-2027",
    title="Internship on Neural-Network Methods for Hybrid Mechanistic Models of Vaccine Response, Inria SISTM (Bordeaux, 2027)",
    team="SISTM team (Bordeaux)", centre="bordeaux", city="Bordeaux",
    summary="A five-month research internship in Bordeaux developing deep-learning inference for partially specified mechanistic models of vaccine-induced immune response, starting 1 February 2027. Apply by 10 January 2027.",
    paras=["The intern works on deep-learning-based inference methods for partially specified mechanistic models in a population setting, to analyse data collected during vaccine trials. The immunological goal is to better understand germinal centre activity and its evolution after vaccination, working with preclinical and clinical data in partnership with the Vaccine Research Institute.",
           "The main activities are the methodological development of statistical inference methods and real-data analysis, with additional reporting and oral presentation. Examples include developing programs for semi-parametric inference of nonlinear mixed-effects ODE models, applying them to real data quantifying the vaccine-induced humoral immune response, writing documentation and reports, and presenting progress to partners and members of the SISTM team.",
           "The page seeks a candidate with a master's degree (or engineering school diploma) in mathematics, physics, computer science or statistics and a strong background in at least dynamical systems, statistics or deep learning. Proven experience in a scientific programming language, preferably Python, is required. The page gives no remuneration amount, only that it follows the current remuneration scheme. The internship lasts five months from 1 February 2027, with a deadline of 10 January 2027."],
    req=["A master's degree or engineering school diploma in mathematics, physics, computer science or statistics (Inria lists Graduate degree or equivalent).", "A strong background in at least dynamical systems, statistics or deep learning.", "Proven experience in at least one scientific programming language, preferably Python.", "Experience in mechanistic modelling or applications in biology is recommended; previous work in immunology or vaccinology is a plus."],
    start="1 February 2027", duration="5 months", deadline="2027-01-10", dl_text="10 January 2027",
    salary="Remuneration in accordance with the current remuneration scheme; the page gives no amount.", salary_known=True,
    meta_title="Inria Vaccine Modelling Internship Bordeaux 2027",
    meta_desc="Five-month Inria internship in Bordeaux on neural-network inference for vaccine immune-response models. Deadline: 10 January 2027.",
    tips=["The page asks for a strong background in dynamical systems, statistics or deep learning.", "Proven scientific programming, preferably Python, is required."],
    qual_text="Graduate degree or equivalent"))

items.append(inria_intern(
    ref="10745", slug="inria-internship-machine-learning-interactive-visualization-analysis-sophia-antipolis-2027",
    title="Master's Internship in Machine Learning for Interactive Visualization Analysis, Inria (Sophia Antipolis, 2027)",
    team="DIVA project (Sophia Antipolis)", centre="cote", city="Sophia Antipolis",
    summary="A six-month Master's research internship at Inria in Sophia Antipolis developing machine learning methods to extract knowledge graphs from the source code of interactive visualisations, starting 1 February 2027. Apply by 2 January 2027.",
    paras=["The ANR-funded DIVA project models user activity within interactive visualisation systems as knowledge graphs, to understand how users explore and analyse data and to design adaptive visualisation systems. The DIVA-O ontology describes visualisations and their encodings, interaction events, user actions and view manipulations. Libraries such as D3.js do not provide structured semantic descriptions, so the internship develops machine learning methods to analyse the source code of interactive visualisations, extract descriptions compliant with DIVA-O and build a knowledge graph.",
           "The tasks listed are to investigate approaches for extracting semantic information from the source code of D3.js visualisations, to build a corpus of visualisations and an annotation schema based on DIVA-O, to develop and test machine learning methods that identify visualisation techniques, graphical marks, data, visual channels and scales, to explore the identification of user interactions and their hierarchy, and to integrate the extracted information into a DIVA-O-compliant knowledge graph and evaluate the results.",
           "Inria lists Master's or equivalent as the level of qualification. The remuneration line says only that an internship gratification rate applies, with no amount. The internship lasts six months from 1 February 2027 and the page gives 2 January 2027 as the deadline."],
    req=["Master's level or equivalent, as listed by Inria.", "Interest in machine learning and in the analysis of the source code of interactive visualisations, especially those built with D3.js.", "The remaining skill requirements are not shown in the page text read; the full vacancy page lists them."],
    start="1 February 2027", duration="6 months", deadline="2027-01-02", dl_text="2 January 2027",
    salary="An internship gratification applies; the page gives no amount.", salary_known=True,
    meta_title="Inria Machine Learning Visualization Internship 2027",
    meta_desc="Six-month Master's internship at Inria Sophia Antipolis on machine learning for interactive visualization analysis. Deadline: 2 January 2027.",
    tips=["The deadline falls just after the new year, so prepare your CV and cover letter in advance.", "Read the full vacancy page for the complete list of skills."]))

items.append(inria_intern(
    ref="10649", slug="inria-internship-uncertainty-aware-video-processing-structural-health-monitoring-i4s-rennes-2027",
    title="Master Internship in Uncertainty-Aware Video Processing for Structural Health Monitoring, Inria I4S (Rennes, 2027)",
    team="I4S team (Rennes)", centre="rennes", city="Rennes",
    summary="A six-month Master internship at Inria's I4S team in Rennes, with Gustave Eiffel University, on estimating measurement uncertainty from video of bridges and buildings, starting 1 February 2027. Apply by 31 December 2026.",
    paras=["The internship takes place at the Inria centre at the University of Rennes within the I4S research team, under the supervision of researchers named on the page, in collaboration with Gustave Eiffel University (Nantes campus, SII laboratory). The central question is whether the reliability of a measurement can be estimated without knowing the true value, and how useful information can be extracted from high-dimensional noisy data.",
           "Video-based motion measurement can support Structural Health Monitoring of bridges, buildings and wind turbines without installing physical sensors. Processing video recordings can extract motion signals at thousands of points, creating a dense network of virtual sensors. The page describes two themes: estimating measurement uncertainty without reference sensors, and developing smarter data reduction methods for processing thousands of motion signals.",
           "Inria lists Master's or equivalent as the level of qualification. The page text read gives no remuneration line. The internship lasts six months from 1 February 2027, and the deadline to apply is 31 December 2026."],
    req=["Master's level or equivalent, as listed by Inria.", "An interest in signal and video processing and in uncertainty estimation for structural monitoring.", "The remaining skill requirements are not shown in the page text read; the full vacancy page lists them."],
    start="1 February 2027", duration="6 months", deadline="2026-12-31", dl_text="31 December 2026", salary="", salary_known=False,
    meta_title="Inria Structural Health Monitoring Internship 2027",
    meta_desc="Six-month Master internship at Inria Rennes on uncertainty-aware video processing for structural monitoring. Deadline: 31 December 2026.",
    tips=["The work is a collaboration with Gustave Eiffel University in Nantes.", "The page text read does not state a remuneration; check the full page."]))

items.append(inria_intern(
    ref="10713", slug="inria-internship-active-learning-pde-surrogates-datamove-grenoble-2027",
    title="Master Internship in Active Learning for Foundational PDE Surrogates, Inria DataMove (Grenoble, 2027)",
    team="DataMove team (Saint-Martin-d'Hères, Grenoble)", centre="grenoble", city="Saint-Martin-d'Hères",
    summary="A Master 2 (or engineering school final-year) internship of at least four months at Inria DataMove near Grenoble on active learning for neural PDE surrogates, starting 1 February 2027. Allowance about EUR 600 gross a month. Apply by 31 December 2026.",
    paras=["This master internship (M2 or engineering school final-year project) takes place at the DataMove team in the IMAG building on the Saint-Martin-d'Hères campus of Université Grenoble Alpes. The page says the length is at least four months and the start date is flexible but needs a two-month delay before the internship begins. A PDE surrogate is a neural network trained to approximate a classical PDE solver such as a CFD solver, which acts as the data generator.",
           "The team develops online training for PDE surrogates, in which solver instances run and feed the training directly, and an active learning method called OGAS that trains a fast diffusion model in parallel with the surrogate to choose which solver parameters to simulate next, conditioned on a training-difficulty signal such as the loss. The internship builds on this work for foundational PDE surrogates.",
           "Inria lists the contract type as an internship agreement and Master's or equivalent as the level of qualification. The remuneration line gives EUR 4.50 per hour of actual presence at 1 January 2026, about EUR 600 gross per month. The listing shows a start of 1 February 2027, a duration of six months and a deadline of 31 December 2026."],
    req=["A Master 2 or engineering school final-year student; Inria lists Master's or equivalent and the contract type as an internship agreement.", "The page asks for a two-month delay before the start date.", "The remaining skill requirements are not shown in the page text read; the full vacancy page lists them."],
    start="1 February 2027 (flexible, with a two-month delay)", duration="6 months (at least 4 months according to the description)", deadline="2026-12-31", dl_text="31 December 2026",
    salary="EUR 4.50 per hour of actual presence (value at 1 January 2026), about EUR 600 gross per month (internship allowance).", salary_known=True,
    meta_title="Inria PDE Surrogates Internship Grenoble 2027",
    meta_desc="Master internship at Inria DataMove near Grenoble on active learning for PDE surrogates, about EUR 600 a month. Deadline: 31 December 2026.",
    tips=["The allowance is about EUR 600 gross per month for actual presence.", "The start date needs a two-month delay after acceptance."]))

items.append(inria_intern(
    ref="10556", slug="inria-internship-gray-box-tunneling-multi-objective-combinatorial-optimization-lille-2027",
    title="Research Internship in Gray-Box Tunneling for Multi-Objective Combinatorial Optimization, Inria Lille (2027)",
    team="Lille research centre", centre="lille", city="Villeneuve-d'Ascq",
    summary="A six-month research internship at Inria's Lille centre developing tunneling mechanisms between Pareto Local Optima for multi-objective combinatorial optimization, starting 1 March 2027. Allowance EUR 4.50 an hour. Apply by 31 December 2026.",
    paras=["Multi-objective combinatorial optimization optimises several conflicting objective functions over a discrete decision space. Many such problems have a gray-box structure, so objectives can be decomposed into sub-functions involving few variables, for example through bounded-degree Walsh transforms. Gray-box optimization is well studied for single objectives but largely unexplored for several. The internship develops tunneling mechanisms that let algorithms move between Pareto Local Optima, with a focus on partition crossover.",
           "The page lists three directions: analysing Pareto Local Optima under tunneling mechanisms such as partition crossover, designing new multi-objective tunneling mechanisms (decomposition-based or dominance-based), and integrating tunneling into HPC-accelerated multi-objective search algorithms. The work can involve theoretical analysis, algorithm design, experimental evaluation or a mix, and contributes to scientific publications or research software. A strong interest in fundamental research and good programming skills are expected.",
           "Inria lists Master's or equivalent as the level of qualification. The remuneration line is EUR 4.50 per hour according to current regulations. The internship starts on 1 March 2027, lasts six months in Villeneuve-d'Ascq and closes to applications on 31 December 2026. The instruction to apply asks for a CV and a cover letter."],
    req=["Master's level or equivalent, as listed by Inria.", "Good programming skills and a strong interest in fundamental research and open-ended algorithmic questions.", "Interest in combinatorial optimization, local search and multi-objective optimization."],
    start="1 March 2027", duration="6 months", deadline="2026-12-31", dl_text="31 December 2026", docs=DOCS_CVCL,
    salary="EUR 4.50 per hour, according to current regulations.", salary_known=True,
    meta_title="Inria Gray-Box Optimization Internship Lille 2027",
    meta_desc="Six-month research internship at Inria Lille on multi-objective combinatorial optimization, EUR 4.50 an hour. Deadline: 31 December 2026.",
    tips=["The page asks for a CV and a cover letter.", "Depending on your interests, the work can be theoretical, algorithmic or experimental."]))

items.append(inria_intern(
    ref="10525", slug="inria-internship-fitness-landscapes-tree-search-heuristics-bonus-lille-2027",
    title="Research Internship on Fitness Landscapes of Tree-Search Heuristics, Inria BONUS (Lille, 2027)",
    team="BONUS team (Lille)", centre="lille", city="Villeneuve-d'Ascq",
    summary="A six-month research internship for final-year Master's or engineering students at Inria's BONUS team in Lille on constraint programming and stochastic heuristics, starting 1 March 2027. Allowance EUR 4.50 an hour. Apply by 31 December 2026.",
    paras=["This research internship is intended for final-year Master's students or engineering school students with an interest in combinatorial optimization, constraint programming and stochastic (hyper-)heuristics. The project is carried out in the BONUS team at the Inria centre of the University of Lille, within the ANR-funded EVARISTE project run with the University of Angers, and the student interacts regularly with the colleagues involved.",
           "Solving a constraint decision problem means assigning values to variables so that all constraints are satisfied. Solutions are often sought with complete tree-search strategies, and the choice of search parameters in solvers is largely empirical and a major obstacle to efficient solving. One line of research in the EVARISTE project is to improve these choices by studying the fitness landscapes of tree-search heuristics.",
           "Inria lists Master's or equivalent as the level of qualification. The remuneration line is EUR 4.50 per hour according to the legal scale. The internship starts on 1 March 2027, lasts six months in Villeneuve-d'Ascq and the deadline to apply is 31 December 2026."],
    req=["A final-year Master's student or engineering school student (Inria lists Master's or equivalent).", "An interest in combinatorial optimization, constraint programming and stochastic (hyper-)heuristics.", "The remaining skill requirements are not shown in the page text read; the full vacancy page lists them."],
    start="1 March 2027", duration="6 months", deadline="2026-12-31", dl_text="31 December 2026",
    salary="EUR 4.50 per hour, according to the legal scale.", salary_known=True,
    meta_title="Inria Tree-Search Heuristics Internship Lille 2027",
    meta_desc="Six-month Inria BONUS internship in Lille on fitness landscapes of constraint-solver heuristics, EUR 4.50 an hour. Deadline: 31 December 2026.",
    tips=["The project is part of the ANR EVARISTE collaboration with the University of Angers.", "The allowance follows the legal scale of EUR 4.50 per hour."]))

items.append(inria_intern(
    ref="10758", slug="inria-internship-synthqc-brain-mri-quality-assessment-epione-aramis-2027",
    title="Internship in Automated Quality Assessment of Brain MRI Scans (SynthQC), Inria Epione and Aramis (2027)",
    team="Epione team (Sophia Antipolis) with the Aramis Lab (Paris)", centre="cote", city="Sophia Antipolis",
    summary="A six-month research internship split between Inria Epione in Sophia Antipolis and the Aramis Lab in Paris on automated quality assessment of brain MRI scans in clinical data warehouses, starting 1 March 2027. Apply by 30 December 2026.",
    paras=["The project takes place between the Epione team in Antibes and the Aramis Lab in Paris, two research teams in medical image analysis and neuroscience. You choose your main work location, with funded travel between the two. The Aramis Lab, a joint CNRS and Inria team of around 40 people, sits at the Pitié-Salpêtrière hospital in downtown Paris, and the Epione team has around 60 people. Both combine machine-learning researchers with medical doctors.",
           "Very large clinical data warehouses now hold the medical data of millions of patients. The AP-HP warehouse brings together medical imaging data from all hospitals in the Paris region, a resource for training and testing machine learning methods. The SynthQC project works on the automated quality assessment of brain MRI scans in such warehouses, and the intern interacts with PhD students, engineers and medical collaborators.",
           "Inria lists Master's or equivalent as the level of qualification. The remuneration line says a traineeship grant depends on attendance hours, with no amount. The internship starts on 1 March 2027, lasts six months, and the deadline to apply is 30 December 2026."],
    req=["Master's level or equivalent, as listed by Inria.", "An interest in medical image analysis, machine learning and neuroimaging.", "The remaining skill requirements are not shown in the page text read; the full vacancy page lists them."],
    start="1 March 2027", duration="6 months", deadline="2026-12-30", dl_text="30 December 2026",
    salary="A traineeship grant that depends on attendance hours; the page gives no amount.", salary_known=True,
    meta_title="Inria SynthQC Brain MRI Internship 2027",
    meta_desc="Six-month Inria internship on automated quality assessment of brain MRI scans in clinical data warehouses. Deadline: 30 December 2026.",
    tips=["You can choose between Sophia Antipolis (Antibes) and Paris as your main work location.", "The deadline falls on 30 December, so apply before the holidays."]))

items.append(inria_intern(
    ref="10747", slug="inria-internship-dictionary-learning-density-fitting-pattern-discovery-commedia-paris-2027",
    title="Master Internship on Dictionary Learning for Density Fitting and Pattern Discovery, Inria COMMEDIA (Paris, 2027)",
    team="COMMEDIA project team (Paris)", centre="paris", city="Paris",
    summary="A six-month Master internship at Inria Paris developing numerical methods for dictionary learning with a prescribed approximation tolerance, with applications to quantum chemistry and biomedical signals, starting 1 March 2027. Apply by 31 December 2026.",
    paras=["The internship takes place in the COMMEDIA project team at Inria Paris. The reconstruction problem is to find an unknown set of functions, called a dictionary and parametrised by unknown parameters, whose linear combination reconstructs a given high-dimensional function. The difficulty is to adapt the size and parameters of the dictionary to a prescribed approximation tolerance using tractable methods, modelled through a convex optimisation approach.",
           "The goal is to develop and analyse numerical methods for the nonlinear optimisation problem of dictionary learning with a prescribed approximation tolerance. The work starts with a review of recent contributions and covers two applications. In density fitting for quantum chemistry, the target is the electron density of a molecular system. In pattern discovery for biomedical signals, brain or heart recordings contain recurring waveforms that a parametrised dictionary can identify, with parameters encoding interpretable quantities.",
           "Inria lists Master's or equivalent as the level of qualification, and also names final-year master students as a valued qualification. The page text read gives no remuneration line. The internship starts on 1 March 2027, lasts six months and the deadline to apply is 31 December 2026."],
    req=["Master's level or equivalent, as listed by Inria; final-year master students are listed as a valued qualification.", "An interest in numerical optimisation, approximation and applications in quantum chemistry or biomedical signals.", "The remaining skill requirements are not shown in the page text read; the full vacancy page lists them."],
    start="1 March 2027", duration="6 months", deadline="2026-12-31", dl_text="31 December 2026", salary="", salary_known=False,
    meta_title="Inria Dictionary Learning Master Internship Paris 2027",
    meta_desc="Six-month Master internship at Inria Paris on numerical dictionary learning for density fitting and pattern discovery. Deadline: 31 December 2026.",
    tips=["Final-year Master's students are listed as a valued qualification.", "The page text read does not state a remuneration; check the full page."]))

for it in items:
    assert it["verification_status"] == "verified"
out = pathlib.Path(__file__).with_name("batch14.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
