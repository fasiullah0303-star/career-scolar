#!/usr/bin/env python3
"""Batch 05 of the 300-opportunity project. Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch05.py -> writes batch05.json"""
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

# ---------------------------------------------------------------- 1. Gothenburg Axel Adler
GU_AA = "https://www.gu.se/en/study-in-gothenburg/apply/scholarships-for-fee-paying-students/axel-adler-scholarship"
items.append(base(
    kind="scholarship", slug="university-of-gothenburg-axel-adler-scholarship-2027",
    title="University of Gothenburg Axel Adler Scholarship 2027 (Tuition Fee Waiver)",
    organization="University of Gothenburg", organization_type="university", country_code="SE", city="Gothenburg",
    education_levels=["undergrad", "bs", "masters", "ms"], funding_types=["tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="International campus-based bachelor's and master's programmes at the University of Gothenburg (seven bachelor's programmes are eligible)",
    min_qualification="Application to an international campus-based programme at the University of Gothenburg as your first choice, and the entry requirements for that programme",
    duration="Not specified by the official source",
    funding_coverage="A tuition fee waiver. The page does not state the amount; the requirements document linked from the page has the details. Funded by the Adlerbertska Scholarship Foundation, the Adlerbertska Grant Foundation and the Swedish Council for Higher Education (UHR).",
    summary="The University of Gothenburg's Axel Adler Scholarship gives a tuition fee waiver to fee-paying international applicants who choose an international campus-based programme as first choice. Submit your application for studies by 15 January 2027.",
    overview=("The Axel Adler Scholarship is a tuition fee waiver for applicants to an international bachelor's or master's programme at the University of Gothenburg who must pay tuition fees. The selection is primarily based on your qualifications for the programme you applied for.\n\n"
              "To be eligible for the 2027 round you must be required to pay tuition fees in Sweden, apply to an international campus-based programme at Gothenburg as your first choice, submit your application for studies by 15 January 2027, and pay the application fee and submit documents showing you meet the entry requirements by 1 February 2027 at universityadmissions.se. Eligible applicants receive an email with instructions around 10 February 2027.\n\n"
              "You then write a CV and a letter of motivation inside the scholarship application system; you cannot upload documents. Academic staff rank the applications, and one scholarship is awarded for each master's programme and each eligible bachelor's programme. Results are sent by email on 12 April 2027 for master's applicants and 15 April 2027 for bachelor's applicants. An additional Axel Adler Scholarship for Sustainability goes to between 2 and 12 students admitted to sustainability-focused master's programmes."),
    organization_info="The University of Gothenburg is a public university in Gothenburg, Sweden.",
    eligibility=("- You must be required to pay tuition fees in Sweden.\n"
                 "- You must apply for an international campus-based programme at the University of Gothenburg as your first choice.\n"
                 "- You must submit your application for studies by 15 January 2027.\n"
                 "- You must pay the application fee and submit documents showing you meet the entry requirements by 1 February 2027 at www.universityadmissions.se.\n"
                 "- Eligible bachelor's programmes include Software Engineering and Management, Computer science and AI, International Relations, Business and Economics, and three BFA programmes. For artistic-faculty programmes, four scholarships are available in total."),
    required_documents="A CV and a letter of motivation, written in the scholarship application system (you cannot upload or attach documents). Your programme application has its own document requirements.",
    application_procedure=("1. Apply for an international campus-based programme at the University of Gothenburg as your first priority through universityadmissions.se by 15 January 2027.\n"
                           "2. Pay the application fee and submit documents showing you meet the entry requirements by 1 February 2027.\n"
                           "3. Around 10 February 2027, check the email address registered at universityadmissions.se for instructions. If you are eligible and have no email, check spam and contact the scholarships office named on the page.\n"
                           "4. Write your CV and letter of motivation in the scholarship application system. Results come by email on 12 April 2027 (master's) or 15 April 2027 (bachelor's)."),
    important_dates="- Application for studies: by 15 January 2027\n- Application fee and entry-requirement documents: by 1 February 2027\n- Scholarship instructions emailed: around 10 February 2027\n- Results: 12 April 2027 (master's), 15 April 2027 (bachelor's)",
    language_details="Not specified by the official source on the scholarship page. Programme English requirements apply.",
    official_source_url=GU_AA, application_url=GU_AA,
    deadline_date="2027-01-15", deadline_note="The page gives 15 January 2027 as the date to submit your application for studies. The date of the separate scholarship form is not printed; instructions are emailed around 10 February 2027.",
    verification_notes="Eligibility, dates, selection process and results dates read on the official University of Gothenburg Axel Adler Scholarship page on 13 Dec 2026. The amount of the waiver and the sustainability scholarship's special requirements are in PDF documents linked from the page, which were not read.",
    recurring=1, next_cycle_note="The page is for the 2027 application round. Check it for later rounds.",
    meta_title="Axel Adler Scholarship 2027 | University of Gothenburg",
    meta_description="Tuition fee waiver for fee-paying bachelor's and master's applicants at the University of Gothenburg. Apply for studies by 15 January 2027.",
    applicant_notes=("- Gothenburg must be your first choice, and the 15 January 2027 application and 1 February 2027 documents dates both matter.\n"
                     "- The scholarship form is only reachable through an email sent around 10 February 2027.\n"
                     "- Only one scholarship is awarded per master's programme and per eligible bachelor's programme, so write a focused CV and letter of motivation.\n"
                     "- The waiver amount is not stated on the page, so read the requirements PDF it links to."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are required to pay tuition fees in Sweden and meet the other conditions. The page is open to fee-paying applicants and does not name countries.\n"
         "Q: Is it fully funded?\nA: It is a tuition fee waiver. The page does not state the amount and does not mention living costs.\n"
         "Q: What is the deadline?\nA: Submit your application for studies by 15 January 2027 and pay the application fee and submit entry-requirement documents by 1 February 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Programme English requirements apply.\n"
         "Q: How many scholarships are given?\nA: One for each master's programme and each eligible bachelor's programme, with four across the artistic-faculty programmes.\n"
         "Q: How do I apply?\nA: Apply to the programme as your first choice. Eligible applicants get an email with instructions around 10 February 2027 and write their CV and letter of motivation in the scholarship system.")))

# ---------------------------------------------------------------- 2. Gothenburg Malmsten
GU_RM = "https://www.gu.se/en/study-in-gothenburg/apply/scholarships-for-fee-paying-students/scholarships-for-students-at-the-school-of-business-economics-and-law"
items.append(base(
    kind="scholarship", slug="university-of-gothenburg-richard-c-malmsten-memorial-foundation-scholarship-2027",
    title="Richard C. Malmsten Memorial Foundation Scholarship 2027 (Gothenburg School of Business, Economics and Law)",
    organization="University of Gothenburg, School of Business, Economics and Law", organization_type="university", country_code="SE", city="Gothenburg",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="Ten master's programmes at the School of Business, Economics and Law, including Accounting and Financial Management, Economics, Finance, International Business and Trade, Management and Marketing and Consumption",
    min_qualification="Admission to one of the listed master's programmes; ranked on a GMAT score or a motivation application",
    duration="The two-year master's programmes, or the one-year Finance programme",
    funding_coverage="Part of the tuition fee: 100,000 SEK for the two-year master's programmes and 50,000 SEK for the one-year Master of Science in Finance, as a tuition fee waiver of 25,000 SEK per semester.",
    summary="The Richard C. Malmsten Memorial Foundation Scholarship covers part of the tuition fee (100,000 SEK for two-year programmes) for admitted fee-paying master's students at the Gothenburg School of Business, Economics and Law. The 2027 round runs 1 February to 17 March.",
    overview=("The Richard C. Malmsten Memorial Foundation Scholarship covers part of the tuition fee and is awarded once a year to applicants admitted to one of ten master's programmes at the School of Business, Economics and Law at the University of Gothenburg. You must be required to pay tuition fees for education in Sweden.\n\n"
              "The scholarship covers 100,000 SEK for the two-year master's programmes and 50,000 SEK for the one-year master's programme in Finance, which the page explains as a tuition fee waiver of 25,000 SEK per semester.\n\n"
              "Eligible applicants are ranked on either a GMAT score (official results sent directly by the test organisation) or the merit value of a motivation application. Applicants with neither are not considered. Applicants who have been offered a Swedish Institute or University of Gothenburg scholarship are not eligible. The selection committee's decisions cannot be appealed. The 2027 application round runs from 1 February to 17 March 2027."),
    organization_info="The University of Gothenburg is a public university in Gothenburg, Sweden. The School of Business, Economics and Law is one of its faculties.",
    eligibility=("- You must be required to pay tuition fees for education in Sweden.\n"
                 "- You must have applied for, and be admitted to, one of the listed School of Business, Economics and Law master's programmes (for example Accounting and Financial Management, Economics, Finance, International Business and Trade, Innovation and Industrial Management, Knowledge Based Entrepreneurship, Logistics and Transport Management, Management, Marketing and Consumption).\n"
                 "- You must have a GMAT score or a motivation application score. Without either, you are not considered.\n"
                 "- You cannot hold a scholarship offered by the Swedish Institute or the University of Gothenburg."),
    required_documents="A GMAT score (official results sent directly to the School by the test organisation) or a motivation application. The page does not list further documents.",
    application_procedure=("1. Apply for one of the listed master's programmes and be admitted.\n"
                           "2. Take part in the 2027 scholarship application round, which is open from 1 February to 17 March 2027.\n"
                           "3. Provide a GMAT score or a motivation application, as the page asks.\n"
                           "4. The School's selection committee ranks applicants and decides. Decisions cannot be appealed."),
    important_dates="- Application round: 1 February to 17 March 2027",
    language_details="Not specified by the official source on the scholarship page. Programme English requirements apply.",
    official_source_url=GU_RM, application_url=GU_RM,
    deadline_date="2027-03-17", deadline_note="The page says the application round for 2027 is open between 1 February and 17 March 2027. It does not print a time of day.",
    verification_notes="Eligibility, amounts, selection method and the 2027 round dates read on the official University of Gothenburg School of Business, Economics and Law scholarship page on 13 Dec 2026. The page does not say where the scholarship form is, how a motivation application is submitted, or when results are announced.",
    recurring=1, next_cycle_note="The page is for the 2027 round. Check it for later years.",
    meta_title="Malmsten Scholarship 2027 | Gothenburg Business School",
    meta_description="Gothenburg master's scholarship worth 100,000 SEK in tuition for fee-paying students in business and economics. Deadline: 17 March 2027.",
    applicant_notes=("- You need either a GMAT score or a motivation application; without one you are not considered.\n"
                     "- It covers part of the tuition fee only, not living costs.\n"
                     "- If you receive a Swedish Institute or University of Gothenburg scholarship you cannot also get this one.\n"
                     "- The page does not say when results are announced."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are required to pay tuition fees for education in Sweden and are admitted to a listed master's programme. The page does not name countries.\n"
         "Q: How much does it cover?\nA: 100,000 SEK for two-year master's programmes and 50,000 SEK for the one-year Finance programme, as a tuition fee waiver of 25,000 SEK per semester.\n"
         "Q: What is the deadline?\nA: The 2027 round runs from 1 February to 17 March 2027.\n"
         "Q: Is a GMAT required?\nA: You need either a GMAT score or a motivation application. Applicants with neither are not considered.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Programme English requirements apply.\n"
         "Q: Who cannot receive it?\nA: Applicants who have been offered a scholarship from the Swedish Institute or the University of Gothenburg.")))

# ---------------------------------------------------------------- 3. Erasmus School of Economics Philip Hans Franses
EUR_PHF = "https://www.eur.nl/en/ese/education/master/fees-and-scholarships/scholarships-and-grants/philip-hans-franses-scholarship"
items.append(base(
    kind="scholarship", slug="philip-hans-franses-scholarship-erasmus-school-of-economics-2027-2028",
    title="Philip Hans Franses Scholarship, Erasmus School of Economics (2027-2028)",
    organization="Erasmus University Rotterdam, Erasmus School of Economics", organization_type="university", country_code="NL", city="Rotterdam",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "need", "university"],
    language_req="unknown", field_of_study="Master Accounting, Auditing and Control; Master Econometrics and Management Science; Master Economics and Business",
    min_qualification="A bachelor's degree with an average grade of at least 8.0 on a 1-10 scale, a selection offer for one of the three master's programmes, and non-EEA nationality",
    duration="First year of the master's programme",
    funding_coverage="A partial tuition fee waiver of EUR 12,000 for the first year of the master's programme. You do not receive a sum of money; it reduces the tuition fee you pay as part of the immigration procedure.",
    summary="Four Philip Hans Franses Scholarships of EUR 12,000 off first-year tuition go to non-EEA master's students at Erasmus School of Economics in 2027-2028. Applications run from 1 December 2026 to 1 February 2027.",
    overview=("The Philip Hans Franses Scholarship is named after the School's emeritus Dean and econometrician Philip Hans Franses, and is meant for master's students from a non-EEA country who have never been enrolled as a full-degree master's student at a Dutch institution. Four scholarships are available for the academic year 2027-2028.\n\n"
              "The scholarship is a partial tuition fee waiver of EUR 12,000 for the first year of one of three programmes: Accounting, Auditing and Control; Econometrics and Management Science; or Economics and Business. It is used as a reduction on your tuition fee when you complete your immigration procedure, and you pay the remainder plus the living-cost deposit and the IND handling fee before 10 July 2027.\n\n"
              "You must have an average grade of at least 8.0 on a 1-10 scale, show financial need with a financial statement and budget plan, and submit your application in Osiris between 1 December 2026 and 1 February 2027. A selection offer is not needed when you apply, but only students with a selection offer are considered. Applicants are informed by 13 March 2027 at the latest."),
    organization_info="Erasmus University Rotterdam is a public university in Rotterdam, the Netherlands. Erasmus School of Economics is one of its schools.",
    eligibility=("- You must be a national of a country that is not part of the European Economic Area (EEA).\n"
                 "- You must never have been enrolled as a full-degree master's student at an educational institution in the Netherlands (a previous pre-master at Erasmus School of Economics is allowed).\n"
                 "- You must be selected for Master Accounting, Auditing and Control, Master Econometrics and Management Science, or Master Economics and Business, and have registered in Studielink and submitted your application documents in the EUR Admission Portal before 1 February 2027.\n"
                 "- You must have an average grade of at least 8.0 on a 1-10 scale in your bachelor's programme.\n"
                 "- You must show financial need with a detailed financial statement, and complete the immigration application (by May at the latest if you applied for the scholarship).\n"
                 "- You must be enrolled by 1 September of the academic year."),
    required_documents="A motivation letter (maximum two A4 pages); a financial statement (maximum one A4 page); a budget plan on the School's template; a certified copy of your most recent academic transcript; and a certified statement from your institution confirming your GPA.",
    application_procedure=("1. Register for one of the three master's programmes in Studielink and submit your application documents in the EUR Admission Portal before 1 February 2027.\n"
                           "2. Prepare the motivation letter, financial statement, budget plan, certified transcript and certified GPA statement.\n"
                           "3. Apply for the scholarship in Osiris student between 1 December 2026 and 1 February 2027 (deadline 1 February, 23:59).\n"
                           "4. You are told the outcome by e-mail by 13 March 2027 at the latest. If awarded, you complete the immigration procedure and pay the remaining tuition, deposit and IND fee before 10 July 2027."),
    important_dates="- Application open: 1 December 2026 to 1 February 2027 (23:59)\n- Outcome: by 13 March 2027 at the latest\n- Immigration application: by May if you applied for the scholarship; payment before 10 July 2027\n- Enrolment: by 1 September 2027",
    language_details="Not specified by the official source on the scholarship page. The English requirements of the master's programme apply.",
    official_source_url=EUR_PHF, application_url=EUR_PHF,
    deadline_date="2027-02-01", deadline_note="The page says the application is open from 1 December 2026 until 1 February 2027 (deadline: 1 February 23:59).",
    verification_notes="Eligibility, number of awards, amount, documents, deadline and outcome date read on the official Erasmus School of Economics page on 13 Dec 2026. The page covers the 2027-2028 academic year.",
    recurring=1, next_cycle_note="The page is for the 2027-2028 academic year. Check it for later years.",
    meta_title="Philip Hans Franses Scholarship 2027-28 | Erasmus",
    meta_description="Erasmus School of Economics: four EUR 12,000 first-year tuition waivers for non-EEA master's students. Deadline: 1 February 2027.",
    applicant_notes=("- The award reduces your tuition fee; you do not receive cash, so you still pay the remainder and the living-cost deposit.\n"
                     "- You need an average of at least 8.0 on a 1-10 scale and must show financial need.\n"
                     "- Send your immigration application by May at the latest if you applied for the scholarship.\n"
                     "- Only four scholarships are available, and meeting the criteria gives no right to one."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a national of a country outside the EEA and meet the other conditions. The page does not list individual countries.\n"
         "Q: How much is it?\nA: A partial tuition fee waiver of EUR 12,000 for the first year of the master's programme.\n"
         "Q: What is the deadline?\nA: Applications run from 1 December 2026 to 1 February 2027, 23:59.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. The English requirements of your master's programme apply.\n"
         "Q: How many scholarships are there?\nA: Four.\n"
         "Q: Do I need financial need?\nA: Yes. You must submit a financial statement and a budget plan that show why you need the scholarship.")))

# ---------------------------------------------------------------- 4. Basel Biozentrum
BZ = "https://www.biozentrum.unibas.ch/education/degree-programms/msc-in-physics-of-life/scholarship"
items.append(base(
    kind="scholarship", slug="biozentrum-basel-msc-physics-of-life-excellence-scholarship-fall-2027",
    title="Biozentrum Basel MSc Physics of Life Scholarship (Fall 2027 Admission)",
    organization="University of Basel, Biozentrum", organization_type="university", country_code="CH", city="Basel",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="MSc in Physics of Life at the Biozentrum, University of Basel",
    min_qualification="An outstanding record of academic accomplishment, and an application for admission to the MSc Physics of Life",
    duration="Paid in three installments, one in each of the three semesters of the MSc",
    funding_coverage="CHF 25,000 in total, paid in three installments, one in each of the three semesters of the MSc Physics of Life.",
    summary="The Biozentrum at the University of Basel offers a limited number of CHF 25,000 scholarships to international applicants with outstanding records for the MSc Physics of Life. The call for fall admission runs from 1 March to 30 April.",
    overview=("The Biozentrum offers a limited number of scholarships for international candidates with outstanding records of accomplishment who are applying for the MSc Physics of Life programme. The scholarships are highly competitive, and the selection criteria are primarily academic excellence and motivation.\n\n"
              "The scholarship amount is CHF 25,000, paid out in three installments, one in each of the three semesters of the MSc Physics of Life. The call for applications is open from 1 March to 30 April for fall admission and from 1 September to 31 October for spring admission.\n\n"
              "The scholarship application is independent from the application for admission to the programme at the University of Basel. If you want the scholarship you must also apply for admission, but applying for admission does not require you to apply for the scholarship. You submit the scholarship application through the online scholarship system, and at least one letter of recommendation is required."),
    organization_info="The Biozentrum is a department of the University of Basel, a public university in Basel, Switzerland, that works on molecular and computational life sciences.",
    eligibility=("- You must be an international candidate with an outstanding record of academic accomplishment.\n"
                 "- You must also apply for admission to the MSc Physics of Life degree programme at the University of Basel.\n"
                 "- You must apply for the scholarship separately through the online scholarship application system.\n"
                 "- At least one referee from your previous academic environment must be named, because at least one letter of recommendation is required."),
    required_documents="The online scholarship application and at least one letter of recommendation from a referee in your previous academic environment. Other documents are not listed on the scholarship page.",
    application_procedure=("1. Apply for admission to the MSc Physics of Life at the University of Basel.\n"
                           "2. During the call (1 March to 30 April for fall admission), submit the scholarship application in the online scholarship application system.\n"
                           "3. Provide the names and contact details of at least one referee from your previous academic environment.\n"
                           "4. The scholarship and admission procedures are independent of each other."),
    important_dates="- Call for fall admission: 1 March to 30 April (the page does not print the year)\n- Call for spring admission: 1 September to 31 October",
    language_details="Not specified by the official source on the scholarship page.",
    official_source_url=BZ, application_url=BZ,
    deadline_date="2027-04-30", deadline_note="The page gives 1 March to 30 April for fall admission and does not print a year. It is read as 30 April 2027 for fall 2027 admission.",
    verification_notes="Amount, installments, selection criteria, call windows and application procedure read on the official Biozentrum scholarship page on 13 Dec 2026. The page does not print the year of the call, state the number of scholarships, or list the language requirement. The 30 April 2027 date is therefore inferred from the recurring annual window.",
    recurring=1, next_cycle_note="The call recurs each year (1 March to 30 April for fall; 1 September to 31 October for spring).",
    meta_title="Biozentrum Basel MSc Physics of Life Scholarship",
    meta_description="CHF 25,000 scholarship for international MSc Physics of Life applicants at the University of Basel. Fall call ends 30 April.",
    applicant_notes=("- The year is not printed on the call dates, so confirm 30 April 2027 on the page before you apply.\n"
                     "- The scholarship application is separate from your admission application, and you must do both.\n"
                     "- The page does not say how many scholarships are given."),
    faq=("Q: Can Pakistani students apply?\nA: The scholarship is for international candidates. The page does not name countries.\n"
         "Q: How much is it?\nA: CHF 25,000, paid in three installments, one in each of the three semesters of the MSc Physics of Life.\n"
         "Q: What is the deadline?\nA: The call for fall admission is open from 1 March to 30 April. The page does not print the year.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page.\n"
         "Q: Do I need a recommendation letter?\nA: Yes. At least one letter of recommendation from your previous academic environment is required.\n"
         "Q: Do I have to apply for admission as well?\nA: Yes, you must apply for admission to the MSc Physics of Life separately.")))

# ---------------------------------------------------------------- 5. McMaster Award of Excellence
MC = "https://future.mcmaster.ca/internationalawards/"
items.append(base(
    kind="scholarship", slug="mcmaster-university-award-of-excellence-international-undergraduate-2027",
    title="McMaster University Award of Excellence for International Undergraduate Students (2027 Entry)",
    organization="McMaster University", organization_type="university", country_code="CA", city="Hamilton, Ontario",
    education_levels=["undergrad", "bs"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Undergraduate programmes in the Faculties of Business, Engineering, Humanities, Science and Social Sciences",
    min_qualification="An international fee-paying student with a strong history of academic excellence, community contribution and potential; an offer of admission is not required to apply",
    duration="Four years, renewable each year in Levels 2 to 4",
    funding_coverage="Valued up to $200,000 over four years, as the page prints it without naming the currency. The final value is confirmed after enrolment and depends on course load.",
    summary="McMaster's prestigious entrance award is valued up to $200,000 over four years for incoming international fee-paying undergraduates who excel in the classroom and community. The application deadline is 19 February 2027.",
    overview=("The McMaster University Award of Excellence is a prestigious entrance award for international students who exemplify the highest standards of academic and personal achievement. The page values it at up to $200,000 over four years for incoming international fee-paying students, and the amounts are set by the Faculty, based on the student's enrolled course load.\n\n"
              "Eligible Faculties are Business, Engineering, Humanities, Science and Social Sciences, and McMaster English Language Development (MELD) applicants use a separate form. Applicants are evaluated on personal growth and achievement, community engagement and contribution, and self-reflection. An offer of admission is not required to apply.\n\n"
              "The application opens on 15 November 2026 and closes on 19 February 2027 at 11:59 p.m. ET. You apply through AwardSpring, only successful applicants are notified, and decisions come in mid-March. The award is renewable each year in Levels 2 to 4 for a total of four years if you stay in your original Faculty, remain full-time and keep paying international tuition."),
    organization_info="McMaster University is a public research university in Hamilton, Ontario, Canada.",
    eligibility=("- You must be an international student who pays international fees and exemplifies the highest standards of academic and personal achievement.\n"
                 "- You must show a strong history of academic excellence, a commitment to community excellence and great potential as a student scholar.\n"
                 "- You must apply to one of the eligible Faculties: Business, Engineering, Humanities, Science or Social Sciences (MELD applicants use a separate form).\n"
                 "- To keep the award you must stay enrolled in the Faculty you were admitted to, remain full-time and continue paying international student tuition fees."),
    required_documents="The AwardSpring application. The page names the evaluation themes (personal growth and achievement, community engagement and contribution, self-reflection) but does not list other documents.",
    application_procedure=("1. Apply to McMaster (an offer of admission is not required to apply for the award).\n"
                           "2. Complete the McMaster University Award of Excellence application in AwardSpring between 15 November 2026 and 19 February 2027, 11:59 p.m. ET. MELD applicants use the MELD form instead.\n"
                           "3. Decisions are announced in mid-March, and only successful applicants are notified.\n"
                           "4. Accept the award by accepting your offer of admission and meeting the conditions."),
    important_dates="- Application opens: 15 November 2026\n- Application deadline: 19 February 2027, 11:59 p.m. ET\n- Decision notification: mid-March",
    language_details="Not specified by the official source on the awards page.",
    official_source_url=MC, application_url=MC,
    deadline_date="2027-02-19", deadline_note="The page gives 19 February 2027 at 11:59 p.m. ET as the application deadline.",
    verification_notes="Value, eligible Faculties, evaluation themes, dates, renewal terms and how to apply read on the official McMaster international entrance awards page on 13 Dec 2026. The page prints '$' without naming the currency and does not say how many awards are given. The page also lists faculty awards with their own terms (some automatic); this listing covers the Award of Excellence only. One Engineering award on the page shows a 'February 19, 2026' deadline, which looks like an out-of-date year and is not used.",
    recurring=1, next_cycle_note="The page describes the 2027 entry cycle. Check it for later years.",
    meta_title="McMaster Award of Excellence 2027 (International)",
    meta_description="McMaster entrance award worth up to $200,000 over four years for international undergraduates. Application deadline: 19 February 2027.",
    applicant_notes=("- You apply through AwardSpring, and an offer of admission is not required to apply.\n"
                     "- The $200,000 is a maximum; the final value depends on your course load and is confirmed after enrolment.\n"
                     "- The page does not name the currency or say how many awards are given.\n"
                     "- The award renews only if you stay in your original Faculty, full-time."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are an international fee-paying student entering an eligible Faculty. The page does not list individual countries.\n"
         "Q: How much is it?\nA: Up to $200,000 over four years, as printed on the page. The final value is confirmed after enrolment.\n"
         "Q: What is the deadline?\nA: 19 February 2027 at 11:59 p.m. ET.\n"
         "Q: Is IELTS required?\nA: Not specified on the awards page. Admission requirements apply.\n"
         "Q: Do I need an offer of admission?\nA: No. The page says an offer of admission is not required to apply for entrance awards.\n"
         "Q: How do I apply?\nA: Through AwardSpring (MELD applicants use the MELD form).")))

# ---------------------------------------------------------------- 6. Guelph Vaccarino
GV = "https://www.uoguelph.ca/registrar/finances-fees/vaccarino"
items.append(base(
    kind="scholarship", slug="university-of-guelph-dr-franco-j-vaccarino-presidents-scholarship-international-fall-2027",
    title="University of Guelph Dr. Franco J. Vaccarino President's Scholarship (International, Fall 2027)",
    organization="University of Guelph", organization_type="university", country_code="CA", city="Guelph, Ontario",
    education_levels=["undergrad", "bs"], funding_types=["partially_funded", "merit", "university"],
    language_req="unknown", field_of_study="Any undergraduate degree programme at the University of Guelph",
    min_qualification="An international (visa) student with an admission average of at least 90.0% (Canadian curriculum equivalent), no previous post-secondary study and significant leadership contributions",
    duration="Not specified by the official source",
    funding_coverage="Valued at $42,500, with a summer research assistantship position, mentorship by a leading professor and first-choice preference for residence in first year (the page prints '$' without naming the currency).",
    summary="Two Dr. Franco J. Vaccarino President's Scholarships worth $42,500 each go to the top international students entering Guelph for Fall 2027. Students apply by 8 March 2027, 4:00 p.m. EST.",
    overview=("The Dr. Franco J. Vaccarino President's Scholarship is the University of Guelph's most prestigious undergraduate entrance award for international students. It was established in honour of the University's eighth president. Two scholarships will be awarded to the top international students for Fall 2027.\n\n"
              "Each is valued at $42,500 and includes a summer research assistantship position, mentorship by one of the University's leading professors, and first-choice preference for residence in the first year of study (the residence deposit must be made by the deposit deadline). The page invites students with an outstanding academic record, significant contributions to their schools and communities, innovative approaches to change, and the greatest potential to be future leaders.\n\n"
              "You must have submitted an admission application and hold a valid U of G student ID, be an international (visa) student entering the first semester of an undergraduate programme, have not previously attended a post-secondary institution, and have at least a 90.0% admission average on a Canadian-curriculum equivalent. The student application deadline is 8 March 2027 at 4:00 p.m. EST, and reference letters are due 15 March 2027."),
    organization_info="The University of Guelph is a public university in Guelph, Ontario, Canada.",
    eligibility=("- You must have submitted an application for admission and hold a valid U of G student ID number.\n"
                 "- You must be an International (VISA) student entering the first semester of an undergraduate degree programme at Guelph.\n"
                 "- You must not have previously attended a post-secondary institution.\n"
                 "- You must have at least an admission average equivalent to 90.0% in a Canadian curriculum.\n"
                 "- You must have made significant leadership contributions to your school and community.\n"
                 "- Canadian citizens and permanent residents are not eligible, wherever they live."),
    required_documents="The online scholarship application and reference letters (due 15 March 2027). The page does not list other documents.",
    application_procedure=("1. Apply for admission to the University of Guelph and get your U of G student ID.\n"
                           "2. Submit the Vaccarino scholarship application through the link on the page by 8 March 2027, 4:00 p.m. EST.\n"
                           "3. Make sure your reference letters arrive by 15 March 2027, 4:00 p.m. EDT.\n"
                           "4. Residence preference requires the residence deposit to be made by the deposit deadline."),
    important_dates="- Student application deadline: 8 March 2027, 4:00 p.m. EST\n- Reference letters deadline: 15 March 2027, 4:00 p.m. EDT",
    language_details="Not specified by the official source on the scholarship page. Admission English requirements apply.",
    official_source_url=GV, application_url=GV,
    deadline_date="2027-03-08", deadline_note="The page gives 8 March 2027, 4:00 p.m. EST, as the student application deadline and 15 March 2027 for reference letters.",
    verification_notes="Value, number of awards, eligibility and deadlines read on the official University of Guelph scholarship page on 13 Dec 2026. The page prints '$' without naming the currency. An older award-database entry the search engine returned showed a different date and is not used.",
    recurring=1, next_cycle_note="The page is for Fall 2027. Check it for later years.",
    meta_title="Guelph Vaccarino President's Scholarship (Intl 2027)",
    meta_description="Two $42,500 entrance scholarships with a research assistantship for top international students entering Guelph. Deadline: 8 March 2027.",
    applicant_notes=("- You need an admission average of at least 90.0% (Canadian curriculum equivalent) and strong leadership contributions.\n"
                     "- Reference letters are due a week after the student application deadline.\n"
                     "- Only two scholarships are awarded."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are an international (visa) student entering the first semester of an undergraduate programme and meet the 90.0% average and leadership conditions. The page does not list individual countries.\n"
         "Q: How much is it?\nA: $42,500, with a summer research assistantship, mentorship and first-choice residence preference. The page does not name the currency.\n"
         "Q: What is the deadline?\nA: 8 March 2027, 4:00 p.m. EST, with reference letters due 15 March 2027.\n"
         "Q: Is IELTS required?\nA: Not specified on the scholarship page. Admission English requirements apply.\n"
         "Q: How many are awarded?\nA: Two.\n"
         "Q: Who cannot apply?\nA: Canadian citizens and permanent residents of Canada, and anyone who has already attended a post-secondary institution.")))

# ---------------------------------------------------------------- 7. Dalhousie General Entrance Award
DAL = "https://www.dal.ca/admissions/money_matters/awards-financial-aid/scholarships/prospective_students.html"
items.append(base(
    kind="scholarship", slug="dalhousie-university-general-entrance-award-application-fall-2027",
    title="Dalhousie University General Entrance Award Application (Fall 2027 Entry)",
    organization="Dalhousie University", organization_type="university", country_code="CA", city="Halifax, Nova Scotia",
    education_levels=["undergrad", "bs"], funding_types=["partially_funded", "merit", "need", "university"],
    language_req="unknown", field_of_study="Undergraduate programmes at Dalhousie University (fall term entry)",
    min_qualification="Admission to, or an application to, a Dalhousie undergraduate programme; domestic and international students can apply",
    duration="Awards may be one-time or renewable for up to 4 years",
    funding_coverage="The page says more than 2,000 entrance awards are available each year, with an approximate range of $1,000 to $80,000 yearly and over four years. Individual award values are not listed on this page.",
    summary="Dalhousie's General Entrance Award application considers domestic and international fall 2027 undergraduates for hundreds of scholarships, bursaries and hybrid awards worth roughly $1,000 to $80,000. The deadline is 15 February 2027.",
    overview=("Dalhousie University offers millions of dollars in scholarships and bursaries to support new undergraduates. If you are entering in the fall term, you apply for entrance awards through the General Entrance Award application, after submitting your admission application. Through that one application you are considered for hundreds of awards, including scholarships based primarily on academic achievement, bursaries based on financial need, and hybrid awards based on merit, leadership and need.\n\n"
              "The page says more than 2,000 entrance awards are available each year, with an approximate range of $1K to $80K yearly and over four years. Awards may be one-time or renewable for up to four years. All students, domestic and international, are eligible to apply, and you can apply even if you are not eligible for financial aid because many awards are based on merit or involvement.\n\n"
              "The 2027-2028 General Entrance Award program opens on 1 October 2026 and closes on 15 February 2027. Applications are reviewed after the deadline, and you are notified in the spring if you receive an award. Some entrance awards need separate applications, which may require reference letters."),
    organization_info="Dalhousie University is a public university in Halifax, Nova Scotia, Canada.",
    eligibility=("- You must be entering Dalhousie in the fall term. Winter and summer starters use other award pages.\n"
                 "- You must complete your admission application and all required documents before the deadline.\n"
                 "- All students, domestic and international, are eligible to apply.\n"
                 "- Some entrance awards require separate applications, which may require reference letters."),
    required_documents="The General Entrance Award application through your application portal. Some awards need separate applications and reference letters. The page does not list other documents.",
    application_procedure=("1. Apply to an undergraduate programme at Dalhousie through the application portal.\n"
                           "2. Complete the General Entrance Award application in your application portal before 15 February 2027.\n"
                           "3. Review whether any awards you want need separate applications, and arrange reference letters if so.\n"
                           "4. Dalhousie reviews applications after the deadline and notifies award recipients in the spring."),
    important_dates="- General Entrance Award program opens: 1 October 2026\n- Application deadline: 15 February 2027\n- Notification: in the spring",
    language_details="Not specified by the official source on the awards page. Admission English requirements apply.",
    official_source_url=DAL, application_url=DAL,
    deadline_date="2027-02-15", deadline_note="The page gives 15 February 2027 as the application deadline for the 2027-2028 General Entrance Award program.",
    verification_notes="Programme description, eligibility, number and range of awards, deadline and review timing read on the official Dalhousie future undergraduate awards page on 13 Dec 2026. The page prints '$' without naming the currency and does not list individual award values or time of day for the deadline. International applicants with a non-Canadian curriculum have their own FAQ on the page.",
    recurring=1, next_cycle_note="The page describes the 2027-2028 program. Check it for later years.",
    meta_title="Dalhousie General Entrance Awards 2027 (Intl)",
    meta_description="One Dalhousie application for 2,000+ entrance awards for domestic and international undergraduates. Deadline: 15 February 2027.",
    applicant_notes=("- One application covers hundreds of awards, but some awards need their own separate applications and reference letters.\n"
                     "- International applicants with a non-Canadian curriculum should read the FAQ on the page about grades.\n"
                     "- You can apply even if you do not qualify for financial aid."),
    faq=("Q: Can Pakistani students apply?\nA: Yes. The page says all students, domestic and international, are eligible to apply.\n"
         "Q: How much can I get?\nA: The page gives an approximate range of $1,000 to $80,000 yearly and over four years across more than 2,000 awards. It does not name the currency.\n"
         "Q: What is the deadline?\nA: 15 February 2027 for the 2027-2028 General Entrance Award program.\n"
         "Q: Is IELTS required?\nA: Not specified on the awards page. Admission English requirements apply.\n"
         "Q: Do I need to be admitted first?\nA: You must submit your admission application and required documents before the deadline. The page describes steps for students who have and have not yet been accepted.\n"
         "Q: How do I apply?\nA: Through the General Entrance Award application in your Dalhousie application portal.")))

# ---------------------------------------------------------------- 8. UN Women internship
UNW = "https://www.unwomen.org/en/about-us/employment/internship-programme"
items.append(base(
    kind="job", slug="un-women-internship-programme-headquarters-and-offices",
    title="UN Women Internship Programme (Headquarters and Offices)",
    organization="UN Women (United Nations Entity for Gender Equality and the Empowerment of Women)", organization_type="other", country_code="US", city="New York (headquarters); offices worldwide",
    job_category="internship", qualification="masters", experience_level="student", employment_types=["internship"],
    salary_text="Not remunerated. A stipend may cover basic daily expenses (meals and transportation) when you are not supported by a university, government, foundation or scholarship programme.", salary_verified=1,
    summary="UN Women places master's, post-master's and doctoral students, final-year bachelor's students and recent graduates in two- to six-month internships. Interns are not paid a salary; open assignments are listed on the UN Women Careers website.",
    overview=("The UN Women Internship Programme gives outstanding students direct exposure to UN Women's work in areas such as strategic partnerships, communications, advocacy, policy, evaluation, human resources, programme planning, research and data, finance and ICT. Assignments vary widely and can have a country, regional, sector or thematic focus.\n\n"
              "Internships last from two to six months, are generally full-time and are available throughout the year, depending on the availability of meaningful assignments and the capacity of units and offices to supervise interns. Interns are not paid by UN Women but may receive a stipend for meals and transportation if no university, government, foundation or scholarship programme supports them. Travel, insurance, accommodation and other living costs are for you or your sponsoring institution.\n\n"
              "You search active internship opportunities and apply on the UN Women Careers website. Every section of the online form must be completed, and attaching a CV or P11 does not replace it. Only applications with further interest receive a response."),
    organization_info="UN Women is the United Nations entity for gender equality and the empowerment of women, with its headquarters in New York.",
    eligibility=("- You must be enrolled in a master's, post-master's or doctorate programme, or be in the final year of a first university degree (bachelor's or equivalent); or\n"
                 "- If you recently graduated, you must be able to start the internship within two years of graduation; or\n"
                 "- You must be enrolled in a national service obligation programme that the internship may form part of, or in a professional traineeship that is part of a postgraduate degree.\n"
                 "- The page welcomes applications from all backgrounds, including different nationalities and study profiles."),
    required_documents="A fully completed online application form on the UN Women Careers website. If selected, you provide two letters of recommendation, proof of health insurance coverage, proof of school enrolment or graduation, and a scanned copy of your passport and visa (if applicable), plus a signed internship offer and agreement.",
    application_procedure=("1. Search active internship opportunities on the UN Women Careers website.\n"
                           "2. Complete every section of the online application form, including education and employment history. A CV or Word P11 in the attachments does not replace this.\n"
                           "3. UN Women contacts only applicants in whom there is further interest.\n"
                           "4. If you are selected, you provide the supporting documents listed above and sign the internship agreement."),
    important_dates="- Duration: two to six months, generally full-time\n- Internships are available throughout the year; each opportunity on the careers website may carry its own deadline",
    language_details="Not specified by the official source on the programme page.",
    official_source_url=UNW, application_url=UNW,
    rolling=1, deadline_note="The programme page has no closing date and says internships are available throughout the year. Individual opportunities on the UN Women Careers website may carry their own deadlines.",
    verification_notes="Eligibility, duration, financial terms and application process read on the official UN Women internship programme page on 13 Dec 2026. The page does not list which opportunities are open now, so check the UN Women Careers website. The page header reads 'UN Women - Headquarters'.",
    international_eligible="yes",
    meta_title="UN Women Internship Programme | Apply Year-Round",
    meta_description="UN Women internships of two to six months for graduate students and recent graduates. Unpaid, with a possible stipend. Apply on the careers site.",
    applicant_notes=("- The internship is not paid by UN Women, and you cover travel, insurance and accommodation yourself or through a sponsor.\n"
                     "- A stipend for meals and transport is possible only if no university, government, foundation or scholarship programme supports you.\n"
                     "- Complete every section of the online form; an attached CV or P11 does not count."),
    faq=("Q: Can Pakistani applicants apply?\nA: The page welcomes applications from all backgrounds, including different nationalities, if you meet the education conditions.\n"
         "Q: Is it paid?\nA: No salary. A stipend for basic daily expenses such as meals and transport may be given when you have no other institutional support.\n"
         "Q: What is the deadline?\nA: There is no fixed date on the programme page. Check each opportunity on the UN Women Careers website.\n"
         "Q: How long is an internship?\nA: Between two and six months, generally full-time.\n"
         "Q: Who is eligible?\nA: Master's, post-master's or doctoral students, final-year bachelor's students, or recent graduates able to start within two years of graduating.\n"
         "Q: How do I apply?\nA: Through the UN Women Careers website, completing every section of the online application form.")))

# ---------------------------------------------------------------- 9. EMBL TechDev
EMBL = "https://www.embl.org/about/info/scientific-visitor-programme/fellowships/techdev/"
items.append(base(
    kind="job", slug="embl-techdev-internship-programme-rolling",
    title="EMBL TechDev Internship Programme (Technology Development Projects)",
    organization="European Molecular Biology Laboratory (EMBL)", organization_type="other", country_code="DE", city="Heidelberg (one of six EMBL sites)",
    job_category="internship", qualification="bachelors", experience_level="student", employment_types=["internship"],
    salary_text="Not specified by the official source. The page says the programme has no dedicated funding and that financial conditions are agreed individually with the recruiting host.", salary_verified=0,
    summary="The EMBL TechDev Internship Programme gives bachelor's and master's students and unaffiliated recent graduates in engineering, physics, mathematics or computer science hands-on training in technology development projects. Applications to unfilled positions are accepted on a rolling basis.",
    overview=("The EMBL TechDev Internship Programme is a scientific visitor scheme for early-career students and researchers, before a PhD or a career in research infrastructures, who have a passion for technology and tool development. Interns join ongoing technology development projects at the European Molecular Biology Laboratory, with access to its laboratories, mentorship from leading scientists and exposure to interdisciplinary life-science research.\n\n"
              "The page says EMBL has six research sites in Heidelberg, Barcelona, Grenoble, Hamburg, Cambridge (Hinxton) and Rome. The programme does not offer dedicated funding for the internships: financial conditions can be discussed and agreed individually with the recruiting host.\n\n"
              "You review the active projects on the website, download the application form and submit your CV and the form, which includes contact details for two references. Hosting group leaders review applications on a running basis, interview candidates by videoconference and then agree the timeframe and financial conditions. The assessment can take up to three months."),
    organization_info="EMBL is an intergovernmental life-science research organisation with 29 member states and six research sites, according to its programme page.",
    eligibility=("- You must be a student enrolled at a recognised university pursuing a Bachelor's or Master's degree in engineering, physics, mathematics, computer sciences or a related discipline; or\n"
                 "- You must be an unaffiliated recent graduate with a Bachelor's or Master's degree in those disciplines (a degree completion certificate must be submitted with the application).\n"
                 "- The programme is aimed at people with a passion for technology and tool development who are at an early career stage."),
    required_documents="A CV and the application form (downloaded from the page) with contact details of two references, uploaded in the CV / cover letter section. Recent graduates also submit a degree completion certificate.",
    application_procedure=("1. Download the application form from the programme page.\n"
                           "2. Review the list of active projects on the website.\n"
                           "3. Submit your CV and the application form (with contact details of two references) through the link on the page, uploading all documents in the CV / cover letter section.\n"
                           "4. Hosting group leaders review applications on a running basis and interview candidates of interest by videoconference. The timeframe and financial conditions are then agreed."),
    important_dates="- Applications to unfilled internship positions are accepted on a rolling basis\n- Assessment can take up to three months",
    language_details="Not specified by the official source.",
    official_source_url=EMBL, application_url=EMBL,
    rolling=1, deadline_note="The page says applications to unfilled internship positions are accepted on a rolling basis. There is no closing date.",
    verification_notes="Scope, eligibility, funding statement, application steps, selection procedure and rolling dates read on the official EMBL TechDev Internship Programme page on 13 Dec 2026. The page does not state the internship length, nationality rules or visa terms.",
    international_eligible="yes",
    meta_title="EMBL TechDev Internship Programme | Rolling Intake",
    meta_description="EMBL internships in technology development for engineering, physics, maths and computer science students and graduates. Rolling applications.",
    applicant_notes=("- The programme has no dedicated funding, so agree the financial conditions with the host group before you accept.\n"
                     "- Assessment can take up to three months, so apply early.\n"
                     "- The page does not state the length of the internship, nationality rules or visa terms."),
    faq=("Q: Can Pakistani applicants apply?\nA: The page does not restrict applications by nationality. You must meet the study requirements. Not specified by the official source for individual countries or visas.\n"
         "Q: Is it paid?\nA: The programme has no dedicated funding. Financial conditions are agreed individually with the recruiting host.\n"
         "Q: What is the deadline?\nA: There is none. Applications to unfilled positions are accepted on a rolling basis.\n"
         "Q: Who is eligible?\nA: Bachelor's and master's students in engineering, physics, mathematics, computer sciences or related fields, and unaffiliated recent graduates in those fields.\n"
         "Q: How do I apply?\nA: Download the form, review the active projects, and submit your CV and the form with two referees through the link on the page.\n"
         "Q: How long does assessment take?\nA: Up to three months.")))

out = pathlib.Path(__file__).with_name("batch05.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
