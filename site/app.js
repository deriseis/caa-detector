"use strict";
const $ = id => document.getElementById(id), CUT = 0.4745;
const TEXT = {
  vessels: ["Coated vessels", "Vessels on the brain's surface, several with amyloid in their walls. The detector lights them up and leaves most of the rest dark."],
  mixed: ["Vessels and plaques", "The hard case: coated vessels on one side, dozens of plaques on the other. Both are brown. Only one is CAA."],
  closeup: ["Another hospital", "A different hospital, a different stain and a closer zoom. The thick dark rings at the bottom are coated vessels."],
  plaques: ["Plaques only", "Plenty of amyloid here, but none of it in a vessel wall. Staying dark is the right answer."],
  mistake: ["A mistake", "All four experts said no. The plaques stayed dark, but the detector lit up around one tiny brown spot. This is the kind of error to watch for."]
};
const START = { vessels: 42, mixed: 34, closeup: 44, plaques: 50, mistake: 28 };
const stage = $("stage"), line = $("line");

function split(p) {
  p = Math.max(0, Math.min(100, p));
  stage.style.setProperty("--x", p + "%");
  line.setAttribute("aria-valuenow", Math.round(p));
  line.setAttribute("aria-valuetext", `${Math.round(p)}% slide, ${100 - Math.round(p)}% detector`);
  stage.classList.toggle("full", p > (stage.clientWidth < 480 ? 66 : 78)); stage.classList.toggle("none", p < 12);
}
let drag = false, from = null;
const at = e => { const r = stage.getBoundingClientRect(); split((e.clientX - r.left) / r.width * 100); };
stage.addEventListener("pointerdown", e => { if (e.button) return; from = e.pointerType === "touch" ? e : null; drag = true; stage.setPointerCapture(e.pointerId); if (!from) at(e); });
stage.addEventListener("pointermove", e => {
  if (from) {  // a finger may only be scrolling: wait until it clearly moves sideways
    const dx = Math.abs(e.clientX - from.clientX);
    if (dx < 6 || dx < Math.abs(e.clientY - from.clientY)) return;
    from = null;
  }
  if (drag) at(e);
});
for (const t of ["pointerup", "pointercancel"]) stage.addEventListener(t, () => { drag = false; });
line.addEventListener("keydown", e => {
  const now = +line.getAttribute("aria-valuenow"), to = { ArrowLeft: now - 4, ArrowDown: now - 4, ArrowRight: now + 4, ArrowUp: now + 4, PageDown: now - 20, PageUp: now + 20, Home: 0, End: 100 }[e.key];
  if (to !== undefined) { e.preventDefault(); split(to); }
});

/* The detector's side: the slide inverted and dimmed, lit amber by the average answer of the squares covering each
   spot. The outline is the edge of the area it flagged. */
