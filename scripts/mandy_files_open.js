// ---- The opening of MANDY FILES (25/12/2026, the owner: "uma tela escura com a silhueta da mandy e as letras aparecendo com um som de jazz"; "deixa ela bem grande"; then, of the four trials in
// out/mandy-intro: "Quero todas as opções menos a 3. Todas com opções de pular. Ao abrir direto no Mandy files pelo /mandyfiles também fazer a intro").
// When it plays (his rule, the same day: "a animação só acontece uma vez, quando a pessoa entra no site pela primeira vez. Da segunda vez para frente, faça uma animação bem simples, só um
// carregamento rápido… quando a pessoa reiniciar o site ou reabrir, aí ele faz a abertura novamente… sempre em ordem aleatória. Cada vez que a pessoa abrir vai ter uma entrada diferente"):
//   the first time the office is opened after the site was loaded: one of the three, by chance, never the one of the last visit, and all three before one comes back (nxMiH.pick, in the head of the page);
//   after that, and for a link to one case: the quick one, 1.2 s and no film (nxMiLamp): a lamp comes on and she is there with her name, very large, and they go to their places on the page. (The
//   first quick one was the name over a thread of light. The owner, the same day: "nas outras tem só um risco feio". No lines here, not while a film is awaited either.)
//   A page that comes back from the memory of the browser, or after 5 minutes away, counts as opened again (nxMiAgain): a telephone closes and opens a site without loading it.
// How: the site goes dark, panel by panel, until only her shadow is left (nxMiDim). A film of 6 to 8 s with no sound of its own, lying down or standing up (telephones). Its music is the band of the
// page, played live from the first beat, so it goes on in the office with no cut; its noises are one small file. The last picture of the film is here in layers too (the room, her, ten letters): the
// film gives way to them and they fly to their places on the page, wherever these are. SKIP, a touch or Esc: straight to the office. If the browser holds the sound (who comes by a link has touched
// nothing yet), the film goes on in silence and a touch brings the sound in where the film is. No film in 3.5 s, saving data, a telephone in low power: the quick one. "Reduce motion": nothing.
// Safari on a telephone brings no film until somebody asks it to play (it says it is idle, with nothing in hand): it is asked at once then, and in the tap on the menu itself (nxMiDim).
const nxMi = {H: self.nxMiH, on: 0, st: "", seen: 0, run: 0, v: null, el: null, hi: 0, hold: 0, buf: {}, src: null, dim: 0, direct: 0, q: null, qk: Math.random() * 3 | 0};
const nxMiBand = {one: "i1", two: "i1", four: "i2"}, nxMiCtx = () => { try { return we.ctx && we.ctx.state === "running" ? we.ctx : null; } catch (e) { return null; } };
const nxMiWant = (id, arc) => !!nxMi.H && !nxMi.seen && !id && !arc && nxMi.H.can() && !(typeof NXRT !== "undefined" && NXRT.mode);
const nxMiEl = (s, all) => nxMi.el && (all ? [...nxMi.el.querySelectorAll(s)] : nxMi.el.querySelector(s));

