#!/usr/bin/env python3
"""Batch 28: United Nations internship programmes (UN Office at Geneva, UNU-INWEH Hamilton)
read on official pages on 14 Dec 2026.
Run: python3 build_batch28.py -> writes batch28.json"""
import json, pathlib
from jobkit import base, faq, bullets, steps, acad_job, schol, intern, VISA

items = []

# ================================================================ UNOG
items.append(intern(
    slug="united-nations-office-at-geneva-internship-programme-unpaid",
    url="https://www.ungeneva.org/en/about/careers",
    app_url="https://careers.un.org/jobopening?language=en&data=%257B%2522jle%2522:%255B%255D,%2522jc%2522:%255B%2522INT%2522%255D%257D",
    title="United Nations Office at Geneva Internship Programme: Unpaid Two to Six Month Internships for Graduate and Final-Year Students",
    org="United Nations Office at Geneva (UNOG)", otype="other", cc="CH", city="Geneva",
    salary="United Nations interns are not financially remunerated. Visas, travel, accommodation and living expenses are the responsibility of the intern or the sponsoring institution.",
    salary_verified=1,
    summary="The United Nations Office at Geneva takes students and recent graduates as unpaid interns for two to six months through posted internship positions on the UN careers portal. You must be in or have finished a graduate programme, or be in the final year of a first degree.",
    overview=("The United Nations Office at Geneva says internships are intended to promote a better understanding of the work of the United Nations among students and to give UN offices the assistance of students specialised in various professional fields. Internships are not remunerated, and the acquisition of the necessary visas, travel costs and arrangements, and living accommodation are the responsibility of the interns or their sponsoring institutions. The page links to the Internship Positions list on the UN careers portal, the administrative instruction on the UN internship programme and the internship agreement.\n\n"
              "The administrative instruction ST/AI/2020/1, which governs internships in the UN Secretariat, sets the rules: at the time of application you must be enrolled in or have completed a graduate school programme (a second university degree or equivalent, or higher), or be enrolled in or have completed the final academic year of a first university degree programme (minimum bachelor's level or equivalent). Children and siblings of staff members are not eligible to apply. The minimum duration of an internship is two months, which can be extended up to a total of six months, and interns must show proof of valid medical insurance. Interns may not apply for or be appointed to Professional or higher posts during the internship and for six months after it.\n\n"
              "The page does not give an application deadline: openings are advertised as individual internship positions on the UN careers portal, each with its own details, so the listing is rolling and you should check the portal for open positions."),
    orginfo="The United Nations Office at Geneva is the United Nations Secretariat's office in Geneva, Switzerland.",
    elig=["You must be enrolled in or have completed a graduate programme, or be enrolled in or have completed the final academic year of a first university degree programme (minimum bachelor's level or equivalent).",
          "You must not be a child or sibling of a United Nations staff member.",
          "You must show proof of valid medical insurance covering the whole internship.",
          "You are responsible for your visa, travel and accommodation.",
          "Nationality: the page and the administrative instruction set no nationality restriction.",
          "Language requirements: Not specified by the official source on the page; each position states its own."],
    docs="Not specified by the official source on the page; each internship position on the UN careers portal states the documents and requirements it needs.",
    how=["Open the Internship Positions list on the UN careers portal and read the details of each open position.",
         "Check that you meet the eligibility rules of the UN internship administrative instruction.",
         "Apply through the UN careers portal to the positions that match your studies.",
         "If selected, provide proof of medical insurance and sign the internship agreement.",
         "Arrange your own visa, travel and accommodation in Geneva."],
    dates="- Applications: through individual internship positions on the UN careers portal; the page gives no deadline\n- Duration: minimum two months, extendable up to six months in total",
    lang="Not specified by the official source.",
    dnote="Rolling: the page gives no deadline; apply to open internship positions on the UN careers portal, each of which states its own deadline.",
    notes="Programme description, unpaid status and costs read on the official UN Geneva careers page on 14 Dec 2026; eligibility, duration and insurance rules read in the UN internship administrative instruction ST/AI/2020/1 that the same page links. The page does not state a deadline, a stipend or the languages required.",
    mt="UN Geneva Internship Programme | Unpaid UN Internships",
    md="Unpaid two to six month internships at the United Nations Office at Geneva for graduate and final-year students. Apply via the UN careers portal.",
    tips=["Check the UN careers portal often: positions are posted one by one and each has its own deadline.",
          "Read the whole position notice: duties, languages and documents differ between offices.",
          "Plan your Swiss visa and accommodation early, because the UN does not pay for or arrange either.",
          "You must show valid medical insurance for the full period before you start.",
          "After an internship you cannot take a Professional-level UN post for six months."],
    qa=[("Is the UN Geneva internship paid?", "No. The page says internships are not remunerated, and interns or their sponsoring institutions cover visas, travel, accommodation and living costs."),
        ("Who is eligible?", "People enrolled in or who have completed a graduate programme, or the final academic year of a first degree, who are not children or siblings of UN staff."),
        ("How long does an internship last?", "At least two months and up to six months in total."),
        ("How do I apply?", "Through the Internship Positions list on the UN careers portal."),
        ("Is there a deadline?", "The page names none; each position on the portal states its own."),
        ("Can students from Pakistan apply?", "The page and the administrative instruction set no nationality restriction; you must arrange your own visa.")],
    cycle="The page describes a standing programme; internships follow individual positions on the UN careers portal.",
    ))

