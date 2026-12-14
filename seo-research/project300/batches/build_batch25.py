#!/usr/bin/env python3
"""Batch 25: five standing student internship programmes (ILO, Max Planck CS institutes, MPI CBS, SCK CEN, CRG)
read on official pages on 13 Dec 2026.
Run: python3 build_batch25.py -> writes batch25.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, schol, intern, VISA

items = []

# ================================================================ ILO
items.append(intern(
    slug="ilo-internship-programme-graduate-students-roster-calls",
    url="https://jobs.ilo.org/content/Internships/?locale=en_GB",
    title="ILO Internship Programme: Roster Calls for Graduate Students and Recent Graduates (Three to Six Months)",
    org="International Labour Organization (ILO)", otype="other", cc="CH", city="Geneva",
    salary="If you are not supported by an institution (university, government or other), the ILO pays a stipend to cover basic subsistence costs. The amount is not stated on the programme page.",
    salary_verified=0,
    summary="The ILO runs internships of three to six months for graduate students and recent graduates through a roster call that opens twice a year, normally in April and October. Internships can start on the 1st or 15th of any month.",
    overview=("The International Labour Organization's Internship Programme offers high-calibre graduate and postgraduate students and recently graduated candidates hands-on experience in fields related to the ILO's mandate. The aim, in the ILO's words, is to give interns exposure to the ILO's daily work over a three to six month period. Applicants must be enrolled in the last year of a graduate degree (Master or equivalent) or a higher degree programme relevant to the ILO's work, or have completed such a programme in the year before applying. A working knowledge of English, French or Spanish is required and there is no age limit.\n\n"
              "The ILO opens its Internship Roster, which is a call for applications, twice a year, normally in April and October. When the application period closes, the profiles of eligible candidates are made available to departments that are looking for interns in that roster period, so internships can start on the 1st or 15th of any month throughout the year. You may submit only three applications per recruitment advertisement period.\n\n"
              "The ILO states that travel, passport, visa, insurance cover for illness and accidents, accommodation and living expenses are the sole responsibility of the intern or the sponsoring institution. If you are not supported by a university, government or another institution, the ILO pays a stipend for basic subsistence costs, but the amount is not on the programme page. Close relatives of serving ILO officials, and people who have already worked at the ILO or taken part in its internship programme, are not eligible. The programme page does not list duty stations or the dates of the current roster."),
    orginfo="The International Labour Organization is the United Nations agency for labour and employment, headquartered in Geneva, Switzerland.",
    elig=["You must be enrolled in the last year of a graduate degree (Master or equivalent) or a higher degree programme relevant to the ILO's work, or have completed one in the year before you apply.",
          "You need a working knowledge of at least one ILO working language: English, French or Spanish.",
          "There is no age limit.",
          "Close relatives of serving ILO officials, and anyone who has worked at the ILO or already completed its internship programme, are not eligible.",
          "You may submit only three applications per recruitment advertisement period.",
          "Nationality: the page names no restriction. Visa sponsorship: the intern or sponsoring institution is responsible for visa costs; other visa support is not specified by the official source."],
    docs="Not specified by the official source on the programme page; applicants apply through the ILO Jobs site and the page links to a tips-for-applicants document.",
    how=["Wait for the Internship Roster call, which opens twice a year, normally in April and October.",
         "Create a profile on the ILO Jobs site and apply within the roster period; apply to no more than three internship opportunities.",
         "Your profile is made available to ILO departments seeking interns for that roster period if you are eligible.",
         "If a department selects you, the internship starts on the 1st or 15th of a month and lasts three to six months."],
    dates="- Internship Roster call: twice a year, normally April and October\n- Internship start dates: the 1st or 15th of any month\n- Duration: three to six months\n- The page gives no dates for the current roster",
    lang="A working knowledge of at least one of the ILO's working languages (English, French or Spanish).",
    dnote="Rolling in the sense that the ILO opens the roster call twice a year (normally April and October); the page shows no current closing date, so check the ILO Jobs site for the open call.",
    notes="Eligibility, duration, roster timing, costs and stipend wording read on the official ILO Jobs Internship Programme page on 13 Dec 2026. The ILO's main website returned 403 to automated reading, so duty stations, the stipend amount and the dates of the current roster are not stated.",
    mt="ILO Internship Programme | Roster Calls Twice a Year",
    md="ILO internships of three to six months for graduate students and recent graduates, with roster calls twice a year, normally April and October.",
    tips=["Prepare in March and September, because the roster call normally opens in April and October.",
          "You can apply for only three opportunities per call, so pick the roles that match your degree.",
          "Plan your own funding: travel, visa, insurance and accommodation are your responsibility, and the stipend is paid only if no institution supports you.",
          "Apply in your last year of a master's or within a year of completing it; undergraduates are not covered by the page."],
    qa=[("When can I apply to the ILO internship programme?", "The ILO opens its Internship Roster twice a year, normally in April and October; the page shows no current closing date."),
        ("Who is eligible?", "Students in the last year of a graduate degree or a higher degree programme relevant to the ILO's work, or those who completed one in the year before applying."),
        ("How long is the internship?", "Three to six months, starting on the 1st or 15th of any month."),
        ("Does the ILO pay interns?", "If you are not supported by an institution, the ILO pays a stipend for basic subsistence costs; the amount is not stated on the page."),
        ("Do I need French?", "No. A working knowledge of English, French or Spanish is enough."),
        ("How many applications can I submit?", "Only three per recruitment advertisement period.")],
    cycle="The roster call opens twice a year, normally in April and October."))

# ================================================================ Max Planck CS institutes
items.append(intern(
    slug="max-planck-institutes-computer-science-research-internships-saarbruecken-kaiserslautern-bochum",
    url="https://www.cis.mpg.de/internships/",
    app_url="https://apply.cis.mpg.de/register/internship",
    title="Max Planck Institutes in Computer Science Research Internships (Saarbrücken, Kaiserslautern, Bochum): Fully Funded, 12 to 14 Weeks",
    org="Max Planck Institutes for Informatics, Software Systems, and Security and Privacy", otype="other", cc="DE", city="Saarbrücken",
    salary="All internships are fully funded: a monthly stipend plus housing and round-trip travel costs from your usual residence. The stipend amount is not stated on the page.",
    salary_verified=0,
    summary="Three Max Planck institutes for computer science take bachelor's, master's and doctoral students from anywhere in the world for fully funded research internships of 12 to 14 weeks. Summer starts needed an application by 1 November; other start dates have no fixed deadline.",
    overview=("The Max Planck Institutes for Informatics (Saarbrücken), Software Systems (Saarbrücken and Kaiserslautern) and Security and Privacy (Bochum) offer research internships in all areas of computer science. Internships are open to exceptional bachelor's, master's and doctoral students worldwide, as well as exceptional people from industry who want academic research experience, with a basic computer science background of roughly the first three years of a bachelor's programme by the start. Each intern works directly with a faculty mentor, and the project is agreed after selection. A typical internship lasts 12 to 14 weeks; longer ones are possible.\n\n"
              "All internships are described as fully funded: interns receive a monthly stipend, their housing cost is covered and so is round-trip travel from their usual place of residence. Applications are made online. For internships starting between May and August the deadline is 1 November of the previous year, with replies before 1 February; for internships starting in January to April or September to December there is no fixed deadline, applications should be made at least five months before the start, and applicants who hear nothing within four months should assume they were not selected.\n\n"
              "You need to provide a CV, transcripts, contact details for at least one reference and, optionally, a motivation letter. Professional fluency in English is required, but German is not. If you need a visa, the institutes provide the documents but you must apply through a German consulate in time; many internships of up to three months are exempt from visa fees, and you should ask about visa fee coverage after you are selected. Admissions are very competitive and the number of positions is limited."),
    orginfo="The Max Planck Institutes for Informatics, Software Systems, and Security and Privacy are research institutes of the Max Planck Society in Saarbrücken, Kaiserslautern and Bochum, Germany.",
    elig=["You must be an exceptional bachelor's, master's or doctoral student, or an exceptional person from industry, with a basic computer science background (roughly the first three years of a computer science bachelor's by the start).",
          "The page says internships are open to students worldwide and names no nationality restriction.",
          "You need professional fluency in English; German is not required.",
          "You are expected to have an excellent academic record regardless of its length.",
          "Interdisciplinary applicants are welcome, but the focus must be computer science."],
    docs=["Your CV.", "Your university transcripts (the form asks for a major GPA).", "Contact details for at least one reference (references are not requested in every case).", "Optional: a motivation letter, preferred mentors and preferred internship period."],
    how=["Apply online at apply.cis.mpg.de before the relevant deadline: 1 November for a May to August start, or at least five months before any other start.",
         "Research groups at the participating institutes review your application; you may be contacted for a phone interview.",
         "You are notified by email; for a summer start you should hear before 1 February, otherwise assume you were not selected.",
         "If selected, you are put in touch with a faculty mentor to agree dates and a project."],
    dates="- 1 November: application deadline for internships starting between May and August of the following year (1 November 2026 has passed for summer 2027)\n- 1 February: expected reply date for summer internships\n- Other start dates (January to April, September to December): no fixed deadline; apply at least five months before the start\n- Duration: typically 12 to 14 weeks",
    lang="Professional fluency in English is required; German is not required.",
    dnote="Rolling for starts outside the summer: there is no fixed deadline, but apply at least five months before your intended start. The 1 November 2026 deadline for a summer 2027 start has passed.",
    notes="Eligibility, funding, timing, application steps and visa guidance read on the official Max Planck Institutes in Computer Science internships page on 13 Dec 2026. The stipend amount and number of internships are not stated.",
    mt="Max Planck Computer Science Research Internships",
    md="Fully funded 12 to 14 week research internships at Max Planck institutes in Saarbrücken, Kaiserslautern and Bochum. Open to students worldwide.",
    tips=["The summer 2027 deadline (1 November 2026) has passed, so aim for a start from September 2027 and apply at least five months earlier.",
          "Use the form's major GPA field carefully: it is the average of the subjects in your degree area.",
          "You can propose a bachelor's or master's thesis project if your university and mentor agree; say so in the application comment.",
          "Do not email the institutes about visas until you are selected; the page asks you to wait.",
          "Prepare for a competitive process: positions are limited."],
    qa=[("Are the internships funded?", "Yes. The page says all internships are fully funded: a stipend, housing and round-trip travel are covered."),
        ("Who can apply?", "Exceptional bachelor's, master's and doctoral students worldwide with a basic computer science background, and exceptional people from industry."),
        ("What is the deadline?", "1 November of the previous year for May to August starts; no fixed deadline for other starts, but apply at least five months before."),
        ("Do I need German?", "No. Professional English is required instead."),
        ("How long is the internship?", "Typically 12 to 14 weeks; longer internships are possible."),
        ("Can Pakistani students apply?", "The page says internships are open to students worldwide and names no nationality restriction; a German visa may be needed.")],
    cycle="The summer call closes each 1 November; other start dates are accepted throughout the year."))

# ================================================================ MPI CBS
items.append(intern(
    slug="max-planck-institute-human-cognitive-brain-sciences-leipzig-student-internship",
    url="https://www.cbs.mpg.de/career/internships",
    title="Max Planck Institute for Human Cognitive and Brain Sciences Student Internship, Leipzig (8 to 12 Weeks, EUR 450 a Month)",
    org="Max Planck Institute for Human Cognitive and Brain Sciences (MPI CBS)", otype="other", cc="DE", city="Leipzig",
    salary="EUR 450 per month for a full-time internship (pro rata for part-time). No compensation if you receive a stipend from another source, such as Erasmus.",
    salary_verified=1,
    summary="The Max Planck Institute for Human Cognitive and Brain Sciences in Leipzig offers internships to bachelor's and master's students, including international students. Voluntary internships last 8 to 12 weeks and pay EUR 450 a month; you apply directly to a research group.",
    overview=("The Max Planck Institute for Human Cognitive and Brain Sciences in Leipzig offers internships to students of disciplines relevant to its research, such as neuroscience, psychology, linguistics, medicine, biology and physics; math or IT students may be considered when they have a specific interest in a project. Core computer skills are essential, because preparing, running and analysing experiments is computer based, and the working language is English. You must be enrolled in a bachelor's or master's programme at the time of the internship; people who already hold a master's degree are no longer eligible.\n\n"
              "The institute welcomes international students and says it helps with visa applications and finding accommodation in Leipzig. There are two kinds of internship: mandatory ones that your curriculum requires, which need a signed statement from your university about duration and conditions, and voluntary ones that you organise yourself, which last a minimum of 8 and a maximum of 12 weeks. A second voluntary internship in the Max Planck Society is not possible. Most interns come in the semester breaks, between August and mid-October and between February and mid-April.\n\n"
              "Interns receive EUR 450 a month for full-time work, pro rata for part-time, unless they receive a stipend from another source such as Erasmus. You apply directly to the research or method group or department where you want to work, sending a CV, letter of motivation, transcript of records, certificates and letters of recommendation if available, in English as one PDF. The page lists contact persons for each department and group but no central application portal or deadline."),
    orginfo="The Max Planck Institute for Human Cognitive and Brain Sciences is a research institute of the Max Planck Society in Leipzig, Germany.",
    elig=["You must be enrolled in a bachelor's or master's programme at the time of the internship; those who already hold a master's degree are not eligible.",
          "You should study a field related to the institute's work, most commonly neuroscience, psychology, linguistics, medicine, biology or physics; math or IT students are considered for specific projects.",
          "You need core computer skills; good English is an advantage and is the working language.",
          "International students are welcome, and the institute supports visa applications and finding accommodation.",
          "Voluntary internships last 8 to 12 weeks; if you already did an internship in the Max Planck Society you cannot do a second voluntary one.",
          "Mandatory internships need a signed statement from your university stating duration and conditions."],
    docs=["A CV.", "A letter of motivation.", "Your transcript of records.", "Certificates and letters of recommendation, if available.", "All documents in English and combined in one PDF file.",
          "For a mandatory internship: a signed statement from your university about its duration and conditions."],
    how=["Choose the department or research group that matches your interests from the lists on the internships page.",
         "Send your complete application as one English PDF directly to the head of that group or the contact person given on the department page.",
         "If accepted, send the signed statement from your university if the internship is mandatory, so that the contract can be prepared.",
         "Agree dates, usually in the semester breaks (August to mid-October or February to mid-April)."],
    dates="- Applications: any time, directly to the group\n- Typical periods: August to mid-October and February to mid-April\n- Voluntary internship duration: 8 to 12 weeks",
    lang="English is the working language; a good command of English is an advantage. Other language requirements are not specified by the official source.",
    dnote="Rolling: the page names no deadline; you apply directly to the group you want to join and agree dates with them.",
    notes="Eligibility, duration, compensation and application route read on the official MPI CBS internships page on 13 Dec 2026. Named staff contact addresses on the page are not repeated here. The page does not state a deadline or how many internships are available.",
    mt="MPI CBS Leipzig Student Internship | EUR 450 a Month",
    md="Max Planck Institute for Human Cognitive and Brain Sciences, Leipzig: 8 to 12 week student internships open to international students, EUR 450 a month.",
    tips=["Write to the group that matches your project, not to the institute in general, because applications go directly to group leaders.",
          "If your internship is mandatory, ask your university for the signed duration statement as early as possible; you cannot start without it.",
          "Plan for the semester-break timing, since most interns come between August and mid-October or February and mid-April.",
          "Master's graduates are not eligible, so apply while you are still enrolled.",
          "Check whether you receive another stipend: the EUR 450 is not paid in that case."],
    qa=[("Can international students apply?", "Yes. The page says international students are welcome and that the institute helps with visa applications and accommodation."),
        ("How much does the internship pay?", "EUR 450 a month for full-time work, pro rata for part-time, unless you receive a stipend from another source."),
        ("How long is a voluntary internship?", "Minimum 8 weeks and maximum 12 weeks."),
        ("Who is not eligible?", "People who already hold a master's degree, and those who already did a voluntary internship in the Max Planck Society."),
        ("How do I apply?", "Send your application directly to the research group or department you want to join, as one English PDF."),
        ("Is there a deadline?", "The page names none; interns usually come in the semester breaks.")],
    cycle="The page describes the standing internship programme; there is no yearly call."))

# ================================================================ SCK CEN
items.append(intern(
    slug="sck-cen-academy-student-internships-mol-belgium",
    url="https://www.sckcen.be/en/sck-cen-academy/msc-and-bsc-theses-internships",
    title="SCK CEN Academy Student Internships in Nuclear Science and Technology, Mol, Belgium (Bachelor's and Master's Students)",
    org="SCK CEN", otype="other", cc="BE", city="Mol",
    salary="Only foreign students can receive a small financial benefit, awarded on specific request after review by the SCK CEN Academy and the mentor. Low-priced housing is available. The amount is not stated.",
    salary_verified=0,
    summary="SCK CEN lets bachelor's and master's students work in its laboratories under an expert mentor, on an internship without a thesis or on a thesis project. Foreign students can request a small benefit and low-priced housing; some countries' applications are assessed case by case.",
    overview=("SCK CEN offers bachelor's and master's students the chance to use its expertise and facilities for a thesis or for an internship. During an internship you work in the SCK CEN facilities under the supervision of an SCK CEN expert for a set period without writing a thesis at the end; your mentor is responsible for you throughout and helps with the experiments you carry out in the laboratories. Most subjects focus on nuclear sciences and technology, but some are in other domains. The SCK CEN Academy keeps online lists of available thesis and internship subjects for professional bachelor's, academic bachelor's, master's and BNEN master's students, and updates them permanently.\n\n"
              "You apply online for a thesis or internship through the Available research tab, entering all required information and a copy of your registration certificate from your educational institute; the SCK CEN Academy and the SCK CEN mentor must both approve the application and keep you informed by email. Only foreign students can receive a small financial benefit, which is awarded on specific request after a careful review, and low-priced housing is available for every thesis student.\n\n"
              "Important for applicants: the page says that transfer of knowledge towards countries that did not sign the non-proliferation treaty, or whose reputation for peaceful use of radioactivity, scientific integrity or respect of economic rules is questioned in an international context, conflicts with SCK CEN's interests and values, and that the applicant is analysed case by case in continuous interaction with the Belgian Federal Agency of Nuclear Control and the Ministry of Foreign Affairs. The page gives no deadline and does not state how many internships are offered."),
    orginfo="SCK CEN is a research centre with laboratories in Mol, Belgium, working mainly on nuclear science and technology.",
    elig=["You must be a bachelor's or master's student; the page lists subjects for professional bachelor's, academic bachelor's, master's and BNEN master's students.",
          "You need a copy of your registration certificate from your educational institute.",
          "Your application must be approved by the SCK CEN Academy and your SCK CEN mentor.",
          "Applications from students whose country has not signed the non-proliferation treaty, or whose reputation in an international context is questioned, are analysed case by case with Belgian federal authorities.",
          "Foreign students can request a small financial benefit; housing is low-priced."],
    docs=["A copy of your registration certificate at your educational institute.", "All information requested in the online application for the subject you choose."],
    how=["Browse the lists of available thesis and internship subjects on the SCK CEN Academy page.",
         "Apply online through the Available research tab, mentioning the ID number of your subject and entering all required information.",
         "Attach a copy of your registration certificate from your university.",
         "Wait for the SCK CEN Academy and the mentor to decide; they inform you by email."],
    dates="- Applications: continuous, through the online lists of subjects\n- Duration: set per subject; the page gives no fixed period",
    lang="Not specified by the official source.",
    dnote="Rolling: the page names no deadline; the lists of subjects are permanently updated.",
    notes="Description, application route, financial benefit, housing and the non-proliferation statement read on the official SCK CEN Academy page on 13 Dec 2026. The page gives no deadline, duration or number of places, and the lists of subjects are on separate pages not read.",
    mt="SCK CEN Student Internships | Mol, Belgium",
    md="SCK CEN offers bachelor's and master's students lab internships and thesis projects in nuclear science in Mol, with a small benefit for foreign students.",
    tips=["Check the non-proliferation paragraph before you invest time: applications from some countries are assessed case by case.",
          "Mention the ID number of your chosen subject when you contact the SCK CEN Academy.",
          "Include your registration certificate; incomplete applications are not considered.",
          "Ask the Academy about the financial benefit in your request, because it is only awarded on specific request.",
          "Choose between an internship (no thesis) and a thesis project when you pick a subject."],
    qa=[("Is the SCK CEN internship paid?", "Only foreign students can receive a small financial benefit, awarded on specific request after review; the amount is not stated."),
        ("How do I apply?", "Online through the Available research tab, with a copy of your university registration certificate."),
        ("Is there a deadline?", "The page names none; the lists of subjects are updated permanently."),
        ("Can students from any country apply?", "The page says applications from countries that have not signed the non-proliferation treaty, or whose reputation is questioned internationally, are analysed case by case."),
        ("Is housing available?", "Yes. The page says low-priced housing is available for every thesis student."),
        ("Do I have to write a thesis?", "No. An internship is work in the laboratories without a thesis; a thesis project is a separate option.")],
    cycle="The page describes a standing programme with permanently updated subject lists."))

# ================================================================ CRG
items.append(intern(
    slug="centre-for-genomic-regulation-crg-undergraduate-and-master-internships-barcelona",
    url="https://www.crg.eu/ca/content/training/undergraduates-and-masters",
    title="CRG Barcelona Undergraduate and Master's Internships: Applications Accepted Throughout the Year with a University Learning Agreement",
    org="Centre for Genomic Regulation (CRG)", otype="other", cc="ES", city="Barcelona",
    salary="", salary_verified=0,
    summary="The Centre for Genomic Regulation in Barcelona accepts applications throughout the year from undergraduate and master's students of all nationalities for research internships, as long as the internship is covered by a learning agreement with your university.",
    overview=("The Centre for Genomic Regulation (CRG) aims to give highly motivated undergraduate and master's students the opportunity to do research at the CRG. The goal, as the CRG puts it, is to encourage students of all nationalities in the pursuit of a scientific career by giving them experience in an international laboratory while improving their skills. The CRG describes itself as a centre of excellence with international teams from a broad range of disciplines, first-class core technologies, a wide range of seminars given by invited speakers and courses on complementary and transferable skills.\n\n"
              "The CRG accepts applications throughout the year for any type of internship that has a learning agreement with your university. You look at the labs and research programmes, then contact the group leader of your choice directly with a motivation letter, a reference letter and your university transcripts attached. Acceptance depends on the capacity of the research group and its ongoing projects. The page does not state a stipend, duration, deadline or number of places, and lists the CRG Summer Internship Programme and the CRG International Master Internships Programme among past opportunities."),
    orginfo="The Centre for Genomic Regulation is a research centre in Barcelona, Spain, located in the PRBB building.",
    elig=["You must be a highly motivated undergraduate or master's student; the page says students of all nationalities are encouraged.",
          "Your internship must be covered by a learning agreement with your university.",
          "Acceptance depends on the capacity of the research group and its ongoing projects.",
          "Visa sponsorship and funding: Not specified by the official source."],
    docs=["A motivation letter.", "A reference letter.", "Your university transcripts."],
    how=["Look at the CRG labs and research programmes and choose a group.",
         "Contact the group leader directly with your motivation letter, reference letter and transcripts attached.",
         "Arrange a learning agreement with your university for the internship.",
         "Questions can go to the CRG Training and Academic Office."],
    dates="- Applications: accepted throughout the year\n- Past programmes (summer internship, international master internships) are listed as past opportunities",
    lang="Not specified by the official source.",
    dnote="Rolling: the page says applications are accepted throughout the year; it names no deadline.",
    notes="Programme description, eligibility and application steps read on the official CRG Undergraduates and Masters page on 13 Dec 2026. Funding, duration, deadlines and the number of places are not stated.",
    mt="CRG Barcelona Undergraduate and Master's Internships",
    md="The Centre for Genomic Regulation in Barcelona accepts internship applications all year from undergraduate and master's students of all nationalities.",
    tips=["Contact the group leader directly; there is no central application form on the page.",
          "Get the learning agreement from your university early, because it is required.",
          "Attach all three documents: motivation letter, reference letter and transcripts.",
          "Ask about funding in your first message, since the page does not state a stipend.",
          "The summer internship and international master internship programmes are listed as past opportunities."],
    qa=[("Who can apply?", "Highly motivated undergraduate and master's students; the page says students of all nationalities are encouraged."),
        ("When can I apply?", "Applications are accepted throughout the year."),
        ("What documents are needed?", "A motivation letter, a reference letter and your university transcripts."),
        ("Do I need an agreement with my university?", "Yes. The page says internships must be covered by a learning agreement with your university."),
        ("Is the internship paid?", "The page does not state a stipend; ask the group leader."),
        ("How do I apply?", "Contact the group leader of your choice directly with the documents attached.")],
    cycle="The page describes a standing programme with year-round applications."))

for it in items:
    assert it["verification_status"] == "verified"
    assert len(it["summary"]) <= 300, (it["slug"], "summary", len(it["summary"]))
    assert len(it.get("deadline_note") or "") <= 300, (it["slug"], "deadline_note")
    assert len(it.get("next_cycle_note") or "") <= 300, (it["slug"], "next_cycle_note")
    assert len(it.get("salary_text") or "") <= 600, (it["slug"], "salary_text")
    assert 20 <= len(it["meta_title"]) <= 60, (it["slug"], len(it["meta_title"]))
    assert 60 <= len(it["meta_description"]) <= 155, (it["slug"], len(it["meta_description"]))
out = pathlib.Path(__file__).with_name("batch25.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