// ---- before: what it needs is asked for as soon as the visitor shows where they are going
function nxMiWarm() {
  const m = nxMi;
  if (m.n || !nxMiWant()) return;
  m.n = m.H.n || m.H.pick();
  m.v = m.H.v || m.H.film(m.n);
  m.H.n = m.H.v = null;
  const e = m.H.d.o[m.n], w = m.H.up() ? "t" : "w";
  m.pics = [e[w].room, e.her].map(u => { const i = new Image(); i.src = u; return i; });
  document.fonts && document.fonts.load("80px nxLime", "Mandy Files").catch(() => {});
  nxMf.d || fetch(nxV3.mf.u).catch(() => {});
}
// the pictures of the next quick one: never those that were just there
function nxMiNext() {
  const m = nxMi, d = m.H && m.H.d.o;
  if (!d) return null;
  const n = Object.keys(d).filter(k => k !== (m.q || m.n)), k = m.nq = n[m.qk++ % n.length], w = m.H.up() ? "t" : "w";
  m.qp = [d[k][w].room, d[k].her].map(u => { const i = new Image(); i.src = u; return i; });
  return k;
}
const nxMiAgain = () => { if (!nxMi.on && !nxMi.dim) { nxMi.seen = 0; nxMi.n = null; } };
{ let gone = 0; document.addEventListener("visibilitychange", () => { if (document.hidden) gone = Date.now(); else if (gone && Date.now() - gone > 3e5) nxMiAgain(); }); addEventListener("pageshow", e => e.persisted && nxMiAgain()); }
// the sounds: they need the engine of the site, which starts with the first touch
function nxMiGet(k) {
  const c = we.ctx, e = nxMi.H.d.s[k];
  if (c && !nxMi.buf[k]) { const b = nxMi.buf[k] = {b: null}; fetch(e.u).then(r => r.arrayBuffer()).then(a => new Promise((ok, no) => c.decodeAudioData(a, ok, no))).then(a => { const x = a.getChannelData(0), n = a.sampleRate * .15 | 0; let v = 0, i = 0; for (let j = 0; j < n; j++) if (Math.abs(x[j]) > v) { v = Math.abs(x[j]); i = j; } b.at = i / a.sampleRate; b.b = a; }).catch(() => {}); }
  return nxMi.buf[k] || {};
}
// a file of noises from its second `off` (0 = its first beat), at the instant t of the engine: as loud next to the band as in the films
function nxMiNoise(k, off = 0, t = 0) {
  const c = nxMiCtx(), p = nxMiGet(k), e = nxMi.H.d.s[k];
  if (!c || !we.on || !p.b) return null;
  const s = c.createBufferSource(), g = c.createGain();
  s.buffer = p.b; g.gain.value = e.g * .374;
  s.connect(g).connect(we.m);
  s.start(t || c.currentTime + .01, Math.max(0, p.at + e.at + off));
  return {s, g};
}
addEventListener("pointerover", e => { const b = e.target.closest && e.target.closest("[data-mf]"); b && !b.dataset.mf && nxMiWarm(); }, {passive: true});
addEventListener("focusin", e => { const b = e.target.closest && e.target.closest("[data-mf]"); b && !b.dataset.mf && nxMiWarm(); });
addEventListener("touchstart", e => { const b = e.target.closest && e.target.closest("[data-mf]"); b && !b.dataset.mf && nxMiWarm(); }, {passive: true});

// ---- the site goes dark, one panel after the other; the last light is on her, and it comes nearer
function nxMiDim() {
  const m = nxMi, c = we.ctx, R = document.documentElement, S = document.getElementById("scene"), M = document.getElementById("mandy"), r = M && M.getBoundingClientRect();
  m.dim = 1;
  try { nxUnlock(); nxMiGet("go"); nxMiGet(m.n); nxMiGet("land"); typeof nxBdGet === "function" && xe.on && nxMfSn.on && !nxBdSave() && nxBdGet(nxMiBand[m.n]); } catch (e) {}
  nxMiHush();
  if (m.v && m.v.readyState < 4) { const v = m.v, p = v.play(); p && p.then(() => { if (m.v === v && m.st !== "film") { v.pause(); v.currentTime = 0; } }).catch(() => {}); }      // inside the tap: from here on this film may play, and it comes
  nxMiNoise("go") || nxMfFx("tock");
  const v = document.createElement("div");
  v.className = "nxmi-veil"; document.body.appendChild(v);
  R.classList.add("nxmi-off");
  const A = [];
  if (r && r.width && S) {
    const z = 1.75, x = r.left + r.width / 2, y = r.top + r.height * .2, cs = getComputedStyle(M), s0 = parseFloat(cs.scale) || 1, [tx, ty] = (cs.translate === "none" ? "0 0" : cs.translate).split(" ").map(parseFloat), o = {duration: 420, delay: 390, easing: "cubic-bezier(.55,0,.95,.45)", fill: "both"};
    S.style.transformOrigin = `${x}px ${y}px`;
    A.push(S.animate([{transform: "none"}, {transform: `scale(${z})`}], o));
    const ox = r.left + r.width / 2 - (tx || 0), oy = r.bottom - (ty || 0);                      // the point her own scale turns on (her feet)
    A.push(M.animate([{scale: `${s0}`, translate: `${tx || 0}px ${ty || 0}px`}, {scale: `${s0 * z}`, translate: `${(tx || 0) * z + (z - 1) * (ox - x)}px ${(ty || 0) * z + (z - 1) * (oy - y)}px`}], o));
  }
  m.undim = () => { m.dim = 0; m.undim = null; A.forEach(a => a.cancel()); if (S) S.style.transformOrigin = ""; R.classList.remove("nxmi-off"); v.remove(); };
  return new Promise(ok => setTimeout(ok, 800));
}
// the station of the visitor goes quiet: from here on the band plays
function nxMiHush() {
  const c = we.ctx;
  nxMi.hold = 1;
  NXR.alt = nxMfHush;
  if (c && xe.g) { xe.g.gain.cancelScheduledValues(c.currentTime); xe.g.gain.setTargetAtTime(1e-4, c.currentTime, .10); }
}