# ================================================================ UNU-INWEH
items.append(intern(
    slug="unu-inweh-internship-programme-hamilton-canada-water-environment-health",
    url="https://unu.edu/inweh/internship-programme",
    app_url="https://careers.unu.edu",
    title="UNU-INWEH Internship Programme, Hamilton: Three to Six Month Water, Environment and Health Research Internships",
    org="United Nations University Institute for Water, Environment and Health (UNU-INWEH)", otype="other", cc="CA", city="Hamilton",
    salary="Interns without financial support from other sources may be eligible for a stipend from UNU-INWEH that partly covers meals, transport and internet costs; the monthly amount depends on the intern's location and is not stated.",
    salary_verified=0,
    summary="UNU-INWEH offers three to six month full-time internships on water, environment and health research to students and recent graduates, normally on site in Hamilton, Canada. Interns without other funding may get a partial stipend. No vacancy was advertised on 14 December 2026.",
    overview=("The Internship Programme at the United Nations University Institute for Water, Environment and Health is for recent graduates or students enrolled in a graduate programme who want to make a difference in environmental research and policy. The page says interns have come from across the globe, work in an international environment and contribute to UN water research and training projects conducted in developing countries; it calls the programme a volunteer programme. Interns are recruited through a competitive process through specific vacancy announcements, and all interns make a three-month minimum to six-month maximum full-time commitment, with part-time applications considered only in exceptional conditions.\n\n"
              "You must be enrolled in, or have recently completed within two years, the final academic year of a first university degree programme (minimum bachelor's level or equivalent), or a graduate or postgraduate degree programme (master's or doctoral level), in a field relevant to the Institute's work or as specified in the vacancy. You need excellent spoken and written English, and you may intern only once for the UNU Internship Programme. Interns are normally expected to work on site full time in Hamilton, Canada, with proof of health and life or accident insurance valid for the location; under extraordinary conditions the internship may be done remotely.\n\n"
              "Selection considers academic achievements and research accomplishments, two letters of recommendation and a statement of purpose, and only complete applications containing all five required documents are considered; only shortlisted candidates are contacted. The page says there were no vacancies advertised when it was read on 14 December 2026, so you should watch the UNU careers site."),
    orginfo="UNU-INWEH is a United Nations University institute for water, environment and health based in Hamilton, Canada.",
    elig=["You must be enrolled in, or have recently completed within two years, the final year of a first university degree, or a graduate or postgraduate degree programme.",
          "Your field should be relevant to UNU-INWEH's work or the vacancy's field.",
          "You need excellent spoken and written English; other UN languages are an asset.",
          "You may intern only once through the UNU Internship Programme.",
          "You are not eligible if you are a child, sibling, spouse or recognised partner of UNU personnel at the same institute.",
          "On-site interns must show proof of health and life or accident insurance valid in Canada.",
          "Nationality: the page names no restriction."],
    docs=["All five required application documents listed in the vacancy announcement; only complete applications are considered.", "A statement of purpose and two letters of recommendation, which the selection weighs.", "Further documents may be requested only if you are shortlisted."],
    how=["Check that you meet the eligibility criteria on the programme page.",
         "Watch the UNU careers site for an UNU-INWEH internship vacancy.",
         "Complete all five required application documents named in the vacancy.",
         "Submit the application online with every document by the date in the vacancy.",
         "If shortlisted you will be contacted; if selected, arrange insurance, visa and travel to Hamilton."],
    dates="- Applications: through specific vacancy announcements; none was advertised on 14 December 2026\n- Duration: three months minimum, six months maximum, full time",
    lang="Excellent spoken and written English; knowledge of other UN languages is an asset.",
    dnote="Rolling: internships are recruited through specific vacancy announcements, and none was advertised when the page was read on 14 December 2026.",
    notes="Programme description, eligibility, terms, stipend wording and application steps read on the official UNU-INWEH Internship Programme page on 14 Dec 2026. The page states that there were no vacancies advertised, and gives no stipend amount or application deadline.",
    mt="UNU-INWEH Internship Programme | Hamilton, Canada",
    md="Three to six month water, environment and health research internships at UNU-INWEH in Hamilton for graduate students; partial stipend possible.",
    tips=["Watch the UNU careers site: the page says internships are recruited through specific vacancy announcements and none was open on 14 December 2026.",
          "Prepare your statement of purpose and two recommendation letters before a vacancy appears.",
          "Make sure you can commit to at least three months full time.",
          "Tick the funding question honestly on the application form: the stipend is for interns without other support.",
          "You can intern with the UNU Internship Programme only once, so choose the institute carefully."],
    qa=[("Is the UNU-INWEH internship paid?", "It is described as a volunteer programme, but interns without other funding may be eligible for a stipend that partly covers daily expenses; the amount is not stated."),
        ("Who can apply?", "People enrolled in or who finished within two years the final year of a first degree or a graduate or postgraduate programme, with excellent English."),
        ("How long does the internship last?", "Three months minimum and six months maximum, full time."),
        ("Is there a deadline?", "Each internship is advertised as a vacancy; none was advertised when the page was read on 14 December 2026."),
        ("Where is the internship?", "Interns normally work on site in Hamilton, Canada, though remote work is possible in extraordinary conditions."),
        ("Can I do the UNU internship twice?", "No. The page says you may intern only once for the UNU Internship Programme.")],
    cycle="The page describes a standing programme; internships follow individual vacancy announcements.",
    ))

for it in items:
    it["last_verified_at"] = "2026-12-14T00:00:00Z"
    it["published_date"] = "2026-12-14"
    it["published_note"] = "Added and checked on 14 December 2026. The official page does not show its own publication date."
    assert it["verification_status"] == "verified"
    assert 20 <= len(it["meta_title"]) <= 60, (it["slug"], len(it["meta_title"]))
    assert 60 <= len(it["meta_description"]) <= 155, (it["slug"], len(it["meta_description"]))
    assert len(it["summary"]) <= 300, (it["slug"], "summary", len(it["summary"]))
    assert len(it.get("deadline_note") or "") <= 300, (it["slug"], "deadline_note", len(it.get("deadline_note") or ""))
    assert len(it.get("next_cycle_note") or "") <= 300, (it["slug"], "next_cycle_note")
    assert len(it.get("salary_text") or "") <= 600, (it["slug"], "salary_text")
    assert len(it.get("published_note") or "") <= 200, (it["slug"], "published_note")
out = pathlib.Path(__file__).with_name("batch28.json")
out.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(items), "items ->", out.name)
