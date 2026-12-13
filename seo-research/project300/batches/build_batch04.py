#!/usr/bin/env python3
"""Batch 04 of the 300-opportunity project. Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch04.py -> writes batch04.json"""
import json, pathlib

VERIFIED = "2026-12-13T00:00:00Z"
PUB_NOTE = "Added and checked on 13 December 2026. The official page does not show its own publication date."


def base(**kw):
    d = {"status": "published", "verification_status": "verified", "last_verified_at": VERIFIED,
         "published_date": "2026-12-13", "published_note": PUB_NOTE, "international_eligible": "yes"}
    d.update(kw)
    # The admin form strips surrounding whitespace on save, so store text already stripped (keeps an unchanged save a no-op).
    return {k: (v.strip() if isinstance(v, str) else v) for k, v in d.items()}


items = []

# ---------------------------------------------------------------- 1. TU/e Scholarship for Excellence
items.append(base(
    kind="scholarship", slug="tue-scholarship-for-excellence-microchip-innovation-masters-2027-2028",
    title="TU/e Scholarship for Excellence: Shaping the Future of Microchip Innovation (2027-2028)",
    organization="Eindhoven University of Technology (TU/e)", organization_type="university", country_code="NL", city="Eindhoven",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "merit", "government"],
    language_req="unknown", field_of_study="Master's programmes in Applied Physics, Electrical Engineering, Mechanical Engineering and Mathematics & Computer Science (twelve listed programmes)",
    min_qualification="A non-Dutch high school diploma or bachelor's degree, no completed higher education in the Netherlands, and a latest grade transcript with a GPA of at least 7.5 out of 10",
    duration="Two years, if you stay enrolled and meet the study progress rules (at least 45 ECTS in the first year)",
    funding_coverage="EUR 7,500 per academic year for two years, paid monthly to a Dutch or SEPA bank account. The page says it is not a full scholarship and you must expect to pay much of your tuition and living costs yourself.",
    summary="TU/e offers about 35 master's scholarships of EUR 7,500 a year for two years, funded by the Dutch government's Beethoven Programme, to international students starting in September 2027. Complete your application by 1 January 2027.",
    overview=("The TU/e Scholarship for Excellence: Shaping the Future of Microchip Innovation is a merit scholarship for top international students who apply to a full-time master's programme at Eindhoven University of Technology that starts on 1 September 2027. It is funded by the national Beethoven Program, a Dutch government investment to accelerate innovation in the microchip sector.\n\n"
              "Twelve programmes, or specific tracks within them, are eligible: Applied Physics; Artificial Intelligence and Engineering Systems; Automotive Technology; Computer Science and Engineering (including the Cybersecurity and Systems and Artificial Intelligence tracks); Data Science and Artificial Intelligence; Electrical Engineering; Embedded Systems; Industrial and Applied Mathematics (including the Quantum Science and Technology and AI Fundamentals tracks); Mechanical Engineering (including the Aerospace Systems Engineering track); Science and Technology of Nuclear Fusion; Sustainable Energy Technology; and Systems and Control.\n\n"
              "About 35 scholarships are available, 20 for EEA students and 15 for non-EEA students. The page says only about 2% of applicants will receive one. There is no separate scholarship form: you confirm in your master's application that you want to be considered and add a brief motivation."),
    organization_info="Eindhoven University of Technology (TU/e) is a public technical university in Eindhoven, the Netherlands.",
    eligibility=("- You must have applied for a full-time eligible master's programme at TU/e for 2027-2028, starting 1 September 2027, and meet that programme's admission requirements.\n"
                 "- You must have completed a non-Dutch high school diploma or university bachelor's degree (or both), and not have completed higher education in the Netherlands (exchange programmes are allowed).\n"
                 "- You must have excellent academic results: a GPA of at least 7.5 out of 10 on your latest grade transcript.\n"
                 "- You must be able to meet all requirements for a Dutch entry visa and residence permit.\n"
                 "- You must not be applying for a joint master's with Tilburg University (JADS) or a European Double Degree programme, and must not have been admitted on a decision from a previous intake."),
    required_documents="A complete master's application at TU/e, a confirmation in the application that you want to be considered for the scholarship, and a brief motivation explaining why you are a strong candidate. The master's application has its own document list.",
    application_procedure=("1. Apply for an eligible master's programme (or track) at TU/e and submit your complete application by 1 January 2027, 23:59 CET.\n"
                           "2. In the application, confirm that you want to be considered for the TU/e Scholarship for Excellence and include a brief motivation.\n"
                           "3. The TU/e International Office checks eligibility, and the Scholarship Selection Committee ranks the eligible applications.\n"
                           "4. Selections are confirmed by the end of March 2027. If selected, you sign a scholarship agreement."),
    important_dates="- Complete application deadline: 1 January 2027, 23:59 CET\n- Selections confirmed: by the end of March 2027\n- Programme start: 1 September 2027",
    language_details="Not specified by the official source on the scholarship page. The language requirements of the master's programme apply.",
    official_source_url="https://www.tue.nl/en/education/become-a-tue-student/scholarships-and-grants/tue-scholarship-for-excellence-shaping-the-future-of-microchip-innovation",
    application_url="https://www.tue.nl/en/education/become-a-tue-student/scholarships-and-grants/tue-scholarship-for-excellence-shaping-the-future-of-microchip-innovation",
    deadline_date="2027-01-01", deadline_note="The page gives 1 January 2027, 23:59 CET, for a complete application.",
    verification_notes="Eligible programmes, eligibility, amount, number of awards, deadline, selection steps and study-progress rule read on the official TU/e scholarship page on 13 Dec 2026. The page says the selection outcome cannot be appealed and the amount is final. For non-EEA students, part of the award is funded through the national NL Scholarship (first year only) and you cannot apply for that separately.",
    recurring=1, next_cycle_note="The page applies to the 2027-2028 academic year only and says conditions and deadlines may differ in future years.",
    meta_title="TU/e Scholarship for Excellence 2027-28 (Microchips)",
    meta_description="TU/e master's scholarships of EUR 7,500 a year for two years for international students from 2027. Deadline: 1 January 2027.",
    applicant_notes=("- The award is EUR 7,500 a year, so plan how you will pay the rest of your tuition and living costs.\n"
                     "- Non-EEA students must still show proof of sufficient financial means for the visa and residence permit.\n"
                     "- The deadline is 1 January 2027, so prepare your master's application and motivation early.\n"
                     "- The page also mentions four Changemaker Scholarships through The Social Hub's TSH Talent Foundation with the same 1 January 2027 deadline. Read that section on the page if it fits you."),
    faq=("Q: Can Pakistani students apply?\nA: The page is open to international students who have not completed higher education in the Netherlands, and it sets aside 15 awards for non-EEA students. It does not name individual countries.\nQ: Is it a full scholarship?\nA: No. It is EUR 7,500 per academic year for two years, and the page says it does not cover the total cost of your studies.\n"
         "Q: What is the deadline?\nA: Your complete application must be in by 1 January 2027, 23:59 CET.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. The language requirements of your master's programme apply.\n"
         "Q: How do I apply?\nA: Apply to an eligible TU/e master's programme and confirm in the application that you want to be considered, with a brief motivation.\n"
         "Q: How competitive is it?\nA: The page says only about 2% of applicants will receive the scholarship.")))

