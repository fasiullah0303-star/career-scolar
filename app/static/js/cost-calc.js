/* Study abroad cost calculator. Plain arithmetic on the numbers the student types. The inputs are kept only in this browser
   (localStorage "cs_cost"); nothing is sent anywhere. All text is written with textContent, never as HTML. */
(function () {
  "use strict";
  var form = document.querySelector("[data-cc]");
  if (!form) return;
  var KEY = "cs_cost";
  var fields = {};
  form.querySelectorAll("[data-k]").forEach(function (el) { fields[el.getAttribute("data-k")] = el; });
  var out = form.querySelector("[data-cc-out]"), empty = form.querySelector("[data-cc-empty]"), bar = form.querySelector("[data-cc-bar]");
  function o(name) { return form.querySelector('[data-o="' + name + '"]'); }

  // Every box that is changed or ignored in the sums says so underneath, so no number is replaced silently.
  function warn(k, text) {
    var el = fields[k], id = "cc-" + k + "-msg", msg = document.getElementById(id);
    if (!msg) {
      if (!text) return;
      msg = document.createElement("p"); msg.id = id; msg.className = "cc-warn";
      el.parentNode.appendChild(msg);
    }
    msg.textContent = text; msg.hidden = !text;
    if (text) { el.setAttribute("aria-invalid", "true"); el.setAttribute("aria-describedby", id); }
    else { el.removeAttribute("aria-invalid"); el.removeAttribute("aria-describedby"); }
  }
  function check(months) {
    var trips = Math.round(num("trips", 20));
    Object.keys(fields).forEach(function (k) {
      var el = fields[k], text = "";
      if (el.type !== "number") return;
      var v = el.value === "" ? NaN : Number(el.value), max = el.max === "" ? NaN : Number(el.max);
      if (el.validity.badInput) text = "This is not a number, so it is not counted.";
      else if (v < 0) text = "A negative amount is not possible, so 0 is used.";
      else if (v > max) text = "The most this box allows is " + max + ", so " + max + " is used.";
      else if (k === "amonths" && months && v > months) text = "The programme is " + months + " months long, so " + months + " is used.";
      else if (k === "ftrips" && checked("cflight") && v > trips) text = "You entered " + trips + (trips === 1 ? " trip" : " trips") + " home, so only " + trips + (trips === 1 ? " is" : " are") + " counted.";
      else if (k === "years" && !(v > 0)) text = "Enter the length of the programme, or living costs and insurance are not counted.";
      warn(k, text);
    });
  }
  function num(k, max) {
    var el = fields[k], v = el ? parseFloat(String(el.value).replace(",", ".")) : NaN;
    if (!isFinite(v) || v < 0) return 0;
    return max !== undefined ? Math.min(v, max) : v;
  }
  function checked(k) { return !!(fields[k] && fields[k].checked); }
  function money(v, code) {
    var cur = code || fields.cur.value, n = Math.round(v);
    try { return new Intl.NumberFormat(undefined, { maximumFractionDigits: 0 }).format(n) + " " + cur; } catch (e) { return n + " " + cur; }
  }
  function save() {
    var data = {};
    Object.keys(fields).forEach(function (k) { data[k] = fields[k].type === "checkbox" ? fields[k].checked : fields[k].value; });
    try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) { /* storage blocked: the calculator still works */ }
  }
  function load() {
    var data = null;
    try { data = JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { data = null; }
    if (!data || typeof data !== "object") return;
    Object.keys(fields).forEach(function (k) {
      if (!(k in data)) return;
      if (fields[k].type === "checkbox") fields[k].checked = data[k] === true; else fields[k].value = String(data[k]).slice(0, 20);
    });
  }
  function row(label, cost, covered) {
    var tr = document.createElement("tr"), cells = [label, cost === null ? "\u2014" : money(cost), money(covered), money((cost || 0) - covered)];
    cells.forEach(function (t, i) { var c = document.createElement(i === 0 ? "th" : "td"); if (i === 0) c.scope = "row"; c.textContent = t; tr.appendChild(c); });
    return tr;
  }
  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }
  function calc() {
    var years = num("years", 10), months = Math.round(years * 12);
    check(months);
    var cur = fields.cur.value, home = fields.home.value, same = cur === home;
    fields.rate.parentNode.hidden = same;
    form.querySelector("[data-cc-ratelabel]").textContent = "Exchange rate: how many " + home + " is 1 " + cur + "?";
    var tuition = num("tuition") * years, living = num("living") * months, insurance = num("insurance") * years;
    var trips = num("trips", 20), visa = num("visa"), outflight = num("outflight"), flights = num("flights") * trips, other = num("other");
    var total = tuition + living + insurance + visa + outflight + flights + other;
    before();
    if (!total) { out.hidden = true; empty.hidden = false; return; }
    var tCov = tuition * num("tpct", 100) / 100;
    var am = fields.amonths.value.trim() === "" ? months : Math.min(Math.round(num("amonths")), months);
    var allowance = num("allow") * am, lCov = Math.min(allowance, living);
    var paidTrips = checked("cflight") ? (fields.ftrips.value.trim() === "" ? 1 : Math.round(num("ftrips", 20))) : 0;
    var iCov = checked("cins") ? insurance : 0, vCov = checked("cvisa") ? visa : 0, oCov = checked("cout") ? outflight : 0, fCov = num("flights") * Math.min(paidTrips, trips);
    var direct = tCov + lCov + iCov + vCov + oCov + fCov;
    // Allowance left after living costs is money in the student's hand, so it also goes against the other costs.
    var spare = allowance - lCov, used = Math.min(spare, total - direct), covered = direct + used;
    var tbody = o("rows"); clear(tbody);
    [["Tuition", tuition, tCov], ["Living costs", living, lCov], ["Health insurance", insurance, iCov], ["Visa or permit", visa, vCov],
     ["First flight out", outflight, oCov], ["Trips home", flights, fCov], ["Other one-time costs", other, 0]].forEach(function (r) { if (r[1] > 0) tbody.appendChild(row(r[0], r[1], r[2])); });
    if (used > 0) tbody.appendChild(row("Spare allowance", null, used));
    var you = Math.max(0, total - covered), pct = Math.max(0, Math.min(100, Math.round(covered / total * 100)));
    o("total").textContent = money(total); o("covered").textContent = money(covered); o("you").textContent = money(you);
    bar.setAttribute("data-pct", String(pct)); bar.style.width = pct + "%";
    o("pct").textContent = "The scholarship pays about " + pct + "% of the total.";
    o("spare").textContent = spare > 0 ? "The allowance is " + money(spare) + " more than your living costs. That is counted against your other costs" +
      (spare > used ? ", with " + money(spare - used) + " left over" : "") + ". It only helps if you save it, and it arrives month by month, so it cannot pay costs due before you leave." : "";
    var rate = same ? 0 : num("rate");
    o("home").textContent = rate ? "In " + home + " at your rate: total " + money(total * rate, home) + ", you need to find " + money(you * rate, home) + "." : "";
    var have = num("have");
    o("still").textContent = have ? (have >= you ? "Your own money covers this, with " + money(have - you) + " to spare." : "After your own money, you still need to find " + money(you - have) + ".") : "";
    o("permonth").textContent = months && you > 0 ? "Spread over " + months + " months, the amount you need to find is about " + money(you / months) + " a month." : "";
    out.hidden = false; empty.hidden = true;
  }
  // The formula from the budgeting guide: one-time costs + deposit + first month's rent + two months of living costs - a promised advance.
  function before() {
    var box = form.querySelector("[data-cc-before]");
    if (!num("living") && !num("deposit") && !num("rent")) { box.hidden = true; return; }
    // The monthly living figure already holds rent, so the first month's rent is taken out of the two months to count it once.
    var living = num("living"), rentInside = Math.min(num("rent"), living);
    var items = [["Visa or permit", checked("cvisa") ? 0 : num("visa")], ["First year of health insurance", checked("cins") ? 0 : num("insurance")],
      ["Flight out", checked("cout") ? 0 : num("outflight")], ["Other one-time costs", num("other")], ["Deposits", num("deposit")],
      ["First month's rent", num("rent")], [rentInside ? "Two months of living costs, without the rent above" : "Two months of living costs", living * 2 - rentInside], ["Less the promised advance", -num("advance")]];
    var sum = 0, list = o("beforelist"); clear(list);
    items.forEach(function (it) {
      if (!it[1]) return;
      sum += it[1];
      var li = document.createElement("li"); li.textContent = it[0] + ": " + money(it[1]); list.appendChild(li);
    });
    sum = Math.max(0, sum);
    var cur = fields.cur.value, home = fields.home.value, rate = cur === home ? 0 : num("rate"), have = num("have");
    o("before").textContent = money(sum) + (rate ? " (" + money(sum * rate, home) + ")" : "");
    o("beforenote").textContent = (have ? (have >= sum ? "The money you already have covers this. " : "You are " + money(sum - have) + " short of this today. ") : "") +
      "Tuition is not included: check whether the university wants any of it before you arrive.";
    box.hidden = false;
  }
  function update() { calc(); save(); }
  var undo = form.querySelector("[data-cc-undo]"), cleared = null;
  function changed(e) {
    var k = e.target.getAttribute("data-k");
    if (k === "cur" || k === "home") fields.rate.value = "";   // a rate belongs to one pair of currencies
    undo.hidden = true;
    update();
  }
  form.addEventListener("input", changed); form.addEventListener("change", changed);
  form.addEventListener("submit", function (e) { e.preventDefault(); });
  form.querySelector("[data-cc-reset]").addEventListener("click", function () {
    save();
    try { cleared = localStorage.getItem(KEY); } catch (e) { cleared = null; }
    form.reset(); try { localStorage.removeItem(KEY); } catch (e) { /* ignore */ } calc();
    undo.hidden = !cleared;
  });
  undo.addEventListener("click", function () {
    try { localStorage.setItem(KEY, cleared); } catch (e) { /* ignore */ }
    load(); calc(); undo.hidden = true;
  });
  load(); calc();
})();