function heat(sq, N) {
  const sum = new Float32Array(N * N), n = new Float32Array(N * N);
  for (const [x, y, b, s] of sq) {
    const v = 1 / (1 + Math.exp(-(s - CUT) * 1.6));
    for (let j = Math.floor(y * N); j < Math.min(N, Math.ceil((y + b) * N)); j++)
      for (let i = Math.floor(x * N); i < Math.min(N, Math.ceil((x + b) * N)); i++) { sum[j * N + i] += v; n[j * N + i]++; }
  }
  let h = sum.map((v, k) => n[k] ? v / n[k] : 0);
  for (let pass = 0; pass < 3; pass++) for (const step of [1, N]) {
    const o = new Float32Array(N * N);
    for (let k = 0; k < N * N; k++) {
      const pos = step === 1 ? k % N : Math.floor(k / N); let t = 0, c = 0;
      for (let d = -2; d <= 2; d++) if (pos + d >= 0 && pos + d < N) { t += h[k + d * step]; c++; }
      o[k] = t / c;
    }
    h = o;
  }
  return h;
}
const drawn = {};  // each picture is worked out once, then kept
function draw(id, img, sq) {
  const out = $("c").getContext("2d"), S = $("c").width, N = 100, z = S / N;
  if (drawn[id]) return out.drawImage(drawn[id], 0, 0);
  const c = drawn[id] = document.createElement("canvas"); c.width = c.height = S;
  const g = c.getContext("2d", { willReadFrequently: true }), h = heat(sq, N);
  g.drawImage(img, 0, 0, S, S);
  const im = g.getImageData(0, 0, S, S), d = im.data;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const k = (y * S + x) * 4, l = 255 - (d[k] * .3 + d[k + 1] * .59 + d[k + 2] * .11);
    const fx = Math.min(N - 1.001, Math.max(0, x / z - .5)), fy = Math.min(N - 1.001, Math.max(0, y / z - .5)), i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, q = j * N + i;
    const w = (h[q] * (1 - u) + h[q + 1] * u) * (1 - v) + (h[q + N] * (1 - u) + h[q + N + 1] * u) * v;
    const lit = Math.min(1, w * 1.25), t = Math.min(255, l * 1.35);
    d[k] = 8 + t * .42 * (1 - lit) + (34 + t * 1.2) * lit;
    d[k + 1] = 9 + t * .43 * (1 - lit) + (20 + t * .86) * lit;
    d[k + 2] = 12 + t * .47 * (1 - lit) + (4 + t * .42) * lit;
  }
  g.putImageData(im, 0, 0);
  const o = document.createElement("canvas"); o.width = o.height = S;
  const og = o.getContext("2d"), hit = sq.filter(q => q[3] > CUT);
  og.fillStyle = "rgba(255,184,102,.75)"; for (const [x, y, b] of hit) { og.clearRect(x * S, y * S, b * S, b * S); og.fillRect(x * S, y * S, b * S, b * S); }
  for (const [x, y, b] of hit) og.clearRect(x * S + 2.5, y * S + 2.5, b * S - 5, b * S - 5);
  g.drawImage(o, 0, 0);
  out.drawImage(c, 0, 0);
}

function failed() { stage.classList.add("off"); $("now").classList.add("off"); $("tx").textContent = "The viewer could not load. Please try refreshing the page."; }

let data = [];
function bar(p) { $("bar").firstChild.style.width = `${0.1 / p.mm * stage.clientWidth}px`; }
function show(id) {
  stage.dataset.id = id; stage.classList.remove("off"); $("now").classList.remove("off");
  const p = data.find(d => d.id === id), right = p.yes === p.experts >= 3;
  const img = new Image();
  img.onerror = () => { if (stage.dataset.id === id) failed(); };
  img.onload = () => { if (stage.dataset.id === id) { $("a").src = img.src; draw(id, img, p.sq); } };
  img.src = `img/${id}.webp`;
  $("a").alt = `Stained brain tissue, ${p.hospital}`;
  $("ex").textContent = p.experts >= 3 ? "CAA" : "No CAA";
  $("ex2").textContent = p.experts ? `${p.experts} of 4 said yes` : "0 of 4 said yes";
  $("de").textContent = p.yes ? "CAA" : "No CAA";
  $("de2").textContent = `score ${p.score.toFixed(1)}, line at 0.5`;
  $("ag").className = right ? "agree" : "agree no";
  $("ag").lastChild.textContent = right ? "They agree" : "The detector is wrong here";
  $("tx").textContent = TEXT[id][1];
  bar(p);
  for (const b of $("picks").querySelectorAll("button")) b.setAttribute("aria-pressed", b.dataset.id === id);
  split(START[id]);
}
fetch("maps.json").then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
  data = d;
  for (const p of d) {
    const b = document.createElement("button");
    b.type = "button"; b.className = "pick"; b.dataset.id = p.id;
    b.innerHTML = `<img src="img/${p.id}-s.webp" width="52" height="52" alt=""><span>${TEXT[p.id][0]}</span>`;
    b.onclick = () => show(p.id);
    $("picks").append(b);
  }
  show("vessels");
  $("now").setAttribute("aria-live", "polite");
  addEventListener("resize", () => bar(data.find(q => q.id === stage.dataset.id)));
}).catch(failed);

