/* Career Scholar 3D hero: a dotted Earth with routes from South Asia to study and work
   destinations, an orbiting graduation cap and a star field. Progressive enhancement:
   the SVG globe stays in place if WebGL is missing, and motion respects reduced-motion. */
import {
  WebGLRenderer, Scene, PerspectiveCamera, Group, SphereGeometry, Mesh, MeshBasicMaterial,
  BufferGeometry, Float32BufferAttribute, Points, ShaderMaterial, AdditiveBlending, BackSide,
  Vector3, CubicBezierCurve3, TubeGeometry, RingGeometry, DoubleSide, BoxGeometry,
  CylinderGeometry, MeshStandardMaterial, AmbientLight, DirectionalLight, Color, MathUtils,
} from "three";
import { LAND_W, LAND_H, LAND_B64 } from "./land.js";

const figure = document.querySelector(".hero-figure");
const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");

function landLookup() {
  const bin = atob(LAND_B64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return (lat, lon) => {
    const r = Math.min(LAND_H - 1, Math.max(0, Math.floor((90 - lat) / 180 * LAND_H)));
    const c = Math.min(LAND_W - 1, Math.max(0, Math.floor((lon + 180) / 360 * LAND_W)));
    const i = r * LAND_W + c;
    return (bytes[i >> 3] >> (7 - (i & 7))) & 1;
  };
}

function toVec(lat, lon, r = 1) {
  const phi = (90 - lat) * MathUtils.DEG2RAD;
  const theta = (lon + 180) * MathUtils.DEG2RAD;
  return new Vector3(-r * Math.sin(phi) * Math.cos(theta), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(theta));
}

const ORIGINS = [[33.7, 73.1], [28.6, 77.2]]; // Islamabad, Delhi
const PLACES = [
  [51.5, -0.1], [47.5, 19.0], [53.2, 6.6], [47.4, 8.5], [55.7, 12.6], [22.3, 39.1], [22.3, 114.2],
  [42.4, -71.1], [43.7, -79.4], [-33.9, 151.2], [35.7, 139.7], [37.5, 127.0], [1.3, 103.8], [52.5, 13.4],
];

const DOT_VS = `
  uniform float uSize; uniform float uPixel; attribute float aSeed; varying float vFacing; varying float vSeed;
  void main() {
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vec3 n = normalize(normalMatrix * normalize(position));
    vFacing = dot(n, normalize(-mv.xyz)); vSeed = aSeed;
    gl_PointSize = uSize * uPixel * (1.0 / -mv.z);
    gl_Position = projectionMatrix * mv;
  }`;
const DOT_FS = `
  uniform float uTime; varying float vFacing; varying float vSeed;
  void main() {
    vec2 c = gl_PointCoord - 0.5; float d = length(c); if (d > 0.5) discard;
    float edge = smoothstep(0.5, 0.15, d);
    float tw = 0.75 + 0.25 * sin(uTime * 1.6 + vSeed * 40.0);
    vec3 col = mix(vec3(0.36, 0.55, 0.80), vec3(0.37, 0.92, 0.83), vSeed);
    float a = min(1.0, edge * smoothstep(-0.05, 0.35, vFacing) * tw * 1.25);
    gl_FragColor = vec4(col, a);
  }`;
const ATM_VS = `varying vec3 vN; varying vec3 vV;
  void main() { vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`;
const ATM_FS = `varying vec3 vN; varying vec3 vV;
  void main() { float f = pow(1.0 - abs(dot(vN, vV)), 2.6); gl_FragColor = vec4(0.18, 0.83, 0.75, 1.0) * f * 1.15; }`;
const STAR_FS = `uniform float uTime; varying float vSeed; varying float vFacing;
  void main() { vec2 c = gl_PointCoord - 0.5; float d = length(c); if (d > 0.5) discard;
    float a = smoothstep(0.5, 0.0, d) * (0.35 + 0.35 * sin(uTime * 0.8 + vSeed * 60.0)); gl_FragColor = vec4(0.85, 0.92, 1.0, a); }`;

function build(canvas) {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  renderer.setClearColor(0x000000, 0);
  const scene = new Scene();
  const camera = new PerspectiveCamera(34, 1, 0.1, 100);
  camera.position.set(0, 0, 4.9);

  const world = new Group();          // tilt + scroll
  const globe = new Group();          // spin
  world.add(globe);
  scene.add(world);

  // dark core so back-facing dots and arcs are hidden
  globe.add(new Mesh(new SphereGeometry(0.985, 64, 48), new MeshBasicMaterial({ color: 0x0c2242 })));

  // land dots on a Fibonacci sphere
  const isLand = landLookup();
  const pos = [], seed = [];
  const N = 16000, golden = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < N; i++) {
    const y = 1 - (i / (N - 1)) * 2, rad = Math.sqrt(1 - y * y), th = golden * i;
    const x = Math.cos(th) * rad, z = Math.sin(th) * rad;
    const lat = Math.asin(y) * MathUtils.RAD2DEG;
    const lon = Math.atan2(z, -x) * MathUtils.RAD2DEG - 180;
    const lonN = ((lon + 540) % 360) - 180;
    if (!isLand(lat, lonN)) continue;
    pos.push(x, y, z); seed.push(Math.random());
  }
  const dotGeo = new BufferGeometry();
  dotGeo.setAttribute("position", new Float32BufferAttribute(pos, 3));
  dotGeo.setAttribute("aSeed", new Float32BufferAttribute(seed, 1));
  const dotMat = new ShaderMaterial({
    vertexShader: DOT_VS, fragmentShader: DOT_FS, transparent: true, depthWrite: false,
    uniforms: { uSize: { value: 0.036 }, uPixel: { value: 600 }, uTime: { value: 0 } },
  });
  globe.add(new Points(dotGeo, dotMat));

  // atmosphere glow
  world.add(new Mesh(new SphereGeometry(1.16, 64, 48), new ShaderMaterial({
    vertexShader: ATM_VS, fragmentShader: ATM_FS, side: BackSide, blending: AdditiveBlending, transparent: true, depthWrite: false,
  })));

  // routes
  const routes = [];
  const routeMat = new MeshBasicMaterial({ color: 0x5eead4, transparent: true, opacity: 0.9 });
  const cometMat = new MeshBasicMaterial({ color: 0xffffff });
  const markerMat = new MeshBasicMaterial({ color: 0xfbbf24 });
  const ringMat = new MeshBasicMaterial({ color: 0xfbbf24, transparent: true, side: DoubleSide, depthWrite: false });
  PLACES.forEach(([lat, lon], i) => {
    const o = ORIGINS[i % 2];
    const a = toVec(o[0], o[1], 1.0), b = toVec(lat, lon, 1.0);
    const dist = a.angleTo(b);
    const lift = 1 + 0.18 + dist * 0.22;
    const c1 = a.clone().lerp(b, 0.28).normalize().multiplyScalar(lift);
    const c2 = a.clone().lerp(b, 0.72).normalize().multiplyScalar(lift);
    const curve = new CubicBezierCurve3(a, c1, c2, b);
    const tube = new TubeGeometry(curve, 64, 0.0055, 6, false);
    const mesh = new Mesh(tube, routeMat);
    mesh.geometry.setDrawRange(0, 0);
    globe.add(mesh);
    const comet = new Mesh(new SphereGeometry(0.016, 12, 8), cometMat);
    globe.add(comet);
    const marker = new Mesh(new SphereGeometry(0.018, 12, 8), markerMat);
    marker.position.copy(b.clone().multiplyScalar(1.004));
    globe.add(marker);
    const ring = new Mesh(new RingGeometry(0.02, 0.028, 32), ringMat.clone());
    ring.position.copy(b.clone().multiplyScalar(1.006));
    ring.lookAt(b.clone().multiplyScalar(2));
    globe.add(ring);
    routes.push({ curve, mesh, comet, ring, total: tube.index.count, delay: i * 0.55, period: 7.7 });
  });
  // origin beacons
  ORIGINS.forEach(([lat, lon]) => {
    const p = toVec(lat, lon, 1.006);
    const m = new Mesh(new SphereGeometry(0.03, 16, 12), new MeshBasicMaterial({ color: 0x2dd4bf }));
    m.position.copy(p); globe.add(m);
  });

  // orbiting graduation cap
  const cap = new Group();
  const capMat = new MeshStandardMaterial({ color: 0x2a4f82, emissive: 0x0e2f57, emissiveIntensity: 0.7, roughness: 0.4, metalness: 0.15 });
  const board = new Mesh(new BoxGeometry(0.36, 0.022, 0.36), capMat);
  board.rotation.y = Math.PI / 4;
  const skull = new Mesh(new CylinderGeometry(0.12, 0.135, 0.1, 32), capMat);
  skull.position.y = -0.06;
  const button = new Mesh(new CylinderGeometry(0.018, 0.018, 0.012, 16), new MeshStandardMaterial({ color: 0xfbbf24 }));
  button.position.y = 0.016;
  const cord = new Mesh(new CylinderGeometry(0.005, 0.005, 0.2, 8), new MeshStandardMaterial({ color: 0xfbbf24 }));
  cord.position.set(0.17, -0.07, 0); 
  const tassel = new Mesh(new CylinderGeometry(0.012, 0.022, 0.06, 12), new MeshStandardMaterial({ color: 0xfbbf24 }));
  tassel.position.set(0.17, -0.18, 0);
  cap.add(board, skull, button, cord, tassel);
  const capOrbit = new Group();
  capOrbit.rotation.z = 0.28; capOrbit.rotation.x = -0.75;
  cap.scale.setScalar(0.8);
  capOrbit.add(cap);
  world.add(capOrbit);
  scene.add(new AmbientLight(0xbcd3f0, 1.1));
  const sun = new DirectionalLight(0xffffff, 2.4); sun.position.set(2, 3, 4); scene.add(sun);
  const rim = new DirectionalLight(0x2dd4bf, 1.6); rim.position.set(-3, -1, -2); scene.add(rim);

  // stars
  const sp = [], ss = [];
  for (let i = 0; i < 380; i++) {
    const v = new Vector3().randomDirection().multiplyScalar(3.2 + Math.random() * 3);
    if (v.z > 2.2) v.z = -v.z;
    sp.push(v.x, v.y, v.z); ss.push(Math.random());
  }
  const starGeo = new BufferGeometry();
  starGeo.setAttribute("position", new Float32BufferAttribute(sp, 3));
  starGeo.setAttribute("aSeed", new Float32BufferAttribute(ss, 1));
  const starMat = new ShaderMaterial({ vertexShader: DOT_VS, fragmentShader: STAR_FS, transparent: true, depthWrite: false,
    blending: AdditiveBlending, uniforms: { uSize: { value: 0.035 }, uPixel: { value: 600 }, uTime: { value: 0 } } });
  const stars = new Points(starGeo, starMat);
  scene.add(stars);

  // face South Asia toward the viewer
  const facing = toVec(30, 75);
  const baseYaw = Math.atan2(-facing.x, facing.z);
  globe.rotation.y = baseYaw;
  world.rotation.x = 0.42;

  return { renderer, scene, camera, world, globe, cap, capOrbit, routes, dotMat, starMat, stars, baseYaw };
}

