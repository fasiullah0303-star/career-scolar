#!/usr/bin/env python3
"""Batch 07 of the 300-opportunity project: 8 Dutch university vacancies (VU Amsterdam, Radboud), Imperial / Stockholm / Bath scholarships, UNICEF internships.
Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch07.py -> writes batch07.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, VISA

items = []

# =================================================================== VU AMSTERDAM
VU_INFO = "Vrije Universiteit Amsterdam (VU Amsterdam) is a public research university in Amsterdam, the Netherlands. "
VU_FAC = "This post is in the Department of Mathematics, Faculty of Science."
VU = "https://workingat.vu.nl/vacancies/"
VU_LANG = "Good communication skills in English are required. The advert and application are in English."
VU_CHECK2 = "The advert says a Certificate of Good Conduct (VOG) and/or an assessment may be part of the application procedure, and that a diploma is always requested at the time of onboarding."
VU_CHECK = "The advert says submitting a diploma is part of the recruitment and selection procedure and that a knowledge security check may form part of it."

items.append(acad_job(
    slug="vu-amsterdam-phd-position-applied-topology-phylogenetics-1361513",
    url=VU + "phd-position-in-applied-topology-amsterdam-1361513",
    title="PhD Position in Applied Topology (Topological Phylogenetics), Vrije Universiteit Amsterdam",
    org="Vrije Universiteit Amsterdam, Department of Mathematics", city="Amsterdam",
    cat="other", qual="masters", exp="fresh", emp=["full_time", "part_time"],
    salary="EUR 3,204 at the start to EUR 4,051 in the fourth year, gross per month, for full-time employment (the post is open for 0.8 to 1.0 FTE)",
    summary=("VU Amsterdam's Department of Mathematics offers a fully funded 4-year PhD in applied algebraic topology, working on topological phylogenetics in a Vidi project. "
             "EUR 3,204 to 4,051 a month. Apply by 7 January 2027."),
    paras=["The Department of Mathematics of Vrije Universiteit Amsterdam welcomes applications for a fully funded, 4-year PhD position in applied algebraic topology. The student works on applications of topology to phylogenetics under the supervision of Renee Hoekzema, within the Vidi project 'Cut, Paste, and Evolve: From Manifolds to the Geometry of Life'. The PhD focuses on topological phylogenetics, building models for co-evolution with tools from topology.",
           "Topology research at VU Amsterdam is part of the Center for Topology, Algebra and their Applications (CTA^2) in the Department of Mathematics. The duties are doing research towards a PhD thesis and teaching tasks of roughly 15% of your time, for instance supervising exercise classes.",
           "The appointment is for 0.8 to 1.0 FTE. It is initially for one year, and after a satisfactory evaluation the contract is extended for a further three years. The preferred starting date is 1 September 2027."],
    org_info=VU_INFO + VU_FAC,
    req=["A (prospective) MSc degree in Mathematics, or an equivalent.", "Good communication skills in English.",
         "Priority goes to candidates with an interest in the research topics of the Vidi grant and in algebraic topology and/or topological data analysis."],
    docs=["A cover letter.", "A list of courses and grades at the MSc level.", "A (draft) MSc thesis, if available.",
          "A curriculum vitae including the names and email addresses of two references.", VU_CHECK],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button by 7 January 2027 and upload the documents listed above.",
         "A selection committee assesses applications, and the advert describes first and later interview steps after the screening.", VU_CHECK],
    dates="- Application deadline: 7 January 2027\n- Preferred start date: 1 September 2027\n- Contract: 1 year, then extended by 3 years after a satisfactory evaluation",
    lang=VU_LANG, deadline="2027-01-07", deadline_note="The advert gives 7 January 2027 as the closing date and asks you to apply by 07.01.2027.",
    notes=("Duties, profile, salary, contract, start date, documents and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The advert does not mention visa sponsorship. The supervisor named on the advert is an academic; no contact details are repeated here."),
    meta_title="PhD in Applied Topology (Phylogenetics) | VU Amsterdam",
    meta_desc="Fully funded 4-year PhD in applied algebraic topology at VU Amsterdam, EUR 3,204 to 4,051 a month. Deadline: 7 January 2027.",
    tips=["A (draft) MSc thesis is requested if you have one.", "Include a list of MSc courses and grades.", "Preference goes to applicants interested in algebraic topology or topological data analysis."],
    deadline_text="7 January 2027.", degree_q="Do I need a Master's degree?", degree_a="You need a prospective or completed MSc in Mathematics, or an equivalent.",
    contract_a="One year first, then a further three years after a satisfactory evaluation, so four years in total.",
    extra_faq=[("Is teaching part of the job?", "Yes, roughly 15% of your time, for instance supervising exercise classes.")]))

items.append(acad_job(
    slug="vu-amsterdam-two-postdoc-positions-algebraic-topology-1359829",
    url=VU + "two-postdoc-positions-in-algebraic-topology-amsterdam-1359829",
    title="Two Postdoc Positions in Algebraic Topology, Vrije Universiteit Amsterdam",
    org="Vrije Universiteit Amsterdam, Department of Mathematics", city="Amsterdam",
    cat="postdoc", qual="phd", exp="early", emp=["full_time", "part_time"],
    salary="EUR 4,599 to EUR 5,760 gross per month for full-time employment (the posts are open for 0.8 to 1.0 FTE)",
    summary=("VU Amsterdam's Department of Mathematics is hiring two postdocs in algebraic topology (85% research, 15% teaching), one linked to the NWO ENW-XL project Symmetry. "
             "EUR 4,599 to 5,760 a month. Apply by 7 January 2027."),
    paras=["The Department of Mathematics of Vrije Universiteit Amsterdam welcomes applications for two postdoctoral positions in algebraic topology, one mentored by Inbar Klang and Renee Hoekzema and one mentored by Renee Hoekzema. The shared position is part of the NWO ENW-XL project 'Symmetry on the interface of topology and higher algebra', which brings together Radboud University Nijmegen, Utrecht University and VU Amsterdam. The other is funded by the Vidi grant 'Cut, Paste, and Evolve: From Manifolds to the Geometry of Life'.",
           "The topic is algebraic topology, with a focus on interactions between homotopy theory and manifold theory, potentially linked to phylogenetics for the Vidi position. Applicants do not need to say which position they want, because they are automatically considered for both. The duties are research in algebraic topology (85%) and contributions to the department's teaching portfolio (15%).",
           "The advert calls these three-year positions, while the offer section says the appointment is initially for 2 years and can be extended for another year after a satisfactory evaluation. The preferred start date is 1 September 2027 and is flexible."],
    org_info=VU_INFO + VU_FAC,
    req=["A PhD in mathematics with expertise in algebraic topology.", "Strong independent research skills.", "Good communication skills in English.",
         "Preference goes to candidates who can connect to existing research strengths in the department, particularly the research of Renee Hoekzema and/or Inbar Klang."],
    docs=["A cover letter describing your motivation.", "A research statement.", "A curriculum vitae including the names and email addresses of two references.", VU_CHECK],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button by 7 January 2027 and upload the documents listed above. One application covers both positions.",
         "A selection committee assesses applications before interviews are arranged.", VU_CHECK],
    dates="- Application deadline: 7 January 2027\n- Preferred start date: 1 September 2027 (flexible)\n- Contract: 2 years at first, extendable by 1 year after a satisfactory evaluation",
    lang=VU_LANG, deadline="2027-01-07", deadline_note="The advert gives 7 January 2027 as the closing date and asks you to apply by 07.01.2027.",
    notes=("Duties, profile, salary, contract, start date, documents and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The introduction says three-year positions while the offer section says an initial 2-year appointment plus a possible 1-year extension; the listing states both. "
           "The advert does not mention visa sponsorship. Mentors named on the advert are academics; no contact details are repeated here."),
    meta_title="Two Postdocs in Algebraic Topology | VU Amsterdam",
    meta_desc="Two postdoctoral positions in algebraic topology at VU Amsterdam, EUR 4,599 to 5,760 a month. Deadline: 7 January 2027.",
    tips=["One application is considered for both positions.", "The advert says the contract starts at 2 years with a possible third year.", "Show how your work connects to the department's topology research."],
    deadline_text="7 January 2027.", degree_q="Is a PhD required?", degree_a="Yes, a PhD in mathematics with expertise in algebraic topology.",
    contract_a="Initially 2 years, with the possibility of a further year after a satisfactory evaluation. The advert's introduction calls them three-year positions.",
    extra_faq=[("Do I choose which of the two positions to apply for?", "No. The advert says applicants are automatically considered for both.")]))

items.append(acad_job(
    slug="vu-amsterdam-phd-position-high-throughput-single-molecule-biophysics-1365715",
    url=VU + "phd-position-in-high-throughput-single-molecule-biophysics-amsterdam-1365715",
    title="PhD Position in High-Throughput Single-Molecule Biophysics, Vrije Universiteit Amsterdam",
    org="Vrije Universiteit Amsterdam, Faculty of Science (Dulin lab)", city="Amsterdam",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="EUR 3,204 at the start to EUR 4,051 in the fourth year, gross per month, for full-time employment",
    summary=("The Dulin lab at VU Amsterdam offers an NWO-funded 4-year PhD to automate a high-throughput single-molecule microscope, with microfluidics, software and machine learning. "
             "EUR 3,204 to 4,051 a month. Closes 31 January 2027."),
    paras=["The Dulin lab at Vrije Universiteit Amsterdam has one NWO-funded PhD position of four years, to start as soon as possible, in high-throughput single-molecule biophysics. The successful candidate automates the lab's high-throughput correlative magnetic tweezers and TIRF microscope: developing a microfluidic lab-on-a-chip, software to run experiments with minimal user involvement, and machine learning methods.",
           "The advert explains that single-molecule techniques capture the heterogeneity of biomolecular reactions but are usually low in throughput, hard to operate and labour-intensive to analyse. The project aims to automate a new generation of single-molecule assays and apply it to biological and biomedical questions.",
           "The appointment is initially for 1 year and, after a satisfactory evaluation, is extended to a total of 4 years. The advert says the position remains open until filled, and gives 31 January 2027 as the closing date on the page."],
    org_info=VU_INFO + "This post is in the Faculty of Science.",
    req=["A master's degree in physics, mechanical engineering or a related field.", "A strong background in computer programming (Python; C++ or CUDA is a plus).",
         "Experience in machine learning, microfluidics or microfabrication, optics, instrument control or single-molecule biophysics, and AI-assisted programming, will be strongly appreciated.",
         "A creative, independent person with a strong work ethic, an interest in crossing research fields and the ability to work in a team.",
         "Proficiency in English, both speaking and writing."],
    docs=["A cover letter (one page maximum).", "A curriculum vitae.", "A list of grades from master and bachelor.", "A publication list, if relevant.",
          "The contact details of 3 references.", "All documents must be written in English. Applications received by email are not considered."],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button and upload the documents listed above. The page shows a closing date of 31 January 2027 and says the position remains open until filled.",
         "The advert describes a CV screening, then hybrid interviews with a selection committee.", VU_CHECK2],
    dates="- Closing date shown on the page: 31 January 2027 (the advert also says the position remains open until filled)\n- Start: as soon as possible\n- Contract: 1 year, then extended to 4 years in total after a satisfactory evaluation",
    lang="Proficiency in English, both speaking and writing, is required. All application documents must be in English.", deadline="2027-01-31",
    deadline_note="The vacancy page shows 31 January 2027 as the closing date. The advert text also says the position will remain open until filled.",
    notes=("Duties, profile, salary, contract, documents and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The page shows a closing date of 31-01-2027 and also says the position remains open until filled; the listing uses the closing date. "
           "The advert does not mention visa sponsorship. The principal investigator's contact details printed on the advert are not repeated here."),
    meta_title="PhD, High-Throughput Single-Molecule Biophysics | VU",
    meta_desc="NWO-funded 4-year PhD in single-molecule biophysics at VU Amsterdam, EUR 3,204 to 4,051 a month. Closes: 31 January 2027.",
    tips=["The advert asks for three references and a list of bachelor and master grades.", "The page says the position remains open until filled, so apply early.", "Programming (Python) is a core requirement."],
    deadline_text="The page shows a closing date of 31 January 2027, and also says the position remains open until filled.",
    degree_q="Do I need a Master's degree?", degree_a="Yes, in physics, mechanical engineering or a related field.",
    contract_a="One year first, then extended to a total of four years after a satisfactory evaluation.",
    extra_faq=[("Is it funded?", "Yes. The advert says the position is NWO funded for four years.")]))

items.append(acad_job(
    slug="vu-amsterdam-postdoc-high-throughput-single-molecule-biophysics-instrumentation-1365961",
    url=VU + "postdoctoral-position-in-high-throughput-single-molecule-biophysics-amsterdam-1365961",
    title="Postdoctoral Position in High-Throughput Single-Molecule Biophysics, Vrije Universiteit Amsterdam",
    org="Vrije Universiteit Amsterdam, Faculty of Science (Dulin lab)", city="Amsterdam",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="EUR 3,706 to EUR 5,760 gross per month for full-time employment (scale 10, researcher profile 4)",
    summary=("The Dulin lab at VU Amsterdam offers an NWO-funded 3-year postdoc to build and characterise a next-generation high-throughput single-molecule microscope. "
             "EUR 3,706 to 5,760 a month. Closes 31 January 2027."),
    paras=["The Dulin lab at Vrije Universiteit Amsterdam has one NWO-funded postdoctoral position of three years, to start as soon as possible, in high-throughput single-molecule biophysics instrumentation. The successful candidate designs, builds and characterises the next-generation prototype of the lab's high-throughput correlative magnetic tweezers and TIRF microscope, and then applies the instrument to biological questions.",
           "The advert looks for an outstanding experimentalist with a PhD in physics, biophysics, engineering or a related field, and strong expertise in instrumentation such as custom optical microscopes, single-molecule fluorescence or force spectroscopy setups. Experience in optical and mechanical design (CAD), programming for instrument control and data analysis (Python, C++, LabVIEW) and single-molecule experiments is also mentioned.",
           "The position is for at least 1 FTE. The contract is initially for 1 year and, after a satisfactory evaluation, is extended for a total of 3 years. The page shows a closing date of 31 January 2027 and the advert says the position remains open until filled."],
    org_info=VU_INFO + "This post is in the Faculty of Science.",
    req=["A PhD in physics, biophysics, engineering or a related field.", "Strong expertise in instrumentation, for example building custom optical microscopes, single-molecule fluorescence or force spectroscopy setups.",
         "Experience in optical and mechanical design (CAD), and in programming for instrument control and data analysis (Python, C++, LabVIEW and similar).",
         "A creative, independent person with a strong work ethic, an interest in crossing research fields and the ability to work in a team.", "Proficiency in English, both speaking and writing."],
    docs=["A cover letter (one page maximum).", "A curriculum vitae.", "A publication list.", "The contact details of 3 references.", "All documents must be written in English. Applications received by email are not considered."],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button and upload the documents listed above. The page shows a closing date of 31 January 2027 and says the position remains open until filled.",
         "The advert describes a CV screening, then hybrid interviews with a selection committee.", VU_CHECK2],
    dates="- Closing date shown on the page: 31 January 2027 (the advert also says the position remains open until filled)\n- Start: as soon as possible\n- Contract: 1 year, then extended to 3 years in total after a satisfactory evaluation",
    lang="Proficiency in English, both speaking and writing, is required. All application documents must be in English.", deadline="2027-01-31",
    deadline_note="The vacancy page shows 31 January 2027 as the closing date. The advert text also says the position will remain open until filled.",
    notes=("Duties, profile, salary, contract, documents and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The page shows a closing date of 31-01-2027 and also says the position remains open until filled; the listing uses the closing date. "
           "The advert does not mention visa sponsorship. The principal investigator's contact details printed on the advert are not repeated here."),
    meta_title="Postdoc, Single-Molecule Biophysics Instruments | VU",
    meta_desc="NWO-funded 3-year postdoc building a single-molecule microscope at VU Amsterdam, EUR 3,706 to 5,760. Closes: 31 January 2027.",
    tips=["The advert looks for hands-on instrumentation and optics experience.", "The page says the position remains open until filled, so apply early.", "Three references are requested."],
    deadline_text="The page shows a closing date of 31 January 2027, and also says the position remains open until filled.",
    degree_q="Is a PhD required?", degree_a="Yes, in physics, biophysics, engineering or a related field.",
    contract_a="One year first, then extended to a total of three years after a satisfactory evaluation."))

items.append(acad_job(
    slug="vu-amsterdam-postdoc-leadership-ai-and-the-future-of-work-augment-1361111",
    url=VU + "postdoctoral-researcher-leadership-ai-and-the-future-of-work-amsterdam-1361111",
    title="Postdoctoral Researcher: Leadership, AI and the Future of Work, Vrije Universiteit Amsterdam",
    org="Vrije Universiteit Amsterdam, School of Business and Economics (People@Work Research Group)", city="Amsterdam",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="EUR 3,706 to EUR 5,760 gross per month for full-time employment (scale 10, researcher profile 4)",
    summary=("VU Amsterdam's People@Work group is hiring a postdoc for the NWA-funded AUGMENT project on how leaders and employees shape AI at work. "
             "1 FTE, 1 year plus 1 possible. EUR 3,706 to 5,760 a month. Apply by 5 January 2027."),
    paras=["The People@Work Research Group at Vrije Universiteit Amsterdam is seeking a postdoctoral researcher for the NWA-funded AUGMENT project, a large collaboration between universities, research institutes, policymakers, employers, employee representatives and technology developers. AUGMENT studies how AI and other digital technologies can be implemented in ways that strengthen rather than replace human capabilities at work.",
           "The postdoc leads the scientific activities of work package 2.1, 'Guiding Technology Augmentation', which investigates how leaders and employees jointly shape the implementation and use of AI. The work combines longitudinal field studies, experience sampling and close collaboration with organisations. Duties include publishing in international journals, developing practical tools and guidelines, taking part in consortium meetings, and a limited amount of teaching (about 0.10 to 0.15 FTE).",
           "The position is 1 FTE. The contract is initially for 1 year and may be extended for one more year based on satisfactory performance. The preferred starting date is May 2027."],
    org_info=VU_INFO + "This post is in the School of Business and Economics.",
    req=["A PhD in Organizational Behavior, Human Resource Management, Work and Organizational Psychology, Organizational Studies or a related social science, completed before the start of the postdoc.",
         "A strong interest in leadership, employee proactivity, workplace learning, technology implementation, organisational change and/or the future of work.",
         "Demonstrated expertise in designing and running quantitative research, such as longitudinal field studies, multi-wave surveys, experience sampling, diary studies or field experiments.",
         "Advanced quantitative and statistical analysis skills, and strong project management skills.",
         "A proven publication track record, including publications or advanced-stage manuscripts in well-regarded journals."],
    docs=["A cover letter describing your motivation and how your expertise aligns with the position.", "A CV with the list of current publications, papers in review and working papers.",
          "A research statement outlining your research interest and how your expertise contributes to the study of leadership, employee agency, workplace learning, technology implementation and/or the future of work.",
          "Up to two publications or manuscripts in progress.", "One academic letter of recommendation and the contact information of one additional academic reference.",
          "Submitting a diploma and a knowledge security check are part of the application procedure."],
    how=["Read the advert on the VU Amsterdam careers site.", "Apply through the application button by 5 January 2027 and upload the documents listed above. Applications received by email are not considered.",
         "The advert describes a CV screening and then a first hybrid interview.", VU_CHECK],
    dates="- Application deadline: 5 January 2027\n- Preferred start date: May 2027\n- Contract: 1 year, with a possible extension of 1 year",
    lang="The advert and application are in English. A specific English requirement is not stated separately.", deadline="2027-01-05",
    deadline_note="The vacancy page shows 5 January 2027 as the closing date.",
    notes=("Duties, profile, salary, contract, start date, documents and closing date read on the official VU Amsterdam vacancy page on 13 Dec 2026. "
           "The advert does not mention visa sponsorship. The contact person named on the advert is an academic; no contact details are repeated here."),
    meta_title="Postdoc, Leadership, AI and the Future of Work | VU",
    meta_desc="VU Amsterdam postdoc on how leaders and employees shape AI at work (AUGMENT), EUR 3,706 to 5,760 a month. Deadline: 5 January 2027.",
    tips=["The deadline is 5 January 2027, so prepare the research statement and referee details early.", "A completed PhD before the start is required.", "A letter of recommendation is requested with the application."],
    deadline_text="5 January 2027.", degree_q="Is a PhD required?", degree_a="Yes, in organisational behaviour, HRM, work and organisational psychology, organisational studies or a related social science, completed before the start.",
    contract_a="One year at 1 FTE, with a possible extension of one more year based on satisfactory performance."))

# =================================================================== RADBOUD
RU = "https://www.ru.nl/en/working-at/job-opportunities/"
RU_INFO = "Radboud University is a public research university in Nijmegen, the Netherlands. "
RU_STEPS = "The advert says you can apply only through the button on the vacancy page, and asks you to follow the documents listed there."

items.append(acad_job(
    slug="radboud-university-postdoc-mathematical-relativity-vidi-spacetimes",
    url=RU + "postdoc-position-mathematical-relativity",
    title="Postdoc Position: Mathematical Relativity, Radboud University",
    org="Radboud University, Faculty of Science (Department of Mathematics)", city="Nijmegen",
    cat="postdoc", qual="phd", exp="early", emp=["full_time", "part_time"],
    salary="EUR 3,706 to EUR 5,760 gross per month (salary scale 10, based on a 38-hour week; the post is open for 0.8 to 1.0 FTE)",
    summary=("Radboud University's Department of Mathematics is hiring a postdoc in mathematical relativity for the Vidi project 'Spacetimes near the Boundary of Existence'. "
             "Two years, EUR 3,706 to 5,760 a month. Apply by 10 January 2027."),
    paras=["The Department of Mathematics at Radboud University is looking for a postdoctoral researcher in mathematics with expertise in mathematical relativity, broadly interpreted to include Lorentzian geometry, geometric analysis and partial differential equations related to general relativity. You work under the supervision of Dr Annegret Burtscher on non-smooth spacetime geometries and spacetimes with singular boundaries. The position is part of the Vidi project 'Spacetimes near the Boundary of Existence', funded by the Dutch Research Council.",
           "You are encouraged to attend conferences, workshops and seminars and to publish in peer-reviewed journals. The advert says there are no teaching obligations, although a light teaching load or supervision tasks can be arranged if you wish. You join the Mathematical Relativity group in the Mathematical Physics section of the department.",
           "The temporary contract is for two years on full-time employment, with a minimum appointment of 0.8 FTE; part-time contracts are extended proportionally. The first interviews take place in the week of 25 January, and any second interview in February. The preferred start date is 1 September 2027, with some flexibility."],
    org_info=RU_INFO + "This post is in the Faculty of Science.",
    req=["A PhD in Mathematics, or the expectation of obtaining one before the starting date.", "Demonstrable interest and experience in mathematical relativity, with a focus on geometric analysis, Lorentzian geometry and/or partial differential equations related to general relativity.",
         "An excellent academic publication record for your career stage.", "The ability to work independently and in an international, multidisciplinary team.", "Excellent writing and communication skills in English."],
    docs=["Your CV, including a list of publications.", "A cover letter addressed to Dr Annegret Burtscher.", "The names and email addresses of three referees who can be contacted for a reference letter.", "A research statement."],
    how=["Read the advert on the Radboud University jobs site.", "Apply through the button on the page by 10 January 2027 with the documents listed above. " + RU_STEPS,
         "First interviews take place in the week of 25 January, and any second interview in February.", "Radboud asks that recruitment agencies do not contact them about this vacancy."],
    dates="- Application deadline: 10 January 2027\n- First interviews: week of 25 January 2027; second interview in February\n- Preferred start date: 1 September 2027 (some flexibility)\n- Contract: temporary, two years full-time",
    lang="Excellent writing and communication skills in English are required.", deadline="2027-01-10",
    deadline_note="The vacancy page gives 10 January 2027 as the application deadline.",
    notes=("Duties, profile, salary, contract, start date, documents and deadline read on the official Radboud University vacancy page on 13 Dec 2026. "
           "The advert does not mention visa sponsorship. The supervisor's email address printed on the advert is not repeated here."),
    meta_title="Postdoc in Mathematical Relativity | Radboud University",
    meta_desc="Radboud University postdoc in mathematical relativity (Vidi project), EUR 3,706 to 5,760 a month. Deadline: 10 January 2027.",
    tips=["Address your cover letter to Dr Annegret Burtscher, as the advert asks.", "Include a research statement and three referees.", "The advert states there are no teaching obligations."],
    deadline_text="10 January 2027.", degree_q="Is a PhD required?", degree_a="Yes, a PhD in Mathematics, or the expectation of obtaining one before the starting date.",
    contract_a="A temporary contract of two years on a full-time basis, with a minimum appointment of 0.8 FTE. Part-time contracts are extended proportionally."))

items.append(acad_job(
    slug="radboud-university-lecturer-clinical-neurotechnology-european-masters",
    url=RU + "lecturer-in-clinical-neurotechnology",
    title="Lecturer in Clinical Neurotechnology (European Master's in Neurotechnology), Radboud University",
    org="Radboud University, Donders Centre for Neuroscience (Faculty of Science)", city="Nijmegen",
    cat="faculty", qual="masters", exp="early", emp=["full_time", "part_time"],
    salary="EUR 4,925 to EUR 6,682 gross per month (based on a 38-hour week; the post is open for 0.5 to 1.0 FTE)",
    summary=("Radboud University is hiring a lecturer with a medical background to teach and coordinate clinical courses in the new European Master's in Neurotechnology. "
             "4-year contract, EUR 4,925 to 6,682 a month. Apply by 2 January 2027."),
    paras=["Radboud University is looking for an enthusiastic lecturer with a medical background to contribute to the new European Master's in Neurotechnology (EMN), an international two-year, 120 ECTS programme jointly organised by seven European universities. The lecturer joins the Donders Centre for Neuroscience and works with colleagues from the Radboud university medical center.",
           "You develop, teach and coordinate clinical courses. In particular you lead the introductory clinical course, which covers neurological disorders, psychiatric and neurodevelopmental disorders, neurotechnological treatment of symptoms, and clinical metrics, digital health tools, telehealth and user-centred design. You also contribute to parts of the advanced clinical course, and to the organisation, curriculum development and quality assurance of the programme. The advert says the position is focused on education and academic coordination, without research responsibilities.",
           "The temporary contract is for 4 years, at 0.5 to 1.0 FTE. The first interviews take place between 11 and 14 January, and the preferred start date is 1 February 2027."],
    org_info=RU_INFO + "This post is in the Faculty of Science.",
    req=["A Master's degree in Medicine, or a closely related field.", "A solid understanding of the clinical and biological foundations of neurological and/or psychiatric disorders.",
         "An interest in neurotechnology and its applications in clinical diagnosis, treatment and rehabilitation (experience is a plus).", "Enjoyment of teaching students from diverse academic backgrounds.",
         "Excellent communication and organisational skills, and an excellent command of English.", "Willingness to obtain a university teaching qualification.",
         "A PhD in a relevant discipline or a university teaching qualification is a plus. Knowledge of Dutch is desirable but not required."],
    docs=["The documents are listed in the application form on the vacancy page. The page text does not list them by name.", "Address your letter of application to Martin Vinck and Nick Ramsey, as the advert asks."],
    how=["Read the advert on the Radboud University jobs site.", "Apply through the button on the page by 2 January 2027. " + RU_STEPS,
         "First interviews take place between 11 and 14 January.", "Radboud asks that recruitment agencies do not contact them about this vacancy."],
    dates="- Application deadline: 2 January 2027\n- First interviews: 11 to 14 January 2027\n- Preferred start date: 1 February 2027\n- Contract: temporary, 4 years",
    lang="An excellent command of English is required. Knowledge of Dutch is desirable but not required.", deadline="2027-01-02",
    deadline_note="The vacancy page gives 2 January 2027 as the application deadline.",
    notes=("Duties, profile, salary, contract, start date and deadline read on the official Radboud University vacancy page on 13 Dec 2026. "
           "The required documents are only named in the application form, not in the page text. The advert does not mention visa sponsorship."),
    meta_title="Lecturer in Clinical Neurotechnology | Radboud University",
    meta_desc="Radboud University lecturer for the European Master's in Neurotechnology, EUR 4,925 to 6,682 a month. Deadline: 2 January 2027.",
    tips=["The deadline is 2 January 2027, so apply early.", "The role is teaching and coordination, with no research responsibilities.", "A medical background is expected."],
    deadline_text="2 January 2027.", degree_q="What degree do I need?", degree_a="A Master's degree in Medicine or a closely related field. A PhD is a plus.",
    contract_a="A temporary contract of 4 years, at 0.5 to 1.0 FTE."))

items.append(acad_job(
    slug="radboud-university-phd-position-occult-and-spiritual-books-in-the-united-states",
    url=RU + "phd-position-occult-and-spiritual-books-in-the-united-states",
    title="PhD Position: Occult and Spiritual Books in the United States (ERC OCCULT ATLANTIC), Radboud University",
    org="Radboud University, Faculty of Philosophy, Theology and Religious Studies", city="Nijmegen",
    cat="other", qual="masters", exp="fresh", emp=["full_time"],
    salary="EUR 3,204 to EUR 4,051 gross per month for full-time employment (1.0 FTE)",
    summary=("Radboud University offers a 4-year PhD in the ERC project OCCULT ATLANTIC on the circulation of occult and spiritual books in African American communities in the US. "
             "EUR 3,204 to 4,051 a month. Apply by 8 February 2027."),
    paras=["As a PhD candidate on the ERC-funded project OCCULT ATLANTIC at Radboud University, you explore why people consult occult and spiritual books and what role they play in identity and community, with a specific focus on their circulation in African American communities in the United States. The project investigates the circulation, usage and regulation of such books across the Atlantic since 1900, focusing on the books of Chicago-based publisher Lauron William de Laurence (1868-1936).",
           "You write a dissertation on the contemporary circulation, usages and regulation of these books, develop your own research design and thematic focus, and conduct ethnographic fieldwork in the United States. You also co-author publications with the team and co-create a public GIS map. The advert says the position does not include teaching responsibilities and that you receive training in digital methods.",
           "The contract is 1.0 FTE for 1.5 years, after which performance is evaluated; if positive, it is extended by 2.5 years, for a 4-year contract. The first interviews take place on Monday 15 March, any second interview on Tuesday 30 March, and the preferred start date is 1 September 2027."],
    org_info=RU_INFO + "This post is in the Faculty of Philosophy, Theology and Religious Studies.",
    req=["A Master's or Research Master's degree in religious studies or another relevant discipline such as American studies, cultural studies or anthropology.",
         "A research interest in African American religion, alternative spirituality, esotericism, occultism or related fields.", "Some experience of fieldwork and of collecting and analysing qualitative data.",
         "Willingness to conduct several months of in-depth fieldwork in the United States.", "An excellent command of written academic English.", "The ability to work in a team and independently."],
    docs=["Your CV.", "A cover letter addressed to Dr Justine Bakker.", "A research proposal of at most 1,000 words, which must be the result of your own creative thinking and writing. The advert says using generative AI tools to create or substantially develop the proposal is not permitted.",
          "The names and email addresses of two referees."],
    how=["Read the advert on the Radboud University jobs site.", "Apply through the button on the page by 8 February 2027 with the documents listed above. " + RU_STEPS,
         "First interviews take place on Monday 15 March and any second interview on Tuesday 30 March.", "Radboud asks that recruitment agencies do not contact them about this vacancy."],
    dates="- Application deadline: 8 February 2027\n- First interviews: Monday 15 March; second interview: Tuesday 30 March\n- Preferred start date: 1 September 2027\n- Contract: 1.5 years, then 2.5 more years after a positive evaluation",
    lang="An excellent command of written academic English is required.", deadline="2027-02-08",
    deadline_note="The vacancy page gives 8 February 2027 as the application deadline.",
    notes=("Duties, profile, salary, contract, start date, documents and deadline read on the official Radboud University vacancy page on 13 Dec 2026. "
           "The advert does not mention visa sponsorship. The listing notes that the advert requires fieldwork in the United States."),
    meta_title="PhD, Occult and Spiritual Books in the US | Radboud",
    meta_desc="ERC-funded 4-year PhD on occult and spiritual books in African American communities, Radboud University. Deadline: 8 February 2027.",
    tips=["The research proposal must be your own work and generative AI may not be used to create or substantially develop it.", "Fieldwork in the United States is part of the post.", "The advert says the post has no teaching duties."],
    deadline_text="8 February 2027.", degree_q="Do I need a Master's degree?", degree_a="Yes, a Master's or Research Master's in religious studies or a relevant discipline such as American studies, cultural studies or anthropology.",
    contract_a="1.5 years first, then 2.5 more years after a positive evaluation, so 4 years in total."))

# =================================================================== SCHOLARSHIPS
IMP = "https://www.imperial.ac.uk/study/fees-and-funding/scholarships-search/presidents-phd-scholarships-20272028.php"
items.append(base(
    kind="scholarship", slug="imperial-college-london-presidents-phd-scholarships-2027-28",
    title="Imperial College London President's PhD Scholarships (2027-28 Entry)",
    organization="Imperial College London", organization_type="university", country_code="GB", city="London",
    education_levels=["phd"], funding_types=["fully_funded", "merit", "university"],
    language_req="unknown", field_of_study="PhD programmes in 17 listed departments, including Brain Sciences, the Business School, Chemical Engineering, Civil and Environmental Engineering, Life Sciences, Mechanical Engineering and the School of Public Health",
    min_qualification="A first-class undergraduate or integrated master's degree, or a distinction in a standalone master's degree (held or expected), and a new PhD application at Imperial",
    duration="3.5 years of funding",
    funding_coverage="Full tuition fees, an annual stipend of GBP 27,036 (2027-28 rate), and GBP 2,000 per year towards research consumables for the first three years.",
    summary="Imperial College London funds 50 President's PhD Scholarships a year with full tuition, a GBP 27,036 stipend and research costs for 3.5 years. There are no nationality restrictions. The next rounds close on 11 January and 1 March 2027.",
    overview=("The President's PhD Scholarships provide 50 fully funded opportunities each year for outstanding students from around the world to do a PhD at Imperial College London. They support applicants with exceptional academic achievement and strong research potential who are ready to pursue ambitious research projects with Imperial academics.\n\n"
              "The scholarship provides 3.5 years of funding: full tuition fees, an annual stipend of GBP 27,036 at the 2027-28 rate, and GBP 2,000 a year towards research consumables for the first three years. It is open to Home and Overseas fee-paying students, and the page says there are no nationality restrictions. It is for new entrants only.\n\n"
              "There is no separate scholarship form. You apply for a new PhD at Imperial, tick the President's PhD Scholarship option in the funding section and tell your chosen department. Departments review eligible applications and nominate candidates. Applications are considered in three rounds, and the page lists the rounds for 2027-28."),
    organization_info="Imperial College London is a public research university in London, England.",
    eligibility=("- You must be classified as a Home or Overseas fee-paying student. The page says there are no nationality restrictions.\n"
                 "- You must be applying for a new PhD programme at Imperial in one of the listed departments.\n"
                 "- You must have, or expect to achieve, a first-class undergraduate or integrated master's degree, or a distinction in a standalone master's degree.\n"
                 "- The scholarship is for new entrants only; students already studying the course are not eligible.\n"
                 "- Before applying, you should find a supervisor whose research matches your project and who supports your application. An academic can only support one President's PhD Scholarship candidate at a time."),
    required_documents="A complete application for a new PhD programme through Imperial's online postgraduate admissions system, with the President's PhD Scholarship selected in the funding section. The page does not list other documents; the PhD application has its own requirements.",
    application_procedure=("1. Find a supervisor and secure their support. Check the list of unavailable supervisors first.\n"
                           "2. Submit your PhD application through Imperial's online postgraduate admissions system and select the President's PhD Scholarship option in the funding section.\n"
                           "3. Tell your chosen department that you want to be considered for the scholarship.\n"
                           "4. Departments review eligible applications and nominate candidates based on academic achievement and research potential. You may be asked for more information.\n"
                           "5. All nominated candidates are told the outcome after the relevant round."),
    important_dates="- Round 1: apply by 2 November 2026 (already closed); outcome by 31 January 2027\n- Round 2: apply by 11 January 2027, 23:59 UK time; outcome by 15 April 2027\n- Round 3 (final): apply by 1 March 2027, 23:59 UK time; outcome by 31 May 2027",
    language_details="Not specified by the official source on the scholarship page. The English requirements of your PhD programme apply.",
    official_source_url=IMP, application_url=IMP,
    deadline_date="2027-03-01", deadline_note="Round 1 closed on 2 November 2026. Round 2 closes on 11 January 2027 and the final round closes on 1 March 2027, both at 23:59 UK time.",
    verification_notes="Award value, number of awards, eligibility, application steps, departments and the three round dates read on the official Imperial College London scholarship page for 2027-28 on 13 Dec 2026. Some departments may set earlier internal nomination dates; the page does not list them, so check with your department.",
    recurring=1, next_cycle_note="The page applies to 2027-28 entry. Imperial publishes a new page for each academic year.",
    meta_title="Imperial President's PhD Scholarships 2027-28",
    meta_description="Fully funded PhD at Imperial: tuition, GBP 27,036 stipend and research costs, no nationality limit. Deadline: 1 March 2027 (final round).",
    applicant_notes=("- Round 2 closes on 11 January 2027, so contact your department and supervisor now.\n"
                     "- Check that your supervisor has not already put forward another President's PhD Scholarship candidate.\n"
                     "- The funding lasts 3.5 years and you must be a new entrant.\n"
                     "- Some departments may have earlier nomination cutoffs than the round dates."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. The page says there are no nationality restrictions, and the scholarship is open to Home and Overseas fee-paying students who meet the academic requirements.\n"
         "Q: How much does it cover?\nA: Full tuition fees, an annual stipend of GBP 27,036 (2027-28 rate), and GBP 2,000 a year towards research consumables for the first three years, over 3.5 years.\n"
         "Q: What are the deadlines?\nA: Round 2 closes on 11 January 2027 and the final round on 1 March 2027, both at 23:59 UK time. Round 1 closed on 2 November 2026.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. The English requirements of your PhD programme apply.\n"
         "Q: How do I apply?\nA: Apply for a new PhD at Imperial and select the President's PhD Scholarship option in the funding section. There is no separate form.\n"
         "Q: How many scholarships are there?\nA: The page says 50 each year.")))

SU = "https://www.su.se/english/education/how-to-apply/costs-fees-and-scholarships/scholarships"
items.append(base(
    kind="scholarship", slug="stockholm-university-scholarship-scheme-master-autumn-2027",
    title="Stockholm University Scholarship Scheme (Master's, Autumn 2027)",
    organization="Stockholm University", organization_type="university", country_code="SE", city="Stockholm",
    education_levels=["masters", "ms"], funding_types=["tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="International master's programmes at Stockholm University (first admission round)",
    min_qualification="Admission to a master's programme at Stockholm University in the first (international) admission round",
    duration="Not specified by the official source",
    funding_coverage="The whole tuition fee for the master's programme. The page says you need to cover your living costs yourself.",
    summary="Stockholm University's Scholarship Scheme covers the whole tuition fee for especially qualified non-EU/EEA master's students admitted in the first admission round. The application deadline for autumn 2027 programmes is 15 January 2027.",
    overview=("The Scholarship Scheme at Stockholm University is aimed at especially qualified students and covers the whole tuition fee for a master's programme at the university. Students must cover their living costs themselves.\n\n"
              "You are eligible if you are a citizen of a country outside the EU, the EEA and Switzerland and are required to pay tuition fees, and you are admitted to a master's programme at Stockholm University in the first (international) admission round. Selection is based on academic merit, and priority goes to students who ranked Stockholm University as their first choice on universityadmissions.se.\n\n"
              "You do not apply for the scholarship at the start. When the notification of selection results is published, eligible students are sent an electronic application form by email, and recipients are told the result by the end of April. For autumn 2027, the first admission round closes on 15 January 2027."),
    organization_info="Stockholm University is a public university in Stockholm, Sweden.",
    eligibility=("- You must be a citizen of a country outside the EU/EEA/Switzerland and be required to pay tuition fees.\n"
                 "- You must be admitted to a master's programme at Stockholm University in the first (international) admission round.\n"
                 "- Selection is based on academic merit, and priority is given to students who ranked Stockholm University first on universityadmissions.se.\n"
                 "- The page does not state the number of scholarships or a minimum grade."),
    required_documents="Not specified by the official source. Eligible students receive an electronic application form by email after the notification of selection results. The programme application has its own document list.",
    application_procedure=("1. Apply to a master's programme at Stockholm University on universityadmissions.se in the first admission round (opens 16 October 2026, closes 15 January 2027 at midnight CET) and pay the application fee by 1 February 2027.\n"
                           "2. Rank Stockholm University first if you want priority.\n"
                           "3. When the notification of selection results is published (1 April 2027 for master's), eligible students receive the scholarship application form by email.\n"
                           "4. Scholarship recipients and other applicants are told the result by the end of April."),
    important_dates="- First admission round opens: 16 October 2026\n- Application deadline: 15 January 2027 (midnight CET)\n- Application fee deadline: 1 February 2027\n- Notification of selection results (master's): 1 April 2027\n- Scholarship result: by the end of April",
    language_details="Not specified by the official source on the scholarship page. English requirements of the master's programme apply.",
    official_source_url=SU, application_url=SU,
    deadline_date="2027-01-15", deadline_note="The scholarship has no separate deadline on the page. You must be admitted in the first admission round, which closes at midnight CET on 15 January 2027 according to Stockholm University's important dates page.",
    verification_notes="Eligibility, coverage and the process read on the official Stockholm University scholarships page, and the autumn 2027 first-round dates read on the university's Important dates page and on universityadmissions.se, on 13 Dec 2026. The scholarships page does not name the year or the number of awards, so the year is taken from the first admission round for autumn 2027.",
    recurring=1, next_cycle_note="The scholarship page is not tied to one year. Check the dates for later intakes.",
    meta_title="Stockholm University Scholarship Scheme 2027 (Master's)",
    meta_description="Full tuition fee scholarship for non-EU/EEA master's students at Stockholm University. Admission deadline: 15 January 2027.",
    applicant_notes=("- You cannot apply for the scholarship before you are admitted; you must first apply in the first admission round by 15 January 2027.\n"
                     "- Rank Stockholm University first, because the page gives priority to first-choice applicants.\n"
                     "- It covers tuition only, so you need money for living costs for your residence permit.\n"
                     "- The number of scholarships is not stated on the page."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a citizen of a country outside the EU/EEA/Switzerland, must pay tuition fees and are admitted in the first admission round. The page does not name countries.\n"
         "Q: How much does it cover?\nA: The whole tuition fee for the master's programme. It does not cover living costs.\n"
         "Q: What is the deadline?\nA: There is no separate scholarship deadline. You must apply to your programme in the first admission round, which closes on 15 January 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. The English requirements of your master's programme apply.\n"
         "Q: How do I apply for the scholarship?\nA: After the selection results are published, eligible students are emailed an application form.\n"
         "Q: When are the results announced?\nA: Scholarship recipients and other applicants are informed by the end of April.")))

BATH = "https://www.bath.ac.uk/campaigns/bath-global-excellence-scholarship/"
items.append(base(
    kind="scholarship", slug="university-of-bath-global-excellence-scholarship-masters-september-2027",
    title="Bath Global Excellence Scholarship (Taught Master's, September 2027)",
    organization="University of Bath", organization_type="university", country_code="GB", city="Bath",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="Full-time taught master's courses in the Faculties of Engineering & Design, Humanities & Social Sciences and Science (School of Management has separate scholarships)",
    min_qualification="An offer from the University of Bath for an eligible full-time taught master's course starting in September 2027, and international fee status",
    duration="One year (taught master's)",
    funding_coverage="GBP 10,000, used only as a fee waiver towards tuition fees.",
    summary="The University of Bath offers up to 250 Global Excellence Scholarships of GBP 10,000 as a tuition fee waiver for international students joining a full-time taught master's in September 2027. The first deadline is 4 February 2027.",
    overview=("The University of Bath offers up to 250 Bath Global Excellence Scholarships worth GBP 10,000 to high-achieving students joining a full-time taught master's course in September 2027. The scholarship is awarded for academic excellence and potential, and it rewards strong academic credentials and a demonstrable background of achievement. It can only be used as a fee waiver towards tuition fees.\n\n"
              "It is open to international applicants only, and the course must be in the Faculty of Engineering & Design, the Faculty of Humanities & Social Sciences or the Faculty of Science. Offer-holders for School of Management master's courses should read the separate School of Management scholarship information.\n\n"
              "To apply you must first hold an offer for an eligible course, then complete the scholarship application form in Application Tracker, which asks three questions. There are three deadlines in 2027, and the page invites you to register your interest so the university can contact you when applications open."),
    organization_info="The University of Bath is a public university in Bath, England.",
    eligibility=("- You must be an international applicant; the page says the scholarship is open to international applicants only.\n"
                 "- You must hold an offer from the University of Bath for a full-time taught master's course starting in September 2027.\n"
                 "- The course must be in the Faculty of Engineering & Design, the Faculty of Humanities & Social Sciences or the Faculty of Science.\n"
                 "- The award is based on academic excellence and potential, with a demonstrable background of achievement and success."),
    required_documents="The University of Bath scholarship application form, completed in Application Tracker, with answers to three questions. The page does not list other documents.",
    application_procedure=("1. Apply for an eligible full-time taught master's course starting in September 2027 and hold an offer.\n"
                           "2. Register your interest on the scholarship page so the university can tell you when applications open.\n"
                           "3. Complete the scholarship application form in Application Tracker, answering three questions.\n"
                           "4. Apply by a deadline: 4 February 2027 (decision by 27 February), 8 April 2027 (decision by 8 May) or 11 June 2027 (decision by 9 July)."),
    important_dates="- Deadline 1: 4 February 2027; decision by 27 February 2027\n- Deadline 2: 8 April 2027; decision by 8 May 2027\n- Deadline 3: 11 June 2027; decision by 9 July 2027",
    language_details="Not specified by the official source on the scholarship pages. The English requirements of your course apply.",
    official_source_url=BATH, application_url=BATH,
    deadline_date="2027-02-04", deadline_note="There are three deadlines: 4 February 2027, 8 April 2027 and 11 June 2027. The first is shown here.",
    verification_notes="Value, number of awards, eligibility, course scope and the three deadlines read on the official University of Bath scholarship pages (the campaign page and the how-to-apply guide) on 13 Dec 2026. The pages say to register your interest and that the university will contact you when applications open; they do not give the date the form opens.",
    recurring=1, next_cycle_note="The pages apply to September 2027 entry only.",
    meta_title="Bath Global Excellence Scholarship 2027 (Master's)",
    meta_description="GBP 10,000 tuition fee waiver for international master's offer-holders at the University of Bath. First deadline: 4 February 2027.",
    applicant_notes=("- You need an offer for an eligible course before you can apply for the scholarship.\n"
                     "- Register your interest, because the page does not state when the form opens.\n"
                     "- School of Management courses are excluded from this scholarship and have their own awards.\n"
                     "- It is a fee waiver only; it is not paid as cash."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are an international applicant who holds an offer for an eligible course. The page does not name countries.\n"
         "Q: How much is it?\nA: GBP 10,000 as a fee waiver towards tuition fees. Up to 250 awards are available.\n"
         "Q: What are the deadlines?\nA: 4 February 2027, 8 April 2027 and 11 June 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship pages. The English requirements of your course apply.\n"
         "Q: Do I need an offer first?\nA: Yes. You must hold an offer for an eligible full-time taught master's starting in September 2027.\n"
         "Q: Which courses are eligible?\nA: Full-time taught master's courses in the Faculty of Engineering & Design, the Faculty of Humanities & Social Sciences and the Faculty of Science.")))

# =================================================================== UNICEF INTERNSHIP
UNI = "https://www.unicef.org/careers/internships"
items.append(base(
    kind="job", slug="unicef-internship-programme-headquarters-regional-and-country-offices",
    title="UNICEF Internship Programme (Headquarters, Regional and Country Offices)",
    organization="UNICEF (United Nations Children's Fund)", organization_type="other", country_code="US", city="New York (headquarters); positions at offices worldwide",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="", salary_verified=0,
    summary="UNICEF's Internship Programme places students and recent graduates in six to twenty-six week internships, full-time or part-time, with a monthly stipend. Vacancies are posted all year on the UNICEF jobs site.",
    overview=("The UNICEF Internship Programme offers students and recent graduates from diverse academic backgrounds the chance to gain hands-on experience in the humanitarian sector through global internship opportunities. Interns work on projects that can include research, database management and communications, depending on the office.\n\n"
              "An internship normally lasts between six and twenty-six weeks and can be full-time or part-time; some can be done remotely. UNICEF provides a monthly stipend as a contribution towards living expenses, paid by UNICEF or a partner institution, and a one-time lump sum towards travel and visa costs may be granted when funding is available. If necessary, UNICEF provides supporting documents for visa applications. The amount of the stipend is not specified by the official source.\n\n"
              "Internship opportunities are offered throughout the year. You apply to a specific vacancy on the UNICEF jobs site, after reviewing its requirements; the closing date is shown on each vacancy."),
    organization_info="UNICEF is the United Nations agency that works for children's rights, with its headquarters in New York and offices worldwide.",
    eligibility=("- You must be at least 18 years old.\n"
                 "- You must be enrolled in an undergraduate, graduate or PhD programme, or have graduated within the past two years.\n"
                 "- You must be proficient in at least one of UNICEF's working languages: English, French or Spanish. Fluency in the working language of the office may also be required.\n"
                 "- You must have no immediate relatives (mother, father, sister, brother) working with UNICEF, or any other relatives in your reporting line of authority.\n"
                 "- You should have strong academic performance and motivation. Relevant professional experience is given additional consideration.\n"
                 "- The page does not restrict the programme by nationality."),
    required_documents="Not specified by the official source on the programme page. Each internship vacancy lists what to submit through the application system.",
    application_procedure=("1. Open the internship vacancies on the UNICEF jobs site.\n"
                           "2. Review the requirements of a vacancy and tailor your profile to it.\n"
                           "3. Press Apply Now and follow the application instructions.\n"
                           "4. Only shortlisted candidates are contacted. Do not contact UNICEF to arrange an interview; if UNICEF wants to interview you, it contacts you."),
    important_dates="- Duration: normally six to twenty-six weeks, full-time or part-time\n- Vacancies are advertised throughout the year; each vacancy shows its own deadline",
    language_details="Proficiency in at least one of UNICEF's working languages (English, French or Spanish). The working language of the office may also be required.",
    official_source_url=UNI, application_url=UNI,
    rolling=1, deadline_note="The programme page has no single closing date. Each internship vacancy on the UNICEF jobs site shows its own deadline.",
    verification_notes="Duration, support, requirements and how to apply read on the official UNICEF Internship Programme page and its FAQ on 13 Dec 2026. The stipend amount, the list of documents and individual vacancy deadlines are not given on those pages.",
    international_eligible="yes",
    meta_title="UNICEF Internship Programme | Offices Worldwide",
    meta_description="UNICEF internships of six to twenty-six weeks for students and recent graduates, with a monthly stipend. See open vacancies on the UNICEF jobs site.",
    applicant_notes=("- The stipend amount is not stated on the programme page, so check each vacancy.\n"
                     "- Apply only through the UNICEF jobs site; do not email UNICEF to arrange an interview.\n"
                     "- You must be enrolled or have graduated within the past two years.\n"
                     "- The page says there should be no expectation of employment at the end of an internship."),
    faq=("Q: Can Pakistani applicants apply?\nA: The programme page does not restrict applications by nationality. You must meet the enrolment or graduation, age and language requirements.\n"
         "Q: Is it paid?\nA: Interns receive a monthly stipend as a contribution towards living expenses, paid by UNICEF or a partner institution. The amount is not specified by the official source.\n"
         "Q: What is the deadline?\nA: There is no single date. Each internship vacancy on the UNICEF jobs site shows its own deadline.\n"
         "Q: How long is an internship?\nA: Normally between six and twenty-six weeks, full-time or part-time.\n"
         "Q: How do I apply?\nA: Choose a vacancy on the UNICEF jobs site, press Apply Now and follow the instructions.\n"
         "Q: Does UNICEF help with visas?\nA: The page says that, if necessary, UNICEF provides supporting documents for visa applications.")))

out = pathlib.Path(__file__).with_name("batch07.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
