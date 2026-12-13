#!/usr/bin/env python3
"""Batch 02 of the 300-opportunity project. Facts read on the official pages named in official_source_url on 13 Dec 2026.
Run: python3 build_batch02.py -> writes batch02.json"""
import json, pathlib

VERIFIED = "2026-12-13T00:00:00Z"
PUB_NOTE = "Added and checked on 13 December 2026. The official page does not show its own publication date."


def base(**kw):
    d = {"status": "published", "verification_status": "verified", "last_verified_at": VERIFIED,
         "published_date": "2026-12-13", "published_note": PUB_NOTE, "international_eligible": "yes"}
    d.update(kw)
    return d


items = []

# ---------------------------------------------------------------- 1. Massey
items.append(base(
    kind="scholarship", slug="massey-university-postgraduate-international-study-grants-2027",
    title="Massey University Postgraduate International Study Grants (2027 Intakes)",
    organization="Massey University", organization_type="university", country_code="NZ", city="",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "university"],
    language_req="unknown", field_of_study="Selected full-time Massey postgraduate degrees, including MBA (Executive), Agribusiness, Applied Linguistics, Arts, Design, Environmental Management, Science, Supply Chain Management and Veterinary Studies",
    min_qualification="New to Massey and enrolling full time in a listed postgraduate degree in 2027; no minimum grade is stated on the page",
    duration="One year",
    funding_coverage="NZ$10,000 towards tuition fees for one year. The page lists no living allowance, accommodation or travel funding.",
    summary="International students starting a listed full-time postgraduate degree at Massey University in any 2027 intake can receive NZ$10,000 towards tuition. There is no separate application: you are assessed when you apply for admission.",
    overview=("The Postgraduate International Study Grants give new-to-Massey international students a NZ$10,000 contribution to tuition fees. The page says the grants are for international students from any region who plan to study full time at Massey in 2027, and the study must be onshore.\n\n"
              "There is no scholarship form. You are assessed at the point of admission, and a successful grant appears on your admission offer. That makes your admission application the whole process.\n\n"
              "The grant only covers the postgraduate degrees on the official list, which includes the Executive MBA and Master of Agribusiness, Applied Linguistics, Arts, Aviation, Design, Environmental Management, Food Technology, International Development, Science and Veterinary Studies, among others."),
    organization_info="Massey University is a public university in New Zealand.",
    eligibility=("- You must be an international student, from any region.\n"
                 "- You must be new to Massey and enrolling for the first time in a postgraduate degree starting in any 2027 intake.\n"
                 "- You must study full time and onshore, in one of the listed degrees.\n"
                 "- You are not eligible if you hold a fully funded government scholarship, including Fed Aid, SACM, Manaaki or TSLS.\n"
                 "- The page names no minimum grade, so check the admission requirements of your degree."),
    required_documents="Not specified by the official source on the overview page. The 2027 International Study Grants regulations are available as a PDF on the page.",
    application_procedure=("1. Choose one of the listed postgraduate degrees.\n"
                           "2. Apply to study at Massey University. There is no separate scholarship application.\n"
                           "3. You are assessed at admission. If you qualify, the grant shows on your offer of place.\n"
                           "4. Questions go to InternationalRecruitment@massey.ac.nz."),
    important_dates="- Applies to postgraduate degrees starting in any intake in 2027\n- The official page states no separate closing date",
    language_details="Not specified by the official source on the grant page. English-language rules are part of each degree's admission requirements.",
    official_source_url="https://www.massey.ac.nz/study/scholarships-and-awards/postgraduate-international-study-grants/",
    application_url="https://www.massey.ac.nz/study/scholarships-and-awards/postgraduate-international-study-grants/",
    rolling=1, deadline_note="No separate closing date is stated. Assessment happens at admission, so apply for your degree before its own admission deadline.",
    verification_notes="Value, eligibility, degree list, exclusions and the no-separate-application rule read on the official Massey page on 13 Dec 2026. No closing date, documents or language rules are given there.",
    recurring=1, next_cycle_note="The grants are offered for each year's intakes. Check the page for the following year.",
    meta_title="Massey Postgraduate International Study Grants 2027",
    meta_description="International students starting a listed full-time postgraduate degree at Massey in 2027 can get NZ$10,000 towards tuition. No separate application.",
    applicant_notes=("- The grant is assessed at admission, so there is nothing extra to submit, but your admission application must be in on time.\n"
                     "- Only the degrees on the list qualify, and only full-time onshore study.\n"
                     "- Fully funded government scholarship holders cannot receive it."),
    faq=("Q: Can Pakistani students apply?\nA: The page says the grants are for international students from any region, so Pakistan is not excluded. You still need to meet the admission requirements of your degree.\n"
         "Q: Is it fully funded?\nA: No. It is NZ$10,000 towards tuition fees for one year.\n"
         "Q: What is the deadline?\nA: The page gives no separate closing date. You are assessed when you apply for admission to a degree starting in 2027.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on the grant page. Check your degree's admission requirements.\n"
         "Q: Do I need a separate application?\nA: No. The page says there is no separate application.\n"
         "Q: Is work experience required?\nA: Not specified by the official source. Some listed degrees, such as the Executive MBA, have their own entry rules.")))

