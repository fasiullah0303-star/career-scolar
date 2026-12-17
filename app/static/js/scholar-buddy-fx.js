/* Scholar Buddy 2.0 animations: SVG face rig, 10 moods, world / object / self interactions. Loaded on demand by scholar-buddy.js.
   Pure presentation: Web Animations API on the inline SVG. No network, no storage, no student data, nothing AI-related. */
(function () {
"use strict";
var root = document.querySelector("[data-sb]");
if (!root || window.CSBuddyFX) return;
var $ = function (id) { return document.getElementById("sb-" + id); };
var NS = "http://www.w3.org/2000/svg";
var el = {};
["pos", "svg", "float", "body", "head", "eyeL", "eyeR", "eyeLg", "eyeRg", "lidL", "lidR", "browL", "browR", "cheekL", "cheekR", "edge", "armL", "armR", "legL", "legR", "hammer", "wand", "thumb", "yawnM", "core", "orbG", "ringA", "fxTmp",
 "glSheen", "glRim", "glStreaks", "glHole", "holePoly", "glCracks", "glShards", "glRipples", "glEyes", "st1", "st2", "geL", "geR", "gsL", "gsR",
 "ball", "crystal", "star", "scroll", "gem", "pebble", "lens"].forEach(function (i) { el[i] = $(i); });
el.pos = root.querySelector("[data-sb-move]");
el.rail = document.querySelector("[data-sb-rail]"); el.glass = document.querySelector("[data-sb-glass]");
var OBJ = ["ball", "crystal", "star", "scroll", "gem", "pebble", "lens"];
OBJ.forEach(function (k) { el[k].style.transformOrigin = "0 0"; });
el.hammer.style.transformOrigin = "0 0"; el.wand.style.transformOrigin = "0 0"; el.thumb.style.transformOrigin = "0 0";
var T = function (x, y, r, s) { x = x || 0; y = y || 0; r = r || 0; s = s === undefined ? 1 : s; return "translate(" + x + "px," + y + "px) rotate(" + r + "deg) scale(" + s + ")"; };
var G = 18;                                        // how far the body drops when it stands on its feet
var IX = 0, IY = 0;                                // impact point of the imaginary glass (viewport pixels)
var SLOW = 1, RM = false;
function mk(tag, at, par) { var e = document.createElementNS(NS, tag); for (var k in at) e.setAttribute(k, at[k]); (par || el.fxTmp).appendChild(e); return e; }
/* where the Buddy is, in "preview units" (one unit = one pixel of the 120px desktop Buddy, so the same choreography works at every size) */
function geo() {
  var r = root.getBoundingClientRect(), K = Math.max(.3, r.width / 120), bar = document.querySelector(".dc-bottom"), edge = window.innerHeight;
  if (bar && bar.getClientRects().length && window.getComputedStyle(bar).position === "fixed") edge = Math.min(edge, bar.getBoundingClientRect().top);
  return { r: r, K: K, bx: r.left + r.width / 2, by: r.top + r.height / 2, gapV: Math.max(0, (window.innerHeight - r.bottom) / K), gapE: Math.max(0, (edge - r.bottom) / K), edge: edge,
    roomR: Math.max(0, (window.innerWidth - r.right) / K - 12), roomL: Math.max(0, r.left / K - 12) };
}
function scalePos(kf) {                              // the moving wrapper is scaled for small Buddies: convert preview units to real pixels
  var K = geo().K;
  return kf.map(function (f) { var o = Object.assign({}, f); if (typeof o.transform === "string") o.transform = o.transform.replace(/translate(X|Y)?\(([^)]*)\)/g, function (m, ax, args) { return "translate" + (ax || "") + "(" + args.replace(/(-?[\d.]+)px/g, function (q, n) { return (parseFloat(n) * K).toFixed(2) + "px"; }) + ")"; }); return o; });
}
/* ---------- face rig ---------- */
var NEUTRAL = { lid: [0, 0], brow: [null, null], mouth: "smile", cheek: 0, gaze: [0, 0], gazeL: null, gazeR: null, eye: [1, 1], head: 0, hy: 0, fill: "C", edge: 0 };
function face(o) {
  var f = Object.assign({}, NEUTRAL, o || {}), gl = f.gazeL || f.gaze, gr = f.gazeR || f.gaze;
  el.eyeLg.style.transform = "translate(calc(var(--sb-lx, 0px) + " + gl[0] + "px), calc(var(--sb-ly, 0px) + " + gl[1] + "px)) scale(" + f.eye[0] + ")";
  el.eyeRg.style.transform = "translate(calc(var(--sb-lx, 0px) + " + gr[0] + "px), calc(var(--sb-ly, 0px) + " + gr[1] + "px)) scale(" + f.eye[1] + ")";
  el.lidL.style.transform = "scaleY(" + f.lid[0] + ")"; el.lidR.style.transform = "scaleY(" + f.lid[1] + ")";
  [["browL", 0], ["browR", 1]].forEach(function (p) { var b = f.brow[p[1]]; el[p[0]].style.opacity = b ? 1 : 0; el[p[0]].style.transform = b ? "translateY(" + b[1] + "px) rotate(" + b[0] + "deg)" : "none"; });
  root.querySelectorAll(".sb-m").forEach(function (m) { m.classList.toggle("on", m.getAttribute("data-m") === f.mouth); });
  el.cheekL.style.opacity = el.cheekR.style.opacity = f.cheek; el.edge.style.opacity = f.edge;
  el.head.style.transform = "translateY(" + f.hy + "px) rotate(" + f.head + "deg)";
  el.eyeL.style.fill = el.eyeR.style.fill = "url(#sb-eye" + f.fill + ")";
}
var OFF = { L: [-14, 22], R: [14, 22] };
function armT(s, hx, hy, r) { r = r || 0; var o = OFF[s], c = Math.cos(r * Math.PI / 180), n = Math.sin(r * Math.PI / 180); return "translate(" + (hx - (o[0] * c - o[1] * n)) + "px," + (hy - (o[0] * n + o[1] * c)) + "px) rotate(" + r + "deg)"; }
function arm(s, hx, hy, r) { el["arm" + s].style.transform = armT(s, hx, hy, r); }
function armsRest() { arm("L", 38, 164, 0); arm("R", 132, 164, 0); }
function ground(on) { el.svg.classList.toggle("grounded", on); el.body.style.transform = on ? "translateY(" + G + "px)" : "none"; }
function rail(on) { var g = geo(); el.rail.style.bottom = Math.max(0, window.innerHeight - g.edge) + "px"; el.rail.style.opacity = on ? .85 : 0; }
/* ---------- effects ---------- */
function done(a, n) { a.finished.then(function () { n.remove(); }).catch(function () { n.remove(); }); }
function burst(x, y, n, col, r, sz, dur) {
  n = n || 8; col = col || "#22D3EE"; r = r || 34; sz = sz || 1; dur = dur || 800;
  for (var i = 0; i < n; i++) {
    var g = mk("g", { transform: "translate(" + x + " " + y + ")" }), u = mk("use", { href: "#sb-spk" }, g); u.style.fill = i % 3 === 2 ? "#8B5CF6" : col; u.style.transformOrigin = "0 0";
    var a = i / n * 6.283 + Math.random() * .6, d = r * (.55 + Math.random() * .6);
    done(u.animate([{ transform: "translate(0,0) scale(0)", opacity: 1 }, { transform: "translate(" + Math.cos(a) * d * .7 + "px," + Math.sin(a) * d * .7 + "px) scale(" + sz + ")", opacity: 1, offset: .4 }, { transform: "translate(" + Math.cos(a) * d + "px," + Math.sin(a) * d + "px) scale(0)", opacity: 0 }], { duration: dur * SLOW, easing: "ease-out", fill: "forwards" }), g);
  }
}
function puff(x, y, n, col, r, dur, dy) {
  n = n || 4; col = col || "#F8FAFC"; r = r || 16; dur = dur || 900; dy = dy === undefined ? -14 : dy;
  for (var i = 0; i < n; i++) {
    var cx = x + (i - n / 2) * r * .7, c = mk("circle", { cx: cx, cy: y, r: r * .45, fill: col, "fill-opacity": .7 }); c.style.transformOrigin = cx + "px " + y + "px";
    done(c.animate([{ transform: "scale(.3)", opacity: .9 }, { transform: "translate(0," + dy + "px) scale(1.5)", opacity: 0 }], { duration: dur * SLOW, delay: i * 70, easing: "ease-out", fill: "forwards" }), c);
  }
}
function glyph(x, y, ch, col, size) { var t = mk("text", { x: x, y: y, "font-size": size || 16, "font-weight": 700, fill: col, "text-anchor": "middle" }); t.textContent = ch; t.style.transformOrigin = x + "px " + y + "px"; return t; }
function floatUp(t, dx, dy, dur, delay) { dx = dx || 0; dy = dy === undefined ? -34 : dy; dur = dur || 1400; delay = delay || 0; return t.animate([{ opacity: 0, transform: "translate(0,0) scale(.6)" }, { opacity: 1, offset: .25 }, { opacity: 0, transform: "translate(" + dx + "px," + dy + "px) scale(1.15)" }], { duration: dur * SLOW, delay: delay * SLOW, easing: "ease-out", fill: "forwards" }); }
function sweat(x, y) { x = x || 128; y = y || 62; var p = mk("path", { d: "M" + x + " " + y + " q-5 8 0 11 q5 -3 0 -11z", fill: "#22D3EE", "fill-opacity": .9 }); p.style.opacity = 0; return p; }
function ripple(x, y, big) { var c = mk("circle", { cx: x, cy: y, r: 4, fill: "none", stroke: "#F8FAFC", "stroke-width": 2 }, el.glRipples); c.style.transformOrigin = x + "px " + y + "px"; done(c.animate([{ transform: "scale(.3)", opacity: .9 }, { transform: "scale(" + (big ? 9 : 5) + ")", opacity: 0 }], { duration: 700 * SLOW, easing: "ease-out", fill: "forwards" }), c); }
/* ---------- runner: one animation at a time, cancellable ---------- */
var run = 0, holdTimer = 0, current = null; var live = new Set(), CANCEL = { cancelled: true };
function cancelAll() { live.forEach(function (a) { try { a.cancel(); } catch (e) { /* already finished */ } }); live.clear(); }
function neutral() {
  cancelAll(); window.clearInterval(holdTimer); holdTimer = 0;
  el.fxTmp.replaceChildren(); el.glRipples.replaceChildren(); el.glShards.replaceChildren(); el.glCracks.replaceChildren();
  ["glSheen", "glRim", "glStreaks", "glEyes"].forEach(function (k) { el[k].style.opacity = 0; }); el.glHole.style.transform = "scale(0)"; el.glass.removeAttribute("data-on");
  el.pos.style.transform = "none"; el.pos.style.opacity = 1; ground(false); el.rail.style.opacity = 0;
  el.float.style.animationDuration = ""; el.ringA.style.animationDuration = "";
  [el.hammer, el.wand, el.thumb].concat(OBJ.map(function (k) { return el[k]; })).forEach(function (o) { o.style.opacity = 0; o.style.transform = "none"; });
  ["body", "orbG", "core", "yawnM"].forEach(function (k) { el[k].style.transform = "none"; });
  el.orbG.style.transformOrigin = "85px 22px"; el.core.style.transformOrigin = "85px 156px"; el.yawnM.style.transformOrigin = "85px 114px";
  face(); armsRest();
}
function ctx(id) {
  var chk = function () { if (id !== run) throw CANCEL; };
  var a = function (t, kf, o) {
    chk(); o = o || {}; if (t === el.pos) kf = scalePos(kf);
    var an = t.animate(kf, Object.assign({ easing: "ease-in-out", fill: "forwards" }, o, { duration: (o.duration || 500) * SLOW, delay: (o.delay || 0) * SLOW }));
    live.add(an); return an.finished.then(chk, function () { throw CANCEL; });
  };
  return { w: function (ms) { return new Promise(function (res, rej) { window.setTimeout(function () { if (id === run) res(); else rej(CANCEL); }, ms * SLOW); }); }, a: a,
    f: function (t, kf, o) { a(t, kf, Object.assign({ fill: "none" }, o || {})).catch(function () {}); } };
}
var A = {}, ORDER = [];
function def(id, group, title, cap, run_, extra) { A[id] = Object.assign({ id: id, group: group, title: title, run: run_ }, extra || {}); ORDER.push(id); }
function play(id) {
  var an = A[id]; if (!an) return Promise.resolve(false);
  run++; var my = run; neutral(); current = id; root.setAttribute("data-state", id);
  if (RM) { if (an.mood) { face(an.fp || {}); return new Promise(function (r) { window.setTimeout(r, 2200); }).then(function () { if (my === run) { neutral(); current = null; root.setAttribute("data-state", "idle"); } return true; }); } current = null; root.setAttribute("data-state", "idle"); return Promise.resolve(false); }
  return an.run(ctx(my)).then(function () { if (my === run) { neutral(); current = null; root.setAttribute("data-state", "idle"); } return true; }, function (e) { if (e !== CANCEL) { if (window.console) window.console.error("Scholar Buddy animation failed:", id, e && e.message); neutral(); current = null; root.setAttribute("data-state", "idle"); } return false; });
}
function stop() { run++; neutral(); current = null; root.setAttribute("data-state", "idle"); }
/* long-lived poses: the Buddy stays like this until stop() */
function hold(name) {
  run++; neutral(); current = name; root.setAttribute("data-state", name);
  if (name === "sleeping") {
    el.float.style.animationDuration = "6s"; face({ lid: [1, 1], mouth: "small", head: 8, hy: 4 }); el.body.style.transform = T(0, 6, 3);
    var z = function () { if (!RM) [[128, 40, 12], [140, 26, 16], [152, 12, 20]].forEach(function (p, i) { floatUp(glyph(p[0], p[1], "z", "#22D3EE", p[2]), 6, -14, 1800, i * 500); }); }; z(); holdTimer = window.setInterval(z, 3400);
  } else if (name === "thinking") { face({ head: -7, gaze: [4, -5], mouth: "small", brow: [[0, -3], [-6, -5]] }); el.ringA.style.animationDuration = "1.4s"; }
  else if (name === "listening") { face({ eye: [1.15, 1.15], head: 4, brow: [[0, -3], [0, -3]] }); }
}
var body = function (c, kf, o) { return c.a(el.body, kf, o); };
var bounce = function (c, h, ms) { return c.a(el.body, [{ transform: T(0, 0) }, { transform: "translateY(5px) scale(1.06,.93)", offset: .2 }, { transform: "translateY(" + (-h) + "px) scale(.97,1.04)", offset: .55 }, { transform: T(0, 0) }], { duration: ms || 600, easing: "ease-out" }); };
var zz = function () { [[128, 40, 12], [140, 26, 16], [152, 12, 20]].forEach(function (p, i) { floatUp(glyph(p[0], p[1], "z", "#22D3EE", p[2]), 6, -14, 1800, i * 500); }); };
var notes = function (n) { n = n || 6; for (var i = 0; i < n; i++) floatUp(glyph(20 + Math.random() * 130, 70, "\u266A", i % 2 ? "#22D3EE" : "#8B5CF6", 17), (Math.random() - .5) * 24, -52, 1500, i * 650); };
var dizzy = function (x, y) { x = x || 85; y = y || 36; var g = mk("g", {}), p = mk("path", { d: "M" + (x - 14) + " " + y + " a14 5 0 1 1 28 0 a10 4 0 1 1 -20 0", fill: "none", stroke: "#22D3EE", "stroke-width": 2.4, "stroke-linecap": "round" }, g); g.style.transformOrigin = x + "px " + y + "px"; g.animate([{ transform: "rotate(0)" }, { transform: "rotate(360deg)" }], { duration: 1400 * SLOW, iterations: Infinity }); return g; };
var ex = function (x, y, ch) { var t = glyph(x, y, ch, "#F8FAFC", 26); t.animate([{ opacity: 0, transform: "scale(0)" }, { opacity: 1, transform: "scale(1.3)", offset: .5 }, { opacity: 1, transform: "scale(1)" }], { duration: 350 * SLOW, fill: "forwards" }); return t; };
var glassOn = function (c) { c.f(el.glSheen, [{ opacity: 0 }, { opacity: 1 }], { duration: 700, fill: "forwards" }); c.f(el.glRim, [{ opacity: 0 }, { opacity: 1 }], { duration: 700, fill: "forwards" }); c.f(el.glStreaks, [{ opacity: 0, transform: "translateX(-80px)" }, { opacity: 1, transform: "translateX(0)" }], { duration: 1100, fill: "forwards" }); };
var pickOne = function (a) { return a[Math.floor(Math.random() * a.length)]; };
/* ================= 10 MOODS ================= */
def('happy','mood','Happy','Smiles, small jumps, waves',async c=>{
 face({mouth:'grin',eye:[1,.7],cheek:.2,brow:[[-6,-4],[6,-4]]});arm('R',146,92,-14);
 c.f(el.armR,[{transform:armT('R',146,90,-18)},{transform:armT('R',146,90,16)}],{duration:300,iterations:9,direction:'alternate'});
 await bounce(c,16);await c.w(120);await bounce(c,11);await c.w(200);await bounce(c,16);await c.w(500);},{mood:1,fp:{mouth:'grin',eye:[1,.7],cheek:.2}});
def('sleepy','mood','Sleepy','Half-closed eyes, a yawn, slow movement',async c=>{
 el.float.style.animationDuration='6s';face({lid:[.45,.45],mouth:'flat',brow:[[0,5],[0,5]],head:3});await c.w(1000);
 face({lid:[.6,.6],mouth:'yawn',brow:[[-4,-3],[4,-3]],head:-4,hy:-3});arm('R',98,118,0);
 c.f(el.yawnM,[{transform:'scale(.45)'},{transform:'scale(1.25)'},{transform:'scale(.6)'}],{duration:1900,fill:'none'});await c.w(1950);
 armsRest();face({lid:[.8,.8],mouth:'small',head:6,hy:2});await c.w(600);
 face({lid:[1,1],mouth:'small',head:8,hy:4});zz(c);body(c,[{transform:T(0,0)},{transform:T(0,6,3)}],{duration:1600});await c.w(2000);
 c.f(el.body,[{transform:T(0,6,3)},{transform:T(0,-6,0)},{transform:T(0,0,0)}],{duration:500});face({lid:[.3,.3],mouth:'smile',head:0});await c.w(900);},{mood:1,fp:{lid:[.5,.5],mouth:'flat',head:3}});
def('dancing','mood','Dancing','Sways, bobs, alternating arms, music notes',async c=>{
 face({mouth:'grin',eye:[1,.8],cheek:.15});el.ringA.style.animationDuration='1.4s';notes(7);
 c.f(el.body,[{transform:T(-6,0,-9)},{transform:T(6,-8,9)}],{duration:420,iterations:14,direction:'alternate'});
 c.f(el.head,[{transform:'rotate(-5deg)'},{transform:'rotate(5deg)'}],{duration:420,iterations:14,direction:'alternate'});
 c.f(el.armL,[{transform:armT('L',24,102,-12)},{transform:armT('L',38,164,0)}],{duration:420,iterations:14,direction:'alternate'});
 c.f(el.armR,[{transform:armT('R',132,164,0)},{transform:armT('R',146,102,12)}],{duration:420,iterations:14,direction:'alternate'});
 await c.w(5000);await c.a(el.body,[{transform:'scaleX(1)'},{transform:'scaleX(-1)',offset:.5},{transform:'scaleX(1)'}],{duration:750});burst(85,110,10);await c.w(500);},{mood:1,fp:{mouth:'grin',eye:[1,.8]}});
def('crazy','mood','Crazy','Mismatched eyes, tongue, jitter (kept under 3 Hz)',async c=>{
 const f1={mouth:'tongue',gazeL:[-5,-5],gazeR:[5,4],eye:[1.3,.78],brow:[[-14,-3],[10,2]]};face(f1);dizzy();
 c.f(el.head,[{transform:'rotate(-5deg)'},{transform:'rotate(4deg)'},{transform:'rotate(-3deg)'},{transform:'rotate(5deg)'}],{duration:1300,iterations:3,direction:'alternate'});
 c.f(el.body,[{transform:T(-4,0,-3)},{transform:T(4,-5,3)}],{duration:520,iterations:8,direction:'alternate'});
 c.f(el.armL,[{transform:armT('L',26,120,-20)},{transform:armT('L',44,100,10)}],{duration:640,iterations:6,direction:'alternate'});
 c.f(el.armR,[{transform:armT('R',144,100,-10)},{transform:armT('R',126,122,20)}],{duration:640,iterations:6,direction:'alternate'});
 await c.w(1300);face({...f1,gazeL:[5,4],gazeR:[-5,-5],eye:[.8,1.3]});await c.w(1300);face({...f1,gazeL:[0,-6],gazeR:[0,6]});await c.w(1300);},{mood:1,fp:{mouth:'tongue',gazeL:[-5,-5],gazeR:[5,4],eye:[1.3,.78]}});
def('shy','mood','Shy','Looks away, hides behind its hands, violet cheek glow',async c=>{
 face({gaze:[7,6],cheek:.9,lid:[.12,.12],head:9,hy:2,brow:[[-6,0],[6,0]]});c.f(el.body,[{transform:T(0,0,0)},{transform:T(3,1,5)}],{duration:900,iterations:2,direction:'alternate'});await c.w(800);
 arm('L',76,114,0);arm('R',96,114,0);face({cheek:.95,gaze:[6,6],lid:[.2,.2],mouth:'small',head:10,hy:2});await c.w(1300);
 face({cheek:.95,gaze:[-4,2],lid:[0,0],mouth:'small',head:6});await c.w(550);face({cheek:.95,gaze:[7,6],lid:[.2,.2],mouth:'small',head:10});await c.w(900);
 armsRest();face({cheek:.7,gaze:[6,5],head:8,mouth:'smile'});await c.w(800);},{mood:1,fp:{cheek:.9,gaze:[7,6],lid:[.12,.12],head:9}});
def('angry','mood','Funny Angry','Tilted brows, puffed look, steam, tiny stomps (no red)',async c=>{
 face({brow:[[22,4],[-22,4]],lid:[.22,.22],mouth:'frown',cheek:.4,fill:'V',edge:.9,eye:[.95,.95]});arm('L',46,170,12);arm('R',124,170,-12);
 [0,1,2].forEach(i=>{puff(36,58,2,'#F8FAFC',9,1100,-24);puff(134,58,2,'#F8FAFC',9,1100,-24);});
 for(let i=0;i<3;i++)setTimeout(()=>{if(el.fxTmp.isConnected){puff(36,58,2,'#F8FAFC',9,1000,-26);puff(134,58,2,'#F8FAFC',9,1000,-26);}},i*900/1);
 c.f(el.body,[{transform:T(-2,0,-1)},{transform:T(2,3,1)}],{duration:420,iterations:8,direction:'alternate'});await c.w(1600);
 await c.a(el.body,[{transform:T(0,0)},{transform:T(0,6,0,1.03)},{transform:T(0,0)}],{duration:350});await c.w(1000);
 face({brow:[[10,2],[-10,2]],lid:[.3,.3],mouth:'flat',cheek:.2,fill:'C',edge:0});armsRest();puff(98,112,2,'#F8FAFC',7,900,-12);await c.w(800);},{mood:1,fp:{brow:[[22,4],[-22,4]],lid:[.22,.22],mouth:'frown',fill:'V',edge:.9}});
def('surprised','mood','Surprised','Wide eyes, "!" pops up, jump, round mouth',async c=>{
 face({eye:[1.25,1.25],brow:[[0,-7],[0,-7]],mouth:'o'});ex(130,46,'!');arm('L',22,128,-30);arm('R',148,128,30);
 await c.a(el.body,[{transform:T(0,0)},{transform:'translateY(-26px) scale(.95,1.08)',offset:.4},{transform:'translateY(0) scale(1.08,.9)',offset:.75},{transform:T(0,0)}],{duration:750,easing:'ease-out'});await c.w(900);
 face({eye:[1.05,1.05],brow:[[0,-3],[0,-3]],mouth:'small'});armsRest();await c.w(600);},{mood:1,fp:{eye:[1.25,1.25],brow:[[0,-7],[0,-7]],mouth:'o'}});
def('curious','mood','Curious','Head tilt, looks around, "?" and a finger to the chin',async c=>{
 face({head:11,brow:[[0,0],[-10,-7]],mouth:'small',gaze:[-6,-2]});glyph(134,50,'?','#F8FAFC',26).animate([{opacity:0,transform:'scale(0)'},{opacity:1,transform:'scale(1.2)'}],{duration:400*SLOW,fill:'forwards'});
 c.f(el.body,[{transform:T(0,0,0)},{transform:T(4,0,5)},{transform:T(-4,0,-5)},{transform:T(0,0,0)}],{duration:2800});await c.w(800);
 face({head:-9,brow:[[0,-4],[0,-4]],mouth:'small',gaze:[6,-3]});await c.w(900);face({head:4,brow:[[0,-7],[-10,-7]],mouth:'flat',gaze:[0,-6]});arm('R',100,122,0);await c.w(1000);
 face({head:0,mouth:'smile',gaze:[0,0],brow:[null,null]});armsRest();await c.w(500);},{mood:1,fp:{head:11,brow:[[0,0],[-10,-7]],mouth:'small',gaze:[-6,-2]}});
def('excited','mood','Excited','Wide shiny eyes, fast jumps, sparkles, orb flare',async c=>{
 face({mouth:'grin',eye:[1.18,1.18],cheek:.25,brow:[[-8,-5],[8,-5]]});arm('L',30,96,-10);arm('R',140,96,10);
 c.f(el.orbG,[{transform:'scale(1)'},{transform:'scale(1.55)'},{transform:'scale(1)'}],{duration:900,iterations:2});
 for(const h of [22,26,30]){await bounce(c,h,520);burst(85,60,8,'#22D3EE',46,1.2);}
 await c.a(el.body,[{transform:'scaleX(1)'},{transform:'scaleX(-1)',offset:.5},{transform:'scaleX(1)'}],{duration:650});await c.w(300);},{mood:1,fp:{mouth:'grin',eye:[1.18,1.18],cheek:.25}});
def('bored','mood','Bored','Half-lidded eyes, flat mouth, slow drifting gaze, a sigh',async c=>{
 el.float.style.animationDuration='6s';face({lid:[.5,.5],mouth:'flat',brow:[[0,6],[0,6]],gaze:[-5,2],head:7,hy:3});arm('L',34,172,6);arm('R',136,172,-6);
 c.f(el.body,[{transform:T(0,0)},{transform:T(0,5,2)}],{duration:3200,fill:'forwards'});await c.w(1000);
 face({lid:[.5,.5],mouth:'flat',brow:[[0,6],[0,6]],gaze:[0,-5],head:7,hy:3});await c.w(600);face({lid:[1,1],mouth:'flat',gaze:[0,-5],head:7,hy:3});await c.w(350);face({lid:[.5,.5],mouth:'flat',brow:[[0,6],[0,6]],gaze:[5,-1],head:7,hy:3});await c.w(700);
 puff(100,112,3,'#F8FAFC',8,1300,-10);face({lid:[.45,.45],mouth:'o',brow:[[0,6],[0,6]],gaze:[-5,2],head:5,hy:3});await c.w(1100);},{mood:1,fp:{lid:[.5,.5],mouth:'flat',brow:[[0,6],[0,6]],gaze:[-5,2]}});
/* ================= WORLD ================= */
def('glass','world','Glass Illusion','',async c=>{
 const g=geo(),K=g.K,W=window.innerWidth,H=window.innerHeight,S=Math.max(.6,Math.min(1,W/780));
 IX=Math.round(Math.max(170,Math.min(W-130,W*.5)));IY=Math.round(Math.max(140,Math.min(H-170,H*.4)));
 const P=(cx,cy,s)=>`translate(${(cx-g.bx)/K}px,${(cy-g.by)/K}px) scale(${s})`,AX=IX-85*K,AY=IY+47*K;
 el.glass.setAttribute('viewBox',`0 0 ${W} ${H}`);
 [['glSheen',{width:W,height:H}],['glRim',{x:5,y:5,width:W-10,height:H-10}],['st1',{points:`${.18*W},0 ${.24*W},0 ${.11*W},${H} ${.05*W},${H}`}],['st2',{points:`${.32*W},0 ${.35*W},0 ${.22*W},${H} ${.19*W},${H}`}]].forEach(([k,at])=>{for(const a in at)el[k].setAttribute(a,at[a]);});
 el.geL.setAttribute('cx',IX-12*S);el.geR.setAttribute('cx',IX+14*S);el.geL.setAttribute('cy',IY);el.geR.setAttribute('cy',IY);el.gsL.setAttribute('cx',IX-9*S);el.gsR.setAttribute('cx',IX+17*S);el.gsL.setAttribute('cy',IY-4);el.gsR.setAttribute('cy',IY-4);
 el.glHole.style.transformOrigin=`${IX}px ${IY}px`;el.glHole.style.transform='scale(0)';el.glass.setAttribute('data-on','1');
 glassOn(c);face({mouth:'smile',brow:[[-6,-3],[6,-3]]});arm('R',150,98,-6);el.hammer.style.opacity=1;c.f(el.hammer,[{transform:'scale(0)'},{transform:'scale(1.25)',offset:.6},{transform:'scale(1)'}],{duration:350,fill:'forwards'});
 await c.a(el.pos,[{transform:'none'},{transform:P(AX,AY,1.4)}],{duration:1500});await c.w(250);
 const crack=(from,to)=>{const cs=[...el.glCracks.children];cs.slice(from,to).forEach(p=>{const L=p.getTotalLength();p.style.strokeDasharray=L;c.f(p,[{strokeDashoffset:L},{strokeDashoffset:0}],{duration:420,fill:'forwards'});});};
 [[0,-8],[1,-4],[2,-8],[3,-4],[4,-8],[5,-4],[6,-8]].forEach(([i,dy],k)=>{const a=k/7*6.283+.4,pts=[[IX,IY]];let r=0;for(let s=0;s<5;s++){r+=(22+Math.random()*26)*S;const aa=a+(Math.random()-.5)*.35;pts.push([IX+Math.cos(aa)*r,IY+Math.sin(aa)*r]);}mk('path',{d:'M'+pts.map(p=>p.join(' ')).join(' L'),'stroke-dasharray':999,'stroke-dashoffset':999},el.glCracks);});
 [...el.glCracks.children].forEach(p=>{p.style.strokeDashoffset=p.getTotalLength();p.style.strokeDasharray=p.getTotalLength();});
 const tap=async(n)=>{await c.a(el.armR,[{transform:armT('R',150,98,-8)},{transform:armT('R',148,110,26),offset:.5},{transform:armT('R',150,98,-8)}],{duration:430});ripple(IX,IY,n>1);};
 await tap(1);crack(0,2);await c.w(250);await tap(2);crack(2,5);face({mouth:'o',brow:[[0,-5],[0,-5]],eye:[1.1,1.1]});await c.w(450);
 arm('R',152,80,-20);await c.w(450);await c.a(el.armR,[{transform:armT('R',152,80,-20)},{transform:armT('R',146,118,34)}],{duration:260,easing:'ease-in'});
 ripple(IX,IY,true);crack(5,7);
 const pts=[];for(let i=0;i<13;i++){const a=i/13*6.283,r=((i%2?30:50)+Math.random()*10)*S;pts.push([IX+Math.cos(a)*r,IY+Math.sin(a)*r].join(','));}el.holePoly.setAttribute('points',pts.join(' '));
 for(let i=0;i<16;i++){const a=Math.random()*6.283,d=(70+Math.random()*190)*S,s=7+Math.random()*13,sh=mk('polygon',{points:`0,0 ${s},${s*.3} ${s*.4},${s}`,fill:'#22D3EE','fill-opacity':.4,stroke:'#F8FAFC','stroke-opacity':.8,'stroke-width':1},el.glShards);sh.setAttribute('transform',`translate(${IX} ${IY})`);const g=sh;
  const inner=g;inner.style.transformOrigin='0 0';g.animate([{transform:`translate(${IX}px,${IY}px) rotate(0)`,opacity:1},{transform:`translate(${IX+Math.cos(a)*d}px,${IY+Math.sin(a)*d+70}px) rotate(${Math.random()*540}deg)`,opacity:0}],{duration:1200*SLOW,easing:'cubic-bezier(.2,.6,.4,1)',fill:'forwards'});}
 c.f(el.glHole,[{transform:'scale(0)'},{transform:'scale(1)'}],{duration:260,fill:'forwards',easing:'ease-out'});burst(120,100,8,'#F8FAFC',40);await c.w(700);
 c.f(el.hammer,[{transform:'scale(1)'},{transform:'scale(0)'}],{duration:250,fill:'forwards'});face({mouth:'grin',eye:[1.15,1.15],brow:[[-6,-5],[6,-5]]});armsRest();await c.w(900);
 await c.a(el.pos,[{transform:P(AX,AY,1.4),opacity:1},{transform:P(IX,IY,.4),opacity:0}],{duration:1000,easing:'ease-in'});
 await c.w(1500);c.f(el.glEyes,[{opacity:0},{opacity:1}],{duration:300,fill:'forwards'});await c.w(500);
 await c.a(el.glEyes,[{transform:'translateX(0)'},{transform:'translateX(-9px)'},{transform:'translateX(9px)'},{transform:'translateX(0) scaleY(.1)'},{transform:'translateX(0)'}],{duration:1800});await c.w(500);
 c.f(el.glEyes,[{opacity:1},{opacity:0}],{duration:200,fill:'forwards'});
 c.f(el.glHole,[{transform:'scale(1)'},{transform:'scale(0)'}],{duration:400,fill:'forwards',delay:300});
 c.f(el.glCracks,[{opacity:.95},{opacity:0}],{duration:900,fill:'forwards',delay:500});burst(120,100,10,'#22D3EE',50);
 await c.a(el.pos,[{transform:P(IX,IY,.4),opacity:0},{transform:P(AX,AY,1.4),opacity:1,offset:.5},{transform:'none',opacity:1}],{duration:1500});
 face({mouth:'grin',eye:[1,.7]});c.f(el.glSheen,[{opacity:1},{opacity:0}],{duration:800,fill:'forwards'});c.f(el.glRim,[{opacity:1},{opacity:0}],{duration:800,fill:'forwards'});await bounce(c,12);await c.w(300);});
def('peekaboo','world','Peekaboo','',async c=>{
 const g=geo(),hide=g.gapV+92,peekY=g.gapV+56,ms=d=>480+Math.max(0,d-100)*3;
 face({gaze:[6,1]});await c.w(350);face({eye:[1.2,1.2],brow:[[0,-6],[0,-6]],mouth:'o',gaze:[7,3]});ex(130,46,'!');await c.w(300);
 rail(true);
 await c.a(el.pos,[{transform:'none'},{transform:'translateY(-8px)',offset:.2},{transform:`translateY(${hide}px)`}],{duration:ms(hide),easing:'ease-in'});
 face({gaze:[7,0],brow:[[10,-2],[-10,-2]],mouth:'flat'});await c.w(1000);face({gaze:[-7,0],brow:[[10,-2],[-10,-2]],mouth:'flat'});await c.w(700);face({gaze:[0,-5],brow:[[0,-4],[0,-4]],mouth:'flat'});await c.w(600);
 await c.a(el.pos,[{transform:`translateY(${hide}px)`},{transform:`translateY(${peekY}px)`}],{duration:900});face({gaze:[7,0],mouth:'flat'});await c.w(600);face({gaze:[-7,0]});await c.w(500);face({gaze:[0,1],brow:[null,null],mouth:'smile'});await c.w(300);
 await c.a(el.pos,[{transform:`translateY(${peekY}px)`},{transform:'none'}],{duration:ms(peekY)});face({mouth:'grin',eye:[1,.75]});arm('R',146,92,-14);c.f(el.armR,[{transform:armT('R',146,90,-18)},{transform:armT('R',146,90,16)}],{duration:300,iterations:4,direction:'alternate'});await c.w(1200);});
def('edgewalk','world','Edge Walking','',async c=>{
 rail(true);ground(true);face({mouth:'smile'});
 let px=0;const g0=geo(),Y=g0.gapE+8,D=g0.roomR>=g0.roomL?1:-1,Wk=Math.max(50,Math.min(250,D>0?g0.roomR:g0.roomL)),n1=Math.max(2,Math.round(Wk/42)),n2=Math.max(3,Math.round(Wk/31));
 const walk=async(dx,steps,gaze)=>{const ms=steps*380;c.f(el.legL,[{transform:'rotate(-22deg)'},{transform:'rotate(22deg)'}],{duration:380,iterations:steps,direction:'alternate'});c.f(el.legR,[{transform:'rotate(22deg)'},{transform:'rotate(-22deg)'}],{duration:380,iterations:steps,direction:'alternate'});
  c.f(el.body,[{transform:`translateY(${G}px)`},{transform:`translateY(${G-4}px)`}],{duration:190,iterations:steps*2,direction:'alternate'});
  c.f(el.armL,[{transform:armT('L',38,164,8)},{transform:armT('L',44,160,-12)}],{duration:380,iterations:steps,direction:'alternate'});c.f(el.armR,[{transform:armT('R',132,164,-8)},{transform:armT('R',126,160,12)}],{duration:380,iterations:steps,direction:'alternate'});
  await c.a(el.pos,[{transform:T(px,Y)},{transform:T(px+dx,Y)}],{duration:ms,easing:'linear'});px+=dx;};
 await c.a(el.pos,[{transform:'none'},{transform:T(0,Y)}],{duration:500+Y*2});await c.w(200);
 await walk(D*Wk,n1);face({gaze:[7*D,0]});await c.w(500);face({gaze:[-7*D,0]});await c.w(500);face({gaze:[0,0]});
 await c.a(el.pos,[{transform:T(px,Y)},{transform:T(px,Y+24)}],{duration:800});face({mouth:'smile'});
 c.f(el.legL,[{transform:'rotate(-14deg)'},{transform:'rotate(14deg)'}],{duration:600,iterations:6,direction:'alternate'});c.f(el.legR,[{transform:'rotate(14deg)'},{transform:'rotate(-14deg)'}],{duration:600,iterations:6,direction:'alternate'});await c.w(700);
 face({head:2,hy:5,gaze:[0,8],brow:[[-8,-3],[8,-3]],mouth:'o'});arm('R',104,168,0);await c.w(500);
 el.pebble.style.opacity=1;c.f(el.pebble,[{transform:T(110,176)},{transform:T(110,330)}],{duration:1100,easing:'cubic-bezier(.5,0,1,.6)',fill:'forwards'});face({head:2,hy:6,gaze:[2,10],brow:[[-8,-3],[8,-3]],mouth:'o'});await c.w(1300);
 const sw=sweat();c.f(sw,[{opacity:0},{opacity:1}],{duration:300,fill:'forwards'});face({head:0,hy:3,gaze:[0,6],brow:[[-10,-4],[10,-4]],mouth:'wavy',lid:[.15,.15]});await c.w(900);
 arm('L',42,180,16);arm('R',128,180,-16);
 await c.a(el.pos,[{transform:T(px,Y+24)},{transform:T(px,Y+16)},{transform:T(px,Y+6)},{transform:T(px,Y)}],{duration:1400});
 c.f(el.body,[{transform:`translateY(${G}px) rotate(-6deg)`},{transform:`translateY(${G}px) rotate(6deg)`}],{duration:240,iterations:6,direction:'alternate'});await c.w(500);
 armsRest();face({head:0,hy:0,gaze:[0,6],brow:[[-8,-3],[8,-3]],mouth:'wavy'});await walk(-D*Wk,n2,0);
 face({mouth:'smile',gaze:[0,0],brow:[null,null],lid:[0,0]});arm('R',112,68,0);await c.w(500);c.f(el.armR,[{transform:armT('R',112,68,0)},{transform:armT('R',84,66,0)}],{duration:350,iterations:3,direction:'alternate'});await c.w(1000);
 armsRest();ground(false);await c.a(el.pos,[{transform:T(0,Y)},{transform:'none'}],{duration:600});face({mouth:'grin',eye:[1,.75]});await c.w(500);});
def('fall','world','Playful Fall','',async c=>{
 rail(true);ground(true);const Y=geo().gapE+8;await c.a(el.pos,[{transform:'none'},{transform:T(0,Y)}],{duration:500+Y*2});await c.w(300);
 face({mouth:'o',eye:[1.2,1.2],brow:[[0,-6],[0,-6]]});sweat();
 c.f(el.armL,[{transform:armT('L',26,100,-30)},{transform:armT('L',56,132,22)}],{duration:260,iterations:6,direction:'alternate'});c.f(el.armR,[{transform:armT('R',144,100,30)},{transform:armT('R',112,132,-22)}],{duration:260,iterations:6,direction:'alternate'});
 c.f(el.legL,[{transform:'rotate(-25deg)'},{transform:'rotate(25deg)'}],{duration:200,iterations:6,direction:'alternate'});
 await c.a(el.body,[{transform:`translateY(${G}px)`},{transform:`translateY(${G}px) rotate(11deg)`},{transform:`translateY(${G}px) rotate(-9deg)`},{transform:`translateY(${G}px) rotate(17deg)`}],{duration:1100});
 await c.a(el.body,[{transform:`translateY(${G}px) rotate(17deg)`},{transform:`translateY(${G+14}px) rotate(84deg)`,offset:.7},{transform:`translateY(${G+10}px) rotate(76deg) scale(1.08,.92)`}],{duration:520,easing:'ease-in'});
 puff(60,196,4,'#F8FAFC',14,900,-10);puff(130,196,3,'#F8FAFC',12,900,-10);const dz=dizzy(120,112);face({mouth:'wavy',gazeL:[3,-3],gazeR:[-3,3],eye:[.85,.85],lid:[.2,.2]});await c.w(1300);
 c.f(el.head,[{transform:'rotate(-8deg)'},{transform:'rotate(8deg)'}],{duration:260,iterations:4,direction:'alternate'});
 await c.a(el.body,[{transform:`translateY(${G+10}px) rotate(76deg)`},{transform:`translateY(${G+2}px) rotate(-8deg) scale(1.04,.96)`,offset:.65},{transform:`translateY(${G}px) rotate(0)`}],{duration:700});dz.remove();
 face({mouth:'smile',cheek:.5,brow:[[-8,-3],[8,-3]]});c.f(el.armL,[{transform:armT('L',66,150,0)},{transform:armT('L',52,166,0)}],{duration:300,iterations:4,direction:'alternate'});c.f(el.armR,[{transform:armT('R',104,150,0)},{transform:armT('R',118,166,0)}],{duration:300,iterations:4,direction:'alternate'});await c.w(1300);
 armsRest();ground(false);await c.a(el.pos,[{transform:T(0,Y)},{transform:'none'}],{duration:500});face({mouth:'grin',eye:[1,.75],cheek:.3});await c.w(400);});

/* ---- Screen Sitting: sits on the screen edge, legs dangling ---- */
def('sit','world','Screen Sitting','',async c=>{
 const g=geo(),Y=g.gapE+8;rail(true);ground(true);face({mouth:'smile'});
 await c.a(el.pos,[{transform:'none'},{transform:T(0,Y)}],{duration:500+Y*2});await c.w(150);
 await c.a(el.pos,[{transform:T(0,Y)},{transform:T(0,Y+26)}],{duration:700});
 face({mouth:'smile',head:2,gaze:[0,2]});
 c.f(el.legL,[{transform:'rotate(-14deg)'},{transform:'rotate(14deg)'}],{duration:700,iterations:12,direction:'alternate'});
 c.f(el.legR,[{transform:'rotate(14deg)'},{transform:'rotate(-14deg)'}],{duration:700,iterations:12,direction:'alternate'});
 c.f(el.body,[{transform:`translateY(${G}px) rotate(-2deg)`},{transform:`translateY(${G}px) rotate(2deg)`}],{duration:1400,iterations:6,direction:'alternate'});
 notes(4);await c.w(1500);face({gaze:[8,1],head:4});await c.w(1100);face({gaze:[-8,1],head:-4});await c.w(1100);
 face({gaze:[0,-6],head:0,mouth:'small',brow:[[0,-3],[0,-3]]});await c.w(900);
 face({mouth:'grin',eye:[1,.75],gaze:[0,0],brow:[null,null]});arm('R',146,96,-14);c.f(el.armR,[{transform:armT('R',146,92,-18)},{transform:armT('R',146,92,16)}],{duration:300,iterations:5,direction:'alternate'});await c.w(1500);
 armsRest();face({lid:[.5,.5],mouth:'yawn',brow:[[-4,-3],[4,-3]],head:-3});c.f(el.yawnM,[{transform:'scale(.5)'},{transform:'scale(1.2)'},{transform:'scale(.6)'}],{duration:1700,fill:'none'});await c.w(1800);
 face({mouth:'smile',lid:[.2,.2]});await c.a(el.pos,[{transform:T(0,Y+26)},{transform:T(0,Y)}],{duration:600});
 ground(false);await c.a(el.pos,[{transform:T(0,Y)},{transform:'none'}],{duration:500+Y*2});face({mouth:'grin',eye:[1,.75]});await c.w(400);});
/* ---- Little Explorer: tiptoes along the screen edge, scouts, finds a sparkle and studies it with a tiny magnifier ---- */
def('explorer','world','Little Explorer','',async c=>{
 const g=geo(),Y=g.gapE+8,D=g.roomR>=g.roomL?1:-1,room=D>0?g.roomR:g.roomL,W1=Math.max(60,Math.min(160,room-60)),UN=170/120;
 rail(true);ground(true);face({mouth:'small',brow:[[0,-3],[0,-3]]});let px=0;
 const legs=(steps)=>{c.f(el.legL,[{transform:'rotate(-18deg)'},{transform:'rotate(18deg)'}],{duration:380,iterations:steps,direction:'alternate'});c.f(el.legR,[{transform:'rotate(18deg)'},{transform:'rotate(-18deg)'}],{duration:380,iterations:steps,direction:'alternate'});
  c.f(el.body,[{transform:`translateY(${G}px)`},{transform:`translateY(${G-3}px)`}],{duration:190,iterations:steps*2,direction:'alternate'});};
 const tip=async(dx,steps,gem)=>{legs(steps);if(gem)c.f(el.gem,[{transform:T(gem[0],206,0,1)},{transform:T(gem[0]-dx*UN,206,0,1)}],{duration:steps*380,easing:'linear',fill:'forwards'});
  await c.a(el.pos,[{transform:T(px,Y)},{transform:T(px+dx,Y)}],{duration:steps*380,easing:'linear'});px+=dx;};
 await c.a(el.pos,[{transform:'none'},{transform:T(0,Y)}],{duration:500+Y*2});
 await tip(D*W1*.5,Math.max(2,Math.round(W1*.5/36)));
 face({gaze:[7*D,0],head:4*D,mouth:'small',brow:[[0,-3],[0,-3]]});await c.w(500);face({gaze:[-7*D,1],head:-3*D});await c.w(500);face({gaze:[7*D,0],head:3*D});
 arm('R',112,70,0);face({gaze:[8*D,-2],eye:[1.1,1.1],brow:[[0,-4],[0,-4]],mouth:'small',head:3*D});await c.w(1200);       // hand over the brow, scouting
 ex(130,46,'!');arm('R',140,120,10);face({eye:[1.2,1.2],mouth:'o',gaze:[8*D,5],brow:[[0,-6],[0,-6]]});
 const gx0=D>0?240:-70;el.gem.style.opacity=1;c.f(el.gem,[{transform:T(gx0,206,0,.85)},{transform:T(gx0,206,0,1.2)}],{duration:600,iterations:30,direction:'alternate'});
 await c.w(700);armsRest();face({mouth:'small',gaze:[8*D,5],head:4*D,brow:[[0,-3],[0,-3]]});
 const near=Math.min(Math.max(30,W1*.4),Math.max(30,room-W1*.5));
 el.gem.getAnimations().forEach(a=>a.cancel());el.gem.style.transform=T(gx0,206,0,1);
 await tip(D*near,Math.max(2,Math.round(near/30)),[gx0]);
 const gx=gx0-D*near*UN;                                                                                                          // where the sparkle now is, next to the Buddy
 face({head:8*D,mouth:'o',eye:[1.15,1.15],gaze:[6*D,8],brow:[[0,-5],[0,-5]]});
 await c.a(el.body,[{transform:`translateY(${G}px)`},{transform:`translateY(${G+10}px) rotate(${10*D}deg)`}],{duration:600});
 el.lens.style.opacity=1;arm('R',gx-D*8,190,0);c.f(el.lens,[{transform:T(gx-D*8,184,0,0)},{transform:T(gx-D*8,184,0,1.1)}],{duration:400,fill:'forwards'});await c.w(500);
 c.f(el.lens,[{transform:T(gx-D*8,184,0,1.1)},{transform:T(gx-D*8,186,0,1.2)}],{duration:500,iterations:4,direction:'alternate'});await c.w(1700);
 face({head:6*D,mouth:'grin',eye:[1.1,1.1],gaze:[6*D,8],cheek:.3});burst(gx,200,8,'#8B5CF6',30);await c.w(500);
 c.f(el.lens,[{transform:T(gx-D*8,186,0,1.2),opacity:1},{transform:T(gx-D*8,186,0,0),opacity:0}],{duration:300,fill:'forwards'});
 await c.a(el.body,[{transform:`translateY(${G+10}px) rotate(${10*D}deg)`},{transform:`translateY(${G}px)`}],{duration:500});armsRest();
 await c.a(el.gem,[{transform:T(gx,206,0,1.2)},{transform:T(85,156,360,0)}],{duration:700,easing:'ease-in'});c.f(el.core,[{transform:'scale(1)'},{transform:'scale(1.9)'},{transform:'scale(1)'}],{duration:700});burst(85,156,10,'#22D3EE',40);
 face({mouth:'grin',eye:[1,.7],cheek:.3,gaze:[0,0],head:0});await c.w(700);
 await tip(-px,Math.max(3,Math.round(Math.abs(px)/30)));armsRest();ground(false);await c.a(el.pos,[{transform:T(0,Y)},{transform:'none'}],{duration:500+Y*2});await c.w(300);});
/* ================= IMAGINARY OBJECTS ================= */
def('ball','obj','Play with a ball','Drops a ball, watches it bounce, kicks it up and catches it',async c=>{
 ground(true);await c.a(el.pos,[{transform:'none'},{transform:T(0,28)}],{duration:600});el.rail.style.opacity=0;
 const gy=212;el.ball.style.opacity=1;face({mouth:'smile',brow:[[0,-3],[0,-3]]});
 const seg=async(from,to,ms,ez)=>c.a(el.ball,[{transform:T(...from)},{transform:T(...to)}],{duration:ms,easing:ez});
 el.ball.style.transform=T(138,-30);
 await seg([138,-30],[138,gy],650,'cubic-bezier(.5,0,1,.6)');face({gaze:[4,4]});
 for(const h of [90,48,22]){await seg([138,gy],[138,gy-h],150+h*3,'ease-out');face({gaze:[4,-4]});await seg([138,gy-h],[138,gy],150+h*3,'ease-in');face({gaze:[4,4]});}
 await c.w(200);face({mouth:'o',eye:[1.1,1.1]});await c.a(el.legR,[{transform:'rotate(0)'},{transform:'rotate(-60deg)'},{transform:'rotate(0)'}],{duration:380});
 const up=c.a(el.ball,[{transform:T(138,gy)},{transform:T(150,70)}],{duration:560,easing:'ease-out'});face({gaze:[3,-7],head:-4});await up;
 await c.a(el.ball,[{transform:T(150,70)},{transform:T(85,150)}],{duration:520,easing:'ease-in'});arm('L',72,150,0);arm('R',98,150,0);face({mouth:'grin',eye:[1,.7],head:0,gaze:[0,3]});await c.w(700);
 burst(85,150,8);el.ball.style.opacity=0;armsRest();await c.w(500);ground(false);},{});
def('examine','obj','Pick up & examine','Spots a crystal, picks it up, studies it, tucks it into its core',async c=>{
 ground(true);await c.a(el.pos,[{transform:'none'},{transform:T(0,28)}],{duration:500});el.crystal.style.transform=T(150,206);el.crystal.style.opacity=1;
 c.f(el.crystal,[{transform:T(150,206,0,1)},{transform:T(150,206,0,1.18)}],{duration:700,iterations:Infinity,direction:'alternate'});
 face({head:10,brow:[[0,0],[-10,-7]],mouth:'small',gaze:[7,5]});await c.w(900);
 await c.a(el.body,[{transform:`translateY(${G}px)`},{transform:`translateY(${G}px) rotate(11deg) translateX(8px)`}],{duration:500});arm('R',150,204,0);await c.w(500);
 live.forEach(a=>{try{if(a.effect&&a.effect.target===el.crystal)a.cancel()}catch(e){}});
 c.f(el.body,[{transform:`translateY(${G}px) rotate(11deg) translateX(8px)`},{transform:`translateY(${G}px)`}],{duration:500,fill:'forwards'});
 const lift=c.a(el.crystal,[{transform:T(150,206,0,1)},{transform:T(118,112,360,1.5)}],{duration:900});arm('R',118,118,0);face({head:6,brow:[[0,-5],[0,-5]],mouth:'o',gaze:[5,4],eye:[1.15,1.15]});await lift;
 c.f(el.crystal,[{transform:T(118,112,360,1.5)},{transform:T(118,112,720,1.6)}],{duration:1500,fill:'forwards'});await c.w(1500);face({head:0,mouth:'grin',eye:[1,.7],gaze:[3,3]});await c.w(400);
 await c.a(el.crystal,[{transform:T(118,112,720,1.6)},{transform:T(85,156,720,0)}],{duration:500,easing:'ease-in'});c.f(el.core,[{transform:'scale(1)'},{transform:'scale(1.9)'},{transform:'scale(1)'}],{duration:700});burst(85,156,10,'#22D3EE',40);armsRest();await c.w(900);ground(false);});
def('throw','obj','Throw & catch','Tosses a star straight up, watches it spin, catches it with both hands',async c=>{
 ground(true);await c.a(el.pos,[{transform:'none'},{transform:T(0,28)}],{duration:500});el.rail.style.opacity=0;face({mouth:'smile'});
 el.star.style.opacity=1;el.star.style.transform=T(138,164);arm('R',138,166,0);await c.w(500);
 await c.a(el.armR,[{transform:armT('R',138,166,0)},{transform:armT('R',146,184,-12)}],{duration:350});face({mouth:'grin',gaze:[3,-6],head:-4});
 c.f(el.armR,[{transform:armT('R',146,184,-12)},{transform:armT('R',134,130,0)}],{duration:260,fill:'forwards'});
 await c.a(el.star,[{transform:T(138,164,0,1)},{transform:T(110,-80,720,1.3)}],{duration:900,easing:'ease-out'});arm('L',70,142,0);arm('R',100,142,0);face({gaze:[0,-8],head:-5,mouth:'o'});await c.w(250);
 await c.a(el.star,[{transform:T(110,-80,720,1.3)},{transform:T(85,142,1000,1.2)}],{duration:800,easing:'ease-in'});face({mouth:'grin',gaze:[0,3],head:0,eye:[1,.7]});burst(85,142,10,'#F8FAFC',44);await c.a(el.body,[{transform:`translateY(${G}px)`},{transform:`translateY(${G+6}px) scale(1.04,.95)`},{transform:`translateY(${G}px)`}],{duration:300});await c.w(500);
 el.star.style.opacity=0;armsRest();ground(false);});
def('floatobj','obj','Floating object','A small gem orbits its head; it tries to catch it, misses, then pokes it',async c=>{
 el.gem.style.opacity=1;const orbit=(t)=>[0,1,2,3,4,5,6,7,8].map(i=>{const a=i/8*6.283;return{transform:T(85+Math.cos(a)*64,76+Math.sin(a)*26,a*57,1+Math.sin(a)*.12)};});
 face({mouth:'o',brow:[[0,-4],[0,-4]],eye:[1.1,1.1]});c.f(el.gem,[{transform:T(150,100,0,0)},{transform:T(149,76)}],{duration:400,fill:'forwards'});await c.w(500);
 const o=c.a(el.gem,orbit(),{duration:3600,iterations:1,easing:'linear'});[[6,-3],[0,-6],[-6,-3],[0,3],[6,-3],[0,-6]].forEach((g,i)=>setTimeout(()=>{if(el.gem.isConnected)face({gaze:g,head:g[0]*.8,mouth:'small'});},i*600));await o;
 face({gaze:[6,-1],head:5,mouth:'small'});await c.w(300);arm('R',124,96,-20);await c.a(el.gem,[{transform:T(149,76)},{transform:T(140,96)}],{duration:400});
 await c.a(el.armR,[{transform:armT('R',124,98,-20)},{transform:armT('R',140,96,10)}],{duration:260});await c.a(el.gem,[{transform:T(140,96)},{transform:T(150,40,90)}],{duration:260,easing:'ease-out'});
 face({brow:[[0,-6],[-8,-6]],mouth:'flat',gaze:[6,-5],head:6});armsRest();await c.w(900);
 await c.a(el.gem,[{transform:T(150,40,90)},{transform:T(142,92,0,1)}],{duration:700});c.f(el.gem,[{transform:T(142,92)},{transform:T(142,86)}],{duration:700,iterations:6,direction:'alternate'});await c.w(500);
 arm('R',132,98,0);await c.w(400);await c.a(el.armR,[{transform:armT('R',132,98,0)},{transform:armT('R',138,96,6)},{transform:armT('R',132,98,0)}],{duration:260});
 c.f(el.gem,[{transform:T(142,92,0,1)},{transform:T(150,88,40,1.3)},{transform:T(142,92,0,1)}],{duration:500});burst(142,92,6,'#8B5CF6',24);face({mouth:'grin',eye:[1,.7],gaze:[5,0],head:0,brow:[null,null]});await c.w(900);armsRest();await c.w(300);});
/* ================= SELF-INTERACTION ================= */
def('stretch','self','Stretch','Arms overhead, body stretches, trembles, relaxes with a sleepy yawn',async c=>{
 face({lid:[.45,.45],mouth:'yawn',brow:[[-4,-3],[4,-3]],head:-4,hy:-3});arm('L',50,34,0);arm('R',120,34,0);
 c.f(el.yawnM,[{transform:'scale(.5)'},{transform:'scale(1.2)'},{transform:'scale(.6)'}],{duration:1900,fill:'none'});
 await c.a(el.body,[{transform:T(0,0)},{transform:'translateY(-4px) scale(.96,1.09)'}],{duration:900});
 c.f(el.body,[{transform:'translateY(-4px) scale(.96,1.09)'},{transform:'translateX(2px) translateY(-4px) scale(.96,1.09)'}],{duration:90,iterations:8,direction:'alternate'});await c.w(800);
 await c.a(el.body,[{transform:'translateY(-4px) scale(.96,1.09)'},{transform:'translateY(3px) scale(1.04,.95)'},{transform:T(0,0)}],{duration:600});armsRest();face({lid:[.3,.3],mouth:'smile',head:0});await c.w(500);face({});await c.w(300);});
def('hands','self','Examine its hands','Looks cross-eyed at its own hands, wiggles them, claps once',async c=>{
 face({gaze:[0,5],brow:[[0,-4],[0,-4]],mouth:'small'});arm('L',72,108,0);arm('R',98,108,0);await c.w(800);
 face({gazeL:[4,6],gazeR:[-4,6],eye:[1.1,1.1],mouth:'small',brow:[[0,-5],[0,-5]]});
 c.f(el.armL,[{transform:armT('L',72,108,-14)},{transform:armT('L',72,108,14)}],{duration:260,iterations:6,direction:'alternate'});c.f(el.armR,[{transform:armT('R',98,108,14)},{transform:armT('R',98,108,-14)}],{duration:260,iterations:6,direction:'alternate'});await c.w(1600);
 await c.a(el.armL,[{transform:armT('L',72,108,0)},{transform:armT('L',72,108,0)}],{duration:10});
 arm('L',78,112,0);arm('R',92,112,0);await c.w(300);await c.a(el.body,[{transform:T(0,0)},{transform:'translateY(-4px) scale(1.04)'},{transform:T(0,0)}],{duration:350});burst(85,112,6,'#F8FAFC',24);face({mouth:'o',eye:[1.2,1.2],gaze:[0,3]});await c.w(700);
 face({mouth:'grin',eye:[1,.7],gaze:[0,0],brow:[null,null]});armsRest();await c.w(600);});
def('adjust','self','Adjust its position','Shuffles sideways with tiny hops, checks the result, nods',async c=>{
 face({gaze:[0,7],head:2,hy:2,brow:[[0,-2],[0,-2]],mouth:'flat'});await c.w(500);
 for(const [dx,h] of [[16,8],[-6,5]]){await c.a(el.pos,[{transform:'translateX(0)'},{transform:`translateX(${dx/2}px) translateY(-${h}px)`},{transform:`translateX(${dx}px)`}],{duration:420,easing:'ease-out'});await c.w(180);await c.a(el.pos,[{transform:`translateX(${dx}px)`},{transform:`translateX(${dx}px)`}],{duration:10});}
 face({gaze:[0,0],head:0,hy:0,mouth:'smile',brow:[null,null]});await c.a(el.body,[{transform:T(0,0)},{transform:T(0,4,0)},{transform:T(0,-2)},{transform:T(0,0)}],{duration:700});face({mouth:'grin',eye:[1,.75]});await c.w(500);});
def('poses','self','Funny poses','Hero pose with raised chin, then a muscle flex with a sparkle',async c=>{
 face({mouth:'grin',brow:[[8,-2],[-8,-2]],head:-5,hy:-2});arm('L',42,152,-38);arm('R',128,152,38);c.f(el.orbG,[{transform:'scale(1)'},{transform:'scale(1.6)'},{transform:'scale(1)'}],{duration:900});await c.a(el.body,[{transform:T(0,0)},{transform:'translateY(-3px) scale(1.04)'}],{duration:500});burst(46,52,5,'#F8FAFC',20);await c.w(1500);
 armsRest();await c.a(el.body,[{transform:'translateY(-3px) scale(1.04)'},{transform:T(0,0)}],{duration:300});
 face({mouth:'wavy',brow:[[10,-3],[-10,-3]],head:0,eye:[1,.85],cheek:.2});arm('L',28,98,-40);arm('R',142,98,40);
 c.f(el.body,[{transform:T(0,0,-3,1.0)},{transform:T(0,-2,3,1.05)}],{duration:380,iterations:5,direction:'alternate'});await c.w(1800);burst(30,92,4,'#22D3EE',18);burst(140,92,4,'#22D3EE',18);await c.w(500);armsRest();face({mouth:'grin',eye:[1,.7],cheek:.2});await c.w(500);});
def('spin','self','Spin trick','Crouches, jumps, spins in mid-air and lands with a small bow',async c=>{
 face({mouth:'grin',brow:[[-4,-3],[4,-3]]});await c.a(el.body,[{transform:T(0,0)},{transform:'translateY(8px) scale(1.1,.88)'}],{duration:320});
 const j=c.a(el.body,[{transform:'translateY(8px) scale(1.1,.88)'},{transform:'translateY(-38px) scale(.95,1.08)',offset:.4},{transform:'translateY(-30px) scaleX(-1)',offset:.6},{transform:'translateY(0) scale(1.08,.92)'}],{duration:1000,easing:'ease-in-out'});
 arm('L',24,110,-20);arm('R',146,110,20);await c.w(250);burst(85,80,8,'#22D3EE',48,1.1);await c.w(300);burst(85,80,8,'#8B5CF6',48,1.1);await j;armsRest();
 await c.a(el.body,[{transform:T(0,0)},{transform:T(0,6,16)},{transform:T(0,0)}],{duration:900});face({mouth:'smile'});await c.w(300);});
/* ================= MAGIC ================= */
def('magic','magic','Magic trick','Takes out a wand, conjures a tiny scholarship scroll, takes a bow',async c=>{
 face({mouth:'smile',brow:[[-6,-3],[6,-3]]});arm('R',146,100,-10);el.wand.style.opacity=1;c.f(el.wand,[{transform:'scale(0)'},{transform:'scale(1.2)',offset:.6},{transform:'scale(1)'}],{duration:350,fill:'forwards'});await c.w(600);
 await c.a(el.armR,[{transform:armT('R',146,100,-10)},{transform:armT('R',150,70,18)},{transform:armT('R',136,96,-22)},{transform:armT('R',150,64,16)}],{duration:900});
 burst(136,52,10,'#22D3EE',36);puff(120,82,4,'#F8FAFC',16,900,-12);el.scroll.style.opacity=1;
 c.f(el.scroll,[{transform:T(120,88,0,0)},{transform:T(120,70,0,1.3),offset:.5},{transform:T(120,64,0,1)}],{duration:700,fill:'forwards'});face({mouth:'o',eye:[1.15,1.15],brow:[[0,-6],[0,-6]]});await c.w(900);
 c.f(el.scroll,[{transform:T(120,64,0,1)},{transform:T(120,58,0,1)}],{duration:900,iterations:3,direction:'alternate'});face({mouth:'grin',eye:[1,.75]});arm('L',24,120,-30);arm('R',148,120,30);
 await c.a(el.body,[{transform:T(0,0)},{transform:T(0,6,14)},{transform:T(0,0)}],{duration:900});burst(120,60,8,'#8B5CF6',34);await c.w(900);
 await c.a(el.scroll,[{transform:T(120,58,0,1),opacity:1},{transform:T(120,10,0,.4),opacity:0}],{duration:700});armsRest();el.wand.style.opacity=0;await c.w(300);});
def('wave','mini','Welcome wave','',async c=>{face({mouth:'grin',eye:[1,.75],cheek:.15});arm('R',148,84,-16);
 c.f(el.armR,[{transform:armT('R',148,82,-26)},{transform:armT('R',148,82,16)}],{duration:300,iterations:8,direction:'alternate'});
 await c.a(el.body,[{transform:T(0,0)},{transform:T(0,-6,3)},{transform:T(0,0)}],{duration:800});await c.w(1700);armsRest();},{mood:1,fp:{mouth:'grin',eye:[1,.75]}});
def('thumbs','mini','Thumbs-up','',async c=>{face({mouth:'grin',eye:[1,.7],cheek:.2});arm('R',150,100,-6);el.thumb.style.opacity=1;
 c.f(el.thumb,[{transform:'scale(0)'},{transform:'scale(1.3)',offset:.6},{transform:'scale(1)'}],{duration:350,fill:'forwards'});
 await c.a(el.body,[{transform:T(0,0)},{transform:'translateY(-7px) scale(.98,1.04)'},{transform:T(0,0)}],{duration:550,easing:'ease-out'});burst(150,66,5,'#22D3EE',22);await c.w(1000);el.thumb.style.opacity=0;armsRest();},{mood:1,fp:{mouth:'grin',eye:[1,.7]}});
def('cheer','mini','Small cheer','',async c=>{face({mouth:'grin',eye:[1.1,.8],cheek:.2,brow:[[-6,-4],[6,-4]]});arm('L',26,92,-10);arm('R',144,92,10);
 await bounce(c,18,520);burst(85,56,6,'#22D3EE',40,1.1);await bounce(c,14,460);burst(85,56,6,'#8B5CF6',36,1);await c.w(300);armsRest();},{mood:1,fp:{mouth:'grin',eye:[1.1,.8]}});
def('shrug','mini','Shrug','',async c=>{face({head:7,brow:[[0,-5],[0,-5]],mouth:'flat',gaze:[-4,-2]});arm('L',22,136,-24);arm('R',148,136,24);
 await c.a(el.body,[{transform:T(0,0)},{transform:T(0,-4,0,1.02)},{transform:T(0,0)}],{duration:700});await c.w(600);face({head:-5,mouth:'wavy',brow:[[0,-4],[0,-4]]});await c.w(500);armsRest();face({mouth:'smile'});await c.w(300);},{mood:1,fp:{head:7,brow:[[0,-5],[0,-5]],mouth:'flat'}});
def('nod','mini','Nod','',async c=>{face({mouth:'smile',eye:[1,.8]});for(let i=0;i<2;i++)await c.a(el.head,[{transform:'translateY(0)'},{transform:'translateY(5px)'},{transform:'translateY(0)'}],{duration:320});await c.w(250);},{mood:1,fp:{mouth:'smile',eye:[1,.8]}});
def('clap','mini','Applause','',async c=>{face({mouth:'grin',eye:[1.1,.75],cheek:.25});arm('L',64,118,0);arm('R',106,118,0);await c.w(400);
 c.f(el.armL,[{transform:armT('L',66,118,0)},{transform:armT('L',82,118,0)}],{duration:200,iterations:12,direction:'alternate'});c.f(el.armR,[{transform:armT('R',104,118,0)},{transform:armT('R',88,118,0)}],{duration:200,iterations:12,direction:'alternate'});
 for(let i=0;i<4;i++)setTimeout(()=>{if(el.fxTmp.isConnected)burst(85,118,3,'#F8FAFC',18,.8,500);},i*600);await c.w(2400);
 arm('L',24,96,-14);arm('R',146,96,14);await bounce(c,22,560);burst(85,56,10,'#22D3EE',50,1.2);burst(85,56,6,'#8B5CF6',40,1);await c.w(400);armsRest();},{mood:1,fp:{mouth:'grin',eye:[1.1,.75]}});
def('ponder','mini','Ponder','',async c=>{face({head:9,brow:[[0,0],[-10,-6]],mouth:'small',gaze:[-5,-4]});arm('R',100,122,0);await c.w(1100);face({head:6,brow:[[0,-4],[-6,-5]],mouth:'flat',gaze:[5,-5]});await c.w(900);armsRest();face({mouth:'smile'});await c.w(250);},{mood:1,fp:{head:9,brow:[[0,0],[-10,-6]],mouth:'small'}});
def('alert','mini','Heads-up','',async c=>{face({eye:[1.2,1.2],brow:[[0,-6],[0,-6]],mouth:'o'});ex(130,46,'!');
 await c.a(el.body,[{transform:T(0,0)},{transform:'translateY(-12px) scale(.97,1.05)'},{transform:T(0,0)}],{duration:480,easing:'ease-out'});await c.w(900);face({mouth:'small',brow:[[0,-3],[0,-3]]});await c.w(500);},{mood:1,fp:{eye:[1.2,1.2],mouth:'o'}});
def('look','mini','Look around','',async c=>{face({gaze:[-7,0],head:-3});await c.w(600);face({gaze:[7,1],head:3});await c.w(700);face({lid:[1,1]});await c.w(180);face({gaze:[0,0]});await c.w(400);},{mood:1,fp:{gaze:[-7,0]}});
def('hum','mini','Hum along','',async c=>{face({mouth:'small',eye:[1,.85]});notes(3);c.f(el.body,[{transform:T(-3,0,-3)},{transform:T(3,-2,3)}],{duration:700,iterations:4,direction:'alternate'});await c.w(2800);},{mood:1,fp:{mouth:'small',eye:[1,.85]}});
def('settle','world','Settle down','',async c=>{const g=geo(),Y=g.gapE+8;rail(true);ground(true);face({mouth:'smile',lid:[.25,.25]});
 await c.a(el.pos,[{transform:'none'},{transform:T(0,Y+30)}],{duration:900+Y*2});face({mouth:'smile',head:2,lid:[.2,.2],gaze:[0,3]});
 c.f(el.legL,[{transform:'rotate(-6deg)'},{transform:'rotate(6deg)'}],{duration:1800,iterations:1000,direction:'alternate'});
 for(;;){await c.w(4200);face({mouth:'smile',head:2,lid:[1,1],gaze:[0,3]});await c.w(160);face({mouth:'smile',head:2,lid:[.2,.2],gaze:[0,3]});}});

window.CSBuddyFX = {
  ids: ORDER, A: A, play: play, stop: stop, hold: hold, busy: function () { return current; },
  isMood: function (id) { return !!(A[id] && A[id].mood); }, has: function (id) { return !!A[id]; },
  setReduced: function (v) { RM = !!v; if (RM && current) stop(); },
  clear: function () { neutral(); }
};
neutral();
})();
