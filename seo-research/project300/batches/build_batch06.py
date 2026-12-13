#!/usr/bin/env python3
"""Batch 06 of the 300-opportunity project: nine Dutch university academic vacancies (Leiden, Utrecht, Groningen).
Facts read on the official vacancy pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch06.py -> writes batch06.json"""
import json, pathlib

VERIFIED = "2026-12-13T00:00:00Z"
PUB_NOTE = "Added and checked on 13 December 2026. The official page does not show its own publication date."
VISA = "Not specified by the official source."


def base(**kw):
    d = {"status": "published", "verification_status": "verified", "last_verified_at": VERIFIED,
         "published_date": "2026-12-13", "published_note": PUB_NOTE, "international_eligible": "yes"}
    d.update(kw)
    # The admin form strips surrounding whitespace on save, so store text already stripped (keeps an unchanged save a no-op).
    return {k: (v.strip() if isinstance(v, str) else v) for k, v in d.items()}


def faq(pairs):
    return "\n".join(f"Q: {q}\nA: {a}" for q, a in pairs)


def bullets(rows):
    return "\n".join("- " + r for r in rows)


def steps(rows):
    return "\n".join(f"{i}. {r}" for i, r in enumerate(rows, 1))


items = []

# ================================================================== LEIDEN (ISGA, The Hague)
LEIDEN_ORG = "Leiden University, Institute of Security and Global Affairs (ISGA)"
LEIDEN_INFO = ("Leiden University is a public research university in the Netherlands. The Institute of Security and Global Affairs (ISGA) is part of "
               "its Faculty of Governance and Global Affairs, with its offices in The Hague.")
LEIDEN_SAL = "EUR 4,925 to EUR 6,682 gross per month for a full-time appointment of 38 hours (scale 11)"
LEIDEN_SEARCH = ("Questions about the position can go to the chair of the search committee, whose name and email address are printed on the advert. "
                 "The advert says unsolicited CVs sent in response to this vacancy are not appreciated.")

