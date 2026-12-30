// Checks the ATS checker's keyword matching and scoring without a browser. Run: node tests/ats_keywords.js (test_ats_keywords.py runs it too).
// It takes the scoring part out of the page's own script, so what is tested here is what visitors get.
"use strict";
const fs = require("fs"), path = require("path"), assert = require("assert");
const src = fs.readFileSync(path.join(__dirname, "../app/static/js/cv-ats.js"), "utf8");
const from = src.indexOf("  function lines("), to = src.indexOf("  /* ------------------------------------------------------------ reading an uploaded file");
assert(from > 0 && to > from, "the scoring part of cv-ats.js has moved");
const { keywords, score, fromText } = new Function(src.slice(from, to) + "\nreturn { keywords: keywords, score: score, fromText: fromText };")();

const terms = jd => keywords(jd).map(k => k.term);
const skills = jd => keywords(jd).filter(k => k.kind === "skill").map(k => k.term);
const HEAD = "Sample Person\nsample@example.com | +92 300 1234567 | linkedin.com/in/sample\nProfile\nComputing graduate applying for a first job in software.\nEducation\nBS Computer Science, Example University, 2020 - 2024\n";
const cv = (work, list) => HEAD + "Experience\nIntern, Example Company, 2023 - 2024\n" + work.map(w => "\u2022 " + w).join("\n") + "\nSkills\n" + (list || "Teamwork") + "\n";
const check = (text, jd) => score(fromText(text), jd);
const has = (text, jd, term) => { const r = check(text, jd); assert(r.have.concat(r.missing).includes(term), term + " was not taken from the advert: " + terms(jd)); return r.have.includes(term); };
const AD = s => "We are looking for a candidate. Requirements: experience with " + s + ".";
const JUNIOR = "Junior Python Developer: REST APIs with Python, Django or Flask; ML with scikit-learn or TensorFlow; Pytest; PostgreSQL; Docker on AWS; CI/CD pipelines; Agile team using " +
  "Git and Jira; Pandas, NumPy, data analysis; NLP a plus; Kubernetes and Linux; communication skills.";

