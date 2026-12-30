// Job adverts from different professions, each with a CV and what the ATS checker must make of the pair.
// Run: node tests/ats_professions.js (test_ats_keywords.py runs it too). "node tests/ats_professions.js show" prints the keywords of every advert.
"use strict";
const fs = require("fs"), path = require("path"), assert = require("assert");
const src = fs.readFileSync(process.env.ATS_JS || path.join(__dirname, "../app/static/js/cv-ats.js"), "utf8");
const from = src.indexOf("  function lines("), to = src.indexOf("  /* ------------------------------------------------------------ reading an uploaded file");
assert(from > 0 && to > from, "the scoring part of cv-ats.js has moved");
const { keywords, score, fromText, never } = new Function(src.slice(from, to) +
  "\nreturn { keywords: keywords, score: score, fromText: fromText, never: function (w) { return !!(STOP[w] || FILLER[w] || GENERIC[w]); } };")();

const cv = (title, work, education, list) => `Sample Person
sample@example.com | +92 300 1234567 | linkedin.com/in/sample
Profile
${title} with 4 years of practice, now looking for the next step in a larger place of work.
Work Experience
${title}, Example Place, 2020 - 2024
${work.map(w => "\u2022 " + w).join("\n")}
Education
${education}
Skills
${list}
`;

