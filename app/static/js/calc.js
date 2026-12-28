/* A small phone-style calculator. No eval: numbers and operators are kept in a list and worked out with the usual order. */
(function () {
  "use strict";
  var root = document.querySelector("[data-calc]");
  if (!root) return;
  var out = root.querySelector("[data-out]"), sumLine = root.querySelector("[data-sum]");
  var SIGN = { "+": "+", "-": "\u2212", "*": "\u00d7", "/": "\u00f7" };
  var parts = [], cur = "", done = false, last = null;     // last: the operator and number that "=" repeats

  // Results are rounded to 8 decimal places. toPrecision first hides binary noise such as 0.30000000000000004.
  function tidy(n) { return isFinite(n) ? String(Number(Number(n.toPrecision(12)).toFixed(8))) : "Cannot divide by 0"; }
  // Display only: commas between thousands and the same minus sign as the key. The stored numbers stay plain.
  function pretty(s) {
    var m = /^(-?)(\d*)(.*)$/.exec(s);
    if (!m || /[a-df-z]/i.test(s)) return s;
    return (m[1] ? "\u2212" : "") + m[2].replace(/\B(?=(\d{3})+$)/g, ",") + m[3].replace(/-/g, "\u2212");
  }
  function text(list) { return list.map(function (p) { return SIGN[p] || pretty(p); }).join(" "); }
  function display(s) { s = pretty(s); out.textContent = s; out.classList.toggle("long", s.length > 11); }
  function work(list) {
    var a = list.slice(), i;
    for (i = 1; i < a.length; ) {
      if (a[i] === "*" || a[i] === "/") a.splice(i - 1, 3, a[i] === "*" ? +a[i - 1] * +a[i + 1] : +a[i - 1] / +a[i + 1]);
      else i += 2;
    }
    var total = +a[0];
    for (i = 1; i < a.length; i += 2) total = a[i] === "+" ? total + +a[i + 1] : total - +a[i + 1];
    return total;
  }
  // While a sum is unfinished the screen keeps the last number typed, not a part answer that ignores the order of operations.
  function show() { display(cur === "-" ? "-0" : cur || (parts.length ? parts[parts.length - 2] : "0")); sumLine.textContent = text(parts); }
  function press(k) {
    if (k !== "=") last = null;
    if (k === "clear") { parts = []; cur = ""; done = false; return show(); }
    if (/^[0-9.]$/.test(k)) {
      if (done) { cur = ""; done = false; }
      if (k === "." && cur.indexOf(".") >= 0) return;
      if (cur.replace(/[^0-9]/g, "").length >= 15) return;
      if (k === "." && (!cur || cur === "-")) cur += "0.";
      else if ((cur === "0" || cur === "-0") && k !== ".") cur = cur.slice(0, -1) + k;
      else cur += k;
      return show();
    }
    if (k === "back") {
      done = false;
      if (cur) cur = /e/.test(cur) ? "" : cur.slice(0, -1);            // also edits an answer, one digit at a time
      else if (parts.length) { parts.pop(); cur = parts.pop(); }        // removes the operator just pressed
      if (cur === "-") cur = "";
      return show();
    }
    if (k === "neg") {
      cur = cur.charAt(0) === "-" ? cur.slice(1) : "-" + cur;
      return show();
    }
    if (SIGN[k]) {
      done = false;
      if (cur && cur !== "-") { parts.push(cur, k); cur = ""; }
      else if (parts.length) parts[parts.length - 1] = k;
      else if (k === "-") cur = "-";
      else { parts.push("0", k); cur = ""; }
      return show();
    }
    if (k === "%") {
      if (!cur || cur === "-") return;
      var op = parts[parts.length - 1], v = +cur / 100;
      if (op === "+" || op === "-") v = work(parts.slice(0, -1)) * v;    // 900 + 10% means 10% of 900
      cur = tidy(v); done = true; return show();
    }
    if (k === "=") {
      var list = cur && cur !== "-" ? parts.concat(cur) : parts.slice(0, -1);
      if (!list.length) return;
      if (list.length === 1 && last) list = list.concat(last);
      last = list.length > 2 ? list.slice(-2) : null;
      var res = tidy(work(list));
      parts = []; cur = /^-?[0-9.e+-]+$/.test(res) ? res : ""; done = true;
      sumLine.textContent = text(list) + " =";
      display(res);
    }
  }
  root.addEventListener("mousedown", function (e) { if (e.target.closest("[data-key]")) e.preventDefault(); });   // a tap or click must not leave focus on a key, so Enter means "="
  root.addEventListener("click", function (e) { var b = e.target.closest("[data-key]"); if (b) press(b.getAttribute("data-key")); });
  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || document.querySelector("dialog[open]")) return;
    var k = e.key === "Enter" ? "=" : e.key === "Backspace" ? "back" : e.key === "Escape" ? "clear" : e.key === "," ? "." : e.key;
    if (e.key === "Enter" && e.target.matches("a, button")) return;      // keyboard users: Enter presses the focused button
    if (/^([0-9.%=+*\/-]|back|clear)$/.test(k)) { e.preventDefault(); press(k); }
  });
})();
