// Shared helpers for deterministic, time-driven scenes.
// A scene sets window.DURATION and window.draw(t). The renderer calls seek(t) per frame.
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const prog = (t, s, e) => clamp((t - s) / (e - s));
const easeOut = (p) => 1 - Math.pow(1 - p, 3);
const easeInOut = (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
const backOut = (p) => { const c = 1.6; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); };

// Stroke draw-in: elements with data-draw="start,end" (seconds) are revealed along their path.
function prepDraw(root = document) {
  root.querySelectorAll('[data-draw]').forEach((el) => {
    const len = el.getTotalLength ? el.getTotalLength() : 1000;
    el.__len = len;
    el.style.strokeDasharray = `${len} ${len}`;
    el.style.strokeDashoffset = `${len}`;
  });
}
function applyDraw(t, root = document) {
  root.querySelectorAll('[data-draw]').forEach((el) => {
    const [s, e] = el.dataset.draw.split(',').map(Number);
    const p = easeInOut(prog(t, s, e));
    el.style.strokeDashoffset = `${el.__len * (1 - p)}`;
  });
}
// Fade/pop: data-pop="start,dur" scales from 0.6 with back-out; data-fade="start,dur" fades + rises.
function applyPops(t, root = document) {
  root.querySelectorAll('[data-pop]').forEach((el) => {
    const [s, d] = el.dataset.pop.split(',').map(Number);
    const p = prog(t, s, s + d);
    el.style.opacity = clamp(p * 3);
    const sc = 0.6 + 0.4 * backOut(p);
    el.style.transform = `${el.dataset.base || ''} scale(${p === 0 ? 0.6 : sc})`;
  });
  root.querySelectorAll('[data-fade]').forEach((el) => {
    const [s, d] = el.dataset.fade.split(',').map(Number);
    const p = easeOut(prog(t, s, s + d));
    el.style.opacity = p;
    el.style.transform = `${el.dataset.base || ''} translateY(${(1 - p) * 24}px)`;
  });
}
// Global scene in/out: gentle fade from/to white at the edges of the scene.
function edgeFade(t, dur, inT = 0.25, outT = 0.3) {
  const a = Math.min(prog(t, 0, inT), 1 - prog(t, dur - outT, dur));
  document.getElementById('veil').style.opacity = 1 - a;
}
window.seek = (t) => { window.draw(t); };

// ---- UI kit helpers (times are scene-local seconds) ----
function show(el, t, at, d = 0.35, dy = 18) {
  if (typeof el === 'string') el = document.getElementById(el);
  const p = easeOut(prog(t, at, at + d));
  el.style.opacity = p; el.style.transform = `translateY(${(1 - p) * dy}px)`;
  return p;
}
function popEl(el, t, at, d = 0.3) {
  if (typeof el === 'string') el = document.getElementById(el);
  const p = prog(t, at, at + d);
  el.style.opacity = clamp(p * 3); el.style.transform = `scale(${p === 0 ? 0.7 : 0.7 + 0.3 * backOut(p)})`;
  return p;
}
function typeInto(el, text, t, at, cps = 30, caret = true) {
  if (typeof el === 'string') el = document.getElementById(el);
  const n = Math.floor(clamp((t - at) * cps, 0, text.length));
  const typing = t >= at && n < text.length;
  el.innerHTML = text.slice(0, n) + (caret && typing ? '<span class="caret"></span>' : '');
  return n === text.length;
}
function stampEl(el, t, at, rot = -6) {
  if (typeof el === 'string') el = document.getElementById(el);
  const p = prog(t, at, at + 0.28);
  el.style.opacity = p > 0 ? 1 : 0;
  el.style.transform = `rotate(${rot}deg) scale(${p > 0 ? 1 + 0.7 * (1 - backOut(p)) : 1.7})`;
}
function setActive(el, on) { if (typeof el === 'string') el = document.getElementById(el); el.classList.toggle('active', !!on); }