URL = "https://careers.universiteitleiden.nl/job/Assistant-professor-in-war-and-conflict-studies/17037-en_US/"
items.append(base(
    kind="job", slug="leiden-university-assistant-professor-war-and-conflict-studies-the-hague",
    title="Assistant Professor in War and Conflict Studies, Leiden University (The Hague)",
    organization=LEIDEN_ORG, organization_type="university", country_code="NL", city="The Hague",
    job_category="faculty", qualification="phd", experience_level="early", employment_types=["full_time"],
    salary_text=LEIDEN_SAL, salary_verified=1,
    summary=("Leiden University's Institute of Security and Global Affairs in The Hague is hiring an assistant professor in war and conflict studies "
             "(70% teaching, 30% research). One-year contract, then possibly permanent. Salary EUR 4,925 to 6,682 a month. Apply by 15 January 2027."),
    overview=("The Institute of Security and Global Affairs (ISGA) at Leiden University is hiring an assistant professor. The position is 70% teaching and 30% research. "
              "It is initially for one year, with the possibility of a permanent contract afterwards.\n\n"
              "ISGA is looking for a scholar who can meet its immediate teaching needs in war, strategy and defence, and who is carrying out promising research in these or closely related fields. "
              "The advert is especially interested in someone who can connect European security issues with broader topics such as geopolitics, logistics, arms control, financial warfare, conflict resolution studies and global energy politics. "
              "The assistant professor may teach across several ISGA programmes, including the Advanced MSc International Relations and Diplomacy, the MSc Crisis and Security Management and the BSc Security Studies.\n\n"
              "Applicants must hold a PhD in political science, war studies, international relations, public administration or a related field at the time of appointment. "
              "Relocation to the Netherlands is a necessary condition for this position. The start date is flexible but must be no later than 1 September 2027."),
    organization_info=LEIDEN_INFO,
    eligibility=bullets([
        "A PhD in political science, war studies, international relations, public administration or a related field at the time of appointment.",
        "Promising research in war and conflict studies or a closely related field, and a research plan that complements, but does not entirely overlap with, ISGA's war and peace expertise.",
        "Teaching ability across security-related themes, and willingness to obtain the Dutch university teaching qualification (BKO).",
        "Living and being officially registered as a resident in the Netherlands, or willingness to relocate when starting (the advert says relocation is a necessary condition).",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents=bullets([
        "A short motivation letter.",
        "A short research plan.",
        "One or more sample publications (PhD candidates may send a draft thesis chapter).",
        "A teaching portfolio with a short teaching statement and, if available, teaching evaluations.",
        "The names and contact details of three potential referees. Referees are contacted only if you are invited to an interview and should not send letters of support with the application.",
        "All documents in PDF format, quoting the vacancy number shown on the advert."]),
    application_procedure=steps([
        "Read the advert on the Leiden University careers site and prepare the documents listed above as PDF files.",
        "Use the Apply now button on the advert and submit your documents, quoting the vacancy number, by 15 January 2027. Late applications are not considered.",
        "Interviews are held online in January 2027 and include a job talk.",
        LEIDEN_SEARCH]),
    important_dates="- Application deadline: 15 January 2027\n- Interviews: online, in January 2027, with a job talk\n- Start date: flexible, no later than 1 September 2027\n- Contract: one year at first, with the possibility of a permanent contract",
    language_details="The advert is in English. Proficiency requirements are not otherwise specified by the official source for this post.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-15", deadline_note="The advert says applications are possible up to and including 15 January 2027 and that late applications will not be considered.",
    verification_notes=("Role, split of duties, contract, salary, requirements, documents, deadline, interview timing and start date read on the official Leiden University vacancy page on 13 Dec 2026. "
                        "The advert does not mention visa sponsorship, so the listing says Not specified by the official source. The search-committee contact named on the advert is not repeated here."),
    meta_title="Assistant Professor, War and Conflict Studies | Leiden",
    meta_description="Leiden University ISGA, The Hague: assistant professor in war and conflict studies, EUR 4,925 to 6,682 a month. Deadline: 15 January 2027.",
    applicant_notes=bullets([
        "The advert says relocation to the Netherlands is a necessary condition of the post.",
        "You are expected to obtain the Dutch university teaching qualification (BKO).",
        "Send only the documents the advert lists, and name three referees.",
        "The first contract is for one year; a permanent contract is a possibility, not a promise.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Relocation to the Netherlands is required, and visa sponsorship is not specified by the official source."),
        ("What is the salary?", LEIDEN_SAL + "."),
        ("What is the deadline?", "15 January 2027. The advert says late applications will not be considered."),
        ("Is a PhD required?", "Yes, in political science, war studies, international relations, public administration or a related field at the time of appointment."),
        ("How do I apply?", "Use the Apply now button on the Leiden University careers advert and upload the documents as PDF files."),
        ("Is this post permanent?", "It is initially for one year, with the possibility of a permanent contract thereafter."),
    ])))

URL = "https://careers.universiteitleiden.nl/job/Postdoctoral-researcher-in-european-hard-security-and-conflict-studies/17038-en_US/"
items.append(base(
    kind="job", slug="leiden-university-postdoctoral-researcher-european-hard-security-conflict-studies-the-hague",
    title="Postdoctoral Researcher in European Hard Security and Conflict Studies, Leiden University",
    organization=LEIDEN_ORG, organization_type="university", country_code="NL", city="The Hague",
    job_category="postdoc", qualification="phd", experience_level="early", employment_types=["full_time"],
    salary_text=LEIDEN_SAL, salary_verified=1,
    summary=("Leiden University's Institute of Security and Global Affairs in The Hague is hiring a postdoctoral researcher in European hard security and conflict studies "
             "(80% research, 20% teaching support). Up to three years. Apply by 15 January 2027."),
    overview=("The Institute of Security and Global Affairs (ISGA) at Leiden University is hiring a postdoctoral researcher. The position is 80% research and 20% teaching support. "
              "It is initially for one year, with the possibility of a 24-month extension, so the contract can run to three years if performance is good and organisational circumstances stay the same.\n\n"
              "ISGA is looking for a candidate carrying out promising research in war and conflict studies, which could include European strategy, hard security and international relations. "
              "The advert is especially interested in someone who can link these topics with geopolitics, logistics, arms control, financial warfare, global energy politics, peace studies and the corporation. "
              "The postdoc researches a topic of their choice in war and conflict studies and works with colleagues in the War, Peace and Justice Research Group (0.8 FTE), publishes in high-quality journals, and undertakes teaching support duties (0.2 FTE).\n\n"
              "Applicants must hold a PhD in political science, war studies, conflict studies, international relations or a related field at the time of appointment, or be very close to defending their thesis. "
              "The start date is flexible but must be no later than 1 September 2027, and an earlier start is preferred."),
    organization_info=LEIDEN_INFO,
    eligibility=bullets([
        "A PhD in political science, war studies, conflict studies, international relations or a related field at the time of appointment, or being very close to defending your thesis.",
        "Experience teaching and/or providing teaching support.",
        "A clear and viable idea of your research direction and how it could be carried out over the next three years.",
        "Ability to link your work to peace and conflict resolution studies.",
        "An excellent command of English. Proficiency in Dutch is an asset.",
        "Living and being officially registered as a resident in the Netherlands, or willingness to relocate when starting.",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents=bullets([
        "A motivation letter.",
        "One or more sample publications (PhD candidates may send a draft thesis chapter).",
        "A teaching portfolio including a short teaching statement and, if available, teaching evaluations.",
        "The names and contact details of two potential referees. Referees are contacted only if you are invited to an interview.",
        "All documents in PDF format, quoting the vacancy number shown on the advert."]),
    application_procedure=steps([
        "Read the advert on the Leiden University careers site and prepare the documents listed above as PDF files.",
        "Use the Apply now button on the advert and submit your documents, quoting the vacancy number, by 15 January 2027. Late applications are not considered.",
        "Interviews are held online in January 2027 and include a job talk.",
        LEIDEN_SEARCH]),
    important_dates="- Application deadline: 15 January 2027\n- Interviews: online, in January 2027, with a job talk\n- Start date: flexible, no later than 1 September 2027 (earlier preferred)\n- Contract: one year, extendable by two years",
    language_details="An excellent command of English is required. Proficiency in Dutch is considered an asset.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-15", deadline_note="The advert says applications are possible up to and including 15 January 2027 and that late applications will not be considered.",
    verification_notes=("Role, split of duties, contract, salary, requirements, documents, deadline, interview timing and start date read on the official Leiden University vacancy page on 13 Dec 2026. "
                        "The advert does not mention visa sponsorship, so the listing says Not specified by the official source. The search-committee contact named on the advert is not repeated here."),
    meta_title="Postdoc, European Hard Security and Conflict | Leiden",
    meta_description="Leiden University ISGA, The Hague: postdoc in European hard security and conflict studies, up to 3 years. Deadline: 15 January 2027.",
    applicant_notes=bullets([
        "You can apply if your PhD is not yet completed but you are very close to defending your thesis.",
        "The contract is one year first, then two more years if performance is good and circumstances allow.",
        "Name two referees; they are contacted only if you are interviewed.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. You must live in the Netherlands or be willing to relocate, and visa sponsorship is not specified by the official source."),
        ("What is the salary?", LEIDEN_SAL + "."),
        ("What is the deadline?", "15 January 2027. The advert says late applications will not be considered."),
        ("Do I need to have finished my PhD?", "You must hold the PhD at the time of appointment, or be very close to defending your thesis."),
        ("How long is the contract?", "One year at first, with the possibility of a 24-month extension, so up to three years."),
        ("How do I apply?", "Use the Apply now button on the Leiden University careers advert and upload the documents as PDF files."),
    ])))

# ================================================================== UTRECHT
UU = "https://www.uu.nl/en/organisation/working-at-utrecht-university/jobs/"
UU_INFO = "Utrecht University is a public research university in Utrecht, the Netherlands."

URL = UU + "assistant-professor-in-economics-tenure-track"
UU_SAL1 = "EUR 4,925 to EUR 6,682 gross per month for a 38-hour week (scale 11 of the Dutch universities collective labour agreement), plus 8% holiday pay and 8.3% year-end bonus"
items.append(base(
    kind="job", slug="utrecht-university-assistant-professor-economics-tenure-track-use",
    title="Assistant Professor in Economics (Tenure Track), Utrecht University School of Economics",
    organization="Utrecht University, Utrecht University School of Economics (U.S.E.)", organization_type="university", country_code="NL", city="Utrecht",
    job_category="faculty", qualification="phd", experience_level="early", employment_types=["full_time", "part_time"],
    salary_text=UU_SAL1, salary_verified=1,
    summary=("Utrecht University School of Economics is hiring a tenure-track assistant professor in economics, open to any field. 28 to 40 hours a week, "
             "EUR 4,925 to 6,682 a month. A 12-month contract becomes permanent after a positive evaluation. Apply by 16 January 2027."),
    overview=("Utrecht University School of Economics (U.S.E.) invites applications for a tenure-track Assistant Professor position in Economics, embedded in the Economics Section. "
              "Candidates from any field of economics are welcome. You build your own research agenda, publish in leading international journals and attract external funding, and teach and supervise students in the bachelor, master and research master programmes.\n\n"
              "As assistant professor you conduct high-quality research, build your research profile and apply for external funding, teach and develop courses, supervise theses and over time PhD candidates, and contribute to the academic community through seminars and collaboration.\n\n"
              "The position is for 12 months. After a positive evaluation it is made permanent, on a career track towards Associate Professor. The working week is 28 to 40 hours."),
    organization_info=UU_INFO + " U.S.E. is part of its Faculty of Law, Economics and Governance.",
    eligibility=bullets([
        "A PhD, or being close to finishing your degree, in economics or a related field.",
        "Potential for excellence in research, targeting publications in top international peer-reviewed economics journals.",
        "Prior teaching experience and the ability to inspire students from undergraduate to graduate level.",
        "Excellent communication and management skills.",
        "An excellent command of spoken and written English. Knowledge of Dutch is an asset but not a requirement, and the advert expects you to learn Dutch with support.",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents="Curriculum vitae, letter of motivation, job market paper, contact details for two referees, and research and teaching statements, sent through the Apply now button.",
    application_procedure=steps([
        "Read the advert on the Utrecht University jobs site.",
        "Press Apply now and send your curriculum vitae, letter of motivation, job market paper, contact details for two referees, and research and teaching statements.",
        "Apply by 16 January 2027.",
        "Knowledge security screening can be part of the selection procedure for academic staff, according to the advert."]),
    important_dates="- Application deadline: 16 January 2027\n- Contract: 12 months, made permanent after a positive evaluation\n- Hours: 28 to 40 a week",
    language_details="An excellent command of spoken and written English is required. Dutch is an asset and you are expected to learn it.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-16", deadline_note="The advert gives 16 January 2027 as the application deadline.",
    verification_notes=("Role, duties, qualifications, contract, hours, salary, documents and deadline read on the official Utrecht University vacancy page on 13 Dec 2026. "
                        "The advert does not mention visa sponsorship. The department contact's email address printed on the advert is not repeated here."),
    meta_title="Assistant Professor in Economics (Tenure Track) | Utrecht",
    meta_description="Utrecht University School of Economics tenure-track assistant professor, EUR 4,925 to 6,682 a month. Deadline: 16 January 2027.",
    applicant_notes=bullets([
        "A job market paper is part of the application, so prepare it before you apply.",
        "The advert welcomes candidates from all fields of economics.",
        "You are expected to learn Dutch, with support from the School.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Visa sponsorship is not specified by the official source."),
        ("What is the salary?", UU_SAL1 + "."),
        ("What is the deadline?", "16 January 2027."),
        ("Is a PhD required?", "A PhD, or being close to finishing your degree, in economics or a related field."),
        ("Do I need to speak Dutch?", "No. The advert says Dutch is an asset but not a requirement, and you are expected to learn it."),
        ("Is this a permanent post?", "It starts as a 12-month position and is made permanent after a positive evaluation."),
    ])))

URL = UU + "postdoctoral-researcher-in-transnational-retirement-across-portugal-and-brazil"
UU_SAL2 = "EUR 3,706 to EUR 4,599 gross per month for a 38-hour week (scale 10.0 to 10.4), plus 8% holiday pay and 8.3% year-end bonus"
items.append(base(
    kind="job", slug="utrecht-university-postdoctoral-researcher-transnational-retirement-portugal-brazil",
    title="Postdoctoral Researcher in Transnational Retirement across Portugal and Brazil, Utrecht University",
    organization="Utrecht University, Faculty of Geosciences", organization_type="university", country_code="NL", city="Utrecht",
    job_category="postdoc", qualification="phd", experience_level="early", employment_types=["full_time"],
    salary_text=UU_SAL2, salary_verified=1,
    summary=("Utrecht University's Faculty of Geosciences is hiring a postdoctoral researcher for the ERC-funded RETIREWEL project on transnational retirement between Portugal and Brazil. "
             "One year, extendable by one year. Apply by 30 January 2027."),
    overview=("Utrecht University invites applications for a postdoctoral researcher at the Faculty of Geosciences to investigate transnational retirement trajectories between Portugal and Brazil. "
              "The postdoc is part of the ERC-funded project RETIREWEL, a comparative qualitative study of the welfare state, family care networks and the retirement industry, led by Dr Dora Sampaio in the Department of Human Geography and Spatial Planning.\n\n"
              "You develop and carry out a research and fieldwork plan with the lead researcher, set up and carry out in-depth qualitative fieldwork in Portugal and Brazil, publish findings in international peer-reviewed journals, and take part in team meetings, project events, workshops and conferences. "
              "The team studies three migration corridors: Portugal to Brazil, Netherlands to Turkey, and UK to India.\n\n"
              "The contract is 1.0 FTE for one year, with the possibility of a one-year extension after a positive evaluation. The post requires residence in the Netherlands, preferably in or near Utrecht, except during fieldwork abroad."),
    organization_info=UU_INFO + " The Faculty of Geosciences studies the Earth and society's use of it, with a focus on sustainability and innovation.",
    eligibility=bullets([
        "A completed PhD (or one completed by the start date) in geography, anthropology, sociology, or an interdisciplinary field such as development or migration studies.",
        "Demonstrated experience of qualitative and ethnographic research, shown in a PhD thesis and published journal articles.",
        "Strong analytical and writing skills and a publication record appropriate to your career stage.",
        "Experience of in-depth qualitative and/or ethnographic fieldwork in Brazil and/or Portugal on migration, transnationalism, ageing and/or the life course.",
        "An excellent command of written and spoken English and Portuguese.",
        "Residence in the Netherlands, preferably in or near Utrecht, except during fieldwork abroad.",
        "Experience with visual, digital or creative methods is desirable."]),
    required_documents="Not specified by the official source on the page text. The advert says to send the required documents through the Apply now button.",
    application_procedure=steps([
        "Read the advert on the Utrecht University jobs site.",
        "Press Apply now and send the required documents by 30 January 2027.",
        "The advert says international candidates who need a visa or work permit for the Netherlands need at least four months' processing time after selection and acceptance, arranged with help from the university's International Service Desk.",
        "The advert says finding appropriate housing in or near Utrecht is your own responsibility, although the International Service Desk may be able to advise."]),
    important_dates="- Application deadline: 30 January 2027\n- Contract: 1.0 FTE for one year, extendable by one year after a positive evaluation\n- Visa or work permit: at least four months' processing after selection and acceptance (as printed on the advert)",
    language_details="An excellent command of written and spoken English and Portuguese is required.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-30", deadline_note="The advert gives 30 January 2027 as the application deadline.",
    verification_notes=("Role, duties, qualifications, contract, hours, salary, residence requirement, visa processing note and deadline read on the official Utrecht University vacancy page on 13 Dec 2026. "
                        "The advert does not list the documents by name."),
    meta_title="Postdoc, Transnational Retirement Portugal-Brazil | Utrecht",
    meta_description="Utrecht University ERC RETIREWEL postdoc on transnational retirement, Portugal and Brazil, EUR 3,706 to 4,599. Deadline: 30 January 2027.",
    applicant_notes=bullets([
        "Both English and Portuguese must be excellent.",
        "The post requires residence in the Netherlands, except during fieldwork in Portugal and Brazil.",
        "If you need a Dutch visa or work permit, allow at least four months after selection and acceptance.",
        "The contract is one year, and the extension to a second year follows a positive evaluation."]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. It says candidates who need a Dutch visa or work permit need at least four months of processing time after selection, arranged with the International Service Desk."),
        ("What is the salary?", UU_SAL2 + "."),
        ("What is the deadline?", "30 January 2027."),
        ("Do I need Portuguese?", "Yes. The advert asks for an excellent command of written and spoken English and Portuguese."),
        ("How long is the contract?", "One year at 1.0 FTE, with the possibility of a one-year extension after a positive evaluation."),
        ("Do I have to live in the Netherlands?", "Yes, preferably in or near Utrecht, except during the fieldwork period abroad."),
    ])))

# ================================================================== GRONINGEN
RUG = "https://werkenbij.rug.nl/vacature/"
RUG_INFO = "The University of Groningen is a public research university in Groningen, the Netherlands. This post is in its Faculty of Science and Engineering."
RUG_STEPS = ("The advert describes the steps as: you apply online and receive an email confirmation; the selection committee assesses applications; a first interview online or on location; "
             "possibly a second interview with an assessment or guest lecture; and a terms-of-employment meeting after a positive interview.")

# ---- PhD in Responsible AI
URL = RUG + "phd-position-in-responsible-ai-2649/"
RUG_PHD_SAL = "EUR 3,204 to EUR 4,051 gross per month for a full-time contract, according to the Dutch universities collective labour agreement"
items.append(base(
    kind="job", slug="university-of-groningen-phd-position-responsible-ai-2649",
    title="PhD Position in Responsible AI, University of Groningen (4 Years, Fully Funded)",
    organization="University of Groningen, Faculty of Science and Engineering", organization_type="university", country_code="NL", city="Groningen",
    job_category="other", qualification="masters", experience_level="fresh", employment_types=["full_time", "part_time"],
    salary_text=RUG_PHD_SAL, salary_verified=1,
    summary=("The University of Groningen offers a fully funded four-year PhD position in Responsible AI in the Multi-Agent Systems Group (0.8 to 1 FTE). "
             "EUR 3,204 to 4,051 a month. Apply by 15 January 2027."),
    overview=("The University of Groningen invites applications for a fully funded 4-year PhD position in Responsible AI, focusing on the development, evaluation and governance of AI systems that are fair, transparent, accountable and aligned with human values.\n\n"
              "You conduct independent research on a topic in Responsible AI that is shaped together with you. Possible directions include algorithmic fairness, explainable AI, human-AI interaction and collaboration, and human oversight and governance of AI systems, particularly in high-risk decision-making settings. "
              "The approach can be mainly empirical, theoretical or a combination. You join the Multi-Agent Systems Group in the Artificial Intelligence Department, working under the supervision of Dr Jakob Schoeffer.\n\n"
              "The contract is fixed-term. It is first offered for one year with the option of renewal for another three years, depending on sufficient progress in the first year. The position is 0.8 to 1 FTE, and PhD candidates spend about 10% of their working hours on teaching."),
    organization_info=RUG_INFO,
    eligibility=bullets([
        "A Master's degree (completed or near completion) in artificial intelligence, computational cognitive science, human-computer interaction, computer science, information systems or another relevant field.",
        "A keen interest in interdisciplinary research in Responsible AI.",
        "Very good programming skills, preferably in Python.",
        "Very good statistics and machine learning skills.",
        "First experience of designing and running behavioural experiments is desirable for empirical projects.",
        "Very good written and spoken English.",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents=bullets([
        "Letter of motivation.",
        "CV including contact details for at least two academic referees.",
        "Transcripts or an overview of grades from your Bachelor's and Master's degrees.",
        "Optional: other relevant documents such as a research statement, awards or publications."]),
    application_procedure=steps([
        "Read the advert on the University of Groningen jobs site.",
        "Press Apply now and attach the documents listed above before 15 January 2027, 23:59 Dutch local time.",
        RUG_STEPS]),
    important_dates="- Application deadline: 15 January 2027, 23:59 Dutch local time\n- Contract: one year, with renewal for three more years depending on progress\n- Start date: Not specified by the official source",
    language_details="Very good written and verbal English is required.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-15", deadline_note="The advert says apply no later than 15 January 2027, 23:59 Dutch local time.",
    verification_notes=("Duties, requirements, contract, FTE, salary, documents, group and deadline read on the official University of Groningen vacancy page (English) on 13 Dec 2026. "
                        "The page does not give a start date or visa information."),
    meta_title="PhD Position in Responsible AI | University of Groningen",
    meta_description="Fully funded 4-year PhD in Responsible AI at the University of Groningen, EUR 3,204 to 4,051 a month. Deadline: 15 January 2027.",
    applicant_notes=bullets([
        "Include transcripts from your Bachelor's and Master's degrees and two academic referees on your CV.",
        "The first contract is one year; the next three depend on progress in that year.",
        "About 10% of working time goes to teaching.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Visa sponsorship is not specified by the official source."),
        ("What is the salary?", RUG_PHD_SAL + "."),
        ("What is the deadline?", "15 January 2027, 23:59 Dutch local time."),
        ("Do I need a Master's degree?", "Yes, completed or near completion, in AI, computational cognitive science, HCI, computer science, information systems or a relevant field."),
        ("How long is the contract?", "Four years in total: one year first, then three more depending on progress."),
        ("How do I apply?", "Press Apply now on the University of Groningen advert and attach your motivation letter, CV with two academic referees and degree transcripts."),
    ])))

# ---- Tenure-track Assistant Professor, Physics of Nanodevices
URL = RUG + "tenure-track-assistant-professor-physics-of-nanodevices-2616/"
RUG_TT_SAL = "EUR 4,925 to EUR 7,573 gross per month for a full-time contract, according to the Dutch universities collective labour agreement"
items.append(base(
    kind="job", slug="university-of-groningen-tenure-track-assistant-professor-physics-of-nanodevices-2616",
    title="Tenure Track Assistant Professor in Physics of Nanodevices, University of Groningen",
    organization="University of Groningen, Zernike Institute for Advanced Materials (Faculty of Science and Engineering)", organization_type="university", country_code="NL", city="Groningen",
    job_category="faculty", qualification="phd", experience_level="early", employment_types=["full_time", "part_time"],
    salary_text=RUG_TT_SAL, salary_verified=1,
    summary=("The University of Groningen's Zernike Institute is hiring a tenure-track assistant professor in the physics of nanodevices (quantum materials, spin transport, graphene). "
             "EUR 4,925 to 7,573 a month. Apply by 31 January 2027."),
    overview=("The University of Groningen is hiring a Tenure Track Assistant Professor in the Physics of Nanodevices, embedded in the Zernike Institute for Advanced Materials. "
              "The post is meant to advance the institute's ability to tackle next-generation challenges in quantum materials and nanodevices. Example areas on the advert include magnon spin transport in 3D and 2D ferro- and antiferromagnets, electronic spin transport and control in graphene and related 2D materials, proximity-induced magnetism and spin-orbit coupling in van der Waals multilayers, and spin-charge coupling in nanoscale chiral materials. The advert says these themes are examples and that candidates whose research extends them are welcome.\n\n"
              "The position is 0.8 to 1 FTE (part-time of 0.9 or 0.8 FTE is possible). The advert describes promotion to Assistant Professor level 1 with a permanent contract after one to three years, a perspective for promotion to Associate Professor after five years, and a Full Professor assessment after another five years.\n\n"
              "New staff are expected to obtain the Dutch University Teaching Qualification (BKO) within three years, if they do not already hold it, and to learn Dutch to level B1 within two years if they do not already speak it."),
    organization_info=RUG_INFO + " The Zernike Institute studies functional materials with researchers from physics, chemistry and biomolecular sciences.",
    eligibility=bullets([
        "A PhD in Physics, Applied Physics or a related field and at least two years of relevant work experience.",
        "Excellent research qualities shown by a record in international peer-reviewed journals and conference proceedings, and a research statement.",
        "A good teaching track record appropriate to your career stage.",
        "Preferably two years of experience outside the Netherlands (during your PhD, postdoc or equivalent), and a relevant international network.",
        "The potential to win substantial external research grants.",
        "Good command of spoken and written English.",
        "A University Teaching Qualification (BKO), or obtaining it within three years; learning Dutch to level B1 within two years if you do not speak it.",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents=bullets([
        "A cover letter describing your motivation and qualifications for the position.",
        "A curriculum vitae including a list of publications, a description of your teaching experience, and a list with names and contact details of references."]),
    application_procedure=steps([
        "Read the advert on the University of Groningen jobs site.",
        "Press Apply now and attach a cover letter and your CV (with publications, teaching experience and references) before 31 January 2027, 23:59 Dutch local time.",
        RUG_STEPS]),
    important_dates="- Application deadline: 31 January 2027, 23:59 Dutch local time\n- Promotion to Assistant Professor level 1 with a permanent contract: after 1 to 3 years (as described on the advert)\n- Start date: Not specified by the official source",
    language_details="Good command of spoken and written English. Dutch to level B1 within two years if you do not already speak it.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-31", deadline_note="The advert says apply no later than 31 January 2027, 23:59 Dutch local time.",
    verification_notes=("Themes, requirements, salary range, FTE, career path, documents and deadline read on the official University of Groningen vacancy page (English) on 13 Dec 2026. "
                        "The page does not give a start date or visa information."),
    meta_title="Tenure Track Asst Professor, Nanodevices | Groningen",
    meta_description="University of Groningen Zernike Institute tenure-track assistant professor in nanodevices, EUR 4,925 to 7,573. Deadline: 31 January 2027.",
    applicant_notes=bullets([
        "Two years of relevant work experience after your PhD are required.",
        "The advert says exact overlap with a Zernike staff member's research line is not desirable.",
        "Plan to obtain the Dutch teaching qualification (BKO) and learn Dutch to B1.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Visa sponsorship is not specified by the official source."),
        ("What is the salary?", RUG_TT_SAL + "."),
        ("What is the deadline?", "31 January 2027, 23:59 Dutch local time."),
        ("Is a PhD required?", "Yes, in Physics, Applied Physics or a related field, plus at least two years of relevant work experience."),
        ("Do I need to speak Dutch?", "Not at the start. The advert expects new staff who do not speak Dutch to reach level B1 within two years."),
        ("Is this a permanent post?", "It is a tenure-track post. The advert describes promotion to Assistant Professor level 1 with a permanent contract after one to three years."),
    ])))

# ---- Postdoc AI-assisted molecular simulations
URL = RUG + "postdoc-in-artificial-intelligence-assisted-molecular-simulations-2633/"
RUG_PD_SAL = "EUR 4,251 to EUR 4,763 gross per month for a full-time contract, according to the Dutch universities collective labour agreement"
items.append(base(
    kind="job", slug="university-of-groningen-postdoc-ai-assisted-molecular-simulations-2633",
    title="Postdoc in Artificial Intelligence-Assisted Molecular Simulations, University of Groningen",
    organization="University of Groningen, Faculty of Science and Engineering", organization_type="university", country_code="NL", city="Groningen",
    job_category="postdoc", qualification="phd", experience_level="early", employment_types=["full_time"],
    salary_text=RUG_PD_SAL, salary_verified=1,
    summary=("The University of Groningen is hiring a postdoc to build agentic AI systems that run molecular simulation workflows, with industrial partners. "
             "1.0 FTE for one year, extendable by a second. EUR 4,251 to 4,763 a month. Apply by 28 February 2027."),
    overview=("The University of Groningen is hiring a postdoc in AI-assisted molecular simulations. The advert explains that modern AI tools are speeding up science and that molecular simulations can benefit from LLM agents that automate execution, monitoring and analysis.\n\n"
              "The project aims to develop agentic AI systems for complex molecular simulation workflows, working with industrial collaboration partners. "
              "The postdoc is expected to develop strategies for training-data generation and augmentation, language model fine-tuning and user interface development, and to build an agentic AI system with an LLM as its core component.\n\n"
              "The appointment is temporary, 1.0 FTE, for one year with the option to extend for a second year. The salary scale on the advert is EUR 4,251 to EUR 4,763 gross per month."),
    organization_info=RUG_INFO,
    eligibility=bullets([
        "A PhD degree in computational molecular sciences.",
        "Knowledge of quantum chemistry simulations and of molecular dynamics simulations.",
        "Knowledge of machine learning and experience with agentic AI systems.",
        "Advanced programming skills and experience with scientific software development.",
        "Excellent written and spoken English and excellent communication skills.",
        "Enthusiasm and initiative for creative research in an interdisciplinary setting.",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents=bullets([
        "Cover letter.",
        "List of publications.",
        "Name and email address of two professional references."]),
    application_procedure=steps([
        "Read the advert on the University of Groningen jobs site.",
        "Press Apply now and attach the cover letter, publication list and two professional references before 28 February 2027, 23:59 Dutch local time.",
        RUG_STEPS]),
    important_dates="- Application deadline: 28 February 2027, 23:59 Dutch local time\n- Contract: 1.0 FTE for one year, with the option of a second year\n- Start date: Not specified by the official source",
    language_details="Excellent knowledge of written and spoken English is required.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-02-28", deadline_note="The advert says apply no later than 28 February 2027, 23:59 Dutch local time.",
    verification_notes=("Project, requirements, contract, salary range, documents and deadline read on the official University of Groningen vacancy page (English) on 13 Dec 2026. "
                        "The page does not give a start date or visa information."),
    meta_title="Postdoc, AI-Assisted Molecular Simulations | Groningen",
    meta_description="University of Groningen postdoc building agentic AI for molecular simulations, EUR 4,251 to 4,763 a month. Deadline: 28 February 2027.",
    applicant_notes=bullets([
        "The role is about LLM-based agentic systems for molecular simulation, so show both simulation and machine learning experience.",
        "The first contract is one year; a second year is an option.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Visa sponsorship is not specified by the official source."),
        ("What is the salary?", RUG_PD_SAL + "."),
        ("What is the deadline?", "28 February 2027, 23:59 Dutch local time."),
        ("Is a PhD required?", "Yes, in computational molecular sciences."),
        ("How long is the contract?", "1.0 FTE for one year, with the option to extend for a second year."),
        ("How do I apply?", "Press Apply now on the University of Groningen advert and attach a cover letter, publication list and two professional references."),
    ])))

# ---- Postdoc epidemiological modelling
URL = RUG + "postdoctoral-researcher-epidemiological-modelling-for-climate-resilient-and-health-conscious-cities-2705/"
items.append(base(
    kind="job", slug="university-of-groningen-postdoc-epidemiological-modelling-climate-resilient-cities-2705",
    title="Postdoctoral Researcher in Epidemiological Modelling for Climate-Resilient Cities, University of Groningen",
    organization="University of Groningen, GELIFES (Faculty of Science and Engineering)", organization_type="university", country_code="NL", city="Groningen",
    job_category="postdoc", qualification="phd", experience_level="early", employment_types=["full_time", "part_time"],
    salary_text=RUG_PD_SAL, salary_verified=1,
    summary=("The University of Groningen is hiring a postdoc to model mosquito-borne disease risk in cities for the NWO-FAPESP UrbanHealthTwin digital twin project (Netherlands and Brazil). "
             "Two years, 0.8 to 1 FTE. Apply by 24 January 2027."),
    overview=("Cities worldwide are investing in blue-green infrastructure and nature-based solutions to cope with urban heat stress and flooding, but these can also create habitats for disease vectors. "
              "The UrbanHealthTwin project, an international NWO-FAPESP collaboration between the Netherlands and Brazil, develops digital twin approaches for climate-resilient and health-conscious urban planning.\n\n"
              "As postdoctoral researcher you lead the epidemiological modelling component in the Rotterdam context, studying how climate change and urban adaptation strategies may change the risk of mosquito-borne diseases in cities. "
              "You develop and apply agent-based models and combine multiple data sources to produce spatially explicit assessments of epidemiological risk, and you contribute to the wider digital twin platform. "
              "You work with an interdisciplinary team and with project partners in the Netherlands and Brazil.\n\n"
              "You join the Virus Ecology and Evolution group at the Groningen Institute for Evolutionary Life Sciences (GELIFES). The contract is fixed-term for two years at 1.0 FTE, and the advert lists the position as 0.8 to 1 FTE."),
    organization_info=RUG_INFO + " GELIFES is an internationally oriented research institute for evolutionary life sciences.",
    eligibility=bullets([
        "A PhD in epidemiology or a related discipline, ideally with a focus on infectious or vector-borne diseases.",
        "Experience in epidemiological modelling and simulation, preferably spatially explicit or agent-based approaches.",
        "Strong programming skills in one or more languages, preferably including R.",
        "An interest in integrating diverse data sources, and in digital twins, geospatial modelling or urban health research (previous experience is an advantage).",
        "Enjoyment of working across disciplines with researchers, policymakers and stakeholders.",
        "Excellent written and spoken English.",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents="Cover letter (as listed on the advert). The advert does not list other documents by name.",
    application_procedure=steps([
        "Read the advert on the University of Groningen jobs site.",
        "Press Apply now and attach your cover letter before 24 January 2027, 23:59 Dutch local time.",
        RUG_STEPS]),
    important_dates="- Application deadline: 24 January 2027, 23:59 Dutch local time\n- Contract: fixed term of two years, 1.0 FTE\n- Start date: Not specified by the official source",
    language_details="Excellent written and spoken English is required.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-24", deadline_note="The advert says apply no later than 24 January 2027, 23:59 Dutch local time.",
    verification_notes=("Project, duties, requirements, contract, FTE, salary range, documents and deadline read on the official University of Groningen vacancy page (English) on 13 Dec 2026. "
                        "The page does not give a start date or visa information."),
    meta_title="Postdoc, Epidemiological Modelling for Cities | Groningen",
    meta_description="University of Groningen postdoc on mosquito-borne disease risk in climate-resilient cities, 2 years. Deadline: 24 January 2027.",
    applicant_notes=bullets([
        "The role leads the epidemiological modelling in the Rotterdam context of the UrbanHealthTwin project.",
        "Agent-based modelling and R programming experience are preferred.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Visa sponsorship is not specified by the official source."),
        ("What is the salary?", RUG_PD_SAL + "."),
        ("What is the deadline?", "24 January 2027, 23:59 Dutch local time."),
        ("Is a PhD required?", "Yes, in epidemiology or a related discipline, ideally on infectious or vector-borne diseases."),
        ("How long is the contract?", "A fixed-term contract of two years at 1.0 FTE."),
        ("What will I work on?", "Agent-based models of mosquito-borne disease risk in cities, and the wider digital twin platform of the UrbanHealthTwin project."),
    ])))

# ---- Postdoc proto-Milky Way
URL = RUG + "postdoctoral-position-constraining-the-proto-milky-way-using-observations-and-cosmological-modeling-2626/"
RUG_PD2_SAL = "EUR 4,251 to EUR 5,760 gross per month for a full-time contract, according to the Dutch universities collective labour agreement"
items.append(base(
    kind="job", slug="university-of-groningen-postdoc-constraining-the-proto-milky-way-2626",
    title="Postdoctoral Position: Constraining the Proto-Milky Way, University of Groningen (Kapteyn Institute)",
    organization="University of Groningen, Kapteyn Astronomical Institute (Faculty of Science and Engineering)", organization_type="university", country_code="NL", city="Groningen",
    job_category="postdoc", qualification="phd", experience_level="early", employment_types=["full_time"],
    salary_text=RUG_PD2_SAL, salary_verified=1,
    summary=("The Kapteyn Astronomical Institute is hiring a postdoc for the ERC EARLYMW project to compare metal-poor star observations with cosmological simulations. "
             "Two years, extendable by one. EUR 4,251 to 5,760 a month. Apply by 21 January 2027."),
    overview=("The ERC EARLYMW project at the Kapteyn Astronomical Institute studies the most metal-poor stellar populations of our Galaxy to learn about the very early history of galaxies at small scales. "
              "This postdoctoral project builds on spectroscopic observations of very metal-poor stars, including the massively multiplexed WEAVE and 4MOST Galactic Archaeology surveys, and compares them with predictions from available cosmological simulations. "
              "It focuses on early chemical enrichment in the different structures of the present-day Galaxy and the role of yield sets, the initial mass function and binaries.\n\n"
              "The supervisor named on the advert is Prof Else Starkenburg. The contract is fixed-term for two years at 1.0 FTE, with a possible extension of one year. The Kapteyn Institute is part of the Netherlands Research School for Astronomy (NOVA).\n\n"
              "A successful candidate must hold a PhD in a relevant field by the starting date. Experience with cosmological simulations, Galactic archaeology or near-field cosmology is a clear asset."),
    organization_info=RUG_INFO + " The Kapteyn Astronomical Institute is part of the Netherlands Research School for Astronomy (NOVA).",
    eligibility=bullets([
        "A PhD degree in a relevant field by the starting date of the position.",
        "Previous research experience, technical skills and a publication record, which are important selection criteria.",
        "Experience with cosmological simulations, Galactic archaeology or near-field cosmology is a clear asset.",
        "A motivated and dynamic researcher keen to join an internationally oriented institute.",
        "The advert gives no nationality restriction. Visa and work-permit sponsorship: " + VISA]),
    required_documents=bullets([
        "Cover letter (up to 2 pages) addressed to the supervisor, including the name and contact information of 3 referees.",
        "Statement of research experience and interests (up to 3 pages).",
        "CV (up to 4 pages).",
        "Publication list (up to 2 pages) highlighting 2 papers that are most relevant, with a short motivation.",
        "Upload everything as a single PDF file of up to 11 pages in total, in the order above."]),
    application_procedure=steps([
        "Read the advert on the University of Groningen jobs site.",
        "Press Apply now and upload one PDF (up to 11 pages) with your cover letter, research statement, CV and publication list before 21 January 2027, 23:59 Dutch local time.",
        RUG_STEPS]),
    important_dates="- Application deadline: 21 January 2027, 23:59 Dutch local time\n- Short-list interviews: planned from February (the page prints the year as 2026, which looks like a typo)\n- Contract: fixed term of two years, with a possible extension of one year",
    language_details="Not specified by the official source. The advert and application are in English.",
    official_source_url=URL, application_url=URL,
    deadline_date="2027-01-21", deadline_note="The advert says apply no later than 21 January 2027, 23:59 Dutch local time.",
    verification_notes=("Project, requirements, contract, salary range, documents and deadline read on the official University of Groningen vacancy page (English) on 13 Dec 2026. "
                        "The page's short-list interview line prints February 2026, which conflicts with the 2027 deadline, so the year is not relied on. The page gives no start date or visa information."),
    meta_title="Postdoc, Constraining the Proto-Milky Way | Groningen",
    meta_description="Kapteyn Institute postdoc on early Milky Way chemical enrichment (ERC EARLYMW), EUR 4,251 to 5,760. Deadline: 21 January 2027.",
    applicant_notes=bullets([
        "Follow the page limits exactly: 2-page cover letter, 3-page research statement, 4-page CV, 2-page publication list, 11 pages in one PDF.",
        "Name three referees in the cover letter.",
        "Visa and work-permit sponsorship: " + VISA]),
    faq=faq([
        ("Can Pakistani applicants apply?", "The advert does not restrict applications by nationality. Visa sponsorship is not specified by the official source."),
        ("What is the salary?", RUG_PD2_SAL + "."),
        ("What is the deadline?", "21 January 2027, 23:59 Dutch local time."),
        ("Is a PhD required?", "Yes, in a relevant field by the starting date."),
        ("How long is the contract?", "A fixed-term contract of two years with a possible extension of one year."),
        ("How do I apply?", "Upload a single PDF of up to 11 pages with the cover letter, research statement, CV and publication list through Apply now."),
    ])))

out = pathlib.Path(__file__).with_name("batch06.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
