#!/usr/bin/env python3
"""Batch 10: UK/IE/DE/NZ scholarships (Surrey, Glasgow x3, Stirling x2, Loughborough, Brunel, Waikato, DCU, TUM x2) and four Lund University postdoctoral posts.
Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch10.py -> writes batch10.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, VISA

items = []

# ------------------------------------------------------------------ SURREY
SUR = "https://www.surrey.ac.uk/fees-and-funding/scholarships-and-bursaries/international-excellence-award-postgraduate"
items.append(base(
    kind="scholarship", slug="surrey-international-excellence-award-postgraduate-2027",
    title="University of Surrey International Excellence Award for Master's Students (GBP 5,000, February and September 2027)",
    organization="University of Surrey", organization_type="university", country_code="GB", city="Guildford",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "university"], language_req="unknown",
    field_of_study="Full-time taught master's programmes at the University of Surrey (listed exclusions apply)",
    min_qualification="A conditional offer for a full-time master's programme at Surrey, overseas fee status, self-funded",
    duration="First year of study only, including for two-year courses",
    funding_coverage="GBP 5,000 off tuition fees, applied to tuition only.",
    summary="Surrey gives every eligible self-funded international master's student a GBP 5,000 tuition fee waiver automatically. It applies to starts in February 2027 or September 2027 and is first-come, first-served.",
    overview=("The University of Surrey International Excellence Award is a GBP 5,000 tuition fee waiver for overseas fee-paying students who start a full-time master's programme at Surrey in February 2027 or September 2027. It is open to self-funded students regardless of nationality or domicile. The page says Surrey wants to support bright and ambitious students in joining its academic community, wherever they are from.\n\n"
              "There is no separate application. Eligible students receive a scholarship letter five days after their conditional offer is issued. To accept and secure the award, you must firmly accept your academic offer in the applicant portal and pay the deposit stated in your offer letter. Awards are allocated first-come, first-served, so the page encourages students to complete these steps promptly. If you need a Confirmation of Acceptance for Studies (CAS), the scholarship is shown on that document.\n\n"
              "The award is applied to tuition fees only. It cannot be exchanged for cash or used for accommodation or other university services, and it cannot be combined with the alumni or early bird discount. For two-year master's courses it is valid for the first year only. Several courses are excluded, including MBA, MSc Biotechnology, MSc Food Science and MSc Human Nutrition, so check the exclusions before relying on it."),
    organization_info="The University of Surrey is a public university in Guildford, England.",
    eligibility=("- You must be an overseas fee-paying student and hold a conditional offer for a full-time master's programme at Surrey.\n"
                 "- You must be self-funded. Your tuition fees must be paid with your own or your family's funds, not by a government, employer or another scholarship provider.\n"
                 "- You must not be from the Surrey International Study Centre (SISC).\n"
                 "- Excluded: part-time and distance-learning courses, the MBA, MSc Applied Analytical Chemistry, MSc Artificial Intelligence (Conversion), MSc Biotechnology, MSc Food Science, MSc Human Nutrition and MSc Pharmaceutical Sciences, including their placement options.\n"
                 "- The award is open regardless of nationality or domicile, so Pakistani students who meet these conditions can receive it."),
    required_documents="No scholarship application is needed. You need a conditional offer for an eligible full-time master's programme and must firmly accept it in the applicant portal and pay the required deposit.",
    application_procedure=("1. Apply for an eligible full-time master's programme at Surrey starting in February 2027 or September 2027.\n"
                           "2. If you are eligible, you receive a scholarship letter five days after your conditional offer is issued.\n"
                           "3. Firmly accept your offer in the applicant portal and pay the deposit shown in your offer letter to secure the award.\n"
                           "4. Complete these steps promptly, because awards are first-come, first-served."),
    important_dates="- Eligible starts: February 2027 or September 2027\n- Scholarship letter: five days after the conditional offer\n- Closing date: Not specified by the official source.",
    language_details="Not specified on the scholarship page. The English language requirements of your course apply.",
    official_source_url=SUR, application_url=SUR, rolling=1,
    deadline_note="The page gives no closing date. Awards are allocated first-come, first-served once you accept your offer and pay the deposit, so act promptly.",
    verification_notes="Amount, eligibility, exclusions, automatic award, acceptance steps and combination rules read on the official University of Surrey scholarship page on 13 Dec 2026. The page gives no closing date and does not state the English language requirement.",
    recurring=1, next_cycle_note="Surrey publishes the award for each intake year.",
    meta_title="Surrey International Excellence Award 2027 | GBP 5,000",
    meta_description="Automatic GBP 5,000 tuition waiver for self-funded international master's students starting at Surrey in February or September 2027.",
    applicant_notes=("- There is no application. You are considered once you hold a conditional offer.\n"
                     "- Firmly accept your offer and pay the deposit promptly, because awards are first-come, first-served.\n"
                     "- The award cannot be combined with the alumni or early bird discount.\n"
                     "- Check the list of excluded courses before you apply."),
    faq=("Q: Can Pakistani students receive it?\nA: Yes. It is open to self-funded international fee-paying students regardless of nationality or domicile, if they meet the other conditions.\n"
         "Q: How much is it worth?\nA: GBP 5,000 off tuition fees, for the first year only.\n"
         "Q: Do I need to apply?\nA: No. Eligible students receive a scholarship letter five days after their conditional offer.\n"
         "Q: Is there a deadline?\nA: The page gives no closing date. Awards are first-come, first-served, so accept your offer and pay the deposit promptly.\n"
         "Q: Is IELTS required?\nA: The scholarship page does not state a language requirement. The requirements of your course apply.\n"
         "Q: Can I combine it with other awards?\nA: No. It cannot be combined with the alumni or early bird discount.")))

# ------------------------------------------------------------------ GLASGOW
GL_GREAT = "https://www.gla.ac.uk/scholarships/greatscholarships2027/"
items.append(base(
    kind="scholarship", slug="university-of-glasgow-great-scholarships-2027-pakistan-bangladesh-vietnam",
    title="University of Glasgow GREAT Scholarships 2027 for Students from Pakistan, Bangladesh and Vietnam (GBP 10,000)",
    organization="University of Glasgow", organization_type="university", country_code="GB", city="Glasgow",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="One-year postgraduate taught courses in any subject at Glasgow (excluding the MBA and MSc Research courses)",
    min_qualification="Passport holder of Pakistan, Bangladesh or Vietnam and domiciled there, with an offer for an eligible one-year postgraduate course and all offer conditions met by the deadline",
    duration="One-year postgraduate study",
    funding_coverage="GBP 10,000 tuition fee discount.",
    summary="Glasgow offers 4 GREAT Scholarships, each a GBP 10,000 tuition fee discount, to students from Pakistan, Bangladesh and Vietnam on one-year postgraduate courses. Apply by 30 April 2027.",
    overview=("The University of Glasgow offers 4 GREAT Scholarships 2027, in partnership with the British Council and the GREAT Britain Campaign, to students in Pakistan, Bangladesh and Vietnam who are applying for postgraduate courses in any subject. The MBA and MSc Research courses are excluded, and the eligible courses are listed on the scholarship page. Each scholarship is a GBP 10,000 tuition fee discount for one-year postgraduate study in the UK.\n\n"
              "To be eligible you must hold a passport from one of the three countries, be assessed as international/EU for fee purposes and be domiciled in an eligible country. You must also have applied, accepted a place and met all the conditions of your offer by the scholarship deadline, and you must not receive any other funding from an external body or from the University of Glasgow. This makes the award competitive: only four are offered.\n\n"
              "Glasgow expects successful applicants to be active in their field, with work experience or a proven interest in the subject area, and to act as ambassadors for UK higher education. They are also expected to attend a networking event of all UK-based GREAT scholars. You apply through the University's scholarship portal. The closing date is 30 April 2027 at 11:45 AM UK time, and all decisions are communicated by 14 May 2027."),
    organization_info="The University of Glasgow is a public research university in Glasgow, Scotland, and a registered Scottish charity.",
    eligibility=("- You must be a passport holder of Pakistan, Bangladesh or Vietnam, be assessed as international/EU for fee purposes and be domiciled in one of these countries.\n"
                 "- You must have applied, accepted a place and met all the conditions of your offer by the scholarship deadline.\n"
                 "- You must apply for an eligible one-year postgraduate course. The MBA and MSc Research courses are excluded.\n"
                 "- You must not receive other funding from an external funding body or from the University of Glasgow.\n"
                 "- Successful applicants are expected to be active in the field (work experience or a proven interest), to act as ambassadors for UK higher education and to attend a networking event of UK-based GREAT scholars."),
    required_documents="The page does not list documents beyond the online scholarship application. You need an offer from Glasgow and must have met its conditions by the deadline.",
    application_procedure=("1. Apply for an eligible one-year postgraduate course at Glasgow, accept your place and meet all the conditions of your offer.\n"
                           "2. Click Apply Now on the scholarship page, register on the scholarship portal and complete your application.\n"
                           "3. Submit before 11:45 AM UK time on 30 April 2027.\n"
                           "4. All decisions are communicated by 14 May 2027."),
    important_dates="- Closing date: 30 April 2027, 11:45 AM UK time\n- Decisions communicated by: 14 May 2027",
    language_details="Not specified on the scholarship page. The English language requirements of your course apply.",
    official_source_url=GL_GREAT, application_url=GL_GREAT,
    deadline_date="2027-04-30", deadline_note="The page gives the closing date as 30 April 2027 at 11:45 AM UK time, with decisions by 14 May 2027. The page does not name an intake month.",
    verification_notes="Number of awards, eligible countries (Bangladesh, Pakistan, Vietnam), value, eligibility, expectations, application method, closing date and decision date read on the official University of Glasgow page on 13 Dec 2026. The page does not state the intake month or an English test.",
    recurring=1, next_cycle_note="Glasgow publishes a GREAT Scholarships page for each year.",
    meta_title="Glasgow GREAT Scholarships 2027 for Pakistan",
    meta_description="Four GBP 10,000 GREAT Scholarships at Glasgow for Pakistan, Bangladesh and Vietnam postgraduates. Deadline: 30 April 2027.",
    applicant_notes=("- You must already hold an offer and meet all its conditions by the scholarship deadline.\n"
                     "- Only four awards are offered, so treat this as highly competitive.\n"
                     "- The MBA and MSc Research courses are not eligible.\n"
                     "- You cannot hold other funding from an external body or from Glasgow together with this award."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Pakistan is one of the three eligible countries, with Bangladesh and Vietnam. You must hold a Pakistani passport and be domiciled in Pakistan.\n"
         "Q: How much is the scholarship?\nA: A GBP 10,000 tuition fee discount for one-year postgraduate study.\n"
         "Q: How many awards are there?\nA: Four.\n"
         "Q: What is the deadline?\nA: 30 April 2027 at 11:45 AM UK time. Decisions are communicated by 14 May 2027.\n"
         "Q: Is IELTS required?\nA: The scholarship page does not state a language test. The English requirements of your course apply.\n"
         "Q: Can I hold other funding?\nA: No. You must not receive other funding from an external funding body or from the University of Glasgow.")))

GL_GLS = "https://www.gla.ac.uk/scholarships/globalleadershipscholarship/"
items.append(base(
    kind="scholarship", slug="university-of-glasgow-global-leadership-scholarship-2027-28",
    title="University of Glasgow Global Leadership Scholarship (GBP 10,000, Master's September 2027)",
    organization="University of Glasgow", organization_type="university", country_code="GB", city="Glasgow",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="One-year full-time, in-person taught Master's programmes in any discipline at Glasgow (diplomas and certificates excluded)",
    min_qualification="Grades equivalent to UK first class honours and an offer for a full-time one-year Master's starting in September 2027",
    duration="One year only",
    funding_coverage="GBP 10,000 tuition fee waiver for one year.",
    summary="Glasgow has 350 Global Leadership Scholarships, each a GBP 10,000 tuition fee waiver, for high-achieving international students starting a one-year Master's in September 2027. Pakistan is on the eligible list.",
    overview=("The University of Glasgow has several Global Leadership Scholarships for international and EU fee students starting a postgraduate taught Master's programme in any discipline in the 2027/2028 academic session. The scholarship is a tuition fee waiver of GBP 10,000 for one year only, and the page lists 350 scholarships.\n\n"
              "To be eligible you must show academic excellence, with grades equivalent to UK first class honours, hold an offer for a full-time one-year Master's programme for September 2027 and have international or EU fee status. Diplomas and certificates are not eligible, and only one-year, full-time, in-person Master's programmes qualify, with the exception of the Book and Paper Conservation MPhil and the Textile Conservation MPhil, where the discount is applied to the first year only. Pakistan appears in the long list of eligible countries on the page.\n\n"
              "The scholarship is awarded on a rolling basis. Applicants receive a decision within 6 weeks of receiving their programme offer or submitting their scholarship application, whichever is later. The page says the closing date will be confirmed in due course, usually in late August. Glasgow does not allow scholarships and discounts to be combined, with the exception of the Alumni Discount, and if you are offered more than one the lower-value award is deleted."),
    organization_info="The University of Glasgow is a public research university in Glasgow, Scotland, and a registered Scottish charity.",
    eligibility=("- You must demonstrate academic excellence, with grades equivalent to UK first class honours.\n"
                 "- You must hold an offer for a full-time, one-year, in-person Master's programme starting in September 2027.\n"
                 "- You must have international or EU fee status and be from an eligible country or region. Pakistan is on the list.\n"
                 "- Diplomas and certificates are not eligible.\n"
                 "- Scholarships and discounts cannot be combined, except with the Alumni Discount. If offered more than one, the lower-value award is deleted."),
    required_documents="The page does not list documents beyond the online scholarship application. You need an offer for an eligible programme.",
    application_procedure=("1. Apply for an eligible one-year full-time Master's at Glasgow starting in September 2027.\n"
                           "2. Click Apply on the scholarship page, register on the scholarship portal and submit your application.\n"
                           "3. Expect a decision within 6 weeks of your programme offer or scholarship application, whichever is later."),
    important_dates="- Awarded on a rolling basis, with a decision within 6 weeks\n- Closing date: to be confirmed, usually in late August\n- Programme start: September 2027",
    language_details="Not specified on the scholarship page. The English language requirements of your programme apply.",
    official_source_url=GL_GLS, application_url=GL_GLS, rolling=1,
    deadline_note="The page says applications are awarded on a rolling basis and the closing date will be confirmed in due course, usually in late August.",
    verification_notes="Value, number of awards (350), eligibility, eligible-country list (Pakistan included), rolling basis, decision time and combination rules read on the official University of Glasgow page on 13 Dec 2026. The closing date is not yet confirmed on the page.",
    recurring=1, next_cycle_note="Glasgow publishes the scholarship for each academic session.",
    meta_title="Glasgow Global Leadership Scholarship 2027-28",
    meta_description="GBP 10,000 tuition fee waiver for high-achieving international students starting a one-year Master's at Glasgow in September 2027.",
    applicant_notes=("- Grades equivalent to UK first class honours are required.\n"
                     "- Only one-year, full-time, in-person Master's programmes qualify.\n"
                     "- The closing date is not confirmed yet, and awards are rolling, so apply early.\n"
                     "- You cannot combine it with another Glasgow scholarship, except the Alumni Discount."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Pakistan is on the list of eligible countries on the official page.\n"
         "Q: How much is it worth?\nA: A GBP 10,000 tuition fee waiver for one year only.\n"
         "Q: How many awards are there?\nA: The page lists 350 scholarships.\n"
         "Q: What grades do I need?\nA: Grades equivalent to UK first class honours.\n"
         "Q: What is the deadline?\nA: Awards are made on a rolling basis. The closing date will be confirmed, usually in late August.\n"
         "Q: Is IELTS required?\nA: The scholarship page does not state a language test. The requirements of your programme apply.")))

GL_WC = "https://www.gla.ac.uk/scholarships/worldchangersglasgowscholarship/"
items.append(base(
    kind="scholarship", slug="university-of-glasgow-world-changers-scholarship-2027-28",
    title="University of Glasgow World Changers Scholarship (GBP 5,000, September 2027 and January 2028)",
    organization="University of Glasgow", organization_type="university", country_code="GB", city="Glasgow",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "university"], language_req="unknown",
    field_of_study="Eligible postgraduate programmes at the University of Glasgow",
    min_qualification="A national of an eligible country with international fee status, enrolled on an eligible postgraduate programme",
    duration="Not specified by the official source.",
    funding_coverage="GBP 5,000 tuition fee discount, awarded automatically.",
    summary="Glasgow gives a GBP 5,000 tuition fee discount automatically to eligible international postgraduates from 18 countries, including Pakistan, starting in September 2027 or January 2028. The page says the number of awards is unlimited.",
    overview=("The University of Glasgow announced the World Changers Glasgow Scholarship for September 2027 and January 2028 entry. It recognises applicants from India, Singapore, Nigeria, Thailand, Pakistan, Malaysia, Vietnam, Israel, Jordan, the Palestinian Territories, Syria, Chile, Brazil, Lebanon, Colombia, Mexico, Indonesia and Kenya. The scholarship is a GBP 5,000 tuition fee discount, awarded automatically to all eligible applicants, and the page lists the number of scholarships as unlimited.\n\n"
              "To be eligible you must be enrolled on an eligible postgraduate programme for the September 2027 or January 2028 intake, be a national of one of the eligible countries and have international fee status. The discount cannot be combined with another University scholarship. If you are fully funded by an external sponsor, the offer is automatically withdrawn.\n\n"
              "No separate application is needed. The tuition fee discount is applied at registration, and you receive a message confirming your scholarship soon after you receive your programme offer. This makes it a useful baseline award, although it is smaller than Glasgow's GBP 10,000 Global Leadership and GREAT Scholarships, which have their own conditions."),
    organization_info="The University of Glasgow is a public research university in Glasgow, Scotland, and a registered Scottish charity.",
    eligibility=("- You must be a national of one of the 18 eligible countries. Pakistan is on the list.\n"
                 "- You must have international fee status and be enrolled on an eligible postgraduate programme for September 2027 or January 2028.\n"
                 "- The discount cannot be combined with another University scholarship.\n"
                 "- If you are fully funded by an external sponsor, the scholarship offer is automatically withdrawn."),
    required_documents="No separate application is needed. You need an offer for an eligible postgraduate programme.",
    application_procedure=("1. Apply for an eligible postgraduate programme at Glasgow for September 2027 or January 2028.\n"
                           "2. Eligible nationals receive a message confirming the scholarship soon after the programme offer.\n"
                           "3. The tuition fee discount is applied at registration."),
    important_dates="- Eligible intakes: September 2027 and January 2028\n- Discount applied at registration\n- Closing date: Not specified by the official source.",
    language_details="Not specified on the scholarship page. The English language requirements of your programme apply.",
    official_source_url=GL_WC, application_url=GL_WC, rolling=1,
    deadline_note="The page gives no closing date. The discount is awarded automatically to eligible applicants who hold a programme offer.",
    verification_notes="Eligible nationalities (Pakistan included), value, automatic award, intakes and combination rules read on the official University of Glasgow page on 13 Dec 2026. The page does not state a closing date or an English test.",
    recurring=1, next_cycle_note="Glasgow updates the scholarship for each intake.",
    meta_title="Glasgow World Changers Scholarship 2027-28",
    meta_description="Automatic GBP 5,000 tuition discount at Glasgow for postgraduates from 18 countries including Pakistan, starting September 2027 or January 2028.",
    applicant_notes=("- You are considered automatically once you hold a programme offer.\n"
                     "- You must be a national of an eligible country, not only a resident.\n"
                     "- The discount cannot be combined with another Glasgow scholarship.\n"
                     "- An external sponsor who funds you in full removes the offer."),
    faq=("Q: Can Pakistani students receive it?\nA: Yes. Pakistan is one of the 18 eligible countries, if you are a Pakistani national with international fee status.\n"
         "Q: How much is it worth?\nA: A GBP 5,000 tuition fee discount.\n"
         "Q: Do I need to apply?\nA: No. It is awarded automatically, and the discount is applied at registration.\n"
         "Q: Which intakes are covered?\nA: September 2027 and January 2028.\n"
         "Q: Is there a deadline?\nA: The page gives no closing date.\n"
         "Q: Can I combine it with another Glasgow award?\nA: No. It cannot be combined with another University scholarship.")))

# ------------------------------------------------------------------ STIRLING
ST_PK = "https://www.stir.ac.uk/scholarships/general/postgraduate/postgraduate-pakistan-scholarship/"
items.append(base(
    kind="scholarship", slug="stirling-postgraduate-pakistan-scholarship-2027-28",
    title="University of Stirling Postgraduate Pakistan Scholarship (GBP 4,000, September 2027 and January 2028 Entry)",
    organization="University of Stirling", organization_type="university", country_code="GB", city="Stirling",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "university"], language_req="unknown",
    field_of_study="Eligible full-time postgraduate taught courses at the Stirling campus",
    min_qualification="Living in Pakistan at the point of application, international fee status, self-funded, with an offer for a full-time on-campus postgraduate taught course",
    duration="First year of study",
    funding_coverage="GBP 4,000 tuition fee waiver.",
    summary="Stirling's Postgraduate Pakistan Scholarship waives GBP 4,000 of tuition for self-funded students living in Pakistan who hold an offer for a full-time postgraduate taught course. No separate application is needed.",
    overview=("The University of Stirling's Postgraduate Pakistan Scholarship is open to full-time, on-campus, self-funding students living in Pakistan. It is awarded as a GBP 4,000 tuition fee waiver. The page covers offers for courses starting in September 2026, January 2027, September 2027 and January 2028, so students aiming for the 2027-28 academic year are covered.\n\n"
              "You must have received a conditional or unconditional offer for an eligible postgraduate taught course at Stirling, be classed as an international student for tuition fee purposes, live in Pakistan at the point of application and enter directly into a full-time postgraduate programme delivered at the Stirling campus. The scholarship cannot be combined with any other Stirling scholarship or award, other than the Sports Scholarships. If you are offered more than one Stirling award, the highest-value award is applied.\n\n"
              "No separate application is required. Eligible students are identified automatically during admissions and a scholarship offer is usually sent within one week of receiving an offer to study. To secure the scholarship you pay a GBP 1,000 deposit by the deadline in your scholarship offer letter. Deposit deadlines depend on when you apply: for September 2027 and January 2028 courses they range from 1 February 2027 for applications made between 1 September and 15 December 2026 to 15 July 2027 for applications made between 1 May and 15 June 2027."),
    organization_info="The University of Stirling is a public university in Stirling, Scotland.",
    eligibility=("- You must be living in Pakistan at the point of application and be classed as an international student for fee purposes.\n"
                 "- You must have a conditional or unconditional offer for an eligible postgraduate taught course starting in September 2026, January 2027, September 2027 or January 2028.\n"
                 "- You must enter directly into a full-time postgraduate degree programme at the Stirling campus.\n"
                 "- You must be self-funded.\n"
                 "- The scholarship cannot be combined with another Stirling award, except the Sports Scholarships. The highest-value award applies."),
    required_documents="No separate application is needed. You need an offer, and you must pay the GBP 1,000 scholarship deposit by the date in your scholarship offer letter.",
    application_procedure=("1. Apply for an eligible full-time postgraduate taught course at the Stirling campus.\n"
                           "2. Eligible students are identified automatically, and a scholarship offer is usually sent within one week of receiving an offer to study.\n"
                           "3. Pay the GBP 1,000 deposit by the deadline in your scholarship offer letter to secure the award."),
    important_dates=("- Applications 1 September to 15 December 2026: scholarship deposit deadline 1 February 2027\n"
                     "- Applications 15 December 2026 to 28 February 2027: deposit deadline 1 April 2027\n"
                     "- Applications 1 March to 30 April 2027: deposit deadline 1 June 2027\n"
                     "- Applications 1 May to 15 June 2027: deposit deadline 15 July 2027\n"
                     "- January 2028 entry, applications 16 June to 30 October 2027: deposit deadline 12 November 2027"),
    language_details="Not specified on the scholarship page. The English language requirements of your course apply.",
    official_source_url=ST_PK, application_url=ST_PK, rolling=1,
    deadline_note="There is no application deadline because the award is automatic. The scholarship deposit deadline depends on the date of your course application, between 1 February 2027 and 15 July 2027 for September 2027 and January 2028 courses.",
    verification_notes="Amount, eligibility, automatic identification, GBP 1,000 deposit and deposit deadline table read on the official University of Stirling page on 13 Dec 2026. The deposit table on the page carries the heading of another country's scholarship, which looks like a page error, so only its dates are used here. The page does not state the number of awards.",
    recurring=1, next_cycle_note="Stirling keeps the scholarship page current for each intake.",
    meta_title="Stirling Postgraduate Pakistan Scholarship 2027-28",
    meta_description="GBP 4,000 tuition waiver for self-funded students living in Pakistan who hold an offer for a Stirling postgraduate taught course.",
    applicant_notes=("- You must live in Pakistan when you apply.\n"
                     "- There is no scholarship form, but you must pay the GBP 1,000 deposit by the date in your scholarship offer letter.\n"
                     "- The course must be full-time and on the Stirling campus.\n"
                     "- You cannot combine it with another Stirling scholarship."),
    faq=("Q: Is this scholarship only for Pakistani students?\nA: It is for students living in Pakistan at the point of application, who are self-funded and classed as international for fees.\n"
         "Q: How much is it worth?\nA: A GBP 4,000 tuition fee waiver.\n"
         "Q: Do I apply separately?\nA: No. Eligible students are identified automatically during admissions.\n"
         "Q: Is there a deposit?\nA: Yes. You pay a GBP 1,000 deposit by the deadline in your scholarship offer letter.\n"
         "Q: Which intakes are covered?\nA: September 2026, January 2027, September 2027 and January 2028.\n"
         "Q: Can I combine it with another Stirling scholarship?\nA: No, except the Sports Scholarships. If offered more than one, the highest-value award is applied.")))

ST_VC = "https://www.stir.ac.uk/scholarships/general/postgraduate/vice-chancellors-postgraduate-international-scholarship/"
items.append(base(
    kind="scholarship", slug="stirling-vice-chancellors-postgraduate-international-scholarship-2027-28",
    title="University of Stirling Vice-Chancellor's Postgraduate International Scholarship (GBP 7,000, September 2027 and January 2028)",
    organization="University of Stirling", organization_type="university", country_code="GB", city="Stirling",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="Full-time taught Master's degrees at the Stirling campus (online, MRes and MPhil degrees excluded)",
    min_qualification="A conditional or unconditional offer for a full-time taught Master's, international fee status, self-funded",
    duration="First year of the Master's degree",
    funding_coverage="GBP 7,000 tuition fee waiver.",
    summary="Stirling offers 100 Vice-Chancellor's Postgraduate International Scholarships of GBP 7,000 each to self-funded international Master's students starting in September 2027 or January 2028. Apply through the online form.",
    overview=("The University of Stirling's Vice-Chancellor's Postgraduate International Scholarship is a GBP 7,000 tuition fee waiver for new students in the first year of a Master's degree. It is open to all full-time, self-funding students classed as international for tuition fee purposes. For September 2027 and January 2028 the page lists 100 awards, and it says applications for those intakes are open.\n\n"
              "You must hold a conditional or unconditional offer for an eligible postgraduate taught course, because applications without a valid offer are not assessed. You must start in September 2027 or January 2028, enter directly into a full-time programme at the Stirling campus and be self-funded, so students with external sponsorship or other scholarships are not eligible. Online, MRes and MPhil degrees are excluded, and students progressing from an INTO Pre-Masters course are not eligible. The award cannot be combined with another Stirling scholarship, and the highest-value award is applied if you are offered more than one.\n\n"
              "Applications are submitted through the Vice-Chancellor's Scholarship Application 2027-28 form. They are assessed and added to a wait list as scholarship funding becomes available. If you are offered a scholarship you pay a GBP 1,000 deposit by the deadline in your offer. Stirling aims to inform all applicants of the outcome by 15 July, and the page suggests proceeding on the basis of other available scholarships in the meantime."),
    organization_info="The University of Stirling is a public university in Stirling, Scotland.",
    eligibility=("- You must hold a conditional or unconditional offer for an eligible postgraduate taught course. Applications without a valid offer are not assessed.\n"
                 "- You must be a new student starting in September 2027 or January 2028 and be classed as international for fee purposes.\n"
                 "- You must be self-funded. Students with external sponsorship or other scholarships are not eligible.\n"
                 "- You must enter directly into a full-time programme at the Stirling campus. Online, MRes and MPhil degrees are not eligible.\n"
                 "- Students progressing from an INTO Pre-Masters course are not eligible.\n"
                 "- The award cannot be combined with another Stirling scholarship."),
    required_documents="The online Vice-Chancellor's Scholarship Application 2027-28 and a valid offer for an eligible course. The page does not list other documents.",
    application_procedure=("1. Apply for an eligible full-time postgraduate taught course at the Stirling campus and receive an offer.\n"
                           "2. Submit the Vice-Chancellor's Scholarship Application 2027-28 online.\n"
                           "3. Applications are assessed and added to a wait list as funding becomes available.\n"
                           "4. If you receive an offer, pay the GBP 1,000 deposit by the deadline in your scholarship offer letter."),
    important_dates=("- Applications submitted 1 September to 15 December 2026: offer by 21 December 2026, deposit deadline 1 February 2027\n"
                     "- Applications 15 December 2026 to 28 February 2027: offer by 2 March 2027, deposit deadline 1 April 2027\n"
                     "- Applications 1 March to 30 April 2027: offer by 3 May 2027, deposit deadline 1 June 2027\n"
                     "- Applications 1 May to 15 June 2027: offer by 18 June 2027, deposit deadline 15 July 2027\n"
                     "- January 2028 applications 16 June to 30 October 2027: deposit deadline 12 November 2027"),
    language_details="Not specified on the scholarship page. The English language requirements of your course apply.",
    official_source_url=ST_VC, application_url=ST_VC, rolling=1,
    deadline_note="The page lists application windows rather than one closing date. The last window for September 2027 entry runs from 1 May to 15 June 2027, and for January 2028 entry from 16 June to 30 October 2027.",
    verification_notes="Value, 100 awards for September 2027 and January 2028, eligibility, exclusions, application route and the window and deposit table read on the official University of Stirling page on 13 Dec 2026. The page does not name an English test.",
    recurring=1, next_cycle_note="Stirling publishes the scholarship for each intake year.",
    meta_title="Stirling Vice-Chancellor's PG International Scholarship",
    meta_description="GBP 7,000 tuition waiver, 100 awards, for self-funded international Master's students at Stirling starting September 2027 or January 2028.",
    applicant_notes=("- You need an offer first, because applications without a valid offer are not assessed.\n"
                     "- Applications are placed on a wait list as funding becomes available, so apply early.\n"
                     "- Stirling aims to give every applicant an outcome by 15 July.\n"
                     "- Online, MRes and MPhil degrees are excluded."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. It is open to all international fee-status students who are self-funded and hold an eligible offer.\n"
         "Q: How much is it worth?\nA: A GBP 7,000 tuition fee waiver for the first year of a Master's.\n"
         "Q: How many awards are there?\nA: 100 awards for September 2027 and January 2028.\n"
         "Q: How do I apply?\nA: Submit the Vice-Chancellor's Scholarship Application 2027-28 online after receiving an offer.\n"
         "Q: When is the outcome announced?\nA: Stirling aims to inform all applicants either way by 15 July.\n"
         "Q: Can I combine it with another Stirling scholarship?\nA: No. If you are offered more than one Stirling award, the highest-value one is applied.")))

# ------------------------------------------------------------------ LOUGHBOROUGH
LB = "https://www.lboro.ac.uk/study/postgraduate/fees-funding/masters-funding/future-leaders-scholarship/"
items.append(base(
    kind="scholarship", slug="loughborough-postgraduate-future-leaders-scholarship-september-2027",
    title="Loughborough University Postgraduate Future Leaders Scholarship (GBP 10,000, September 2027)",
    organization="Loughborough University", organization_type="university", country_code="GB", city="Loughborough",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="Postgraduate taught programmes at Loughborough and Loughborough University London",
    min_qualification="An offer for a postgraduate taught programme for September 2027, international fee status, self-funded",
    duration="One academic year",
    funding_coverage="GBP 10,000 off tuition fees for one academic year.",
    summary="Loughborough offers international postgraduate taught students a GBP 10,000 tuition fee discount for showing leadership potential. Apply by 3 May 2027, with decisions by 1 July 2027.",
    overview=("The Loughborough University Future Leaders Scholarship gives international students on a postgraduate taught programme a GBP 10,000 tuition fee discount for one academic year. It is for students who demonstrate their leadership potential and a commitment to achieving extraordinary things, in line with the university's Creating Better Futures strategy. The page lists September 2027 entry and both the Loughborough and London campuses.\n\n"
              "To be considered you must be an international fee-paying student, hold an offer to study a postgraduate taught programme at Loughborough for September 2027 before applying, and be self-funded, able to demonstrate the funds to cover the remaining tuition fees and maintenance costs. Scholarships cannot be combined and you can receive only one. If you are awarded several, the single scholarship with the highest value is honoured.\n\n"
              "You apply by completing the application form linked from the scholarship page. The deadline for applications is 3 May 2027, and Loughborough aims to notify you of its award decisions by 1 July 2027. Questions go to the Global Engagement team."),
    organization_info="Loughborough University is a public research university in Leicestershire, England, with a campus in London.",
    eligibility=("- You must be an international fee-paying student.\n"
                 "- You must hold an offer to study a postgraduate taught programme at Loughborough for September 2027 before you apply.\n"
                 "- You must be self-funded and able to demonstrate funds to cover the remaining tuition fees and maintenance costs.\n"
                 "- You can receive only one scholarship. If awarded several, the highest-value award is honoured."),
    required_documents="The online application form on the scholarship page and an offer for a September 2027 postgraduate taught programme. The page does not list other documents.",
    application_procedure=("1. Apply for a postgraduate taught programme at Loughborough for September 2027 and receive an offer.\n"
                           "2. Complete the Future Leaders Scholarship application form linked from the scholarship page.\n"
                           "3. Submit it by 3 May 2027.\n"
                           "4. Loughborough aims to notify you of its decision by 1 July 2027."),
    important_dates="- Application deadline: 3 May 2027\n- Decisions by: 1 July 2027\n- Programme start: September 2027",
    language_details="Not specified on the scholarship page. The English language requirements of your programme apply.",
    official_source_url=LB, application_url=LB,
    deadline_date="2027-05-03", deadline_note="The page gives 3 May 2027 as the deadline for applications, with award decisions aimed for 1 July 2027.",
    verification_notes="Value, entry year, campuses, eligibility, application route, deadline and decision date read on the official Loughborough University page on 13 Dec 2026. The page does not name an English test or the number of awards.",
    recurring=1, next_cycle_note="Loughborough publishes the scholarship for each entry year.",
    meta_title="Loughborough Future Leaders Scholarship 2027",
    meta_description="GBP 10,000 tuition discount for international students on a Loughborough postgraduate taught programme. Deadline: 3 May 2027.",
    applicant_notes=("- You need an offer before you apply for the scholarship.\n"
                     "- You must show the funds to cover the rest of your tuition and living costs.\n"
                     "- Only one Loughborough scholarship can be held.\n"
                     "- The page does not state how many awards are available."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are an international fee-paying, self-funded student with an offer for a September 2027 postgraduate taught programme.\n"
         "Q: How much is it worth?\nA: A GBP 10,000 tuition fee discount for one academic year.\n"
         "Q: What is the deadline?\nA: 3 May 2027. Loughborough aims to notify decisions by 1 July 2027.\n"
         "Q: Do I need an offer first?\nA: Yes. You must hold an offer for a September 2027 postgraduate taught programme before you apply.\n"
         "Q: Is IELTS required?\nA: The scholarship page does not state a language test. The requirements of your programme apply.\n"
         "Q: Is it for the London campus too?\nA: The page lists London and Loughborough as locations.")))

# ------------------------------------------------------------------ BRUNEL
BR = "https://www.brunel.ac.uk/scholarships/vice-chancellors-postgraduate-international-excellence-award-terms-and-conditions-202728"
items.append(base(
    kind="scholarship", slug="brunel-vice-chancellors-postgraduate-international-excellence-award-2027-28",
    title="Brunel University of London Vice-Chancellor's Postgraduate International Excellence Award 2027/28 (GBP 6,000)",
    organization="Brunel University of London", organization_type="university", country_code="GB", city="London",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="Full-time postgraduate taught and MRes courses at Brunel (PhD, MPhil, PG Cert and PG Dip excluded)",
    min_qualification="A minimum UK 2:1 or equivalent undergraduate degree, an offer for a full-time PGT or MRes course starting September 2027 or January 2028, overseas fee status and self-funding",
    duration="One year, or two years for a two-year full-time course",
    funding_coverage="GBP 6,000 tuition fee reduction for each year, for up to two years on a two-year full-time course.",
    summary="Brunel gives self-funded international Master's students with a UK 2:1 or equivalent a GBP 6,000 fee reduction, with no application form. The advisory deadline is 1 September 2027.",
    overview=("Brunel University of London's Vice-Chancellor's Postgraduate International Excellence Award is a GBP 6,000 fee reduction for self-funded international students on postgraduate taught courses starting in September 2027 or January 2028. It is aimed at outstanding applicants with a minimum UK 2:1 or an equivalent internationally recognised undergraduate qualification.\n\n"
              "There is no application form. You are considered automatically when you meet the academic criteria, hold an offer for a full-time postgraduate taught or MRes course, have paid your GBP 5,000 course deposit and the funds have been received by Brunel. For September entry, all conditions must be met by the advisory deadline of 1 September 2027, and for January 2028 entry by 30 November 2027. The reduction applies for each year for a maximum of one year on a one-year course and two years on a two-year full-time course, and applicants who defer from September 2027 to January 2028 keep the award.\n\n"
              "You must be classed as an overseas fee-paying student and be fully self-funded, so students sponsored by a government or external body are not eligible. The award is not available to postgraduate research applicants such as PhD and MPhil, or to PG Cert and PG Dip courses. The terms say the university can use discretion over the number of awards and the recipients, and its decisions are final."),
    organization_info="Brunel University of London is a public university in Uxbridge, west London, England.",
    eligibility=("- You must hold a minimum UK 2:1 or an equivalent internationally recognised undergraduate qualification.\n"
                 "- You must hold an offer for a full-time postgraduate taught or MRes course starting in September 2027 or January 2028.\n"
                 "- You must be classed as an overseas fee-paying student and be fully self-funded. Sponsored students are not eligible.\n"
                 "- You must pay your GBP 5,000 tuition fee deposit by the advisory deadline.\n"
                 "- The award is not available for PhD, MPhil, PG Cert or PG Dip courses."),
    required_documents="No application form. You need an offer, the required academic qualification and the paid GBP 5,000 deposit.",
    application_procedure=("1. Apply for a full-time postgraduate taught or MRes course at Brunel starting in September 2027 or January 2028.\n"
                           "2. Meet the conditions of your offer and pay the GBP 5,000 tuition fee deposit.\n"
                           "3. Brunel considers you automatically once the deposit is received. The fee reduction is confirmed in September 2027 or January 2028."),
    important_dates="- Advisory deadline for September 2027 entry: 1 September 2027\n- Advisory deadline for January 2028 entry: 30 November 2027\n- Fee reduction confirmed: September 2027 or January 2028",
    language_details="Not specified on the scholarship page. The English language requirements of your course apply.",
    official_source_url=BR, application_url=BR,
    deadline_date="2027-09-01", deadline_note="The page gives 1 September 2027 as the advisory deadline for September 2027 entry (30 November 2027 for January 2028 entry). Brunel advises meeting all conditions by then.",
    verification_notes="Value, eligibility, automatic consideration, deposit, advisory deadlines and exclusions read on the official Brunel University of London page on 13 Dec 2026. The page does not name an English test.",
    recurring=1, next_cycle_note="Brunel publishes the award for each academic year.",
    meta_title="Brunel Postgraduate International Excellence Award",
    meta_description="Automatic GBP 6,000 fee reduction at Brunel for self-funded international Master's students with a UK 2:1. Deadline: 1 September 2027.",
    applicant_notes=("- There is no application form. You must pay the GBP 5,000 deposit to be considered.\n"
                     "- A UK 2:1 or an equivalent degree is the minimum.\n"
                     "- Sponsored students are not eligible, so you must be self-funded.\n"
                     "- Deferring from September 2027 to January 2028 keeps the award."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are classed as overseas fee-paying, self-funded and hold a UK 2:1 or an equivalent degree.\n"
         "Q: How much is the award?\nA: A GBP 6,000 fee reduction for each year, for up to two years on a two-year full-time course.\n"
         "Q: Do I need to apply?\nA: No. You are considered automatically after you pay the GBP 5,000 deposit.\n"
         "Q: What is the deadline?\nA: The advisory deadline is 1 September 2027 for September entry and 30 November 2027 for January 2028 entry.\n"
         "Q: Can sponsored students get it?\nA: No. Students sponsored by a government or external body are not eligible.\n"
         "Q: Is IELTS required?\nA: The award page does not state a language test. The requirements of your course apply.")))

# ------------------------------------------------------------------ WAIKATO
WK_PDF = "https://www.waikato.ac.nz/assets/Uploads/VCIES-2027-Other.pdf"
WK_FAQ = "https://www.waikato.ac.nz/study/scholarships/international-scholarships-faqs/"
items.append(base(
    kind="scholarship", slug="waikato-vice-chancellors-international-excellence-scholarship-2027",
    title="University of Waikato Vice-Chancellor's International Excellence Scholarship 2027 (up to NZ$15,000)",
    organization="University of Waikato", organization_type="university", country_code="NZ", city="Hamilton",
    education_levels=["undergrad", "masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="Undergraduate and postgraduate programmes at Waikato, except PhD and MPhil",
    min_qualification="A new full-time international student with an offer of place and a minimum GPA equivalent of B+ in the qualification used for entry",
    duration="Tenure of 12 months",
    funding_coverage="Tuition fee credit of NZ$8,000 to NZ$15,000, up to NZ$15,000 for undergraduate and up to NZ$10,000 for postgraduate study.",
    summary="Waikato gives new international students an academic-merit tuition credit of up to NZ$15,000 for undergraduate or NZ$10,000 for postgraduate study. Applications are accepted at any time, within trimester cut-offs.",
    overview=("The University of Waikato Vice-Chancellor's International Excellence Scholarship supports talented international applicants who enrol as new students in undergraduate or postgraduate programmes. The scholarships are tuition fee credits paid in NZD, worth up to NZ$15,000 for undergraduate study and up to NZ$10,000 for postgraduate study. The regulation says the value is between NZ$8,000 and NZ$15,000 and is paid in full in the first trimester. The number of awards and each value are set by the selection panel, based on criteria such as GPA equivalency, funding available and the intended programme and its duration.\n\n"
              "To be eligible you must apply to enrol full-time as a new international student, hold a conditional or unconditional offer of place, and have a minimum GPA equivalent of B+ in the qualification used for entry. You must not be eligible for one of the Vice-Chancellor's International Excellence Scholarships for specific countries or regions. You are ineligible if you have already paid tuition fees or applied for a visa, if you come through a sponsoring body, a formal credit-transfer arrangement or an exchange, or if you intend to enrol in a limited-place programme or a postgraduate teaching programme. The scholarship is competitive and not all applicants receive an offer.\n\n"
              "Applications can be submitted at any time, but offshore applicants are not eligible if they apply on or after 30 November for A Trimester offers, 31 May for B Trimester, 31 August for C Trimester or 31 October for H or X Trimester. Applications are not considered within four weeks of the start of each main trimester. Decisions normally take 3 to 4 weeks, and the page says it can take up to eight weeks from the application closing date. Waikato does not offer fully funded scholarships."),
    organization_info="The University of Waikato is a public university in Hamilton, New Zealand.",
    eligibility=("- You must apply to enrol full-time in an undergraduate or postgraduate programme (PhD and MPhil excluded) as a new international student and hold a conditional or unconditional offer of place.\n"
                 "- You need a minimum GPA equivalent of B+ in the qualification used to gain entrance to Waikato.\n"
                 "- You must not be eligible for a country- or region-specific Vice-Chancellor's International Excellence Scholarship.\n"
                 "- Ineligible: students who have paid tuition fees or applied for a visa at the time of application, who come through a sponsoring body, a formal credit-transfer arrangement with a partner institution, or an exchange, or who intend to enrol in a limited-place programme or a postgraduate teaching programme.\n"
                 "- Recipients must study full-time on campus in New Zealand and keep international fee-paying status during the tenure."),
    required_documents=("- Your conditional or unconditional offer of place from Waikato, uploaded with the scholarship application.\n"
                        "- A statement of why you want to study at Waikato and how you will be a global ambassador for the university."),
    application_procedure=("1. Apply to enrol at Waikato and receive a conditional or unconditional offer of place.\n"
                           "2. Use the Scholarships tab in your MyWaikato portal to apply for the Vice-Chancellor's International Excellence Scholarship before the closing date for your trimester intake.\n"
                           "3. Upload your offer of place and explain why you want to study at Waikato and how you would be a global ambassador.\n"
                           "4. The result is posted in MyWaikato, and an offer is valid for 14 days."),
    important_dates=("- Cut-off for offshore applicants, A Trimester offers: 30 November\n- B Trimester offers: 31 May\n- C Trimester offers: 31 August\n- H or X Trimester offers: 31 October\n"
                     "- Applications are not considered within four weeks of the start of A, B and C Trimesters\n- Decisions normally within 3 to 4 weeks"),
    language_details="Not specified in the scholarship regulation. The English requirements of your programme apply.",
    official_source_url=WK_PDF, application_url=WK_FAQ, rolling=1,
    deadline_note="Applications can be submitted at any time, but offshore applicants are ineligible if they apply on or after the cut-off for their trimester (30 November, 31 May, 31 August or 31 October). The regulation does not print a year for these dates.",
    verification_notes="Value, eligibility, exclusions, trimester cut-offs, application steps and processing times read on the official Waikato regulation (PDF) and the university's international scholarships FAQ on 13 Dec 2026. The regulation is titled 2027 but prints the cut-off dates without a year.",
    recurring=1, next_cycle_note="Waikato issues a new regulation for each year.",
    meta_title="Waikato International Excellence Scholarship 2027",
    meta_description="Waikato tuition credit of up to NZ$15,000 for new international undergraduates and NZ$10,000 for postgraduates, based on academic merit.",
    applicant_notes=("- You need an offer of place before you can apply.\n"
                     "- Do not pay fees or apply for a visa before you apply, because that makes you ineligible.\n"
                     "- Check the cut-off date for your trimester, and do not apply within four weeks of the start of the trimester.\n"
                     "- The scholarship is competitive, and the panel's decisions are final."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. It is open to new international students with a B+ GPA equivalent who meet the other conditions. Check that you are not eligible for a country-specific Vice-Chancellor's scholarship.\n"
         "Q: How much is it worth?\nA: Up to NZ$15,000 for undergraduate and up to NZ$10,000 for postgraduate study, as a tuition fee credit.\n"
         "Q: When can I apply?\nA: At any time, but offshore applicants are ineligible if they apply on or after 30 November (A Trimester), 31 May (B), 31 August (C) or 31 October (H or X).\n"
         "Q: How long does a decision take?\nA: Normally 3 to 4 weeks, and the FAQ says up to eight weeks from the closing date.\n"
         "Q: Can PhD students apply?\nA: No. PhD and MPhil programmes are not covered.\n"
         "Q: Is it fully funded?\nA: No. Waikato does not offer fully funded scholarships, so you must cover the remaining costs.")))

# ------------------------------------------------------------------ DCU
DCU = "https://www.dcu.ie/global/international-faculty-scholarshipsbursaries"
items.append(base(
    kind="scholarship", slug="dcu-international-scholarships-non-eu-students-2027-28",
    title="DCU International Scholarships for Non-EU Students 2027-28 (Fee Reductions of EUR 1,850 to EUR 6,100)",
    organization="Dublin City University (DCU)", organization_type="university", country_code="IE", city="Dublin",
    education_levels=["undergrad", "masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="Listed undergraduate and postgraduate programmes in the Humanities and Social Sciences, Engineering and Computing, Business and Science and Health faculties",
    min_qualification="A non-EU applicant with an offer for an eligible DCU programme",
    duration="First year, on the full-time 2027-2028 non-EU tuition fee",
    funding_coverage="Fee reduction of EUR 2,000 (Humanities and Social Sciences), EUR 4,400 (Engineering and Computing), EUR 2,000 (Business) and EUR 4,500 or 5,000 (Science and Health) for listed Master's programmes; EUR 1,850 to EUR 6,100 for listed undergraduate programmes.",
    summary="DCU automatically considers non-EU applicants for faculty scholarships that reduce 2027-28 tuition by EUR 1,850 to EUR 6,100, depending on programme. No separate application is needed.",
    overview=("Dublin City University offers partial merit-based scholarships to some non-EU students, and you are automatically considered when you apply to DCU as a non-EU student. The official page for 2027-28 lists faculty-level International Scholarships for the Humanities and Social Sciences, Engineering and Computing, DCU Business School and Science and Health. Successful recipients receive a fee reduction on the full-time 2027-2028 non-EU tuition fee, applied directly to the student account.\n\n"
              "For listed Master's programmes the reductions are EUR 2,000 in Humanities and Social Sciences (all postgraduate programmes), EUR 4,400 in Engineering and Computing (MEng Mechanical and Manufacturing Engineering, MSc Computing, MEng Electronic and Computer Engineering and MSc Electronic and Computer Technology), EUR 2,000 in the Business School (for example MSc Finance, Management and Business Analytics), and EUR 5,000 or EUR 4,500 in Science and Health depending on the MSc programme. Undergraduate reductions listed for 2027-28 run from EUR 1,850 to EUR 6,100.\n\n"
              "All non-EU applications to the relevant faculty are automatically considered, and only successful recipients are notified by email. A recipient of a DCU International scholarship is not considered for another DCU scholarship such as the Merit Scholarship. The page states no application deadline for the scholarships, so check DCU's admission deadlines for your programme."),
    organization_info="Dublin City University is a public university in Dublin, Ireland.",
    eligibility=("- You must be a non-EU applicant who has received an offer for an eligible DCU programme listed on the official page.\n"
                 "- All non-EU applications to a full-time programme in the relevant faculty are automatically considered. There is no separate application.\n"
                 "- A recipient of a DCU International scholarship is not considered for another DCU scholarship, such as the Merit Scholarship.\n"
                 "- Check the programme lists on the official page, because each faculty scholarship covers only the programmes named."),
    required_documents="No scholarship application or documents are needed. You apply for an eligible programme, and DCU contacts successful recipients by email.",
    application_procedure=("1. Choose an eligible programme from the lists on the official page.\n"
                           "2. Apply for the programme as a non-EU applicant through DCU admissions.\n"
                           "3. DCU automatically considers you, and the reduction is applied directly to your student account if you succeed.\n"
                           "4. Only successful recipients are notified, by email."),
    important_dates="- Scholarship deadline: Not specified by the official source.\n- Applies to the full-time 2027-2028 non-EU tuition fee",
    language_details="Not specified on the scholarship page. The English language requirements of your programme apply.",
    official_source_url=DCU, application_url=DCU, rolling=1,
    deadline_note="The page states no scholarship deadline because applicants are considered automatically. Use DCU's admission deadlines for your programme.",
    verification_notes="Faculty scholarship amounts, eligible programme lists, automatic consideration and notification read on the official DCU international scholarships page on 13 Dec 2026. The page states no deadline and no English test.",
    recurring=1, next_cycle_note="DCU publishes a new page for each academic year.",
    meta_title="DCU International Scholarships 2027-28 for Non-EU",
    meta_description="Automatic DCU fee reductions of EUR 1,850 to EUR 6,100 for non-EU students on listed 2027-28 programmes, with no separate application.",
    applicant_notes=("- You do not apply for the scholarship. You apply for a programme as a non-EU student.\n"
                     "- Amounts depend on the faculty and the programme, so check the list for your course.\n"
                     "- Receiving a DCU International scholarship rules out a DCU Merit Scholarship.\n"
                     "- Only successful recipients are told."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. Pakistan is outside the EU, so Pakistani applicants to eligible programmes are automatically considered.\n"
         "Q: How much is it worth?\nA: EUR 2,000 to EUR 5,000 on the listed Master's programmes and EUR 1,850 to EUR 6,100 on the listed undergraduate programmes.\n"
         "Q: Do I need to apply?\nA: No. All non-EU applications to the relevant faculty are automatically considered.\n"
         "Q: Is there a deadline?\nA: The page states no scholarship deadline.\n"
         "Q: Can I get a Merit Scholarship too?\nA: No. A recipient of a DCU International scholarship is not considered for another DCU scholarship.\n"
         "Q: Is IELTS required?\nA: The scholarship page does not state a language test. The requirements of your programme apply.")))

# ------------------------------------------------------------------ TUM
TUM = "https://www.tum.de/en/studies/fees/tuition/scholarships-and-waivers"
TUM_MERIT_FORM = "https://stipendienunderlaesse.tum.de/datenabfrage/NonEUMasterLeistung27S"
TUM_NEED_FORM = "https://stipendienunderlaesse.tum.de/datenabfrage/NonEUMasterBeduerftigkeit27S"
items.append(base(
    kind="scholarship", slug="tum-waiver-scholarship-high-achieving-masters-students-non-eu",
    title="TUM Waiver Scholarship for High-Achieving Master's Students from Non-EU Countries (Summer Semester 2027)",
    organization="Technical University of Munich (TUM)", organization_type="university", country_code="DE", city="Munich",
    education_levels=["masters"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"], language_req="unknown",
    field_of_study="Master's degree programmes at TUM that charge tuition fees to international students from non-EU/EEA countries",
    min_qualification="About to enrol in, or in the first semester of, a TUM Master's degree, subject to tuition fees for non-EU/EEA students, with top results in the qualification used for admission",
    duration="Two semesters, and you may reapply",
    funding_coverage="Waiver of the tuition fees for international students from non-EU/EEA countries for two semesters. No funds are paid out.",
    summary="TUM waives non-EU tuition fees for two semesters for high-achieving Master's students, judged by a class-rank certificate. The summer semester 2027 window closes on 15 January 2027.",
    overview=("The Technical University of Munich offers a waiver scholarship for high-achieving students who are about to enrol in a Master's degree programme at TUM or are in the first semester of one. Scholarships are awarded on the academic performance at the institution where you obtained the qualification required for admission, and the number of scholarships is limited. Successful applicants are generally granted a waiver of the tuition fees for international students from non-EU/EEA countries for two semesters. You may reapply, and no funds are paid directly.\n\n"
              "Application periods are 1 November to 15 January for the following summer semester and 1 January to 31 May for the following winter semester. The summer semester 2027 form is linked from the official page. You apply online using the application number you receive in TUMonline after applying for your degree programme. To assess your results you must provide an official ranking certificate from the institution where you obtained the qualification for admission, showing your percentage rank or rank and cohort size, among other details.\n\n"
              "If the electronic certificate has no valid online verification code or qualified electronic signature and seal, you must send the original by post so that it arrives within two weeks after the end of the application period, by 29 January for the summer semester or 14 June for the winter semester. Decisions are announced in the scholarship application portal, and you must confirm acceptance there by the stated deadline."),
    organization_info="The Technical University of Munich (TUM) is a public research university in Munich, Germany.",
    eligibility=("- You must be about to enrol in a TUM Master's degree programme, or be in the first semester of one, and be required to pay tuition fees as an international student from a non-EU/EEA country.\n"
                 "- Scholarships are based on your academic performance at the institution where you obtained the qualification required for your Master's admission.\n"
                 "- You need an official ranking certificate showing your percentage rank or your rank and cohort size, with a valid verification.\n"
                 "- Applications must be submitted before the semester for which the waiver is requested. The number of scholarships is limited."),
    required_documents=("- An official ranking certificate from the institution where you obtained your admission qualification, including the issuer's name, address, contact details, your name and date of birth, your rank or percentage, the cohort definition and the date of issue.\n"
                        "- Proof of verification (an online verification code, a qualified electronic signature and seal, or an ink stamp and handwritten signature, with the original sent by post if needed).\n"
                        "- Your TUMonline application number. Documents must be in German or English, with certified translations.\n"),
    application_procedure=("1. Apply for a Master's degree programme at TUM and note your application number in TUMonline.\n"
                           "2. Submit the waiver scholarship application online during the application period, using the summer semester 2027 form.\n"
                           "3. Upload your ranking certificate. If it lacks a valid verification, post the original so that it arrives by 29 January 2027.\n"
                           "4. Check the scholarship application portal for the decision, and confirm acceptance there by the stated deadline."),
    important_dates=("- Summer semester 2027: application period 1 November 2026 to 15 January 2027; originals by post by 29 January 2027\n"
                     "- Winter semester 2027/28: application period 1 January to 31 May 2027; originals by post by 14 June 2027"),
    language_details="Not specified on the scholarship page. Supporting documents must be in German or English.",
    official_source_url=TUM, application_url=TUM_MERIT_FORM,
    deadline_date="2027-01-15", deadline_note="The page gives 1 November to 15 January for the following summer semester (15 January 2027 for summer semester 2027) and 1 January to 31 May for the following winter semester.",
    verification_notes="Eligibility, coverage, application periods, ranking-certificate requirements and the summer semester 2027 form link read on the official TUM scholarships and waivers page on 13 Dec 2026. The page does not state the tuition fee amount or the number of awards.",
    recurring=1, next_cycle_note="TUM opens the application windows every semester.",
    meta_title="TUM Waiver Scholarship for Master's Students",
    meta_description="TUM waives non-EU tuition fees for two semesters for high-achieving Master's students. Deadline: 15 January 2027 for summer 2027.",
    applicant_notes=("- You need your TUMonline application number, so apply for the degree programme first.\n"
                     "- The ranking certificate must be verified, or the original must arrive by post by 29 January 2027.\n"
                     "- The waiver is applied to tuition fees. No money is paid to you.\n"
                     "- The winter semester 2027/28 window runs from 1 January to 31 May 2027."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are required to pay tuition fees as a non-EU/EEA student and are about to enrol in, or are in the first semester of, a TUM Master's programme.\n"
         "Q: What does it cover?\nA: A waiver of the tuition fees for international students from non-EU/EEA countries for two semesters. No funds are paid out.\n"
         "Q: What is the deadline?\nA: 15 January 2027 for the summer semester 2027, and 31 May 2027 for the winter semester 2027/28.\n"
         "Q: What document do I need?\nA: An official ranking certificate from the institution where you obtained your admission qualification.\n"
         "Q: Can I reapply?\nA: Yes. The page says you may reapply for the scholarship.\n"
         "Q: Is a language test required?\nA: The scholarship page does not state one. Documents must be in German or English.")))

items.append(base(
    kind="scholarship", slug="tum-waiver-scholarship-financial-need-bachelors-masters-non-eu",
    title="TUM Waiver Scholarship Based on Financial Need for Non-EU Bachelor's and Master's Applicants (Summer Semester 2027)",
    organization="Technical University of Munich (TUM)", organization_type="university", country_code="DE", city="Munich",
    education_levels=["undergrad", "masters"], funding_types=["partially_funded", "tuition_waiver", "need", "university"], language_req="unknown",
    field_of_study="Bachelor's and Master's degree programmes at TUM that charge tuition fees to international students from non-EU/EEA countries",
    min_qualification="A TUM applicant starting studies who cannot cover the tuition fees because of financial hardship and who is subject to non-EU/EEA tuition fees",
    duration="Standard duration of the degree programme, extendable by up to two semesters",
    funding_coverage="Waiver of the tuition fees for international students from non-EU/EEA countries for the standard duration of the degree programme. No funds are paid out.",
    summary="TUM waives non-EU tuition fees for the standard duration of the degree for applicants who cannot cover them. The Master's window for summer semester 2027 closes on 15 January 2027; the Bachelor's window is 15 May to 15 July.",
    overview=("The Technical University of Munich offers a waiver scholarship based on financial need to Bachelor's and Master's applicants who are beginning their studies at TUM and cannot cover the tuition fees because of financial hardship. Successful applicants receive the waiver starting in their first semester, and the number of scholarships is limited. The waiver covers the tuition fees for international students from non-EU/EEA countries for the standard duration of the degree programme, and no funds are paid out directly.\n\n"
              "Master's applicants apply between 1 November and 15 January for the following summer semester, or between 1 January and 31 May for the following winter semester. Bachelor's applicants apply between 15 May and 15 July for the following winter semester. The summer semester 2027 Master's form is linked from the official page. You need the application number you receive in TUMonline after applying for your degree programme.\n\n"
              "To assess financial need you must submit supporting documents such as bank statements from the past 18 months, and documents relating to your parents and spouse. The complete list is in the application form. A recipient who expects to study beyond the standard duration can ask for an extension of up to two additional semesters, if they remain entitled to take exams and the financial need persists."),
    organization_info="The Technical University of Munich (TUM) is a public research university in Munich, Germany.",
    eligibility=("- You must be beginning your studies at TUM in a Bachelor's or Master's programme and be required to pay tuition fees as an international student from a non-EU/EEA country.\n"
                 "- You must be unable to cover the tuition fees because of financial hardship, and document this in the application.\n"
                 "- The number of scholarships is limited.\n"
                 "- Extensions beyond the standard duration are possible for a maximum of two additional semesters if financial need persists and you remain entitled to take exams."),
    required_documents=("- Supporting documents for financial need, such as bank statements from the past 18 months.\n"
                        "- Documents relating to your parents and spouse. The complete list is in the application form.\n"
                        "- Your TUMonline application number. Documents must be in German or English, with certified translations."),
    application_procedure=("1. Apply for a Bachelor's or Master's programme at TUM and note your application number in TUMonline.\n"
                           "2. Submit the financial-need application online during the application period (the Master's summer semester 2027 form is linked on the official page).\n"
                           "3. Upload the supporting documents listed in the form.\n"
                           "4. Check the scholarship application portal for the decision and confirm acceptance by the stated deadline."),
    important_dates=("- Master's, summer semester 2027: 1 November 2026 to 15 January 2027\n- Master's, winter semester 2027/28: 1 January to 31 May 2027\n- Bachelor's, winter semester: 15 May to 15 July"),
    language_details="Not specified on the scholarship page. Supporting documents must be in German or English.",
    official_source_url=TUM, application_url=TUM_NEED_FORM,
    deadline_date="2027-01-15", deadline_note="The Master's window for summer semester 2027 closes on 15 January 2027. The Bachelor's window for the winter semester runs from 15 May to 15 July.",
    verification_notes="Eligibility, coverage, application periods, supporting documents and the Master's summer semester 2027 form link read on the official TUM scholarships and waivers page on 13 Dec 2026. The page does not state the tuition fee amount or the number of awards.",
    recurring=1, next_cycle_note="TUM opens the application windows every semester or year.",
    meta_title="TUM Financial Need Waiver Scholarship, Non-EU",
    meta_description="TUM tuition fee waiver for non-EU Bachelor's and Master's applicants in financial need. Master's deadline: 15 January 2027.",
    applicant_notes=("- You need your TUMonline application number before you can submit the form.\n"
                     "- Prepare 18 months of bank statements and the documents about your parents and spouse early.\n"
                     "- The waiver is applied to tuition fees, and no money is paid to you.\n"
                     "- Bachelor's applicants have a different window, from 15 May to 15 July."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are required to pay non-EU/EEA tuition fees at TUM and can show financial hardship.\n"
         "Q: What does it cover?\nA: A waiver of the non-EU/EEA tuition fees for the standard duration of the degree. No funds are paid out.\n"
         "Q: What is the Master's deadline?\nA: 15 January 2027 for summer semester 2027, and 31 May 2027 for the winter semester 2027/28.\n"
         "Q: What about Bachelor's applicants?\nA: They apply between 15 May and 15 July for the following winter semester.\n"
         "Q: What documents are needed?\nA: Supporting documents such as bank statements from the past 18 months and documents about your parents and spouse.\n"
         "Q: Can it be extended?\nA: Yes, for a maximum of two additional semesters if financial need persists and you remain entitled to take exams.")))

# ------------------------------------------------------------------ LUND POSTDOCS
LU_INFO = "Lund University, founded in 1666, has around 46,000 students and 8,500 staff in Lund, Helsingborg and Malmo in Sweden. "
LUV = "https://lu.varbi.com/en/what:job/jobID:"
PD_NOTE = "The vacancy page does not state the monthly salary."

items.append(acad_job(
    slug="lund-university-postdoc-computational-biology-spatial-omics-992837",
    url=LUV + "992837/",
    title="Postdoctoral Research Fellow in Computational Biology (Spatial Omics), Lund University Faculty of Medicine",
    org="Lund University, Faculty of Medicine (Fenyo research group)", city="Lund",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary="A two-year postdoctoral post at Lund University, with a possible third year, to develop machine-learning methods for spatial omics data from human tumour tissue. Start 1 February 2027 or as agreed. Apply by 7 January 2027.",
    paras=["The research group led by David Fenyo at Lund University develops computational and machine-learning methods to integrate multi-omics data, tissue imaging and electronic health record data, in order to understand disease biology and improve patient care. The group is seeking a postdoctoral researcher to lead the development and application of computational methods for analysing spatial omics data from human tumour tissue.",
           "Depending on your interests, the work may focus on representation learning for spatial omics, mechanistic generative models of tissue, spatial inference and multimodal integration, or translational analysis linking the tumour microenvironment to outcomes and response to immune checkpoint inhibitors in endometrial and cervical cancer. The project is computational, and you are expected to contribute your own ideas. Duties include method development, publishing as first author, writing reusable software, supervising doctoral and master's students and contributing to grant applications.",
           "The position is fixed-term, full-time (100%) for two years, with the possibility of a third year. The start date is 1 February 2027 or as agreed, and the work is expected to be carried out mainly on site in Lund. The working language of the group is English, and knowledge of Swedish is not required."],
    org_info=LU_INFO + "The Faculty of Medicine has about 1,800 employees and 2,700 students in Lund and Malmo.",
    req=["A doctoral degree or equivalent foreign degree in bioinformatics, computational biology, computer science, statistics, physics, engineering or another relevant field, completed by the time the employment decision is made.",
         "Documented experience in developing computational methods for high-dimensional biological data, supported by scientific publications.",
         "Very good programming skills, including Python and R, and experience working in Linux environments and with high-performance computing or cloud systems.",
         "Very good written and spoken English, and a documented ability to work independently and drive research projects forward.",
         "Meriting: a doctoral degree awarded no more than three years before the deadline, experience with spatial or single-cell data, image analysis, machine learning, software engineering and knowledge of cancer biology."],
    docs=["A cover letter describing your motivation and how your qualifications match the focus of the position.", "Your doctoral degree certificate.", "A CV or equivalent document.",
          "Any other documents you wish to submit, such as academic transcripts, contact details for referees or letters of recommendation."],
    how=["Read the advert on the Lund University recruitment system.", "Submit your application through the system by 7 January 2027 with the documents listed above."],
    dates="- Application deadline: 7 January 2027\n- Start date: 1 February 2027 or as agreed\n- Contract: two years, with possible extension to a third year",
    lang="Very good written and spoken English is required. Swedish is not required.", deadline="2027-01-07",
    deadline_note="The Lund University vacancy list shows 7 January 2027 as the last application date.",
    notes=("Duties, requirements, terms and documents read on the official Lund University vacancy page on 13 Dec 2026; the last application date is taken from the university's vacancy listing. "
           "The page leaves the monthly salary blank and does not mention visa sponsorship. It names the group leader and an HR partner; no contact details are repeated here."),
    meta_title="Postdoc in Computational Biology (Spatial Omics) | Lund",
    meta_desc="Two-year postdoctoral post on machine learning for spatial omics in tumour tissue at Lund University. Deadline: 7 January 2027.",
    tips=["The deadline is close, so prepare the degree certificate and cover letter now.", "Python and R skills and experience with high-dimensional biological data are central.", "The group's working language is English."],
    deadline_text="7 January 2027.", degree_q="Do I need a PhD?",
    degree_a="Yes. A doctoral degree in bioinformatics, computational biology, computer science, statistics, physics, engineering or a related field must be completed by the time the employment decision is made.",
    contract_a="Two years full-time, with the possibility of extension for a third year.",
    extra_faq=[("Do I need to speak Swedish?", "No. Knowledge of Swedish is not required, and the working language of the group is English.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-postdoc-public-international-law-middle-east-997507",
    url=LUV + "997507/",
    title="Post-Doctoral Fellow in Public International Law in the Middle East, Lund University Faculty of Law (CMES)",
    org="Lund University, Faculty of Law and Centre for Advanced Middle Eastern Studies (CMES)", city="Lund",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary="A fully funded two-year postdoctoral post in public international law at Lund University's Faculty of Law, affiliated with the Centre for Advanced Middle Eastern Studies. Start 1 May 2027 or by agreement. Apply by 18 January 2027.",
    paras=["The Centre for Advanced Middle Eastern Studies (CMES) and the Faculty of Law at Lund University announce one postdoctoral fellowship in public international law, with a focus on geopolitics, conflict and regional cooperation in the Middle East. The position is fully funded for two years and based at the Faculty of Law, with affiliation to CMES, which coordinates the Strategic Research Area The Middle East in the Contemporary World.",
           "The project examines how international law is interpreted, applied, mobilised, contested and put into practice in contexts of war, armed conflict, political violence and humanitarian crisis in the present Middle East. Research tasks include data collection with quantitative and qualitative methods, analysis, publishing in scholarly journals, presenting at conferences and outreach. Duties are mainly research but include teaching of up to 20 per cent of working time, and the fellow is offered at least three weeks of training in higher education teaching and learning.",
           "The fixed-term full-time employment lasts two years, with a first day of 1 May 2027 or by agreement. The assessment places emphasis on research expertise, strong subject-matter expertise in international law, previous research related to the Middle East and North Africa and the submitted research plan."],
    org_info=LU_INFO + "The Faculty of Law is one of the university's four founding faculties, with about 2,000 students and around 160 staff members including 40 doctoral students.",
    req=["A doctoral degree in legal science or a degree deemed equivalent. The certificate must be received no later than three days after the application deadline.",
         "Primarily eligible: applicants who completed the doctoral degree no more than three years before the deadline, unless special grounds apply.",
         "Excellent skills in written academic English, and strong subject-matter expertise in international law.",
         "Meriting: previous research on international law, humanitarian law, martial law or transitional justice in the MENA region, and the capacity to work in an international cross-disciplinary team."],
    docs=["A personal letter and a brief CV.", "A copy of the doctoral degree certificate and certificates of other relevant experience and competencies.",
          "A research project plan (including a publication plan) of at most 5 pages, written in English.", "A list of your PhD thesis and two other academic texts for assessment, plus the thesis and the two texts.",
          "A short description of your teaching qualifications."],
    how=["Read the advert on Lund University's recruitment system, Varbi.", "Apply through Varbi by 18 January 2027, and make sure the application is complete.", "Remember that application documents are generally public."],
    dates="- Application deadline: 18 January 2027\n- First day of employment: 1 May 2027 or by agreement\n- Contract: two years, fixed-term",
    lang="Excellent written academic English is required.", deadline="2027-01-18",
    deadline_note="The Lund University vacancy list shows 18 January 2027 as the last application date.",
    notes=("Project, duties, requirements, documents and terms read on the official Lund University vacancy page on 13 Dec 2026; the last application date is taken from the university's vacancy listing. "
           "The page leaves the monthly salary blank and does not mention visa sponsorship. It names an HR manager, the CMES director and a professor; no contact details are repeated here."),
    meta_title="Postdoc in Public International Law, Middle East | Lund",
    meta_desc="Fully funded two-year postdoc in public international law and the Middle East at Lund University's Faculty of Law. Deadline: 18 January 2027.",
    tips=["The research plan must be in English and at most 5 pages.", "Applications are generally public documents.", "The doctoral certificate must reach Lund within three days after the deadline."],
    deadline_text="18 January 2027.", degree_q="Do I need a doctorate?",
    degree_a="Yes. You need a doctoral degree in legal science or an equivalent degree. Those who completed it within three years before the deadline are primarily eligible.",
    contract_a="Fixed-term full-time employment for two years, with a first day of 1 May 2027 or by agreement.",
    extra_faq=[("Is teaching part of the job?", "Yes, up to 20 per cent of working time, and the fellow is offered at least three weeks of training in higher education teaching and learning.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-postdoc-ai-design-protein-semiconductor-materials-987542",
    url=LUV + "987542/",
    title="Post-Doctoral Fellow in AI-Based Design of De Novo Protein-Semiconductor Functional Materials, Lund University",
    org="Lund University, Faculty of Science (Department of Chemistry)", city="Lund",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary="A fixed-term postdoctoral post of up to two years at Lund University, using AI protein design to build protein-semiconductor two-dimensional materials. Start 1 February 2027 or as agreed. Apply by 8 January 2027.",
    paras=["This postdoctoral post at Lund University focuses on AI-based protein design for generating programmable protein-semiconductor two-dimensional metamaterials. The project uses de novo designed proteins as nanoscale construction systems for semiconductor materials, combining AI-driven protein design, protein self-assembly, semiconductor nanotechnology and solid-state physics. Early-stage researchers in the programme join the WISE Research School, a nationwide programme of seminars, courses and research visits.",
           "Duties include developing computational pipelines for the de novo design of proteins and self-assembling systems, producing and characterising designed proteins, building high-throughput screening approaches, developing protein-semiconductor two-dimensional materials and carrying out structural, optical and functional characterisation. The post also includes teaching of no more than 20 per cent, supervision of degree projects and doctoral students and seeking external research funding.",
           "The employment is full-time and fixed-term, for a maximum of two years, with a first day of 1 February 2027 or as agreed. The position is a career development post, assessed mainly on research qualifications and potential."],
    org_info=LU_INFO + "The Faculty of Science has about 730 employees and 330 PhD students and works across astronomy, biology, physics, geosciences, chemistry, mathematics and environmental sciences.",
    req=["A PhD, or an international degree deemed equivalent, in a field relevant to the post such as protein design, computational bioinformatics or hybrid materials, completed no more than three years before the employment decision (earlier under special circumstances).",
         "Very good oral and written English.",
         "Research experience in at least one of: use and development of de novo protein design pipelines, or high-throughput functional screening of proteins or nanomaterials.",
         "Ability to work in an interdisciplinary environment combining computational and experimental approaches, and teaching skills.",
         "Meriting: experience with AI models for molecular or materials design, nanoscale characterisation of inorganic materials, biomineralisation and high-throughput experimentation."],
    docs=["A PDF in English containing your CV with a list of publications.", "A general description of past research and future research interests (no more than three pages).", "Contact information for at least two references.",
          "A copy of your doctoral degree certificate and any other certificates or grades you want considered.", "Your GitHub or GitLab profile if available."],
    how=["Read the advert on the Lund University recruitment system.", "Compile the documents above into one PDF written in English.", "Submit it through the system by 8 January 2027."],
    dates="- Application deadline: 8 January 2027\n- First day of employment: 1 February 2027 or as agreed\n- Contract: up to two years, fixed-term",
    lang="Very good oral and written English is required.", deadline="2027-01-08",
    deadline_note="The Lund University vacancy list shows 8 January 2027 as the last application date.",
    notes=("Subject, duties, qualifications, terms and application instructions read on the official Lund University vacancy page on 13 Dec 2026; the last application date is taken from the university's vacancy listing. "
           "The page leaves the monthly salary blank and does not mention visa sponsorship. It names the principal investigator and an HR contact; no contact details are repeated here."),
    meta_title="Postdoc in AI Protein-Semiconductor Design | Lund",
    meta_desc="Postdoc of up to two years in AI protein design for semiconductor materials at Lund University. Deadline: 8 January 2027.",
    tips=["The deadline is close, so prepare the PDF now.", "Experience with de novo protein design or high-throughput screening is a requirement.", "Include your GitHub or GitLab profile if you have one."],
    deadline_text="8 January 2027.", degree_q="Do I need a PhD?",
    degree_a="Yes. A PhD or equivalent in a relevant field, completed no more than three years before the employment decision, with earlier degrees accepted under special circumstances.",
    contract_a="Full-time and fixed-term for a maximum of two years.",
    extra_faq=[("Is teaching required?", "Teaching may be included, up to 20 per cent of working hours, and the position includes the opportunity for three weeks of training in higher education teaching and learning.")],
    country="SE"))

items.append(acad_job(
    slug="lund-university-postdoc-developmental-pragmatics-iris-erc-994818",
    url=LUV + "994818/",
    title="Postdoc in Developmental Pragmatics (3 Years, ERC Project IRIS), Lund University Cognitive Science",
    org="Lund University, Department of Philosophy (Lund University Cognitive Science)", city="Lund",
    cat="postdoc", qual="phd", exp="early", emp=["full_time"],
    salary="Not specified by the official source.", salary_known=False,
    summary="A three-year postdoctoral post in the ERC-funded IRIS project at Lund University, studying how children aged 5 to 9 understand irony. Start 1 April 2027 or by agreement. Apply by 8 January 2027.",
    paras=["The postdoc is embedded in the ERC-funded project Irony Re-examined in Interactive Settings (IRIS), led by Camilo R. Ronderos and hosted by Lund University Cognitive Science (LUCS) in the Department of Philosophy. IRIS aims to change how pragmatics is studied experimentally by comparing how addressees and overhearers derive inferences, using irony as a test case. Experimental work is run at Lund University's Humanities Lab.",
           "The postdoc leads work package 2, which studies how differences in conversational roles affect when children between the ages of 5 and 9 learn to understand irony. Duties include leading the development of interactive experiments using cognitive pupillometry and other behavioural measures, recruiting and testing Swedish-speaking children at museums and schools in Lund and Malmo, analysing data, writing up results, helping organise project workshops and a special issue, and training research assistants.",
           "The appointment is full-time and limited to three years, with a first day of 1 April 2027 or by agreement. International employees are supported in their move to Sweden, and families can use the Lund International Citizen Hub."],
    org_info=LU_INFO + "The post is in the Department of Philosophy, which hosts the Cognitive Science Unit (LUCS), part of the Joint Faculties of Humanities and Theology.",
    req=["A doctoral degree in cognitive science, (developmental) psychology, linguistics, philosophy or a closely related field, completed by the date of the employment decision.",
         "Documented experience designing and running behavioural and/or neurocognitive experiments with child participants.",
         "Documented expertise in developmental pragmatics and/or the development of theory of mind, and experience analysing experimental data, including mixed-effects regression modelling in R.",
         "Excellent English, spoken and written, and teaching skills.",
         "You must not previously have been employed as a postdoc at Lund for more than one year in the same or a related subject area under the fixed-term postdoc agreement.",
         "Meriting: a doctoral degree completed within three years of the deadline, experience with interactive experiments and with figurative language comprehension or theory of mind."],
    docs=["Your application in English, including your PhD dissertation and up to 5 publications.", "A cover letter and CV, compiled as set out in the Joint Faculties' instructions for postdoc applications."],
    how=["Read the advert on the Lund University recruitment system.", "Follow the instructions of the Joint Faculties of Humanities and Theology for postdoc applications.", "Submit your application in English by 8 January 2027, attaching your PhD dissertation and up to 5 publications."],
    dates="- Application deadline: 8 January 2027\n- First day of employment: 1 April 2027 or by agreement\n- Contract: three years, full-time",
    lang="Excellent English is required. The experiments involve recruiting and testing Swedish-speaking children, and the page does not state a Swedish requirement for the researcher.", deadline="2027-01-08",
    deadline_note="The Lund University vacancy list shows 8 January 2027 as the last application date.",
    notes=("Project, duties, qualifications, terms and application instructions read on the official Lund University vacancy page on 13 Dec 2026; the last application date is taken from the university's vacancy listing. "
           "The page leaves the monthly salary blank and says responses to enquiries may take longer during the Christmas holidays. It does not mention visa sponsorship, but says international employees are supported in their move to Sweden."),
    meta_title="Postdoc in Developmental Pragmatics (ERC IRIS) | Lund",
    meta_desc="Three-year postdoc in the ERC project IRIS on children's irony comprehension at Lund University. Deadline: 8 January 2027.",
    tips=["Attach your PhD dissertation and up to 5 publications.", "Experience running experiments with children and R mixed-effects modelling is required.", "Replies to enquiries can be slow over the Christmas holidays."],
    deadline_text="8 January 2027.", degree_q="Do I need a PhD?",
    degree_a="Yes. A doctoral degree in cognitive science, psychology, linguistics, philosophy or a closely related field, completed by the date of the employment decision.",
    contract_a="Three years, full-time, with a first day of 1 April 2027 or by agreement.",
    extra_faq=[("Does Lund help international staff relocate?", "The page says international employees are supported in their move to Sweden, and families can find support through Lund's International Citizen Hub.")],
    country="SE"))

out = pathlib.Path(__file__).with_name("batch10.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
