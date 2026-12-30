/* Scholar Career CV builder. Runs only on /cv-builder. Everything stays in this browser: the draft, the chosen
   theme and the (resized) photo are kept in localStorage and never sent anywhere.

   One renderer builds the same semantic HTML for every theme (name, contact, sections, entries); the layout
   and look of each theme come from static/css/cv-themes.css, where every rule is scoped under .cvt-<id>. */
(function () {
  "use strict";

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } },
    del: function (k) { try { localStorage.removeItem(k); } catch (e) { /* storage unavailable */ } }
  };

  var DRAFT_KEY = "cs_cv_draft";
  var THEME_KEY = "cs_cv_theme";
  var PAPER_W = 793.7;          /* 210 mm in CSS pixels */
  var PAGE_H = 1122.5;          /* 297 mm in CSS pixels */

  var LABELS = {
    profile: "Profile", experience: "Experience", education: "Education", projects: "Projects",
    pubs: "Publications and presentations", awards: "Awards and scholarships", certs: "Certifications",
    skills: "Skills", langs: "Languages", refs: "Referees", contact: "Contact"
  };

  /* Layout of each theme: which sections go in the main column and which in the side column (or below it),
     whether a photo is shown, how skills are drawn, and any headings that differ from LABELS. */
  var ALL_MAIN = ["profile", "experience", "education", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"];
  var THEMES = {
    corporate: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs", "awards"], side: ["skills", "certs", "langs", "refs"],
      labels: { profile: "Professional Profile", experience: "Professional Experience" } },
    minimal: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    creative: { arrange: "stack", photo: true, skills: "chips",
      main: ["profile", "experience", "projects", "education", "pubs"], side: ["skills", "langs", "certs", "awards", "refs"],
      labels: { profile: "About me", skills: "Skills and tools", awards: "Awards" } },
    executive: { arrange: "stack", photo: true, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs"], side: ["skills", "awards", "certs", "langs", "refs"],
      labels: { profile: "Executive profile", experience: "Professional experience", skills: "Core competencies" } },
    tech: { arrange: "stack", photo: true, skills: "chips",
      main: ["profile", "experience", "projects", "education", "pubs", "awards"], side: ["skills", "certs", "langs", "refs"],
      labels: { profile: "About", skills: "Technical skills", langs: "Spoken languages", projects: "Projects" } },
    blue: { arrange: "stack", photo: true, skills: "chips",
      main: ["profile", "experience", "education", "projects", "pubs", "awards"], side: ["skills", "langs", "certs", "refs"],
      labels: { profile: "Profile" } },
    classic: { arrange: "stack", photo: true, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    sidebar: { arrange: "sidebar", photo: true, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs", "refs"], side: ["contact", "skills", "langs", "certs", "awards"],
      labels: { profile: "About me" } },
    ats: { arrange: "stack", photo: false, skills: "list", plain: true,
      main: ["profile", "experience", "education", "skills", "projects", "certs", "pubs", "awards", "langs", "refs"], side: [],
      labels: { profile: "Professional Summary", experience: "Work Experience", pubs: "Publications", awards: "Awards", refs: "References" } },
    european: { arrange: "stack", photo: true, skills: "list",
      main: ["profile", "experience", "education", "projects", "skills", "langs", "certs", "pubs", "awards", "refs"], side: [],
      labels: { profile: "About me", experience: "Work experience", skills: "Skills", refs: "References" } },
    nordic: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    harbour: { arrange: "stack", photo: true, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    emerald: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    plum: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    crimson: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    sandstone: { arrange: "stack", photo: true, skills: "chips",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    midnight: { arrange: "stack", photo: true, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    coral: { arrange: "stack", photo: true, skills: "chips",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    tealrail: { arrange: "stack", photo: false, skills: "chips",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    indigo: { arrange: "stack", photo: true, skills: "chips",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    amber: { arrange: "stack", photo: true, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    royal: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    graphite: { arrange: "stack", photo: false, skills: "chips",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    ocean: { arrange: "stack", photo: true, skills: "chips",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    rose: { arrange: "stack", photo: true, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    inkline: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} },
    sage: { arrange: "sidebar", photo: true, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs", "awards", "refs"], side: ["contact", "skills", "langs", "certs"],
      labels: {} },
    cobalt: { arrange: "sidebar", photo: true, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs", "awards", "refs"], side: ["contact", "skills", "langs", "certs"],
      labels: {} },
    burgundy: { arrange: "sidebar", photo: true, skills: "list",
      main: ["profile", "experience", "education", "projects", "pubs", "awards", "refs"], side: ["contact", "skills", "langs", "certs"],
      labels: {} },
    aurora: { arrange: "sidebar", photo: true, skills: "chips",
      main: ["profile", "experience", "education", "projects", "pubs", "awards", "refs"], side: ["contact", "skills", "langs", "certs"],
      labels: {} },
    profilenavy: { arrange: "sidebar", identSide: true, photo: true, bars: true, skills: "list", face: "/static/img/cv-sample.svg",
      main: ["contact", "profile", "experience", "education", "projects", "pubs", "awards", "refs"], side: ["skills", "langs", "certs"],
      labels: { contact: "Contact me", profile: "About me", experience: "Work experience" } },
    profileteal: { arrange: "sidebar", identSide: true, photo: true, bars: true, skills: "list", face: "/static/img/cv-sample-2.svg",
      main: ["contact", "profile", "experience", "education", "projects", "pubs", "awards", "refs"], side: ["skills", "langs", "certs"],
      labels: { contact: "Contact me", profile: "About me", experience: "Work experience" } },
    academic: { arrange: "stack", photo: false, skills: "list",
      main: ["profile", "education", "experience", "projects", "pubs", "awards", "certs", "skills", "langs", "refs"], side: [],
      labels: {} }
  };

  /* A made-up example person, shown in the theme previews and while the CV has no name yet. Never saved, never printed, never the user's CV. */
  var SAMPLE = {
    name: "Alex Morgan", title: "Master's Applicant, Environmental Science", photo: "__sample__",
    email: "alex.morgan@example.com", phone: "+00 000 000 0000", city: "City, Country", link: "example.com/alexmorgan",
    summary: "Environmental science graduate with laboratory experience, applying for a funded master's programme.",
    education: [{ a: "BSc Environmental Science", b: "Example University", c: "2021 \u2013 2025", d: "Result: 3.7 / 4.0. Final project on river water quality." }],
    experience: [
      { a: "Research Assistant", b: "Example Water Laboratory", c: "2025 \u2013 Present", d: "- Collect and test water samples every week\n- Keep the results database and prepare monthly charts" },
      { a: "Teaching Assistant", b: "Example University", c: "2024 \u2013 2025", d: "" }],
    projects: [],
    skills: "Data: Excel, R, Python\nLaboratory: water testing, microscopy", certs: "", langs: "English (IELTS 7.0)\nFrench (basic)",
    pubs: "", awards: "Dean's merit award, 2024", refs: ""
  };

  function el(tag, text, cls) {
    var e = document.createElement(tag);
    if (text) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  }
  function lines(v) { return (v || "").split("\n").map(function (s) { return s.trim(); }).filter(Boolean); }

  /* ------------------------------------------------------------ building the CV */

  function descNode(text) {
    var ls = lines(text);
    if (!ls.length) return null;
    var box = el("div", null, "cv-e-desc"), ul = null;
    var marked = ls.some(function (l) { return /^[-•*–]\s+/.test(l); });
    ls.forEach(function (l) {
      var m = /^[-•*–]\s+(.*)$/.exec(l) || (!marked && ls.length > 1 ? [l, l] : null);     /* several plain lines are a list */
      if (m) {
        if (!ul) { ul = el("ul", null, "cv-bul"); box.appendChild(ul); }
        ul.appendChild(el("li", m[1]));
      } else {
        ul = null;
        box.appendChild(el("p", l));
      }
    });
    return box;
  }

  function entryNode(o) {
    var e = el("div", null, "cv-item" + (o.c ? "" : " no-date")), h = el("div", null, "cv-e-head");
    if (o.a) h.appendChild(el("span", o.a, "cv-e-title"));
    if (o.c) h.appendChild(el("span", o.c, "cv-e-date"));
    if (h.firstChild) e.appendChild(h);
    if (o.b) e.appendChild(el("div", o.b, "cv-e-org"));
    var desc = descNode(o.d);
    if (desc) e.appendChild(desc);
    return e;
  }

  function listNode(text, cls) {
    var ls = lines(text);
    if (!ls.length) return null;
    var ul = el("ul", null, "cv-list " + (cls || ""));
    ls.forEach(function (l) { ul.appendChild(el("li", l)); });
    return ul;
  }

  function skillsNode(text, cfg) {
    var ls = lines(text);
    if (!ls.length) return null;
    var chips = cfg.skills === "chips" && !cfg.plain;
    var ul = el("ul", null, "cv-list cv-skills" + (chips ? " as-chips" : ""));
    ls.forEach(function (l) {
      var m = /^([^:]{2,40}):\s*(.+)$/.exec(l);
      if (m && /^\/\//.test(m[2])) m = null;           /* a web address, not "Group: items" */
      var li = el("li"), lv = cfg.bars && /^(.*?)[\s:\u2013-]+(\d{1,3})\s*%$/.exec(l);
      if (lv && lv[1] && +lv[2] <= 100) {                /* "Excel 80%": the level is the person's own number */
        li.className = "has-bar";
        li.appendChild(el("span", lv[1], "cv-bar-n")); li.appendChild(el("span", lv[2] + "%", "cv-bar-v"));
        var bar = el("span", null, "cv-bar"), fillEl = el("span", null, "cv-bar-f");
        fillEl.style.width = lv[2] + "%"; bar.appendChild(fillEl); li.appendChild(bar);
      } else if (chips) {
        if (m) li.appendChild(el("b", m[1].trim(), "cv-sg-k"));
        var wrap = el("span", null, "cv-sg-v");
        (m ? m[2] : l).split(/[,;|]/).map(function (s) { return s.trim(); }).filter(Boolean)
          .forEach(function (it) { wrap.appendChild(el("span", it, "chip")); });
        li.appendChild(wrap);
      } else if (m && !cfg.plain) {
        li.appendChild(el("b", m[1].trim() + ": ", "cv-sg-k"));
        li.appendChild(document.createTextNode(m[2].trim()));
      } else {
        li.textContent = l;
      }
      ul.appendChild(li);
    });
    return ul;
  }

  function langsNode(text, cfg) {
    var ls = lines(text);
    if (!ls.length) return null;
    var ul = el("ul", null, "cv-list cv-langs");
    ls.forEach(function (l) {
      var li = el("li"), m = /^(.+?)\s*\((.+)\)\s*$/.exec(l);
      if (m && !cfg.plain) { li.appendChild(el("span", m[1], "cv-l-n")); li.appendChild(el("span", m[2], "cv-l-v")); }
      else li.textContent = l;
      ul.appendChild(li);
    });
    return ul;
  }

  function contactItems(d) {
    return [["Email", d.email], ["Phone", d.phone], ["Location", d.city], ["Profile", d.link]].filter(function (p) { return p[1]; });
  }
  function contactNode(d) {
    var items = contactItems(d);
    if (!items.length) return null;
    var ul = el("ul", null, "cv-contact");
    items.forEach(function (p) {
      var li = el("li"); li.appendChild(el("span", p[0], "k")); li.appendChild(el("span", p[1], "v")); ul.appendChild(li);
    });
    return ul;
  }

  function sectionNode(key, d, cfg) {
    var body = null;
    if (key === "profile") {
      var ps = lines(d.summary);
      if (ps.length) { body = el("div", null, "cv-body"); ps.forEach(function (p) { body.appendChild(el("p", p, "cv-p")); }); }
    } else if (key === "experience" || key === "education" || key === "projects") {
      var list = d[key] || [];
      if (list.length) { body = el("div", null, "cv-body"); list.forEach(function (o) { body.appendChild(entryNode(o)); }); }
    } else if (key === "contact") {
      var c = contactNode(d);
      if (c) { body = el("div", null, "cv-body"); body.appendChild(c); }
    } else {
      var n = key === "skills" ? skillsNode(d.skills, cfg) : key === "langs" ? langsNode(d.langs, cfg) : listNode(d[key]);
      if (n) { body = el("div", null, "cv-body"); body.appendChild(n); }
    }
    if (!body) return null;
    var sec = el("section", null, "cv-sec cv-sec-" + key);
    sec.appendChild(el("h3", (cfg.labels && cfg.labels[key]) || LABELS[key], "cv-h"));
    sec.appendChild(body);
    return sec;
  }

  function photoNode(d, cfg) {
    if (!cfg.photo || !d.photo) return null;
    var box = el("div", null, "cv-photo");
    var img = document.createElement("img");
    img.src = d.photo === "__sample__" ? (cfg.face || "/static/img/cv-sample.svg") : d.photo; img.alt = ""; img.width = 160; img.height = 160;
    box.appendChild(img);
    return box;
  }

  function identNode(d) {
    var id = el("div", null, "cv-id");
    id.appendChild(el("h2", d.name || "Your name", "cv-name"));
    if (d.title) id.appendChild(el("p", d.title, "cv-title"));
    return id;
  }

  function build(d, id) {
    var cfg = THEMES[id] || THEMES.corporate;
    if (d === SAMPLE && cfg.bars) d = Object.assign({}, SAMPLE, { skills: "Excel 90%\nR 70%\nPython 65%\nWater testing 85%\nReport writing 80%" });
    var root = el("div", null, "cvt cvt-" + id);
    var page = el("div", null, "cv-page");
    var photo = photoNode(d, cfg), ident = identNode(d), contact = contactNode(d);
    var main = el("div", null, "cv-main"), side = el("aside", null, "cv-side");

    function fill(target, keys) {
      keys.forEach(function (k) { var s = sectionNode(k, d, cfg); if (s) target.appendChild(s); });
    }

    if (cfg.arrange === "sidebar") {
      if (photo) side.appendChild(photo);
      if (!cfg.identSide) fill(side, cfg.side);
      (cfg.identSide ? side : main).appendChild(ident);
      if (cfg.identSide) { var block = el("div", null, "cv-panel"); fill(block, cfg.side); if (block.firstChild) side.appendChild(block); side.insertBefore(ident, block.parentNode ? block : null); }
      fill(main, cfg.main);
    } else {
      var head = el("header", null, "cv-head" + (photo ? " has-photo" : ""));
      if (photo) head.appendChild(photo);
      head.appendChild(ident);
      if (contact) head.appendChild(contact);
      page.appendChild(head);
      fill(main, cfg.main);
      fill(side, cfg.side);
    }

    var cols = el("div", null, "cv-cols"), grid = el("div", null, "cv-grid");
    grid.appendChild(main);
    if (side.firstChild) grid.appendChild(side);
    else grid.classList.add("no-side");
    cols.appendChild(grid);
    page.appendChild(cols);
    root.appendChild(page);
    return root;
  }

  /* Whether a theme really puts two columns side by side, measured from the example laid out off screen: the layout names
     do not tell, because some "stack" themes are drawn as two columns by their stylesheet. */
  var columnCache = {};
  function twoColumns(id) {
    if (id in columnCache) return columnCache[id];
    var probe = el("div", null, "cv-paper mini");
    probe.style.cssText = "position:absolute;left:-10000px;top:0;visibility:hidden";
    probe.appendChild(build(SAMPLE, id));
    document.body.appendChild(probe);
    var main = $(".cv-main", probe), side = $(".cv-side", probe), beside = false;
    if (main && side) {
      var m = main.getBoundingClientRect(), s = side.getBoundingClientRect();
      beside = s.width > 0 && (s.left >= m.right - 2 || s.right <= m.left + 2);
    }
    probe.remove();
    columnCache[id] = beside;
    return beside;
  }

  function hasContent(d) {
    return !!(d.name || d.title || d.email || d.phone || d.city || d.link || d.summary || d.photo ||
      d.skills || d.certs || d.langs || d.pubs || d.awards || d.refs ||
      (d.education || []).length || (d.experience || []).length || (d.projects || []).length);
  }

  /* ------------------------------------------------------------ the builder page */

  function init() {
    var root = $("[data-cv]");
    if (!root) return;
    var form = $("[data-cv-form]", root), paper = $("[data-preview]", root), frame = $("[data-frame]", root);
    var status = $("[data-cv-status]"), pagesLabel = $("[data-pages]", root);
    var dialog = $("[data-theme-dialog]"), browser = $("[data-theme-browser]"), nameLabels = $$("[data-theme-name]");
    var defaultTheme = root.getAttribute("data-default-theme") || "corporate";
    var theme = store.get(THEME_KEY, defaultTheme);
    if (!THEMES[theme]) theme = defaultTheme;
    var data = store.get(DRAFT_KEY, {});
    /* One profile for the whole site: an empty CV starts from what the student already told Discover (cs_profile). Nothing is invented: only name-free facts. */
    (function prefill() {
      if (Object.keys(data).some(function (k) { return data[k] && (typeof data[k] === "string" ? data[k] : data[k].length); })) return;   /* never overwrite a draft */
      var p = store.get("cs_profile", null);
      if (!p || typeof p !== "object") return;
      var LV = { bachelors: "Bachelor's degree", masters: "Master's degree", phd: "PhD", intermediate: "Intermediate", school: "School" };
      var edu = {};
      if (p.institution) edu.b = p.institution;
      if (p.completed && LV[p.completed]) edu.a = LV[p.completed] + ((p.subjects && p.subjects[0]) ? ", " + p.subjects[0] : "");
      if (p.graduation_year) edu.c = String(p.graduation_year);
      var res = [];
      if (p.grade != null && p.grade !== "" && p.grading_scale) res.push("Result: " + p.grade + " (" + String(p.grading_scale).toUpperCase() + ")");
      if (res.length) edu.d = res.join(". ");
      if (Object.keys(edu).length) data.education = [edu];
      var skills = [].concat(p.subjects || [], p.research_interests || []).filter(Boolean);
      if (skills.length) data.skills = skills.join("\n");
      if (p.ielts_status === "have" && p.ielts_score) data.langs = "English (IELTS " + p.ielts_score + ")";
      else if (p.toefl_status === "have" && p.toefl_score) data.langs = "English (TOEFL " + p.toefl_score + ")";
      data.__prefilled = true;
    })();
    var photo = typeof data.photo === "string" ? data.photo : "";

    form.addEventListener("submit", function (e) { e.preventDefault(); });

    /* repeatable entries: education, experience, projects (unchanged behaviour) */
    $$("[data-list]", root).forEach(function (fs) {
      var key = fs.getAttribute("data-list"), items = $("[data-items]", fs), tpl = $("template", fs);
      function add(values) {
        var node = tpl.content.firstElementChild.cloneNode(true);
        $$("[data-f]", node).forEach(function (el2, i) {
          var id = key + "-" + Date.now() + "-" + Math.random().toString(36).slice(2, 6) + "-" + i;
          el2.id = id;
          var lab = el2.parentNode.querySelector("label"); if (lab) lab.setAttribute("for", id);
          el2.value = (values && values[el2.getAttribute("data-f")]) || "";
        });
        $("[data-remove]", node).addEventListener("click", function () { node.remove(); save(); });
        items.appendChild(node);
      }
      (data[key] && data[key].length ? data[key] : [null]).forEach(add);
      $("[data-add]", fs).addEventListener("click", function () { add(null); var last = items.lastElementChild; if (last) $("input", last).focus(); });
    });
    $$("[data-k]", form).forEach(function (el2) { el2.value = data[el2.getAttribute("data-k")] || ""; });

    function collect() {
      var d = {};
      $$("[data-k]", form).forEach(function (el2) { d[el2.getAttribute("data-k")] = el2.value.trim(); });
      $$("[data-list]", root).forEach(function (fs) {
        d[fs.getAttribute("data-list")] = $$(".cv-entry", fs).map(function (en) {
          var o = {}; $$("[data-f]", en).forEach(function (el2) { o[el2.getAttribute("data-f")] = el2.value.trim(); }); return o;
        }).filter(function (o) { return o.a || o.b || o.c || o.d; });
      });
      d.photo = photo;
      return d;
    }

    /* scaling: the sheet is always a real A4 width and is scaled to fit its column */
    var zoom = 1, pageBreak = $("[data-break]", root), scroller = frame.parentNode;
    function fit(sheet, box) {
      var s = Math.min(1, scroller.clientWidth / PAPER_W) * zoom;
      box.style.width = zoom !== 1 ? Math.ceil(PAPER_W * s) + "px" : "";
      sheet.style.transform = s !== 1 ? "scale(" + s + ")" : "none";
      box.style.height = Math.ceil(sheet.offsetHeight * s) + "px";
      return s;
    }
    function updatePages() {
      /* The sheet is at least one page tall, so measure the real content: header + columns + their padding. */
      var cols = $(".cv-cols", paper), grid = $(".cv-grid", paper), head = $(".cv-head", paper);
      if (!pagesLabel) return;
      if (!cols || !grid) { pagesLabel.textContent = "1 page"; if (pageBreak) pageBreak.hidden = true; return; }
      var cs = getComputedStyle(cols);
      var h = (head ? head.offsetHeight : 0) + grid.offsetHeight + parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom);
      pagesLabel.textContent = h <= PAGE_H - 6 ? "fits on 1 page" : "continues on page 2 or more";
      if (pageBreak) {
        pageBreak.hidden = h <= PAGE_H - 6;
        pageBreak.style.top = Math.round(PAGE_H * Math.min(1, scroller.clientWidth / PAPER_W) * zoom) + "px";
      }
    }
    function refit() { fit(paper, frame); updatePages(); }
    var zoomValue = $("[data-zoom-value]", root);
    $$("[data-zoom]", root).forEach(function (b) {
      b.addEventListener("click", function () {
        zoom = Math.min(2, Math.max(0.5, zoom + 0.25 * +b.getAttribute("data-zoom")));
        zoomValue.textContent = Math.round(zoom * 100) + "%";
        refit();
      });
    });

    /* While there is no name yet, the preview shows the filled example, clearly labelled; typing switches to the user's own CV. */
    var example = !(data.name || "").trim();
    var exNote = $("[data-example-note]", root), exBtn = $("[data-example-toggle]", root);
    function draw(d) {
      var cfg = THEMES[theme];
      root.dispatchEvent(new CustomEvent("cv:draw", { detail: { data: d, theme: { id: theme, photo: cfg.photo && !!d.photo, sidebar: twoColumns(theme) } } }));
      paper.textContent = "";
      if (exNote) exNote.hidden = !example;
      if (exBtn) { exBtn.textContent = example ? "Show my CV" : "See a filled example"; exBtn.hidden = example && !hasContent(d); }
      if (example) {
        paper.appendChild(build(SAMPLE, theme));
      } else if (!hasContent(d)) {
        paper.appendChild(el("p", "Your CV preview will appear here as you type.", "cv-empty"));
      } else {
        paper.appendChild(build(d, theme));
      }
      refit();
    }

    var saveFailed = false;
    function save() {
      var d = collect();
      saveFailed = !store.set(DRAFT_KEY, d);
      if (status) status.classList.toggle("is-bad", saveFailed);
      draw(d);
      if (status) status.textContent = saveFailed ? "Could not save on this device (storage is full or blocked). Your CV is still shown here." : "Autosaved just now";
    }
    var timer;
    form.addEventListener("input", function (e) {
      if (e.target && e.target.type === "file") return;     /* the photo has its own handler and messages */
      example = false;
      clearTimeout(timer); timer = setTimeout(save, 250);
    });

    /* ---- photo */
    var photoInput = $("[data-photo-input]", form), photoPrev = $("[data-photo-prev]", form), photoBtn = $("[data-photo-btn]", form);
    var photoRemove = $("[data-photo-remove]", form), photoHint = $("[data-photo-hint]", form);
    var DEFAULT_HINT = "JPG, PNG or WebP. It is resized on your device and never uploaded.";
    function photoUI() {
      photoPrev.textContent = "";
      if (photo) {
        var im = document.createElement("img"); im.src = photo; im.alt = ""; photoPrev.appendChild(im);
      } else {
        photoPrev.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-image"/></svg>';
      }
      photoRemove.hidden = !photo;
      photoBtn.textContent = photo ? "Change photo" : "Choose photo";
      if (photo && !THEMES[theme].photo) photoHint.textContent = "Saved, but the selected theme does not show a photo. Try Creative Studio, Executive Gold, Blue Horizon, Elegant Classic, Modern Sidebar, Tech Modern or European Pro.";
      else photoHint.textContent = photo ? "Shown in this theme. Resized on your device, never uploaded." : DEFAULT_HINT;
    }
    function shrink(file) {
      return new Promise(function (resolve, reject) {
        if (!/^image\/(jpeg|png|webp)$/.test(file.type)) { reject(new Error("Choose a JPG, PNG or WebP image.")); return; }
        if (file.size > 12 * 1024 * 1024) { reject(new Error("That image is too large. Choose one under 12 MB.")); return; }
        var fr = new FileReader();
        fr.onerror = function () { reject(new Error("The image could not be read.")); };
        fr.onload = function () {
          var im = new Image();
          im.onerror = function () { reject(new Error("The image could not be opened.")); };
          im.onload = function () {
            var side = Math.min(im.naturalWidth, im.naturalHeight), out = 480;
            var cv = document.createElement("canvas"); cv.width = out; cv.height = out;
            var cx = cv.getContext("2d");
            cx.fillStyle = "#fff"; cx.fillRect(0, 0, out, out);
            cx.drawImage(im, (im.naturalWidth - side) / 2, (im.naturalHeight - side) / 2, side, side, 0, 0, out, out);
            resolve(cv.toDataURL("image/jpeg", 0.86));
          };
          im.src = fr.result;
        };
        fr.readAsDataURL(file);
      });
    }
    photoInput.addEventListener("change", function () {
      var f = photoInput.files && photoInput.files[0];
      if (!f) return;
      shrink(f).then(function (url) { example = false; photo = url; photoUI(); save(); })
        .catch(function (err) { status.textContent = err.message; photoHint.textContent = err.message; })
        .then(function () { photoInput.value = ""; });
    });
    photoRemove.addEventListener("click", function () { photo = ""; photoUI(); save(); });

    /* ---- theme gallery */
    var cards = $$("[data-theme-card]", dialog), thumbsBuilt = false;
    function themeName(id) { var c = $('[data-theme-card="' + id + '"]'); return c ? c.getAttribute("data-name") : id; }
    function markCards() {
      cards.forEach(function (c) {
        var on = c.getAttribute("data-theme-card") === theme;
        c.classList.toggle("is-selected", on);
        var b = $("[data-pick]", c);
        b.setAttribute("aria-pressed", String(on));
        $("[data-pick-text]", b).textContent = on ? "Selected" : "Apply Theme";
        b.classList.toggle("btn-primary", on); b.classList.toggle("btn-ghost", !on);
      });
      nameLabels.forEach(function (l) { l.textContent = themeName(theme); });
    }
    function noteThemes() {          /* what recruiting software makes of each layout, before the student picks it */
      cards.forEach(function (c) {
        var id = c.getAttribute("data-theme-card"), cfg = THEMES[id], info = $(".theme-info", c);
        if (!cfg || !info || $(".theme-ats", info)) return;
        var wide = id !== "ats" && twoColumns(id);
        var note = id === "ats" ? "ATS: safest choice" : wide ? "ATS: side column may be misread" : cfg.photo ? "ATS: good without a photo" : "ATS: reads well";
        info.appendChild(el("p", note, "theme-ats" + (wide ? " warn" : "")));
      });
    }
    function buildThumbs() {
      cards.forEach(function (c) {
        var holder = $("[data-thumb]", c), id = c.getAttribute("data-theme-card");
        holder.textContent = "";
        var sheet = el("div", null, "cv-paper mini");
        sheet.appendChild(build(SAMPLE, id));
        holder.appendChild(sheet);
      });
      thumbsBuilt = true;
      fitThumbs();
    }
    function fitThumbs() {
      cards.forEach(function (c) {
        var holder = $("[data-thumb]", c), sheet = $(".cv-paper", holder);
        if (!sheet || !holder.clientWidth) return;
        sheet.style.transform = "scale(" + (holder.clientWidth / PAPER_W) + ")";
      });
    }
    /* the little theme selector: the one before, the current one and the next */
    var order = cards.map(function (c2) { return c2.getAttribute("data-theme-card"); }), minis = $$("[data-mini]", root);
    function neighbour(step) { return order[(order.indexOf(theme) + step + order.length) % order.length]; }
    function drawMinis() {
      minis.forEach(function (b) {
        var id = neighbour(+b.getAttribute("data-mini"));
        b.textContent = "";
        b.setAttribute("aria-label", (id === theme ? "Current theme: " : "Use theme: ") + themeName(id));
        b.setAttribute("data-id", id);
        var sheet = el("div", null, "cv-paper mini");
        sheet.setAttribute("aria-hidden", "true");
        sheet.appendChild(build(SAMPLE, id));
        b.appendChild(sheet);
        if (b.clientWidth) sheet.style.transform = "scale(" + (b.clientWidth / PAPER_W) + ")";
      });
    }
    minis.forEach(function (b) { b.addEventListener("click", function () { setTheme(b.getAttribute("data-id")); }); });
    $$("[data-theme-step]", root).forEach(function (b) { b.addEventListener("click", function () { setTheme(neighbour(+b.getAttribute("data-theme-step"))); }); });
    function setTheme(id) {
      if (!THEMES[id]) return;
      theme = id;
      document.documentElement.setAttribute("data-cv-theme", id);
      store.set(THEME_KEY, id);
      markCards(); photoUI(); draw(collect()); drawMinis();
      if (status) status.textContent = "Theme changed to " + themeName(id) + ".";
    }
    function openDialog() {
      noteThemes();
      buildThumbs();
      if (dialog.showModal) dialog.showModal(); else dialog.setAttribute("open", "");
      fitThumbs();
      var sel = $(".theme-card.is-selected [data-pick]", dialog); if (sel) sel.focus();
    }
    function closeDialog() { if (dialog.close) dialog.close(); else dialog.removeAttribute("open"); }
    $$("[data-open-themes]").forEach(function (b) { b.addEventListener("click", openDialog); });
    $$("[data-close-themes]", dialog).forEach(function (b) { b.addEventListener("click", closeDialog); });
    dialog.addEventListener("click", function (e) { if (e.target === dialog) closeDialog(); });   /* click on the backdrop */
    var view = $("[data-theme-view]"), viewFrame = $("[data-view-frame]", view), viewing = "";
    function fitView() {
      var sheet = $(".cv-paper", viewFrame);
      if (!sheet || !viewFrame.clientWidth) return;
      var s = Math.min(1, viewFrame.clientWidth / PAPER_W);
      sheet.style.transform = "scale(" + s + ")";
      viewFrame.style.height = Math.ceil(sheet.offsetHeight * s) + "px";
    }
    function openView(id) {
      var mine = collect();
      viewing = id;
      $("[data-view-name]", view).textContent = themeName(id);
      viewFrame.textContent = "";
      var sheet = el("div", null, "cv-paper mini");
      sheet.appendChild(build(hasContent(mine) && mine.name ? mine : SAMPLE, id));
      viewFrame.appendChild(sheet);
      if (view.showModal) view.showModal(); else view.setAttribute("open", "");
      fitView();
    }
    function closeView() { if (view.close) view.close(); else view.removeAttribute("open"); }
    $$("[data-view-close]", view).forEach(function (b) { b.addEventListener("click", closeView); });
    $("[data-view-apply]", view).addEventListener("click", function () { setTheme(viewing); closeView(); closeDialog(); });
    cards.forEach(function (c) {
      var id = c.getAttribute("data-theme-card");
      $("[data-pick]", c).addEventListener("click", function () { setTheme(id); closeDialog(); });
      $("[data-view-theme]", c).addEventListener("click", function () { openView(id); });
      $("[data-thumb]", c).addEventListener("click", function () { openView(id); });
    });
    var search = $("[data-theme-search]", browser), cats = $$("[data-cat]", browser), group = "";
    function filterThemes() {
      var q = search.value.trim().toLowerCase(), shown = 0;
      cards.forEach(function (c) {
        var on = (!group || c.getAttribute("data-group") === group) && (!q || $(".theme-info", c).textContent.toLowerCase().indexOf(q) >= 0);
        c.hidden = !on;
        if (on) shown++;
      });
      $("[data-theme-none]", browser).hidden = shown > 0;
      fitThumbs();
    }
    search.addEventListener("input", filterThemes);
    cats.forEach(function (b) {
      b.addEventListener("click", function () {
        group = b.getAttribute("data-cat");
        cats.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
        filterThemes();
      });
    });
    var ready = $("[data-ready-dialog]");
    function closeReady() { if (ready.close) ready.close(); else ready.removeAttribute("open"); }
    document.addEventListener("cv:finish", function () {
      var d = collect(), missing = [!d.name && "your name", !d.email && "your email"].filter(Boolean);
      ready.classList.toggle("is-missing", !!missing.length);
      $("[data-ready-title]", ready).textContent = missing.length ? "Almost ready" : "Your CV is ready";
      $("[data-ready-text]", ready).textContent = missing.length ? "Add " + missing.join(" and ") + " before you send it. You can still download it now."
        : "Download it as a PDF, and read it once more before you send it.";
      if (ready.showModal) ready.showModal(); else ready.setAttribute("open", "");
    });
    $$("[data-ready-close]", ready).forEach(function (b) { b.addEventListener("click", closeReady); });
    $("[data-ready-theme]", ready).addEventListener("click", function () { closeReady(); openDialog(); });
    $("[data-ready-preview]", ready).addEventListener("click", function () { closeReady(); $("[data-preview-wide]").click(); });
    var help = $("[data-help-dialog]");
    $$("[data-help]").forEach(function (b) { b.addEventListener("click", function () { if (help.showModal) help.showModal(); else help.setAttribute("open", ""); }); });
    $$("[data-help-close]", help).forEach(function (b) { b.addEventListener("click", function () { if (help.close) help.close(); else help.removeAttribute("open"); }); });
    window.addEventListener("resize", function () { refit(); if (thumbsBuilt) fitThumbs(); drawMinis(); if (view.open) fitView(); });
    document.addEventListener("cv:templates", function () { noteThemes(); if (!thumbsBuilt) buildThumbs(); fitThumbs(); });
    if (window.ResizeObserver) {
      var seenWidth = 0;                                     // only a change of width changes the scale
      new ResizeObserver(function () { if (scroller.clientWidth !== seenWidth) { seenWidth = scroller.clientWidth; refit(); } }).observe(scroller);
    }

    /* ---- save as PDF (the browser's own print, so the text stays selectable) */
    var oldTitle = document.title;
    $$("[data-print]").forEach(function (b) { b.addEventListener("click", function () { closeReady(); window.print(); }); });
    if (exBtn) exBtn.addEventListener("click", function () { example = !example; draw(collect()); });
    var exampleBefore = false;
    window.addEventListener("beforeprint", function () {
      var d = collect();
      exampleBefore = example;
      if (example) { example = false; draw(d); }      /* the PDF is always the user's own CV */
      oldTitle = document.title;
      document.title = (d.name ? d.name + " - CV" : "CV");
    });
    window.addEventListener("afterprint", function () { document.title = oldTitle; if (exampleBefore) { example = true; draw(collect()); } });

    /* Two presses, in the same place. The button beside the status line must not grow or move between them, or the second press of a
       mouse lands next to it: it keeps its size and only its short label changes. A double click counts as one press. */
    var clears = $$("[data-clear]"), clearTimer, askedAt = 0;
    function ask(on) {
      [status].concat(clears).forEach(function (x) { x.style.width = on ? x.getBoundingClientRect().width + "px" : ""; });
      status.classList.toggle("is-asking", on);
      status.textContent = on ? "Press again to delete it" : "Autosaves on this device";
      clears.forEach(function (x) {
        x.classList.toggle("is-confirm", on);
        $("[data-clear-text]", x).textContent = !on ? "Clear CV" : x.classList.contains("cvx-wide") ? "Press again to delete everything" : "Delete all?";
        if (on) x.setAttribute("aria-label", "Delete all? Press again to delete everything"); else x.removeAttribute("aria-label");
      });
    }
    clears.forEach(function (clear) {
      clear.addEventListener("click", function () {
        if (!clear.classList.contains("is-confirm")) {
          ask(true);
          askedAt = Date.now();
          clearTimer = setTimeout(function () { ask(false); }, 10000);
          return;
        }
        if (Date.now() - askedAt < 400) return;
        clearTimeout(clearTimer);
        store.del(DRAFT_KEY); store.del(THEME_KEY); store.del("cs_cv_jd"); store.del("cs_upload_jd"); location.reload();
      });
    });

    document.documentElement.setAttribute("data-cv-theme", theme);
    markCards(); photoUI(); draw(collect()); drawMinis();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { refit(); if (thumbsBuilt && dialog.open) fitThumbs(); });
  }

  if (document.readyState !== "loading") init(); else document.addEventListener("DOMContentLoaded", init);
})();
