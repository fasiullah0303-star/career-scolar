#!/usr/bin/env python3
"""Batch 03 of the 300-opportunity project. Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch03.py -> writes batch03.json"""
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

# ---------------------------------------------------------------- 1. Sydney VCIS
items.append(base(
    kind="scholarship", slug="university-of-sydney-vice-chancellors-international-scholarships-semester-2-2027",
    title="University of Sydney Vice-Chancellor's International Scholarships (Semester 2, 2027)",
    organization="The University of Sydney", organization_type="university", country_code="AU", city="Sydney",
    education_levels=["undergrad", "bs", "masters", "ms"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Bachelor's and coursework master's degrees delivered onshore at the University of Sydney",
    min_qualification="An unconditional offer of admission to a CRICOS-registered bachelor's or coursework master's degree; selected on academic merit",
    duration="One year, or one semester, depending on the amount awarded",
    funding_coverage="Five amounts: A$60,000 or A$40,000 paid over one year in two instalments, or A$20,000, A$10,000 or A$5,000 paid for one semester. The page lists no separate living allowance or travel funding.",
    summary="International students who hold an unconditional offer for a bachelor's or coursework master's degree at the University of Sydney are considered automatically for awards worth A$5,000 to A$60,000. Round 1 for Semester 2, 2027 closes on 15 February 2027.",
    overview=("The Vice-Chancellor's International Scholarships Scheme rewards exceptional international students who are starting a bachelor's degree or a coursework master's degree at the University of Sydney. Awards are ranked on academic merit as shown in your application for admission, and five amounts are offered, from A$5,000 for one semester up to A$60,000 paid across one year.\n\n"
              "There is no scholarship application. The page says all eligible students who hold an unconditional offer of admission by a round's closing date are considered automatically. For Semester 2, 2027 the three closing dates are 15 February, 22 March and 3 May 2027, so an earlier unconditional offer means an earlier chance.\n\n"
              "The scholarship is offered subject to the availability of funds, and the larger A$60,000 and A$40,000 amounts are paid in two equal instalments. Continued payment depends on keeping a minimum semester average mark of 65 and having no outstanding fees."),
    organization_info="The University of Sydney is a public university in Sydney, Australia.",
    eligibility=("- You must be an international student.\n"
                 "- You must have applied for, but not yet started, a bachelor's degree or a coursework master's degree that is a CRICOS-registered course normally delivered onshore at the University of Sydney.\n"
                 "- You must hold an unconditional offer of admission by the closing date of the round you are entered in.\n"
                 "- Selection is on academic merit as assessed from your admission application. The page sets no country list, and does not name Pakistan.\n"
                 "- To keep a two-instalment award you must achieve a semester average mark of at least 65 and have no outstanding fees."),
    required_documents="No separate scholarship documents are required. You are assessed from your application for admission to the University of Sydney.",
    application_procedure=("1. Apply for a bachelor's or coursework master's degree at the University of Sydney.\n"
                           "2. Get an unconditional offer by a round's closing date. For Semester 2, 2027: 15 February, 22 March or 3 May 2027.\n"
                           "3. You are considered automatically. There is no scholarship form.\n"
                           "4. If you receive an award, accept your unconditional offer by the deadline linked to your scholarship offer round and stay enrolled after census date."),
    important_dates="- Semester 2, 2027 Round 1: closes 15 February 2027\n- Semester 2, 2027 Round 2: closes 22 March 2027\n- Semester 2, 2027 Round 3: closes 3 May 2027\n- Semester 1, 2027 rounds have already closed (the last on 16 November 2026)",
    language_details="Not specified by the official source on the scholarship page. English-language rules apply to your admission application.",
    official_source_url="https://www.sydney.edu.au/scholarships/e/vice-chancellor-international-scholarships-scheme.html",
    application_url="https://www.sydney.edu.au/scholarships/e/vice-chancellor-international-scholarships-scheme.html",
    deadline_date="2027-02-15", deadline_note="This is Round 1 for Semester 2, 2027 entry. Rounds 2 and 3 close on 22 March and 3 May 2027.",
    verification_notes="Eligibility, five award amounts, automatic consideration, round dates and payment conditions read on the official University of Sydney scholarship page on 13 Dec 2026. The page describes Semester 1, 2027 rounds as already closed.",
    recurring=1, next_cycle_note="The scheme runs for each semester intake. Check the page for later years.",
    meta_title="Sydney Vice-Chancellor's International Scholarships",
    meta_description="Automatic A$5,000 to A$60,000 awards for international students with an unconditional Sydney offer. Semester 2 2027 Round 1 closes 15 February.",
    applicant_notes=("- There is nothing extra to submit, but your offer must be unconditional by the round's closing date. A conditional offer does not count.\n"
                     "- Awards are ranked, and the amounts differ widely. Do not plan on the top amount.\n"
                     "- Funds are limited and the page says the scholarship is offered subject to availability."),
    faq=("Q: Can Pakistani students apply?\nA: The scheme is for international students. The page does not name any country, so Pakistan is not excluded, but you must hold an unconditional offer and be ranked on academic merit.\n"
         "Q: Is it fully funded?\nA: No. The five amounts range from A$5,000 for one semester to A$60,000 for one year. It is not a full-ride award.\n"
         "Q: What is the deadline?\nA: For Semester 2, 2027, Round 1 closes on 15 February 2027, Round 2 on 22 March 2027 and Round 3 on 3 May 2027.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on the scholarship page. Admission English rules apply to your application.\n"
         "Q: Do I need to apply for the scholarship separately?\nA: No. You are considered automatically if you hold an unconditional offer by the closing date.\n"
         "Q: Does it cover postgraduate research degrees?\nA: No. It covers bachelor's and coursework master's degrees. Research degrees have separate scholarships.")))

# ---------------------------------------------------------------- 2. UNSW PUCA1029
items.append(base(
    kind="scholarship", slug="unsw-scholarships-for-commencing-international-students-term-2-2027",
    title="UNSW Scholarships for Commencing International Students (Term 2, 2027)",
    organization="UNSW Sydney", organization_type="university", country_code="AU", city="Sydney",
    education_levels=["undergrad", "bs", "masters", "ms"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Undergraduate and postgraduate coursework programmes commencing full time at UNSW",
    min_qualification="An unconditional offer of admission to UNSW by the closing date; some awards are merit-based and others need an application",
    duration="Not specified by the official source",
    funding_coverage="Varies by award. The UNSW guide says some scholarships give a full or partial tuition fee payment and others give a stipend towards study costs. The exact amounts are on each award's advertisement.",
    summary="UNSW's scholarships for commencing international undergraduate and coursework students are open for Term 2, 2027 from 1 December 2026 to 26 February 2027. An unconditional UNSW offer is needed by the closing date.",
    overview=("UNSW Scholarships for Commencing International Students (PUCA1029) is a single advertisement that covers a range of scholarships for international undergraduate and postgraduate coursework students who are starting full-time study at UNSW. UNSW says some awards give a full or partial tuition fee payment and others give a stipend, and that some need an application while others are allocated on academic merit alone.\n\n"
              "The Term 2, 2027 application period runs from 1 December 2026 to 26 February 2027. UNSW states that late applications are not accepted. You can apply before you have an offer by registering as a future student, but you must hold an unconditional offer of admission by the closing date to be eligible.\n\n"
              "The same guide says you cannot hold more than one international scholarship at a time, apart from the International Student Award, and you cannot hold a full-tuition scholarship together with the International Student Award."),
    organization_info="UNSW Sydney is a public university in Sydney, Australia.",
    eligibility=("- You must be an international student commencing full-time undergraduate or postgraduate coursework study at UNSW in Term 2, 2027.\n"
                 "- You must hold an unconditional offer of admission by the closing date, 26 February 2027.\n"
                 "- Each scholarship has its own criteria on its advertisement. Some need an application and others are based only on academic merit.\n"
                 "- You may not hold more than one international scholarship at the same time, with the International Student Award as the exception.\n"
                 "- UNSW says postgraduate research applicants should contact the Graduate Research School instead."),
    required_documents="Supporting material is uploaded with the online application, and UNSW asks for your most recent academic transcript. The exact list is on each award's advertisement.",
    application_procedure=("1. Find the UNSW Scholarships for Commencing International Students (PUCA1029) advertisement on the UNSW scholarships site.\n"
                           "2. Register a scholarship account. If you have no offer yet, register as a future student.\n"
                           "3. Submit the application and upload your supporting material before 26 February 2027.\n"
                           "4. Make sure you hold an unconditional offer of admission by the closing date."),
    important_dates="- Term 2, 2027 applications open: 1 December 2026\n- Term 2, 2027 applications close: 26 February 2027\n- Term 3 round: 1 April to 18 June (per the UNSW guide)",
    language_details="Not specified by the official source on the scholarship pages. English-language rules apply to your UNSW admission.",
    official_source_url="https://www.scholarships.unsw.edu.au/faqs",
    application_url="https://www.scholarships.unsw.edu.au/",
    deadline_date="2027-02-26", deadline_note="Term 2, 2027 round. The UNSW guide says late applications are not accepted.",
    verification_notes="Term 2, 2027 dates read on the official UNSW Scholarships FAQ page, and the application rules and award types read in UNSW's PUCA1029 FAQ document, on 13 Dec 2026. Individual award amounts and criteria sit on the advertisement behind the scholarship login, which was not read.",
    recurring=1, next_cycle_note="UNSW advertises the scholarships ahead of each term. Term 3 applications are listed as 1 April to 18 June.",
    meta_title="UNSW Scholarships for Commencing International Students",
    meta_description="International undergraduate and coursework applicants can apply for UNSW scholarships for Term 2 2027. Applications close 26 February 2027.",
    applicant_notes=("- You need an unconditional offer by 26 February 2027, so apply for admission early.\n"
                     "- Amounts differ between awards, so read each advertisement before you apply.\n"
                     "- UNSW says it has very limited scholarship programmes for international students and that you should not rely on scholarship support alone."),
    faq=("Q: Can Pakistani students apply?\nA: The scheme is for international students commencing at UNSW. The pages do not name countries, so Pakistan is not excluded, but each award has its own criteria.\n"
         "Q: Is it fully funded?\nA: Not as a rule. UNSW says some awards give full or partial tuition payment and others give a stipend. The amount depends on the award.\n"
         "Q: What is the deadline?\nA: The Term 2, 2027 round closes on 26 February 2027. Late applications are not accepted.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on the scholarship pages. UNSW English rules apply to admission.\n"
         "Q: Can I apply before I have an offer?\nA: Yes, by registering as a future student, but you need an unconditional offer by the closing date to be eligible.\n"
         "Q: Does it cover research degrees?\nA: No. UNSW says postgraduate research applicants should contact the Graduate Research School.")))

# ---------------------------------------------------------------- 3. Uppsala Global Scholarship
items.append(base(
    kind="scholarship", slug="uppsala-university-global-scholarship-autumn-2027",
    title="Uppsala University Global Scholarship (Master's, Autumn 2027)",
    organization="Uppsala University", organization_type="university", country_code="SE", city="Uppsala",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "government", "merit"],
    language_req="unknown", field_of_study="International Master's programmes at Uppsala University",
    min_qualification="Meeting the entry requirements of the Master's programme you chose as first priority; selected on academic talent",
    duration="Not specified by the official source",
    funding_coverage="The full tuition fee for an international Master's programme. The page states it does not cover living expenses.",
    summary="Citizens of countries outside the EU/EEA and Switzerland can apply for a full tuition fee scholarship for an international Master's programme at Uppsala University. The autumn 2027 window runs from 16 January to 1 February 2027.",
    overview=("The Uppsala University Global Scholarship covers the full tuition fee for an international Master's programme. It is funded by the Swedish Council for Higher Education, the government agency that oversees Swedish higher education, and it does not cover living expenses.\n\n"
              "The scholarship is very competitive. The university says only about 2% of applicants are granted one. The application for students starting in autumn 2027 is open from 16 January 2027 to 1 February 2027, and you must already have applied for the Master's programme before the University Admissions deadline.\n\n"
              "You can only receive it for the programme you ranked highest of the four you can choose on University Admissions, and students admitted to a list of joint programmes, including Euroculture and NOHA, are not eligible for Uppsala scholarships."),
    organization_info="Uppsala University is a public research university in Uppsala, Sweden.",
    eligibility=("- You must be a citizen of a country outside the EU/EEA and Switzerland.\n"
                 "- You must demonstrate academic talent and show interest in being in an educational environment.\n"
                 "- The scholarship can only be awarded for a Master's programme you chose as your first priority.\n"
                 "- You must have applied for the Master's programme before the University Admissions deadline.\n"
                 "- You must meet the entry requirements. The application fee and complete supporting documents must reach University Admissions before the deadline.\n"
                 "- Students admitted to the listed joint programmes (for example Euroculture and NOHA) are not eligible."),
    required_documents="Not specified by the official source on the overview page beyond the complete supporting documents needed for your Master's application. The scholarship application itself is made through the form linked from the page.",
    application_procedure=("1. Apply for an international Master's programme at Uppsala University through University Admissions, and rank it first.\n"
                           "2. Pay the application fee and submit your complete supporting documents before the admissions deadline.\n"
                           "3. Submit the scholarship application during the open window, 16 January to 1 February 2027.\n"
                           "4. Check the official page for how scholarship results are announced."),
    important_dates="- Scholarship application window for autumn 2027: 16 January 2027 to 1 February 2027",
    language_details="Not specified by the official source on the scholarship page. English requirements apply to your Master's application.",
    official_source_url="https://www.uu.se/en/study/masters-studies/scholarships/uppsala-university-scholarships",
    application_url="https://www.uu.se/en/study/masters-studies/scholarships/uppsala-university-scholarships",
    deadline_date="2027-02-01", deadline_note="The scholarship window opens on 16 January 2027 and closes on 1 February 2027.",
    verification_notes="Window, eligibility, coverage, success rate and the excluded programmes read on the official Uppsala University page on 13 Dec 2026. The page does not state when scholarship results are announced.",
    recurring=1, next_cycle_note="The page says the scholarships available may vary from year to year. Check it for the next intake.",
    meta_title="Uppsala University Global Scholarship, Autumn 2027",
    meta_description="Full tuition fee scholarship for non-EU/EEA Master's applicants at Uppsala University. Apply 16 January to 1 February 2027. About 2% succeed.",
    applicant_notes=("- Uppsala says only about 2% of applicants receive a scholarship, so apply with a realistic backup plan.\n"
                     "- It covers tuition only. Living costs in Sweden are not funded.\n"
                     "- You must rank the programme first on University Admissions. A second-choice programme cannot receive it."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. The scholarship is open to citizens of all countries outside the EU/EEA and Switzerland, which includes Pakistan under that wording. The page does not list countries by name.\n"
         "Q: Is it fully funded?\nA: It covers the full tuition fee only. It does not cover living expenses.\n"
         "Q: What is the deadline?\nA: The scholarship application window is 16 January to 1 February 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. English requirements apply to your Master's programme application.\n"
         "Q: How competitive is it?\nA: Uppsala says only about 2% of applicants are granted a scholarship.\n"
         "Q: Does it cover Erasmus Mundus programmes like Euroculture?\nA: No. The page lists several joint programmes, including Euroculture and NOHA, whose students are not eligible for Uppsala scholarships.")))

# ---------------------------------------------------------------- 4. KTH
items.append(base(
    kind="scholarship", slug="kth-scholarship-master-programmes-autumn-2027",
    title="KTH Scholarship for Master's Programmes (Autumn 2027)",
    organization="KTH Royal Institute of Technology", organization_type="university", country_code="SE", city="Stockholm",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="Two-year master's programmes at KTH, the joint master's programmes in Molecular Techniques in Life Science and Biostatistics and Data Science, and the one-year Architectural Lighting Design master's",
    min_qualification="Meeting the admission requirements of the master's programme you applied to as first priority; selected on academic excellence",
    duration="First and second year of the programme, if first-year results are satisfactory",
    funding_coverage="The full tuition fee for a one or two year master's programme at KTH. The page states the scholarship does not include living costs.",
    summary="KTH's scholarship covers the full tuition fee of a master's programme for fee-paying students. The application is open from 1 December 2026 to 15 January 2027, and results are announced on 1 April 2027.",
    overview=("The KTH Scholarship covers the tuition fee for the first and second year of a KTH master's programme, provided first-year study results are satisfactory. It does not cover living costs. In 2026, 65 of 718 scholarship applicants admitted to a programme were nominated for it, which is about 9%.\n\n"
              "Before you can apply for the scholarship you must apply for a master's programme at KTH through universityadmissions.se. You must be a fee-paying student, have paid the application fee and have ranked the programme first. The scholarship form on the KTH page asks for no extra documents, because KTH uses the documents in your admissions application, which must be in by the document submission deadline, 1 February.\n\n"
              "Selection runs alongside admissions. KTH looks at grades, the ranking of your bachelor's university, research, work, teaching and competition experience, and your motivation for contributing to sustainable development."),
    organization_info="KTH Royal Institute of Technology is a public technical university in Stockholm, Sweden.",
    eligibility=("- You must be a fee-paying student.\n"
                 "- You must have applied for a master's programme at KTH through universityadmissions.se, paid the application fee, and ranked that programme first.\n"
                 "- You must fulfil the admission requirements of the programme. Only admitted-eligible applicants are assessed.\n"
                 "- KTH Scholarships are not available for the joint Erasmus+ and EIT programmes, or for the joint programme Computer Simulations for Science and Engineering.\n"
                 "- Selection uses grades, the ranking of your bachelor's university, extracurricular research, work and teaching experience, awards, and your motivation about sustainable development."),
    required_documents="No additional documents for the scholarship form. KTH uses the documents in your universityadmissions.se application, which must be submitted by the document deadline, 1 February.",
    application_procedure=("1. Apply for a master's programme at KTH on universityadmissions.se and pay the application fee. Rank it first.\n"
                           "2. When the scholarship window is open, submit the scholarship form on the KTH page.\n"
                           "3. Make sure your admission documents are in by 1 February.\n"
                           "4. Results are announced on 1 April 2027."),
    important_dates="- Scholarship application opens: 1 December 2026\n- Scholarship application closes: 15 January 2027\n- Admission documents due: 1 February 2027\n- Results announced: 1 April 2027",
    language_details="Not specified by the official source on the scholarship page. English requirements apply to your master's application.",
    official_source_url="https://www.kth.se/en/studies/master/admissions/scholarships/kth-scholarship-1.72827",
    application_url="https://www.kth.se/en/studies/master/admissions/scholarships/kth-scholarship-1.72827",
    deadline_date="2027-01-15", deadline_note="Scholarship form window: 1 December 2026 to 15 January 2027.",
    verification_notes="Dates, coverage, eligibility, selection criteria and the 65-of-718 statistic read on the official KTH page on 13 Dec 2026.",
    recurring=1, next_cycle_note="The scholarship is announced for each admission round. Check the KTH page for the next year.",
    meta_title="KTH Scholarship for Master's Programmes, Autumn 2027",
    meta_description="Full tuition fee scholarship for fee-paying KTH master's applicants. Application closes 15 January 2027. In 2026, 65 of 718 were nominated.",
    applicant_notes=("- You can only be considered for the programme you ranked first. Second to fourth choices cannot receive it.\n"
                     "- Tuition only. Plan for living costs separately.\n"
                     "- Admission documents are due on 1 February even though the scholarship form closes on 15 January."),
    faq=("Q: Can Pakistani students apply?\nA: The page says you must be a fee-paying student. Pakistani applicants who pay tuition fees can apply, but the page does not name countries.\n"
         "Q: Is it fully funded?\nA: It covers the full tuition fee for the master's programme. It does not cover living costs.\n"
         "Q: What is the deadline?\nA: The scholarship application closes on 15 January 2027. Admission documents are due on 1 February.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. English requirements apply to the master's application.\n"
         "Q: What are the chances?\nA: KTH reports that in 2026, 65 of 718 scholarship applicants admitted to a programme were nominated, about 9%.\n"
         "Q: Do I need extra documents?\nA: No. KTH says no additional documents are required for the scholarship application.")))

# ---------------------------------------------------------------- 5. Helsinki
items.append(base(
    kind="scholarship", slug="university-of-helsinki-masters-scholarship-programme-tuition-waivers-2027",
    title="University of Helsinki Master's Scholarship Programme: Tuition Waivers (2027)",
    organization="University of Helsinki", organization_type="university", country_code="FI", city="Helsinki",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="International Master's programmes in English at the University of Helsinki",
    min_qualification="Meeting the entry requirements of the Master's programme; selected on academic overall assessment, excellence and motivation",
    duration="Two years, with the study progress checked after the first year",
    funding_coverage="A 50% or 100% waiver of the tuition fee. Fees for the Master's programmes in English are EUR 13,000, 15,000 or 18,000 a year. The page states the university does not give scholarships for living expenses.",
    summary="Tuition fee waivers of 50% or 100% are available for non-EU/EEA Master's applicants at the University of Helsinki. You apply on the same form as the programme during the 5 to 19 January 2027 application period.",
    overview=("The University of Helsinki's scholarship programme consists of tuition fee waivers for excellent tuition fee-liable students from outside the EU/EEA and Switzerland who want to complete a Master's programme. A waiver covers either 50% or 100% of the fee, and the page says most of the available waivers are 50% waivers.\n\n"
              "You apply for the waiver with the same application form you use for the Master's programme. The application period for autumn 2027 is 5 to 19 January 2027. The Master's programme assesses your academic record, motivation and the grounds you give, and it chooses the recipients.\n\n"
              "A waiver lasts two years if you study full time and earn at least 55 ECTS a year. The university states it does not offer scholarships for living expenses, so you must still show you can support yourself."),
    organization_info="The University of Helsinki is a public research university in Helsinki, Finland.",
    eligibility=("- You must be liable to pay tuition fees, meaning you are from outside the EU/EEA and Switzerland.\n"
                 "- You must apply for an international Master's programme taught in English at the University of Helsinki during the application period.\n"
                 "- You must meet the Master's programme's entry requirements.\n"
                 "- You must study full time and earn at least 55 ECTS per year to keep the waiver.\n"
                 "- Selection is competitive and based on academic overall assessment, previous success and motivation. Some programmes award only 50% waivers."),
    required_documents="Not specified by the official source on the scholarship page. Waivers are requested on the same application form as the Master's programme, and the programme application lists its own documents.",
    application_procedure=("1. Choose an international Master's programme in English at the University of Helsinki.\n"
                           "2. Apply during the application period, 5 to 19 January 2027, and state on the same form that you want a 50% or 100% tuition fee waiver.\n"
                           "3. The Master's programme assesses your degree application and your scholarship request.\n"
                           "4. You learn the result in your official acceptance email."),
    important_dates="- Application period for autumn 2027: 5 January to 19 January 2027",
    language_details="Not specified by the official source on the scholarship page. English proficiency requirements apply to the Master's application.",
    official_source_url="https://www.helsinki.fi/en/admissions-and-education/apply-bachelors-and-masters-programmes/tuition-fees-and-scholarship-programme",
    application_url="https://www.helsinki.fi/en/admissions-and-education/apply-bachelors-and-masters-programmes/apply-international-masters-programmes",
    deadline_date="2027-01-19", deadline_note="The application period for studies starting in autumn 2027 is 5 to 19 January 2027. The page for programme applications may set a separate date for uploading documents, so check it.",
    verification_notes="Waiver categories, eligibility, two-year duration, 55 ECTS rule and the 5 to 19 January 2027 application period read on the official University of Helsinki pages on 13 Dec 2026. The tuition-fee page also contains older-year text, which was ignored.",
    recurring=1, next_cycle_note="The programme runs every admission round. Check the page for the next intake.",
    meta_title="University of Helsinki Master's Tuition Waivers 2027",
    meta_description="50% or 100% tuition fee waivers for non-EU/EEA Master's applicants at the University of Helsinki. Application period closes 19 January 2027.",
    applicant_notes=("- Most waivers are 50%, so budget for the rest of the fee, which is EUR 13,000 to 18,000 a year before any waiver.\n"
                     "- The university does not give scholarships for living expenses.\n"
                     "- Only the programme-level application is made. Do not wait for a separate scholarship form."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are tuition fee-liable, meaning from outside the EU/EEA and Switzerland. The page does not name countries.\n"
         "Q: Is it fully funded?\nA: Not usually. The waiver is 50% or 100% of tuition, and the page says most waivers are 50%. Living costs are not funded.\n"
         "Q: What is the deadline?\nA: The application period for autumn 2027 ends on 19 January 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. English requirements apply to the Master's programme.\n"
         "Q: Do I apply separately for the scholarship?\nA: No. You request the waiver on the same application form as the Master's programme.\n"
         "Q: How long does a waiver last?\nA: Two years, as long as you study full time and earn at least 55 ECTS a year.")))

# ---------------------------------------------------------------- 6. Euroculture
items.append(base(
    kind="scholarship", slug="erasmus-mundus-joint-master-euroculture-scholarship-2027-2029",
    title="Erasmus Mundus Joint Master Euroculture Scholarship (2027-2029 Intake)",
    organization="Euroculture Consortium (Erasmus Mundus Joint Master Euroculture)", organization_type="university", country_code="DE", city="",
    education_levels=["masters", "ms"], funding_types=["fully_funded", "merit", "other"],
    language_req="other_english", field_of_study="Euroculture: arts, humanities and social sciences, including International Relations, European Studies, History, Cultural Studies, Sociology and Political Science",
    min_qualification="A first higher-education degree, or a recognised equivalent, by the application deadline; relevant academic background in the arts or social sciences",
    duration="24 months",
    funding_coverage="All tuition fees waived, health insurance included, and EUR 1,400 a month for living costs for 24 months. The page lists books as not covered.",
    summary="The Euroculture Erasmus Mundus Joint Master offers scholarships worth EUR 1,400 a month plus waived tuition and health insurance for the 2027-2029 intake. Scholarship applications close on 15 January 2027.",
    overview=("Euroculture is an Erasmus Mundus Joint Master in which students study at several European universities over 24 months. For the 2027-2029 intake the programme has again won EU funding, so Erasmus Mundus scholarships are available. A scholarship covers all tuition fees, health insurance, and a monthly living allowance of EUR 1,400 for the 24 months.\n\n"
              "Applications for the 2027-2029 intake opened on 15 October 2026. To be considered for a scholarship your complete application must be in by 15 January 2027. Self-funded applicants have later deadlines. The Board of Admissions, with representatives from all degree-awarding institutions, decides on admission and scholarships.\n\n"
              "The page says that with very few exceptions most nationalities can apply. It also says applicants who already hold an Erasmus+ scholarship from an EMJM, EMJMD or PhD-level grant are not eligible for another one."),
    organization_info="The Euroculture programme is an Erasmus Mundus Joint Master delivered by a consortium of European universities.",
    eligibility=("- Your Bachelor's degree must be equivalent to at least three years of academic education at a Dutch research university (WO). The page says some international Bachelor's degrees are only evaluated as one or two years, and points to the Nuffic country comparison.\n"
                 "- You must already hold a first higher-education degree, or a recognised equivalent, by the application deadline. For scholarship applicants, proof that the Bachelor's degree is complete must be uploaded by 15 January.\n"
                 "- You need a relevant background in the arts, humanities or social sciences. The list of fields is described as indicative, not exhaustive.\n"
                 "- You must show English proficiency through an accepted test or qualify for an exemption.\n"
                 "- Students who already obtained an Erasmus+ scholarship under EMJM, EMJMD or PhD-level grants are not eligible for another EMJM scholarship.\n"
                 "- The page says most nationalities can apply, with very few exceptions. It does not name Pakistan."),
    required_documents="Submitted through the Euroculture Online Application Tool. The page lists proof of the Bachelor's degree, English test results or exemption evidence, and the contact details of two referees (you do not upload reference letters). The official page has the full list.",
    application_procedure=("1. Read the 2027-2029 application guidelines on the official Euroculture site.\n"
                           "2. Submit your complete application through the Euroculture Online Application Tool by 15 January 2027 to be considered for a scholarship.\n"
                           "3. Upload proof that the Bachelor's degree is completed, and an English test result or an exemption document, by the same date.\n"
                           "4. Give the contact details of two referees in the online form. Reference letters are not uploaded by you."),
    important_dates="- Applications open: 15 October 2026\n- Erasmus Mundus scholarship application deadline: 15 January 2027\n- Later deadlines apply to self-funded applicants",
    language_details="Accepted: IELTS Academic overall 6.5 with no section below 6.5, TOEFL iBT, Cambridge C1 Advanced or C2 Proficiency (no older than five years), and LanguageCert Academic overall 75. Exemption is possible if your Bachelor's or Master's degree was taught entirely in English, or you completed one full year (60 ECTS) of university study in a country where English is the primary official language. Nationality alone does not qualify.",
    official_source_url="https://www.euroculturemaster.eu/erasmus-mundus-scholarship",
    application_url="https://www.euroculturemaster.eu/application-procedure",
    deadline_date="2027-01-15", deadline_note="This is the Erasmus Mundus scholarship deadline. Self-funded applicants have later deadlines.",
    verification_notes="Scholarship coverage, eligibility, language tests, the 15 January 2027 deadline and the 15 October 2026 opening date read on the official Euroculture pages on 13 Dec 2026. The FAQ says scholarship candidates are informed of the outcome in March 2027. The three-year Dutch-WO degree equivalence rule was also read on the application page.",
    recurring=1, next_cycle_note="The programme says funding covers the 2027-2029, 2028-2030, 2029-2031 and 2030-2032 editions.",
    meta_title="Euroculture Erasmus Mundus Scholarship 2027-2029",
    meta_description="Erasmus Mundus scholarship for the Euroculture joint master: EUR 1,400 a month, tuition waived. Scholarship applications close 15 January 2027.",
    applicant_notes=("- The deadline is for scholarship applications. Without a scholarship you apply under later self-funded deadlines.\n"
                     "- Proof of your completed Bachelor's degree is due by 15 January. The diploma itself is not needed, but an official confirmation is.\n"
                     "- Check your Bachelor's against the three-year Dutch research-university equivalence rule before applying. A shorter degree may not qualify.\n"
                     "- The programme is research-oriented and moves between several countries."),
    faq=("Q: Can Pakistani students apply?\nA: The page says most nationalities are eligible with very few exceptions and does not name Pakistan. Check the official guidelines for any exceptions.\n"
         "Q: Is it fully funded?\nA: The scholarship waives tuition, includes health insurance and pays EUR 1,400 a month for 24 months. Books are not covered.\n"
         "Q: What is the deadline?\nA: Scholarship applications close on 15 January 2027.\n"
         "Q: Is IELTS required?\nA: An accepted English test is required, such as IELTS Academic 6.5 with no section below 6.5, unless you qualify for an exemption based on prior English-taught study.\n"
         "Q: Can I apply if I already had an Erasmus scholarship?\nA: Not if you already obtained an Erasmus+ EMJM, EMJMD or PhD-level scholarship. Erasmus+ mobility grants for Bachelor or Master studies do not count.\n"
         "Q: What background do I need?\nA: A relevant degree in the arts, humanities or social sciences, equivalent to at least three years at a Dutch research university. The page gives an indicative, not exhaustive, list of fields.")))

# ---------------------------------------------------------------- 7. EMJM Imaging
items.append(base(
    kind="scholarship", slug="erasmus-mundus-joint-master-in-imaging-scholarship-intake-2027",
    title="Erasmus Mundus Joint Master in Imaging Scholarship (Intake 2027)",
    organization="Erasmus Mundus Joint Master in Imaging (Politecnico di Milano, Tampere University and Mid Sweden University)", organization_type="university", country_code="IT", city="",
    education_levels=["masters", "ms"], funding_types=["fully_funded", "merit", "other"],
    language_req="other_english", field_of_study="Image and video processing with machine learning and deep learning, based on information and communication technologies, computer or electrical engineering",
    min_qualification="A bachelor's degree in information and communication technologies, computer or electrical engineering or a related field, with at least 30 ECTS in mathematics and 60 ECTS in computer engineering",
    duration="Up to 24 months (120 credits)",
    funding_coverage="A full tuition fee waiver, medical insurance, a monthly living allowance of EUR 1,400 for a maximum of 24 months, and a contribution to travel and installation. The programme offers around 15 scholarships a year.",
    summary="The Erasmus Mundus Joint Master in Imaging offers around 15 scholarships a year worth EUR 1,400 a month plus tuition waiver. The first application round for the 2027 intake closes on 12 January 2027.",
    overview=("The Erasmus Mundus Joint Master in Imaging is a 120-credit programme taught across three European universities: Politecnico di Milano in Italy, Tampere University in Finland and Mid Sweden University in Sweden. It focuses on multi-dimensional image and video processing with machine learning and deep learning.\n\n"
              "A scholarship covers a full tuition fee waiver, medical insurance, a monthly living allowance and a contribution to travel and installation. The programme says the monthly sum is EUR 1,400 for a maximum of 24 months, and that it offers around 15 scholarships per year. You request the scholarship in the same portal as your programme application.\n\n"
              "The first application period for the 2027 intake runs from 23 November 2026 to 12 January 2027. Shortlisted applicants must also apply to Politecnico di Milano by 25 February 2027, and final results come in April 2027."),
    organization_info="The Erasmus Mundus Joint Master in Imaging is delivered by a consortium of Politecnico di Milano, Tampere University and Mid Sweden University.",
    eligibility=("- You need a bachelor's degree in information and communication technologies, computer or electrical engineering, or a related field.\n"
                 "- Your degree must include at least 30 ECTS in mathematics or applied mathematics, with probability, statistics and linear algebra, and 60 ECTS in computer engineering, including object-oriented programming and either databases or signal and image processing.\n"
                 "- You must show English proficiency through an accepted test, or an English-taught degree from an EU/EEA country, Switzerland, the USA, Canada, the UK, Ireland, Australia or New Zealand.\n"
                 "- Both non-EU students and EU/EEA students can be awarded scholarships.\n"
                 "- The second application round is open only to EU/EEA and Swiss citizens and people who already have the right to reside and study in the partner countries."),
    required_documents="Uploaded to the application portal, each file under 2 MB: a passport or ID copy, one recommendation letter, and proof of English proficiency. The official page lists the other documents.",
    application_procedure=("1. Apply to the whole programme in the consortium portal between 23 November 2026 and 12 January 2027, choosing your preferred tracks.\n"
                           "2. Request the Erasmus Mundus scholarship in the same portal.\n"
                           "3. If shortlisted (notified by mid-February), also apply to Politecnico di Milano before 25 February 2027.\n"
                           "4. Interviews are planned for mid-March, with results in April 2027."),
    important_dates="- First application round: 23 November 2026 (09:00 UTC+2) to 12 January 2027 (15:00 UTC+2)\n- Shortlisted applicants apply to Politecnico di Milano before: 25 February 2027\n- Final selection results: April 2027",
    language_details="Accepted: TOEFL (iBT 78 or more for tests taken until 20 January 2026, and 4.5 or more overall for tests taken from 21 January 2026), IELTS Academic, Cambridge C1 Advanced or C2 Proficiency (grade C), and Pearson PTE Academic 59 overall. The readable page text cuts off the IELTS score, so check the official page for the exact minimum. Exemption applies if your degree was taught in English in the listed countries.",
    official_source_url="https://www.emjm-imaging.eu/application-and-admission/",
    application_url="https://register.emjm-imaging.eu/",
    deadline_date="2027-01-12", deadline_note="First application round only. The deadline time is 15:00 UTC+2. A second round, for EU/EEA and Swiss citizens and residents, will be announced later.",
    verification_notes="Application window, eligibility, language tests, scholarship coverage and the 15-scholarships-a-year figure read on the official programme pages (application and admission, and costs and scholarship) on 13 Dec 2026. The IELTS minimum is cut off in the readable page text, so it is not quoted here.",
    recurring=1, next_cycle_note="The programme runs each intake year. Check the official site for later rounds.",
    meta_title="Erasmus Mundus Joint Master in Imaging Scholarship 2027",
    meta_description="Erasmus Mundus scholarship: EUR 1,400 a month plus tuition waiver for the Joint Master in Imaging. First round closes 12 January 2027.",
    applicant_notes=("- You need a strong mathematics and computing background, with minimum ECTS in both.\n"
                     "- The first round is open to everyone. The second round is only for EU/EEA and Swiss citizens and people already entitled to study in the partner countries.\n"
                     "- Shortlisted applicants have a second step: applying to Politecnico di Milano before 25 February 2027."),
    faq=("Q: Can Pakistani students apply?\nA: The page says both third-country students and EU/EEA students can be awarded scholarships and does not name countries. The first round is open to all applicants who meet the requirements.\n"
         "Q: Is it fully funded?\nA: The scholarship waives tuition, covers medical insurance and gives EUR 1,400 a month for up to 24 months, plus a travel and installation contribution.\n"
         "Q: What is the deadline?\nA: The first round closes on 12 January 2027 at 15:00 UTC+2.\n"
         "Q: Is IELTS required?\nA: An accepted English test is required unless you hold an English-taught degree from one of the listed countries. IELTS Academic is accepted, and the page gives the exact score.\n"
         "Q: Do I apply to the university separately?\nA: Only if you are shortlisted. Then you must also apply to Politecnico di Milano before 25 February 2027.\n"
         "Q: How many scholarships are there?\nA: The programme says it offers around 15 scholarships per year.")))

# ---------------------------------------------------------------- 8. MultiDiverse
items.append(base(
    kind="scholarship", slug="erasmus-mundus-joint-master-multidiverse-scholarship-2027-2029",
    title="Erasmus Mundus Joint Master MultiDiverse Scholarship (2027-2029 Intake)",
    organization="Erasmus Mundus Joint Master MultiDiverse (University of Konstanz, Aristotle University of Thessaloniki, Jagiellonian University)", organization_type="university", country_code="DE", city="Konstanz",
    education_levels=["masters", "ms"], funding_types=["fully_funded", "merit", "other"],
    language_req="other_english", field_of_study="Multilingualism and cultural diversity: linguistics, education, sociology and psychology",
    min_qualification="A Bachelor's degree in Linguistics, Education, Psychology, Sociology, Speech and Language Therapy or a related discipline, with a grade of at least German 3.0",
    duration="24 months (four semesters)",
    funding_coverage="A waiver of the participation costs, EUR 1,400 a month for 24 months for travel, visa, installation and subsistence, and an insurance package. Around 12 scholarships are offered each year.",
    summary="MultiDiverse offers around 12 Erasmus Mundus scholarships a year to students from any country. Each pays EUR 1,400 a month and waives tuition. Applications for the 2027-2029 intake run from 23 November 2026 to 15 January 2027.",
    overview=("The Erasmus Mundus Joint Master in Multilingualism and Cultural Diversity, or MultiDiverse, is a research-oriented degree that brings together linguistics, education, sociology and psychology. It is offered by the University of Konstanz in Germany, the Aristotle University of Thessaloniki in Greece and Jagiellonian University in Krakow, Poland.\n\n"
              "MultiDiverse says it offers around 12 scholarships a year to students from any country in the world. Scholarship holders receive for 24 months a waiver of the participation costs, a monthly allowance of EUR 1,400, and an insurance package. Applications for the 2027-2029 intake run from 23 November 2026 to 15 January 2027 through the University of Konstanz portal.\n\n"
              "Scholarships are awarded by ranking applications on a 100-point scale: degree grade, fit of previous courses, relevant experience, the motivation letter and references. The programme also applies the Erasmus Mundus rule that no more than 10% of scholarships go to students of the same nationality."),
    organization_info="MultiDiverse is an Erasmus Mundus Joint Master offered jointly by the University of Konstanz, the Aristotle University of Thessaloniki and Jagiellonian University in Krakow.",
    eligibility=("- You need a Bachelor's degree in Linguistics, Education, Psychology, Sociology, Speech and Language Therapy or a related discipline, with a grade point average of at least German 3.0.\n"
                 "- You need advanced English at C1 level, unless your bachelor's or master's was taught in English or you attended an English-language secondary school.\n"
                 "- The programme says scholarships go to students from any country in the world.\n"
                 "- Not more than 10% of scholarships can go to students of the same nationality.\n"
                 "- Applicants from China, India and Vietnam must also submit an APS certificate from the German Embassy. Pakistan is not named."),
    required_documents=("- Proof of a qualifying degree\n- Proof of English at C1 level, or a medium-of-instruction letter\n- An academic CV in Europass format\n- An application letter in English of at most one page\n- Two references\n- A copy of a valid passport or identity card\n- Optionally, evidence of up to three relevant work or academic experiences"),
    application_procedure=("1. Apply online through the University of Konstanz portal, choosing the application form that includes the scholarship.\n"
                           "2. Upload the required documents and ask your referees to submit references through the link on the page.\n"
                           "3. Submit between 23 November 2026 and 15 January 2027.\n"
                           "4. If you also want the self-paying option in case you miss the scholarship, submit a second application without a scholarship."),
    important_dates="- Application period for the 2027-2029 intake: 23 November 2026 to 15 January 2027\n- Online information session: 21 December 2026, 3:00 to 4:30 pm CET",
    language_details="English at CEFR C1 level, spoken and written. The page lists no test names here. Applicants with a bachelor's or master's taught in English, or an English-language secondary school, do not have to document English, and a confirmation letter from the university stating English as the language of instruction is needed.",
    official_source_url="https://www.multidiverse.eu/applications",
    application_url="https://www.multidiverse.eu/applications",
    deadline_date="2027-01-15", deadline_note="The application period for the 2027-2029 intake ends on 15 January 2027.",
    verification_notes="Application period, admission requirements, documents, scholarship coverage, number of scholarships and selection criteria read on the official MultiDiverse pages (applications, scholarships and fees) on 13 Dec 2026.",
    recurring=1, next_cycle_note="The programme intakes are every two years. Check the official site for the next call.",
    meta_title="MultiDiverse Erasmus Mundus Scholarship 2027-2029",
    meta_description="Around 12 Erasmus Mundus scholarships a year for the MultiDiverse joint master: EUR 1,400 a month. Applications close 15 January 2027.",
    applicant_notes=("- The programme is research-oriented and needs a degree in a relevant field with a grade of at least German 3.0.\n"
                     "- Submit a separate application without a scholarship if you also want the self-paying option.\n"
                     "- The programme limits scholarships to 10% per nationality, so the competition is within your nationality as well as overall."),
    faq=("Q: Can Pakistani students apply?\nA: The page says scholarships are offered to students from any country, and only names China, India and Vietnam for the APS certificate. Pakistan is not excluded.\n"
         "Q: Is it fully funded?\nA: The scholarship waives participation costs, pays EUR 1,400 a month for 24 months and includes an insurance package.\n"
         "Q: What is the deadline?\nA: Applications for the 2027-2029 intake close on 15 January 2027.\n"
         "Q: Is IELTS required?\nA: English at C1 level is required. You can show it with a test or, if your degree was taught in English, with a medium-of-instruction letter. The page does not list test names.\n"
         "Q: How many scholarships are there?\nA: Around 12 each year.\n"
         "Q: What is the minimum grade?\nA: A bachelor's grade of at least German 3.0, which the page calls satisfactory.")))

# ---------------------------------------------------------------- 9. Leeds
items.append(base(
    kind="scholarship", slug="university-of-leeds-masters-international-excellence-scholarships-2027",
    title="University of Leeds Masters International Excellence Scholarships (September 2027)",
    organization="University of Leeds", organization_type="university", country_code="GB", city="Leeds, England",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="Eligible full-time taught Masters courses at the University of Leeds (MBA and fully online courses are excluded)",
    min_qualification="A Bachelor's degree with a 2:1 (Hons) or equivalent, achieved or predicted, plus an offer for an eligible full-time taught Masters",
    duration="First year of study only",
    funding_coverage="A tuition fee discount of £3,000, £6,000 or £16,000 for the first year. The page says it can only be used as a fee reduction and cannot be used for maintenance or accommodation.",
    summary="Self-funded or partly funded international students with a Leeds offer for a full-time taught Masters starting September 2027 can apply for a £3,000, £6,000 or £16,000 fee discount. Round one closes on 28 February 2027.",
    overview=("The Masters International Excellence Scholarships reward high academic achievement. Leeds offers a substantial number of awards worth £3,000, £6,000 or £16,000 as a tuition fee discount, and the page says the final amount is decided by the University.\n\n"
              "You must apply with a form before the deadline, and you need a conditional or unconditional offer for an eligible full-time taught Masters starting in September 2027. The form cannot be saved, and you need your University of Leeds Student ID, your Application ID and a 100-word statement explaining why you are applying and how Leeds fits your goals. If you hold offers for several courses you must submit a separate scholarship application for each.\n\n"
              "There are two rounds. Round one closes on Sunday 28 February 2027 with notification by 2 April 2027. Round two closes on Sunday 16 May 2027 with notification by 11 June 2027, and applicants not selected in round one may be considered again in later rounds."),
    organization_info="The University of Leeds is a public research university in Leeds, England.",
    eligibility=("- You must be classed as an international student for fee purposes.\n"
                 "- You must hold a conditional or unconditional offer for an eligible full-time taught Masters course starting in September 2027.\n"
                 "- You must be self-funded or partially funded.\n"
                 "- You must have achieved or be predicted to achieve at least a Bachelor's degree with a 2:1 (Hons) or equivalent, with an excellent academic track record.\n"
                 "- You must show excellent professional and personal skills through work experience or extracurricular activities.\n"
                 "- The MBA and fully online courses are not eligible."),
    required_documents="- A conditional or unconditional offer for an eligible Masters course\n- Your University of Leeds Student ID and Application ID(s)\n- A 100-word statement explaining why you are applying and how it fits your future goals",
    application_procedure=("1. Apply for an eligible full-time taught Masters at Leeds for September 2027 and get an offer.\n"
                           "2. Find your Student ID and Application ID in the applicant portal.\n"
                           "3. Complete the online scholarship form, which cannot be saved, by the round deadline.\n"
                           "4. Submit a separate form for each course you have an offer for."),
    important_dates="- Round one deadline: Sunday 28 February 2027 (notification by 2 April 2027)\n- Round two deadline: Sunday 16 May 2027 (notification by 11 June 2027)",
    language_details="Not specified by the official source on the scholarship page. English requirements apply to your course offer.",
    official_source_url="https://www.leeds.ac.uk/scholarship/12/masters-international-excellence-scholarships-2027",
    application_url="https://www.leeds.ac.uk/scholarship/12/masters-international-excellence-scholarships-2027",
    deadline_date="2027-02-28", deadline_note="Round one. A second round closes on 16 May 2027.",
    verification_notes="Award amounts, eligibility, excluded courses, documents, round dates and notification dates read on the official University of Leeds scholarship page for 2027 on 13 Dec 2026.",
    recurring=1, next_cycle_note="Leeds publishes a separate page for each intake year. Check the scholarships directory for 2028.",
    meta_title="Leeds Masters International Excellence Scholarships 2027",
    meta_description="£3,000, £6,000 or £16,000 fee discount for international taught Masters students at Leeds. Round one closes 28 February 2027.",
    applicant_notes=("- The award is a first-year fee discount, not full funding. Plan for the remaining fees and living costs.\n"
                     "- You must be self-funded or only partly funded, so full-scholarship holders do not qualify.\n"
                     "- The form cannot be saved, so prepare your IDs and your 100-word statement first."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are classed as an international student for fee purposes and meet the other criteria. The page does not name countries.\n"
         "Q: Is it fully funded?\nA: No. It is a tuition fee discount of £3,000, £6,000 or £16,000 for the first year.\n"
         "Q: What is the deadline?\nA: Round one closes on 28 February 2027 and round two on 16 May 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. English requirements apply to your course offer.\n"
         "Q: What grade do I need?\nA: A Bachelor's degree with a 2:1 (Hons) or equivalent, achieved or predicted.\n"
         "Q: Do I need an offer before I apply?\nA: Yes. You need a conditional or unconditional offer for an eligible full-time taught Masters.")))

# ---------------------------------------------------------------- 10. Roskilde
items.append(base(
    kind="scholarship", slug="roskilde-university-tuition-fee-waivers-and-scholarships-september-2027",
    title="Roskilde University Tuition Fee Waivers and Scholarships (September 2027 Entry)",
    organization="Roskilde University", organization_type="university", country_code="DK", city="Roskilde",
    education_levels=["masters", "ms"], funding_types=["fully_funded", "tuition_waiver", "government", "merit"],
    language_req="unknown", field_of_study="Master in Media and Communication, Environmental Science, Nordic Urban Planning Studies, Computer Science, and Global and Development Studies",
    min_qualification="Admission to one of the listed master's programmes; applicants are ranked on academic performance, motivational letter and work experience",
    duration="Up to 22 months",
    funding_coverage="A Danish state tuition fee waiver and DKK 7,800 a month for up to 22 months, meant to cover living expenses.",
    summary="Roskilde University offers a limited number of Danish state tuition fee waivers with a DKK 7,800 monthly scholarship to non-EU/EEA fee-paying master's applicants. Five programmes take part for September 2027, and the fee-paying deadline is 15 January.",
    overview=("A limited number of Danish state tuition fee waivers and scholarships are offered for selected master's programmes at Roskilde University to highly talented students from countries outside the EU/EEA who must pay tuition fees. The scholarship amounts to DKK 7,800 a month, is meant to cover living expenses, and lasts up to 22 months for programmes starting in September.\n\n"
              "For the September 2027 entry the participating programmes are Media and Communication, Environmental Science, Nordic Urban Planning Studies, Computer Science, and Global and Development Studies. There is no separate scholarship form: you answer Yes to the scholarship question in the online admission application and upload a motivational letter and CV.\n\n"
              "Applicants are ranked on academic performance, the motivational letter and work experience. The university says being eligible does not guarantee an award, because only a limited number are given."),
    organization_info="Roskilde University is a public university in Roskilde, Denmark.",
    eligibility=("- You must be a non-EU/EEA citizen who is required to pay tuition fees at Roskilde University.\n"
                 "- You must apply to one of the master's programmes that offer scholarships for the September 2027 entry.\n"
                 "- You must follow the study plan and not be delayed in your studies to keep the waiver and scholarship.\n"
                 "- You can only apply as part of your application for admission. You cannot apply later or re-apply as an enrolled student.\n"
                 "- Applicants are ranked on academic performance, motivational letter and work experience."),
    required_documents="A motivational letter and a CV outlining your academic and occupational background, uploaded with your online admission application. Your admission application has its own documents list.",
    application_procedure=("1. Choose one of the five master's programmes that offer a waiver and scholarship for September 2027.\n"
                           "2. Apply for admission in the online application system before the deadline for tuition-fee-paying non-EU/EEA applicants.\n"
                           "3. Answer Yes to the scholarship question and upload your motivational letter and CV.\n"
                           "4. The university decides the awards among eligible applicants."),
    important_dates="- Application deadline for non-EU/EEA applicants who pay tuition fees (September start): 15 January, 11:59 pm CET (the page does not print the year)\n- Scholarship length: up to 22 months from September",
    language_details="Not specified by the official source on the scholarship page. English requirements apply to the master's application.",
    official_source_url="https://ruc.dk/en/step-5-tuition-fees-tuition-fee-waivers-and-scholarships",
    application_url="https://ruc.dk/en/step-1-application-deadlines",
    deadline_date="2027-01-15", deadline_note="The deadlines page gives 15 January (11:59 pm CET) for September study start for non-EU/EEA citizens required to pay tuition fees. It does not print the year, and this is read as January 2027 for the September 2027 entry.",
    verification_notes="Scholarship amount, length, participating programmes for September 2027, eligibility and how to apply read on the official Roskilde University pages on 13 Dec 2026. The 15 January deadline year is not printed on the page and is taken as 2027 for the September 2027 entry. The scholarship page also mentions an opening date of 15 December 2027 for the next round, which appears to be a typo and is not used.",
    recurring=1, next_cycle_note="The programme list changes before each admission round. Check the page for the September 2028 entry.",
    meta_title="Roskilde University Fee Waivers and Scholarships 2027",
    meta_description="Danish state tuition waivers plus DKK 7,800 a month for non-EU/EEA master's applicants at Roskilde. Deadline 15 January for September 2027.",
    applicant_notes=("- Only five programmes take part for September 2027, so check your programme is on the list before you apply.\n"
                     "- The year is not printed on the deadline, so confirm 15 January 2027 on the page when you apply.\n"
                     "- Awards are limited, and being eligible does not guarantee one."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a non-EU/EEA citizen who must pay tuition fees. The page does not name countries.\n"
         "Q: Is it fully funded?\nA: It includes a tuition fee waiver and DKK 7,800 a month for living expenses for up to 22 months. The page lists no travel or visa funding.\n"
         "Q: What is the deadline?\nA: For tuition-fee-paying non-EU/EEA applicants the deadline is 15 January at 11:59 pm CET for the September start.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. English requirements apply to the master's application.\n"
         "Q: How do I apply?\nA: Answer Yes to the scholarship question in the online application form and upload a motivational letter and CV.\n"
         "Q: Which programmes offer it?\nA: For September 2027: Media and Communication, Environmental Science, Nordic Urban Planning Studies, Computer Science, and Global and Development Studies.")))

# ---------------------------------------------------------------- 11. CBS
items.append(base(
    kind="scholarship", slug="copenhagen-business-school-cbs-scholarship-non-eu-master-september-2027",
    title="Copenhagen Business School (CBS) Scholarship for Non-EU/EEA Master's Students (September 2027)",
    organization="Copenhagen Business School (CBS)", organization_type="university", country_code="DK", city="Frederiksberg, Copenhagen",
    education_levels=["masters", "ms"], funding_types=["fully_funded", "tuition_waiver", "government", "merit"],
    language_req="unknown", field_of_study="Master's programmes at Copenhagen Business School",
    min_qualification="Admission to a CBS master's programme; the scholarship is aimed at highly qualified students and assessed on academic record, English proficiency and a Statement of Purpose",
    duration="Up to 22 months",
    funding_coverage="A tuition fee waiver and a monthly stipend of DKK 8,000 to help with living costs in Denmark, for a maximum of 22 months. The page notes the grant is taxable in Denmark.",
    summary="CBS receives a limited number of government scholarships for highly qualified non-EU/EEA master's students. Each includes a tuition fee waiver and DKK 8,000 a month for up to 22 months. Group 2 applicants apply by 15 January.",
    overview=("CBS receives a limited number of Danish government scholarships each year to fund highly qualified full-degree students from outside the EU/EEA who need a student residence permit. Each scholarship includes a tuition fee waiver and a monthly stipend of DKK 8,000 for up to 22 months, starting on 1 September for the main round.\n\n"
              "The scholarship is based on your motivation and academic background and not on financial need. When you apply in the application portal you indicate that you want to be considered for the scholarship and upload a personal Statement of Purpose, which must be at most one page.\n\n"
              "Applicants offered a scholarship are told by 15 March at the latest for the main round. CBS's Group 2 deadline, which applies to applicants who are not EU/EEA or Swiss citizens and need a residence permit, is 15 January at 23:59 CET."),
    organization_info="Copenhagen Business School is a public business university in Frederiksberg, Copenhagen, Denmark.",
    eligibility=("- You must be a graduate applicant from a country outside the EU/EEA who needs a student residence permit to study at CBS.\n"
                 "- You must apply for a master's programme at CBS and pay the application fee.\n"
                 "- You must indicate in the application portal that you want to be considered for the scholarship and upload a Statement of Purpose.\n"
                 "- The scholarship is merit-based. Your academic record and English proficiency are assessed together with your Statement of Purpose.\n"
                 "- The scholarship is awarded for a specific master's programme, and you must stay enrolled in that programme."),
    required_documents="A Statement of Purpose of at most one page, uploaded in the application portal together with your master's application. The master's application has its own documents list, and the application fee must be paid.",
    application_procedure=("1. Apply for a CBS master's programme in Group 2 and pay the application fee.\n"
                           "2. In the application portal, indicate that you wish to be considered for the CBS scholarship.\n"
                           "3. Upload your personal Statement of Purpose, at most one page.\n"
                           "4. Offers are sent through the portal by 15 March at the latest."),
    important_dates="- Group 2 application deadline (non-EU/EEA applicants needing a residence permit): 15 January, 23:59 CET (the page does not print the year)\n- Scholarship offers: by 15 March at the latest\n- Winter round for one programme: 15 October",
    language_details="Not specified by the official source for the scholarship beyond English proficiency being assessed. The master's programme sets the language requirement and its deadline for documenting it.",
    official_source_url="https://www.cbs.dk/en/study-programmes/master-programmes/application-and-admission",
    application_url="https://www.cbs.dk/en/study-programmes/master-programmes/application-and-admission",
    deadline_date="2027-01-15", deadline_note="The page gives 15 January, 23:59 CET for Group 2 applicants and does not print the year. It is read as January 2027 for the September 2027 start, because the Winter round dates on the same page already show 2026 and 2027.",
    verification_notes="Scholarship content, duration, how to apply, selection basis, notification date and the Group 2 deadline read on the official CBS application page on 13 Dec 2026. The year of the 15 January deadline is not printed. The number of awards is stated differently on different CBS pages, so it is not quoted.",
    recurring=1, next_cycle_note="CBS offers the scholarship each admission round. Check the page for the next year.",
    meta_title="CBS Scholarship for Non-EU/EEA Master's Students 2027",
    meta_description="Tuition waiver plus DKK 8,000 a month for up to 22 months for non-EU/EEA master's students at CBS. Group 2 deadline 15 January.",
    applicant_notes=("- You need a one-page Statement of Purpose, and the scholarship is awarded for the programme you chose.\n"
                     "- The year on the 15 January deadline is not printed, so confirm it on the CBS page.\n"
                     "- The grant is taxable in Denmark."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. The scholarship is for applicants from outside the EU/EEA who need a student residence permit, and the page welcomes applicants of all nationalities.\n"
         "Q: Is it fully funded?\nA: It includes a tuition fee waiver and DKK 8,000 a month for up to 22 months. The page lists no travel or visa funding.\n"
         "Q: What is the deadline?\nA: Group 2 applicants must apply by 15 January at 23:59 CET. The page does not print the year.\n"
         "Q: Is IELTS required?\nA: English proficiency is assessed. The programme's own language requirement applies, and its documentation deadline is also 15 January for Group 2.\n"
         "Q: Is it need-based?\nA: No. The page says it is based on your motivation and academic background, not financial need.\n"
         "Q: When will I hear back?\nA: Scholarship offers are made by 15 March at the latest.")))

# ================================================================ JOBS: University of Canterbury (New Zealand)
UC_NOTE = ("For overseas applicants the advert points to the Immigration New Zealand website for the latest health and visa requirements. "
           "It does not say whether the university sponsors a work visa.")


def uc_job(slug, jid_slug, title, dept, ranks, deadline_iso, deadline_text, salary, duties, requires, docs, extra_apply, onsite=True, exp="unknown", cat="faculty", meta_title=None, meta_desc=None, field=""):
    url = "https://jobs.canterbury.ac.nz/jobdetails/ajid/" + jid_slug
    d = {"15": "15", }
    return base(
        kind="job", slug=slug, title=title,
        organization="University of Canterbury (Te Whare Wānanga o Waitaha), " + dept, organization_type="university", country_code="NZ", city="Christchurch (Ōtautahi)",
        job_category=cat, qualification="phd", experience_level=exp, employment_types=["full_time"],
        salary_text=salary, salary_verified=1,
        summary=f"{ranks} post in {field} at the University of Canterbury in Christchurch, New Zealand. A continuing (permanent) full-time position. Applications close on {deadline_text}.",
        overview=duties,
        eligibility="\n".join("- " + r for r in requires),
        required_documents=docs,
        application_procedure=("1. Apply on the University of Canterbury careers website. Applications are not accepted by email.\n"
                               "2. Upload the documents listed above. Only two documents can be uploaded.\n"
                               f"3. Apply before the closing date: {deadline_text} (midnight NZ time). Applications are reviewed after the closing date.\n"
                               "4. Questions about the process go to WorkatUC@canterbury.ac.nz. " + extra_apply),
        organization_info="The University of Canterbury is a public university in Christchurch, New Zealand.",
        important_dates=f"- Closing date: {deadline_text} (midnight NZ time)\n- Employment type: continuing (permanent), full time, 37.5 hours a week" + ("\n- This is an onsite position" if onsite else ""),
        official_source_url=url, application_url=url,
        deadline_date=deadline_iso, deadline_note="The advert gives the closing date as midnight New Zealand time. The portal's job list shows the same date.",
        language_details="Not specified by the official source. The advert is in English with some Māori headings.",
        verification_notes=f"Role, requirements, salary scale, closing date and how to apply read on the official University of Canterbury vacancy page on 13 Dec 2026. {UC_NOTE}",
        international_eligible="yes",
        meta_title=meta_title, meta_description=meta_desc,
        applicant_notes=("- This is an onsite post in Christchurch. " + UC_NOTE + "\n"
                         "- Only two documents can be uploaded, so combine your statements as the advert asks.\n"
                         "- Applications by email are not accepted."),
        faq=(f"Q: Can Pakistani applicants apply?\nA: The advert invites overseas applicants and points them to the Immigration New Zealand website for health and visa rules. It does not state whether visa sponsorship is offered. Not specified by the official source.\n"
             f"Q: What is the salary?\nA: {salary}\n"
             f"Q: What is the deadline?\nA: {deadline_text}, midnight New Zealand time.\n"
             f"Q: Is a PhD required?\nA: Yes. {requires[0]}\n"
             "Q: How do I apply?\nA: Through the University of Canterbury careers website, with the documents listed on the advert. Email applications are not accepted.\n"
             "Q: Is this a permanent post?\nA: The advert describes it as a continuing (permanent) full-time position."),
    )


items.append(uc_job(
    "university-of-canterbury-lecturer-management-marketing-tourism-2027", "SxKqa/Lecturer-Management-Marketing-Tourism,34262",
    "Lecturer in Tourism Marketing (Management, Marketing & Tourism), University of Canterbury", "Department of Management, Marketing & Tourism",
    "Lecturer-level", "2027-02-14", "14 February 2027",
    "NZ$94,181 to NZ$113,616 (Lecturer scale under the Academic Staff, Associated Staff and Support Staff Collective Agreement)",
    ("The University of Canterbury is looking for a Lecturer (the advert equates this to an assistant professor) in tourism marketing, with an interest in digital marketing and new technologies.\n\n"
     "You develop and teach undergraduate and postgraduate tourism marketing courses, which may cover destination marketing, social media and influencer marketing, consumer analytics or AI applications, and you manage students' applied industry projects. You also contribute to curriculum development and online or hybrid delivery.\n\n"
     "You build an active research programme, publish in peer-reviewed journals, supervise postgraduate students, seek external funding, and develop relationships with tourism and digital marketing organisations."),
    ["A PhD in Tourism, Marketing, Digital Marketing or a closely related discipline.",
     "Demonstrated teaching capability in tourism or digital marketing, supported by peer-reviewed publications.",
     "Ability to contribute to postgraduate supervision.",
     "Valuable: expertise in analytics tools such as R, Python or SPSS, and experience with digital platforms or AI in marketing and tourism."],
    "- A 1-page cover letter, a 1-page research statement and a 1-page teaching philosophy statement (combined into one document)\n- A CV that includes a list of relevant research publications (combined into one document)",
    "", exp="early", field="tourism marketing",
    meta_title="Lecturer in Tourism Marketing | University of Canterbury",
    meta_desc="University of Canterbury seeks a Lecturer in Tourism Marketing. NZ$94,181 to 113,616, permanent, Christchurch. Closes 14 February 2027."))

items.append(uc_job(
    "university-of-canterbury-lecturer-senior-lecturer-industrial-product-design-2027", "g6xva/Lecturer-Teaching-and-Administration-Lecturer-Senior-Lecturer-in-Industrial-Product-Design,35026",
    "Lecturer or Senior Lecturer in Industrial Product Design (two posts), University of Canterbury", "School of Product Design, Faculty of Engineering",
    "Lecturer (Teaching and Administration), Lecturer or Senior Lecturer", "2027-02-14", "14 February 2027",
    "NZ$70,258 to NZ$123,687 for Lecturer (Teaching and Administration); NZ$94,181 for Lecturer up to NZ$149,806 for Senior Lecturer Above the Bar",
    ("The School of Product Design offers the Bachelor of Product Design and is recruiting two continuing academic staff in Industrial Product Design. Appointment will be at Lecturer (Teaching and Administration), Lecturer or Senior Lecturer level, depending on experience and track record.\n\n"
     "You teach subjects for students majoring in Industrial Product Design, supervise design projects at all undergraduate levels, and, depending on level and track record, supervise Master's and PhD students. Applicants from all areas of Industrial Product Design are considered, with particular interest in mechatronics, smart devices and sustainability.\n\n"
     "You also support quality assurance and programme development and take part in School, Faculty and University life. The School expects the appointee to lead in teaching students about the impact of their design decisions."),
    ["For Lecturer to Senior Lecturer ranks, a PhD in Industrial or Product Design, or a related field. A Master's degree is desirable for Lecturer (Teaching and Administration).",
     "Evidence of high-quality teaching using innovative and proven pedagogical practices.",
     "A demonstrated or emerging reputation, with a track record or strong potential for research, scholarship or creative practice outputs.",
     "A flexible, collaborative approach to supervising a wide range of design projects at undergraduate and postgraduate levels.",
     "Strong communication skills and the ability to work across disciplines."],
    "- A 1-page cover letter, a 1-page research statement and a 1-page teaching philosophy statement (combined into one document)\n- A CV that includes a list of relevant research publications (combined into one document)",
    "", exp="unknown", field="industrial product design",
    meta_title="Lecturer or Senior Lecturer, Product Design | Canterbury",
    meta_desc="University of Canterbury seeks two academics in Industrial Product Design. Lecturer to Senior Lecturer, permanent, Christchurch. Closes 14 February 2027."))

items.append(uc_job(
    "university-of-canterbury-lecturer-senior-lecturer-forensic-psychology-2027", "GNKoa/Lecturer-Senior-Lecturer-in-Forensic-Psychology,33849",
    "Lecturer or Senior Lecturer in Forensic Psychology, University of Canterbury", "School of Psychology, Speech and Hearing",
    "Lecturer or Senior Lecturer", "2027-01-24", "24 January 2027",
    "NZ$94,181 to NZ$113,616 for Lecturer; Senior Lecturer from NZ$119,586 (collective agreement salary scale as stated in the advert)",
    ("The School of Psychology, Speech and Hearing is filling a permanent, full-time Lecturer or Senior Lecturer post, which the advert equates to a tenured assistant professor in the US system. The successful candidate is an accomplished researcher in any area of forensic psychology or complementary fields such as developmental, cognitive, applied behavioural psychology or neuropsychology.\n\n"
     "You contribute to undergraduate and postgraduate teaching in forensic psychology-related areas, help supervise postgraduate research students, assist with academic initiatives in the School and the University, and seek external funding for staff and student research.\n\n"
     "The University welcomes quantitative, qualitative, mixed-methods, kaupapa Māori and talanoa methodologies."),
    ["A PhD in Psychology or a closely related discipline, or an appropriate equivalent qualification in forensic psychology or a complementary field.",
     "Ability and willingness to deliver high-quality forensic psychology-related courses at undergraduate and postgraduate level.",
     "Demonstrated ability and willingness to supervise Honours, Master's and PhD research students on psychology topics.",
     "A commitment to world-class research in an area complementary to the School's current strengths."],
    "- A cover letter that includes a 2 to 3 page statement of your research interests and goals, teaching philosophy and how you would contribute to the team\n- A resume that includes a list of relevant research publications",
    "", exp="unknown", field="forensic psychology",
    meta_title="Lecturer in Forensic Psychology | University of Canterbury",
    meta_desc="University of Canterbury seeks a Lecturer or Senior Lecturer in Forensic Psychology. Permanent, Christchurch, from NZ$94,181. Closes 24 January 2027."))

items.append(uc_job(
    "university-of-canterbury-lecturer-senior-lecturer-developmental-psychology-2027", "0cBoa/Lecturer-Senior-Lecturer-in-Developmental-Psychology,33826",
    "Lecturer or Senior Lecturer in Developmental Psychology, University of Canterbury", "School of Psychology, Speech and Hearing",
    "Lecturer or Senior Lecturer", "2027-01-24", "24 January 2027",
    "NZ$94,181 to NZ$113,616 for Lecturer; NZ$119,586 to NZ$149,806 for Senior Lecturer (collective agreement salary scale as stated in the advert)",
    ("The School of Psychology, Speech and Hearing is hiring an early-career academic in developmental psychology for a continuing position with no probationary or tenure review period. You contribute to undergraduate and postgraduate teaching in developmental psychology within the new Bachelor of Psychological Science programme.\n\n"
     "You also develop or extend a strong, externally funded research programme in developmental psychology, supervise Honours, Master's and PhD students, and take part in service within the School, Faculty or University."),
    ["A PhD in Psychology, or a closely aligned discipline.",
     "An emerging research record in developmental psychology, including publications in high-quality international journals.",
     "Demonstrated experience teaching developmental psychology at undergraduate or postgraduate level.",
     "Evidence of supervising postgraduate research students (Honours, Master's or PhD).",
     "Experience in curriculum design and delivery for on-campus and distance teaching.",
     "An understanding of, or willingness to learn about, bicultural and multicultural issues in Aotearoa New Zealand, including the Treaty of Waitangi."],
    "- A cover letter of 2 to 3 pages outlining your research interests and goals, teaching philosophy and how you could contribute\n- A CV listing your teaching experience, research outputs, service contributions and the contact details of three referees",
    "", exp="early", onsite=False, field="developmental psychology",
    meta_title="Lecturer in Developmental Psychology | Canterbury",
    meta_desc="University of Canterbury seeks a Lecturer or Senior Lecturer in Developmental Psychology. Permanent, Christchurch. Closes 24 January 2027."))

items.append(uc_job(
    "university-of-canterbury-lecturer-senior-lecturer-information-systems-2027", "E9Tqa/Lecturer-Senior-Lecturer-in-Information-Systems,34299",
    "Lecturer or Senior Lecturer in Information Systems, University of Canterbury", "UC Business School, Department of Accounting and Information Systems",
    "Lecturer or Senior Lecturer", "2027-01-18", "18 January 2027",
    "NZ$94,181 to NZ$113,616 for Lecturer; NZ$119,586 to NZ$135,630 for Senior Lecturer (collective agreement salary scale as stated in the advert)",
    ("The UC Business School invites applications for a continuing Lecturer or Senior Lecturer post in Information Systems, in the Department of Accounting and Information Systems. People with experience across a range of information systems areas are encouraged to apply.\n\n"
     "You teach information systems courses at undergraduate and postgraduate level, carry out scholarly research with impact, develop the curriculum, supervise postgraduate research, engage with external stakeholders and contribute to departmental and university service.\n\n"
     "The advert asks for strong skills in AI and intelligent automation, data analytics and human-centred design."),
    ["A PhD in Information Systems.",
     "Evidence of excellent teaching ability in information systems and a commitment to student-focused teaching.",
     "Strong skills in AI and intelligent automation, data analytics and human-centred design.",
     "For Lecturer: potential to publish in high-quality, internationally recognised journals. For Senior Lecturer: a proven publication record in such journals.",
     "High-level written and oral communication skills."],
    "- A 1-page cover letter, a 1-page research statement and a 1-page teaching philosophy statement (combined into one document)\n- A CV that includes a list of relevant research publications (combined into one document)",
    "", exp="unknown", field="information systems",
    meta_title="Lecturer in Information Systems | University of Canterbury",
    meta_desc="University of Canterbury seeks a Lecturer or Senior Lecturer in Information Systems. Permanent, Christchurch, from NZ$94,181. Closes 18 January 2027."))

items.append(uc_job(
    "university-of-canterbury-lecturer-senior-lecturer-cognitive-psychology-2027", "SQAoa/Lecturer-Senior-Lecturer-in-Cognitive-Psychology,33824",
    "Lecturer or Senior Lecturer in Cognitive Psychology, University of Canterbury", "School of Psychology, Speech and Hearing",
    "Lecturer or Senior Lecturer", "2027-01-24", "24 January 2027",
    "NZ$94,181 to NZ$113,616 for Lecturer; NZ$119,586 to NZ$149,806 for Senior Lecturer (collective agreement salary scale as stated in the advert)",
    ("The School of Psychology, Speech and Hearing is hiring a Lecturer or Senior Lecturer in cognitive psychology for a continuing full-time position starting by the start of Semester 2 (July) 2027. Applicants from across the breadth of cognitive psychology are welcome.\n\n"
     "You develop and lead your own research programme, publish in high-quality international journals, seek external funding and supervise postgraduate students. You coordinate and teach undergraduate and postgraduate cognitive psychology courses, including coordinating PSYC208 Cognition and a postgraduate course in cognition, and develop modules within the introductory courses."),
    ["A PhD in psychology or a closely related discipline.",
     "Demonstrated ability or clear potential to develop and lead an innovative research programme in cognitive psychology, including publications in high-quality international journals.",
     "Experience teaching at undergraduate level and willingness to teach on campus and online.",
     "Clear potential to supervise Honours, Master's and PhD research students.",
     "Demonstrated potential and willingness to attract external research funding.",
     "An understanding of, or willingness to learn about, bicultural and multicultural issues in Aotearoa New Zealand, including the Treaty of Waitangi."],
    "- A cover letter of 2 to 3 pages outlining your research interests and goals, teaching philosophy and how you could contribute, with a comment on your bicultural competence and professional development plans\n- A CV detailing qualifications, appointments, research outputs, teaching and supervision experience, service contributions and the contact details of three referees",
    "", exp="unknown", onsite=False, field="cognitive psychology",
    meta_title="Lecturer in Cognitive Psychology | University of Canterbury",
    meta_desc="University of Canterbury seeks a Lecturer or Senior Lecturer in Cognitive Psychology. Permanent, Christchurch, July 2027 start. Closes 24 January 2027."))

# ================================================================ INTERNSHIPS: UN system (rolling, official pages)
items.append(base(
    kind="job", slug="wipo-internship-programme-geneva-roster",
    title="WIPO Internship Programme, Geneva (Undergraduate and Graduate Internships)",
    organization="World Intellectual Property Organization (WIPO)", organization_type="other", country_code="CH", city="Geneva",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="Monthly stipend of CHF 1,645 (Category I, undergraduate) or CHF 2,170 (Category II, graduate), intended to contribute towards lodging, board and local transport.", salary_verified=1,
    summary="WIPO offers paid internships of 2 to 12 months, mostly at its Geneva headquarters, for students and recent graduates. Stipends are CHF 1,645 or CHF 2,170 a month. Applications go through the online roster and are reviewed on a rolling basis.",
    overview=("WIPO offers internships of between 2 and 12 months to students (those completing a master's, or in the last year of a bachelor's) and to recent graduates. Interns work in a variety of roles at the forefront of innovation and creativity, and most positions are based at the Geneva headquarters.\n\n"
              "There are two categories. The undergraduate internship (Category I) lasts 2 to 6 months and pays CHF 1,645 a month. The graduate internship (Category II) lasts 2 to 12 months and pays CHF 2,170 a month. Both require professional written and spoken English and/or French.\n\n"
              "Applications are made through WIPO's online recruitment system. The Internship Roster is generic and is not linked to any single position: applications are shared with the relevant WIPO areas on a rolling basis, and a new roster is advertised every year."),
    organization_info="WIPO is the United Nations agency for intellectual property, headquartered in Geneva, Switzerland.",
    eligibility=("- Category I: a first-level (bachelor's) degree obtained within the last two years before the application date, or an undergraduate in the third or fourth year of study, or a student who must complete an internship as part of degree requirements.\n"
                 "- Category II: an advanced (master's) degree obtained within the last two years before the application date, or a graduate student as described on the page.\n"
                 "- Professional (written and spoken) knowledge of English and/or French.\n"
                 "- There is no specific age limit, because the internships are for students and fresh graduates."),
    required_documents="A detailed profile in WIPO's online recruitment system, responses to the job questionnaire, and a letter of motivation. Check the roster for any further requirements.",
    application_procedure=("1. Check the current Internship Roster on the WIPO careers page and make sure you meet the requirements.\n"
                           "2. Register on WIPO's online recruitment system and set up your profile. You only need to do this once.\n"
                           "3. Submit your application with the profile, questionnaire answers and motivation letter before the deadline shown on the roster.\n"
                           "4. WIPO's HR team reviews applications against the roster and your motivation letter, on a rolling basis."),
    important_dates="- Applications are reviewed on a rolling basis\n- A new Internship Roster is advertised every year\n- Duration: 2 to 6 months (Category I) or 2 to 12 months (Category II)",
    language_details="Professional knowledge of English and/or French, written and spoken.",
    official_source_url="https://www.wipo.int/en/web/working-at-wipo/internship-program",
    application_url="https://www.wipo.int/en/web/working-at-wipo/internship-program",
    rolling=1, deadline_note="The page does not print a closing date. Each year's roster on WIPO's recruitment system carries its own deadline.",
    verification_notes="Categories, stipends, durations, eligibility, benefits and application steps read on the official WIPO Internship Program page on 13 Dec 2026. The roster itself and its closing date sit on WIPO's recruitment portal and were not read.",
    international_eligible="yes",
    meta_title="WIPO Internship Programme, Geneva | Paid Internships",
    meta_description="WIPO paid internships in Geneva for students and recent graduates: CHF 1,645 or 2,170 a month, 2 to 12 months. Rolling roster applications.",
    applicant_notes=("- You must apply through the WIPO roster, and each year's roster has its own deadline.\n"
                     "- WIPO says it can reimburse round-trip travel of up to CHF 1,500 for interns who are nationals of developing, least developed or transitioning countries and who live in their home country at recruitment.\n"
                     "- WIPO provides medical and accident insurance and helps with Swiss visa formalities if needed."),
    faq=("Q: Can Pakistani applicants apply?\nA: The page does not restrict applications by nationality. Check the current roster for any nationality or residence rules. Not specified by the official source.\n"
         "Q: Is the internship paid?\nA: Yes. The stipend is CHF 1,645 a month for Category I and CHF 2,170 a month for Category II, meant to contribute to lodging, board and local transport.\n"
         "Q: What is the deadline?\nA: The page gives no fixed date. WIPO reviews applications on a rolling basis, and each year's roster has its own deadline.\n"
         "Q: Who is eligible?\nA: Recent bachelor's or master's graduates (within two years) and students in the final stages of their degrees, with professional English and/or French.\n"
         "Q: How long is an internship?\nA: 2 to 6 months for Category I and 2 to 12 months for Category II.\n"
         "Q: Does WIPO help with travel and visas?\nA: It reimburses up to CHF 1,500 of travel for interns from developing, least developed or transitioning countries who live at home when recruited, and helps with visa formalities.")))

items.append(base(
    kind="job", slug="unido-paid-internship-programme-vienna-and-field-offices",
    title="UNIDO Paid Internship Programme (Vienna and Field Offices)",
    organization="United Nations Industrial Development Organization (UNIDO)", organization_type="other", country_code="AT", city="Vienna",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="A monthly stipend is paid since September 2025. The amount is not stated on the official page.", salary_verified=0,
    summary="UNIDO runs a paid internship programme of 3 to 6 months at its Vienna headquarters and field offices for final-year bachelor's students, master's students and recent graduates from UNIDO Member States. Openings are posted regularly on its careers portal.",
    overview=("UNIDO's paid Internship Programme gives students and recent graduates hands-on experience in inclusive and sustainable industrial development and international cooperation. Internships are available at UNIDO Headquarters in Vienna and in field offices around the world.\n\n"
              "An internship lasts 3 to 6 months, and up to 12 months for sponsored internships. Since September 2025, interns receive a monthly stipend to help cover living costs at their duty station. Interns are responsible for travel, visa, accommodation, insurance and personal expenses, and UNIDO provides a support letter for visa applications.\n\n"
              "Internship opportunities are posted regularly on the UNIDO Careers Portal and you apply by following the instructions in each posting. Only students or recent graduates from UNIDO Member States can be accepted."),
    organization_info="UNIDO is a United Nations specialised agency for industrial development, headquartered in Vienna, Austria.",
    eligibility=("- You must be at least 20 years old on the first day of the internship.\n"
                 "- You must be enrolled in the final year of a Bachelor's degree, enrolled in a Master's or higher degree, or have completed a Bachelor's or Master's degree within the last 12 months.\n"
                 "- You must have an excellent command of written and spoken English. Fluency in the working language of the duty station is required.\n"
                 "- Only students or recent graduates from UNIDO Member States who meet these requirements can be accepted."),
    required_documents="Not specified by the official source on the programme page. Each posting on the careers portal lists what to submit.",
    application_procedure=("1. Look for internship postings on the UNIDO Careers Portal.\n"
                           "2. Follow the instructions in the posting you choose.\n"
                           "3. Only shortlisted candidates are contacted for an interview or assessment.\n"
                           "4. All applications are kept in the database for up to one year."),
    important_dates="- Postings appear regularly on the UNIDO Careers Portal, each with its own deadline\n- Duration: 3 to 6 months (up to 12 months for sponsored internships)\n- Start dates are the first day of a month",
    language_details="Excellent written and spoken English. Fluency in the working language of the duty station is required.",
    official_source_url="https://careers.unido.org/content/Internship/?locale=en_US",
    application_url="https://careers.unido.org/content/Internship/?locale=en_US",
    rolling=1, deadline_note="The programme page has no closing date. Each posting on the UNIDO Careers Portal carries its own deadline.",
    verification_notes="Eligibility, duration, stipend statement, expenses and application route read on the official UNIDO internship page on 13 Dec 2026. The stipend amount and individual posting deadlines are not on that page.",
    international_eligible="yes",
    meta_title="UNIDO Paid Internship Programme | Vienna and Field Offices",
    meta_description="UNIDO paid internships of 3 to 6 months in Vienna and field offices for final-year, master's and recent graduates. Postings on the careers portal.",
    applicant_notes=("- You must come from a UNIDO Member State. Check the Member State list before you apply.\n"
                     "- Interns pay their own travel, visa, accommodation and insurance, so the stipend does not cover everything.\n"
                     "- Each posting has its own deadline, so check the portal for current ones."),
    faq=("Q: Can Pakistani applicants apply?\nA: Only students and recent graduates from UNIDO Member States can be accepted. The page does not list the Member States, so check the UNIDO Member State list for your country.\n"
         "Q: Is it paid?\nA: Yes. The page says interns receive a monthly stipend from September 2025, but it does not state the amount.\n"
         "Q: What is the deadline?\nA: There is no fixed date. Each posting on the careers portal has its own deadline.\n"
         "Q: Who is eligible?\nA: Final-year bachelor's students, master's or higher students, and graduates within the last 12 months, aged 20 or over.\n"
         "Q: How long is the internship?\nA: 3 to 6 months, and up to 12 months for sponsored internships.\n"
         "Q: What does the intern pay for?\nA: Travel, visa, accommodation, insurance and personal expenses. UNIDO provides a visa support letter.")))

items.append(base(
    kind="job", slug="who-internship-programme-geneva-and-offices-worldwide",
    title="WHO Global Internship Programme (Geneva Headquarters, Regional and Country Offices)",
    organization="World Health Organization (WHO)", organization_type="other", country_code="CH", city="Geneva",
    job_category="internship", qualification="student", experience_level="student", employment_types=["internship"],
    salary_text="WHO provides a living allowance to eligible selected interns who need financial support. The amount is not stated on the official page.", salary_verified=0,
    summary="The WHO Global Internship Programme places students and recent graduates in technical and administrative programmes at its headquarters, regional offices and country offices. Positions are posted continually on the WHO Careers site, each with its own deadline.",
    overview=("WHO's Internship Programme offers students and recent graduates a way to gain insight into the technical and administrative work of WHO, in areas such as communication, external relations or human resources. Positions are available at headquarters in Geneva, regional offices and country offices.\n\n"
              "Interns work full time for a minimum of 6 weeks and up to 24 weeks, depending on the needs of the WHO technical unit. WHO provides medical and accident insurance during the internship. Since January 2020 it also provides a living allowance to eligible selected interns who need financial support, and every intern completes a Declaration of Interests form so that eligibility for support can be assessed.\n\n"
              "All applications are made through internship vacancy notices on the WHO Careers site using the Stellis recruitment system. There is no way to apply outside it."),
    organization_info="WHO is the United Nations agency for international public health, headquartered in Geneva, Switzerland.",
    eligibility=("- You must be at least 20 years old on the date of application.\n"
                 "- You must be enrolled in a university course leading to a formal qualification in a public health, medical or social field related to WHO's technical work, or in a management, administrative, communications or external relations field. Graduates may apply within 18 months of completing a qualification.\n"
                 "- You must have completed three years of full-time university study before the internship starts.\n"
                 "- You must be fluent in at least one working language of the office of assignment.\n"
                 "- You must hold a valid passport of a WHO Member State.\n"
                 "- You must not be related to a WHO staff member and must not have taken part in the programme before."),
    required_documents="Not specified by the official source on the programme page beyond proof of enrolment or of completion of your last qualification, which is requested before an offer. WHO asks candidates not to send documents until asked.",
    application_procedure=("1. Check internship vacancy notices on the WHO Careers site.\n"
                           "2. Apply through the WHO online recruitment system (Stellis). WHO does not accept internship applications outside Stellis.\n"
                           "3. Each notice has its own requirements and deadline.\n"
                           "4. Before an offer, you give proof of enrolment or completion, a conflict-of-interest declaration and a medical certificate of fitness for work."),
    important_dates="- Internship notices are posted on a continuous basis, each with its own deadline\n- Duration: 6 to 24 weeks, full time",
    language_details="Fluency in at least one working language of the office of assignment.",
    official_source_url="https://www.who.int/careers/internship-programme",
    application_url="https://www.who.int/careers/internship-programme",
    rolling=1, deadline_note="The programme page has no closing date. Each internship notice on the WHO Careers site carries its own deadline.",
    verification_notes="Eligibility, duration, benefits and the Stellis-only application rule read on the official WHO Internship Programme page on 13 Dec 2026. The living-allowance amount and individual notice deadlines are not on that page.",
    international_eligible="yes",
    meta_title="WHO Global Internship Programme | Geneva and Offices",
    meta_description="WHO internships of 6 to 24 weeks at headquarters, regional and country offices, with a living allowance for eligible interns. Apply via Stellis.",
    applicant_notes=("- You need a passport from a WHO Member State and three years of completed university study.\n"
                     "- The living allowance is only for eligible interns who need financial support, and its amount is not stated.\n"
                     "- Do not send documents until WHO asks for them."),
    faq=("Q: Can Pakistani applicants apply?\nA: The page requires a valid passport of a WHO Member State and does not list the Member States. Check the WHO Member State list for your country.\n"
         "Q: Is it paid?\nA: WHO provides a living allowance to eligible selected interns who need financial support, based on a Declaration of Interests form. The amount is not stated.\n"
         "Q: What is the deadline?\nA: There is no fixed date. Each internship notice on the WHO Careers site has its own deadline.\n"
         "Q: Who is eligible?\nA: Students and recent graduates (within 18 months) aged 20 or over in a relevant field who have completed three years of full-time university study.\n"
         "Q: How long is an internship?\nA: A minimum of 6 weeks and a maximum of 24 weeks, full time.\n"
         "Q: How do I apply?\nA: Only through internship vacancy notices on the WHO Careers site, using the Stellis recruitment system.")))

# Candidates researched and then dropped because the zero-duplicate check found the same listing already in the seed.
# They are recorded in ../duplicate_log.md and are NOT published a second time.
SKIPPED_AS_DUPLICATES = {
    "university-of-sydney-vice-chancellors-international-scholarships-semester-2-2027",
    "uppsala-university-global-scholarship-autumn-2027",
    "kth-scholarship-master-programmes-autumn-2027",
    "university-of-helsinki-masters-scholarship-programme-tuition-waivers-2027",
    "erasmus-mundus-joint-master-euroculture-scholarship-2027-2029",
    "erasmus-mundus-joint-master-multidiverse-scholarship-2027-2029",
}
items = [x for x in items if x["slug"] not in SKIPPED_AS_DUPLICATES]

out = pathlib.Path(__file__).with_name("batch03.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