const cases = {
  "ICU nurse": {
    ad: `Senior Staff Nurse (ICU)
City Care Teaching Hospital, Lahore
We are looking for a qualified and dedicated ICU nurse to join our critical care team.
Responsibilities:
- Provide critical care to patients on mechanical ventilation
- Recognise and manage sepsis early and record hemodynamic monitoring every hour
- Administer medications, blood products and IV fluids safely
- Take part in code blue and rapid response teams
- Follow infection control policies and complete patient handover
Requirements:
- BSc Nursing or Post-RN BSN
- BLS and ACLS certification (PALS is a plus)
- Minimum 2 years of experience in a Teaching Hospital
- Valid PNC registration`,
    cv: cv("ICU Nurse", ["Gave critical care to 6 people a shift in a 12-bed ICU, 4 of them on mechanical ventilation", "Treated 30 cases of sepsis with early haemodynamic monitoring",
      "Administered medications, blood products and IV fluids to 20 people a week", "Answered 25 code blue calls with the rapid response team", "Led infection control checks and wrote 6 patient handovers a day",
      "Renewed BLS and ACLS in 2023 and kept PNC registration valid"], "BSc Nursing, Example University, 2016 - 2020", "Teamwork, English"),
    missing: [], points: 25, optional: ["PALS"],
    matched: ["BSc Nursing / Post-RN BSN", "BLS", "ACLS", "mechanical ventilation", "critical care", "sepsis", "code blue", "blood products", "rapid response", "infection control"],
    never: ["products", "code", "Teaching", "BSN", "PALS", "staff", "nurse", "hospital", "team", "patients"] },
  "accountant": {
    ad: `Senior Accountant
Northgate Trading (Pvt) Ltd, Karachi
We need a qualified accountant for our finance department.
Responsibilities:
- Prepare journal entries and month-end closing
- Maintain depreciation schedules and the fixed asset register
- Carry out variance analysis against the budget
- Support internal audit and internal controls
Requirements:
- ACCA, CA or ICMA qualified
- Hands-on experience in SAP or Oracle
- QuickBooks or SAP for the branch accounts
- Following company policies and strong communication`,
    cv: cv("Accountant", ["Posted 120 journal entries a month in SAP", "Closed 24 month-end closings in QuickBooks within 5 days", "Kept depreciation for 300 fixed assets", "Explained variance analysis to 6 heads"],
      "ACCA Affiliate, 2019\nBCom, Example University, 2013 - 2017", "Communication, Excel"),
    missing: ["internal audit", "internal controls", "branch accounts"], optional: [],
    matched: ["ACCA / CA / ICMA", "SAP / Oracle", "QuickBooks / SAP", "journal entries", "depreciation", "variance analysis", "month-end closing"],
    never: ["internal", "qualified", "following", "Oracle", "CA", "ICMA", "company", "policies", "schedules"] },
  "civil site engineer": {
    ad: `Civil Site Engineer
Responsibilities:
- Supervise site work and prepare bar bending schedules
- Carry out rate analysis and quantity take-off
- Lead toolbox talks and follow HSE rules
- Prepare progress schedules in Primavera P6 or MS Project
Requirements:
- BSc Civil Engineering
- AutoCAD is essential
- Knowledge of ETABS or SAP2000 is a plus`,
    cv: cv("Site Engineer", ["Planned 14 months of work in Microsoft Project", "Prepared 60 bar bending schedules in AutoCAD", "Led 40 toolbox talks on HSE", "Did the rate analysis for 3 tenders"],
      "B.Sc. Civil Engineering, Example University, 2015 - 2019", "English"),
    missing: ["quantity take-off"], optional: ["ETABS / SAP2000"],
    matched: ["Primavera P6 / MS Project", "bar bending schedules", "rate analysis", "toolbox talks", "HSE", "AutoCAD", "BSc Civil Engineering"],
    never: ["site", "schedules", "civil", "ETABS", "SAP2000", "Primavera P6", "work"] },
  "teacher": {
    ad: `Mathematics Teacher
Green Valley School
Responsibilities:
- Lesson planning and differentiated instruction for mixed ability classes
- Formative and summative assessment
- Use educational technology such as GeoGebra
- Safeguarding and child protection, following school policy
- Regular parent communication
Requirements:
- B.Ed or equivalent
- 2 years of teaching experience`,
    cv: cv("Mathematics Teacher", ["Planned 18 lessons a week with differentiated instruction for 90 pupils", "Set 12 formative assessments and 4 summative assessments a year in GeoGebra", "Reported 5 safeguarding concerns after child protection training"],
      "Bachelor of Education, Example University, 2015 - 2019", "Parent communication, Teaching"),
    missing: [], optional: [],
    matched: ["Lesson planning", "differentiated instruction", "Formative assessment", "summative assessment", "GeoGebra", "Safeguarding", "child protection", "parent communication", "B.Ed", "teaching"],
    never: ["following", "educational", "school", "policy", "formative", "mixed", "ability", "technology"] },
  "software engineer": {
    ad: "Junior Python Developer: REST APIs with Python, Django or Flask; AI and ML with scikit-learn or TensorFlow; Pytest; PostgreSQL; Docker on AWS; CI/CD pipelines; Agile team using Git and Jira; Pandas, NumPy, data analysis; NLP a plus; Kubernetes and Linux. " +
      "You will talk to business and marketing. Good communication skills.",
    cv: cv("Python Developer", ["Built 3 REST APIs in Python and Flask", "Tested 40 modules with Pytest and set up CI/CD in Docker on AWS", "Trained 4 models with sklearn, an Artificial Intelligence and machine learning course project on NLP", "Queried a PostgreSQL database with 2 million rows, using pandas and NumPy for data analysis"],
      "BS Computer Science, Example University, 2016 - 2020", "Git, Jira, Linux, Agile, Communication"),
    missing: ["Kubernetes"], optional: ["NLP"],
    matched: ["Python", "REST APIs", "Django / Flask", "AI", "ML", "scikit-learn / TensorFlow", "Pytest", "NumPy", "Linux", "Agile", "CI/CD", "PostgreSQL", "Docker", "AWS"],
    lightly: ["business", "marketing"], never: ["CI", "CD", "code", "team"] },
  "hotel front office": {
    ad: `Front Office Supervisor
Sea Breeze Hotel, Karachi
Responsibilities:
- Handle guest check-in and check-out using Opera PMS
- Manage room reservations, night audit and cash handling
- Resolve guest complaints and upsell room upgrades
- Coordinate with housekeeping on room allocation
Requirements:
- Diploma in Hotel Management
- Experience with Opera PMS or Fidelio
- Fluent English; Arabic would be great
- Excellent grooming and strong work ethic`,
    cv: cv("Front Desk Agent", ["Checked in 60 guests a day in Fidelio", "Ran the night audit and cash handling for 120 rooms", "Settled 15 guest complaints a month", "Planned room allocation with housekeeping for 4 floors"], "Diploma in Hotel Management, Example Institute, 2018 - 2020", "Reservations"),
    missing: ["room upgrades"], optional: ["Arabic"],
    matched: ["guest check-in", "Opera PMS / Fidelio", "night audit", "cash handling", "guest complaints", "room allocation", "housekeeping", "Diploma in Hotel Management"],
    never: ["guest", "room", "check", "hotel", "Sea", "Breeze", "strong", "excellent", "Opera PMS", "fluent"] },
  "logistics coordinator": {
    ad: `Logistics Coordinator
Responsibilities:
- Plan delivery routes and track shipments daily
- Prepare bills of lading and customs documentation
- Arrange freight forwarding with carriers
- Maintain stock counts in the Warehouse Management System (WMS)
Requirements:
- Knowledge of Incoterms and import regulations
- Experience in route planning
- Certified in dangerous goods handling
- SAP EWM is desirable`,
    cv: cv("Logistics Assistant", ["Planned 30 delivery routes a week", "Issued 200 bills of lading under Incoterms 2020", "Checked stock counts in the WMS for 4 sites", "Handled 12 tonnes of dangerous goods without an incident", "Arranged freight forwarding for 20 customs documents"], "BBA, Example University, 2015 - 2019", "Route planning"),
    missing: ["import regulations"], optional: ["SAP EWM"],
    matched: ["delivery routes", "bills of lading", "customs documentation", "freight forwarding", "stock counts", "Warehouse Management System", "Incoterms", "route planning", "dangerous goods handling"],
    never: ["routes", "daily", "SAP", "goods", "logistics", "stock", "system"] },
  "beekeeper, a trade on no list": {
    ad: `Apiary Technician
Duties:
- Inspect hives and carry out queen rearing
- Treat colonies for varroa mites
- Honey extraction and wax rendering
Requirements:
- Experience in hive inspection and swarm control
- Proficiency in pollen analysis
- A driving licence is preferred`,
    cv: cv("Beekeeper", ["Inspected 80 hives a week and controlled 14 swarms", "Extracted 900 kg of honey", "Reared 60 queens", "Treated 40 colonies against varroa mites"], "FSc, Example College, 2012 - 2014", "Wax rendering"),
    missing: ["pollen analysis"], optional: ["driving licence"],
    matched: ["queen rearing", "varroa mites", "honey extraction", "wax rendering", "hive inspection", "swarm control"],
    never: ["queen", "honey", "control", "analysis", "inspect", "treat", "technician", "hives"] },
  "dental technician, headings without colons": {
    ad: `Dental Laboratory Technician
Bright Smile Dental Lab is looking for a hard working technician.
What you will do
Finish acrylic dentures and wax try-ins
Operate CAD/CAM milling machines and porcelain furnaces
What you need
Diploma in Dental Technology
Knowledge of zirconia staining and occlusion
Orthodontic appliance experience would be an added advantage
What we offer
Competitive salary, medical cover, annual bonus`,
    cv: cv("Dental Technician", ["Finished 300 acrylic dentures", "Milled 80 crowns with CAD/CAM", "Stained 50 zirconia crowns"], "Diploma in Dental Technology, Example Institute, 2016 - 2018", "Occlusion"),
    missing: ["wax try-ins", "porcelain furnaces"], optional: ["orthodontic appliance"],
    matched: ["acrylic dentures", "CAD/CAM", "Diploma in Dental Technology", "zirconia staining", "occlusion"],
    never: ["medical cover", "salary", "bonus", "Bright Smile", "machines", "hard working"] },
  "sales, one paragraph": {
    ad: "We are hiring energetic sales executives for our growing team. You will visit retailers and handle customer complaints. Must have a valid driving license. Experience in FMCG or pharma sales required. Knowledge of Salesforce or any CRM is a plus. " +
      "Bachelor's degree in Business, Marketing or a related field.",
    cv: cv("Sales Officer", ["Sold FMCG goods to 90 shops", "Settled 20 customer complaints a month", "Drove 900 km a month with a full driving licence"], "BS Economics, Example University, 2015 - 2019", "Negotiation"),
    missing: [], optional: ["Salesforce / CRM"],                          // whether economics is "a related field" is not for the checker to say
    matched: ["FMCG / pharma sales", "driving license", "customer complaints"], never: ["energetic", "retailers", "growing", "CRM", "Salesforce", "Pharma"] },
};