# ---------------------------------------------------------------- 2. Karlstad
items.append(base(
    kind="scholarship", slug="karlstad-university-global-scholarship-master-autumn-2027",
    title="Karlstad University Global Scholarship (Master's, Autumn 2027)",
    organization="Karlstad University", organization_type="university", country_code="SE", city="Karlstad",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="Nineteen eligible master's programmes for 2027/2028, including Computer Science, Cybersecurity, Physics, Information Systems, Marketing and Music",
    min_qualification="Admission to an eligible master's programme at Karlstad University; selection is merit-based",
    duration="One semester at first, extended automatically for the whole programme if your study results are satisfactory",
    funding_coverage="50% of the tuition fee, deducted directly from the fee you pay. The page says it does not cover living expenses and you must show you can support yourself for your residence permit.",
    summary="Karlstad University gives a 50% tuition fee reduction to top students from outside the EU/EEA and Switzerland who apply to an eligible master's programme starting in autumn 2027. The scholarship application is open 1 to 15 March 2027.",
    overview=("The Karlstad University Global Scholarship gives a 50% tuition fee reduction to outstanding students from outside the EU/EEA and Switzerland who are required to pay tuition fees and are admitted to a master's programme. It applies to eligible programmes that start in the autumn semester and does not cover living expenses.\n\n"
              "For 2027/2028 the eligible programmes are AI, Communications, and Social Transformation: Strategy and Critique; GeoAI for Sustainable Futures; Computer Science; Mechanical Engineering (Data-driven Mechanical Engineering specialisation); Accounting and Control; Applied Economics and Advanced Analytical Methods; Biology: Ecology and Conservation Biology; English; Information Systems; Management: Sustainable Value Creation; Marketing; Music; Spatial and Social Transformations; Cybersecurity; Intelligent Communication Systems; Physics (Nanomaterials, and Theoretical Physics); Intelligent Software Systems; and Sustainable Systems Engineering and Assessment: Nordic perspectives.\n\n"
              "You first apply to the programme through University Admissions Sweden and pay the application fee. The scholarship form is then published on the Karlstad page on 1 March 2027 and accepted until 15 March 2027. Selection takes place alongside programme admissions and is based on merit only, not financial need."),
    organization_info="Karlstad University is a public university in Karlstad, Sweden.",
    eligibility=("- You must be a citizen of a country outside the EU/EEA and Switzerland.\n"
                 "- You must have applied to an eligible master's programme at Karlstad University starting in autumn 2027, and paid the application fee at University Admissions (unless exempt).\n"
                 "- You are not eligible if you have lived in Sweden for more than two years when the scholarship period begins, or hold a permanent residence permit or work permit in Sweden.\n"
                 "- You are not eligible if you already hold a master's degree from a Swedish university, or have received a scholarship from the Swedish Institute or another Swedish funding body.\n"
                 "- Priority goes to applicants with strong academic performance, clear relevance and motivation for the programme, commitment to Karlstad University, and Karlstad as their first choice at University Admissions."),
    required_documents="Transcript of records; a CV of at most 3 pages; a personal motivation letter of at most 500 words; a copy of your passport showing personal data and citizenship; and, optionally, one or two letters of reference (typed, signed and stamped, uploaded as a single PDF).",
    application_procedure=("1. Apply to an eligible master's programme at Karlstad University through universityadmissions.se in the national application period and pay the application fee.\n"
                           "2. Prepare your transcript, CV, motivation letter and passport copy.\n"
                           "3. Between 1 and 15 March 2027, submit the scholarship form that Karlstad University publishes on its scholarship page.\n"
                           "4. Recipients are notified by email at the end of April and must accept within the deadline in the award letter."),
    important_dates="- Scholarship application period: 1 to 15 March 2027 (the form is published on 1 March 2027)\n- Results: by email at the end of April\n- Programme start: autumn semester 2027",
    language_details="Not specified by the official source on the scholarship page. English requirements of the master's programme apply.",
    official_source_url="https://www.kau.se/en/karlstad-university-global-scholarship",
    application_url="https://www.kau.se/en/karlstad-university-global-scholarship",
    deadline_date="2027-03-15", deadline_note="The page says applications for the 2027 scholarship period are accepted from 1 to 15 March 2027 and that late applications will not be considered.",
    verification_notes="Eligible programmes, eligibility, documents, selection, application period, conditions and results timing read on the official Karlstad University scholarship page on 13 Dec 2026. The scholarship form link is published on the page only on 1 March 2027. The page does not say which year the end-of-April results date falls in; it is read as April 2027.",
    recurring=1, next_cycle_note="The programme list and dates are for 2027/2028. Check the page for later intakes.",
    meta_title="Karlstad University Global Scholarship 2027 (Master's)",
    meta_description="50% tuition fee reduction for non-EU/EEA master's students at Karlstad University, Sweden. Deadline: 15 March 2027.",
    applicant_notes=("- You must apply for the programme and pay the application fee first, or the scholarship application will not be considered.\n"
                     "- The scholarship form only opens on 1 March 2027 and closes on 15 March 2027.\n"
                     "- It covers half of the tuition fee only, so budget for living costs and the rest of the fee.\n"
                     "- If you defer your admission the scholarship may become invalid, and if you change programme it may be withdrawn."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a citizen of a country outside the EU/EEA and Switzerland, apply to an eligible master's programme and meet the other conditions. The page does not name countries.\n"
         "Q: How much does it cover?\nA: 50% of the tuition fee, deducted from the fee you pay. It does not cover living expenses.\n"
         "Q: What is the deadline?\nA: Scholarship applications are accepted from 1 to 15 March 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. The English requirements of your master's programme apply.\n"
         "Q: How do I apply?\nA: Apply to an eligible programme at universityadmissions.se, pay the fee, then submit the scholarship form published on the Karlstad page from 1 March 2027.\n"
         "Q: Who cannot apply?\nA: People who have lived in Sweden for more than two years, hold a Swedish permanent residence or work permit, already have a Swedish master's degree, or hold a Swedish Institute or other Swedish scholarship.")))

