/* ATS check for the CV builder. Everything here runs in this browser: the CV, an uploaded file and the job description
   are read on the device and never sent anywhere. The score is our own estimate of how easily recruiting software can
   read a CV and how well it matches a job description; every company's system is different, and the page says so.

   There are two checks and they never share a CV, a score or a job description:
     - "builder": the CV being written on this page, taken from cv.js, job description kept under cs_cv_jd
     - "upload":  a file or pasted text, held in memory only, job description kept under cs_upload_jd
   Both use the same scoring rules, score() below, so the same CV and the same job give the same number in either.

   Loaded before cv.js, which announces each redraw with a "cv:draw" event carrying what the student has typed. */
(function () {
  "use strict";

  var root = document.querySelector("[data-cv]"), builderBox = document.querySelector("[data-ats=builder]"), uploadBox = document.querySelector("[data-ats=upload]");
  if (!root || !builderBox || !uploadBox) return;
  var MAX_FILE = 5 * 1024 * 1024;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function load(k) { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } }
  function keep(k, v) { try { if (v) localStorage.setItem(k, v); else localStorage.removeItem(k); } catch (e) { /* storage unavailable */ } }
  function lines(v) { return String(v || "").split("\n").map(function (s) { return s.trim(); }).filter(Boolean); }

  /* ------------------------------------------------------------ keywords */

  // Words a job advert is made of that say nothing about the applicant.
  var STOP = {};
  ("a an the and or but if of to in on at by for with from as is are was were be been being this that these those it its we our you your they their them he she i " +
   "will would can could should may might must shall have has had do does did not no yes all any each every more most other some such than then there here who whom which what when where why how " +
   "about above after again against also among between both during into over under up down out off per via within without etc e.g i.e " +
   "job role position vacancy opportunity candidate candidates applicant applicants apply application applications hire hiring join joining team teams company organisation organization " +
   "work working works worker employment employee employer looking seeking seek need needs needed require required requires requirement requirements prefer preferred desirable essential must-have " +
   "ability able skill skills experience experienced year years month months knowledge understanding strong good great excellent proven demonstrated relevant related " +
   "responsibility responsibilities responsible duties duty include includes including included description summary overview about benefits salary location remote hybrid office " +
   "new well also plus like help support provide providing ensure ensuring use using used make making based across one two three first day days week time full part level " +
   "please send cv resume cover letter date deadline closing equal opportunities ideal successful offer offers we're you'll you're our's someone people person " +
   "pleased invite invites invited department faculty school institute college center centre principal investigator assistant officer " +
   "support supports supported supporting closely based role about holding hold what you'll discipline attention detail details essential desirable findings present presenting " +
   "meeting meetings record records maintain maintaining perform performing prepare preparing project projects funded funding background backgrounds welcome generous flexible " +
   "annual leave pension pensions deliver delivering manage managing develop developing contribute contributing figure figures key area areas high level range wide variety " +
   "junior senior entry trainee fresher analyst engineer developer manager specialist consultant designer coordinator executive intern scientist " +
   "degree bachelor bachelors master masters phd university student students graduate graduates minimum least current currently highly closely strongly effectively").split(" ").forEach(function (w) { STOP[w] = true; });
  // Two or three word skills are only recognised as one keyword when they are on this list, or repeat in the advert.
  var PHRASES = ["machine learning", "deep learning", "data analysis", "data science", "project management", "customer service", "digital marketing", "social media",
    "software development", "web development", "quality assurance", "quality control", "public health", "business development", "financial analysis", "supply chain",
    "lesson planning", "classroom management", "academic writing", "report writing", "research methods", "literature review", "field work", "laboratory work",
    "problem solving", "time management", "critical thinking", "microsoft office", "power bi", "version control", "rest api", "cloud computing", "user research",
    "data visualization", "data cleaning", "medical degree", "clinical experience", "patient care", "construction management", "site supervision", "financial reporting", "data collection", "google ads", "pivot table", "ab testing", "stakeholder management", "computer vision", "graphic design", "content writing", "human resources", "risk management", "statistical analysis"];
  // Sentences about the employer's benefits or equality policy are not about the applicant.
  var BOILER = /equal opportunit|regardless of|welcome applications|pension|annual leave|days of leave|flexible working|employee benefits|we offer|diversity and inclusion/i;
  var KNOWN = ("python java javascript typescript sql r matlab excel word powerpoint tableau spss stata latex git github docker kubernetes linux aws azure react node django flask html css " +
    "autocad solidworks photoshop illustrator figma salesforce sap tensorflow pytorch pandas numpy gis arcgis accounting auditing marketing seo teaching research communication leadership teamwork "
    + "c++ c# node.js next.js vue angular express golang rust kotlin swift php nlp opencv icp-ms gc-ms hplc pcr qgis revit ansys labview simulink hadoop spark mongodb postgresql jira excel-vba vba ielts toefl stakeholder stakeholders statistics dashboard dashboards vlookup forecasting api javascript crm cad automation plc curriculum mbbs internship").split(" ");

  // Common ways of writing the same skill count as one.
  function canon(text) {
    return plain(String(text)).replace(/natural[\s-]+language[\s-]+processing/gi, "nlp").replace(/\bnode\s?js\b/gi, "node.js").replace(/visualisation/gi, "visualization").replace(/\ba\s*\/\s*b\b/gi, "ab").replace(/\bp\s*&\s*l\b/gi, "profit and loss")
      .replace(/machine-learning/gi, "machine learning").replace(/(\d\s*)?\bML\b/g, function (m, amount) { return amount ? m : "machine learning"; });   // "5 ML" is millilitres
  }
  // "Bank PLC" is a kind of company and "SEM 3" a semester: neither is the skill spelled the same way.
  var PLC_WORK = /ladder|scada|\bhmi\b|siemens|allen.?bradley|mitsubishi|omron|schneider|programm|automat|industrial|control/i;
  function plain(text) {
    return text.replace(/[\uFB00-\uFB04]/g, function (c) { return c.normalize("NFKC"); })
      .split("\n").map(function (l) {
        if (!PLC_WORK.test(l)) l = l.replace(/\b([A-Z][\w&'.]*[ \t]+)(?:PLC|Plc|plc)(?=\s*(?:$|[,.;:()|\u2013\u2014-]|(?:19|20)\d\d))/g, "$1company");
        return l.replace(/\bsem\b\.?(?=\s*[-:]?\s*(?:\d|[IVX]+\b))/gi, "semester")
          .replace(/\b(\d+(?:st|nd|rd|th)|first|second|third|fourth|fifth|sixth|seventh|eighth|final|last|this|each|per)([ \t-]+)sem\b/gi, "$1$2semester")
          .replace(/\b(?:Sem|sem)\b/g, "semester");
      }).join("\n");
  }
  // What a CV says it does not know must not count as knowing it.
  var DENIED = [
    /\b(?:no|without|lack(?:s|ing)?(?: of)?)\s+(?:\w+\s+){0,2}?(?:experience|knowledge|exposure|background|training|skills?)\s+(?:in|with|of|using|on)\b(?:(?!\b(?:but|however|though|although)\b)[^.;!?\n])*/gi,
    /\bnever\s+(?:\w+\s+)?(?:used|worked|learn(?:ed|t)|studied|done|handled|touched)\b(?:(?!\b(?:but|however|though|although)\b)[^.;!?\n])*/gi,
    /(?:\bnot|n['\u2019]t)\s+(?:yet\s+)?(?:(?:familiar|experienced|proficient|skilled|trained|comfortable)\s+(?:in|with|at|on|using)|used|learn(?:ed|t)|studied|worked\s+with)\b(?:(?!\b(?:but|however|though|although)\b)[^.;!?\n])*/gi,
    /\bno\s+(?:[\w+#.]+\s+){1,2}(?:experience|knowledge|skills?)\b/gi];
  function affirmed(text) { return DENIED.reduce(function (t, re) { return t.replace(re, " "); }, String(text || "")); }

  // A real advert uses at least a few of the words adverts are made of.
  var ADVERT = /^(experience|skills?|work|working|require|required|requirements?|team|jobs?|roles?|responsib\w*|apply|degree|ability|knowledge|candidates?|position|looking|hiring|duties|intern\w*|scholarship)$/;
  function isAdvert(jd) {
    var words = tokens(jd);
    if (/lorem\s+ipsum/i.test(jd)) return false;
    var hits = words.filter(function (w) { return ADVERT.test(w) || KNOWN.indexOf(w) >= 0; }).length;
    return hits >= Math.max(1, words.length / 40);
  }
  // The share of the CV's five-word runs that are word for word in the advert.
  function copied(cv, jd) {
    var a = tokens(cv), b = " " + tokens(jd).join(" ") + " ", n = 0, i;
    if (a.length < 30) return false;
    for (i = 0; i + 5 <= a.length; i++) if (b.indexOf(" " + a.slice(i, i + 5).join(" ") + " ") >= 0) n++;
    return n / (a.length - 4) >= 0.5;
  }
  // A line that is mostly skill names with no sentence around them.
  function keywordLine(line, keys) {
    var words = tokens(line.replace(BUL, ""));
    if (words.length < 4) return false;
    var joining = words.filter(function (w) { return /^(a|an|the|for|to|of|in|by|on|from|with)$/.test(w); }).length;
    var tools = words.filter(function (w) { return KNOWN.indexOf(w) >= 0 || PHRASES.some(function (p) { return p.split(" ").indexOf(w) >= 0; }); }).length;
    var asked = words.filter(function (w) { return keys[stem(w)]; }).length;
    // "Wrote unit tests and code reviews" is a sentence even when the advert uses the same words.
    return joining < 2 && (tools / words.length >= 0.65 || Math.max(tools, asked) / words.length >= (isAction(line) ? 0.8 : 0.65));
  }
  // Dates that cannot be right. kind: "job", "edu" or "" when the line could be either.
  var MONTH = "(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?,?\\s+)?";
  var RANGE = new RegExp(MONTH + "\\b((?:18|19|20)\\d\\d)\\s*(?:-|\u2013|\u2014|\\bto\\b)\\s*" + MONTH + "((?:18|19|20)\\d\\d)\\b", "i");
  var MONTHS = "janfebmaraprmayjunjulaugsepoctnovdec";
  function badDates(dated) {
    var now = new Date().getFullYear(), out = [];
    dated.forEach(function (x) {
      var years = (x.line.match(/\b(?:18|19|20)\d\d\b/g) || []).map(Number);
      if (!years.length) return;
      var r = x.line.match(RANGE), why = "";
      if (r && (+r[4] < +r[2] || (+r[4] === +r[2] && r[1] && r[3] && MONTHS.indexOf(r[3].toLowerCase()) < MONTHS.indexOf(r[1].toLowerCase())))) why = "ends before it starts";
      else if (years.some(function (y) { return y < 1950; })) why = "is too long ago";
      else if (years.some(function (y) { return y > now + 7; }) || (x.kind === "job" && Math.min.apply(null, years) > now)) why = "is in the future";
      if (why) out.push("\u201c" + x.line.trim().slice(0, 45) + "\u201d " + why);
    });
    return out;
  }
  // Fancy or spaced-out letters look normal to a person and are nonsense to software.
  var FANCY = /[\uFF21-\uFF3A\uFF41-\uFF5A]|\uD835[\uDC00-\uDFFF]|[A-Za-z][\u0400-\u04FF]|[\u0400-\u04FF][A-Za-z]|[A-Za-z]{2}[\u0391-\u03C9]|[\u0391-\u03C9][a-z]{2}|(?:\b[A-Za-z] ){4,}[A-Za-z]\b/;

  function tokens(text) {
    return (canon(text).toLowerCase().replace(/\u2019/g, "'").match(/[a-z][a-z0-9+#.'-]*[a-z0-9+#]|[a-z]/g) || []).map(function (w) { return w.replace(/\.$/, ""); });
  }
  // One form for "analyse / analyzing / analysed", so wording differences do not count as a missing keyword.
  function stem(w) {
    if (w.length < 4 || /[+#.]/.test(w)) return w;
    w = w.replace(/is(ation|ing|ed|es|e|er)$/, "iz$1").replace(/ys(ing|ed|es|e|er)$/, "yz$1");
    return w.replace(/ies$/, "y").replace(/(ss)es$/, "$1").replace(/([^s])s$/, "$1").replace(/(ing|ed)$/, "").replace(/(.)\1$/, "$1").replace(/e$/, "");
  }
  function stems(text) { return " " + tokens(text).map(stem).join(" ") + " "; }

  /* The skills an advert can ask for. One entry is one skill: its usual name, then other ways of writing it after "|". Any of them on the CV
     answers any of them in the advert. Matching ignores case, plurals, hyphens and slashes ("CI/CD" = "ci cd"), and the longest name wins, so
     "CI/CD" and "Power BI" are never cut into pieces. To teach the checker a new skill, add it here. */
  var SKILLS = [
    // programming languages
    "Python|Python 3|Python3; Java; JavaScript|JS|ES6|ECMAScript; TypeScript|TS; C++|CPP; C#|C Sharp|CSharp; C programming|C language|embedded C|C; Go|Golang; R|R programming|R language|RStudio|R Studio",
    "PHP; Ruby; Swift; Kotlin; Rust; Scala; Perl; Dart; Julia; MATLAB; Objective-C; Bash|Bash scripting|shell scripting|shell script; PowerShell; VBA|Excel VBA|Visual Basic; Solidity; Verilog; VHDL",
    "SQL|Structured Query Language; HTML|HTML5; CSS|CSS3; Sass|SCSS; XML; JSON; LaTeX",
    // web, mobile and testing tools
    "Django; Flask; FastAPI; React|React.js|ReactJS; React Native; Angular|AngularJS|Angular.js; Vue.js|Vue|VueJS; Next.js|NextJS|Next JS; Nuxt.js|NuxtJS|Nuxt; Node.js|NodeJS|Node JS|Node; Express.js|ExpressJS|Express",
    "Svelte; Three.js|ThreeJS; jQuery; Bootstrap; Tailwind CSS|Tailwind; Redux; Spring Boot; Spring|Spring Framework; Hibernate; Laravel; CodeIgniter; Symfony; Ruby on Rails|Rails; .NET|.NET Core|.NET Framework|dotnet; ASP.NET|ASP.NET Core|ASP.NET MVC",
    "Flutter; Android|Android development|Android Studio; iOS|iOS development; Xamarin; WordPress; Shopify; WooCommerce; Magento; GraphQL; gRPC; REST API|RESTful API|REST|RESTful|RESTful web services|REST web services; API|API development|API integration; Microservices|microservices architecture; Web scraping; Beautiful Soup|BeautifulSoup",
    "Selenium; Cypress; Playwright; Jest; JUnit; Pytest|py.test; Postman; Unity|Unity3D; Unreal Engine",
    // data, statistics and AI
    "NumPy; pandas; SciPy; scikit-learn|sklearn|scikit learn|sci-kit learn; TensorFlow; Keras; PyTorch; OpenCV; Matplotlib; Seaborn; Plotly; Jupyter|Jupyter Notebook; NLTK; spaCy; Hugging Face|HuggingFace; XGBoost; LangChain",
    "AI|Artificial Intelligence; ML|machine learning; Deep learning; Neural networks; NLP|natural language processing; Computer vision; Generative AI|GenAI|Gen AI; LLM|large language models; Prompt engineering; Reinforcement learning",
    "Data analysis|data analytics; Data science; Data engineering; Data mining; Data cleaning|data cleansing|data wrangling; Data visualization|data viz; Data modelling; Data collection; Data entry; Data warehouse|data warehousing; Data pipelines; ETL|extract transform load; Big data",
    "Statistics; Statistical analysis|statistical modelling; Regression|regression analysis|linear regression; Time series|time series analysis; Forecasting; A/B testing|AB testing|A/B test|split testing; Hypothesis testing; Predictive modelling|predictive analytics",
    "BI|business intelligence; Power BI|PowerBI; DAX; Power Query; Tableau; Looker Studio|Google Data Studio|Data Studio; Looker; QlikView; Qlik Sense|Qlik; Excel|Microsoft Excel|MS Excel; Pivot tables; VLOOKUP; Google Sheets; Dashboards|dashboarding",
    "SPSS; Stata; SAS; EViews; NVivo; Minitab; ArcGIS; QGIS; GIS|geographic information systems; Google Analytics|GA4|Google Analytics 4; Google Tag Manager|GTM; Google Search Console",
    "BigQuery; Snowflake; Redshift; Databricks; Airflow|Apache Airflow; dbt; Hadoop; Spark|Apache Spark|PySpark; Kafka|Apache Kafka; Hive|Apache Hive",
    // databases
    "PostgreSQL|Postgres; MySQL; SQLite; SQL Server|Microsoft SQL Server|MS SQL|MS SQL Server|MSSQL|T-SQL; PL/SQL; Oracle|Oracle Database; MongoDB|Mongo; Redis; Cassandra; DynamoDB; Firebase; Elasticsearch|Elastic Search; MariaDB; NoSQL; Database management|database design|database administration",
    // cloud, DevOps, networks and security
    "AWS|Amazon Web Services; Azure|Microsoft Azure; Google Cloud|Google Cloud Platform|GCP; Cloud computing; Docker; Kubernetes|K8s; Terraform; Ansible; Jenkins; DevOps; MLOps; Serverless",
    "CI/CD|continuous integration|continuous delivery|continuous deployment|continuous integration continuous delivery|continuous integration continuous deployment|continuous integration and continuous delivery|continuous integration and continuous deployment|continuous integration and delivery|continuous integration and deployment",
    "Git; GitHub; GitHub Actions; GitLab; GitLab CI; Bitbucket; Version control|source control; Linux; Unix; Windows Server; Active Directory; Nginx; Prometheus; Grafana; VMware",
    "Networking|computer networks|computer networking; TCP/IP; DNS; VPN; Firewalls; Cisco; CCNA; Cybersecurity|cyber security|information security; Penetration testing|pen testing|pentesting; SIEM; Cryptography",
    // ways of working
    "Agile|Agile methodology|Agile development; Scrum; Kanban; Waterfall; Jira; Confluence; Trello; Asana; Slack; Lean manufacturing; Six Sigma|Lean Six Sigma; SDLC|software development life cycle; OOP|object-oriented programming|object-oriented design; Data structures; Algorithms; Design patterns; System design",
    "Unit testing; Test automation|automated testing; Software testing; Manual testing; QA|quality assurance; Quality control|QC; UAT|user acceptance testing; Debugging; Code review; Software development|software engineering; Web development; Front-end|frontend|front-end development|frontend development; Back-end|backend|back-end development|backend development; Full-stack|fullstack|full-stack development",
    "Automation; Robotics; IoT|Internet of Things; Blockchain; Arduino; Raspberry Pi; Embedded systems; R&D|research and development",
    // design
    "UI/UX|UX/UI|UI/UX design|UX/UI design; UX|user experience|UX design; UI design|user interface design|user interface|UI; User research|UX research; Wireframing|wireframes; Prototyping; Figma; Adobe XD; Photoshop|Adobe Photoshop; Illustrator|Adobe Illustrator; InDesign|Adobe InDesign; Premiere Pro|Adobe Premiere|Adobe Premiere Pro; After Effects|Adobe After Effects; Canva; Graphic design; Video editing; Blender",
    // engineering and construction
    "CAD|computer-aided design; AutoCAD|Auto CAD; SolidWorks; CATIA; ANSYS; Revit; SketchUp; Civil 3D; ETABS; STAAD.Pro|STAAD; FEA|finite element analysis; CFD|computational fluid dynamics; PLC|PLC programming|programmable logic controllers; SCADA; HMI; LabVIEW; Simulink; PCB design|PCB; 3D printing; 3D modelling; BIM|building information modelling; HVAC; Primavera P6|Primavera; Microsoft Project|MS Project; Construction management; Site supervision; Quantity surveying; Bill of quantities|BOQ; Surveying; ISO 9001",
    "Welding; Machining|CNC; Electrical wiring; Preventive maintenance; Concrete testing; Cost estimation; Structural analysis; Site inspection; Tendering",
    // laboratory and health
    "HPLC; GC-MS; LC-MS; ICP-MS; PCR|polymerase chain reaction; qPCR; RNA-seq|RNA sequencing; DNA sequencing|next-generation sequencing; Gene editing; ELISA; Western blot; Cell culture; Microscopy; Spectroscopy; NMR; FTIR; XRD; SEM; Flow cytometry; DNA extraction; Gel electrophoresis; Bioinformatics; CRISPR; Laboratory work|lab work; GMP|good manufacturing practice; GLP|good laboratory practice",
    "Medical degree; MBBS; Clinical trials; Clinical research; Clinical experience; Patient care; Nursing; Pharmacology; Phlebotomy; First aid; CPR; ECG; Public health; Epidemiology; Infection control; Electronic health records|EHR|electronic medical records|EMR",
    "Medication administration|administering medication|administration of medication; Wound care; Vital signs; Cannulation|IV cannulation; BLS|basic life support; ACLS|advanced cardiac life support; ICU|intensive care|intensive care unit; Triage; Patient assessment; Patient safety; Patient education; Emergency care; Vaccination; Radiology; Ultrasound; Physiotherapy; Dispensing",
    // business, finance and marketing
    "SEO|search engine optimization; Digital marketing; Social media|social media marketing|social media management; Content writing|copywriting; Content marketing; Email marketing; Mailchimp; Google Ads|Google AdWords; Facebook Ads|Meta Ads; Market research; CRM|customer relationship management; Salesforce; HubSpot; Customer service|customer support",
    "Accounting; Auditing; Bookkeeping; Accounts payable; Accounts receivable; Bank reconciliation|account reconciliation; Journal entries|journal vouchers; General ledger; Month-end closing|month-end close|monthly closing|year-end closing|year-end close; Depreciation; Variance analysis; Cash flow|cash flow forecasting|cash flow management; Internal controls; Financial statements; Fixed assets|fixed asset register; Accruals; Invoicing; Credit control; Treasury; Consolidation; Cost accounting; Management accounting|management accounts; Financial analysis; Financial reporting; Financial modelling; Budgeting; Taxation; Income tax; Sales tax|GST|VAT; Withholding tax; Tax returns|tax filing; External audit|statutory audit; Internal audit; Payroll; Profit and loss|P&L; IFRS; GAAP; QuickBooks; Xero; Tally; Peachtree; NetSuite|Oracle NetSuite; ERP|enterprise resource planning; SAP; Risk management; Supply chain|supply chain management; Procurement; Inventory management; Logistics",
    // professional qualifications
    "ACCA; Chartered accountant|chartered accountancy|CA; ICMA; CMA; CIMA; CPA; CFA; ICAEW",
    "B.Ed|Bachelor of Education; M.Ed|Master of Education; PGCE; QTS; CELTA; TESOL; TEFL",
    "Talent acquisition; Onboarding; Performance management; Employee relations; Labour law; Lead generation; Account management; Cold calling; Merchandising; Point of sale|POS; Food safety|HACCP; Housekeeping; Front desk|front office; Catering; Warehouse management|warehousing; Fleet management; Customs clearance; Vendor management; Purchasing",
    "Legal research; Legal drafting|contract drafting; Litigation; Contract management; Due diligence; Compliance|regulatory compliance; Office administration|office management; Record keeping; Calendar management; Minute taking; Proposal writing; Needs assessment; Case management; Capacity building; Community mobilisation; Journalism; Proofreading; Photography; Public speaking",
    "Business development; Business analysis; Project management; Product management; Operations management; Change management; Event management; Stakeholder management; Human resources|HR; Recruitment; Microsoft Office|MS Office|Office 365|Microsoft 365; Microsoft Word|MS Word|Word; PowerPoint|Microsoft PowerPoint|MS PowerPoint",
    // education, research and languages
    "Teaching; Lesson planning|lesson plans|lesson preparation; Classroom management|classroom discipline; Google Classroom; Formative assessment; Summative assessment; Differentiated instruction|differentiated learning|differentiated teaching; Safeguarding|child protection; SEN|SEND|special educational needs|special needs; Inclusive education; IGCSE; O Level; A Level; GeoGebra; Moodle; Kahoot; Interactive whiteboard|smartboard; Behaviour management; Schemes of work; Parent communication|parent-teacher meetings; Exam preparation; Student engagement; Online teaching|e-learning; Extracurricular activities|co-curricular activities; Phonics; Montessori; STEM; Curriculum development|curriculum design; Curriculum; Academic writing; Report writing; Technical writing; Grant writing; Research methods|research methodology; Qualitative research|qualitative analysis; Quantitative research|quantitative analysis; Literature review; Fieldwork|field work; Survey design; Monitoring and evaluation|M&E; Translation; IELTS; TOEFL"];
  // Words nearly every advert uses. They are shown in a group of their own and can never decide the match.
  var GENERAL = ["communication|communication skills|written communication|verbal communication; teamwork|team work|team player|collaboration; leadership; problem solving; critical thinking; time management; stakeholders; business; marketing; sales; research; internship",
    "strategy; strategic; growth; customers; clients; operations; management; planning; reporting; reports; organisation skills|organisational skills; innovation; creativity; adaptability; multitasking; interpersonal skills; presentations|presentation skills; negotiation; flexibility; decision making; analytical skills|analytical; analysis; data; software; technology; technical; digital",
    "products; processes; services; solutions; quality; performance; industry; market; environment; tools; systems; platform; insights; decisions; commercial; professional; computer; programming; code; design; training; education; academic; science; engineering; development"];
  // The only names of one or two letters that may be listed. Any other short name is shown by its full name, or not at all.
  var SHORT_OK = /^(ai|ml|bi|r|go|qa|ux)$/i;
  // Names that are also everyday words or units: these need a capital letter, or another skill beside them in a list.
  var EVERYDAY = {}, LONE = { r: true, go: true, julia: true, c: true }, CAPITALS = { ml: true, bi: true, sem: true, rest: true };
  "excel word react flask node express spring spark swift rust ruby dart hive jest cypress unity blender slack rails ml bi sem rest ca".split(" ").forEach(function (w) { EVERYDAY[w] = true; });

  // Text cut into words that remember where they stood, so a keyword can be shown exactly as it was written.
  function scan(text) {
    text = plain(String(text)).replace(/\S+@\S+|(?:https?:\/\/|www\.)\S+|\b(?!asp\.|vb\.|ado\.)(?:[\w-]+\.)+(?:com|org|net|edu|gov|ac|pk|uk)\b\S*/gi, function (m) { return m.replace(/\S/g, " "); });
    var re = /\.net\b|[a-z0-9]+\.js\b|[a-z]+(?:\+\+|#)|[a-z0-9]+/gi, out = [], m;
    while ((m = re.exec(text))) out.push({ raw: m[0], w: m[0].toLowerCase(), at: m.index, end: m.index + m[0].length });
    out.text = text;
    return out;
  }
  function single(w) { return w.length > 3 ? w.replace(/([^su])s$/, "$1") : w; }
  var ONE = {}, MANY = {}, NAME = [], LONGEST = 2;                 // written form -> skill number
  SKILLS.concat(GENERAL).forEach(function (row, i) {
    row.split(";").forEach(function (entry) {
      var id = NAME.length;
      entry.split("|").forEach(function (name) {
        name = name.trim();
        if (!NAME[id]) NAME[id] = { name: name, general: i >= SKILLS.length };
        var parts = scan(name).map(function (t) { return t.w; });
        if (parts.length === 1) { if (ONE[single(parts[0])] === undefined) ONE[single(parts[0])] = id; }
        else { MANY[parts.map(stem).join(" ")] = id; LONGEST = Math.max(LONGEST, parts.length); }
      });
    });
  });
  // Skills told as a sentence: "plan and deliver engaging lessons" is lesson planning. Verb first, then its object a few words later.
  var TOLD = [["Lesson planning", "plan|prepar|deliver", "lessons?(?! learn)"], ["Classroom management", "manag", "class(?:es|rooms?)"], ["Bank reconciliation", "reconcil", "bank"],
    ["Budgeting", "prepar|manag|develop", "budgets?"], ["Financial statements", "prepar", "financial (?:statements|accounts)"], ["Tax returns", "prepar|fil", "tax returns?"], ["Data analysis", "analy[sz]", "data"],
    ["Patient care", "car(?:e|ed|ing) for|treat", "patients?"], ["Payroll", "process|prepar", "salaries"]].map(function (x) {
    return { name: x[0], re: new RegExp("\\b(?:" + x[1] + ")(?:e|s|es|d|ed|ing|ned|ning)?\\b[^.,;:\\n]{1,32}?\\b" + x[2] + "\\b", "gi") };
  });
  function between(s, i) { return s.text.slice(i ? s[i - 1].end : 0, i < s.length ? s[i].at : s.text.length); }      // what stands before word i
  // Is word i in a list with a skill whose name cannot mean anything else?
  function beside(s, i) {
    return [-1, 1].some(function (step) {
      var j = i, listed = false;
      while (true) {
        listed = /[,;\/|\n\u2022&]/.test(between(s, step > 0 ? j + 1 : j));
        j += step;
        if (s[j] && /^(and|or)$/.test(s[j].w)) { listed = true; j += step; }
        if (!s[j] || !listed) return false;
        if (s[j].used) return s[j].used === "skill";
        var id = ONE[single(s[j].w)];
        if (id === undefined) return false;
        if (NAME[id].general) return false;
        if (!EVERYDAY[s[j].w] && !LONE[s[j].w]) return true;
      }
    });
  }
  var ROW = [];                                                     // skill number -> its line in the list: skills of one kind share a line
  SKILLS.forEach(function (row, i) { row.split(";").forEach(function () { ROW.push(i); }); });
  function isSkill(s, i) {
    var t = s[i], w = t.w, prev = i ? s[i - 1].w : "", next = s[i + 1] ? s[i + 1].w : "", big = /^[A-Z]/.test(t.raw);
    if (!EVERYDAY[w] && !LONE[w]) return true;
    if (w === "ml" && /^\d+$/.test(prev) || w === "bi" && /^-/.test(between(s, i + 1))) return false;                // 5 ml, bi-weekly
    if (beside(s, i)) return true;
    if (w === "ca") return t.raw === "CA" && /^(inter|qualified|finalist|foundation|articleship|icap|icai|icab)$/.test(next);                                         // not "San Jose, CA"
    if (w === "c") return false;
    var alone = (!i || /[\n,;:|\u2022\/(]\s*$/.test(between(s, i))) && (i === s.length - 1 || /^\s*[\n,;|)\/]/.test(between(s, i + 1)));
    if (LONE[w]) return big && (alone || /^(in|with|using|of|know|like|and|or)$/.test(prev) || /^(developer|engineer|language|programming|scripts?|scripting|packages?|shiny)$/.test(next));
    if (CAPITALS[w]) return t.raw === t.raw.toUpperCase();
    if (/^(excel|react|flask|node)$/.test(w) && /^(of|with|using|in|know|like|basic|advanced)$/.test(prev)) return true;
    if (!big) return alone;
    return !((!i || /[.!?\n\u2022]\s*$/.test(between(s, i))) && /^(in|at|as|to|the|a|an|your|our|yourself|quickly|positively|on|through|beyond|under|within|of)$/.test(next));      // "Excel in this role"
  }
  // Every skill named in the text, in order: { id, text }. Words that belong to one are marked as used.
  function skillsIn(s) {
    var out = [], i = 0, len, key, id, k;
    var stemsOf = s.map(function (t) { return stem(t.w); });
    while (i < s.length) {
      id = undefined;
      for (len = Math.min(LONGEST, s.length - i); len > 1 && id === undefined; len--) {
        for (k = 1; k < len; k++) if (!/^(?:\s*[\/&\u2010-\u2013-]?\s*|\.)$/.test(between(s, i + k))) break;
        if (k < len) continue;
        key = stemsOf.slice(i, i + len).join(" ");
        if (MANY.hasOwnProperty(key)) { id = MANY[key]; break; }
      }
      if (id === undefined) {
        len = 1;
        if (ONE.hasOwnProperty(single(s[i].w)) && isSkill(s, i)) id = ONE[single(s[i].w)];
      }
      if (id !== undefined) {
        out.push({ id: id, at: i, len: len, text: s.text.slice(s[i].at, s[i + len - 1].end).replace(/\s+/g, " ") });
        for (k = 0; k < len; k++) s[i + k].used = NAME[id].general ? "general" : "skill";
      }
      i += len;
    }
    TOLD.forEach(function (x) {
      s.text.replace(x.re, function (m, at) {
        var first = 0, len;
        while (s[first] && s[first].at < at) first++;
        for (len = 0; s[first + len] && s[first + len].end <= at + m.length; len++) s[first + len].used = s[first + len].used || "skill";
        var id = numberOf(x.name);
        if (!out.some(function (h) { return h.id === id && h.at >= first && h.at < first + len; })) out.push({ id: id, at: first, len: len, told: true, text: m.replace(/\s+/g, " ") });
        return m;
      });
    });
    return out;
  }
  function numberOf(name) { for (var i = 0; i < NAME.length; i++) if (NAME[i].name === name) return i; }

  // Naming the first also shows the second: PostgreSQL is SQL, but SQL is not PostgreSQL. Looked for in the CV only.
  var IMPLIES = {};
  [["SQL", "MySQL|PostgreSQL|SQLite|SQL Server|MariaDB|PL/SQL"], ["Dashboards", "Looker Studio"], ["Data visualization", "Looker Studio|Tableau"], ["Statistics", "statistical|Regression|probability"],
    ["Excel", "spreadsheet"], ["VLOOKUP", "xlookup|lookups"], ["stakeholders", "senior managers|senior management"],
    ["API", "REST API|web services"], ["Git", "GitHub|GitLab"], ["Version control", "Git|GitHub|GitLab"], ["React", "React Native"], ["Spring", "Spring Boot"], [".NET", "ASP.NET"], ["NoSQL", "MongoDB|DynamoDB|Cassandra"], ["Agile", "Scrum|Kanban"],
    ["UX", "UI/UX"], ["UI design", "UI/UX"], ["AI", "Generative AI"], ["Linux", "Ubuntu"],
    ["Financial reporting", "Profit and loss|Financial statements"], ["ERP", "SAP|NetSuite|Microsoft Dynamics"], ["Oracle", "NetSuite"], ["Taxation", "Income tax|Sales tax|Withholding tax|Tax returns"], ["Auditing", "External audit|Internal audit"], ["Behaviour management", "Classroom management"], ["Teaching", "taught"], ["CRM", "Salesforce|HubSpot"], ["SEM", "Google Ads|search engine marketing"], ["Google Ads", "SEM"],
    ["CAD", "AutoCAD|SolidWorks|CATIA"], ["Construction management", "Site supervision"], ["Site supervision", "Construction management"], ["Automation", "PLC"],
    // medicine and health, including the words used in Pakistan
    ["Medical degree", "MBBS"], ["MBBS", "Medical degree"], ["internship", "house job|house officer"], ["Clinical experience", "Patient care|house job"],
    ["Curriculum", "Lesson planning|Curriculum development"], ["Statistical analysis", "SPSS|Stata"], ["Data collection", "Fieldwork"]].forEach(function (x) { IMPLIES[x[0]] = x[1].split("|"); });

  // What a text names: every skill with the ways it is written, and all its words for anything not on the list.
  function look(text) {
    var ids = {};
    skillsIn(scan(text)).forEach(function (h) { (ids[h.id] = ids[h.id] || []).push(h.text); });
    return { ids: ids, words: stems(text) };
  }
  function byName(cv, name) {
    var id = numberOf(name);
    if (id !== undefined) return cv.ids[id] ? cv.ids[id][0] : "";
    return cv.words.indexOf(stems(name)) >= 0 ? name : "";
  }
  // How the CV names this keyword: "" not at all, null in the advert's own words, otherwise the other words it uses.
  function named(cv, k) {
    if (k.any) {                                                    // "SAP or Oracle": one of them is enough
      var each = k.any.map(function (x) { return named(cv, x); });
      return each.indexOf(null) >= 0 ? null : each.filter(Boolean)[0] || "";
    }
    var ways = k.id === undefined ? null : cv.ids[k.id];
    if (ways) return ways.some(function (w) { return stems(w).trim() === k.key || w.toLowerCase() === k.term.toLowerCase(); }) ? null : ways[0];
    if (!k.exact && cv.words.indexOf(" " + k.key + " ") >= 0) return null;
    var other = k.id === undefined ? [] : IMPLIES[NAME[k.id].name] || [], i, as;
    for (i = 0; i < other.length; i++) if ((as = byName(cv, other[i]))) return as;
    return "";
  }

  // Capital letters that are not a skill: money, countries, degrees, companies and the like.
  var NOT_SKILL = /^(usa|uae|eur|usd|gbp|pkr|inr|aed|sar|ngo|ingo|ceo|cto|cfo|coo|gpa|cgpa|msc|bsc|bba|phd|llc|llp|ltd|inc|faq|pdf|docx|asap|tba|tbd|dob|cnic|url|eoe|pto|gmt|pst|est|cet|utc|covid.*|jd|id|am|pm|vip|n\/a)$/;
  // Words adverts are padded with. Unlike a skill, nobody can "have" them.
  var FILLER = {};
  ("following follow follows followed educational internal external qualified qualification qualifications suitable passionate dedicated enthusiastic motivated dynamic reliable responsible committed organised organized " +
   "teacher accountant nurse lecturer professor tutor doctor officer clerk supervisor director head staff member members colleague colleagues school schools college hospital firm client-facing organisation-wide " +
   "secondary primary female male encouraged registered valid licence license fluent english urdu age aged growing leading reputable established successful successfully effective efficient efficiently timely accurate accurately daily weekly monthly " +
   "regular regularly routine various several multiple assigned assist assisting oversee overseeing coordinate coordinating collaborate collaborating participate participating carry handle handling lead monitor monitoring conduct conducting assess assessing " +
   "implement implementing improve improving promote promoting engage engaging create creating build building write writing keep keeping take taking give given report policies policy procedures procedure standards standard guidelines rules needs aligned another " +
   "interested interest commitment willingness willing patience professionalism attitude personality pressure deadlines shift shifts environment culture mission vision package market-competitive competitive attractive email contact visit website office-based " +
   "field sector similar equivalent plus bonus advantage least minimum maximum age limit gender lahore karachi islamabad rawalpindi peshawar pakistan").split(" ").forEach(function (w) { FILLER[w] = true; });
  // What may stand between two choices ("SAP or Oracle or another ERP"), and between items of the list before them ("ACCA, CA or ICMA").
  var CHOICE = /^\s*[,(]?\s*(?:and\s*\/\s*)?or\s+(?:(?:an?|the|another|any|other|similar|equivalent|even|in|with|using)\s+)*$/i, COMMA = /^\s*,\s*$/;

  /* The advert's keywords, most telling first: { term: as the advert writes it, key, id, n: times named, kind, any }.
     kind "skill" is on the list above or an abbreviation, "word" is another term the advert repeats, "general" is a word most adverts use.
     any: the advert offers a choice, such as "SAP or Oracle"; these are its keywords and one of them is enough. */
  function keywords(jd) {
    var s = scan(String(jd).split(/(?<=[.!?])\s+|\n+/).filter(function (x) { return !BOILER.test(x); }).join("\n"));
    var found = {}, list = [], seen = [], i, j;
    function add(term, kind, id, at, len) {
      var shown = id !== undefined && term.replace(/[^a-z0-9+#]/gi, "").length < 3 && !SHORT_OK.test(term) && !/[+#&]/.test(term) ? NAME[id].name : term;
      if (/^[A-Z][a-z]+( [a-z]+)*$/.test(shown) && kind !== "skill") shown = shown.toLowerCase();
      var key = stems(shown).trim(), as = id === undefined ? key : "#" + id;
      if (found[as]) found[as].n++;
      else list.push(found[as] = { term: shown, key: key, id: id, n: 1, kind: kind, exact: id !== undefined && (EVERYDAY[term.toLowerCase()] || LONE[term.toLowerCase()] || /^\.net/i.test(term)) });
      if (kind === "skill") seen.push({ k: found[as], at: at, end: at + len, row: id === undefined ? -1 : ROW[id] });
    }
    skillsIn(s).forEach(function (h) { add(h.told && h.len > 3 ? NAME[h.id].name : h.text, NAME[h.id].general ? "general" : "skill", h.id, h.at, h.len); });
    // Abbreviations not on the list, such as RT-PCR, unless the whole line is in capitals.
    var shouting = {};
    s.text.replace(/[^\n]+/g, function (l, at) { if (l.replace(/[^A-Z]/g, "").length > 0.6 * l.replace(/[^A-Za-z]/g, "").length && l.split(/\s+/).length > 2) shouting[at] = at + l.length; return l; });
    function loud(t) { return Object.keys(shouting).some(function (a) { return t.at >= +a && t.end <= shouting[a]; }); }
    for (i = 0; i < s.length; i++) {
      if (s[i].used || !/^[A-Z][A-Z0-9]+$/.test(s[i].raw)) continue;
      for (j = i; s[j + 1] && !s[j + 1].used && between(s, j + 1) === "-" && /^[A-Z0-9]+$/.test(s[j + 1].raw); j++);
      var term = s.text.slice(s[i].at, s[j].end);
      if (term.length < 3 || STOP[term.toLowerCase()] || NOT_SKILL.test(term.toLowerCase()) || loud(s[i])) continue;
      add(term, "skill", undefined, i, j - i + 1);
      for (; i <= j; i++) s[i].used = true;
      i--;
    }

    // Choices. The two names around "or" always belong together; names before them only when they are the same kind of thing, so
    // "ACCA, CA or ICMA" is one choice of three, and "Python, Django or Flask" is Python and one of the other two.
    seen.sort(function (a, b) { return a.at - b.at; });
    var sets = [], inSet = [];
    function gap(a, b) { return s.text.slice(s[a.end - 1].end, s[b.at].at); }
    for (i = 1; i < seen.length; i++) {
      if (seen[i].at < seen[i - 1].end || !CHOICE.test(gap(seen[i - 1], seen[i]))) continue;
      for (j = i - 1; j > 0 && inSet.indexOf(j) < 0 && seen[j - 1].end <= seen[j].at && COMMA.test(gap(seen[j - 1], seen[j])) && seen[j - 1].row === seen[j].row; j--);
      var set = inSet.indexOf(i - 1) >= 0 ? sets[sets.length - 1] : [];
      if (!set.length) { sets.push(set); for (; j < i; j++) { set.push(j); inSet.push(j); } }
      set.push(i); inSet.push(i);
    }
    sets.forEach(function (set) {
      var any = set.map(function (x) { return seen[x].k; }).filter(function (k, x, all) { return all.indexOf(k) === x; });
      // A choice between skills one of which the advert also asks for by itself adds nothing.
      var alone = any.some(function (k) { return seen.some(function (o, x) { return o.k === k && inSet.indexOf(x) < 0; }); });
      list = list.filter(function (k) { return any.indexOf(k) < 0 || seen.some(function (o, x) { return o.k === k && inSet.indexOf(x) < 0; }); });
      if (alone || any.length < 2) { if (any.length === 1 && list.indexOf(any[0]) < 0) list.push(any[0]); return; }
      var names = any.map(function (k) { return k.term; });
      var both = { term: names.slice(0, -1).join(", ") + " or " + names[names.length - 1], key: any.map(function (k) { return k.key; }).join(" "), n: any[0].n, kind: "skill", any: any };
      if (!list.some(function (k) { return k.term === both.term; })) list.push(both);
    });

    function ordinary(t) { return t && !t.used && t.w.length > 2 && !STOP[t.w] && !FILLER[t.w] && !/^\d|ly$/.test(t.w) && !NOT_SKILL.test(t.w); }
    var pairs = {}, pair;
    for (i = 0; i + 1 < s.length; i++) if (ordinary(s[i]) && ordinary(s[i + 1]) && /^\s+$/.test(between(s, i + 1))) {
      pair = s[i].w + " " + s[i + 1].w;
      (pairs[pair] = pairs[pair] || []).push(i);
    }
    Object.keys(pairs).forEach(function (p) {
      if (pairs[p].length < 2) return;
      pairs[p].forEach(function (at) { add(p, "word"); s[at].used = s[at + 1].used = true; });
    });
    s.forEach(function (t) { if (ordinary(t)) add(t.w, "word"); });

    var often = function (a, b) { return b.n - a.n; }, of = function (kind) { return list.filter(function (k) { return k.kind === kind; }).sort(often); };
    var skills = of("skill").slice(0, 30), words = of("word"), general = of("general");
    // A word that is on no list only counts when the advert repeats it, unless there is next to nothing else to go by. With enough real
    // skills it counts as little as a general word.
    if (skills.length >= 3) words = words.filter(function (k) { return k.n > 1; });
    if (skills.length >= 5) { general = general.concat(words).sort(often); words = []; }
    general = general.slice(0, 6);
    general.forEach(function (k) { k.kind = "general"; });
    return skills.concat(words.slice(0, Math.max(0, 18 - skills.length)), general);
  }

  /* ------------------------------------------------------------ scoring */

  var VERBS = ("achieved administered advised analysed analyzed arranged assessed assisted authored automated balanced built calculated chaired coached collaborated collected compiled completed conducted " +
    "configured contributed controlled converted coordinated created cut debugged delivered demonstrated deployed designed developed devised directed documented doubled drafted drove earned edited " +
    "eliminated enabled engineered established evaluated examined executed expanded facilitated finalised finalized formulated founded gathered generated guided handled headed identified implemented " +
    "improved increased initiated inspected installed instructed integrated interviewed introduced investigated launched led lectured maintained managed mapped marked measured mentored migrated modelled " +
    "modeled monitored negotiated operated optimised optimized organised organized oversaw performed piloted planned prepared presented processed produced programmed promoted proposed provided published " +
    "raised ran recorded recruited redesigned reduced refactored researched resolved reviewed revised saved scheduled secured served set shipped simplified solved sourced spearheaded standardised " +
    "standardized started streamlined strengthened supervised supported surveyed taught tested tracked trained translated tutored updated upgraded validated volunteered won wrote fixed made held taught began brought drew grew kept sold spoke chose sent transformed queried mined aggregated segmented cleaned interpreted visualised visualized benchmarked profiled computed classified detected architected containerised containerized packaged extended accelerated scaled boosted lowered shortened onboarded reported communicated prototyped experimented simulated calibrated tuned iterated").split(" ");
  function isAction(line) { var w = tokens(line.replace(BUL, ""))[0] || ""; return VERBS.indexOf(w) >= 0 || (w.length > 4 && /ed$/.test(w) && WEAK.indexOf(w) < 0); }
  // "Manage" is right for a job you still have. The same words are also nouns, so a job title or "Test results" does not count.
  var NOW = {};
  VERBS.forEach(function (v) { if (/ed$/.test(v)) [v.slice(0, -1), v.slice(0, -2), v.slice(0, -2).replace(/(.)\1$/, "$1"), v.replace(/ied$/, "y")].forEach(function (x) { NOW[x] = true; }); });
  "build lead teach write run make hold keep grow draw drive sell speak send oversee win serve set cut begin bring".split(" ").forEach(function (v) { NOW[v] = true; });
  function startsWell(line) {
    var w = line.replace(BUL, "").toLowerCase().match(/[a-z]+|\d+/g) || [];
    if (isAction(line)) return true;
    if (!NOW[w[0]] || w.length < 4) return false;
    return !(/^(test|report|design|plan|research|record|survey|review|support|schedule|process|project|program|programme|model|sample|control|balance|experiment|profile|lead|set|cut|run|start|map|track|market|edit|guide|coach|mentor|tutor)$/.test(w[0]) &&
      /^(of|for|in|at|on|with|is|was|are|and|to|results?|reports?|assistants?|interns?|officers?|managers?|analysts?|engineers?|developers?|teachers?|projects?|experience|skills?|work|plans?|teams?|lab|department|group|papers?|methods?|data)$/.test(w[1]));
  }
  var WEAK = ["worked", "helped", "tried", "participated", "involved", "used", "based", "related", "required"];
  var BUL = /^\s*[-\u2022\u25aa\u25cf\u2013*]\s*/;

  // The same few words over and over is stuffing, which a recruiter notices even when software does not.
  function stuffed(words) {
    if (words.length < 30) return false;
    var count = {}, unique = 0, top = 0;
    words.forEach(function (w) {
      if (!count[w]) { count[w] = 0; unique++; }
      count[w]++;
      if (!STOP[w] && w.length > 2 && count[w] > top) top = count[w];
    });
    return unique / words.length < 0.4 || (top >= 7 && top / words.length > 0.06);
  }

  // A skill written more than four times is counted as if it stood there three times: { names, extra: words to leave out }.
  function repeats(text) {
    var seen = {}, out = { names: [], extra: 0 };
    skillsIn(scan(text)).forEach(function (h) { if (!NAME[h.id].general && !h.told) (seen[h.id] = seen[h.id] || []).push(h.text); });
    Object.keys(seen).forEach(function (id) {
      if (seen[id].length < 5) return;
      out.names.push("\u201c" + seen[id][0] + "\u201d (" + seen[id].length + " times)");
      seen[id].slice(3).forEach(function (t) { out.extra += tokens(t).length; });
    });
    return out;
  }

  /* doc: {text, hasName, email, phone, link ("" | "ok" | "bad" for the last three), edu, exp, skills (0 missing, 1 found without a heading, 2 found),
     summary, detail: [lines], theme: null | {id, photo, sidebar}, twoPages}. The rows add up to 100 and the score is their sum. */
  function score(doc, jd) {
    var parts = [], tips = [], words = tokens(doc.text), copies = repeats(doc.text), n = words.length - copies.extra, repeated = stuffed(words);
    function part(name, got, max, note) { parts.push({ name: name, got: got, max: max, note: note || "" }); }
    function tip(lost, text, first, title, target, priority) {      // basics first, then by points lost
      tips.push({ rank: first || 100 - lost, text: text, title: title, target: target || "",
        priority: priority || ((first && first < 8) || lost >= 8 ? "high" : lost >= 3 ? "medium" : "low") });
    }

    var notJob = !!jd && !isAdvert(jd);
    var found = jd && !notJob ? keywords(jd) : [], have = [], missing = [], listed = [], reworded = [], fit = null;
    var keys = found.filter(function (k) { return k.kind !== "general"; }), general = found.filter(function (k) { return k.kind === "general"; });
    var keyWords = {};
    keys.forEach(function (k) { k.key.split(" ").forEach(function (w) { keyWords[w] = true; }); });
    var heavy = doc.detail.filter(function (l) { return keywordLine(l, keyWords); });
    var lists = heavy.concat(doc.listy || []);
    var proof = String(doc.proof || "").split("\n").filter(function (l) { return lists.indexOf(l.trim()) < 0; }).join("\n");
    if (keys.length) {
      var cv = look(affirmed(doc.text)), used = look(affirmed(proof)), all = 0, got = 0, half = 0;
      keys.forEach(function (k) {
        var as = named(cv, k), weight = k.kind === "skill" ? 1 : 0.5;
        all += weight;
        if (as === "") { missing.push(k.term); return; }
        got += weight;
        have.push(k.term);
        if (as) reworded.push(k.term + " (you wrote \u201c" + as + "\u201d)");
        if (named(used, k) === "") { listed.push(k.term); half += weight / 2; }
      });
      // General words weigh a quarter of a skill, and all of them together never more than a fifth of the match.
      general.forEach(function (k) { k.has = named(cv, k) !== ""; });
      var share = Math.min(0.2, general.length / 4 / (all + general.length / 4)), extra = share && general.filter(function (k) { return k.has; }).length / general.length * share;
      fit = got / all * (1 - share) + extra;
      var kw = Math.round(25 * ((got - half) / all * (1 - share) + extra));
      if (repeated) kw = Math.round(kw / 2);
      part("Job keywords", kw, 25);
      if (missing.length) tip(25 - kw, "Add the missing job keywords to your skills and experience, but only the ones that are true for you.", 0, "Cover the job\u2019s keywords", "skills");
      if (reworded.length) tip(0, "Counted from your own wording: " + reworded.join(", ") + ". Some systems only look for the advert\u2019s word, so write it as well where it is true.", 0, "Use the advert\u2019s words", "skills", "medium");
      if (listed.length) tip(Math.round(25 * half / all), "Only in your skills list: " + listed.join(", ") + ". A keyword counts in full when a job, project or course line shows you used it. Add one only if you really did.", 0, "Show your skills in use", "experience", "medium");
    } else if (notJob) {
      part("Job keywords", 0, 25, "not checked yet");
      tip(25, "This does not look like a job description, so no keywords were checked. Paste the advert\u2019s own duties and requirements.", 0, "Paste a real job description", "jd", "medium");
    } else if (jd) {
      part("Job keywords", 0, 25, "not checked yet");
      tip(25, "This text names no skills to check, only general words. Paste the advert\u2019s full requirements.", 0, "Paste the full job description", "jd", "medium");
    } else {
      part("Job keywords", 0, 25, "not checked yet");
      tip(25, "Paste a job description under \u201cMatch a job description\u201d to check the last 25 points.", 0, "Match a job description", "jd", "medium");
    }

    var SEC = [["edu", 9, "Education", "Add an Education section: degree, institution and years."],
      ["exp", 9, "Experience", "Add experience or projects. Coursework projects, volunteering and internships all count."],
      ["skills", 7, "Skills", "Add a Skills section with the tools and methods you can really use."]];
    var sec = 0;
    SEC.forEach(function (x, i) {
      var found = doc[x[0]];
      sec += found === 2 ? x[1] : found === 1 ? Math.round(x[1] * 2 / 3) : 0;
      if (!found) tip(x[1], x[3], 3 + i, "Add " + x[2].toLowerCase(), x[2].toLowerCase());
      else if (found === 1) tip(3, "Put " + (i === 2 ? "a" : "an") + " \u201c" + x[2] + "\u201d heading above that part, so software can find it.", 0, "Label your " + x[2].toLowerCase());
    });
    part("Main sections", sec, 25);

    var detail = doc.detail.filter(function (l) { return heavy.indexOf(l) < 0; }), lineCount = detail.length;
    var verbs = detail.filter(startsWell).length, plain = detail.filter(function (l) { return !startsWell(l); })[0];
    var numbers = detail.filter(function (l) { return /\d/.test(l); }).length;
    var v = lineCount ? Math.round(8 * Math.min(1, verbs / Math.max(4, Math.min(lineCount, 6)) / 0.7)) : 0;       // most lines, not every line
    var m = lineCount ? Math.round(8 * Math.min(1, numbers / Math.max(4, Math.min(lineCount, 6)) / 0.4)) : 0;
    var s = doc.summary ? 4 : 0;
    part("Writing", v + m + s, 20);
    var bare = (doc.bare || [])[0];
    if (!lineCount) tip(16, (bare ? "Under \u201c" + bare + "\u201d" : "Under each job or project") + ", write two or three short lines about what you did and achieved.", 0, bare ? "Describe \u201c" + bare + "\u201d" : "Describe what you did", "experience");
    else {
      if (plain && verbs / lineCount < 0.7) tip(8 - v, "Start your lines with action words such as Led, Built, Analysed or Organised (Lead or Manage for a job you still have). This one does not: \u201c" + (plain.length > 60 ? plain.slice(0, 60) + "\u2026" : plain) + "\u201d", 0, "Start lines with action words", "experience");
      if (numbers / lineCount < 0.4) tip(8 - m, "Show results with numbers where you honestly can: how many, how much, how often.", 0, "Add measurable results", "experience");
    }
    if (lineCount && lineCount < 4) tip(16 - v - m, "Add more lines about your work and projects: four or more short ones show what you can do.", 0, "Add a few more lines", "experience");
    if (lineCount && bare) tip(3, "\u201c" + bare + "\u201d has no description yet. Add a line or two about what you did.", 0, "Describe \u201c" + bare + "\u201d", "experience");

    // Details that applications abroad usually do not want, and two stock phrases. Advice only: no points change.
    // Stock phrases and habits recruiters discount. Adapted from github.com/NoahMustafa/claude-ats-cv-skill (MIT).
    var STOCK = ["passionate", "hardworking", "hard-working", "team player", "go-getter", "results-driven", "detail-oriented", "dynamic", "synergy", "leverage", "leveraged", "spearheaded",
      "thought leader", "proactive", "innovative", "guru", "ninja", "rockstar", "game-changer", "cutting-edge", "best-of-breed", "holistic", "self-starter", "motivated", "proven track record", "utilize", "utilized", "utilise", "utilised"];
    var lower = doc.text.toLowerCase();
    var used = STOCK.filter(function (w) { return new RegExp("(^|[^a-z])" + w + "($|[^a-z])").test(lower); });
    if (used.length) tip(0, "Replace or delete: \u201c" + used.slice(0, 5).join("\u201d, \u201c") + "\u201d. Recruiters discount these; show it with something you did instead.", 0, "Cut stock words", "summary", "medium");
    if (/responsible for/i.test(doc.text)) tip(0, "\u201cResponsible for\u201d describes a duty, not what you did. Start with the verb: \u201cTested\u201d, \u201cManaged\u201d, \u201cBuilt\u201d.", 0, "Replace \u201cresponsible for\u201d", "experience", "medium");
    var bodies = detail.map(function (l) { return l.replace(BUL, ""); });
    if (/(^|\n|[.!?]\s)[\s\u2022*-]*I([\u2019']m)?\s+[a-z]/.test(doc.text)) tip(0, "CV lines leave out \u201cI\u201d: write \u201cBuilt a website\u201d, not \u201cI built a website\u201d.", 0, "Remove \u201cI\u201d from your sentences", "summary", "low");
    var opens = {}, again = "";
    bodies.forEach(function (l) { var w = tokens(l)[0]; if (w && VERBS.indexOf(w) >= 0) { opens[w] = (opens[w] || 0) + 1; if (opens[w] === 3) again = w; } });
    if (again) tip(0, "Three or more lines start with \u201c" + again + "\u201d. Vary the opening verb.", 0, "Vary your action words", "experience", "low");

    var PERSONAL = [[/father['\u2019]?s?\s*name/i, "father\u2019s name"], [/date of birth|\bd\.o\.b\b|^\W*dob\b/im, "date of birth"], [/^\W*religion\b/im, "religion"],
      [/marital status/i, "marital status"], [/^\W*gender\b/im, "gender"], [/\bcnic\b/i, "ID card number"]];
    var private_ = PERSONAL.filter(function (p) { return p[0].test(doc.text); }).map(function (p) { return p[1]; });
    if (private_.length) tip(0, "Your CV lists " + private_.join(", ") + ". For scholarships abroad and online applications, leave these out unless the application asks for them.", 9, "Remove personal details", "", "medium");
    if (/career objective/i.test(doc.text)) tip(0, "\u201cCareer Objective\u201d reads as a stock phrase. Use a short profile that says what you study, what you can do and what you are applying for.", 0, "Replace the career objective", "summary", "low");
    if (/references?[\s\S]{0,30}?(furnished|on demand|(up)?on request)|(furnished|available) (up)?on (demand|request)/i.test(doc.text)) tip(0, "A \u201creferences on request\u201d line adds nothing: employers assume it. Remove it, or name your referees when the application asks.", 0, "Drop the references line", "refs", "low");

    if (!s) tip(4, "Add a short profile of two or three sentences at the top.", 0, "Add a professional summary", "summary");

    var c = (doc.hasName ? 3 : 0) + (doc.email === "ok" ? 6 : 0) + (doc.phone === "ok" ? 4 : 0) + (doc.link === "ok" ? 2 : 0);
    part("Contact details", c, 15);
    if (!doc.hasName) tip(3, "Put your full name at the top.", 1, "Add your name", "name");
    if (doc.email !== "ok") tip(6, doc.email === "bad" ? "This email address does not look right. Check it: it should look like name@example.com." : "Add your email address.", 2, doc.email === "bad" ? "Fix your email" : "Add your email", "email");
    if (doc.phone !== "ok") tip(4, doc.phone === "bad" ? "This phone number looks too short or has letters in it. Include the country code." : "Add your phone number with the country code.", 6, doc.phone === "bad" ? "Fix your phone number" : "Add your phone number", "phone");
    if (doc.link === "bad") tip(2, "Your profile link does not look like a web address. It still prints on your CV, so correct it or remove it.", 7, "Check your profile link", "link");
    else if (!doc.link) tip(2, "Add a profile link, such as LinkedIn, ORCID or GitHub.", 0, "Add a profile link", "link");

    if (doc.theme) {
      var t = doc.theme.id === "ats" ? 10 : (!doc.theme.photo && !doc.theme.sidebar) ? 8 : 4;
      part("ATS-friendly theme", t, 10);
      if (t < 8) tip(10 - t, "This theme has a photo or side column that some systems misread. For online applications choose the ATS Professional theme.", 0, "Use a safer theme", "theme");
      else if (t < 10) tip(10 - t, "This theme reads well. ATS Professional, with its standard headings and order, is the safest choice (10/10).", 0, "Consider the ATS theme", "theme");
    } else part("Text can be read", n >= 20 ? 10 : 0, 10);

    var len = n >= 200 && n <= 900 ? 5 : n >= 120 && n <= 1200 ? 3 : n >= 60 ? 1 : 0;
    part("Length", len, 5);
    if (n < 200 && doc.twoPages) tip(5 - len, "Your CV has only " + n + " words but already runs onto page 2 with this theme. Try a more compact theme, such as ATS Professional, before adding more.", 0, "Fit it on one page", "theme");
    else if (len < 5) tip(5 - len, n < 200 ? "Your CV is short (" + n + " words). Aim for at least 200." : "Your CV is long (" + n + " words). Keep the most relevant parts.", 0, n < 200 ? "Say a little more" : "Tighten your CV", "experience");

    if (repeated) {
      part("Repeated words", -10, 0);
      tip(20, "The same words are repeated many times. Write real sentences about what you did: stuffing keywords puts recruiters off.", 8, "Remove repeated words", "summary", "high");
    }
    else if (copies.names.length) tip(0, "Repeated too often: " + copies.names.slice(0, 4).join(", ") + ". Extra copies add nothing to the score, so use the space to say something new.", 0, "Keyword repeated too often", "skills", "low");
    if (lists.length >= 2 || heavy.length) tip(10, lists.length + " of your job or project lines " + (lists.length === 1 ? "is only a list" : "are only lists") + " of keywords. Say in a sentence what you did with them: a list counts like your skills list.", 8, "Write sentences, not keyword lists", "experience", "high");
    var wrong = badDates(doc.dated || []);
    if (wrong.length) {
      part("Impossible dates", -5, 0);
      tip(15, "Check these dates: " + wrong.slice(0, 3).join("; ") + ".", 5, "Fix your dates", "experience", "high");
    }
    if (doc.undated && doc.undated.length) {
      part("Missing places or dates", -3 * doc.undated.length, 0);
      tip(3 * doc.undated.length, "Add " + doc.undated.join(" and ") + ". Employers check where and when.", 0, "Say where and when", "education", "high");
    }
    if (FANCY.test(doc.text)) {
      part("Hard-to-read letters", -8, 0);
      tip(20, "Some words use fancy, look-alike or spaced-out letters. Software may not read them, so those skills are not counted. Type them again as normal text.", 4, "Use normal letters", "summary", "high");
    }
    var total = 0, shortCap = 0, jobPoints = keys.length ? parts[0].got : 0;
    parts.forEach(function (p) { total += p.got; });
    var cap = Math.round((40 + n / 150 * 39) * 0.75);                  // a few lines are never a "strong" CV
    if (n < 150) {
      var over = Math.max(0, total - jobPoints - cap);
      if (over) part("Short CV limit", -over, 0);
      shortCap = cap;
      total -= over;
    }
    var cvPoints = Math.max(0, total - jobPoints), fullTotal = Math.max(0, total);
    var ORDER = { high: 0, medium: 1, low: 2 };
    if (keys.length && fit < 0.4 && total > 55) {      // the number agrees with the "Low fit" label
      part("Low keyword match limit", 55 - total, 0);
      total = 55;
    }
    if (keys.length && copied(doc.text, jd)) {
      tip(40, "Most of this text is the job advert itself. Recruiters notice at once. Write what you have done, in your own words.", 0.5, "Do not copy the advert", "experience", "high");
      if (total > 35) { part("Copied advert limit", 35 - total, 0); total = 35; }
    }
    tips.sort(function (x, y) { return ORDER[x.priority] - ORDER[y.priority] || x.rank - y.rank; });
    return { score: Math.max(0, total), fit: fit, general: keys.length ? general : [], shortCap: shortCap, jobPoints: jobPoints, cvPoints: cvPoints, limited: total < fullTotal, matched: keys.length > 0, notJob: notJob, parts: parts, tips: tips, have: have, missing: missing,
      stats: { words: words.length, lines: lineCount, verbs: verbs, numbers: numbers,
        counted: detail.map(function (l) { var t = l.replace(BUL, ""); return t.length > 50 ? t.slice(0, 50) + "\u2026" : t; }) } };
  }

  function emailState(v) { return !v ? "" : /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(v) ? "ok" : "bad"; }
  function phoneState(v) { return !v ? "" : /^[\d\s()+.-]+$/.test(v) && v.replace(/\D/g, "").length >= 7 ? "ok" : "bad"; }
  function linkState(v) { return !v ? "" : /^(https?:\/\/)?([\w-]+\.)+[a-z]{2,}(\/\S*)?$/i.test(v) ? "ok" : "bad"; }

  function realName(v) { return /[A-Za-z\u00C0-\u024F\u0600-\u06FF]{2,}/.test(v || "") && !/[<>{}=]/.test(v); }
  function fromForm(d, theme) {
    var entries = [].concat(d.experience || [], d.projects || []), detail = [];
    entries.forEach(function (e) { detail = detail.concat(lines(e.d)); });
    var text = ["name", "title", "summary", "skills", "certs", "langs", "pubs", "awards", "refs"].map(function (k) { return d[k] || ""; });
    [].concat(d.education || [], entries).forEach(function (e) { text.push(e.a || "", e.b || "", e.c || "", e.d || ""); });
    var proof = ["name", "title", "summary", "certs", "langs", "pubs", "awards"].map(function (k) { return d[k] || ""; });
    [].concat(d.education || [], entries).forEach(function (e) { proof.push(e.a || "", e.b || "", e.c || "", e.d || ""); });
    var listy = [], dated = [], undated = [];
    entries.forEach(function (e) { lines(e.d).forEach(function (l) { if (isTools(l)) listy.push(l); }); });
    (d.education || []).forEach(function (e) { dated.push({ line: e.c || "", kind: "edu" }); });
    (d.experience || []).forEach(function (e) { dated.push({ line: e.c || "", kind: "job" }); });
    (d.projects || []).forEach(function (e) { dated.push({ line: e.c || "", kind: "" }); });
    if ((d.education || []).some(function (e) { return !e.b || !e.c; })) undated.push("the institution and years to your education");
    if ((d.experience || []).some(function (e) { return !e.b || !e.c; })) undated.push("the organisation and dates to your jobs");
    return { listy: listy, dated: dated, undated: undated, text: text.join("\n"), proof: proof.join("\n"), hasName: realName(d.name), email: emailState(d.email), phone: phoneState(d.phone), link: linkState(d.link),
      edu: (d.education || []).length ? 2 : 0, exp: entries.length ? 2 : 0, skills: d.skills ? 2 : 0, summary: (d.summary || "").length >= 40, detail: detail, theme: theme,
      bare: entries.filter(function (e) { return !lines(e.d).length && (e.a || e.b); }).map(function (e) { return e.a || e.b; }) };
  }

  // A heading is a short line of its own that names a section.
  function hasHeading(all, re) { return all.some(function (l) { return l.length < 45 && re.test(l); }); }
  var DEGREE = /\b(BS|BSc|BA|MS|MSc|MPhil|PhD|FSc|FA|ICS|BBA|MBA|MBBS)\b/, DEGREE_WORD = /\b(matric\w*|intermediate|bachelor\w*|master['\u2019]?s|diploma|[ao][- ]levels?|pre-engineering|pre-medical)\b/i;
  var YEAR = /\b(19|20)\d\d\b/, ROLE = /\b(intern(ship)?|assistant|developer|engineer|teacher|tutor|volunteer|officer|analyst|manager|researcher)\b/i;
  var SECTION = /^(career |professional )?(objective|profile|summary|about( me)?|education|academics?( qualifications?| record)?|qualifications?|(work |professional |research )?experience|employment( history)?|work history|internships?( experience)?|(academic |final year |personal )?projects?|(technical |key |computer )?skills|certifications?|certificates|courses|awards?( and scholarships)?|achievements|languages?|hobbies|interests|personal (details|information|profile)|references?|referees|(co-?curricular |extra-?curricular )?activities|publications|(technical |core )?(proficiencies|competencies)|trainings?( and workshops)?|workshops|volunteer(ing)?( work)?|strengths|declaration|contact( (details|information))?)\s*:?$/i;
  var WORKSEC = /experience|employment|work history|internship|project/i;
  // "Python, OpenCV, Flask, MySQL" is a list of tools, not a sentence about what was done.
  function isTools(l) {
    if (YEAR.test(l) || ROLE.test(l)) return false;                    // "Teaching Assistant, Example University, 2023" names a job
    if (isAction(l.replace(BUL, ""))) return false;                  // "Cleaned, tested and documented code" is work
    var items = l.replace(BUL, "").replace(/^[^:]{0,30}:/, "").split(/[,|\/\u00b7\u2022]|\s+(?:and|&)\s+/).map(function (s) { return s.trim(); }).filter(Boolean);
    return items.length >= 3 && items.every(function (s) { return s.split(/\s+/).length <= 2; });
  }
  // A job or project's name line: it carries the years, or every longer word starts with a capital.
  function isTitle(l) {
    var words = l.split(/\s+/);
    if (/\b(19|20)\d\d\b/.test(l) && words.length <= 10) return true;
    var long = words.filter(function (w) { return w.length > 3; });
    return long.length > 0 && long.every(function (w) { return /^[A-Z0-9("]/.test(w); });
  }
  var DATES = /\b(jan|feb|mar|apr|may|june?|july?|aug|sep|sept|oct|nov|dec|january|february|march|april|august|september|october|november|december|present|current|to|till|date|ongoing)\b/gi;
  var REFLINE = /furnished|(up)?on (demand|request)/i;
  function described(all) {
    var out = [], bare = [], listy = [], section = "", open = "", last = -2;
    function close() { if (open) bare.push(open.length > 50 ? open.slice(0, 50) + "\u2026" : open); open = ""; }
    all.forEach(function (l, i) {
      if (l.length < 45 && SECTION.test(l.replace(BUL, ""))) { close(); section = l; return; }
      if (section && !WORKSEC.test(section)) return;                  // skills, education and personal details are not descriptions
      var body = l.replace(BUL, ""), words = body.split(/\s+/).length;
      if (isTools(l)) { if (BUL.test(l) || section) listy.push(l); return; }
      if (REFLINE.test(body)) return;
      if (!BUL.test(l) && /^[a-z]/.test(body) && last === i - 1) { last = i; return; }      // a wrapped line carries on the one above
      if (words >= 3 && (BUL.test(l) || (section && !isTitle(body)) || isAction(body))) { out.push(l); last = i; open = ""; return; }
      // Two job titles in a row: the first one has nothing under it.
      if (open && !BUL.test(l) && ROLE.test(open) && ROLE.test(body) && isTitle(body)) { close(); open = body; return; }
      // a name line with nothing described after it, before the section ends
      if (section && !open && !BUL.test(l) && isTitle(body) && /[a-z]{3}/i.test(body.replace(DATES, "")) && !/@|https?:|www\.|\.com/i.test(body)) open = body;
    });
    close();
    return { detail: out, bare: bare, listy: listy };
  }
  function outsideSkills(all) {
    var inside = false;
    return all.filter(function (l) {
      if (l.length < 45 && SECTION.test(l.replace(BUL, ""))) inside = /skills|competenc|proficienc/i.test(l);
      return !inside && !/^\W*(technical |key )?skills\s*[:\-\u2013]/i.test(l);
    }).join("\n");
  }
  function fromText(text) {
    var all = lines(text);
    var found = described(all), detail = found.detail;
    var mail = (text.match(/[^\s@|,]+@[^\s@|,]+\.[a-z]{2,}/i) || [])[0];
    var edu = hasHeading(all, /education|academic|qualification/i) ? 2 : all.some(function (l) { return DEGREE.test(l) || DEGREE_WORD.test(l) || /college|university|school/i.test(l) && YEAR.test(l); }) ? 1 : 0;
    var exp = hasHeading(all, /experience|employment|projects?|work history|internship/i) ? 2 : all.some(function (l) { return ROLE.test(l) && (YEAR.test(l) || VERBS.indexOf(tokens(l)[0] || "") >= 0); }) || detail.length > 1 ? 1 : 0;
    var skills = hasHeading(all, /skills|competenc/i) ? 2 : all.some(function (l) { return l.split(",").length >= 3 && tokens(l).filter(function (w) { return KNOWN.indexOf(w) >= 0; }).length >= 2; }) ? 1 : 0;
    var section = "", dated = [];
    all.forEach(function (l) {
      if (l.length < 45 && SECTION.test(l.replace(BUL, ""))) { section = l; return; }
      var study = /education|academic|qualification/i.test(section) || DEGREE.test(l) || DEGREE_WORD.test(l);
      var work = !study && (WORKSEC.test(section) && !/project/i.test(section) || ROLE.test(l));
      if (study || work || RANGE.test(l)) dated.push({ line: l, kind: study ? "edu" : work && !/expected/i.test(l) ? "job" : "" });
    });
    var phone = /(\+?\d[\d ()-]{7,}\d)/.test(text.replace(/\b(19|20)\d\d\s*[-\u2013]\s*(19|20)\d\d\b/g, "")) ? "ok"
      : /(^|\n|\|)\s*(phone|mobile|cell|tel|whatsapp)(\s*(no\.?|number))?\s*[:\-]\s*\S/i.test(text) ? "bad" : "";
    var undated = (edu || exp) && !YEAR.test(text) ? ["years to your education", "dates to your jobs"] : [];
    return { listy: found.listy, dated: dated, undated: undated, text: text, proof: outsideSkills(all), hasName: all.length > 0 && realName(all[0]),
      email: mail ? "ok" : /\S@|@\S|\be-?mail\s*:\s*\S/i.test(text) ? "bad" : "",
      phone: phone,
      link: /(linkedin\.com|github\.com|orcid\.org|https?:\/\/)/i.test(text) ? "ok" : "",
      edu: edu, exp: exp, skills: skills, summary: hasHeading(all, /profile|summary|objective|about me/i), detail: detail, bare: found.bare, theme: null };
  }

  /* ------------------------------------------------------------ reading an uploaded file, on this device */

  // A .docx is a zip; the words are in word/document.xml (contact lines are sometimes in a header).
  function unzip(buf) {
    var view = new DataView(buf), bytes = new Uint8Array(buf), end = -1, i;
    for (i = bytes.length - 22; i >= 0 && i > bytes.length - 70000; i--) if (view.getUint32(i, true) === 0x06054b50) { end = i; break; }
    if (end < 0) throw new Error("not a zip");
    var count = view.getUint16(end + 10, true), at = view.getUint32(end + 16, true), files = {};
    for (i = 0; i < count; i++) {
      var method = view.getUint16(at + 10, true), size = view.getUint32(at + 20, true), nameLen = view.getUint16(at + 28, true);
      var extra = view.getUint16(at + 30, true), comment = view.getUint16(at + 32, true), local = view.getUint32(at + 42, true);
      var name = new TextDecoder().decode(bytes.subarray(at + 46, at + 46 + nameLen));
      var start = local + 30 + view.getUint16(local + 26, true) + view.getUint16(local + 28, true);
      files[name] = { method: method, data: bytes.subarray(start, start + size) };
      at += 46 + nameLen + extra + comment;
    }
    return files;
  }
  function inflate(f) {
    if (f.method === 0) return Promise.resolve(new TextDecoder().decode(f.data));
    return new Response(new Blob([f.data]).stream().pipeThrough(new DecompressionStream("deflate-raw"))).text();
  }
  function docxText(buf) {
    var files = unzip(buf);
    var names = Object.keys(files).filter(function (n) { return /^word\/(header\d*|document|footer\d*)\.xml$/.test(n); })
      .sort(function (a, b) { return (/header/.test(b) - /header/.test(a)) || (/footer/.test(a) - /footer/.test(b)); });
    if (!files["word/document.xml"]) return Promise.reject(new Error("not a Word file"));
    return Promise.all(names.map(function (n) { return inflate(files[n]); })).then(function (xmls) {
      var W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main", out = [];
      xmls.forEach(function (xml) {
        var doc = new DOMParser().parseFromString(xml, "application/xml");
        Array.prototype.forEach.call(doc.getElementsByTagNameNS(W, "p"), function (p) {
          var line = "";
          Array.prototype.forEach.call(p.getElementsByTagNameNS(W, "*"), function (node) {
            if (node.localName === "t") line += node.textContent;
            else if (node.localName === "tab" || node.localName === "br") line += " ";
          });
          if (p.getElementsByTagNameNS(W, "numPr").length) line = "\u2022 " + line;
          out.push(line);
        });
      });
      return out.join("\n");
    });
  }
  function pdfText(buf) {
    return import(uploadBox.getAttribute("data-pdfjs")).then(function (pdfjs) {
      pdfjs.GlobalWorkerOptions.workerSrc = uploadBox.getAttribute("data-pdfjs-worker");
      return pdfjs.getDocument({ data: new Uint8Array(buf), isEvalSupported: false }).promise;
    }).then(function (pdf) {
      var pages = [], i;
      for (i = 1; i <= Math.min(pdf.numPages, 8); i++) pages.push(pdf.getPage(i).then(function (page) {
        return page.getTextContent().then(function (c) {
          var out = "", y = null;
          c.items.forEach(function (it) {
            if (y !== null && Math.abs(it.transform[5] - y) > 3) out += "\n";
            else if (out && !/\s$/.test(out) && !/^\s/.test(it.str)) out += " ";
            out += it.str; y = it.transform[5];
          });
          return out;
        });
      }));
      return Promise.all(pages).then(function (t) { return t.join("\n"); });
    });
  }

  // Where the colour and wording change, out of 100.
  function band(n) {
    return n >= 80 ? ["high", "Strong", "Your CV matches this job well"] : n >= 60 ? ["good", "Good", "Your CV is in good shape"]
      : n >= 40 ? ["mid", "Fair", "Your CV is fair, with room to improve"] : ["low", "Needs improvement", "Your CV needs improvement"];
  }
  function verdict(r) {
    return r.fit !== null && r.fit < 0.4 ? ["low", "Low keyword match", "Your CV uses few of this job\u2019s words"] : band(r.score);
  }
  function go(target, kind) { document.dispatchEvent(new CustomEvent("cv:goto", { detail: { target: target, kind: kind || "builder" } })); }
  var PRIORITY = { high: "High priority", medium: "Medium", low: "Low" };
  function chips(title, list, cls) {
    var wrap = el("div", "ats-kwgroup");
    wrap.appendChild(el("p", "ats-kwtitle", title + " (" + list.length + ")"));
    var ul = el("ul", "ats-chips");
    list.forEach(function (t) { ul.appendChild(el("li", cls || (t.has ? "ats-have" : "ats-miss"), t.term || t)); });
    wrap.appendChild(ul);
    return wrap;
  }
  var MISSING = [["name", "Full name"], ["email", "Email"], ["phone", "Phone"], ["city", "City and country"], ["summary", "Short profile"],
    ["education", "Education"], ["experience", "Work or research experience"], ["skills", "Skills"], ["title", "Professional title", 1], ["link", "Profile link", 1],
    ["projects", "Projects", 1], ["certs", "Certifications", 1], ["langs", "Languages", 1], ["pubs", "Publications", 1], ["awards", "Awards", 1]];
  function summaryBox(cls, count, title, sub) {
    var d = el("div", "sum " + cls);
    d.appendChild(el("span", "sum-n", String(count)));
    d.appendChild(el("b", "", title));
    d.appendChild(el("small", "", sub));
    return d;
  }

  /* ------------------------------------------------------------ one check: its own CV, job description and score */

  // current() gives the CV this check is about, or null: { doc, name, extra }. fields() gives the form's values, which only the website CV
  // has. Nothing else gets in from outside.
  function check(box, kind, jdKey, current, fields) {
    var $ = function (sel) { return box.querySelector(sel); };
    var num = $("[data-ats-num]"), ring = $("[data-ats-ring]"), label = $("[data-ats-label]"), tipList = $("[data-ats-tips]"), partList = $("[data-ats-parts]");
    var kwBox = $("[data-ats-kw]"), jd = $("[data-ats-jd]"), source = $("[data-ats-source]");
    var card = $("[data-ats-card]"), badge = $("[data-ats-badge]"), desc = $("[data-ats-desc]"), when = $("[data-ats-when]"), recs = $("[data-ats-recs]");
    var allButton = $("[data-ats-all]"), allBox = $("[data-ats-allbox]"), allList = $("[data-ats-alllist]"), sum = $("[data-ats-sum]"), missingBox = $("[data-ats-missing]"), notes = $("[data-ats-notes]");
    var split = $("[data-ats-split]"), splitText = $("[data-ats-splittext]"), jdClear = $("[data-ats-jdclear]"), meter = $("[data-ats-meter]"), recheckButton = $("[data-ats-recheck]"), honest = $("[data-ats-honest]");
    var tabScore = document.querySelector("[data-sys-score=" + kind + "]"), after = null, timer;

    function rec(t) {
      var li = el("li", "rec p-" + t.priority), text = el("div", "rec-text");
      var mark = el("span", "rec-mark", "!");
      mark.setAttribute("aria-hidden", "true");
      li.appendChild(mark);
      text.appendChild(el("b", "", t.title));
      text.appendChild(el("span", "", t.text));
      li.appendChild(text);
      li.appendChild(el("span", "rec-pri", PRIORITY[t.priority]));
      // The builder's fields belong to the website CV, so an uploaded one only gets the link to its own job tool.
      if (t.target && (kind === "builder" || t.target === "jd")) {
        var b = el("button", "btn btn-ghost btn-sm rec-go", t.target === "jd" ? "Open tool \u2192" : t.target === "theme" ? "See templates \u2192" : "Go to section \u2192");
        b.type = "button";
        b.setAttribute("aria-label", b.textContent.replace(" \u2192", "") + ": " + t.title);
        b.addEventListener("click", function () { go(t.target, kind); });
        li.appendChild(b);
      }
      return li;
    }

    function missingDetails(d) {
      missingBox.textContent = "";
      if (!d) return;                                     // only the builder knows which fields are empty
      var gone = MISSING.filter(function (m) { var v = d[m[0]]; return !v || !v.length; });
      missingBox.appendChild(el("h3", "", "Missing information"));
      if (!gone.length) { missingBox.appendChild(el("p", "hint", "Every section has something in it.")); return; }
      var ul = el("ul", "ats-missing");
      gone.forEach(function (m) {
        var li = el("li"), b = el("button", "linkbtn", m[1]);
        b.type = "button";
        b.addEventListener("click", function () { go(m[0]); });
        li.appendChild(b);
        if (m[2]) li.appendChild(el("small", "", " optional"));
        ul.appendChild(li);
      });
      missingBox.appendChild(ul);
    }
    function observations(r, extra) {
      var s = r.stats, out = [s.words + " words. Around 200 to 900 is usual."];
      if (r.shortCap) out.push("Short CVs (under 150 words) can\u2019t score above " + r.shortCap + " without a job match.");
      if (s.lines) {
        out.push(s.verbs + " of " + s.lines + " description lines start with an action word.");
        out.push(s.numbers + " of " + s.lines + " description lines include a number.");
      if (s.counted.length) out.push("Lines counted as descriptions: " + s.counted.map(function (t) { return "\u201c" + t + "\u201d"; }).join(", ") + ".");
      } else out.push("No description lines yet under experience or projects.");
      if (extra) out.push(extra);
      notes.textContent = "";
      out.forEach(function (o) { notes.appendChild(el("li", "", o)); });
    }
    function allRecommendations(r, say) {
      allList.textContent = "";
      sum.textContent = "";
      var done = r.parts.filter(function (p) { return p.max && !p.note && p.got === p.max; });
      var score = el("div", "sum-score"), words = el("div");
      var mini = el("div", "ats-ring"), inner = el("span");
      inner.appendChild(el("b", "", String(r.score)));
      inner.appendChild(el("small", "", "/ 100"));
      mini.appendChild(inner);
      mini.setAttribute("data-band", say[0]);
      mini.setAttribute("role", "img");
      mini.setAttribute("aria-label", "ATS score " + r.score + " out of 100");
      mini.style.setProperty("--p", String(r.score));
      var tag = el("span", "ats-badge", say[1]);
      tag.setAttribute("data-band", say[0]);
      words.appendChild(tag);
      words.appendChild(el("b", "", say[2]));
      score.appendChild(mini);
      score.appendChild(words);
      sum.appendChild(score);
      var groups = [["high", "High priority", "Fix these first"], ["medium", "Medium priority", "Recommended"], ["low", "Low priority", "Nice to have"]];
      groups.forEach(function (g) {
        var list = r.tips.filter(function (t) { return t.priority === g[0]; });
        sum.appendChild(summaryBox("s-" + g[0], list.length, g[1], g[2]));
        if (!list.length) return;
        var ul = el("ul", "recs");
        list.forEach(function (t) { ul.appendChild(rec(t)); });
        allList.appendChild(ul);
      });
      sum.appendChild(summaryBox("s-done", done.length, "Completed", "Full marks"));
      if (done.length) {
        allList.appendChild(el("h4", "", "Completed"));
        var ok = el("ul", "ats-done");
        done.forEach(function (p) { ok.appendChild(el("li", "", p.name + " (" + p.got + "/" + p.max + ")")); });
        allList.appendChild(ok);
      }
    }
    // The share of the advert's keywords that are on the CV.
    function match(r, jobText) {
      var found = r ? r.have.length : 0, total = r ? found + r.missing.length : 0;
      $("[data-ats-count]").textContent = jd.value.length + " characters";
      $("[data-ats-match]").hidden = !total;
      var empty = $("[data-ats-mempty]");
      empty.hidden = !!total;
      empty.classList.remove("is-warn");
      if (!total) {
        empty.textContent = !jobText ? "Paste a job description to see which of its keywords your CV has."
          : !r ? (kind === "upload" ? "Upload your CV first, then analyze." : "Type your CV in the Build CV tab, then analyze.") : r.notJob ? "This does not look like a job description. Paste the advert\u2019s duties and requirements." : "Paste the full job description so we can find its keywords.";
        return;
      }
      var pc = Math.round(100 * r.fit), common = r.general.filter(function (k) { return k.has; }).length;
      var say = pc >= 75 ? ["high", "Strong keyword match", "Your CV has most of the keywords"]
        : pc >= 45 ? ["mid", "Partial match", "Some keywords are missing"] : ["low", "Low match", "Most keywords are missing"];
      var mring = $("[data-ats-mring]"), mbadge = $("[data-ats-mbadge]");
      $("[data-ats-mnum]").textContent = pc + "%";
      mring.style.setProperty("--p", String(pc));
      mring.setAttribute("data-band", say[0]);
      mring.setAttribute("aria-label", pc + "% of the job's keywords are on your CV");
      mbadge.textContent = say[1];
      mbadge.setAttribute("data-band", say[0]);
      $("[data-ats-mtitle]").textContent = say[2];
      $("[data-ats-mdesc]").textContent = found + " of " + total + " keywords from the advert are on your CV"
        + (r.general.length ? ", and " + common + " of " + r.general.length + " general words, which count far less." : ".");
      if (r.missing.length) kwBox.appendChild(chips("Missing from your CV", r.missing, "ats-miss"));
      if (r.have.length) kwBox.appendChild(chips("Already in your CV", r.have, "ats-have"));
      if (r.general.length) kwBox.appendChild(chips("General words, counted lightly", r.general));
    }
    // Where the points come from, so the same CV with and without a job description is never a puzzle.
    function points(r, jobText) {
      split.hidden = !r && !jobText;
      jdClear.hidden = !jobText;
      meter.hidden = !r;                                          // the same two numbers as one bar of 100: 75 for the CV, 25 for the job
      meter.style.setProperty("--cv", String(r ? r.cvPoints / 75 : 0));
      meter.style.setProperty("--job", String(r ? r.jobPoints / 25 : 0));
      splitText.textContent = (r ? "CV: " + r.cvPoints + "/75 \u00b7 " : "")
        + (r && r.matched ? "Job match: " + r.jobPoints + "/25" : jobText ? (r ? "Job match: this text is not counted" : "A job description is saved for this check") : "Job match: not checked")
        + (r && r.limited ? " \u00b7 Limited to " + r.score + " by the job match" : "");
    }
    function paint() {
      var cv = current(), jobText = jd.value.trim();
      var r = cv ? score(cv.doc, jobText) : null, say = r ? verdict(r) : band(0);
      source.textContent = cv ? "Checking: " + cv.name : "";
      num.textContent = r ? String(r.score) : "\u2013";
      tabScore.textContent = r ? r.score + "/100" : "\u2013";
      ring.style.setProperty("--p", String(r ? r.score : 0));
      ring.setAttribute("data-band", r ? say[0] : "");
      ring.setAttribute("aria-label", r ? "ATS score " + r.score + " out of 100: " + say[1] : "No ATS score yet");
      badge.textContent = r ? say[1] : "Not started";
      badge.setAttribute("data-band", r ? say[0] : "");
      label.textContent = r ? say[2] : kind === "upload" ? "Upload your CV to get a score" : "Start your CV to get a score";
      desc.textContent = !r ? (kind === "upload" ? "Choose a PDF, Word or text file, or paste the text of your CV." : "Type in the Build CV tab. To check a CV file you already have, choose Uploaded CV above.")
        : "It scores " + r.score + " out of 100 in our estimate. "
        + (r.matched ? "The job description you pasted adds " + r.jobPoints + " of a possible 25 points." + (r.fit < 0.4 ? " If your experience does fit, use the advert\u2019s wording where it is true." : "") : "The last 25 points are only checked once you match a job description.");
      points(r, jobText);
      honest.hidden = !r || r.score < 90;
      when.textContent = r ? "Updated " + new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "";
      tipList.textContent = "";
      partList.textContent = "";
      kwBox.textContent = "";
      notes.textContent = "";
      recs.hidden = !r;
      if (!r) showAll(false);
      missingDetails(fields ? fields() : null);
      match(r, jobText);
      if (after) after(r);
      if (!r) return;
      if (!r.tips.length) tipList.appendChild(el("li", "rec-none", "Nothing big is missing. Read it once more for spelling, and tailor it to each job."));
      r.tips.slice(0, 3).forEach(function (t) { tipList.appendChild(rec(t)); });
      allRecommendations(r, say);
      r.parts.forEach(function (p) {
        var li = el("li");
        li.appendChild(el("span", "", p.name));
        li.appendChild(el("b", "", p.note ? p.note + (p.max ? " (" + p.max + ")" : "") : p.max ? p.got + "/" + p.max : "\u2212" + Math.abs(p.got)));
        partList.appendChild(li);
      });
      observations(r, cv.extra);
    }
    function later() { clearTimeout(timer); timer = setTimeout(paint, 80); }
    function showAll(open) {
      allBox.hidden = !open;
      card.hidden = open;
      box.classList.toggle("show-all", open);
      allButton.setAttribute("aria-expanded", String(open));
    }
    allButton.addEventListener("click", function () {
      showAll(true);
      var title = allBox.querySelector("h2");
      title.focus({ preventScroll: true });
      allBox.scrollIntoView({ block: "start" });
    });
    Array.prototype.forEach.call(box.querySelectorAll("[data-ats-close]"), function (b) {
      b.addEventListener("click", function () { showAll(false); allButton.focus(); });
    });
    $("[data-ats-compact]").addEventListener("click", function () {
      var on = !allList.classList.contains("is-compact");
      allList.classList.toggle("is-compact", on);
      this.textContent = on ? "Expand all" : "Collapse all";
      this.setAttribute("aria-pressed", String(on));
    });
    // The job tool takes the full width while it is open.
    var jobTool = $("[data-tool=jd]");
    jobTool.addEventListener("toggle", function () {
      box.classList.toggle("show-jd", jobTool.open);
      if (jobTool.open) jobTool.scrollIntoView({ block: "nearest" });
    });
    $("[data-ats-analyze]").addEventListener("click", function () {
      paint();
      if (!jd.value.trim()) {
        var why = $("[data-ats-mempty]");
        why.textContent = "Paste a job description first.";
        why.classList.add("is-warn");
        jd.focus();
      }
      else $(".jd-result").scrollIntoView({ block: "nearest" });
    });
    // The score updates by itself; this re-reads it on demand and shows that it did.
    function recheck(at) {
      at.classList.add("is-checking");
      setTimeout(function () { paint(); at.classList.remove("is-checking"); }, 350);
    }
    recheckButton.addEventListener("click", function () { recheck(card); });
    jd.value = load(jdKey);
    jd.addEventListener("input", function () { keep(jdKey, jd.value); later(); });
    jdClear.addEventListener("click", function () {
      jd.value = "";
      keep(jdKey, "");
      paint();
      (recheckButton.hidden ? jobTool.querySelector("summary") : recheckButton).focus();          // the button just pressed is gone
    });
    return { box: box, card: card, paint: paint, later: later, recheck: recheck, showAll: showAll, onPaint: function (f) { after = f; } };
  }

  /* ------------------------------------------------------------ 1. the website CV, written on this page */

  var typed = { d: {}, theme: null }, chip = document.querySelector("[data-ats-chip]");
  function formEmpty(d) {
    return !["name", "email", "phone", "summary", "skills"].some(function (k) { return d[k]; }) && !(d.education || []).length && !(d.experience || []).length && !(d.projects || []).length;
  }
  function formDoc() {
    var doc = fromForm(typed.d, typed.theme), pages = root.querySelector("[data-pages]"), example = root.querySelector("[data-example-note]");
    doc.twoPages = !!pages && /page 2/.test(pages.textContent) && !!example && example.hidden;          // the example's length is not the student's
    return doc;
  }
  // Marks the fields the tips are about, so the student can see which one is wrong.
  function flag(id, state) {
    var f = document.getElementById(id);
    if (!f) return;
    if (state === "bad") f.setAttribute("aria-invalid", "true"); else f.removeAttribute("aria-invalid");
  }
  var builder = check(builderBox, "builder", "cs_cv_jd", function () {
    if (formEmpty(typed.d)) return null;
    var pages = root.querySelector("[data-pages]"), example = root.querySelector("[data-example-note]");
    return { doc: formDoc(), name: "the CV you are writing", extra: pages && example && example.hidden ? "On the A4 preview your CV " + pages.textContent + "." : "" };
  }, function () { return typed.d; });
  // The small summary beside the preview always describes the CV being written.
  var side = function (sel) { return root.querySelector(sel); };
  function paintMini(mine) {
    var ring2 = side("[data-mini-ring]"), badge2 = side("[data-mini-badge]"), list = side("[data-mini-tips]");
    if (!ring2) return;
    var say = mine ? verdict(mine) : null;
    var good = side("[data-mini-good]"), GOOD = { "Main sections": "All the main sections are there", "Contact details": "Contact details are complete",
      "Writing": "Your lines are well written", "ATS-friendly theme": "Theme is safe for recruiting software", "Length": "Length is about right" };
    if (good) {
      good.textContent = "";
      if (mine) {
        mine.parts.forEach(function (p) { if (GOOD[p.name] && p.max && p.got >= p.max) good.appendChild(el("li", "", GOOD[p.name])); });
        if (mine.matched && mine.fit >= 0.75) good.appendChild(el("li", "", "Good keyword match with the job"));
      }
    }
    side("[data-mini-num]").textContent = mine ? String(mine.score) : "\u2013";
    ring2.style.setProperty("--p", String(mine ? mine.score : 0));
    ring2.setAttribute("data-band", mine ? say[0] : "");
    ring2.setAttribute("aria-label", mine ? "ATS score " + mine.score + " out of 100: " + say[1] : "No ATS score yet");
    badge2.textContent = mine ? say[1] : "Not started";
    badge2.setAttribute("data-band", mine ? say[0] : "");
    side("[data-mini-title]").textContent = mine ? say[2] : "Start your CV to get a score";
    side("[data-mini-desc]").textContent = mine ? (mine.matched ? "Checked against your job description." : "Match a job description to check the last 25 points.") : "Add your details and the score appears here.";
    list.textContent = "";
    if (!mine) { list.appendChild(el("li", "hint", "Suggestions appear once you start typing.")); return; }
    if (!mine.tips.length) list.appendChild(el("li", "hint", "Nothing big is missing."));
    mine.tips.slice(0, 3).forEach(function (t) {
      var li = el("li"), b = el("button", "mini-tip p-" + t.priority);
      b.type = "button";
      var mark = el("span", "rec-mark", "!");
      mark.setAttribute("aria-hidden", "true");
      b.appendChild(mark);
      var words = el("span", "mini-words");
      words.appendChild(el("strong", "", t.title));
      words.appendChild(el("small", "", t.text));
      b.appendChild(words);
      b.addEventListener("click", function () { go(t.target || "ats"); });
      li.appendChild(b);
      list.appendChild(li);
    });
  }
  builder.onPaint(function (r) {
    var d = typed.d;
    paintMini(r);
    if (chip) chip.textContent = "Website CV score: " + (r ? r.score + "/100" : "\u2013");
    flag("cv-email", emailState(d.email)); flag("cv-phone", phoneState(d.phone)); flag("cv-link", linkState(d.link));
  });
  [["cv-email", emailState], ["cv-phone", phoneState], ["cv-link", linkState]].forEach(function (x) {
    var field = document.getElementById(x[0]);
    if (field) field.addEventListener("input", function () { if (x[1](field.value.trim()) !== "bad") flag(x[0], ""); });
  });
  root.addEventListener("cv:draw", function (e) { typed = { d: e.detail.data, theme: e.detail.theme }; builder.later(); });
  // Say so while the new score is being worked out.
  var form = root.querySelector("[data-cv-form]");
  if (form) form.addEventListener("input", function () { if (chip) chip.textContent = "Website CV score: updating\u2026"; });
  // The floating helper steps aside while the builder is on screen, so it never covers a field.
  if (window.IntersectionObserver) new IntersectionObserver(function (seen) { document.body.classList.toggle("cv-builder-in-view", seen[0].isIntersecting); })
    .observe(document.querySelector(".cvx-panels") || root);
  if (chip) chip.addEventListener("click", function () { go("ats"); });
  var miniRecheck = side("[data-mini-recheck]");
  if (miniRecheck) miniRecheck.addEventListener("click", function () { builder.recheck(miniRecheck.parentNode); });
  var miniAll = side("[data-mini-all]");
  if (miniAll) miniAll.addEventListener("click", function () { go("ats"); if (!formEmpty(typed.d)) builder.showAll(true); });

  /* ------------------------------------------------------------ 2. an uploaded CV: a file or pasted text, never saved */

  var file = null, turn = 0, PASTED = "the text you pasted";      // file: { name, text }
  var up = function (sel) { return uploadBox.querySelector(sel); };
  var fileInput = up("[data-ats-file]"), paste = up("[data-ats-paste]"), back = up("[data-ats-back]"), msg = up("[data-ats-msg]"), pick = up("[data-ats-pick]");
  var upload = check(uploadBox, "upload", "cs_upload_jd", function () { return file ? { doc: fromText(file.text), name: file.name } : null; });
  upload.onPaint(function (r) {
    back.hidden = !r;
    pick.hidden = !!r;
    up("[data-ats-recheck]").hidden = !r;
  });
  // A file that cannot be read must not leave an earlier file's score on screen.
  function refuse(why) { file = null; upload.paint(); msg.textContent = why; }
  function take(name, text) {
    if (tokens(text).length < 20) {
      refuse(/\.docx$/i.test(name) ? "We could not find enough text in this Word file. Check that it is the right file and that your CV is typed in it, not pasted in as a picture." : "We could not read enough text from this. If the PDF is a scan or a picture, recruiting software cannot read it either: save it again from Word or a CV builder. In the print window choose \u201cSave as PDF\u201d, not \u201cMicrosoft Print to PDF\u201d.");
      return;
    }
    file = { name: name, text: text };
    msg.textContent = "Done. The score above is for " + (name === PASTED ? name : "this file") + ". It was read on your device and not uploaded.";
    upload.paint();
    up(".ats-head").scrollIntoView({ block: "start" });
  }
  fileInput.addEventListener("change", function () {
    var f = fileInput.files && fileInput.files[0], mine;
    fileInput.value = "";
    if (!f) return;
    mine = ++turn;                                                // a slow file must not replace one chosen after it
    var kind = /\.pdf$/i.test(f.name) ? "pdf" : /\.docx$/i.test(f.name) ? "docx" : /\.txt$/i.test(f.name) ? "txt" : "";
    if (/\.doc$/i.test(f.name)) { refuse("This is an older Word file (.doc). Open it in Word, choose Save As, pick Word Document (.docx) or PDF, and check that file."); return; }
    if (!kind) { refuse("Please choose a PDF, a Word file (.docx) or a text file."); return; }
    if (f.size > MAX_FILE) { refuse("That file is larger than 5 MB. A CV is usually much smaller."); return; }
    msg.textContent = "Reading your file\u2026";
    var read = kind === "txt" ? f.text() : f.arrayBuffer().then(kind === "pdf" ? pdfText : docxText);
    read.then(function (text) { if (mine === turn) take(f.name, text); }).catch(function () {
      if (mine === turn) refuse("We could not open this file. It may be damaged or password protected. You can paste the text of your CV instead.");
    });
  });
  pick.addEventListener("click", function () { fileInput.click(); });
  up("[data-ats-check]").addEventListener("click", function () {
    if (!paste.value.trim()) { msg.textContent = "Paste the text of your CV first."; return; }
    turn++;
    take(PASTED, paste.value);
  });
  back.addEventListener("click", function () {
    if (file && file.name === PASTED) paste.value = "";
    turn++;
    file = null;
    msg.textContent = "";
    upload.paint();
    pick.focus();
  });
  upload.paint();
})();