function start() {
  if (!figure) return;
  const canvas = document.createElement("canvas");
  canvas.className = "hero-canvas";
  canvas.setAttribute("aria-hidden", "true");
  let s;
  try { s = build(canvas); } catch (e) { return; }  // no WebGL: keep the SVG globe
  figure.appendChild(canvas);
  figure.classList.add("has-3d");

  const hero = figure.closest(".hero") || figure;
  const state = { visible: true, pageVisible: !document.hidden, t: 0, last: performance.now(),
    tiltX: 0, tiltY: 0, targetX: 0, targetY: 0, drag: 0, vel: 0, dragging: false, lastX: 0, scroll: 0 };

  function resize() {
    const w = figure.clientWidth || 1, h = figure.clientHeight || 1;
    const dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    s.renderer.setPixelRatio(dpr);
    s.renderer.setSize(w, h, false);
    s.camera.aspect = w / h; s.camera.updateProjectionMatrix();
    s.dotMat.uniforms.uPixel.value = h * dpr * 0.5;
    s.starMat.uniforms.uPixel.value = h * dpr * 0.5;
    if (reduce.matches) render(0);
  }

  function updateRoutes(t) {
    s.routes.forEach((r) => {
      const local = reduce.matches ? 2.2 : ((t - r.delay) % r.period + r.period) % r.period;
      const grow = MathUtils.clamp(local / 1.6, 0, 1);
      const fade = local > 5.4 ? MathUtils.clamp(1 - (local - 5.4) / 1.2, 0, 1) : 1;
      const count = Math.floor(r.total * (reduce.matches ? 1 : grow) / 3) * 3;
      r.mesh.geometry.setDrawRange(0, count);
      r.mesh.visible = fade > 0.01;
      const showComet = !reduce.matches && grow > 0 && grow < 1;
      r.comet.visible = showComet;
      if (showComet) r.comet.position.copy(r.curve.getPoint(grow));
      const pulse = reduce.matches ? 0.5 : ((local - 1.6) / 1.4);
      const on = reduce.matches || (pulse > 0 && pulse < 1);
      r.ring.visible = on;
      if (on) { const k = 1 + (reduce.matches ? 0.5 : pulse) * 2.2; r.ring.scale.setScalar(k); r.ring.material.opacity = reduce.matches ? 0.6 : 1 - pulse; }
    });
  }

  function render(dt) {
    const t = state.t;
    s.dotMat.uniforms.uTime.value = t; s.starMat.uniforms.uTime.value = t;
    updateRoutes(t);
    const motion = !reduce.matches;
    // gentle sway around South Asia, plus drag inertia
    if (motion && !state.dragging) { state.drag += state.vel * dt; state.vel *= Math.pow(0.04, dt); state.drag *= Math.pow(0.55, dt); }
    const sway = motion ? Math.sin(t * 0.18) * 0.55 : 0;
    s.globe.rotation.y = s.baseYaw + sway + state.drag + state.scroll * 0.9;
    state.tiltX += (state.targetX - state.tiltX) * Math.min(1, dt * 3);
    state.tiltY += (state.targetY - state.tiltY) * Math.min(1, dt * 3);
    s.world.rotation.x = 0.42 + state.tiltY * 0.18 - state.scroll * 0.25;
    s.world.rotation.z = state.tiltX * -0.08;
    s.world.position.y = state.scroll * 0.35;
    s.camera.position.z = 4.9 + state.scroll * 1.2;
    // cap orbit
    const ang = motion ? t * 0.45 : 0.9;
    s.cap.position.set(Math.cos(ang) * 1.38, Math.sin(t * 0.9) * (motion ? 0.06 : 0), Math.sin(ang) * 1.38);
    s.cap.rotation.set(0.25 + (motion ? Math.sin(t * 0.7) * 0.18 : 0), -ang + Math.PI / 2, (motion ? Math.cos(t * 0.6) * 0.12 : 0.1));
    s.stars.rotation.y = t * 0.01;
    s.renderer.render(s.scene, s.camera);
  }

  let raf = 0;
  function loop(now) {
    raf = 0;
    const dt = Math.min(0.05, (now - state.last) / 1000);
    state.last = now; state.t += dt;
    render(dt);
    schedule();
  }
  function schedule() {
    if (!raf && state.visible && state.pageVisible && !reduce.matches) raf = requestAnimationFrame(loop);
  }

  new ResizeObserver(resize).observe(figure);
  new IntersectionObserver((es) => { state.visible = es[0].isIntersecting; state.last = performance.now(); schedule(); }).observe(figure);
  document.addEventListener("visibilitychange", () => { state.pageVisible = !document.hidden; state.last = performance.now(); schedule(); });
  reduce.addEventListener?.("change", () => { resize(); render(0); schedule(); });

  // pointer tilt over the hero, horizontal drag on the globe
  hero.addEventListener("pointermove", (e) => {
    if (reduce.matches || e.pointerType !== "mouse") return;
    const r = hero.getBoundingClientRect();
    state.targetX = (e.clientX - r.left) / r.width * 2 - 1;
    state.targetY = (e.clientY - r.top) / r.height * 2 - 1;
  });
  hero.addEventListener("pointerleave", () => { state.targetX = 0; state.targetY = 0; });
  canvas.addEventListener("pointerdown", (e) => {
    if (reduce.matches) return;
    state.dragging = true; state.lastX = e.clientX; state.vel = 0;
    canvas.setPointerCapture(e.pointerId); canvas.classList.add("grabbing");
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!state.dragging) return;
    const dx = (e.clientX - state.lastX) / canvas.clientWidth * 3.2;
    state.lastX = e.clientX; state.drag += dx; state.vel = dx * 60;
  });
  const end = () => { state.dragging = false; canvas.classList.remove("grabbing"); };
  canvas.addEventListener("pointerup", end); canvas.addEventListener("pointercancel", end);

  // scroll: the globe drifts back and turns as the hero leaves the screen
  const onScroll = () => {
    const r = figure.getBoundingClientRect();
    state.scroll = MathUtils.clamp(-r.top / Math.max(1, r.height), 0, 1);
    if (reduce.matches) state.scroll = 0;
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll(); resize(); render(0); schedule();
}

if (figure) {
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
}