# ---------------------------------------------------------------- 3. Orebro
items.append(base(
    kind="scholarship", slug="orebro-university-scholarship-master-2027-2028",
    title="Örebro University Scholarship (Master's, 2027/2028)",
    organization="Örebro University", organization_type="university", country_code="SE", city="Örebro",
    education_levels=["masters", "ms"], funding_types=["tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="All international master's programmes at Örebro University",
    min_qualification="Admission to a master's programme (not conditional admission or waiting list) with Örebro University as your first priority",
    duration="Not specified by the official source",
    funding_coverage="Full tuition fees. The page says it does not cover living expenses and you must finance those yourself.",
    summary="Örebro University awards scholarships covering full tuition, usually to 4 to 5 students a year, to admitted non-EU/EEA master's students who chose Örebro first. The 2027/2028 application round runs from 1 to 13 April 2027.",
    overview=("The Örebro University Scholarship Programme is aimed at top academic students from countries outside the EU, the EEA and Switzerland who are required to pay tuition fees. The scholarship covers full tuition fees but not living expenses, so you must pay for your own living costs and show that you can support yourself for your residence permit.\n\n"
              "The number of scholarships varies every year, and the page says it commonly covers 4 to 5 students per academic year. All international master's programmes at Örebro University are eligible.\n\n"
              "You do not apply at the start. Örebro sends the application form on 1 April 2027 to admitted students who have Örebro as their first priority and must pay fees. The round is open from 1 to 13 April 2027 (12:00 CET), and results are announced by 10 May 2027. Financial need is not considered."),
    organization_info="Örebro University is a public university in Örebro, Sweden.",
    eligibility=("- You must be admitted to a master's programme through Universityadmissions.se with Örebro University as your first priority. Conditionally admitted students and students on the waiting list are not eligible.\n"
                 "- You must be a citizen of a country outside the EU/EEA/Switzerland and be required to pay tuition fees.\n"
                 "- You must have paid the application fee by 1 February 2027 at the latest.\n"
                 "- You cannot be a recipient of a Swedish Institute Scholarship.\n"
                 "- Selection is based on motivation and suitability for the programme, strong academic performance, and shown interest and commitment to studying at Örebro."),
    required_documents="A personal motivation letter (maximum 1 page); a CV (maximum 2 pages); and documentation of all previous higher education studies (completed degrees and transcripts of records). Merge everything into one PDF of at most 4 MB.",
    application_procedure=("1. Apply to a master's programme through Universityadmissions.se with Örebro University as your first priority, and pay the application fee by 1 February 2027.\n"
                           "2. If you are admitted and eligible, Örebro sends you the scholarship application form on 1 April 2027.\n"
                           "3. Submit the form and one merged PDF (at most 4 MB) before 12:00 CET on 13 April 2027.\n"
                           "4. Awarded students are contacted by email by 10 May 2027 and results are published on the website. If you are not awarded a scholarship you are not notified."),
    important_dates="- Application fee paid by: 1 February 2027\n- Application form sent: 1 April 2027\n- Application round: 1 to 13 April 2027, 12:00 CET\n- Results: by 10 May 2027",
    language_details="Not specified by the official source on the scholarship page. English requirements of the master's programme apply.",
    official_source_url="https://www.oru.se/english/study/master-students/scholarships/ORUscholarship",
    application_url="https://www.oru.se/english/study/master-students/scholarships/ORUscholarship",
    deadline_date="2027-04-13", deadline_note="The application round is open 1 to 13 April 2027 and closes at 12:00 CET on 13 April 2027.",
    verification_notes="Eligibility, application round, documents, selection criteria and results date read on the official Örebro University scholarship page on 13 Dec 2026. The page names the 2027/2028 application round.",
    recurring=1, next_cycle_note="The page describes the 2027/2028 round. Check it for the next academic year.",
    meta_title="Örebro University Scholarship 2027/28 (Master's)",
    meta_description="Full tuition scholarships for admitted non-EU/EEA master's students at Örebro University, Sweden. Round closes 13 April 2027.",
    applicant_notes=("- You cannot apply directly at first: you must be admitted with Örebro as first priority and Örebro then sends you the form.\n"
                     "- The application fee must be paid by 1 February 2027.\n"
                     "- Only about 4 to 5 scholarships are usually awarded each year, so apply to the programme with a strong motivation letter.\n"
                     "- It covers tuition only, not living expenses."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a citizen of a country outside the EU/EEA/Switzerland, are required to pay tuition fees and are admitted with Örebro as first priority. The page does not name countries.\n"
         "Q: Is it fully funded?\nA: It covers full tuition fees but not living expenses.\n"
         "Q: What is the deadline?\nA: The 2027/2028 round is open 1 to 13 April 2027 and closes at 12:00 CET on 13 April.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. English requirements of the master's programme apply.\n"
         "Q: How many scholarships are given?\nA: The number varies every year and commonly covers 4 to 5 students.\n"
         "Q: How do I apply?\nA: Be admitted through Universityadmissions.se with Örebro as first priority. Örebro sends the form on 1 April 2027 to eligible admitted students.")))

# ---------------------------------------------------------------- 4. Durham Inspiring Excellence
items.append(base(
    kind="scholarship", slug="durham-university-inspiring-excellence-postgraduate-scholarship-2027",
    title="Durham University Inspiring Excellence Postgraduate Scholarship (Taught Master's, September 2027)",
    organization="Durham University", organization_type="university", country_code="GB", city="Durham",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="One-year full-time in-person taught MSc, MA, LLM or MDS programmes (MBA, MSW, PGCE and MA Theology and Ministry are excluded)",
    min_qualification="Meet or exceed the entry requirements of the one-year taught master's programme you applied for; overseas fee status and self-funded",
    duration="One year (the 2027/28 programme)",
    funding_coverage="A tuition fee discount of GBP 5,000 or GBP 10,000 applied to your tuition fees. No cash alternative is offered.",
    summary="Durham University offers self-funded overseas-fee taught master's applicants a tuition discount of GBP 5,000 or GBP 10,000 for September 2027 entry. The 2nd round closes on 15 March 2027 and the final round on 1 May 2027.",
    overview=("The Inspiring Excellence Postgraduate Scholarship invites self-funded international applicants to Durham University to achieve excellence at Durham. Each award is a competitive partial scholarship worth up to GBP 10,000 in tuition fee discounts, offered as an Inspiring Excellence GBP 5K or GBP 10K award, for eligible postgraduate programmes starting in September 2027.\n\n"
              "It applies to one-year, full-time, in-person taught MSc, MA, LLM or MDS programmes. MBA, MSW and PGCE programmes and the MA in Theology and Ministry are excluded. You apply for your programme first, receive an Applicant ID, then complete the scholarship application form. You do not need an academic offer when you submit the scholarship form.\n\n"
              "Selection is based on your scholarship application answers, academic achievements and potential to make a positive impact after your degree. The page also says nationality diversity and balance across programmes are considered. There are three rounds, and an unsuccessful or not-yet-offered applicant is considered again in the next round without re-applying."),
    organization_info="Durham University is a public research university in Durham, England.",
    eligibility=("- You must be self-funded and not receive any other scholarship, funding award or sponsorship from Durham University or an external organisation.\n"
                 "- You must be classified as an Overseas student for tuition fee purposes. Applicants with Home fee status are not eligible.\n"
                 "- You must have applied to a one-year, full-time, in-person taught MSc, MA, LLM or MDS programme starting in September 2027, and meet or exceed its entry requirements.\n"
                 "- You must not be progressing to Durham through the Durham University International Study Centre.\n"
                 "- You must submit the Inspiring Excellence Postgraduate Scholarship application form with a valid Applicant ID."),
    required_documents="A completed programme application (which gives you an Applicant ID) and the online Inspiring Excellence Postgraduate Scholarship application form. The page does not list further documents.",
    application_procedure=("1. Apply for an eligible postgraduate programme through Durham's Applicant Portal and submit a complete application to get your Applicant ID.\n"
                           "2. Complete the Inspiring Excellence Postgraduate Scholarship online form by a round deadline: 7 December 2026 (closed), 15 March 2027, or 1 May 2027 (each 23:59 GMT).\n"
                           "3. You are notified by email on 29 March 2027 for the 2nd round or 15 May 2027 for the final round, with a conditional scholarship offer.\n"
                           "4. If you do not get an offer by a round's deadline or are unsuccessful, you are considered in the next round automatically."),
    important_dates="- 1st round deadline: 7 December 2026 (already passed)\n- 2nd round deadline: 15 March 2027, 23:59 GMT (notification 29 March 2027)\n- Final round deadline: 1 May 2027, 23:59 GMT (notification 15 May 2027)",
    language_details="Not specified by the official source on the scholarship page. The English requirements of your programme apply.",
    official_source_url="https://www.durham.ac.uk/study/scholarships/international/durham-inspiring-excellence-scholarships/postgraduate/",
    application_url="https://www.durham.ac.uk/study/scholarships/international/durham-inspiring-excellence-scholarships/postgraduate/",
    deadline_date="2027-03-15", deadline_note="The 1st round closed on 7 December 2026. The next deadline is 15 March 2027 (23:59 GMT) and the final round closes on 1 May 2027 (23:59 GMT).",
    verification_notes="Award values, eligible programmes, eligibility, rounds, deadlines and notification dates read on the official Durham University page on 13 Dec 2026. The page's eligibility list also says 'Hold a valid Durham Student ID', while the how-to-apply text says an Applicant ID is generated once you submit a complete programme application; the listing uses the Applicant ID wording. The number of awards is not stated on the page.",
    recurring=1, next_cycle_note="The page applies to programmes starting in 2027 only.",
    meta_title="Durham Inspiring Excellence PG Scholarship 2027",
    meta_description="Durham University tuition discounts of GBP 5,000 or 10,000 for overseas taught master's applicants. Deadline: 15 March 2027 (round 2).",
    applicant_notes=("- You must be self-funded and the award cannot be combined with any other scholarship or sponsorship.\n"
                     "- It is a tuition discount, not cash, and it is not transferable or deferrable.\n"
                     "- The first round has passed, so apply by 15 March 2027 or 1 May 2027.\n"
                     "- The number of awards is not stated on the page."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are classified as an Overseas fee-status student, are self-funded and meet the other conditions. The page does not restrict the scholarship by country.\n"
         "Q: How much is it?\nA: A tuition fee discount of GBP 5,000 or GBP 10,000, depending on the award.\n"
         "Q: What are the deadlines?\nA: Round 1 closed on 7 December 2026. Round 2 closes on 15 March 2027 and the final round on 1 May 2027, both at 23:59 GMT.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your programme sets its own English requirements.\n"
         "Q: Do I need an offer first?\nA: No. You need a complete programme application and Applicant ID, but not an academic offer, when you submit the scholarship form.\n"
         "Q: Which programmes are excluded?\nA: MBA, MSW and PGCE programmes and the MA in Theology and Ministry. Only one-year full-time in-person taught MSc, MA, LLM and MDS programmes qualify.")))

# ---------------------------------------------------------------- 5-7. Edinburgh Law School
ED_URL = "https://www.law.ed.ac.uk/study/masters-degrees/scholarships-funding"
ED_ANCHOR = "The page lists several awards and has no anchors; the #fragment on the apply link only keeps each award a separate record. "
ED_NOTE = ("Award, eligibility, how to apply and deadline read on the official Edinburgh Law School scholarships page on 13 Dec 2026. ")

items.append(base(
    kind="scholarship", slug="university-of-edinburgh-law-tercentenary-award-for-excellence-2027-28",
    title="Edinburgh Law School Tercentenary Award for Excellence (Taught LLM and MSc, 2027-28)",
    organization="The University of Edinburgh, Edinburgh Law School", organization_type="university", country_code="GB", city="Edinburgh",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Taught LLM and MSc programmes at Edinburgh Law School, including Online Learning programmes",
    min_qualification="An offer (or intention to accept an offer) for a taught LLM or MSc programme at Edinburgh Law School starting in 2027-28",
    duration="One year (2027-28)",
    funding_coverage="Three awards of GBP 5,000, used towards tuition fees only.",
    summary="Edinburgh Law School offers three Tercentenary Awards for Excellence of GBP 5,000 towards tuition fees for taught LLM and MSc applicants starting in 2027-28. The application deadline is 30 April 2027.",
    overview=("The Tercentenary Award for Excellence is open to all applicants to a taught LLM or MSc programme at Edinburgh Law School that starts in the 2027-28 academic year. Three awards of GBP 5,000 are available, to be used towards tuition fees only.\n\n"
              "The award is made on academic merit and the strength of a personal statement. In the statement you explain what attracted you to specific elements of the programme and how finishing it will benefit your career, personal development and your community, region or country. Priority is given to people who have not previously studied at master's level.\n\n"
              "You first apply for your programme and reference the scholarship on that application. Then you complete the Edinburgh Law School Scholarship Application Form and email it to the School. The deadline is 30 April 2027, and outcomes are sent by the end of June 2027 at the latest."),
    organization_info="The University of Edinburgh is a public university in Edinburgh, Scotland. Edinburgh Law School is one of its schools.",
    eligibility=("- You must have applied for a taught LLM or MSc programme starting in 2027-28 at Edinburgh Law School (on-campus or Online Learning).\n"
                 "- You should already hold an offer from the University of Edinburgh and have firmly accepted it, or intend to accept it.\n"
                 "- The award is based on academic merit and a personal statement, and priority is given to applicants who have not studied at master's level before.\n"
                 "- The page does not restrict the award by nationality."),
    required_documents="The Edinburgh Law School Scholarship Application Form (a Word document on the page), including your personal statement. Your programme application is made separately.",
    application_procedure=("1. Apply online for an eligible taught LLM or MSc programme and reference the scholarship on your application.\n"
                           "2. Complete the Edinburgh Law School Scholarship Application Form.\n"
                           "3. Email the form to the Law School postgraduate enquiries address given on the page before 30 April 2027.\n"
                           "4. You get an email confirming receipt, then no further contact until the deadline passes and applications are assessed. Outcomes come by the end of June 2027 at the latest."),
    important_dates="- Application deadline: 30 April 2027\n- Outcome: by the end of June 2027 at the latest",
    language_details="Not specified by the official source on the scholarship page. Programme English requirements apply.",
    official_source_url=ED_URL, application_url=ED_URL + "#tercentenary-award-for-excellence",
    deadline_date="2027-04-30", deadline_note="The page gives 30 April 2027 as the application deadline for 2027-28 entry.",
    verification_notes=ED_NOTE + ED_ANCHOR + "The page does not say whether the deadline is a particular time of day.",
    recurring=1, next_cycle_note="The page lists awards for 2027-28 entry. Check it for later years.",
    meta_title="Edinburgh Law Tercentenary Award for Excellence 2027",
    meta_description="Three GBP 5,000 tuition awards for taught LLM and MSc applicants at Edinburgh Law School for 2027-28. Deadline: 30 April 2027.",
    applicant_notes=("- You must first apply for the programme and mention the scholarship on that application.\n"
                     "- Write a personal statement that explains your reasons for the programme and your plans after it.\n"
                     "- The award covers tuition fees only."),
    faq=("Q: Can Pakistani students apply?\nA: The page says the award is open to all applicants to a taught LLM or MSc programme at Edinburgh Law School and does not restrict it by nationality.\n"
         "Q: How much is it?\nA: Three awards of GBP 5,000 each, used towards tuition fees only.\n"
         "Q: What is the deadline?\nA: 30 April 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your programme sets its own English requirements.\n"
         "Q: How do I apply?\nA: Apply for the programme, reference the scholarship, then email the Law School Scholarship Application Form to the address on the page.\n"
         "Q: Who is prioritised?\nA: Applicants who have not had the opportunity to study at master's level before.")))

items.append(base(
    kind="scholarship", slug="university-of-edinburgh-llm-european-and-transnational-law-scholarship-2027-28",
    title="Edinburgh LLM in European and Transnational Law Scholarship (2027-28)",
    organization="The University of Edinburgh, Edinburgh Law School", organization_type="university", country_code="GB", city="Edinburgh",
    education_levels=["masters", "ms"], funding_types=["tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="Full-time LLM in European and Transnational Law at Edinburgh Law School",
    min_qualification="Accepted for admission to the full-time LLM in European Law (European and Transnational Law) starting in 2027-28",
    duration="One year (2027-28)",
    funding_coverage="One award covering the full Home (UK) or International/EU tuition fee rate for 2027-28. Tuition fees only.",
    summary="Edinburgh Law School offers one scholarship covering the full tuition fee for the LLM in European and Transnational Law starting in 2027-28. The application deadline is 30 April 2027.",
    overview=("Edinburgh Law School describes itself as a European law school and offers one scholarship for applicants to the LLM in European and Transnational Law for the 2027-28 academic year. The award covers the full Home (UK) or International/EU tuition fee rate for that year, and covers tuition fees only.\n\n"
              "Any applicant accepted for admission to the full-time LLM in European Law starting in 2027-28 can apply, but you must already have applied for the programme. The award is made on academic merit and the strength of a personal statement about what attracted you to the programme and how finishing it will benefit your career, personal development and your community, region or country.\n\n"
              "Priority goes to applicants who have not previously studied at master's level. The deadline is 30 April 2027."),
    organization_info="The University of Edinburgh is a public university in Edinburgh, Scotland. Edinburgh Law School is one of its schools.",
    eligibility=("- You must already have applied to the full-time LLM in European Law (European and Transnational Law) starting in 2027-28.\n"
                 "- You should hold an offer from the University of Edinburgh and have firmly accepted it, or intend to accept it.\n"
                 "- The award is made on academic merit and the strength of a personal statement.\n"
                 "- Priority is given to applicants who have not had the opportunity to study at master's level."),
    required_documents="The Edinburgh Law School Scholarship Application Form (a Word document on the page), including your personal statement.",
    application_procedure=("1. Apply online for the LLM in European Law and reference the scholarship on your application.\n"
                           "2. Complete the Edinburgh Law School Scholarship Application Form.\n"
                           "3. Email it to the Law School postgraduate enquiries address on the page before 30 April 2027.\n"
                           "4. Assessment starts after the deadline. The page prints the outcome date as the end of June 2026, which looks like a typo for 2027, so check with the Law School."),
    important_dates="- Application deadline: 30 April 2027\n- Outcome: 'end of June 2026 at the latest' as printed on the page (read as 2027)",
    language_details="Not specified by the official source on the scholarship page. Programme English requirements apply.",
    official_source_url=ED_URL, application_url=ED_URL + "#llm-european-and-transnational-law-scholarship",
    deadline_date="2027-04-30", deadline_note="The page gives 30 April 2027 as the application deadline for 2027-28 entry.",
    verification_notes=ED_NOTE + ED_ANCHOR + "The outcome date for this award is printed as 'end of June 2026' on the page, while the deadline and the other awards say 2027; the year is treated as a typo and not relied on.",
    recurring=1, next_cycle_note="The page lists awards for 2027-28 entry. Check it for later years.",
    meta_title="Edinburgh LLM European and Transnational Law Award",
    meta_description="One full-tuition scholarship for the LLM in European and Transnational Law at Edinburgh Law School, 2027-28. Deadline: 30 April 2027.",
    applicant_notes=("- You must already have applied for the LLM before you can apply for the scholarship.\n"
                     "- The award is for tuition fees only.\n"
                     "- Only one award is offered."),
    faq=("Q: Can Pakistani students apply?\nA: The page says any applicant accepted for the full-time LLM in European Law can apply. It does not restrict the award by nationality.\n"
         "Q: Is it fully funded?\nA: It covers the full tuition fee (Home or International/EU rate) for 2027-28. It is for tuition fees only.\n"
         "Q: What is the deadline?\nA: 30 April 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your programme sets its own English requirements.\n"
         "Q: How do I apply?\nA: Apply for the LLM, reference the scholarship, then email the Law School Scholarship Application Form to the address on the page.\n"
         "Q: How many awards are there?\nA: One.")))

items.append(base(
    kind="scholarship", slug="university-of-edinburgh-llm-comparative-private-law-scholarship-2027-28",
    title="Edinburgh LLM in Comparative Private Law Scholarship (2027-28)",
    organization="The University of Edinburgh, Edinburgh Law School", organization_type="university", country_code="GB", city="Edinburgh",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Full-time LLM in Comparative Private Law at Edinburgh Law School",
    min_qualification="Accepted for admission to the full-time LLM in Comparative Private Law starting in September 2027",
    duration="One year (2027-28)",
    funding_coverage="GBP 10,000 redeemed against tuition fees only.",
    summary="Edinburgh Law School offers one GBP 10,000 tuition scholarship for the LLM in Comparative Private Law starting in September 2027, funded by an alumnus legacy and the Edinburgh Legal Education Trust. The deadline is 30 April 2027.",
    overview=("One partial scholarship of GBP 10,000 is offered to an applicant on the LLM in Comparative Private Law starting in September 2027. The award was made possible by a legacy from Edinburgh Law School alumnus Ewen Cameron and the Edinburgh Legal Education Trust, formed in 1996 for the advancement of legal education. It is redeemed against tuition fees only.\n\n"
              "Any applicant accepted for admission to the full-time LLM in Comparative Private Law in 2027-28 can apply, but you must already have applied for the programme. The award is made on academic merit and the strength of a personal statement, and priority goes to applicants who have not previously studied at master's level.\n\n"
              "Apply online for the programme, reference the scholarship, and email the Edinburgh Law School Scholarship Application Form before 30 April 2027. Outcomes are sent by the end of June 2027 at the latest."),
    organization_info="The University of Edinburgh is a public university in Edinburgh, Scotland. Edinburgh Law School is one of its schools.",
    eligibility=("- You must already have applied to the full-time LLM in Comparative Private Law starting in the 2027-28 academic year.\n"
                 "- You should hold an offer from the University of Edinburgh and have firmly accepted it, or intend to accept it.\n"
                 "- The award is made on academic merit and the strength of a personal statement.\n"
                 "- Priority is given to applicants who have not had the opportunity to study at master's level."),
    required_documents="The Edinburgh Law School Scholarship Application Form (a Word document on the page), including your personal statement.",
    application_procedure=("1. Apply online for the LLM in Comparative Private Law and reference the scholarship on your application.\n"
                           "2. Complete the Edinburgh Law School Scholarship Application Form.\n"
                           "3. Email it to the Law School postgraduate enquiries address on the page before 30 April 2027.\n"
                           "4. You are told the outcome by the end of June 2027 at the latest."),
    important_dates="- Application deadline: 30 April 2027\n- Outcome: by the end of June 2027 at the latest",
    language_details="Not specified by the official source on the scholarship page. Programme English requirements apply.",
    official_source_url=ED_URL, application_url=ED_URL + "#llm-comparative-private-law-scholarship",
    deadline_date="2027-04-30", deadline_note="The page gives 30 April 2027 as the application deadline for 2027-28 entry.",
    verification_notes=ED_NOTE + ED_ANCHOR,
    recurring=1, next_cycle_note="The page lists awards for 2027-28 entry. Check it for later years.",
    meta_title="Edinburgh LLM Comparative Private Law Scholarship",
    meta_description="One GBP 10,000 tuition scholarship for the LLM in Comparative Private Law at Edinburgh Law School, 2027-28. Deadline: 30 April 2027.",
    applicant_notes=("- You must already have applied for the LLM before you can apply for the scholarship.\n"
                     "- The award is for tuition fees only and is a partial award.\n"
                     "- Only one scholarship is offered."),
    faq=("Q: Can Pakistani students apply?\nA: The page says any applicant accepted for the full-time LLM in Comparative Private Law can apply. It does not restrict the award by nationality.\n"
         "Q: How much is it?\nA: GBP 10,000 redeemed against tuition fees. It is a partial scholarship.\n"
         "Q: What is the deadline?\nA: 30 April 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Your programme sets its own English requirements.\n"
         "Q: How do I apply?\nA: Apply for the LLM, reference the scholarship, then email the Law School Scholarship Application Form to the address on the page.\n"
         "Q: Who funds it?\nA: The page credits a legacy from alumnus Ewen Cameron and the Edinburgh Legal Education Trust.")))

# ---------------------------------------------------------------- 8-9. University of Manchester lectureships
MCR_NOTE = ("The advert does not mention visa sponsorship or right-to-work rules. Not specified by the official source. "
            "The person specification is in a Further Particulars document linked from the advert and was not read in full.")


def mcr_job(slug, job_id, ref, title, hours, summary, overview, requires, extra_dates, extra_apply, meta_title, meta_desc, field):
    url = f"https://www.jobs.manchester.ac.uk/Job/JobDetail?JobId={job_id}"
    salary = "GBP 43,099 to GBP 59,390 per annum, depending on relevant experience"
    return base(
        kind="job", slug=slug, title=title,
        organization="The University of Manchester, School of Social Sciences", organization_type="university", country_code="GB", city="Manchester (Oxford Road)",
        job_category="faculty", qualification="phd", experience_level="early", employment_types=["full_time"],
        salary_text=salary, salary_verified=1,
        summary=summary, overview=overview,
        organization_info="The University of Manchester is a public research university in Manchester, England. This post is in the Department of Politics in the School of Social Sciences, Faculty of Humanities.",
        eligibility="\n".join("- " + r for r in requires),
        required_documents="Not specified by the official source on the advert. The person specification criteria are in the Further Particulars document linked from the advert.",
        application_procedure=("1. Read the advert and the linked Further Particulars document, which holds the person specification criteria.\n"
                               "2. Apply through the University of Manchester jobs site using the Apply for job button, before the vacancy closes at midnight on 15 February 2027.\n"
                               "3. The University does not accept CVs or applications from recruitment agencies.\n"
                               "4. General enquiries go to the University's recruitment services team. " + extra_apply),
        important_dates=f"- Closing date: 15 February 2027 (the vacancy closes at midnight on the closing date)\n- Job reference: {ref}\n- Contract: permanent, {hours}" + extra_dates,
        language_details="Not specified by the official source. The advert is in English.",
        official_source_url=url, application_url=url,
        deadline_date="2027-02-15", deadline_note="The job page gives the closing date as 15/02/2027 and says the vacancy closes for applications at midnight on the closing date.",
        verification_notes=f"Role, salary, hours, contract, closing date, job reference and summary of requirements read on the official University of Manchester vacancy page on 13 Dec 2026. {MCR_NOTE}",
        international_eligible="yes",
        meta_title=meta_title, meta_description=meta_desc,
        applicant_notes=("- Check the Further Particulars document for the full person specification before you apply.\n"
                         "- The advert says the successful candidate must be eligible for assessment under the Politics Unit of Assessment in REF2029.\n"
                         "- " + MCR_NOTE),
        faq=(f"Q: Can Pakistani applicants apply?\nA: The advert does not restrict applications by nationality and does not mention visa sponsorship. Not specified by the official source.\n"
             f"Q: What is the salary?\nA: {salary}.\n"
             "Q: What is the deadline?\nA: The vacancy closes at midnight on 15 February 2027.\n"
             f"Q: Is a PhD required?\nA: {requires[0]}\n"
             "Q: How do I apply?\nA: Through the University of Manchester jobs site. Applications from recruitment agencies are not accepted.\n"
             f"Q: Is this a permanent post?\nA: Yes. The page lists the contract as permanent, {hours}."),
    )


items.append(mcr_job(
    "university-of-manchester-lecturer-political-theory-and-public-policy-hum-032904", "46579", "HUM-032904",
    "Lecturer in Political Theory and Public Policy, University of Manchester", "full time",
    "Permanent full-time Lecturer post in political theory and public policy in the Department of Politics at the University of Manchester. Salary GBP 43,099 to GBP 59,390. The vacancy closes on 15 February 2027.",
    ("The Department of Politics at the University of Manchester wants to appoint a Lecturer in Political Theory and Public Policy to strengthen its research, teaching and external engagement. It welcomes applicants whose research makes substantial contributions at the intersection of analytical political theory, public policy and institutions.\n\n"
     "The successful candidate joins the Manchester Centre for Political Theory (MANCEPT) and develops research on applying analytical political theory to public policy. The advert gives examples such as the design of political institutions, democratic governance, policy-making processes, successes and failures in public policy, and applications to areas like environmental, technology, education or health policy. They must be eligible for assessment under the Politics Unit of Assessment in REF2029.\n\n"
     "The advert says applicants must have a relevant PhD or equivalent, a record of high-quality publications, evidence of excellent teaching, and a commitment to academic citizenship and administration. The advert lists benefits including a pension scheme and employee wellbeing services, and says hybrid working may be considered."),
    ["A relevant PhD or equivalent.",
     "A track record of high-quality academic publications in analytical political theory as applied to public policy.",
     "Evidence of delivering excellent teaching.",
     "A commitment to academic citizenship and a contribution to administration.",
     "Eligibility for assessment under the Politics Unit of Assessment in REF2029."],
    "", "Enquiries about the vacancy, shortlisting and interviews can go to the contact named on the advert.",
    "Lecturer in Political Theory and Public Policy | Manchester",
    "University of Manchester Lecturer in Political Theory and Public Policy. GBP 43,099 to 59,390, permanent. Closes 15 February 2027.",
    "political theory and public policy"))

items.append(mcr_job(
    "university-of-manchester-lecturer-public-policy-and-administration-hum-032725", "46392", "HUM-032725",
    "Lecturer in Public Policy and Administration, University of Manchester", "35 hours a week",
    "Permanent Lecturer post in public policy and administration in the Department of Politics at the University of Manchester, based in the comparative politics research cluster. Salary GBP 43,099 to GBP 59,390. The vacancy closes on 15 February 2027.",
    ("The Department of Politics at the University of Manchester wants to appoint a Lecturer in Public Policy and Administration to strengthen its research, teaching and external engagement. It welcomes applicants with research specialisms in public policy, public administration and British politics, and the successful applicant must be eligible for assessment under the Politics Unit of Assessment in REF2029.\n\n"
     "The postholder is based in the comparative politics research cluster, which studies policy-making, public and political institutions, political movements, regimes and ideologies. The advert notes that the Department has recently won a contract with the UK Civil Service to teach senior civil servants through the Manchester Executive Masters in Public Administration (MEMPA).\n\n"
     "The advert says applicants must have a relevant PhD (or equivalent experience), a track record of high-quality publications in public policy and administration and British politics, evidence of excellent teaching, and a commitment to academic citizenship and service. The advert lists benefits including a pension scheme and 29 days of annual leave plus bank holidays."),
    ["A relevant PhD (or equivalent experience).",
     "A track record of high-quality academic publications in public policy and administration and British politics.",
     "Evidence of delivering excellent teaching.",
     "A commitment to academic citizenship and service.",
     "Evidence of socially responsible research and external engagement or impact.",
     "Eligibility for assessment under the Politics Unit of Assessment in REF2029."],
    "\n- Interviews: Thursday 22 and Friday 23 April (the advert does not print the year)", "Enquiries about the role, shortlisting and interviews can go to the contact named on the advert.",
    "Lecturer in Public Policy and Administration | Manchester",
    "University of Manchester Lecturer in Public Policy and Administration. GBP 43,099 to 59,390, permanent. Closes 15 February 2027.",
    "public policy and administration"))

# ---------------------------------------------------------------- 10. FAO internship
items.append(base(
    kind="job", slug="fao-internship-programme-rome-and-field-offices",
    title="FAO Internship Programme (Rome Headquarters and Field Offices)",
    organization="Food and Agriculture Organization of the United Nations (FAO)", organization_type="other", country_code="IT", city="Rome",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="A stipend in local currency not exceeding US$700 per month. For sponsored interns, the sponsoring institution provides the stipend.", salary_verified=1,
    summary="FAO's Internship Programme places undergraduate and graduate students and recent graduates aged 21 to 30 at its offices for 3 to 11 months, with a stipend of up to US$700 a month. You apply to the Call for Expression of Interest on the FAO career portal.",
    overview=("The FAO Internship Programme is a learning opportunity for young people who want to bring new perspectives, ideas and research experience to FAO's work. It gives selected students enrolled in an undergraduate or graduate degree, or recent graduates, practical experience in a field related to FAO's mandate.\n\n"
              "Assignments last between 3 and 11 months. Tasks are at entry level and tied to FAO's strategic objectives and the UN Sustainable Development Goals; a hiring office prepares terms of reference before the assignment starts. Interns are preferably placed at FAO offices or project locations in their own country or country of residence.\n\n"
              "FAO advertises Calls for Expression of Interest on its career portal. You apply online with a motivation letter and evidence of attendance at a recognised university. FAO does not keep a roster, so you reapply when the next call is published."),
    organization_info="FAO is a specialised agency of the United Nations that leads international efforts to defeat hunger, with its headquarters in Rome, Italy.",
    eligibility=("- You must be a national of an FAO Member.\n"
                 "- You must be enrolled in an undergraduate or graduate degree programme at a bona fide educational institution at the time of application, or be a recent graduate.\n"
                 "- You must have working knowledge of at least one FAO official language (English, French, Spanish, Arabic, Chinese or Russian).\n"
                 "- You should be aged between 21 and 30 at the start of the internship (it should start before you turn 31).\n"
                 "- You should have appropriate residence or immigration status in the country of assignment before the internship starts.\n"
                 "- You are not eligible if a brother, sister, mother or father is employed by FAO under any type of contract."),
    required_documents="A letter of motivation and evidence of attendance at a recognised university, uploaded in the documents section of your online application.",
    application_procedure=("1. Register or sign in on the FAO career portal.\n"
                           "2. Apply to the current Call for Expression of Interest, attaching your motivation letter and evidence of attendance at a recognised university.\n"
                           "3. Only candidates selected for an interview are contacted by the hiring office.\n"
                           "4. If you are not selected, reapply when the next call is published, because FAO keeps no roster of applicants."),
    important_dates="- Duration: 3 to 11 months\n- Calls for Expression of Interest are published on the FAO career portal; the programme page gives no fixed closing date",
    language_details="Working knowledge of at least one FAO official language (English, French, Spanish, Arabic, Chinese or Russian).",
    official_source_url="https://www.fao.org/employment/young-talent-programme/internship-programme/en",
    application_url="https://www.fao.org/employment/young-talent-programme/internship-programme/en",
    rolling=1, deadline_note="The programme page has no closing date. Each Call for Expression of Interest on the FAO career portal may carry its own closing date.",
    verification_notes="Eligibility, duration, how to apply and the stipend limit read on the official FAO Internship Programme page and FAQ on 13 Dec 2026. The page does not state the closing date of the current call, and the FAQ says interns are preferably placed in their own country or country of residence.",
    international_eligible="yes",
    meta_title="FAO Internship Programme | Rome and Field Offices",
    meta_description="FAO internships of 3 to 11 months for students and recent graduates aged 21 to 30, with a stipend of up to US$700 a month. Apply to the open call.",
    applicant_notes=("- You must be a national of an FAO Member country, and your age should be 21 to 30 at the start.\n"
                     "- FAO does not keep a roster, so reapply to each new call.\n"
                     "- The stipend is up to US$700 a month and covers only part of living costs; you arrange your own accommodation and non-service medical insurance."),
    faq=("Q: Can Pakistani applicants apply?\nA: The page requires you to be a national of an FAO Member and does not list the Members. Check the FAO Members list for your country.\n"
         "Q: Is it paid?\nA: Interns receive a stipend in local currency not exceeding US$700 per month. Sponsored interns receive their stipend from the sponsoring institution.\n"
         "Q: What is the deadline?\nA: There is no fixed date on the programme page. You apply to the Call for Expression of Interest published on the FAO career portal.\n"
         "Q: How long is an internship?\nA: Between 3 and 11 months.\n"
         "Q: How do I apply?\nA: Online through the FAO career portal, with a motivation letter and evidence of attendance at a recognised university.\n"
         "Q: Is there an age limit?\nA: Candidates should be aged between 21 and 30 at the start, so the internship should start before they turn 31.")))

# ---------------------------------------------------------------- 11. WFP internship
items.append(base(
    kind="job", slug="wfp-internship-programme-headquarters-and-country-offices",
    title="WFP Internship Programme (Headquarters, Regional Bureaux and Country Offices)",
    organization="World Food Programme (WFP)", organization_type="other", country_code="IT", city="Rome (headquarters); positions also at regional bureaux and country offices",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="A stipend as a contribution towards basic subsistence costs, tied to the city and country of assignment and not exceeding US$1,000 per month.", salary_verified=1,
    summary="The WFP Internship Programme offers two to eight month internships at headquarters, regional bureaux and country offices for students and recent graduates, with a stipend of up to US$1,000 a month. Open positions are listed on the WFP careers site.",
    overview=("The WFP Internship Programme is a professional learning experience for motivated students and recent graduates who want hands-on exposure to the humanitarian sector. Interns support WFP's mission of ending hunger by doing research and data analysis, drafting documents and presentations, sharing ideas in brainstorming sessions and helping teams with day-to-day operations.\n\n"
              "Internships are offered at country offices, regional bureaux and headquarters and last between two and eight months. WFP provides a monthly stipend of up to US$1,000 linked to the assignment location, medical and accident insurance, and support with visa applications where applicable. Nationals of developing economies who study in their home country also get a round-trip appointment and repatriation trip.\n\n"
              "You apply to open positions listed on the WFP careers site. The programme page does not give one closing date, because each open position is listed separately."),
    organization_info="The World Food Programme is the United Nations' food-assistance organisation, with its headquarters in Rome, Italy.",
    eligibility=("- You must be currently enrolled in an undergraduate or graduate programme at a recognised university and have attended classes in the past 12 months, or be a recent graduate (a maximum of six months) who attended classes in the past 12 months.\n"
                 "- You must have completed at least two years of undergraduate studies.\n"
                 "- You must be fluent in English. Working knowledge of French, Spanish, Arabic, Chinese, Russian or Portuguese is an asset.\n"
                 "- You must be proficient in Windows MS Office and show collaborative interpersonal skills across cultures.\n"
                 "- You must have no immediate relatives (sister, brother, mother, father) working for WFP."),
    required_documents="Not specified by the official source on the programme page. Each open position lists what to submit.",
    application_procedure=("1. Open the list of internship positions on the WFP careers site.\n"
                           "2. Check the requirements and closing date of the position you want.\n"
                           "3. Apply through the WFP careers site as the position instructs.\n"
                           "4. The programme page does not describe the selection steps."),
    important_dates="- Duration: two to eight months\n- Positions are listed on the WFP careers site; the programme page gives no fixed closing date",
    language_details="Fluent English. Working knowledge of French, Spanish, Arabic, Chinese, Russian or Portuguese is an asset.",
    official_source_url="https://www.wfp.org/careers/contract-types",
    application_url="https://www.wfp.org/careers/contract-types",
    rolling=1, deadline_note="The programme page has no closing date. Each open internship position on the WFP careers site is listed separately.",
    verification_notes="Eligibility, duration, stipend limit and benefits read on the official WFP careers 'Contract types' page (which covers the Internship Programme) on 13 Dec 2026. The page does not list individual position deadlines or the application steps in detail.",
    international_eligible="yes",
    meta_title="WFP Internship Programme | Rome and Country Offices",
    meta_description="WFP internships of two to eight months for students and recent graduates, with a stipend of up to US$1,000 a month. See open positions.",
    applicant_notes=("- You need two years of completed undergraduate studies and fluent English.\n"
                     "- The stipend is a contribution towards basic subsistence costs, up to US$1,000 a month.\n"
                     "- Check each open position for its own requirements and closing date."),
    faq=("Q: Can Pakistani applicants apply?\nA: The page does not restrict the programme by nationality. You must meet the enrolment, study and language requirements. Not specified by the official source for individual countries.\n"
         "Q: Is it paid?\nA: Interns receive a stipend as a contribution towards basic subsistence costs, not exceeding US$1,000 per month, plus medical and accident insurance.\n"
         "Q: What is the deadline?\nA: There is no single date. Each open position on the WFP careers site is listed separately.\n"
         "Q: How long is an internship?\nA: Between two and eight months.\n"
         "Q: Who is eligible?\nA: Students enrolled in an undergraduate or graduate programme, or recent graduates of up to six months, with at least two years of undergraduate studies and fluent English.\n"
         "Q: How do I apply?\nA: Through the open internship positions on the WFP careers site.")))

out = pathlib.Path(__file__).with_name("batch04.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
