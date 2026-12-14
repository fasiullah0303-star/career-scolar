#!/usr/bin/env python3
"""Batch 26: international organisation internships (ITLOS Hamburg, UNRIC Brussels, IMO London)
read on official pages on 13 Dec 2026.
Run: python3 build_batch26.py -> writes batch26.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, schol, intern, VISA

items = []

# ================================================================ ITLOS
items.append(intern(
    slug="itlos-registry-internship-programme-hamburg-july-september-2027",
    url="https://www.itlos.org/en/main/the-registry/training/internship-programme/",
    title="International Tribunal for the Law of the Sea Registry Internship, Hamburg (Three Months; July to September 2027 Round Closes 31 December 2026)",
    org="International Tribunal for the Law of the Sea (ITLOS)", otype="other", cc="DE", city="Hamburg",
    salary="Interns receive no remuneration. Interns from developing countries on the OECD list who need financial help can apply to the Trust Fund for the Law of the Sea, which pays a monthly allowance; the amount is not stated.",
    salary_verified=0,
    summary="ITLOS offers three-month unpaid Registry internships in Hamburg to students and recent graduates of law, international relations, library science and translation from all over the world. The July to September 2027 round closes 31 December 2026; a Trust Fund helps developing-country interns.",
    overview=("The International Tribunal for the Law of the Sea offers a limited number of internships each year to students and recent graduates of law, international relations, public relations, political science, library science and translation. Interns work under the supervision of Registry officials on matters relevant to the Tribunal's work in the Legal Office, the Library and Archives, Linguistic Services or the Press Office. The programme is full-time and normally lasts three months; periods generally run January to March, April to June, July to September and October to December. The Tribunal says its interns are students or recent graduates from all over the world and that geographical diversity and gender balance are considered in selection.\n\n"
              "The Tribunal says the application period for the July to September 2027 internship is open with a deadline of 31 December 2026, and that applications for later periods may also be submitted. The general deadlines are 30 June of the previous year for January to March, 30 September of the previous year for April to June, 31 December of the previous year for July to September, and 31 March of the same year for October to December.\n\n"
              "Applicants should have completed at least three years of university studies, normally be enrolled in a degree-granting or postgraduate course at the time of application and during the internship (or be a recent graduate), normally be no more than 32 years old, have a good command of English and/or French and an interest in international law, especially the law of the sea. Interns receive no remuneration and cover their own travel, accommodation, living expenses and German visa costs. A Trust Fund for the Law of the Sea provides a limited amount of living and travel assistance to interns who are nationals of a developing country on the OECD list, normally resident there and in need of financial help; you must indicate your interest in funding in the online application form, and late funding applications are not considered."),
    orginfo="The International Tribunal for the Law of the Sea is an international court with its Registry in Hamburg, Germany.",
    elig=["You should have completed at least three years of university studies.",
          "You should normally be enrolled in a degree-granting or postgraduate course at the time of application and during the internship, or be a recent graduate.",
          "You should normally be no more than 32 years of age.",
          "You need a good command of English and/or French and an interest in international law, in particular the law of the sea.",
          "Library interns should study library science or archival administration; linguistic interns should be enrolled in a translation degree and work between English and French.",
          "Funding from the Trust Fund is for nationals of a developing country on the OECD list who normally live there and need financial help; you must say so in the application form.",
          "Nationality: the page says interns come from all over the world; visa assistance is limited to help from the internship coordinator."],
    docs=["The completed online application form.", "A covering letter of no more than one page.", "A resume or curriculum vitae.", "A brief sample of research work in English or French of no more than ten pages, if possible on a topic relevant to the Tribunal's work.",
          "Proof of enrolment, your degrees or diplomas and a list of courses or grade transcript.", "References.", "Language certificates, where relevant."],
    how=["Choose your internship period and note its deadline: 31 December 2026 for July to September 2027, 31 March for October to December, 30 September for April to June and 30 June for January to March (each of the first, third and fourth in the previous year).",
         "Complete the online application form and indicate if you want to apply for Trust Fund funding.",
         "Attach the covering letter, CV, research sample, proof of enrolment and transcripts, references and any language certificates.",
         "Submit the full application by the deadline; incomplete applications are not considered.",
         "If selected, arrange your German visa (the coordinator can assist), health insurance, a medical certificate and accommodation in Hamburg."],
    dates="- 31 December 2026: application deadline for the July to September 2027 internship\n- 31 March (same year): deadline for October to December\n- 30 September (previous year): deadline for April to June\n- 30 June (previous year): deadline for January to March\n- Duration: usually three months, full time",
    lang="A good command of English and/or French.",
    dnote="31 December 2026 is the deadline for the July to September 2027 internship period; applications for other periods follow the dates listed.",
    notes="Eligibility, internship periods, deadlines, funding, costs and application documents read on the official ITLOS Registry Internship Programme page on 13 Dec 2026. The page does not state the number of places or the amount of the Trust Fund allowance.",
    mt="ITLOS Registry Internship Hamburg July to September 2027",
    md="Three-month Registry internships at the Law of the Sea Tribunal in Hamburg. Apply by 31 December 2026 for July to September 2027; funding is available.",
    deadline="2026-12-31",
    tips=["Tick the Trust Fund funding box in the online form if you are from a developing country on the OECD list: late funding requests are not considered.",
          "The ten-page research sample should be on law of the sea or a closely related topic.",
          "The 32-year age limit is stated as 'normally', but check your eligibility before applying.",
          "Plan your German visa early; the internship coordinator can help once you are selected.",
          "Incomplete applications are not considered, so assemble every document before submitting."],
    qa=[("When is the next deadline?", "31 December 2026 for the July to September 2027 internship period."),
        ("Is the ITLOS internship paid?", "No. Interns receive no remuneration, but a Trust Fund gives a monthly allowance to some interns from developing countries on the OECD list."),
        ("Can students from Pakistan apply?", "The page says interns come from all over the world and sets no nationality restriction; funding is for nationals of developing countries on the OECD list who need financial help."),
        ("Who is eligible?", "Students and recent graduates with at least three years of university study, normally not older than 32, with good English and/or French."),
        ("How long is the internship?", "Usually three months, full time, in the Registry in Hamburg."),
        ("What must I submit?", "An online application form, a one-page covering letter, a CV, a research sample of up to ten pages, proof of enrolment and transcripts, and references.")],
    cycle="The Tribunal runs four internship periods a year with fixed application deadlines.",
    ))

# ================================================================ UNRIC
items.append(intern(
    slug="unric-internship-programme-brussels-united-nations-western-europe",
    url="https://unric.org/en/unric-internship-programme/",
    app_url="https://unric.org/en/brussels-vacancies/",
    title="UNRIC Internship Programme, Brussels: Three to Six Months at the United Nations Regional Information Centre for Western Europe",
    org="United Nations Regional Information Centre for Western Europe (UNRIC)", otype="other", cc="BE", city="Brussels",
    salary="United Nations interns are not paid. Travel, insurance, accommodation and living expenses are borne by the intern or the sponsoring institution.",
    salary_verified=1,
    summary="The UN Regional Information Centre for Western Europe takes interns for three to six months. You must be enrolled in a master's or PhD programme or in the final year of a bachelor's, with excellent English, French or another European language. The internship is unpaid.",
    overview=("The United Nations Regional Information Centre for Western Europe (UNRIC) describes its internship as a first-hand impression of the day-to-day working environment of the United Nations for people thinking of entering diplomacy and public policy. Interns work with career professionals and other international interns, are exposed to high-profile conferences, take part in meetings and contribute to analytical work and organisational policy. The page says interns initially take on the responsibility they can shoulder, with room to grow.\n\n"
              "To be an intern you must be enrolled in a master's or PhD programme, or in the final year of a bachelor's programme, have an excellent command of English, French or other European languages, and not be the child or sibling of a UN Secretariat staff member. The programme lasts at least three months and can last up to six. United Nations interns are not paid, and all costs of travel, insurance, accommodation and living are borne by the intern or the sponsoring institution. You are responsible for obtaining and financing your visa and for showing proof of valid major global medical insurance.\n\n"
              "For information and open vacancies in Brussels, the page points to the UNRIC Brussels vacancies page; to apply for an internship at all major UN locations it points to careers.un.org. The page does not state a deadline, so the listing is rolling and you must check the vacancies page for open positions."),
    orginfo="The United Nations Regional Information Centre for Western Europe is the UN information centre for Western Europe, based in Brussels, Belgium.",
    elig=["You must be enrolled in a master's or PhD programme, or in the final year of a bachelor's programme.",
          "You need an excellent command of English, French or other European languages.",
          "You must not be a child or sibling of a United Nations Secretariat staff member.",
          "You are responsible for your visa, travel, accommodation and a valid major global medical insurance.",
          "Nationality: the page names no restriction."],
    docs="Not specified by the official source on the programme page; each vacancy states its own requirements.",
    how=["Check the UNRIC Brussels vacancies page for open internship positions.",
         "To apply for internships at major UN locations, use the UN careers portal at careers.un.org and select the internship category.",
         "If selected, arrange your visa, travel and medical insurance, and keep information from the internship confidential."],
    dates="- Applications: through open vacancies; the page gives no deadline\n- Duration: at least three months and up to six months",
    lang="An excellent command of English, French or other European languages.",
    dnote="Rolling: the page gives no deadline; apply to open internship vacancies when they are posted.",
    notes="Eligibility, duration, costs and the application route read on the official UNRIC internship programme page on 13 Dec 2026; the Brussels vacancies page showed no listing text. The page does not state a stipend, a deadline or the number of places.",
    mt="UNRIC Internship Programme | Brussels, 3 to 6 Months",
    md="Three to six month unpaid internships at the UN Regional Information Centre in Brussels for master's, PhD and final-year bachelor's students.",
    tips=["Check the UNRIC Brussels vacancies page often, because internships are tied to open vacancies.",
          "Budget for the full cost of your stay: UN interns are not paid.",
          "You need major global medical insurance and must arrange your own visa.",
          "If you are in the first years of a bachelor's, the page does not cover you: you need to be in the final year."],
    qa=[("Is the UNRIC internship paid?", "No. The page says UN interns are not paid and must cover their own travel, insurance, accommodation and living costs."),
        ("Who is eligible?", "Students enrolled in a master's or PhD programme, or in the final year of a bachelor's, with excellent English, French or another European language."),
        ("How long does it last?", "At least three months and up to six months."),
        ("How do I apply?", "Through the UNRIC Brussels vacancies page, or the UN careers portal for other UN locations."),
        ("Is there a deadline?", "The page gives none; check the vacancies page for open positions."),
        ("Can Pakistani students apply?", "The page sets no nationality restriction; you must obtain your own visa.")],
    cycle="The page describes a standing programme; internships follow open vacancies.",
    ))

# ================================================================ IMO
items.append(intern(
    slug="imo-research-internship-programme-london-master-phd-students",
    url="https://www.imo.org/en/ourwork/ero/pages/internship-default.aspx",
    app_url="https://www.imo.org/en/OurWork/ERO/Pages/Administrative-procedure-to-apply-to-the-programme.aspx",
    title="IMO Research Internship Programme, London: Two Weeks to Three Months for Master's and PhD Students Writing a Dissertation",
    org="International Maritime Organization (IMO)", otype="other", cc="GB", city="London",
    salary="IMO internships are unpaid. Interns or their sponsoring institutions cover travel, insurance, accommodation and living expenses.",
    salary_verified=1,
    summary="The International Maritime Organization hosts a very small research internship programme in London for master's and PhD students whose dissertation relates to its work. Internships last two weeks to three months and are unpaid; places are given first come, first served.",
    overview=("The International Maritime Organization welcomes students who wish to do an internship at its headquarters in London. The page stresses that IMO internships are research centred: the programme is designed for students doing research on activities relating to the Organization's work, mainly to write a dissertation or advance their research, and it does not offer work experience attached to the Secretariat. While researching at IMO, interns can observe the functioning of a United Nations organization and may meet IMO experts and observe proceedings.\n\n"
              "Students must hold a university degree and be enrolled in a master's or PhD programme. Applicants are considered at the request of their government or appropriate governmental authority (if their country is an IMO Member State) or at the request of a university or institution of higher education. Applicants must give a summary of their research indicating the areas of IMO's work it relates to, and must have a working knowledge of English, French or Spanish. Internships last two weeks to a maximum of three months and start at the beginning or middle of a month.\n\n"
              "Interns work in the Maritime Knowledge Centre during working hours, and the internship is unpaid: interns or their sponsoring institutions pay for travel, insurance, accommodation and living expenses, and interns must obtain and finance their own UK visa, without IMO assistance. Applications must come with signed agreements from the supporting government agency or academic institution and from the applicant stating that the stay entails no financial implications, legal obligations or liabilities for the Organization. Applications are processed on a first come, first served basis through the External Relations Office."),
    orginfo="The International Maritime Organization is the United Nations specialized agency for shipping, headquartered in London, United Kingdom.",
    elig=["You must hold a university degree and be enrolled in a master's or PhD programme.",
          "Your application must be made at the request of your government or governmental authority (if your country is an IMO Member State) or of a university or higher education institution.",
          "Your research must relate to the work of the Organization, and you must give a research summary.",
          "You need a working knowledge of at least one official language: English, French or Spanish.",
          "You must obtain and finance your own UK visa; IMO will not assist.",
          "Places are limited and given on a first come, first served basis."],
    docs=["The application form and its enclosures, addressed to the External Relations Office.", "A summary of your research and the specific areas of IMO's work it relates to.", "Signed agreements from the supporting government agency or academic institution and from you, confirming that the stay has no financial implications or liabilities for IMO."],
    how=["Read the programme guidelines and check the Maritime Knowledge Centre catalogue and IMODOCS for material for your research.",
         "Complete the application form and its enclosures, stating your research subject and the period of internship you need.",
         "Obtain the signed agreements from your government agency or academic institution and from yourself.",
         "Send all documentation by email to the External Relations Office; applications are processed first come, first served.",
         "If authorised, arrange your UK visa and funding; internships start at the beginning or middle of a month."],
    dates="- Applications: accepted continuously, processed first come, first served\n- Duration: two weeks to a maximum of three months\n- Start dates: the beginning or middle of a month",
    lang="A working knowledge of at least one of English, French or Spanish.",
    dnote="Rolling: the page names no deadline; places are limited and given on a first come, first served basis.",
    notes="Programme objectives, eligibility, duration, costs and the application procedure read on the official IMO internship programme and how-to-apply pages on 13 Dec 2026. The pages do not give a deadline or the number of places.",
    mt="IMO Research Internship Programme | London",
    md="Unpaid two-week to three-month research internships at the International Maritime Organization in London for master's and PhD students.",
    tips=["The programme is for research, not work experience: your dissertation must relate to IMO's work.",
          "Ask your government authority or university to support your application, because the page says applicants are considered at their request.",
          "Check the Maritime Knowledge Centre catalogue first to make sure it has material for your research topic.",
          "Apply early: acceptance is first come, first served and places are few.",
          "Arrange your own UK visa and funding; IMO does not help with either."],
    qa=[("Is the IMO internship paid?", "No. IMO internships are unpaid; interns or their sponsoring institutions pay all costs."),
        ("Who can apply?", "Students with a university degree who are enrolled in a master's or PhD programme and are researching a topic related to IMO's work."),
        ("Who must support my application?", "Applicants are considered at the request of their government or governmental authority, or of their university or higher education institution."),
        ("How long is the internship?", "From two weeks up to a maximum of three months."),
        ("Is there a deadline?", "The page names none; places are processed first come, first served."),
        ("Does IMO help with visas?", "No. Interns must obtain and finance the necessary UK visa or other documents themselves.")],
    cycle="The page describes a standing programme with continuous applications.",
    ))

for it in items:
    assert it["verification_status"] == "verified"
    assert 20 <= len(it["meta_title"]) <= 60, (it["slug"], len(it["meta_title"]))
    assert 60 <= len(it["meta_description"]) <= 155, (it["slug"], len(it["meta_description"]))
    assert len(it["summary"]) <= 300, (it["slug"], "summary", len(it["summary"]))
    assert len(it.get("deadline_note") or "") <= 300, (it["slug"], "deadline_note")
    assert len(it.get("next_cycle_note") or "") <= 300, (it["slug"], "next_cycle_note")
    assert len(it.get("salary_text") or "") <= 600, (it["slug"], "salary_text")
out = pathlib.Path(__file__).with_name("batch26.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