const tests = {
  "CI/CD is one keyword and a CV with CI/CD pipelines matches it"() {
    const t = terms(AD("CI/CD and Docker"));
    assert(t.includes("CI/CD")); assert(!t.some(x => /^(ci|cd)$/i.test(x)));
    assert(has(cv(["Built CI/CD pipelines for 3 services"]), AD("CI/CD"), "CI/CD"));
    assert(has(cv(["Set up continuous integration for 3 services"]), AD("CI/CD"), "CI/CD"));
    assert(has(cv(["Built CI/CD pipelines for 3 services"]), AD("continuous integration / continuous delivery"), "continuous integration / continuous delivery"));
    assert(!has(cv(["Sold 30 music CD albums at a fair"]), AD("CI/CD"), "CI/CD"));
  },
  "other joined names stay whole"() {
    const ad = AD("A/B testing, UI/UX, TCP/IP, R&D, C++, C#, .NET, Node.js, Next.js");
    assert.deepStrictEqual(skills(ad), ["A/B testing", "UI/UX", "TCP/IP", "R&D", "C++", "C#", ".NET", "Node.js", "Next.js"]);
    assert(!has(cv(["Raised net income by 12 percent"]), ad, ".NET"));
  },
  "AI and Artificial Intelligence match in both directions"() {
    const pairs = [["AI", "Artificial Intelligence"], ["ML", "machine learning"], ["NLP", "natural language processing"], ["BI", "business intelligence"],
      ["data visualisation", "data visualization"], ["PostgreSQL", "Postgres"], ["Node.js", "NodeJS"], ["Kubernetes", "K8s"], ["scikit-learn", "sklearn"]];
    pairs.forEach(([a, b]) => {
      assert(has(cv(["Used " + b + " in 2 university projects"]), AD(a), a), b + " should answer " + a);
      assert(has(cv(["Used " + a + " in 2 university projects"]), AD(b), b), a + " should answer " + b);
    });
    assert.strictEqual(skills(AD("AI (Artificial Intelligence), and more AI")).length, 1);
    // American and British spelling, and other forms of the same word
    [["hemodynamic monitoring", "Monitored haemodynamic readings of 12 people"], ["soil reconciliation", "Reconciled 40 soil maps"], ["oxygen administration", "Administered oxygen to 12 people"],
      ["behavior tracking", "Tracked behaviour in 4 groups"]].forEach(([a, line]) => assert(has(cv([line]), AD(a), a), line + " should answer " + a));
  },
  "the skills that were missed are found"() {
    const want = ["NumPy", "Pytest", "scikit-learn", "NLP", "Kubernetes", "Linux", "Agile"];
    assert.deepStrictEqual(skills(AD(want.join(", "))), want);
    assert(skills(AD("Google Analytics")).includes("Google Analytics"));
    assert.deepStrictEqual(skills(AD(want.join(", ").toLowerCase())), want.map(x => x.toLowerCase()));
    const all = terms(JUNIOR);
    want.filter(x => x !== "scikit-learn").concat("Python", "REST APIs", "Django / Flask", "ML", "scikit-learn / TensorFlow", "PostgreSQL", "Docker", "AWS", "CI/CD", "Git", "Jira", "Pandas", "data analysis", "communication skills")
      .forEach(x => assert(all.includes(x), x + " missing from " + all));
  },
  "no keyword under three letters unless it is on the allow list"() {
    const ok = ["ai", "ml", "bi", "r", "go", "qa", "ux", "sql"];
    [JUNIOR, AD("AI, ML, BI, R, Go, QA, UX and SQL"), AD("JS, TS, UI, HR, PR, IT, QC"), "We need a candidate in the UK or EU. IT experience and HR skills required. Work in an MS lab with PH meters."].forEach(jd =>
      terms(jd).forEach(t => assert(t.length > 2 || ok.includes(t.toLowerCase()), "short keyword " + t)));
    assert.strictEqual(skills(AD("AI, ML, BI, R, Go, QA, UX and SQL")).length, 8);
    assert(skills(AD("JS and Django")).includes("JavaScript"));
  },
  "everyday words are not mistaken for skills"() {
    const plain = skills("We need a candidate who will excel in this role, react quickly, go to client sites and express ideas. Take a rest. Bi-weekly meetings. Pipette 5 ML samples. Word of mouth matters. Experience required.");
    assert.deepStrictEqual(plain, []);
    assert.deepStrictEqual(skills("Excel in a growing team. Experience required in Excel and Word."), ["Excel", "Word"]);
    assert.deepStrictEqual(skills(AD("python, react, go and excel")), ["python", "react", "go", "excel"]);
    assert.deepStrictEqual(skills("Knowledge of excel and word required."), ["excel", "word"]);
    assert.deepStrictEqual(skills("REQUIREMENTS FOR ALL APPLICANTS IN LAHORE\nExperience with Python"), ["Python"]);
  },
  "general words cannot decide the match"() {
    const ad = "We are looking for a data analyst. Requirements: SQL, Tableau, Python, Excel, statistics. You will talk to business stakeholders and marketing, with good communication and teamwork.";
    const kinds = Object.fromEntries(keywords(ad).map(k => [k.term, k.kind]));
    ["business", "stakeholders", "marketing", "communication", "teamwork"].forEach(w => assert.strictEqual(kinds[w], "general", w));
    const soft = check(cv(["Presented 5 business reports to marketing stakeholders", "Improved teamwork and communication for 12 people"]), ad);
    assert(soft.jobPoints <= 5, "general words alone gave " + soft.jobPoints);
    const hard = check(cv(["Queried 5 databases with SQL and Python", "Built 4 Tableau and Excel reports using statistics"]), ad);
    assert(hard.jobPoints >= 20, "every skill but no general word gave " + hard.jobPoints);
    const only = check(cv(["Built 3 reports"]), "Good communication and teamwork skills required. Business experience.");
    assert.strictEqual(only.jobPoints, 0); assert.strictEqual(only.matched, false);
  },
  "repeating a keyword 15 times scores no higher than 3 times"() {
    const work = ["Built 3 Python tools for the library", "Tested 40 records with Python", "Wrote 6 short guides for new staff", "Reduced waiting time by 20 percent"];
    [["Django"], ["SQL"]].forEach(([other]) => {
      const three = cv(work, "Python, " + other), many = cv(work, Array(13).fill("Python").join(", ") + ", " + other);
      assert.strictEqual(many.match(/Python/g).length, 15);
      ["", AD("Python and Django")].forEach(jd => assert(check(many, jd).score <= check(three, jd).score, check(many, jd).score + " > " + check(three, jd).score));
    });
    const six = check(cv(work, "Python, Python tools, Django, Python scripts, Python tests"), "");
    assert(six.tips.some(t => t.title === "Keyword repeated too often" || t.title === "Remove repeated words"));
    assert(!check(cv(work, "Python"), "").tips.some(t => t.title === "Keyword repeated too often"));
  },
  "one of the choices in an \"or\" list is enough"() {
    assert.deepStrictEqual(skills(AD("ACCA, CA or ICMA; SAP or Oracle")), ["ACCA / CA / ICMA", "SAP / Oracle"]);
    const ad = AD("ACCA, CA or ICMA; SAP or Oracle; IFRS"), text = cv(["Prepared 12 IFRS reports in SAP as an ACCA member"]);
    assert.deepStrictEqual(check(text, ad).missing, []); assert.strictEqual(check(text, ad).jobPoints, 25);
    assert.deepStrictEqual(check(cv(["Prepared 12 IFRS reports"]), ad).missing.length, 2);
    assert.deepStrictEqual(skills(AD("Python, Django or Flask")), ["Python", "Django / Flask"]);                 // Python is not one of the choices
    assert.deepStrictEqual(skills(AD("AWS, Azure, or Google Cloud")), ["AWS / Azure / Google Cloud"]);
    assert.deepStrictEqual(skills(AD("Python or R") + " Strong Python needed."), ["Python"]);
    assert(skills(AD("Excel and/or Tableau")).includes("Excel / Tableau"));
    assert.deepStrictEqual(skills(AD("Python, SQL and Excel")), ["Python", "SQL", "Excel"]);
    assert(!skills("Office in San Jose, CA. Experience required.").includes("Chartered accountant"));
  },
  "teaching and accounting adverts give their real skills"() {
    const t = skills("Mathematics teacher. Plan and deliver engaging lessons, formative assessment, safeguarding, classroom management, GeoGebra, SEN support. B.Ed required, 3 years of teaching experience, following school policy.");
    ["formative assessment", "safeguarding", "classroom management", "GeoGebra", "SEN", "B.Ed", "teaching"].forEach(x => assert(t.includes(x), x + " not in " + t));
    assert(t.some(x => /lesson/i.test(x)), "lesson planning not in " + t);
    const a = skills("Senior Accountant. Journal entries, month-end closing, depreciation, variance analysis, internal controls, income tax, IFRS. ACCA qualified.");
    assert.deepStrictEqual(a, ["Journal entries", "month-end closing", "depreciation", "variance analysis", "internal controls", "income tax", "IFRS", "ACCA"]);
    assert(has(cv(["Planned and delivered 18 mathematics lessons each week"]), AD("lesson planning"), "lesson planning"));
    ["Wrote the lessons learned report for 3 projects", "Managed a world-class team of 5", "Prepared 3 posters for postgraduate classes"].forEach(w =>
      ["lesson planning", "classroom management"].forEach(k => assert(!has(cv([w]), AD(k), k), w + " counted as " + k)));
  },
  "padding words are never keywords"() {
    ["We need a qualified and dedicated candidate following educational and internal policies. Experience required. Following internal rules, educational standards, qualified staff.",
      "Mathematics teacher required. Following school policy. Educational, internal and qualified. Lesson planning, classroom management and safeguarding experience."].forEach(ad =>
      terms(ad).forEach(t => assert(!/^(following|educational|internal|qualified|dedicated|policies|policy|school|teacher)$/i.test(t), t)));
  },
  "present tense counts as an action word, a job title does not"() {
    const now = ["Manage 3 classes of 30 pupils every week", "Prepare 12 reports for parents each term", "Teach mathematics to 90 pupils", "Lead a team of 4 new teachers"];
    assert.strictEqual(check(cv(now), "").stats.verbs, 4);
    assert(!check(cv(now), "").tips.some(t => /action words/.test(t.title)));
    assert.strictEqual(check(cv(["Research assistant for 2 professors", "Test results of 40 pupils sent home", "Report of 12 school visits", "Duties: 3 classes of mathematics"]), "").stats.verbs, 0);
  },
  "PostgreSQL shows SQL, but SQL does not show PostgreSQL"() {
    assert(has(cv(["Queried a PostgreSQL database of 900 rows"]), AD("SQL"), "SQL"));
    assert(!has(cv(["Queried an SQL database of 900 rows"]), AD("PostgreSQL"), "PostgreSQL"));
    assert(!has(cv(["No experience with Docker so far"]), AD("Docker"), "Docker"));
  },
  "adverts outside computing still work"() {
    const ad = "Primary school teacher required. Duties: lesson planning, classroom management, curriculum development. Experience with phonics; phonics training given.";
    const s = skills(ad); ["lesson planning", "classroom management", "curriculum development"].forEach(x => assert(s.includes(x), x));
    assert(terms(ad).includes("phonics"));
    assert.deepStrictEqual(skills("Site engineer duties: site supervision. Must know AutoCAD, Primavera P6 and MS Project. Salary PKR 90,000."), ["site supervision", "AutoCAD", "Primavera P6", "MS Project"]);
    assert.deepStrictEqual(skills("PhD position. Skills: RNA-seq, qPCR, Western blots and R."), ["RNA-seq", "qPCR", "Western blots", "R"]);
  },
};
let bad = 0;
Object.keys(tests).forEach(name => { try { tests[name](); console.log("ok   " + name); } catch (e) { bad++; console.log("FAIL " + name + "\n     " + e.message.split("\n").slice(0, 14).join("\n     ")); } });
process.exit(bad ? 1 : 0);
