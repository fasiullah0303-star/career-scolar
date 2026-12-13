#!/usr/bin/env python3
"""Batch 11: fifteen Inria (France) doctoral and postdoctoral vacancies.
Every fact below was read on the official jobs.inria.fr vacancy page named in official_source_url on 13 Dec 2026.
Run: python3 build_batch11.py -> writes batch11.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, VISA

items = []
BASE_URL = "https://jobs.inria.fr/public/classic/en/offres/2026-"

ABOUT = ("Inria is the French national institute for research in digital science and technology. "
         "On its vacancy pages it describes its role as supporting the French government in national research and innovation strategies in the digital field. ")
CENTRES = {
    "cote": "The vacancy page places the team at the Centre Inria d'Université Côte d'Azur, which it describes as active in artificial intelligence, data science, IT system security, robotics, network engineering, digital biology, computational neuroscience and health data.",
    "saclay": "The vacancy page places the team at the Inria Saclay-Île-de-France Research Centre, created in 2008 with Paris-Saclay University and the Institut Polytechnique de Paris. It lists 40 project teams, over 600 staff and 44 nationalities.",
    "grenoble": "The vacancy page places the team at the Centre Inria de l'Université Grenoble Alpes, with almost 450 people in 26 research teams across three Grenoble campuses, working closely with Université Grenoble Alpes, CNRS, CEA and INRAE.",
    "rennes": "The vacancy page places the team at the Inria Centre at Rennes University, which it describes as having more than thirty research teams within a rich research and innovation ecosystem.",
}
ZRR = ("The page says the position is likely to be in a restricted area (ZRR) under French decree 2011-1425 on protecting national scientific and technical potential: entry is authorised by the unit director after a favourable ministerial decision, "
       "and an unfavourable decision would cancel the appointment.")
RESTRICTED = "The page adds that Inria is a restricted-access establishment, so the final acceptance of each candidate depends on its security and defence procedure."
DOCS_NOTE = "The vacancy page does not list the required documents. The online application form on the Inria website shows what must be uploaded. Not specified by the official source."
DIVERSITY = "The page states that, as part of Inria's diversity policy, all Inria positions are accessible to people with disabilities."


def inria(*, ref, slug, title, org_team, centre, city, phd, summary, paras, req, deadline, deadline_dt, start, duration, salary, lang,
          meta_title, meta_desc, tips, degree_a, extra_faq=(), exp=None, salary_known=True, restricted=False, qual=None, extra_note=""):
    url = BASE_URL + ref
    reqs = list(req) + [ZRR] + ([RESTRICTED] if restricted else [])
    org = f"Inria, {org_team}"
    return acad_job(
        slug=slug, url=url, title=title, org=org, city=city,
        cat=("other" if phd else "postdoc"), qual=(qual or ("masters" if phd else "phd")), exp=(exp or ("fresh" if phd else "early")), emp=["full_time"],
        salary=salary, salary_known=salary_known, summary=summary, paras=paras,
        org_info=ABOUT + CENTRES[centre], req=reqs, docs=[DOCS_NOTE],
        how=["Open the official Inria vacancy page and select Apply for this position.",
             "Submit your application online on the Inria website. The page warns that applications collected through other channels may not be processed, and that you must enter your e-mail address to save your application.",
             f"Apply by {deadline_dt}."],
        dates=f"- Application deadline: {deadline_dt}\n- Start date: {start}\n- Contract length: {duration}",
        lang=lang, deadline=deadline,
        deadline_note=f"The Inria vacancy page gives {deadline_dt} as the deadline to apply.",
        notes=("Title, team, duties, requirements, salary, contract length, start date and deadline read on the official Inria vacancy page on 13 Dec 2026. "
               + extra_note + "The page names a recruiter or supervisor; no personal contact details are repeated here."),
        meta_title=meta_title, meta_desc=meta_desc, tips=tips + [DIVERSITY],
        deadline_text=f"{deadline_dt}, as shown on the official Inria vacancy page.",
        degree_q=("What degree do I need?" if phd else "Do I need a PhD?"), degree_a=degree_a,
        contract_a=f"{duration}, starting {start}.",
        extra_faq=[("Does the security procedure affect international applicants?",
                    "The page says the position is likely to be in a restricted area (ZRR), that entry requires a favourable ministerial decision and that an unfavourable decision would cancel the appointment. "
                    "It does not explain how this applies to particular nationalities, so confirm the position with the recruiting team before you plan a move.")] + list(extra_faq),
        country="FR", org_type="other",
        apply_a="Use the Apply for this position button on the official Inria vacancy page and submit online on the Inria website.")


PHD_DEG = ("A master's or engineering degree (or equivalent) is the level of qualification Inria lists for this doctoral position.")
STARS_REQ = ["A master's or engineering degree, or equivalent, in computer science or a closely related discipline by the start date.",
             "Grounding in computer vision basics and solid mathematical and programming skills.",
             "Theoretical knowledge of computer vision, OpenCV, mathematics and deep learning (PyTorch, TensorFlow), with a technical background in C++ and Python programming and Linux.",
             "A commitment to scientific research and substantial publications."]

# ------------------------------------------------------------------ STARS PhDs (Sophia Antipolis)
items.append(inria(
    ref="10787", slug="inria-phd-action-detection-autism-diagnosis-stars-sophia-antipolis-2027",
    title="PhD Position in Action Detection for Improving Autism Diagnosis, Inria STARS (Sophia Antipolis)",
    org_team="STARS team (Centre Inria d'Université Côte d'Azur)", centre="cote", city="Sophia Antipolis", phd=True,
    summary="A three-year funded PhD at Inria's STARS team in Sophia Antipolis on video-based action detection to help autism diagnosis, within the ANR AIMANT project. Start 1 May 2027. Apply by 4 January 2027.",
    paras=["The STARS research team combines advanced theory with practice in computer vision systems, deep learning and video understanding. This doctoral project asks how video analysis can help clinicians decode non-verbal behaviour, which the page says can reveal emotional state, pain level or anxiety but is hard to interpret in a clinical setting because it relies on a high degree of inference.",
           "The research is part of the ANR AIMANT project and is linked to the CHU-Lenval hospital in Nice and the CoBTek laboratory. The page says the project brings together multimodal skills in artificial intelligence, body movement analysis and linguistics.",
           "The planned work runs over three years: establishing benchmarking datasets and evaluating existing models in year one, proposing a new self-supervised or vision-language model in year two, and optimising the algorithm for real-world scenarios and writing the thesis in year three. The contract starts on 1 May 2027 and pays EUR 2,300 gross per month."],
    req=STARS_REQ, restricted=True, deadline="2027-01-04", deadline_dt="4 January 2027", start="1 May 2027", duration="Three years",
    salary="EUR 2,300 gross per month", lang="Not specified by the official source.",
    meta_title="PhD in Action Detection for Autism Diagnosis | Inria",
    meta_desc="Funded three-year PhD at Inria STARS, Sophia Antipolis, on video action detection for autism diagnosis. Deadline: 4 January 2027.",
    tips=["The deadline is 4 January 2027, so prepare the degree certificate and CV before the holiday period.", "The listed skills centre on computer vision, deep learning in PyTorch or TensorFlow, and C++ or Python."],
    degree_a=PHD_DEG + " The page asks for a master's or engineering degree in computer science or a closely related discipline by the start date."))

items.append(inria(
    ref="10788", slug="inria-phd-semantic-communications-people-re-identification-stars-2027",
    title="PhD Position in Semantic Communications for People Re-Identification, Inria STARS (Sophia Antipolis)",
    org_team="STARS team, ANR COMSEMA project (Centre Inria d'Université Côte d'Azur)", centre="cote", city="Sophia Antipolis", phd=True,
    summary="A three-year funded PhD at Inria's STARS team on long-term multi-object tracking and people re-identification with semantic communications, within the ANR COMSEMA project. Start 1 March 2027. Apply by 4 January 2027.",
    paras=["This doctoral contract is part of the ANR COMSEMA project on semantic communications for people re-identification based on multiple camera flow analysis. It targets long-term multi-object tracking and people re-identification, which the page calls essential tasks for video surveillance.",
           "COMSEMA proposes to redesign how information is processed and transmitted by using a semantic-based approach, including the effect of wireless errors on semantic accuracy. One idea described on the page is to compute a descriptor of a person on one camera, follow how it evolves over time and raise an alert if the evolution becomes atypical compared with a previously calculated distribution.",
           "The STARS team works on cognitive vision systems and is looking for a PhD student with a strong background in computer vision, deep learning and video understanding. The contract lasts three years from 1 March 2027 at EUR 2,300 gross per month, and the application deadline is 4 January 2027."],
    req=STARS_REQ, restricted=True, deadline="2027-01-04", deadline_dt="4 January 2027", start="1 March 2027", duration="Three years",
    salary="EUR 2,300 gross per month", lang="Not specified by the official source.",
    meta_title="PhD in Semantic Communications and Re-ID | Inria",
    meta_desc="Funded PhD at Inria STARS on semantic communications for people re-identification across cameras (ANR COMSEMA). Deadline: 4 January 2027.",
    tips=["The topic combines computer vision with communication systems, so mention any wireless or video-streaming experience.", "Applications must be made on the Inria website, not by e-mail."],
    degree_a=PHD_DEG + " The page asks for a master's or engineering degree in computer science or a closely related discipline by the start date."))

items.append(inria(
    ref="10791", slug="inria-phd-foundation-models-plant-insect-interactions-stars-2027",
    title="PhD Position in Foundation Models for Plant-Insect Interactions from Video, Inria STARS (Sophia Antipolis)",
    org_team="STARS team, IPIDEO project (Centre Inria d'Université Côte d'Azur)", centre="cote", city="Sophia Antipolis", phd=True,
    summary="A three-year funded PhD at Inria's STARS team using video foundation models to study how insect behaviour shapes plant function in agroecology (IPIDEO project). Start 1 March 2027. Apply by 4 January 2027.",
    paras=["This doctoral position belongs to the IPIDEO project, which studies plant-insect interactions and the factors that influence behaviour using digital tools and video tracking. The page describes a central agroecology challenge: understanding how the behaviour of insects, including pollinators, pests and beneficial insects, influences how plants and ecosystems function.",
           "The work will build foundation models for understanding these interactions from video-monitoring data, within the STARS team's focus on computer vision systems, deep learning and video understanding. The plan is a three-year path: benchmark datasets and evaluation of existing models, then a new self-supervised or vision-language model, then optimisation for real-world conditions and the written thesis.",
           "The contract starts on 1 March 2027, lasts three years and pays EUR 2,300 gross per month. Applications close on 4 January 2027."],
    req=STARS_REQ, restricted=True, deadline="2027-01-04", deadline_dt="4 January 2027", start="1 March 2027", duration="Three years",
    salary="EUR 2,300 gross per month", lang="Not specified by the official source.",
    meta_title="PhD in Video Foundation Models, Insects | Inria",
    meta_desc="Funded three-year PhD at Inria STARS using video foundation models for plant-insect interactions (IPIDEO). Deadline: 4 January 2027.",
    tips=["Agroecology knowledge is not listed as a requirement; the listed skills are computer vision, deep learning and programming.", "Check the 4 January 2027 deadline before planning your documents."],
    degree_a=PHD_DEG + " The page asks for a master's or engineering degree in computer science or a closely related discipline by the start date."))

# ------------------------------------------------------------------ PIRAT (Rennes)
items.append(inria(
    ref="10752", slug="inria-phd-synthetic-network-traffic-intrusion-detection-pirat-rennes-2027",
    title="PhD Position in Synthetic Network Traffic Generation for Intrusion Detection Evaluation, Inria PIRAT (Rennes)",
    org_team="PIRAT team (Centre Inria de l'Université de Rennes)", centre="rennes", city="Rennes", phd=True,
    summary="A three-year funded PhD at Inria's PIRAT team on generating synthetic network traffic, with concept drift, to evaluate intrusion detection systems. Funded by Cluster SequoIA. Start 1 April 2027. Apply by 26 January 2027.",
    paras=["Intrusion detection systems (IDSs) are essential for protecting information systems, and developing or comparing them needs datasets that contain normal activity and attack scenarios. The page explains that building and labelling such datasets is difficult, and that existing generation methods only produce traffic for the network they were trained on, so they cannot cover a network with an extra machine or another topology.",
           "This PhD studies how generation models can be transferred from one network to another, with or without example data from the target network. It has two parts: transfer learning for generating network packet payloads, using methods such as large language models or state space models, and building a dataset with concept drift, so that it is non-stationary and includes events that occur in real production networks.",
           "The thesis is funded by the Cluster SequoIA and hosted by the PIRAT team, working at the IRISA laboratory or at CentraleSupélec. It starts on 1 April 2027, lasts three years and pays EUR 2,300 gross per month. The deadline is 26 January 2027."],
    req=["Strong knowledge and skills in networking.", "Some knowledge of machine learning or deep learning.", "A graduate-level degree or equivalent, which is the level of qualification the page lists for this doctoral position."],
    deadline="2027-01-26", deadline_dt="26 January 2027", start="1 April 2027", duration="Three years",
    salary="EUR 2,300 gross per month", lang="Not specified by the official source.",
    meta_title="PhD in Synthetic Traffic for Intrusion Detection | Inria",
    meta_desc="Funded three-year PhD at Inria PIRAT, Rennes, on synthetic network traffic and concept drift for IDS evaluation. Deadline: 26 January 2027.",
    tips=["Strong networking knowledge is the first listed skill; machine-learning knowledge is described as 'some'.", "The page says you will work at IRISA or at CentraleSupélec with the rest of the PIRAT team."],
    degree_a=PHD_DEG))

# ------------------------------------------------------------------ PETSCRAFT (Saclay / Montréal)
items.append(inria(
    ref="10766", slug="inria-phd-ai-agents-privacy-minimum-personal-data-petscraft-saclay-2027",
    title="PhD Position in AI Agents and Privacy: Decisions with a Minimum of Personal Data, Inria PETSCRAFT (Saclay and Montréal)",
    org_team="PETSCRAFT team (Inria Saclay, joint with ÉTS Montréal)", centre="saclay", city="Palaiseau", phd=True,
    summary="A three-year funded PhD, jointly supervised by Inria Saclay and ÉTS Montréal, on LLM-based AI agents that make decisions while disclosing as little personal data as possible. Start 1 March 2027. Apply by 28 February 2027.",
    paras=["How can an AI agent decide that it has enough information to fulfil a request, and how can it justify accessing more personal data when uncertainty remains? This doctoral project designs agents based on large language models that combine tools for data collection, local computation and sharing, and investigates how to choose the precision of the information obtained, stop collecting data, preserve decision quality and explain the implications of an access request.",
           "The research is jointly supervised by Nicolas Anciaux (PETSCRAFT team, Inria Saclay) and Héber Hwang Arcolezi (ÉTS Montréal). The first two years take place primarily in Saclay, followed by a third year in Montréal with Canadian funding, subject to the joint supervision agreement. The planned programme builds a benchmark and formalises data minimisation in year one, develops a planner and runtime access controller in year two, and compares methods and assesses users' understanding of explanations in year three.",
           "The contract starts on 1 March 2027, lasts three years and pays EUR 2,300 gross per month. The application deadline is 28 February 2027."],
    req=["Skills listed on the page: artificial intelligence and machine learning; privacy, data minimisation and inference risks; Python programming and reproducible experimental design; algorithms and statistical analysis; critical literature review and scientific communication.",
         "A graduate-level degree or equivalent, the level of qualification the page lists for this doctoral position.",
         "The third year in Montréal depends on Canadian funding and on the joint supervision agreement, as stated on the page."],
    deadline="2027-02-28", deadline_dt="28 February 2027", start="1 March 2027", duration="Three years (third year primarily in Montréal, subject to the joint supervision agreement)",
    salary="EUR 2,300 gross per month", lang="Not specified by the official source.",
    meta_title="PhD in AI Agents and Privacy, Saclay/Montréal | Inria",
    meta_desc="Funded three-year PhD on privacy-preserving LLM agents, with Inria Saclay and ÉTS Montréal. Start 1 March 2027. Deadline: 28 February 2027.",
    tips=["Read the page's note that year three is spent mainly in Montréal and depends on the joint supervision agreement.", "Mention privacy, machine learning and reproducible Python work in your application."],
    degree_a=PHD_DEG, extra_faq=[("Where will I work?", "Primarily at Inria Saclay for the first two years, then primarily in Montréal for the third year with Canadian funding, subject to the joint supervision agreement.")]))

# ------------------------------------------------------------------ Quantum simulation (Saclay): PhD + postdoc
QUACS_P = ("The page links the Inria team to a quantum research group at lmf.cnrs.fr (https://lmf.cnrs.fr/Research/Quant). The project designs digital quantum simulation algorithms for gauge theories, with a focus on how they can be implemented and how quantum error correction can be deployed in that setting. Funding for related travel expenses is available. ")
items.append(inria(
    ref="10777", slug="inria-phd-digital-quantum-simulation-gauge-theories-saclay-2027",
    title="PhD Position in Digital Quantum Simulation for Gauge Theories and Quantum Error Correction, Inria (Palaiseau)",
    org_team="QUACS team (Inria Saclay)", centre="saclay", city="Palaiseau", phd=True,
    summary="A three-year funded PhD at Inria Saclay on digital quantum simulation algorithms for gauge theories, their implementation and quantum error correction. Start 1 March 2027. Apply by 28 February 2027.",
    paras=[QUACS_P + "The page lists the main activities as bibliography, research, proofs, scientific writing, publications and scientific communication.",
           "The doctoral contract lasts three years from 1 March 2027 and pays EUR 2,300 gross per month. The page classifies the work under numerical schemes and simulations and scientific computing.",
           "The page does not list detailed academic requirements beyond a graduate-level degree or equivalent, so ask the team through the official application process what background it expects. The deadline to apply is 28 February 2027."],
    req=["A graduate-level degree or equivalent, the level of qualification Inria lists for this doctoral position.", "Further academic requirements: Not specified by the official source."],
    deadline="2027-02-28", deadline_dt="28 February 2027", start="1 March 2027", duration="Three years",
    salary="EUR 2,300 gross per month", lang="Not specified by the official source.",
    meta_title="PhD in Quantum Simulation of Gauge Theories | Inria",
    meta_desc="Funded three-year PhD at Inria Saclay on digital quantum simulation for gauge theories and error correction. Deadline: 28 February 2027.",
    tips=["The advert lists few detailed requirements, so use your cover letter to show your quantum-computing and mathematics background.", "Travel expenses related to the research are funded, according to the page."],
    degree_a=PHD_DEG, extra_note="The page lists no detailed profile or skills section. "))

items.append(inria(
    ref="10778", slug="inria-postdoc-digital-quantum-simulation-gauge-theories-saclay-2027",
    title="Postdoctoral Position in Digital Quantum Simulation for Gauge Theories and Error Correction, Inria (Palaiseau)",
    org_team="QUACS team (Inria Saclay), postdoctoral post", centre="saclay", city="Palaiseau", phd=False,
    summary="An 18-month postdoctoral post at Inria Saclay designing digital quantum simulation algorithms for gauge theories and deploying quantum error correction. Start 1 March 2027. Apply by 28 February 2027.",
    paras=[QUACS_P + "The page lists the main activities as bibliography, research, proofs, scientific writing, publications and scientific communication.",
           "The postdoctoral contract lasts one year and six months from 1 March 2027 and pays EUR 2,927 gross per month. The page classifies the work under numerical schemes and simulations and scientific computing.",
           "A PhD or equivalent is the level of qualification listed. The page gives no further profile, so confirm expectations with the team through the official application. The deadline to apply is 28 February 2027."],
    req=["A PhD or equivalent, the level of qualification Inria lists for this post.", "Further academic requirements: Not specified by the official source."],
    deadline="2027-02-28", deadline_dt="28 February 2027", start="1 March 2027", duration="One year and six months",
    salary="EUR 2,927 gross per month", lang="Not specified by the official source.",
    meta_title="Postdoc in Quantum Simulation, Gauge Theories | Inria",
    meta_desc="Eighteen-month postdoc at Inria Saclay on quantum simulation of gauge theories and error correction. Deadline: 28 February 2027.",
    tips=["Only a PhD or equivalent is listed, so state your quantum-information or mathematical-physics background clearly.", "The post pays EUR 2,927 gross per month, according to the page."],
    degree_a="Yes. Inria lists a PhD or equivalent as the level of qualification required.", extra_note="The page lists no detailed profile or skills section. "))

# ------------------------------------------------------------------ AVIZ PhDs (Saclay)
items.append(inria(
    ref="10501", slug="inria-phd-visualization-plausibility-bias-geographic-digital-twin-aviz-2027",
    title="PhD Position in Visualizing Plausibility and Bias of Data for a Geographic Digital Twin, Inria AVIZ (Saclay)",
    org_team="AVIZ team (Inria Saclay)", centre="saclay", city="Gif-sur-Yvette", phd=True,
    summary="A three-year funded PhD at Inria's AVIZ team on visualising the plausibility and bias of crowd-sourced geographic data in a digital twin (EDT project). Start 1 October 2027. Apply by 30 April 2027.",
    paras=["This PhD sits in the visualisation team AVIZ and the Engineering Digital Twins (EDT) project. It asks how to analyse and visualise the plausibility of crowd-sourced or heterogeneous geographic data, and how artificial intelligence can automate the detection of data errors and biases. The page notes that past visualisation work on uncertainty mostly assumed it came from measurement or statistical analysis.",
           "The method is the typical requirements, analysis, design, implementation and evaluation cycle of human-computer interaction and visualisation. Expected results are prototype implementations within the EDT project, study results and scientific publications. The page notes that the topic targets students focused on visualisation and data analysis with an artificial intelligence background, not on AI alone, and that applications are only considered in English.",
           "The contract starts on 1 October 2027, lasts three years and pays EUR 2,300 gross per month. The deadline is 30 April 2027, so there is time to prepare a strong application."],
    req=["A well-motivated student with an interest in interactive data visualisation and analysis, and a background in artificial intelligence.",
         "Applications are only considered if sent in English, as stated on the page.",
         "A graduate-level degree or equivalent, the level of qualification Inria lists for this doctoral position."],
    deadline="2027-04-30", deadline_dt="30 April 2027", start="1 October 2027", duration="Three years",
    salary="EUR 2,300 gross per month", lang="Applications are only considered if sent in English, as stated on the Inria page.",
    meta_title="PhD in Visualizing Data Bias, Digital Twins | Inria",
    meta_desc="Funded three-year PhD at Inria AVIZ on visualising plausibility and bias in geographic digital twin data. Deadline: 30 April 2027.",
    tips=["Submit everything in English; the page says other applications are not considered.", "The start date is October 2027, so check how this fits your degree timeline."],
    degree_a=PHD_DEG))

items.append(inria(
    ref="10743", slug="inria-phd-transitional-visualizations-of-molecules-aviz-moltv-2027",
    title="PhD Position in Transitional Visualizations of Molecules, Inria AVIZ (Saclay)",
    org_team="AVIZ team, MolTV project (Inria Saclay)", centre="saclay", city="Gif-sur-Yvette", phd=True,
    summary="A three-year funded PhD at Inria's AVIZ team on transitions between 1D, 2D and 3D molecular visualisations, funded by the ANR MolTV project. Start 1 September 2027. Apply by 30 April 2027.",
    paras=["The MolTV project addresses the disconnect between 3D and 2D or 1D representations of molecular data used across biomedical and chemical applications. The PhD will establish a language and schema for transitional visualisations and then instantiate them in tools such as iCn3D and UnityMol, focusing on transitions between sequences, diagrams and plots, and 3D structures.",
           "The project is hosted by Inria's AVIZ team and supervised by Dr Tobias Isenberg, in collaboration with the Theoretical Biochemistry unit at the Institut de Biologie Physico-Chimique (CNRS), and co-supervised by Dr Marc Baaden. The funding comes from the ANR project MolTV (ANR-26-CE33-5047). The page says it targets students focused on visualisation and data analysis with a chemistry or biochemistry background.",
           "The contract starts on 1 September 2027, lasts three years and pays EUR 2,300 gross per month. The deadline is 30 April 2027."],
    req=["A well-motivated student with an interest in interactive data visualisation and analysis and in chemistry or biochemistry.",
         "Excellent written and spoken communication in English; applications are only considered if sent in English.",
         "A graduate-level degree or equivalent, the level of qualification Inria lists for this doctoral position."],
    deadline="2027-04-30", deadline_dt="30 April 2027", start="1 September 2027", duration="Three years",
    salary="EUR 2,300 gross per month", lang="Excellent written and spoken English is required, and applications are only considered if sent in English.",
    meta_title="PhD in Transitional Molecular Visualizations | Inria",
    meta_desc="Funded three-year PhD at Inria AVIZ on 1D, 2D and 3D molecular visualisation (ANR MolTV project). Deadline: 30 April 2027.",
    tips=["Both visualisation skills and a chemistry or biochemistry interest are expected.", "The page names the supervisors, so read their published work before you write your application."],
    degree_a=PHD_DEG))

# ------------------------------------------------------------------ Postdocs
items.append(inria(
    ref="10793", slug="inria-postdoc-knowledge-graph-natural-pest-regulation-wimmics-2027",
    title="Postdoctoral Position in a Knowledge Graph for Natural Pest Regulation in Agronomy, Inria WIMMICS (Sophia Antipolis)",
    org_team="WIMMICS team, EcoControl project (Centre Inria d'Université Côte d'Azur)", centre="cote", city="Sophia Antipolis", phd=False,
    summary="A 22-month postdoctoral post at Inria's WIMMICS team building an ontology-based knowledge graph on natural pest regulation for the EcoControl project. Start 1 March 2027. Apply by 4 January 2027.",
    paras=["The WIMMICS team works on AI on the Web, especially knowledge graphs and linked data in the Semantic Web. This postdoctoral post is part of the EcoControl project, funded by the PEPR Agroécologie et Numérique with INRAE partners, which aims to improve understanding of arthropod regulatory services and to identify agroecological levers for natural pest regulation.",
           "The main task is to develop an ontology-based model for information extracted from the literature on plant pests and auxiliaries, and to integrate it with species traits and distribution data from existing knowledge bases as interconnected RDF knowledge graphs. The work also includes building the pipeline that generates the graph, implementing competency questions in SPARQL, enhancing the graphs, applying graph representation learning such as link prediction, and building a visualisation interface. The researcher will also follow the team's tasks in the project and take part in supervising internships.",
           "The contract lasts one year and ten months from 1 March 2027. The page states a deadline of 4 January 2027 and does not state the salary."],
    req=["A PhD, preferably in informatics or computer science.", "Strong experience with Semantic Web standards and technologies; expertise in natural language processing, ontology-based knowledge modelling and question answering; good web development skills.",
         "High motivation for scientific research in an open-science context.", "Excellent English, oral and written, and the ability to work remotely with e-mail, collaborative tools and trackers.",
         "Appreciated: experience in ecology or agronomy and some knowledge of human-computer interaction design and evaluation methods."],
    deadline="2027-01-04", deadline_dt="4 January 2027", start="1 March 2027", duration="One year and ten months",
    salary="Not specified by the official source.", salary_known=False, lang="Excellent English oral and writing skills are required.",
    meta_title="Postdoc: Knowledge Graph for Pest Regulation | Inria",
    meta_desc="Postdoc at Inria WIMMICS building a Semantic Web knowledge graph for natural pest regulation (EcoControl). Deadline: 4 January 2027.",
    tips=["Semantic Web standards and SPARQL experience are central to the role.", "The deadline is 4 January 2027, so prepare your documents now."],
    degree_a="Yes. The page asks for a PhD, preferably in informatics or computer science.", exp="early",
    extra_note="The page does not state the salary. "))

items.append(inria(
    ref="10798", slug="inria-postdoc-neuro-symbolic-explainability-graph-neural-networks-tyrex-2027",
    title="Postdoctoral Position in Neuro-Symbolic Explainability of Graph Neural Networks, Inria TYREX (Montbonnot)",
    org_team="TYREX team, MIAI Chair (Centre Inria de l'Université Grenoble Alpes)", centre="grenoble", city="Montbonnot", phd=False,
    summary="A 12-month renewable postdoctoral post at Inria's TYREX team on model-level explanations of graph neural networks, within a MIAI chair on neuro-symbolic relational learning. Start 1 February 2027. Apply by 6 January 2027.",
    paras=["The post is hosted by the TYREX/SYNAPSE team within the MIAI Chair on neuro-symbolic relational learning (2026 to 2030). The team works at the intersection of artificial intelligence, data management and symbolic reasoning, with a particular focus on relational learning, graph query languages and neuro-symbolic AI.",
           "The research focuses on model-level explanations of graph neural networks: identifying the structural and relational concepts a model has learned, and representing and validating explanations through graph queries and relational patterns. It will examine the faithfulness, stability and generality of explanations. The page invites original and independent ideas and says the researcher will work closely with Pierre Genevès and other team members.",
           "The position is offered for 12 months with the possibility of renewal, starting on 1 February 2027 at EUR 2,927 gross per month. The deadline is 6 January 2027."],
    req=["A PhD or equivalent, the level of qualification Inria lists for this post.", "The duties are to develop explanation methods for graph neural networks, investigate symbolic and relational representations, explore graph query-based and neuro-symbolic approaches, build research prototypes and publish at leading venues.",
         "Further profile requirements: Not specified by the official source."],
    deadline="2027-01-06", deadline_dt="6 January 2027", start="1 February 2027", duration="12 months, with the possibility of renewal",
    salary="EUR 2,927 gross per month", lang="Not specified by the official source.",
    meta_title="Postdoc in Explainable Graph Neural Networks | Inria",
    meta_desc="Postdoc at Inria TYREX on neuro-symbolic explanation of graph neural networks, 12 months, renewable. Deadline: 6 January 2027.",
    tips=["The page lists no detailed skills, so show publications in graph learning, explainability or symbolic reasoning.", "The deadline is 6 January 2027."],
    degree_a="Yes. Inria lists a PhD or equivalent as the level of qualification required.", extra_note="The page lists no separate skills section. "))

items.append(inria(
    ref="10786", slug="inria-postdoc-safe-hybrid-rl-mpc-control-deformable-objects-grenoble-2027",
    title="Postdoctoral Position in Safe Hybrid RL-MPC Control for Deformable Object Manipulation, Inria (Montbonnot)",
    org_team="ASIMOV team (Centre Inria de l'Université Grenoble Alpes)", centre="grenoble", city="Montbonnot", phd=False,
    summary="A 12-month renewable postdoctoral post at Inria Grenoble combining reinforcement learning and predictive control for safe robot manipulation of deformable objects. Start 1 February 2027. Apply by 15 January 2027.",
    paras=["The page says the main obstacle to deploying robots safely outside laboratories is managing uncontrolled environments such as populated areas or deformable objects. The project proposes a hybrid method that combines reinforcement learning (RL) and model predictive control (MPC) to give safety guarantees while adapting online to modelling uncertainty, with attention to computational efficiency and a low-tech approach.",
           "Contributions include a new RL-MPC hierarchy with a dynamic adaptation loop, a unified approach to out-of-distribution detection and online parametric adaptation to reduce the simulation-to-real gap, a benchmark environment and validation protocols for deformable-object tasks, a lightweight open-source code base and publications. The researcher will collaborate with the ASIMOV team and project partners.",
           "The contract is for 12 months and renewable, starting on 1 February 2027, with a gross salary of EUR 2,927 per month. The deadline is 15 January 2027."],
    req=["A PhD in robotics, control systems or computer science, combining theoretical rigour with skills in implementation and experiments on robotic systems.",
         "Valued: reinforcement learning for robotics, model predictive control and numerical optimisation, online parametric estimation and out-of-distribution detection, manipulation or locomotion, and sim-to-real transfer on platforms with limited onboard resources."],
    deadline="2027-01-15", deadline_dt="15 January 2027", start="1 February 2027", duration="12 months, renewable",
    salary="EUR 2,927 gross per month", lang="Not specified by the official source.",
    meta_title="Postdoc in Safe RL-MPC Robot Control | Inria",
    meta_desc="Postdoc at Inria Grenoble on safe hybrid RL-MPC control for manipulating deformable objects. 12 months. Deadline: 15 January 2027.",
    tips=["Experience on real robotic platforms and sim-to-real transfer is specifically valued.", "A low-tech, computationally light approach is part of the project brief."],
    degree_a="Yes. The page asks for a PhD in robotics, control systems or computer science.", exp="early"))

items.append(inria(
    ref="10646", slug="inria-postdoc-causal-inference-digital-twins-lung-cancer-compo-marseille-2027",
    title="Postdoctoral Position in Causal Inference and Digital Twins for Adjuvant Lung Cancer Treatment, Inria COMPO (Marseille)",
    org_team="COMPO team, LUCA-pi project (Inria, Inserm, Aix-Marseille Université)", centre="cote", city="Marseille", phd=False,
    summary="A two-year postdoctoral post in Marseille adding a causal inference layer to a mechanistic digital twin of metastatic relapse in resected lung cancer (RHU LUCA-pi). EUR 2,788 gross per month. Apply by 30 January 2027.",
    paras=["The post is funded by the RHU LUCA-pi project (France 2030), which works on personalised medicine in early-stage non-small cell lung cancer. The postdoc joins the COMPO team (computational pharmacology and clinical oncology) at the Cancer Research Center of Marseille, which develops a mechanistic digital twin predicting each patient's risk of metastatic relapse.",
           "Because adjuvant therapies are prescribed on clinical criteria, their real-world effect cannot be read directly from observational data. The applied line emulates a target trial on the LUCA-pi RETRO cohort, using clone-censor-weighting, risk differences, restricted mean survival time and robust estimators such as AIPW and TMLE. The methodological line connects causal inference with mechanistic modelling, including a semi-synthetic benchmark with known counterfactuals generated by the digital twin.",
           "The contract lasts two years and pays EUR 2,788 gross per month. The page lists 1 January 2027 as the start date, which falls before its own deadline of 30 January 2027, so confirm the actual start with the team."],
    req=["A PhD or equivalent, with up to three years of experience as the page indicates.", "A strong background in causal inference (potential outcomes, propensity scores, doubly robust estimation) and survival analysis.",
         "Proficiency in R and/or Python; interest in dynamical or mechanistic models, with experience in mixed-effects models a plus.", "Interest in clinical applications and good communication skills in English; French is not required."],
    deadline="2027-01-30", deadline_dt="30 January 2027", start="1 January 2027 (as listed on the page)", duration="Two years",
    salary="EUR 2,788 gross per month", lang="Good communication skills in English are required. French is not required.",
    meta_title="Postdoc: Causal Inference, Lung Cancer Twins | Inria",
    meta_desc="Two-year postdoc in Marseille on causal inference and mechanistic digital twins for lung cancer. Deadline: 30 January 2027.",
    tips=["Show experience with survival analysis and doubly robust estimators.", "The page's start date precedes its deadline, so ask the team about the real start."],
    degree_a="Yes. The page asks for a PhD or equivalent.", exp="early",
    extra_note="The page's listed start date (1 January 2027) is earlier than its deadline (30 January 2027); both are reproduced as published. "))

items.append(inria(
    ref="10557", slug="inria-postdoc-universality-implicit-neural-representations-compression-compact-rennes-2027",
    title="Postdoctoral Position in Low-Complexity Implicit Neural Representations for Visual Compression, Inria COMPACT (Rennes)",
    org_team="COMPACT team, Nisk.AI project with InterDigital (Centre Inria de l'Université de Rennes)", centre="rennes", city="Rennes", phd=False,
    summary="An 18-month postdoctoral post at Inria Rennes within the Inria-InterDigital Nisk.AI project, studying whether learned image functions share common structure to cut INR encoding time. Start 1 February 2027. Apply by 31 January 2027.",
    paras=["The post is part of joint research between Inria and InterDigital in the Nisk.AI project on efficient, frugal compression of new media with neural-network-based coding. The page explains that implicit neural representation (INR) models are attractive for image compression because decoding is fast and compression is efficient, but encoding is slow because a separate model must be overfitted to each image or video.",
           "The project asks whether common knowledge can be extracted from the functions learned for individual images, so that each does not have to be learned from scratch. It will analyse learned INR functions, look for universality across images and use the findings to reduce the training complexity of INR-based architectures and therefore image encoding time.",
           "The contract lasts one year and six months from 1 February 2027, with a gross salary from EUR 2,788 per month. The deadline is 31 January 2027."],
    req=["A PhD or equivalent, and the page's experience level is recently graduated.", "Detailed skills: Not specified by the official source."],
    deadline="2027-01-31", deadline_dt="31 January 2027", start="1 February 2027", duration="One year and six months",
    salary="From EUR 2,788 gross per month", lang="Not specified by the official source.",
    meta_title="Postdoc in Neural Image Compression (INR) | Inria",
    meta_desc="Eighteen-month postdoc at Inria Rennes on low-complexity implicit neural representations for image compression. Deadline: 31 January 2027.",
    tips=["The page does not list a skills section, so link your publications to neural compression or implicit representations.", "The salary is stated as from EUR 2,788 gross per month."],
    degree_a="Yes. Inria lists a PhD or equivalent as the level of qualification required.", exp="fresh", extra_note="The page lists no separate skills section. "))

items.append(inria(
    ref="10792", slug="inria-postdoc-particle-picking-cryo-electron-microscopy-sairpico-rennes-2027",
    title="Postdoctoral Position in Particle Picking in 2D Cryo-Electron Microscopy Images, Inria SAIRPICO (Rennes)",
    org_team="SAIRPICO team, with the Institut de Biologie Structurale Grenoble (Centre Inria de l'Université de Rennes)", centre="rennes", city="Rennes", phd=False,
    summary="A 12-month postdoctoral post at Inria Rennes, with IBS Grenoble, on deep-learning particle picking and identification in cryo-EM images of cell extracts. Start February or March 2027. Apply by 3 February 2027.",
    paras=["This 12-month position is in an interdisciplinary team working with the Institut de Biologie Structurale in Grenoble. The project aims to automate the path from imaging fractionated cell extracts to interpretable 3D structural models of their components, using minimally separated crude cell extracts and cryo-electron microscopy, and to build a robust pipeline that overcomes current bottlenecks in throughput and relative abundance.",
           "The postdoc will automate the image-processing steps needed for a two-step acquisition, with particle picking and identification in 2D cryo-EM images as the core task, and will rely on AI methods for data processing. The contract is renewable on the page, and the expected start is February or March 2027.",
           "The gross salary is EUR 2,927 per month. The deadline to apply is 3 February 2027."],
    req=["A PhD in computer science, applied mathematics, machine learning or computer vision, with cryo-EM image analysis.",
         "Strong expertise in supervised and self-supervised deep learning for image analysis (for example CNNs and transformers) with solid PyTorch practice.",
         "Sound experimental methodology, including evaluation design and handling class imbalance and small or heterogeneous datasets.",
         "A proven track record of publications in machine learning, computer vision or biomedical imaging venues, and clear written and spoken English; French is a bonus.",
         "Appreciated: experience in cryo-EM particle picking and classification, microscopy datasets, structural biology and good software engineering practice."],
    deadline="2027-02-03", deadline_dt="3 February 2027", start="February or March 2027", duration="12 months (renewable contract)",
    salary="EUR 2,927 gross per month", lang="Clear written and spoken English is required; French is a bonus.",
    meta_title="Postdoc in Cryo-EM Particle Picking (AI) | Inria",
    meta_desc="Twelve-month postdoc at Inria Rennes with IBS Grenoble on deep-learning particle picking in cryo-EM images. Deadline: 3 February 2027.",
    tips=["Publications in machine learning, computer vision or biomedical imaging are specifically required.", "French is only a bonus, not a requirement."],
    degree_a="Yes. The page asks for a PhD in computer science, applied mathematics, machine learning or computer vision, with cryo-EM image analysis.", exp="early"))


# ------------------------------------------------------------------ Lund University: two postdocs and four MINARET doctoral posts
LUV = "https://lu.varbi.com/en/what:job/jobID:"
LU_INFO = "Lund University, founded in 1666, has around 46,000 students and 8,500 staff in Lund, Helsingborg and Malmo in Sweden. "

items.append(acad_job(
    slug="lund-university-postdoc-xray-imaging-battery-electrode-manufacturing-994129",
    url=LUV + "994129/",
    title="Postdoctoral Fellow in X-ray Imaging and Data Analysis for Battery Electrode Manufacturing, Lund University (SLURRY-MAP)",
    org="Lund University, Department of Physics (Division of Synchrotron Radiation Research)", city="Lund",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary="A postdoctoral post of up to two years at Lund University and RISE on X-ray micro-computed tomography and AI-based image analysis for battery electrode slurries, within the Vinnova-funded SLURRY-MAP project. Apply by 12 January 2027.",
    paras=["The Division of Synchrotron Radiation Research in Lund's Department of Physics studies the electronic, structural and chemical properties of materials with large-facility and laboratory techniques, including advanced and time-resolved X-ray imaging. The post is part of SLURRY-MAP, a Vinnova-funded project run with RISE Research Institutes of Sweden, Chalmers University of Technology, Chalmers Next Labs, Anton Paar Nordic and Volvo AB, and the fellow is jointly supervised by Lund University and RISE.",
           "The fellow plays a central, cross-cutting role in X-ray imaging, materials characterisation and data integration: laboratory and synchrotron X-ray micro-computed tomography including time-resolved and in situ measurements, for example at MAX IV, beamtime proposals and leading experiments, and an automated 3D image analysis and battery descriptor extraction toolbox using state-of-the-art and AI approaches, applied to industrial pilot-scale cases with Volvo AB. Teaching may take up to 20 percent of working hours, and the post includes the opportunity for three weeks of training in higher education teaching.",
           "The employment is full-time and fixed-term for a maximum of two years, starting as soon as possible. The page does not state a monthly salary."],
    org_info=LU_INFO + "The Department of Physics is one of the university's largest departments, with approximately 400 employees and seven research divisions.",
    req=["A PhD, or an international degree deemed equivalent, in physics, engineering physics, applied mathematics, computer science, materials science, mechanical engineering or a closely related discipline, completed no more than three years before the employment decision (earlier only under special circumstances).",
         "Very good oral and written English.",
         "Assessment criteria include experience in X-ray micro-computed tomography, synchrotron beamtime experiments, time-resolved or in situ characterisation, quantitative 3D image analysis, machine learning, Python programming and version control, and battery or slurry characterisation."],
    docs=["A single PDF in English with a CV including a list of publications.", "A description of past research and future research interests, no more than one page.", "Contact information for at least two references.", "A copy of your doctoral degree certificate and any other certificates or grades you want considered."],
    how=["Read the advert on the Lund University recruitment system.", "Compile the PDF described above and submit it through the system by 12 January 2027."],
    dates="- Application deadline: 12 January 2027\n- Start date: As soon as possible\n- Contract: full-time, fixed-term, maximum two years",
    lang="Very good oral and written English is required. Applications must be written in English.", deadline="2027-01-12",
    deadline_note="The Lund University vacancy page shows 12 January 2027 as the last application date.",
    notes=("Duties, requirements, documents, terms and last application date read on the official Lund University vacancy page on 13 Dec 2026. The page leaves the monthly salary blank. "
           "It names supervisors and an HR contact; no personal contact details are repeated here."),
    meta_title="Postdoc in X-ray Imaging for Batteries | Lund University",
    meta_desc="Postdoc of up to two years at Lund University and RISE on X-ray tomography and AI image analysis for battery electrodes. Deadline: 12 January 2027.",
    tips=["Beamtime experience and 3D image analysis are the most specific assessment criteria.", "Your PhD should have been completed within three years of the employment decision."],
    deadline_text="12 January 2027.", degree_q="Do I need a PhD?",
    degree_a="Yes. A PhD or equivalent in physics, engineering physics, applied mathematics, computer science, materials science, mechanical engineering or a closely related discipline is required, completed within three years before the employment decision.",
    contract_a="Full-time and fixed-term for a maximum of two years.", country="SE"))

items.append(acad_job(
    slug="lund-university-postdoc-formulation-technology-af4-sans-989313",
    url=LUV + "989313/",
    title="Postdoctoral Position in Formulation Technology: AF4-SANS Characterization of Soft Matter, Lund University (LTH)",
    org="Lund University, Faculty of Engineering LTH (Division of Food and Pharma)", city="Lund",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary="A three-year postdoctoral post at Lund University's Faculty of Engineering to develop AF4 coupled with small angle neutron scattering at the European Spallation Source, funded by the Swedish Research Council. Start 1 February 2027 or as agreed. Apply by 6 January 2027.",
    paras=["The Division of Food and Pharma researches food science and pharmaceutical technology, including lipid nanoparticles for RNA delivery, protein corona formation, therapeutic protein formulations and dry formulations, and uses advanced X-ray and neutron scattering methods through collaborations with the large-scale facilities MAX IV and the European Spallation Source (ESS).",
           "The project develops a novel coupling of asymmetric flow field-flow fractionation (AF4) with small angle neutron scattering (SANS) as a sample environment at ESS in Lund. It is financed by the Swedish Research Council and run in close collaboration with ESS and the ISIS Neutron and Muon Source in the UK. The fellow drives the development of AF4-SANS, applies for beamtime and designs experiments, supports other SANS and SAXS projects, and processes and interprets scattering data. The project involves travel, in particular to ISIS in the UK.",
           "The employment is full-time and fixed-term for three years, starting on 1 February 2027 or as agreed. The page does not state a monthly salary, and the application deadline is 6 January 2027."],
    org_info=LU_INFO + "LTH is the university's Faculty of Engineering, with nearly 12,000 students.",
    req=["A PhD, or an international degree deemed equivalent, in an area relevant to the project, for example colloid science, soft matter, biophysics or pharmaceutical formulation; priority goes to candidates who graduated no more than three years before the last day for application.",
         "Documented experience of research on the characterisation of soft materials with SANS and/or SAXS, and of advanced SANS or SAXS data processing and interpretation.",
         "Additional qualifications: experience with size-exclusion chromatography or AF4, and having been granted beamtime at neutron or synchrotron facilities.",
         "Very good oral and written English, good collaborative skills, initiative and the ability to work independently."],
    docs=["A CV.", "A personal letter explaining your interest in the position and how it matches your qualifications.", "A degree certificate or equivalent.", "Any other documents you wish to submit, such as grade transcripts, details of referees or letters of recommendation."],
    how=["Read the advert on the Lund University recruitment system.", "Submit your application through the system by 6 January 2027 with the documents listed above."],
    dates="- Application deadline: 6 January 2027\n- Start date: 1 February 2027 or as agreed\n- Contract: full-time, fixed-term, three years",
    lang="Very good oral and written English is required.", deadline="2027-01-06",
    deadline_note="The Lund University vacancy page shows 6 January 2027 as the last application date.",
    notes=("Duties, requirements, documents, terms and last application date read on the official Lund University vacancy page on 13 Dec 2026. The page does not state a salary. "
           "It names a professor and an HR administrator; no personal contact details are repeated here."),
    meta_title="Postdoc in AF4-SANS Soft Matter Research | Lund",
    meta_desc="Three-year postdoc at Lund University on AF4 coupled with neutron scattering at ESS, funded by the Swedish Research Council. Deadline: 6 January 2027.",
    tips=["Documented SANS or SAXS experience is a core requirement, not just a plus.", "The deadline is 6 January 2027, so prepare the degree certificate and cover letter now."],
    deadline_text="6 January 2027.", degree_q="Do I need a PhD?",
    degree_a="Yes. A PhD or equivalent in an area relevant to the project, such as colloid science, soft matter, biophysics or pharmaceutical formulation, is required.",
    contract_a="Full-time and fixed-term for three years.", country="SE"))

MIN_REQ = ["A second-cycle (master's level) qualification before the employment decision, or substantially equivalent knowledge; at least 240 credits of which at least 60 are at advanced level.",
           "At least 30 advanced-level credits in sociology of law or a related subject, including a thesis of at least 15 credits.",
           "Not already holding a doctoral degree and with no more than four years of full-time-equivalent research experience.",
           "Marie Sklodowska-Curie mobility rule quoted on the page: you must not have resided or carried out your main activity (work or studies) in Sweden for more than 12 months in the three years immediately before the recruitment date.",
           "Excellent spoken and written English. The working language is primarily English, and you are expected to acquire basic Swedish during the employment period.",
           "Strong motivation, the ability to work independently and good collaboration skills; knowledge of Central Asian legal and political contexts is an asset."]
MIN_DOCS = ["A cover letter in English, maximum 1,000 words.", "A thesis of at least 15 credits at advanced level in sociology of law or a relevant subject, and other relevant publications (with a summary of at most 1,000 words if the thesis is not in Swedish, Danish, Norwegian or English).",
            "A CV in English; degree certificates and transcripts in English.", "A research proposal of no more than 13,000 characters including spaces and references, written in English and aligned with the project.",
            "Names and contact details of two referees.", "A writing sample, for example a master's thesis or published paper.", "Any other supporting documents."]


def minaret(*, job, slug, title, short, regions, project, fieldwork, meta_title, meta_desc):
    return acad_job(
        slug=slug, url=LUV + job + "/", title=title,
        org="Lund University, Department of Sociology of Law (NORCA, MINARET Doctoral Network)", city="Lund",
        cat="other", qual="masters", exp="fresh", emp=["full_time"], salary="Not specified by the official source.", salary_known=False,
        summary=f"A four-year funded doctoral position in sociology of law at Lund University within the Marie Sklodowska-Curie MINARET Doctoral Network: {short}. Start September 2027. Apply by 31 January 2027.",
        paras=[project + " The post belongs to the MINARET Doctoral Network, hosted by the NORCA (Nordic Central Asian Studies) research environment at the Department of Sociology of Law and led by principal supervisor Rustamjon Urinboyev.",
               f"The doctoral student is admitted to the doctoral programme in sociology of law (240 credits, four years of full-time study, ending with a public thesis defence) and employed at Lund University. Duties include independent research within the project, {fieldwork}, two mandatory secondments (one academic and one non-academic) abroad, training events, workshops and conferences of the network, and teaching and departmental activities of up to 20 percent of working hours.",
               "The position is full-time for four years starting in September 2027, with on-site work in Lund. The page lists a competitive employment package but leaves the monthly salary blank, and the deadline is 31 January 2027."],
        org_info=LU_INFO + "The Department of Sociology of Law studies the relationship between law and society, in the Faculty of Social Sciences.",
        req=MIN_REQ, docs=MIN_DOCS,
        how=["Read the advert on the Lund University recruitment system.", "Prepare the application documents listed above, with a research proposal that matches this project.", "Submit through the university's recruitment system by 31 January 2027; top-ranked candidates are invited to an interview."],
        dates="- Application deadline: 31 January 2027\n- Start date: September 2027\n- Contract: full-time, four years, on site in Lund",
        lang="Excellent English is required. Basic Swedish is expected to be acquired during the employment.", deadline="2027-01-31",
        deadline_note="The Lund University vacancy page shows 31 January 2027 as the last application date.",
        notes=("Project description, requirements, mobility rule, documents, terms and last application date read on the official Lund University vacancy page on 13 Dec 2026. "
               "The monthly salary field on the page is blank. The page names a principal investigator, a programme contact and an HR partner; no contact details are repeated here."),
        meta_title=meta_title, meta_desc=meta_desc,
        tips=["Your research proposal must align closely with this project, not with the network in general.", "Check the mobility rule: more than 12 months in Sweden in the last three years before recruitment would rule you out.", "Two secondments abroad and multi-sited fieldwork are mandatory parts of the post."],
        deadline_text="31 January 2027.", degree_q="What degree do I need?",
        degree_a="A master's-level qualification (at least 240 credits, of which 60 at advanced level) with at least 30 advanced credits in sociology of law or a related subject, including a thesis of at least 15 credits.",
        contract_a="Full-time for four years, starting in September 2027.",
        extra_faq=[("Is there a mobility rule?", "Yes. The page quotes the Marie Sklodowska-Curie rule that you must not have lived or worked or studied in Sweden for more than 12 months in the three years immediately before the recruitment date."),
                   ("Is fieldwork required?", "Yes. The post includes " + fieldwork + " and two mandatory secondments abroad, one academic and one non-academic.")],
        country="SE")


items.append(minaret(
    job="978489", slug="lund-university-phd-sociology-of-law-islamic-ethics-governance-central-asia-978489",
    title="PhD in Sociology of Law: Islamic Ethics and Administrative Reform in Central Asia, Lund University (MINARET)",
    short="Islamic ethics and governance reform in Uzbekistan and Kazakhstan", regions="Uzbekistan and Kazakhstan",
    project="The project investigates how Islamic ethical principles influence legal and governance reforms in Uzbekistan and Kazakhstan, and whether religiously informed governance practices strengthen accountability, public trust and institutional effectiveness or mainly serve as tools of political legitimation.",
    fieldwork="multi-sited fieldwork in Kazakhstan and Uzbekistan",
    meta_title="PhD: Islamic Ethics and Governance in Central Asia | Lund",
    meta_desc="Four-year funded MSCA PhD in sociology of law at Lund University on Islamic ethics and governance reform in Central Asia. Deadline: 31 January 2027."))
items.append(minaret(
    job="980150", slug="lund-university-phd-sociology-of-law-womens-legal-agency-central-asia-mena-980150",
    title="PhD in Sociology of Law: Women's Legal Agency in Central Asia and MENA, Lund University (MINARET)",
    short="women's legal agency in Tunisia, Lebanon and Uzbekistan", regions="Tunisia, Lebanon and Uzbekistan",
    project="The project explores how women in Tunisia, Lebanon and Uzbekistan use both Islamic and secular legal frameworks to claim rights, challenge discrimination and expand access to justice, analysing legal mobilisation, constitutional reform and women's agency as drivers of social and political transformation.",
    fieldwork="multi-sited fieldwork in Central Asia, the Middle East and North Africa (Uzbekistan, Lebanon and Tunisia)",
    meta_title="PhD: Women's Legal Agency, Central Asia and MENA | Lund",
    meta_desc="Four-year funded MSCA PhD in sociology of law at Lund University on women's legal agency in Central Asia and MENA. Deadline: 31 January 2027."))
items.append(minaret(
    job="980246", slug="lund-university-phd-sociology-of-law-securitisation-of-religion-hybrid-regimes-980246",
    title="PhD in Sociology of Law: Securitisation of Religion in Hybrid Regimes, Lund University (MINARET)",
    short="the securitisation of religion in Uzbekistan and Egypt", regions="Uzbekistan and Egypt",
    project="The project investigates how governments in Uzbekistan and Egypt mobilise religious narratives to justify security policies and governance strategies, and what this means for citizenship, constitutional legitimacy and state-society relations in hybrid political regimes.",
    fieldwork="multi-sited fieldwork in Central Asia and North Africa (Uzbekistan and Egypt)",
    meta_title="PhD: Securitisation of Religion in Hybrid Regimes | Lund",
    meta_desc="Four-year funded MSCA PhD in sociology of law at Lund University on religion and security policy in Uzbekistan and Egypt. Deadline: 31 January 2027."))
items.append(minaret(
    job="980250", slug="lund-university-phd-sociology-of-law-civil-islam-non-coercive-governance-980250",
    title="PhD in Sociology of Law: Civil Islam and Non-Coercive Governance, Lund University (MINARET)",
    short="civil Islam and non-coercive governance in Tunisia, Indonesia and Uzbekistan", regions="Tunisia, Indonesia and Uzbekistan",
    project="The project investigates how civil Islam, legal mobilisation and faith-based movements contribute to non-coercive governance and constitutional participation in Tunisia, Indonesia and Uzbekistan, examining how religious values can support democratic engagement and social trust.",
    fieldwork="multi-sited fieldwork in Central Asia, Southeast Asia and North Africa (Uzbekistan, Indonesia and Tunisia)",
    meta_title="PhD: Civil Islam and Non-Coercive Governance | Lund",
    meta_desc="Four-year funded MSCA PhD at Lund University on civil Islam and non-coercive governance in three countries. Deadline: 31 January 2027."))

# ------------------------------------------------------------------ ITU unpaid internship (vacancy notice 2474)
ITU_URL = "https://jobs.itu.int/job/Geneva-Unpaid-Internship-Junior-Project-Intern-Strategic-Initiatives%2C-Partnerships-and-Communications/1380281655/"
items.append(base(
    kind="job", slug="itu-unpaid-internship-junior-project-intern-strategic-initiatives-partnerships-geneva-2027",
    title="Unpaid Internship: Junior Project Intern, Strategic Initiatives, Partnerships and Communications (Vacancy Notice 2474, ITU TSB/SPD)",
    organization="International Telecommunication Union (ITU), Telecommunication Standardization Bureau (TSB/SPD)", organization_type="other", country_code="CH", city="Geneva",
    job_category="internship", qualification="masters", experience_level="student", employment_types=["internship"],
    salary_text="None. The page says the internship is unpaid, and that medical insurance, travel, accommodation and living expenses are the responsibility of the intern or the sponsoring institution.", salary_verified=1,
    summary="A six-month unpaid internship at ITU's Telecommunication Standardization Bureau in Geneva, supporting ITU-T partnerships, WTSA-28 preparations and the AI for Good Global Summit 2027. Master's students or recent graduates. Apply by 14 January 2027.",
    overview=("The International Telecommunication Union (ITU) is the United Nations agency for information and communication technologies. This six-month unpaid internship sits in the Telecommunication Standardization Bureau (TSB), in its Study Groups and Policy Department (SPD), supporting the Office of the Deputy Director of TSB and Chief of SPD under the supervision of the Programme Coordinator. It is advertised as vacancy notice 2474, open to external candidates, with Geneva as the duty station.\n\n"
              "The terms of reference include supporting the planning and follow-up of flagship ITU-T initiatives, partnerships and projects, contributing to preparations for the World Telecommunication Standardization Assembly 2028 (WTSA-28), assisting with World Standards Cooperation partnership activities and AI-related joint initiatives, and helping organise high-level meetings, roundtables and events, including at the AI for Good Global Summit 2027. The intern also maintains project plans, action trackers, stakeholder information and participant lists, helps prepare executive briefings and meeting summaries, and drafts social media content for senior management.\n\n"
              "The internship is unpaid. The page states that medical insurance, travel, accommodation and living expenses are the responsibility of the intern or their sponsoring institution, and that a non-remunerated internship does not carry the same conditions as a short-term or fixed-term position. The application deadline is midnight Geneva time on 14 January 2027."),
    organization_info="ITU is the United Nations agency for information and communication technologies. It manages the international radio-frequency spectrum and satellite orbits, works to improve communication infrastructure in the developing world and establishes global standards for communication systems.",
    eligibility=("- You must be currently enrolled in a master's degree programme, or recently graduated with a master's degree, in international relations, political science, business management, public policy or a related field.\n"
                 "- No work experience is required.\n"
                 "- ITU's internship rules say you must be under 30 years of age, with exceptions that may be considered for candidates pursuing a PhD.\n"
                 "- You must be currently enrolled in an undergraduate, graduate or postgraduate programme, or be a recent graduate within six months before the start of the internship.\n"
                 "- You must be a citizen of a Member State of ITU. The vacancy page does not list the Member States, so check on ITU's official website that your country is one before you apply.\n"
                 "- Advanced knowledge of English is required; knowledge of French or another UN language is an advantage.\n"
                 "- Skills listed: strong writing, communication and organisational skills with attention to detail, teamwork in a multicultural environment, interest in international cooperation, digital technologies and standardisation, and practical experience using AI tools effectively and responsibly. Digital communications skills are an asset."),
    required_documents="- The vacancy page asks candidates to complete an on-line application with complete and accurate information on the ITU career website. It does not list individual documents. Not specified by the official source.",
    application_procedure=("1. Open the official ITU vacancy page and check that you meet the internship requirements, including the age, enrolment and Member State citizenship conditions.\n"
                           "2. Select Apply now and complete the on-line application on the ITU career website with complete and accurate information.\n"
                           "3. Submit it before midnight Geneva time on 14 January 2027.\n"
                           "4. The page says evaluation is based on the vacancy criteria and may include tests, assessments and a competency-based interview, using video or teleconference and e-mail; only selected candidates are contacted further."),
    important_dates="- Application deadline: 14 January 2027, midnight Geneva time\n- Duration: six months\n- Start date: Not specified by the official source.",
    language_details="Advanced knowledge of English is required. French or another UN language would be considered an advantage.",
    official_source_url=ITU_URL, application_url=ITU_URL, deadline_date="2027-01-14",
    deadline_note="The vacancy page gives 14 January 2027 as the application deadline, midnight Geneva time.",
    verification_notes=("Vacancy notice number, terms of reference, qualifications, unpaid status, internship eligibility rules, deadline and recruitment process read on the official ITU careers page on 13 Dec 2026. "
                        "The page does not state a start date or list the Member States, so neither is repeated here."),
    meta_title="ITU Unpaid Junior Project Intern, Geneva | Internship",
    meta_description="Six-month unpaid internship at ITU TSB in Geneva for master's students: partnerships, WTSA-28 and AI for Good. Deadline: 14 January 2027.",
    applicant_notes=("- The internship is unpaid, so plan for living costs, insurance and travel yourself or through a sponsoring institution.\n"
                     "- Confirm that your country is an ITU Member State before applying.\n"
                     "- The age limit is under 30, with possible exceptions for PhD candidates.\n"
                     "- Use the on-line application on the ITU career website only."),
    faq=faq([("Can Pakistani students apply?", "The page requires citizenship of an ITU Member State. It does not list the Member States, so check ITU's official list for your country before applying. The page states no other nationality limit."),
             ("Is this internship paid?", "No. It is an unpaid internship. Medical insurance, travel, accommodation and living expenses are the responsibility of the intern or the sponsoring institution."),
             ("What is the deadline?", "14 January 2027, midnight Geneva time."),
             ("Who can apply?", "Master's students or recent master's graduates in international relations, political science, business management, public policy or a related field, who are under 30 (with possible PhD exceptions) and enrolled or graduated within six months before the start."),
             ("How long is the internship?", "Six months. The page does not state a start date."),
             ("How do I apply?", "Complete the on-line application on the ITU career website through the Apply now button on the official vacancy page.")])))

for it in items:
    assert it["verification_status"] == "verified"
out = pathlib.Path(__file__).with_name("batch11.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
