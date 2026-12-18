/* AI Assistant: insights computed from your records, plus a chat that is given a fact sheet built on the server. */
(function () {
  "use strict";
  var box = document.querySelector("[data-msgs]"), form = document.querySelector("[data-form]"), input = form.q, ins = document.querySelector("[data-sm-insights]"), sug = document.querySelector("[data-suggest]"), history = [], busy = false;
  var IDEAS = ["What should I do first this week?", "Which documents am I missing?", "Which deadline is closest?", "Am I ready to apply anywhere?"];
  sug.innerHTML = IDEAS.map(function (q) { return '<button class="sm-chip" type="button" data-q="' + SM.esc(q) + '">' + SM.esc(q) + "</button>"; }).join("");
  function add(role, text, note) { var d = document.createElement("div"); d.className = "sm-msg " + (role === "user" ? "user" : "bot"); d.textContent = text; if (note) { var s = document.createElement("small"); s.textContent = note; d.appendChild(s); } box.appendChild(d); box.scrollTop = box.scrollHeight; return d; }
  SM.get("assistant/insights").then(function (r) {
    var acts = r.next_actions.length ? '<ul class="sm-list">' + r.next_actions.map(function (a) { return '<li class="sm-row"><div>' + SM.esc(a.text) + "</div>" + (a.opportunity_id ? '<a class="btn btn-ghost btn-sm" href="/scholar-manager/opportunities/' + a.opportunity_id + '">Open</a>' : "") + "</li>"; }).join("") + "</ul>" : '<p class="sm-muted">Nothing needs attention right now.</p>';
    SM.render(ins, '<section class="sm-card"><div class="sm-card-head"><h2>' + SM.icon("bulb") + " Suggested next steps</h2></div>" + acts + "</section>");
    add("bot", "Hi! Ask me about your deadlines, missing documents or what to do next. I only use what is in your Scholar Manager records.");
  }).catch(function (e) { SM.render(ins, SM.errorBox(e.message)); });
  function send(q) {
    if (busy || !q.trim()) return; busy = true; add("user", q); history.push({ role: "user", content: q }); input.value = "";
    var wait = add("bot", "Thinking…");
    SM.post("assistant/chat", { messages: history.slice(-8) }).then(function (r) {
      wait.remove(); history.push({ role: "assistant", content: r.reply }); add("bot", r.reply, r.source === "records" ? "From your records" : "AI answer based on your records. Check details on the official page.");
    }).catch(function (e) { wait.remove(); history.pop(); add("bot", e.message || "Something went wrong. Please try again."); }).then(function () { busy = false; });
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); send(input.value); });
  sug.addEventListener("click", function (e) { var b = e.target.closest("[data-q]"); if (b) send(b.getAttribute("data-q")); });
})();
