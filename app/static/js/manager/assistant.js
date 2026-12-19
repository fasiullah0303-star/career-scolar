/* AI Assistant: insights computed from your records, plus a chat that is given a fact sheet built on the server. */
(function () {
  "use strict";
  var box = document.querySelector("[data-msgs]"), form = document.querySelector("[data-form]"), input = form.q, ins = document.querySelector("[data-sm-insights]"), sug = document.querySelector("[data-suggest]"), history = [], busy = false;
  var IDEAS = ["What should I do next?", "Which documents am I missing?", "Which deadline is closest?", "Explain my eligibility results", "Summarize my progress", "What can you help me with?"];
  sug.innerHTML = IDEAS.map(function (q) { return '<button class="sm-chip" type="button" data-q="' + SM.esc(q) + '">' + SM.esc(q) + "</button>"; }).join("");
  function addLinks(el, links) {
    if (!links || !links.length) return;
    var p = document.createElement("p"); p.className = "sm-msg-links";
    links.forEach(function (l) { var a = document.createElement("a"); a.href = l.href; a.textContent = l.label; p.appendChild(a); });
    el.appendChild(p);
  }
  function inline(parent, text) { text.split(/(\*\*[^*]+\*\*)/).forEach(function (part) { if (!part) return; if (/^\*\*[^*]+\*\*$/.test(part)) { var b = document.createElement("strong"); b.textContent = part.slice(2, -2); parent.appendChild(b); } else parent.appendChild(document.createTextNode(part)); }); }
  function mdInto(d, text) {   /* safe, minimal: **bold**, "- " lists and paragraphs; everything is plain text nodes */
    var list = null;
    String(text).split("\n").forEach(function (line) {
      var m = /^\s*(?:[-*]|\d+[.)])\s+(.*)/.exec(line);
      if (m) { if (!list) { list = document.createElement("ul"); d.appendChild(list); } var li = document.createElement("li"); inline(li, m[1]); list.appendChild(li); return; }
      list = null; if (!line.trim()) return;
      var p = document.createElement("p"); inline(p, line.replace(/^#{1,4}\s+/, "")); d.appendChild(p);
    });
  }
  function add(role, text, note) { var d = document.createElement("div"); d.className = "sm-msg " + (role === "user" ? "user" : "bot"); if (role === "user") d.textContent = text; else mdInto(d, text); if (note) { var s = document.createElement("small"); s.textContent = note; d.appendChild(s); } box.appendChild(d); box.scrollTop = box.scrollHeight; return d; }
  SM.get("assistant/insights").then(function (r) {
    var acts = r.next_actions.length ? '<ul class="sm-list">' + r.next_actions.map(function (a) { return '<li class="sm-row"><div>' + SM.esc(a.text) + "</div>" + (a.opportunity_id ? '<a class="btn btn-ghost btn-sm" href="/scholar-manager/opportunities/' + a.opportunity_id + '">Open</a>' : "") + "</li>"; }).join("") + "</ul>" : '<p class="sm-muted">Nothing needs attention right now.</p>';
    SM.render(ins, '<section class="sm-card"><div class="sm-card-head"><h2>' + SM.icon("bulb") + " Suggested next steps</h2></div>" + acts + "</section>");
    SM.render(ins, ins.innerHTML + '<section class="sm-card sm-can"><div class="sm-card-head"><h2>' + SM.icon("bulb") + " Scholar Manager Application Assistant</h2></div>" +
      '<div class="sm-grid2"><div><h3>I can</h3><ul class="sm-bullets">' + r.can.map(function (x) { return "<li>" + SM.esc(x) + "</li>"; }).join("") + '</ul></div><div><h3>I cannot</h3><ul class="sm-bullets">' + r.cannot.map(function (x) { return "<li>" + SM.esc(x) + "</li>"; }).join("") + "</ul></div></div>" +
      '<p class="sm-hint">I only use what is in your Scholar Manager records, and I will say so when something is not there.</p></section>');
    add("bot", "Hi! I am the Scholar Manager Application Assistant. Ask me about your requirements, eligibility results, checklist, deadlines or what to do next. I only use your own records.");
  }).catch(function (e) { SM.render(ins, SM.errorBox(e.message)); });
  function send(q) {
    if (busy || !q.trim()) return; busy = true; add("user", q); history.push({ role: "user", content: q }); input.value = "";
    var wait = add("bot", "Thinking…");
    SM.post("assistant/chat", { messages: history.slice(-8) }).then(function (r) {
      wait.remove(); history.push({ role: "assistant", content: r.reply }); addLinks(add("bot", r.reply, r.source === "records" ? "From your records" : "AI answer based on your records. Check details on the official page."), r.links);
    }).catch(function (e) { wait.remove(); history.pop(); add("bot", e.message || "Something went wrong. Please try again."); }).then(function () { busy = false; });
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); send(input.value); });
  sug.addEventListener("click", function (e) { var b = e.target.closest("[data-q]"); if (b) send(b.getAttribute("data-q")); });
})();