# ---------------------------------------------------------------- 2. Jonkoping
items.append(base(
    kind="scholarship", slug="jonkoping-university-scholarship-non-eu-students-autumn-2027",
    title="Jönköping University Scholarship for Tuition-Paying Students (Autumn 2027)",
    organization="Jönköping University", organization_type="university", country_code="SE", city="Jönköping",
    education_levels=["undergrad", "bs", "masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="On-site bachelor's and master's programmes at Jönköping University",
    min_qualification="Admission, or a pending application, to an on-site bachelor's or master's programme; assessed on academic merit",
    duration="The scholarship covers part of the tuition fee for the duration of the programme, according to the official page",
    funding_coverage="10% to 30% of the tuition fee for the programme you were admitted to. The page states that the scholarship covers part of the tuition fee only and lists no living allowance.",
    summary="Jönköping University gives 10% to 30% tuition reductions to tuition-paying bachelor's and master's students based on academic merit. The application for autumn 2027 is open from 16 October 2026 to 2 May 2027.",
    overview=("Jönköping University offers a limited number of scholarships on behalf of the Swedish government to students who pay tuition fees. They are awarded for academic merit, with an emphasis on academic excellence, and range from 10% to 30% of the tuition fee for the programme you were admitted to.\n\n"
              "You can send the scholarship form before you have an offer. The page says students who have applied to a programme but have not yet received an offer may submit a scholarship application by the deadline. Applications are processed only after the matching programme application is complete and all documents are in.\n\n"
              "The university plans to notify scholarship decisions by 5 May, or shortly after."),
    organization_info="Jönköping University is a university in Jönköping, Sweden.",
    eligibility=("- You must be a citizen of a country whose students are required to pay tuition fees in Sweden. You do not need to live in your country of citizenship when you apply.\n"
                 "- You must be required to pay tuition fees at Jönköping University.\n"
                 "- You must have selected a Jönköping University programme on universityadmissions.se, or have applied through the JU Direct Application.\n"
                 "- You must have applied to an on-site bachelor's or master's programme by the scholarship deadline.\n"
                 "- The scholarship is based on academic merit. The page says awards go to students assessed as able to complete their studies successfully."),
    required_documents=("- Your study application number\n- One letter of recommendation, in English and at most one page (up to two letters are allowed), from, for example, a former teacher or employer\n"
                        "- An individual statement of at most 200 words about your education and career plans\n- The same email address you used in your study application"),
    application_procedure=("1. Apply to a bachelor's or master's programme at Jönköping University through universityadmissions.se or the JU Direct Application.\n"
                           "2. Complete the online JU Scholarship form. A scholarship application is only valid when submitted through that form.\n"
                           "3. Enter your application number and upload your recommendation letter and individual statement.\n"
                           "4. If awarded, confirm acceptance on time or the offer is revoked."),
    important_dates="- Scholarship application open: 16 October 2026 to 2 May 2027\n- Notification: by 5 May 2027, or shortly after",
    language_details="Not specified for the scholarship. The recommendation letter and statement are written in English, and programme language rules apply to admission.",
    official_source_url="https://ju.se/en/education/how-to-apply/scholarships-and-funding/scholarships-from-jonkoping-university",
    application_url="https://ju.se/en/education/how-to-apply/scholarships-and-funding/scholarships-from-jonkoping-university",
    deadline_date="2027-05-02", deadline_note="The page gives the window as 16 October 2026 to 2 May 2027 for programmes starting in autumn 2027.",
    verification_notes="Award range, eligibility, documents, window and notification date read on the official Jönköping University page (last updated 2 Dec 2026) on 13 Dec 2026.",
    recurring=1, next_cycle_note="The scholarship round repeats each year. Check the official page for the next window.",
    meta_title="Jönköping University Scholarship, Autumn 2027 Entry",
    meta_description="10% to 30% tuition reductions for tuition-paying bachelor's and master's students at Jönköping University. Apply 16 Oct 2026 to 2 May 2027.",
    applicant_notes=("- The reduction is a percentage of tuition, not a full award. Plan for the remaining fee and Sweden's living-cost requirement.\n"
                     "- The form is only valid if sent through the online JU Scholarship form, and it is processed only after your programme application is complete."),
    faq=("Q: Can Pakistani students apply?\nA: Yes, if you are a citizen of a country whose students pay tuition fees in Sweden and you apply to an on-site bachelor's or master's programme. The page states the rule by tuition-fee status rather than by naming countries.\n"
         "Q: Is it fully funded?\nA: No. It covers 10% to 30% of the tuition fee.\n"
         "Q: What is the deadline?\nA: 2 May 2027. The window opened on 16 October 2026.\n"
         "Q: Is IELTS required?\nA: Not specified for the scholarship. Language rules apply to your programme application.\n"
         "Q: What documents are required?\nA: Your application number, one recommendation letter (up to two allowed) and a statement of at most 200 words.\n"
         "Q: Can I apply before I get an admission offer?\nA: Yes, by the deadline, as long as you have applied to a programme.")))

# ---------------------------------------------------------------- 3. Galway School of Law
items.append(base(
    kind="scholarship", slug="university-of-galway-school-of-law-global-scholarship-2027",
    title="University of Galway School of Law Global Scholarship (2027)",
    organization="University of Galway, School of Law", organization_type="university", country_code="IE", city="Galway",
    education_levels=["masters", "ms"], funding_types=["partially_funded", "tuition_waiver", "merit", "university"],
    language_req="unknown", field_of_study="Postgraduate taught programmes in the School of Law",
    min_qualification="A First Class Honours degree (Grade 1) or its equivalent",
    duration="Not specified by the official source",
    funding_coverage="Up to 50% of the programme tuition fee. The page lists no living allowance, accommodation or travel funding.",
    summary="International non-EU students who accept a place on a School of Law postgraduate taught programme at University of Galway are automatically considered for up to 50% off tuition. The closing date is 31 March 2027, and a First Class Honours degree is expected.",
    overview=("The School of Law Global Scholarship recognises academic excellence and is for international non-EU students who apply for and accept a place on a postgraduate taught programme in the School of Law. It is a merit scholarship that gives up to 50% of the programme tuition fee to high-achieving students.\n\n"
              "There is no application form. The page says you are automatically considered if you accept a place on one of the programmes before the scholarship closing date, 31 March 2027. Successful applicants are told in early May 2027.\n\n"
              "The requirement is demanding: applicants with a First Class Honours degree (Grade 1) are considered, and the university points to a Global Galway page to work out how your degree compares."),
    organization_info="University of Galway is a university in Galway, Ireland.",
    eligibility=("- You must be an international non-EU student.\n"
                 "- You must apply for and accept a place on a School of Law postgraduate taught programme before 31 March 2027.\n"
                 "- The scholarship is merit-based and applicants with a First Class Honours degree (Grade 1) are considered. The university directs applicants to its Global Galway page for the equivalent in other grading systems.\n"
                 "- No separate application is needed."),
    required_documents="Not specified by the official source on the scholarship page. No separate application is required.",
    application_procedure=("1. Apply for a School of Law postgraduate taught programme at University of Galway.\n"
                           "2. Accept your offer before the scholarship closing date, 31 March 2027.\n"
                           "3. You are considered automatically. Successful applicants are notified in early May 2027."),
    important_dates="- Scholarship closing date: 31 March 2027 (accept your place before this date)\n- Notification: early May 2027",
    language_details="Not specified by the official source on the scholarship page. English-language requirements apply to your programme application.",
    official_source_url="https://www.universityofgalway.ie/business-public-policy-law/school-of-law/courses/postgraduatetaughtcourses/postgraduatescholarships/",
    application_url="https://www.universityofgalway.ie/business-public-policy-law/school-of-law/courses/postgraduatetaughtcourses/postgraduatescholarships/",
    deadline_date="2027-03-31", deadline_note="You must accept a place before this closing date. The page gives no closing time.",
    verification_notes="Eligibility, benefit, automatic consideration, closing date and notification date read on the official University of Galway School of Law page on 13 Dec 2026. Terms and conditions are in a separate document that was not read.",
    recurring=1, next_cycle_note="The scholarship is offered each year. Check the official page for the next intake.",
    meta_title="Galway School of Law Global Scholarship 2027",
    meta_description="Up to 50% off tuition for non-EU students who accept a School of Law postgraduate taught place at University of Galway. Closes 31 March 2027.",
    applicant_notes=("- This one expects a First Class Honours degree (Grade 1) or equivalent, so it suits students with very strong results. It is not aimed at average grades.\n"
                     "- You must accept your place before 31 March 2027. A late acceptance does not count."),
    faq=("Q: Can Pakistani students apply?\nA: The scholarship is for international non-EU students. The page does not name countries, and you must meet the First Class Honours (Grade 1) standard or its equivalent.\n"
         "Q: Is it fully funded?\nA: No. It covers up to 50% of the programme tuition fee.\n"
         "Q: What is the deadline?\nA: 31 March 2027. You must accept a place before that date.\n"
         "Q: Is IELTS required?\nA: Not specified by the official source on the scholarship page.\n"
         "Q: Do I need a separate application?\nA: No. You are automatically considered once you accept a place.\n"
         "Q: When will I know the result?\nA: The page says successful applicants are notified in early May 2027.")))

out = pathlib.Path(__file__).with_name("batch02.json")
out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items written to", out)