// Small rules, each with a sentence: the keywords that must be required, and those that must be optional.
const phrases = [
  ["Requirements: Excel and SQL required, Tableau a plus.", ["Excel", "SQL"], ["Tableau"]],
  ["Requirements: must know AutoCAD, Revit preferred.", ["AutoCAD"], ["Revit"]],
  ["Requirements: AutoCAD; Revit (nice to have); SketchUp.", ["AutoCAD", "SketchUp"], ["Revit"]],
  ["Requirements:\n- Python\nNice to have:\n- Docker\n- Terraform", ["Python"], ["Docker", "Terraform"]],
  ["Requirements:\n- IFRS\nPreferred qualifications\n- ACCA or CMA", ["IFRS"], ["ACCA / CMA"]],
  ["Requirements: phlebotomy, ideally with paediatric triage.", ["phlebotomy"], ["triage"]],
  ["Requirements: litigation. Preference will be given to candidates with arbitration experience.", ["litigation"], ["arbitration"]],
  ["Requirements: payroll. Knowledge of labour law will be an added advantage.", ["payroll"], ["labour law"]],
  ["Requirements: fixed asset register and depreciation. We offer an annual bonus.", ["fixed asset register", "depreciation"], []],
  ["Requirements: either SPSS or Stata, and NVivo.", ["SPSS / Stata", "NVivo"], []],
  ["Requirements: ERP system (SAP/Oracle/NetSuite) and Excel.", ["ERP", "SAP / Oracle / NetSuite", "Excel"], []],
  ["Requirements: HTML/CSS and CI/CD.", ["HTML", "CSS", "CI/CD"], []],
  ["Requirements: qualitative or quantitative research.", ["qualitative research / quantitative research"], []],
  ["Requirements: accounts payable and receivable.", ["accounts payable", "accounts receivable"], []],
  ["Requirements: LLB or BBA; M.Sc. Statistics or Economics.", ["LLB / BBA", "MSc Statistics / Economics"], []],
];