/* Agreement chart: one dot per expert, the detector in colour. The figure's label holds every value for screen readers. */
function chart() {
  const rows = [["Pittsburgh", .737, [.68, .822, .826, .827, .831]], ["UT Southwestern", .733, [.728, .773, .836, .841, .847]]];
  const W = Math.max(230, Math.min(640, $("chart").clientWidth)), X = v => 20 + (v - .65) / .25 * (W - 40);
  let s = `<svg viewBox="0 0 ${W} 276" aria-hidden="true">`;
  for (const v of W < 480 ? [.65, .75, .85] : [.65, .7, .75, .8, .85, .9]) s += `<line x1="${X(v)}" x2="${X(v)}" y1="52" y2="230" stroke="#fff" stroke-opacity=".07"/><text class="ax" x="${X(v)}" y="248" text-anchor="middle" font-size="12">${v.toFixed(2)}</text>`;
  s += `<circle cx="26" cy="16" r="6" fill="#ffb866"/><text x="40" y="21" font-size="14">Detector</text><circle cx="122" cy="16" r="5" fill="#a3a3aa"/><text x="136" y="21" font-size="14">Each expert</text>`;
  s += `<text class="ax" x="${W / 2}" y="271" text-anchor="middle" font-size="12">agreement (kappa), axis starts at 0.65</text>`;
  rows.forEach(([name, d, ex], r) => {
    const y = 104 + r * 88;
    s += `<text x="20" y="${y - 27}" font-size="14" style="fill:#fff">${name}</text><line x1="20" x2="${W - 20}" y1="${y}" y2="${y}" stroke="#fff" stroke-opacity=".16"/>`;
    s += `<g data-t="${name}, the detector: ${d.toFixed(3)}"><circle cx="${X(d)}" cy="${y}" r="8" fill="#ffb866"/></g><text x="${X(d)}" y="${y + 30}" text-anchor="middle" font-size="14" style="fill:#fff">${d.toFixed(2)}</text>`;
    const used = [[X(d), 0, 14]];
    for (const e of ex) {  // dots that would touch step up or down, so all five can be counted
      const dy = [0, -14, 14, -28, 28].find(o => used.every(([x, u, m]) => Math.hypot(x - X(e), u - o) >= m));
      used.push([X(e), dy, 11.5]);
      s += `<g data-t="${name}, an expert: ${e.toFixed(3)}"><circle cx="${X(e)}" cy="${y + dy}" r="5" fill="#a3a3aa"/></g>`;
    }
  });
  $("chart").innerHTML = s + "</svg>";
}
chart(); addEventListener("resize", chart);
const tip = $("tip");
$("chart").addEventListener("pointerover", e => {
  const g = e.target.closest("[data-t]"); tip.hidden = !g; if (!g) return;
  const b = g.getBoundingClientRect(); tip.textContent = g.dataset.t;
  tip.style.left = Math.max(8, Math.min(innerWidth - tip.offsetWidth - 8, b.x + b.width / 2 - tip.offsetWidth / 2)) + "px";
  tip.style.top = b.y - tip.offsetHeight - 8 + "px";
});
$("chart").addEventListener("pointerleave", () => { tip.hidden = true; }); addEventListener("scroll", () => { tip.hidden = true; }, { passive: true });

for (const b of document.querySelectorAll("[data-copy]")) {
  const label = b.textContent;
  b.onclick = async () => {
    const what = $(b.dataset.copy);
    try { await navigator.clipboard.writeText(what.textContent); b.textContent = "Copied"; $("said").textContent = "Copied"; }
    catch { getSelection().selectAllChildren(what); b.textContent = "Selected"; }
    setTimeout(() => { b.textContent = label; $("said").textContent = ""; }, 1600);
  };
}

// Arriving at a section jumps straight there; only clicks on the page glide.
addEventListener("load", () => setTimeout(() => document.documentElement.classList.add("smooth"), 100));

/* Phone menu. Without JavaScript the links stay in the bar. */
const nav = document.querySelector("nav"), menu = $("menu");
const toggle = open => { nav.classList.toggle("open", open); menu.setAttribute("aria-expanded", open); };
nav.classList.add("js"); menu.hidden = false;
menu.onclick = () => toggle(!nav.classList.contains("open"));
$("links").addEventListener("click", e => { if (e.target.closest("a")) toggle(false); });
document.addEventListener("pointerdown", e => { if (!nav.contains(e.target)) toggle(false); });
document.addEventListener("keydown", e => { if (e.key === "Escape" && nav.classList.contains("open")) { toggle(false); menu.focus(); } });