// ---- the screen of the film: everything in the measure of the film (1920×1080 or 1080×2160), placed on the screen as a whole
function nxMiHtml(q) {
  const m = nxMi, T = nxV3T, L = m.H.d.l[m.up = m.H.up() ? "t" : "w"], e = m.H.d.o[(m.q = q || null) || m.n], [x, y, w, h] = e[m.up].box;
  m.L = L; m.e = e;
  return `<div class="nxmi" role="group" tabindex="-1" aria-label="${T("Opening of Mandy Files", "Abertura do Mandy Files")}"><div class="nxmi-st" style="width:${L.w}px;height:${L.h}px"><img class="rm" src="${e[m.up].room}" alt="">
    <div class="hr${m.up === "t" ? " up" : ""}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"><img class="b" src="${e.her}" alt=""><img class="a" src="${e.her}" alt=""></div>
    <div class="sh" style="top:${L.sh[0]}px;background:linear-gradient(180deg,rgba(3,2,1,0),rgba(3,2,1,.8) ${L.sh[1] - L.sh[0]}px)"></div>${L.let.map((q, i) => `<span class="lt" style="--i:${i};left:${q[1]}px;font-size:${L.size}px">${q[0]}</span>`).join("")}</div>
    <i class="ld"></i>${q ? "" : `<p class="nxmi-sn" hidden>♪ ${matchMedia("(pointer:coarse)").matches ? T("TOUCH FOR SOUND", "TOQUE PARA LIGAR O SOM") : T("CLICK FOR SOUND", "CLIQUE PARA LIGAR O SOM")}</p><button class="nxmi-sk" type="button">${T("SKIP", "PULAR")} ›</button>`}</div>`;
}
// It fills the screen when the title and the hat still fit; if not (a very wide window, a square one), it is made smaller and its edges go into the dark
function nxMiFit() {
  const m = nxMi, L = m.L, s = nxMiEl(".nxmi-st");
  if (!s) return;
  const W = innerWidth, H = m.el.clientHeight || innerHeight, k = Math.min(Math.max(W / L.w, H / L.h), W / L.safe[2], H / L.safe[3]), cx = L.safe[0] + L.safe[2] / 2, cy = L.safe[1] + L.safe[3] / 2;
  const at = (v, size, c, full) => size * k >= full - 1 ? Math.min(0, Math.max(full - size * k, full / 2 - c * k)) : (full - size * k) / 2;
  m.k = k; m.x = at(0, L.w, cx, W); m.y = at(0, L.h, cy, H);
  s.style.transform = `translate(${m.x}px,${m.y}px) scale(${k})`;
  s.classList.toggle("ex", L.w * k < W - 1); s.classList.toggle("ey", L.h * k < H - 1);
}
// el: the office, under construction behind the film
function nxMiBegin(el) {
  const m = nxMi, run = ++m.run, v = m.v;
  m.el = el; m.on = 1; m.st = "wait"; m.seen = 1; m.snd = 0; m.hi = 0;
  m.H.took(m.n);
  el.classList.add("nxmi-on");
  nxMiHush();
  const x = nxMiEl(".nxmi"), st = nxMiEl(".nxmi-st");
  st.appendChild(v);
  nxMiFit();
  x.addEventListener("click", e => {
    e.stopPropagation();
    const c = we.ctx, quiet = we.on && (!c || c.state !== "running");
    if (!e.target.closest(".nxmi-sk") && quiet && m.st !== "land") { n(); nxUnlock(); nxMiEl(".nxmi-sn").hidden = true; return; }          // the first touch: the sound
    nxMiSkip();
  });
  x.focus({preventScroll: true});                                             // (the screen, not the button: who comes by a link would see the ring of the keyboard round it)
  const c = we.ctx;
  c && !m.wired && (m.wired = 1, c.addEventListener("statechange", () => m.on && c.state === "running" && nxMiSound()));
  const t0 = performance.now(), fail = () => { if (run === m.run && m.st === "wait") nxMiQuick(); };
  const go = () => {
    if (run !== m.run || m.st !== "wait") return;
    const t = performance.now() - t0;
    if (v.error || t > 3500) return fail();
    if (v.readyState < (t > 1400 ? 3 : 4) && !(t > 120 && v.networkState === 1) && t < 2200) return void setTimeout(go, 40);       // (1 = idle: it will bring no more by itself)
    m.st = "film";
    v.currentTime && (v.currentTime = 0);
    const p = v.play(), first = () => { if (run !== m.run || m.st !== "film") return; v.classList.add("on"); nxMiSound(); const c = we.ctx; setTimeout(() => { const s = nxMiEl(".nxmi-sn"); if (run === m.run && m.st === "film" && s && we.on && (!we.ctx || we.ctx.state !== "running")) s.hidden = false; }, 700); };
    v.requestVideoFrameCallback ? v.requestVideoFrameCallback(first) : v.addEventListener("playing", first, {once: true});
    p && p.catch(() => { if (run === m.run && m.st === "film" && !v.classList.contains("on")) nxMiQuick(); });
    let last = -1, still = performance.now();
    const tick = () => {
      if (run !== m.run || m.st !== "film") return;
      const t = v.currentTime;
      if (t !== last) { last = t; still = performance.now(); }
      if (v.ended || t >= m.e.s - .05) return nxMiLand();
      if (performance.now() - still > (t ? 1800 : 2600)) return v.classList.contains("on") && t > .4 ? nxMiSkip() : nxMiQuick();       // it stopped coming, or never came
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  go();
}
// the sound joins the film at the second where the film is (what is started now is heard a moment later: .05 s and the way to the loudspeaker)
function nxMiSound() {
  const m = nxMi, c = nxMiCtx(), v = m.v;
  if (!c || !we.on || m.st !== "film" || v.paused) return;
  const s = nxMiEl(".nxmi-sn"), t = c.currentTime + .05, off = v.currentTime + .05 + (c.outputLatency || c.baseLatency || 0) - m.H.d.pre;
  if (s) s.hidden = true;
  if (!m.src) m.src = nxMiNoise(m.n, off, t);
  if (!(m.snd & 2) && xe.on && nxMfSn.on) {
    xe.run || d();
    const st = nxMfBand();
    if (typeof nxBdFrom !== "function" || nxBdSave()) { NXR.alt = st; xe.step = 0; xe.t = t; m.snd |= 2; }
    else if (nxBdFrom(st, nxMiBand[m.n], off, t)) { NXR.alt = st; m.snd |= 2; }
    if (m.snd & 2) { xe.g.gain.cancelScheduledValues(c.currentTime); xe.g.gain.setValueAtTime(.55, c.currentTime); m.hold = 0; }
  }
  if (!m.src || !(m.snd & 2) && xe.on && nxMfSn.on) { const run = m.run; setTimeout(() => run === m.run && nxMiSound(), 90); }          // one of the files is still on its way
}
const nxMiQuiet = (d = .06) => { const s = nxMi.src, c = we.ctx; nxMi.src = null; if (s && c) { s.g.gain.setTargetAtTime(0, c.currentTime, d); try { s.s.stop(c.currentTime + d * 6); } catch (e) {} } };

// ---- after: the page takes over
function nxMiOver() {
  const m = nxMi, el = m.el, x = nxMiEl(".nxmi");
  m.run++; m.on = 0; m.st = ""; m.hold = 0;
  if (m.v) { m.v.pause(); m.v.removeAttribute("src"); m.v.load(); m.v = null; }
  x && x.remove();
  el && el.classList.remove("nxmi-on", "nxmi-go");
  m.pics = null; m.q && (m.q = null);
  setTimeout(() => nxMi.on || nxMiNext(), 1500);
}
// the office is there (its words come with the first file of the page) → true
const nxMiReady = () => !!(nxMf.d && document.querySelector("#nxmf .nxmf-body > *"));
function nxMiHello() {
  if (!nxMf.on) return;
  nxMi.hold = 0;                                                             // no film, or skipped before its first note: the band begins here
  nxMfMusic();
  const x = document.querySelector(nxMi.direct ? "#nxmf .nxmf-body" : "#nxmf .x"); if (x) { nxMi.direct && (x.tabIndex = -1); x.focus({preventScroll: true}); }
  if (nxMi.hi) { nxMi.hi = 0; nxMfCurtain(); }
}
function nxMiSkip() {
  const m = nxMi, run = m.run, x = nxMiEl(".nxmi");
  if (!m.on || m.st === "land" || m.st === "late") return;
  if (!nxMiReady()) { m.st = "late"; m.v && m.v.pause(); nxMiQuiet(); x.classList.add("late"); return void setTimeout(() => run === m.run && (m.st = "wait", nxMiSkip()), 60); }
  m.st = "land";
  nxMiQuiet();
  nxMiNoise("land", .85);
  m.el.classList.add("nxmi-go"); m.el.classList.remove("nxmi-on");
  x.classList.add("out");
  nxMiHello();
  setTimeout(() => run === m.run && nxMiOver(), 340);
}
// ---- the quick one. el: the office, already under construction behind it
function nxMiLamp(el) {
  const m = nxMi, x = el.querySelector(".nxmi"), run = ++m.run;
  m.el = el; m.on = 1; m.st = "wait"; m.hi = 0; m.hold = 0;
  el.classList.add("nxmi-on");
  nxMiFit();
  x.addEventListener("click", e => { e.stopPropagation(); nxMiSkip(); });
  x.focus({preventScroll: true});
  nxMiLit(run);
}
// the film did not come: the quick one takes its place
function nxMiQuick() { const m = nxMi; if (!m.on || m.st === "lamp" || m.st === "land") return; m.v && m.v.pause(); nxMiQuiet(); nxMiLit(m.run); }
function nxMiLit(run) {
  const m = nxMi, x = nxMiEl(".nxmi"), t0 = performance.now(), here = () => run === m.run && m.on && nxMf.on && m.st === "lamp";
  m.st = "lamp";
  x.classList.add("fast");
  const pics = nxMiEl("img", 1), font = document.fonts && document.fonts.load ? document.fonts.load("80px nxLime", "Mandy Files") : 0;
  Promise.race([Promise.all([font, ...pics.map(i => i.decode ? i.decode() : 0)]).then(() => 1, () => 0), new Promise(ok => setTimeout(ok, 900, 0))]).then(ok => {
    if (!here()) return;
    if (!ok) return nxMiSkip();                                              // no pictures either: the page
    nxMiSet();
    x.classList.add("lay", "lit");
    nxMfFx("tock", 1);
    setTimeout(() => here() && nxMiLand(), 600);
  });
}
// the letters of the title, each on its line, whatever the fonts of the system do → where each one is
const nxMiIn = r => ({x: (r.left - nxMi.x) / nxMi.k, y: (r.top - nxMi.y) / nxMi.k, w: r.width / nxMi.k, h: r.height / nxMi.k});
const nxMiBox = (node, i) => { const g = document.createRange(); g.setStart(node, i); g.setEnd(node, i + 1); return nxMiIn(g.getBoundingClientRect()); };
function nxMiSet() {
  const m = nxMi, L = nxMiEl(".lt", 1);
  return m.L.let.map((q, i) => { const s = L[i], r = nxMiBox(s.firstChild, 0); s.style.top = `${(parseFloat(s.style.top) || 0) + q[2] - m.L.asc * m.L.size - r.y}px`; return nxMiBox(s.firstChild, 0); });
}
function nxMiLand() {
  const m = nxMi, run = m.run, x = nxMiEl(".nxmi"), S = nxMiEl(".nxmi-st"), v = m.v;
  if (!nxMiReady()) return void setTimeout(() => run === m.run && nxMiLand(), 60);                       // she waits with her name
  m.st = "land";
  const still = nxMiEl("img", 1).some(i => !i.complete || !i.naturalWidth);
  if (still) { m.st = "film"; return nxMiSkip(); }
  const fast = x.classList.contains("fast"), F = fast ? .6 : 1;
  x.style.pointerEvents = "none";                                           // from here on the page answers
  const el = m.el, body = el.querySelector(".nxmf-body"), h2 = el.querySelector(".nxmf-desk h2"), mav = el.querySelector(".nxdv-mav"), D = 920, E = "cubic-bezier(.62,0,.30,1)", inn = nxMiIn, at = nxMiBox;
  body.scrollTop = 0;
  // where each letter is now and where it goes: the box of the letter itself, so the two always fit whatever the fonts of the system do
  const L = nxMiEl(".lt", 1), tx = h2 && h2.firstChild, big = nxMiSet();
  const to = tx && L.map((_, i) => at(tx, i < 5 ? i : i + 1));
  x.classList.add("lay");                                                  // the layers are under the film; it goes, and they are the same picture
  if (v) v.style.opacity = 0;
  nxMiNoise("land", 0);
  el.classList.add("nxmi-go"); el.classList.remove("nxmi-on");
  const go = (e, f, o) => { if (!e) return; o = {duration: D, delay: 60, easing: E, fill: "both", ...o}; e.animate(f, {...o, duration: o.duration * F, delay: o.delay * F}); };
  go(x, [{backgroundColor: "#000"}, {backgroundColor: "transparent"}], {duration: 620, delay: 160, easing: "ease-in-out"});
  go(nxMiEl(".rm"), [{opacity: 1}, {opacity: 0}], {duration: 700, delay: 120, easing: "ease-in-out"});
  go(nxMiEl(".sh"), [{opacity: 1}, {opacity: 0}], {duration: 420});
  go(nxMiEl(".nxmi-sk"), [{opacity: 1}, {opacity: 0}], {duration: 200, delay: 0});
  const hr = nxMiEl(".hr"), [bx, by, bw] = m.e[m.up].box;
  if (mav) {
    const r = inn(mav.getBoundingClientRect()), w = r.w * 1220 / 960, z = w / bw;                              // (her pictures are wider than her place at the desk: 1220 and 960)
    go(hr, [{transform: "none"}, {transform: `translate(${r.x + r.w / 2 - w / 2 - bx}px,${r.y - by}px) scale(${z})`}]);
    go(hr.querySelector(".a"), [{opacity: 1}, {opacity: 0}], {duration: 520, delay: 200});
  } else go(hr, [{opacity: 1}, {opacity: 0}], {duration: 420});
  L.forEach((s, i) => { if (!to) return go(s, [{opacity: 1}, {opacity: 0}], {duration: 300}); const a = big[i], b = to[i], z = b.h / a.h, lx = parseFloat(s.style.left), ly = parseFloat(s.style.top); go(s, [{transform: "none"}, {transform: `translate(${b.x - (a.x - lx) * z - lx}px,${b.y - (a.y - ly) * z - ly}px) scale(${z})`}], {delay: 60 + i * 13}); });
  h2 && L.forEach(s => go(s, [{}, {color: getComputedStyle(h2).color}], {duration: 500}));                       // from the cream of the film to the one of the page
  mav && setTimeout(() => { if (run === m.run && nxMf.on) { nxMnAt(); } }, 200 * F);                                    // she sits down there already, unseen, so she is moving when the picture goes
  setTimeout(() => {
    if (run !== m.run) return;
    if (h2) h2.style.visibility = "visible";
    L.forEach(s => s.remove());
    nxMiHello();
    const t0 = performance.now(), end = () => {
      if (run !== m.run) return;
      if (mav && nxMnHow() && !mav.classList.contains("live") && performance.now() - t0 < 1800) return void setTimeout(end, 50);
      if (mav) mav.style.opacity = 1;
      go(hr, [{opacity: 1}, {opacity: 0}], {duration: 420, delay: 60, easing: "linear"});
      setTimeout(() => { if (run !== m.run) return; nxMiOver(); if (h2) h2.style.visibility = ""; if (mav) mav.style.opacity = ""; }, 520);
    };
    end();
  }, (D + 60 + 9 * 13) * F + 10);
}
// a key while it plays: Esc, Enter or space = skip. true = it was for the opening
function nxMiKey(e) {
  if (!nxMi.on) return false;
  if (["Escape", "Enter", " "].includes(e.key)) { e.preventDefault(); e.stopImmediatePropagation(); nxMiSkip(); }
  else if (e.key === "Tab") e.preventDefault();
  return true;
}
addEventListener("resize", () => nxMi.on && nxMi.st !== "land" && nxMiFit());
document.addEventListener("visibilitychange", () => { if (document.hidden && nxMi.on && nxMi.st !== "land") { if (nxMi.st === "film") nxMiSkip(); } });
self.nxMiDbg = () => ({on: nxMi.on, st: nxMi.st, n: nxMi.n, q: nxMi.q, nq: nxMi.nq, seen: nxMi.seen, snd: nxMi.snd, src: !!nxMi.src, hold: nxMi.hold, t: nxMi.v && nxMi.v.currentTime, rs: nxMi.v && nxMi.v.readyState, file: nxMi.v && nxMi.v.currentSrc, k: nxMi.k, bag: (() => { try { return localStorage.getItem("nx_mib"); } catch (e) {} })()});