const all = r => ({ have: r.have, missing: r.missing, optional: r.nice.map(k => k.term), general: r.general.map(k => k.term) });
const low = list => list.map(x => x.toLowerCase());
const tests = {};
Object.keys(cases).forEach(name => tests[name] = () => {
  const c = cases[name], r = score(fromText(c.cv), c.ad), got = all(r), said = JSON.stringify(got);
  assert.deepStrictEqual(low(got.missing).sort(), low(c.missing).sort(), "missing: " + said);
  c.matched.forEach(x => assert(low(got.have).includes(x.toLowerCase()), x + " not matched: " + said));
  assert.deepStrictEqual(low(got.optional).sort(), low(c.optional).sort(), "optional: " + said);
  (c.lightly || []).forEach(x => assert(low(got.general).includes(x), x + " is not a general word: " + said));
  const every = low([].concat(got.have, got.missing, got.general));
  c.never.forEach(x => assert(!every.includes(x.toLowerCase()), x + " was extracted: " + said));
  if (c.points) assert.strictEqual(r.jobPoints, c.points, said);
});
phrases.forEach(([ad, required, optional]) => tests["reads: " + ad.replace(/\n/g, " / ")] = () => {
  const list = keywords(ad), said = JSON.stringify(list.map(k => k.term + (k.optional ? "?" : "")));
  assert.deepStrictEqual(low(list.filter(k => !k.optional && k.kind !== "general").map(k => k.term)).sort(), low(required).sort(), said);
  assert.deepStrictEqual(low(list.filter(k => k.optional).map(k => k.term)).sort(), low(optional).sort(), said);
});
tests["no padding word is a keyword, and nothing optional or alternative is ever missing"] = () => {
  const adverts = Object.keys(cases).map(n => cases[n].ad).concat(phrases.map(p => p[0]));
  const texts = Object.keys(cases).map(n => cases[n].cv).concat(cv("Clerk", ["Filed 20 letters a day"], "FSc, Example College, 2012 - 2014", "English"));
  adverts.forEach(ad => {
    const list = keywords(ad);
    assert(list.length, "nothing was found in: " + ad);
    list.forEach(k => assert(!never(k.term.toLowerCase()), "\u201c" + k.term + "\u201d is a padding word, in: " + ad));
    const parts = [].concat(...list.filter(k => k.any).map(k => k.any.map(x => x.term))), extra = list.filter(k => k.optional).map(k => k.term);
    texts.forEach(text => score(fromText(text), ad).missing.forEach(m => assert(!parts.includes(m) && !extra.includes(m), m + " is shown as missing for: " + ad)));
  });
};
tests["an optional keyword adds a little and never takes away"] = () => {
  const ad = "Requirements:\n- Payroll\n- Bookkeeping\n- Knowledge of Xero is a plus", without = ad.replace(/\n.*plus$/, "");
  const text = line => cv("Clerk", ["Ran payroll for 40 people", line], "BCom, Example College, 2012 - 2014", "English");
  const none = score(fromText(text("Filed 20 letters a day")), ad), plain = score(fromText(text("Filed 20 letters a day")), without), xero = score(fromText(text("Kept 20 ledgers in Xero")), ad);
  assert.strictEqual(none.jobPoints, plain.jobPoints); assert(xero.jobPoints > none.jobPoints && xero.jobPoints <= none.jobPoints + 2, none.jobPoints + " to " + xero.jobPoints);
  assert.deepStrictEqual(none.missing, ["Bookkeeping"]);
};
tests["a skill that is only in the skills list still counts for half"] = () => {
  const ad = "Requirements:\n- Rebar detailing\n- Scaffold inspection", doc = (work, list) => score(fromText(cv("Foreman", work, "DAE Civil, Example College, 2012 - 2014", list)), ad);
  const shown = doc(["Finished rebar detailing for 3 bridges", "Passed 20 scaffold inspections"], "English"), listed = doc(["Led a crew of 12", "Finished 3 bridges"], "Rebar detailing, scaffold inspection");
  assert.strictEqual(shown.jobPoints, 25); assert(listed.jobPoints >= 12 && listed.jobPoints <= 13, String(listed.jobPoints));
};
tests["degrees written in different ways are the same degree"] = () => {
  const has = (degree, ad) => score(fromText(cv("Officer", ["Filed 20 letters a day"], degree + ", Example University, 2012 - 2016", "English")), "Requirements:\n- " + ad + "\n- Payroll").missing.join() === "Payroll";
  [["BSN", "BSc Nursing"], ["B.S. Nursing", "BSN"], ["Bachelor of Science in Nursing", "BSc Nursing"], ["BCom", "B.Com"], ["Bachelor of Commerce", "B.Com"], ["BS Civil Engineering", "BSc in Civil Engineering"], ["BSCS", "Bachelor's degree in Computer Science"],
    ["MSc Physics", "BSc Physics"], ["Bachelor of Science in Accounting and Finance", "Bachelor's degree in Accounting or Finance"]].forEach(([a, b]) => assert(has(a, b), a + " should answer " + b));
  [["BSc Physics", "MSc Physics"], ["BSc Physics", "BSc Nursing"], ["Diploma in Nursing", "BSc Nursing"]].forEach(([a, b]) => assert(!has(a, b), a + " should not answer " + b));
};
tests["weak openings and stock words are named"] = () => {
  const tips = (work, profile) => { const r = score(fromText(cv("Teacher", work, "BEd, Example University, 2012 - 2016", "English").replace("with 4 years", profile || "with 4 years")), ""); return { r, text: r.tips.map(t => t.title + ": " + t.text).join("\n") }; };
  const strong = ["Taught 90 pupils", "Planned 18 lessons a week", "Raised the pass rate by 12 percent", "Organised 3 science fairs", "Led a club of 25 pupils"];
  assert.strictEqual(tips(strong).r.stats.weak, 0);
  ["Responsible for 3 classes", "Doing the timetable for 12 teachers", "Giving extra lessons to 10 pupils", "Helping 5 new teachers"].forEach(l => {
    const t = tips(strong.concat(l)); assert.strictEqual(t.r.stats.weak, 1); assert(t.text.includes("\u201c" + l + "\u201d"), t.text); });
  ["hard working", "hardworking", "punctual", "dedicated", "self-motivated", "go-getter"].forEach(w => assert(tips(strong, "is " + w + " and").text.includes("\u201c" + w + "\u201d"), w));
  assert(!/stock/i.test(tips(strong.concat("Moved 4 sites to a dedicated server")).text));
  const old = score(fromText(cv("Teacher", strong, "BEd, Example University, 2012 - 2016", "English").replace("Profile", "Objective")), "");
  assert(old.tips.some(t => /Objective/.test(t.title)), "a bare Objective heading is not mentioned");
};

if (process.argv[2] === "show") {
  Object.keys(cases).forEach(n => { const l = keywords(cases[n].ad), f = g => l.filter(g).map(k => k.term).join(", ") || "-"; console.log(`${n}\n  required: ${f(k => !k.optional && k.kind !== "general")}\n  optional: ${f(k => k.optional)}\n  general:  ${f(k => !k.optional && k.kind === "general")}`); });
  process.exit(0);
}
let bad = 0;
Object.keys(tests).forEach(name => { try { tests[name](); console.log("ok   " + name); } catch (e) { bad++; console.log("FAIL " + name + "\n     " + e.message.split("\n").slice(0, 14).join("\n     ")); } });
process.exit(bad ? 1 : 0);
