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

  function num(k, max) {
    var el = fields[k], v = el ? parseFloat(String(el.value).replace(",", ".")) : NaN;
    if (!isFinite(v) || v < 0) return 0;
    return max !== undefined ? Math.min(v, max) : v;
  }
  function checked(k) { return !!(fields[k] && fields[k].checked); }
  function money(v) {
    var cur = fields.cur.value, n = Math.round(v);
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
    var tr = document.createElement("tr"), cells = [label, money(cost), money(covered), money(cost - covered)];
    cells.forEach(function (t, i) { var c = document.createElement(i === 0 ? "th" : "td"); if (i === 0) c.scope = "row"; c.textContent = t; tr.appendChild(c); });
    return tr;
  }
  function calc() {
    var years = num("years", 10) || 0, months = Math.round(years * 12);
    var tuition = num("tuition") * years, living = num("living") * months, insurance = num("insurance") * years;
    var visa = num("visa"), flights = num("flights") * num("trips", 20), other = num("other");
    var total = tuition + living + insurance + visa + flights + other;
    if (!total) { out.hidden = true; empty.hidden = false; return; }
    var tCov = tuition * Math.min(num("tpct", 100), 100) / 100;
    var am = fields.amonths.value.trim() === "" ? months : Math.min(Math.round(num("amonths")), months);
    var lCov = num("allow") * am;
    var iCov = checked("cins") ? insurance : 0, vCov = checked("cvisa") ? visa : 0, fCov = checked("cflight") ? flights : 0;
    var uncappedAllowance = lCov, covered;
    var tbody = o("rows"); while (tbody.firstChild) tbody.removeChild(tbody.firstChild);
    [["Tuition", tuition, tCov], ["Living costs", living, Math.min(lCov, living)], ["Health insurance", insurance, iCov], ["Visa or permit", visa, vCov],
     ["Flights home", flights, fCov], ["Other one-time costs", other, 0]].forEach(function (r) { if (r[1] > 0) tbody.appendChild(row(r[0], r[1], r[2])); });
    // An allowance larger than the living costs does not reduce the other costs: it is counted only up to the living costs.
    covered = tCov + Math.min(lCov, living) + iCov + vCov + fCov;
    var you = Math.max(0, total - covered), pct = Math.max(0, Math.min(100, Math.round(covered / total * 100)));
    o("total").textContent = money(total); o("covered").textContent = money(covered); o("you").textContent = money(you);
    bar.setAttribute("data-pct", String(pct)); bar.style.width = pct + "%";
    o("pct").textContent = "The scholarship pays about " + pct + "% of the total." + (uncappedAllowance > living && living > 0 ? " Its allowance is larger than the living costs you entered; the extra is not counted against other costs." : "");
    o("permonth").textContent = months ? "Spread over " + months + " months, the amount you need to find is about " + money(you / months) + " a month." : "";
    out.hidden = false; empty.hidden = true;
  }
  function update() { calc(); save(); }
  form.addEventListener("input", update); form.addEventListener("change", update);
  form.addEventListener("submit", function (e) { e.preventDefault(); });
  form.querySelector("[data-cc-reset]").addEventListener("click", function () {
    form.reset(); try { localStorage.removeItem(KEY); } catch (e) { /* ignore */ } calc();
  });
  load(); calc();
})();
