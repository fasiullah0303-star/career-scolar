/* ATS check for the CV builder. Everything here runs in this browser: the CV, an uploaded file and the job description
   are read on the device and never sent anywhere. The score is our own estimate of how easily recruiting software can
   read a CV and how well it matches a job description; every company's system is different, and the page says so.

   Loaded before cv.js, which announces each redraw with a "cv:draw" event carrying what the student has typed. */
(function () {
  "use strict";

  var root = document.querySelector("[data-cv]"), box = document.querySelector("[data-ats]");
  if (!root || !box) return;
  var $ = function (sel) { return box.querySelector(sel); };
  var JD_KEY = "cs_cv_jd", MAX_FILE = 5 * 1024 * 1024;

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
   "degree bachelor bachelors master masters phd university student students graduate graduates minimum least current currently highly closely strongly effectively").split(" ").forEach(function (w) { STOP[w] = true; });
  // Two or three word skills are only recognised as one keyword when they are on this list, or repeat in the advert.
  var PHRASES = ["machine learning", "deep learning", "data analysis", "data science", "project management", "customer service", "digital marketing", "social media",
    "software development", "web development", "quality assurance", "quality control", "public health", "business development", "financial analysis", "supply chain",
    "lesson planning", "classroom management", "academic writing", "report writing", "research methods", "literature review", "field work", "laboratory work",
    "problem solving", "time management", "critical thinking", "microsoft office", "power bi", "version control", "rest api", "cloud computing", "user research",
    "data visualization", "computer vision", "graphic design", "content writing", "human resources", "risk management", "statistical analysis"];
  // Sentences about the employer's benefits or equality policy are not about the applicant.
  var BOILER = /equal opportunit|regardless of|welcome applications|pension|annual leave|days of leave|flexible working|employee benefits|we offer|diversity and inclusion/i;
  var KNOWN = ("python java javascript typescript sql r matlab excel word powerpoint tableau spss stata latex git github docker kubernetes linux aws azure react node django flask html css " +
    "autocad solidworks photoshop illustrator figma salesforce sap tensorflow pytorch pandas numpy gis arcgis accounting auditing marketing seo teaching research communication leadership teamwork "
    + "c++ c# node.js next.js vue angular express golang rust kotlin swift php nlp opencv icp-ms gc-ms hplc pcr qgis revit ansys labview simulink hadoop spark mongodb postgresql jira excel-vba vba ielts toefl").split(" ");

  // Common ways of writing the same skill count as one.
  function canon(text) {
    return String(text).replace(/natural[\s-]+language[\s-]+processing/gi, "nlp").replace(/\bnode\s?js\b/gi, "node.js").replace(/visualisation/gi, "visualization")
      .replace(/machine-learning/gi, "machine learning").replace(/(\d\s*)?\bML\b/g, function (m, amount) { return amount ? m : "machine learning"; });   // "5 ML" is millilitres
  }
  function tokens(text) {
    return (canon(text).toLowerCase().replace(/\u2019/g, "'").match(/[a-z][a-z0-9+#.'-]*[a-z0-9+#]|[a-z]/g) || []).map(function (w) { return w.replace(/\.$/, ""); });
  }
  // One form for "analyse / analysing / analyses", so wording differences do not count as a missing keyword.
  function stem(w) {
    if (w.length < 4 || /[+#.]/.test(w)) return w;
    return w.replace(/ies$/, "y").replace(/(ss)es$/, "$1").replace(/([^s])s$/, "$1").replace(/(ing|ed)$/, "").replace(/(.)\1$/, "$1").replace(/e$/, "");
  }
  function stems(text) { return " " + tokens(text).map(stem).join(" ") + " "; }

  function keywords(jd) {
    jd = String(jd).split(/(?<=[.!?])\s+|\n+/).filter(function (s) { return !BOILER.test(s); }).join("\n");
    // Short capitalised terms such as ICP-MS or CFD are tools and methods worth listing even if named once.
    var acronyms = {};
    (jd.match(/\b[A-Z][A-Z0-9]+(?:-[A-Z0-9]+)*\b/g) || []).forEach(function (a) { acronyms[a.toLowerCase()] = true; });
    var words = tokens(jd), found = {}, list = [];
    var add = function (term, n, known) {
      var key = term.split(" ").map(stem).join(" ");
      if (found[key]) { found[key].n += n; return; }
      found[key] = { term: term, key: key, n: n, known: known };
      list.push(found[key]);
    };
    var all = stems(jd);
    PHRASES.forEach(function (p) {
      var key = " " + p.split(" ").map(stem).join(" ") + " ";
      if (all.indexOf(key) >= 0) add(p, all.split(key).length - 1, true);
    });
    var pairs = {};
    for (var i = 0; i + 1 < words.length; i++) {
      if (!STOP[words[i]] && !STOP[words[i + 1]] && words[i].length > 2 && words[i + 1].length > 2) {
        var pair = words[i] + " " + words[i + 1];
        pairs[pair] = (pairs[pair] || 0) + 1;
      }
    }
    Object.keys(pairs).forEach(function (p) { if (pairs[p] > 1 && PHRASES.indexOf(p) < 0) add(p, pairs[p], false); });
    words.forEach(function (w) {
      var known = KNOWN.indexOf(w) >= 0 || /[+#]|\.js$/.test(w) || !!acronyms[w] && !STOP[w];
      if (STOP[w] || (w.length < 3 && !known) || /^\d/.test(w)) return;
      // a single word already covered by a phrase is not listed twice
      if (list.some(function (k) { return k.term.indexOf(" ") > 0 && k.term.split(" ").indexOf(w) >= 0; })) return;
      add(w, 1, known);
    });
    list.sort(function (a, b) { return (b.known - a.known) || (b.n - a.n); });
    // Once there are enough real skills or repeated terms, ordinary words mentioned once are left out.
    var strong = list.filter(function (k) { return k.known || k.n > 1; });
    return (strong.length >= 8 ? strong : list).slice(0, 18);
  }

  /* ------------------------------------------------------------ scoring */

  var VERBS = ("achieved administered advised analysed analyzed arranged assessed assisted authored automated balanced built calculated chaired coached collaborated collected compiled completed conducted " +
    "configured contributed controlled converted coordinated created cut debugged delivered demonstrated deployed designed developed devised directed documented doubled drafted drove earned edited " +
    "eliminated enabled engineered established evaluated examined executed expanded facilitated finalised finalized formulated founded gathered generated guided handled headed identified implemented " +
    "improved increased initiated inspected installed instructed integrated interviewed introduced investigated launched led lectured maintained managed mapped marked measured mentored migrated modelled " +
    "modeled monitored negotiated operated optimised optimized organised organized oversaw performed piloted planned prepared presented processed produced programmed promoted proposed provided published " +
    "raised ran recorded recruited redesigned reduced refactored researched resolved reviewed revised saved scheduled secured served set shipped simplified solved sourced spearheaded standardised " +
    "standardized started streamlined strengthened supervised supported surveyed taught tested tracked trained translated tutored updated upgraded validated volunteered won wrote").split(" ");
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

  /* doc: {text, hasName, email, phone, link ("" | "ok" | "bad" for the last three), edu, exp, skills (0 missing, 1 found without a heading, 2 found),
     summary, detail: [lines], theme: null | {id, photo, sidebar}, twoPages}. The rows add up to 100 and the score is their sum. */
  function score(doc, jd) {
    var parts = [], tips = [], words = tokens(doc.text), n = words.length, repeated = stuffed(words);
    function part(name, got, max, note) { parts.push({ name: name, got: got, max: max, note: note || "" }); }
    function tip(lost, text, first) { tips.push({ rank: first || 100 - lost, text: text }); }      // basics first, then by points lost

    var keys = jd ? keywords(jd) : [], have = [], missing = [];
    if (keys.length) {
      var cv = stems(doc.text);
      keys.forEach(function (k) { (cv.indexOf(" " + k.key + " ") >= 0 ? have : missing).push(k.term === "nlp" ? "NLP (natural language processing)" : k.term); });
      var kw = Math.round(25 * have.length / keys.length);
      if (repeated) kw = Math.round(kw / 2);
      part("Job keywords", kw, 25);
      if (missing.length) tip(25 - kw, "Add the missing job keywords below to your skills and experience, but only the ones that are true for you.");
    } else {
      part("Job keywords", 0, 25, "not checked yet");
      tip(25, "Paste a job description under \u201cMatch a job description\u201d to check the last 25 points.");
    }

    var SEC = [["edu", 9, "Education", "Add an Education section: degree, institution and years."],
      ["exp", 9, "Experience", "Add experience or projects. Coursework projects, volunteering and internships all count."],
      ["skills", 7, "Skills", "Add a Skills section with the tools and methods you can really use."]];
    var sec = 0;
    SEC.forEach(function (x, i) {
      var found = doc[x[0]];
      sec += found === 2 ? x[1] : found === 1 ? Math.round(x[1] * 2 / 3) : 0;
      if (!found) tip(x[1], x[3], 3 + i);
      else if (found === 1) tip(3, "Put " + (i === 2 ? "a" : "an") + " \u201c" + x[2] + "\u201d heading above that part, so software can find it.");
    });
    part("Main sections", sec, 25);

    var detail = doc.detail, lineCount = detail.length;
    var verbs = detail.filter(function (l) { return VERBS.indexOf((tokens(l.replace(BUL, ""))[0] || "")) >= 0; }).length;
    var numbers = detail.filter(function (l) { return /\d/.test(l); }).length;
    var v = lineCount ? Math.round(8 * Math.min(1, verbs / Math.max(4, Math.min(lineCount, 6)) / 0.7)) : 0;       // most lines, not every line
    var m = lineCount ? Math.round(8 * Math.min(1, numbers / Math.max(4, Math.min(lineCount, 6)) / 0.4)) : 0;
    var s = doc.summary ? 4 : 0;
    part("Writing", v + m + s, 20);
    if (!lineCount) tip(16, "Under each job or project, write two or three short lines about what you did and achieved.");
    else {
      if (v < 8) tip(8 - v, "Start your lines with action words such as Led, Built, Analysed or Organised.");
      if (m < 8) tip(8 - m, "Show results with numbers where you honestly can: how many, how much, how often.");
    }
    if (!s) tip(4, "Add a short profile of two or three sentences at the top.");

    var c = (doc.hasName ? 3 : 0) + (doc.email === "ok" ? 6 : 0) + (doc.phone === "ok" ? 4 : 0) + (doc.link === "ok" ? 2 : 0);
    part("Contact details", c, 15);
    if (!doc.hasName) tip(3, "Put your full name at the top.", 1);
    if (doc.email !== "ok") tip(6, doc.email === "bad" ? "This email address does not look right. Check it: it should look like name@example.com." : "Add your email address.", 2);
    if (doc.phone !== "ok") tip(4, doc.phone === "bad" ? "This phone number looks too short or has letters in it. Include the country code." : "Add your phone number with the country code.", 6);
    if (doc.link === "bad") tip(2, "Your profile link does not look like a web address. It still prints on your CV, so correct it or remove it.", 7);
    else if (!doc.link) tip(2, "Add a profile link, such as LinkedIn, ORCID or GitHub.");

    if (doc.theme) {
      var t = doc.theme.id === "ats" ? 10 : (!doc.theme.photo && !doc.theme.sidebar) ? 8 : 4;
      part("ATS-friendly theme", t, 10);
      if (t < 8) tip(10 - t, "This theme has a photo or side column that some systems misread. For online applications choose the ATS Professional theme.");
      else if (t < 10) tip(10 - t, "This theme reads well. ATS Professional, with its standard headings and order, is the safest choice (10/10).");
    } else part("Text can be read", n >= 20 ? 10 : 0, 10);

    var len = n >= 200 && n <= 900 ? 5 : n >= 120 && n <= 1200 ? 3 : n >= 60 ? 1 : 0;
    part("Length", len, 5);
    if (n < 200 && doc.twoPages) tip(5 - len, "Your CV has only " + n + " words but already runs onto page 2 with this theme. Try a more compact theme, such as ATS Professional, before adding more.");
    else if (len < 5) tip(5 - len, n < 200 ? "Your CV is short (" + n + " words). Aim for at least 200." : "Your CV is long (" + n + " words). Keep the most relevant parts.");

    if (repeated) {
      part("Repeated words", -10, 0);
      tip(20, "The same words are repeated many times. Write real sentences about what you did: stuffing keywords puts recruiters off.", 8);
    }
    var total = 0;
    parts.forEach(function (p) { total += p.got; });
    var cap = Math.round((40 + n / 150 * 39) * (keys.length ? 1 : 0.75));                  // a few lines are never a "strong" CV
    if (n < 150) {
      part("Short CV: score capped at " + cap, Math.min(0, cap - total), 0, total > cap ? "" : "not reached");
      total = Math.min(total, cap);
    }
    tips.sort(function (x, y) { return x.rank - y.rank; });
    return { score: Math.max(0, total), matched: keys.length > 0, parts: parts, tips: tips.map(function (t2) { return t2.text; }), have: have, missing: missing };
  }

  function emailState(v) { return !v ? "" : /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(v) ? "ok" : "bad"; }
  function phoneState(v) { return !v ? "" : /^[\d\s()+.-]+$/.test(v) && v.replace(/\D/g, "").length >= 7 ? "ok" : "bad"; }
  function linkState(v) { return !v ? "" : /^(https?:\/\/)?([\w-]+\.)+[a-z]{2,}(\/\S*)?$/i.test(v) ? "ok" : "bad"; }

  function fromForm(d, theme) {
    var entries = [].concat(d.experience || [], d.projects || []), detail = [];
    entries.forEach(function (e) { detail = detail.concat(lines(e.d)); });
    var text = ["name", "title", "summary", "skills", "certs", "langs", "pubs", "awards"].map(function (k) { return d[k] || ""; });
    [].concat(d.education || [], entries).forEach(function (e) { text.push(e.a || "", e.b || "", e.c || "", e.d || ""); });
    return { text: text.join("\n"), hasName: !!d.name, email: emailState(d.email), phone: phoneState(d.phone), link: linkState(d.link),
      edu: (d.education || []).length ? 2 : 0, exp: entries.length ? 2 : 0, skills: d.skills ? 2 : 0, summary: (d.summary || "").length >= 40, detail: detail, theme: theme };
  }

  // A heading is a short line of its own that names a section.
  function hasHeading(all, re) { return all.some(function (l) { return l.length < 45 && re.test(l); }); }
  var DEGREE = /\b(BS|BSc|BA|MS|MSc|MPhil|PhD|FSc|FA|ICS|BBA|MBA|MBBS)\b/, DEGREE_WORD = /\b(matric\w*|intermediate|bachelor\w*|master['\u2019]?s|diploma|[ao][- ]levels?|pre-engineering|pre-medical)\b/i;
  var YEAR = /\b(19|20)\d\d\b/, ROLE = /\b(intern(ship)?|assistant|developer|engineer|teacher|tutor|volunteer|officer|analyst|manager|researcher)\b/i;
  function fromText(text) {
    var all = lines(text);
    var detail = all.filter(function (l) { return BUL.test(l) || VERBS.indexOf((tokens(l)[0] || "")) >= 0; });
    var mail = (text.match(/[^\s@|,]+@[^\s@|,]+\.[a-z]{2,}/i) || [])[0];
    var edu = hasHeading(all, /education|academic|qualification/i) ? 2 : all.some(function (l) { return DEGREE.test(l) || DEGREE_WORD.test(l) || /college|university|school/i.test(l) && YEAR.test(l); }) ? 1 : 0;
    var exp = hasHeading(all, /experience|employment|projects?|work history|internship/i) ? 2 : all.some(function (l) { return ROLE.test(l) && (YEAR.test(l) || VERBS.indexOf(tokens(l)[0] || "") >= 0); }) || detail.length > 1 ? 1 : 0;
    var skills = hasHeading(all, /skills|competenc/i) ? 2 : all.some(function (l) { return l.split(",").length >= 3 && tokens(l).filter(function (w) { return KNOWN.indexOf(w) >= 0; }).length >= 2; }) ? 1 : 0;
    return { text: text, hasName: all.length > 0 && /[A-Za-z\u00C0-\u024F]{2,}/.test(all[0]), email: mail ? "ok" : "",
      phone: /(\+?\d[\d ()-]{7,}\d)/.test(text.replace(/\b(19|20)\d\d\s*[-\u2013]\s*(19|20)\d\d\b/g, "")) ? "ok" : "",
      link: /(linkedin\.com|github\.com|orcid\.org|https?:\/\/)/i.test(text) ? "ok" : "",
      edu: edu, exp: exp, skills: skills, summary: hasHeading(all, /profile|summary|objective|about me/i), detail: detail, theme: null };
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
    return import(box.getAttribute("data-pdfjs")).then(function (pdfjs) {
      pdfjs.GlobalWorkerOptions.workerSrc = box.getAttribute("data-pdfjs-worker");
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

  /* ------------------------------------------------------------ the panel */

  var num = $("[data-ats-num]"), ring = $("[data-ats-ring]"), label = $("[data-ats-label]"), tipList = $("[data-ats-tips]"), partList = $("[data-ats-parts]");
  var kwBox = $("[data-ats-kw]"), jd = $("[data-ats-jd]"), chip = root.querySelector("[data-ats-chip]");
  var fileInput = $("[data-ats-file]"), paste = $("[data-ats-paste]"), source = $("[data-ats-source]"), back = $("[data-ats-back]"), msg = $("[data-ats-msg]");
  var typed = { d: {}, theme: null }, uploaded = null;          // uploaded: {name, text} while an existing CV is being checked

  function word(n) { return n >= 80 ? "Strong" : n >= 60 ? "Good, can be better" : n >= 40 ? "Needs work" : "Just started"; }
  function chips(title, list, cls) {
    var wrap = el("div", "ats-kwgroup");
    wrap.appendChild(el("p", "ats-kwtitle", title + " (" + list.length + ")"));
    var ul = el("ul", "ats-chips");
    list.forEach(function (t) { ul.appendChild(el("li", cls, t)); });
    wrap.appendChild(ul);
    return wrap;
  }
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
  function paint() {
    var d = typed.d, blank = formEmpty(d), jobText = jd.value.trim();
    var mine = blank ? null : score(formDoc(), jobText);
    var empty = !uploaded && blank;
    var r = uploaded ? score(fromText(uploaded.text), jobText) : mine;
    source.textContent = uploaded ? "Checking: " + uploaded.name : "Checking: the CV you are writing below";
    back.hidden = !uploaded;
    flag("cv-email", emailState(d.email)); flag("cv-phone", phoneState(d.phone)); flag("cv-link", linkState(d.link));
    // Without a job description only 75 points can be earned, so the colour and wording are judged out of 75.
    var level = empty ? 0 : r.matched ? r.score : Math.round(r.score * 100 / 75);
    num.textContent = empty ? "\u2013" : String(r.score);
    ring.style.setProperty("--p", String(empty ? 0 : r.score));
    ring.setAttribute("data-band", empty ? "" : level >= 80 ? "high" : level >= 60 ? "mid" : "low");
    label.textContent = empty ? "Start typing, or upload a CV you already have." : r.matched ? word(level) : level >= 60 ? "Good so far: match a job to finish" : word(level);
    if (chip) chip.textContent = "ATS score: " + (mine ? mine.score + "/100" : "\u2013");          // always the CV being written
    tipList.textContent = "";
    partList.textContent = "";
    kwBox.textContent = "";
    $("[data-ats-more]").hidden = empty;
    if (empty) return;
    (r.tips.length ? r.tips : ["Nothing big is missing. Read it once more for spelling, and tailor it to each job."]).forEach(function (t) { tipList.appendChild(el("li", "", t)); });
    r.parts.forEach(function (p) {
      var li = el("li");
      li.appendChild(el("span", "", p.name));
      li.appendChild(el("b", "", p.note ? p.note + (p.max ? " (" + p.max + ")" : "") : p.max ? p.got + "/" + p.max : "\u2212" + Math.abs(p.got)));
      partList.appendChild(li);
    });
    if (r.have.length + r.missing.length) {
      if (r.missing.length) kwBox.appendChild(chips("Missing from your CV", r.missing, "ats-miss"));
      if (r.have.length) kwBox.appendChild(chips("Already in your CV", r.have, "ats-have"));
    } else if (jobText) kwBox.appendChild(el("p", "hint", "Paste the full job description so we can find its keywords."));
  }
  var timer;
  function later() { clearTimeout(timer); timer = setTimeout(paint, 80); }

  // A file that cannot be read must not leave an earlier file's score on screen.
  function refuse(why) { uploaded = null; paint(); msg.textContent = why; }
  function check(name, text) {
    if (tokens(text).length < 20) {
      refuse("We could not read enough text from this. If the PDF is a scan or a picture, recruiting software cannot read it either: save it again from Word or a CV builder. In the print window choose \u201cSave as PDF\u201d, not \u201cMicrosoft Print to PDF\u201d.");
      return;
    }
    uploaded = { name: name, text: text };
    $("[data-ats-more]").open = true;
    msg.textContent = "Done. The score above is for " + (name === "the text you pasted" ? name : "this file") + ". It was read on your device and not uploaded.";
    paint();
    box.querySelector(".ats-head").scrollIntoView({ block: "start" });
  }

  // On a phone the advice starts folded, so the form stays near the top.
  if (window.matchMedia && window.matchMedia("(max-width: 720px)").matches) $("[data-ats-more]").open = false;
  [["cv-email", emailState], ["cv-phone", phoneState], ["cv-link", linkState]].forEach(function (x) {
    var field = document.getElementById(x[0]);
    if (field) field.addEventListener("input", function () { if (x[1](field.value.trim()) !== "bad") flag(x[0], ""); });
  });
  root.addEventListener("cv:draw", function (e) { typed = { d: e.detail.data, theme: e.detail.theme }; later(); });
  jd.value = load(JD_KEY);
  // Say so while the new score is being worked out.
  var form = root.querySelector("[data-cv-form]");
  if (form) form.addEventListener("input", function () { if (chip) chip.textContent = "ATS score: updating\u2026"; });
  // The floating helper steps aside while the builder is on screen, so it never covers a field.
  if (window.IntersectionObserver) new IntersectionObserver(function (seen) { document.body.classList.toggle("cv-builder-in-view", seen[0].isIntersecting); }).observe(root);
  jd.addEventListener("input", function () { keep(JD_KEY, jd.value); later(); });
  fileInput.addEventListener("change", function () {
    var f = fileInput.files && fileInput.files[0];
    fileInput.value = "";
    if (!f) return;
    var kind = /\.pdf$/i.test(f.name) ? "pdf" : /\.docx$/i.test(f.name) ? "docx" : /\.txt$/i.test(f.name) ? "txt" : "";
    if (!kind) { refuse("Please choose a PDF, a Word file (.docx) or a text file."); return; }
    if (f.size > MAX_FILE) { refuse("That file is larger than 5 MB. A CV is usually much smaller."); return; }
    msg.textContent = "Reading your file\u2026";
    var read = kind === "txt" ? f.text() : f.arrayBuffer().then(kind === "pdf" ? pdfText : docxText);
    read.then(function (text) { check(f.name, text); }).catch(function () {
      refuse("We could not open this file. It may be damaged or password protected. You can paste the text of your CV instead.");
    });
  });
  $("[data-ats-check]").addEventListener("click", function () {
    if (!paste.value.trim()) { msg.textContent = "Paste the text of your CV first."; return; }
    check("the text you pasted", paste.value);
  });
  back.addEventListener("click", function () { uploaded = null; msg.textContent = ""; paint(); });
  if (chip) chip.addEventListener("click", function () { $("[data-ats-more]").open = true; box.scrollIntoView({ block: "start" }); });
})();
