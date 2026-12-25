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
// film gives way to them and they fly to their places on the page, wherever these are. SKIP, a touch or Esc: straight to the office. It never plays in silence (the owner, the same day: "sem essa de tocar para ter som, tem que ter o som"): browsers give no
// sound to who comes by a link and has touched nothing yet, so there she waits, dark against the blinds, over a small PRESS START (the door, in nxMiBegin); a touch anywhere and the film begins, with its first note. (He had the first button, large and framed, taken away, and
// an hour later, when the film began by itself but with no sound: "Já que o site só deixa música se interagir volte com o botão, mas nele tem que ter o press start, bem discreto".)
// To leave ("da mesma forma que tem uma animação para entrar… uma para sair… fixa, única e rápida"): the file shuts and falls, .6 s, always the same (nxMiBye). (The first one was the quick one backwards; the owner: "ficou ruim": it looked like coming in again.) No film in 3.5 s, saving data, a telephone in low power: the quick one. "Reduce motion": nothing.
// Safari on a telephone brings no film until somebody asks it to play (it says it is idle, with nothing in hand): it is asked at once then, and in the tap on the menu itself (nxMiDim).
const nxMi = {H: self.nxMiH, on: 0, st: "", seen: 0, run: 0, v: null, el: null, hi: 0, hold: 0, buf: {}, src: null, dim: 0, direct: 0, q: null, qk: Math.random() * 3 | 0, bye: 0};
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
  nxMfData().catch(() => {});
}
// the pictures of the next quick one: never those that were just there
function nxMiNext() {
  const m = nxMi, d = m.H && m.H.d.o;
  if (!d) return null;
  const n = Object.keys(d).filter(k => k !== (m.q || m.n)), k = m.nq = n[m.qk++ % n.length], w = m.H.up() ? "t" : "w";
  m.qp = [d[k][w].room, d[k].her].map(u => { const i = new Image(); i.src = u; i.decode && i.decode().catch(() => {}); return i; });
  return k;
}
const nxMiAgain = () => { if (!nxMi.on && !nxMi.dim && !nxMi.bye) { nxMi.seen = 0; nxMi.n = null; } };
{ let gone = 0; document.addEventListener("visibilitychange", () => { if (document.hidden) gone = Date.now(); else if (gone && Date.now() - gone > 3e5) nxMiAgain(); }); addEventListener("pageshow", e => e.persisted && nxMiAgain()); }
// the sounds: they need the engine of the site, which starts with the first touch
function nxMiGet(k) {
  const c = we.ctx, e = nxMi.H.d.s[k];
  if (c && !nxMi.buf[k]) { const b = nxMi.buf[k] = {b: null}; fetch(e.u).then(r => r.arrayBuffer()).then(a => new Promise((ok, no) => c.decodeAudioData(a, ok, no))).then(a => { const x = a.getChannelData(0), n = a.sampleRate * .15 | 0; let v = 0, i = 0; for (let j = 0; j < n; j++) if (Math.abs(x[j]) > v) { v = Math.abs(x[j]); i = j; } b.at = i / a.sampleRate; b.b = a; }).catch(() => { nxMi.buf[k] = null; }); }
  return nxMi.buf[k] || {};
}
// In the measure of the films they were lost on a telephone: its loudspeaker gives nothing of the low half of them, and they came 25 dB under the music (25/12/2026)
const nxMiLoud = {go: 5.6, land: 6, shut: 1.5};
// a file of noises from its second `off` (0 = its first beat), at the instant t of the engine, for len seconds (none = all)
function nxMiNoise(k, off = 0, t = 0, len) {
  const c = nxMiCtx(), p = nxMiGet(k), e = nxMi.H.d.s[k];
  if (!c || !we.on || !p.b) return null;
  const s = c.createBufferSource(), g = c.createGain();
  s.buffer = p.b; g.gain.value = e.g * .374 * (nxMiLoud[k] || 1.35);
  s.connect(g).connect(we.m);
  const o = Math.max(0, p.at + e.at + off);
  len ? s.start(t || c.currentTime + .01, o, len) : s.start(t || c.currentTime + .01, o);
  return {s, g};
}
// the same, for a noise that goes with a touch: the engine may be waking up, or the file still coming. As soon as both are there (up to .4 s late), else `or`
function nxMiHit(k, off, len, or) {
  const t0 = performance.now(), run = nxMi.run, w = () => { if (nxMi.bye || !we.on) return; if (nxMiCtx() && nxMiGet(k).b) return void nxMiNoise(k, off, 0, len); performance.now() - t0 < 400 ? setTimeout(w, 15) : or && nxMfFx(or, 1); };
  w();
}
// The noises of the way in and of the way out are in hand before the visitor touches anything (25/12/2026, the owner: "quando entro na aba Mandy files através da página inicial não tem
// efeito sonoro": the lights of the site going out were asked for in the very touch that had to play them, came too late, and a small click took their place)
// Then, once and quietly, what the first film needs besides the film: its noises, its first piece of music and its last picture. In the touch only the film is left to come
const nxMiEars = () => {
  const m = nxMi, L = ["go", "land", "shut"], get = u => fetch(u, {priority: "low"}).catch(() => {});
  if (!m.H || !m.H.can() || !we.on) return;
  we.ctx ? L.forEach(nxMiGet) : L.forEach(k => get(m.H.d.s[k].u));
  if (m.early || m.n || !nxMiWant() || /3g/.test((navigator.connection || {}).effectiveType || "")) return;
  m.early = 1;
  const k = m.H.pick(), e = m.H.d.o[k], w = m.H.up() ? "t" : "w";
  setTimeout(() => { if (m.n) return; get(m.H.d.s[k].u); m.pics = [e[w].room, e.her].map(u => { const i = new Image(); i.src = u; return i; });
    if (typeof nxBdGet === "function" && xe.on && nxMfSn.on) get(nxBd.D.f[nxMiBand[k]][document.createElement("audio").canPlayType('audio/webm; codecs="opus"') ? "webm" : "mp3"]); }, 1200);
};
addEventListener("load", () => setTimeout(nxMiEars, 2500));
for (const e of ["pointerup", "keyup"]) addEventListener(e, () => setTimeout(() => we.ctx && !nxMi.buf.go && nxMiEars(), 400), {passive: true, once: true});
addEventListener("pointerover", e => { const b = e.target.closest && e.target.closest("[data-mf]"); b && !b.dataset.mf && nxMiWarm(); }, {passive: true});
addEventListener("focusin", e => { const b = e.target.closest && e.target.closest("[data-mf]"); b && !b.dataset.mf && nxMiWarm(); });
addEventListener("touchstart", e => { const b = e.target.closest && e.target.closest("[data-mf]"); b && !b.dataset.mf && nxMiWarm(); }, {passive: true});

// inside a tap: the film may play from here on, and it comes
function nxMiPrime() {
  const m = nxMi, v = m.v;
  if (!v || v.readyState >= 4) return;
  const p = v.play();
  p && p.then(() => { if (m.v === v && m.st !== "film") { v.pause(); v.currentTime = 0; } }).catch(() => {});
}
// inside a tap: the engine of the sound wakes up. A telephone in silent mode mutes the sounds of a page but not its films: this one is a film
function nxMiVoice() {
  try { if (we.on && navigator.audioSession) navigator.audioSession.type = "playback"; } catch (e) {}
  try { n(); nxUnlock(); } catch (e) {}
}
// the first note and the noises are in hand (asked for here) → true
function nxMiEar() {
  const m = nxMi;
  if (!we.ctx || !we.on) return true;
  nxMiGet("land");
  const a = nxMiGet(m.n).b, tune = typeof nxBdGet === "function" && xe.on && nxMfSn.on && !nxBdSave(), p = tune && nxBdGet(nxMiBand[m.n]);
  return !!a && (!tune || !!(p && p.b));
}

// ---- the site goes dark, one panel after the other; the last light is on her, and it comes nearer
function nxMiDim() {
  const m = nxMi, c = we.ctx, R = document.documentElement, S = document.getElementById("scene"), M = document.getElementById("mandy"), r = M && M.getBoundingClientRect();
  m.dim = 1;
  nxMiVoice(); nxMiEar();
  nxMiHush();
  nxMiPrime();
  nxMiHit("go", 0, 0, "tock");                                                // the lights, one by one, and the main switch
  const v = document.createElement("div");
  v.className = "nxmi-veil"; document.body.appendChild(v);
  R.classList.add("nxmi-off");
  const A = [];
  if (r && r.width && S) {
    const z = 1.75, x = r.left + r.width / 2, y = r.top + r.height * .2, cs = getComputedStyle(M), s0 = parseFloat(cs.scale) || 1, [tx, ty] = (cs.translate === "none" ? "0 0" : cs.translate).split(" ").map(parseFloat), o = {duration: 350, delay: 350, easing: "cubic-bezier(.55,0,.95,.45)", fill: "both"};
    S.style.transformOrigin = `${x}px ${y}px`;
    A.push(S.animate([{transform: "none"}, {transform: `scale(${z})`}], o));
    const ox = r.left + r.width / 2 - (tx || 0), oy = r.bottom - (ty || 0);                      // the point her own scale turns on (her feet)
    A.push(M.animate([{scale: `${s0}`, translate: `${tx || 0}px ${ty || 0}px`}, {scale: `${s0 * z}`, translate: `${(tx || 0) * z + (z - 1) * (ox - x)}px ${(ty || 0) * z + (z - 1) * (oy - y)}px`}], o));
  }
  m.undim = () => { m.dim = 0; m.undim = null; A.forEach(a => a.cancel()); if (S) S.style.transformOrigin = ""; R.classList.remove("nxmi-off"); v.remove(); };
  return new Promise(ok => setTimeout(ok, 700));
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
  return `<div class="nxmi" role="group" tabindex="-1" aria-label="${T("Opening of Mandy Files", "Abertura do Mandy Files")}"><i class="bk"></i><div class="nxmi-st"><img class="rm" src="${e[m.up].room}" alt="">
    <div class="hr${m.up === "t" ? " up" : ""}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"><img class="b" src="${e.her}" alt=""><img class="a" src="${e.her}" alt=""></div>
    <div class="sh" style="top:${L.sh[0]}px;background:linear-gradient(180deg,rgba(3,2,1,0),rgba(3,2,1,.8) ${L.sh[1] - L.sh[0]}px)"></div>${L.let.map((q, i) => `<span class="lt" style="--i:${i};left:${q[1]}px;font-size:${L.size}px">${q[0]}</span>`).join("")}</div>
    <i class="ld"></i>${q ? "" : `<button class="nxmi-en" type="button">PRESS START</button><button class="nxmi-sk" type="button">${T("SKIP", "PULAR")} ›</button>`}</div>`;
}
// It fills the screen when the title and the hat still fit; if not (a very wide window, a square one), it is made smaller and its edges go into the dark
function nxMiFit() {
  const m = nxMi, L = m.L, s = nxMiEl(".nxmi-st");
  if (!s) return;
  Object.assign(m, m.H.fit(s, innerWidth, m.el.clientHeight || innerHeight, L));
}
// el: the office, under construction behind the film
function nxMiBegin(el) {
  const m = nxMi, run = ++m.run, v = m.v;
  m.el = el; m.on = 1; m.st = "wait"; m.seen = 1; m.snd = 0; m.hi = 0;
  m.H.took(m.n);
  el.classList.add("nxmi-on");
  nxMiHush();
  setTimeout(nxMiCover, 700);
  if (we.on && !nxMiCtx()) try { n(); we.ctx.resume().catch(() => {}); } catch (e) {}                  // some give it: a visitor who comes often, a page loaded again
  nxMiEar();
  const x = nxMiEl(".nxmi"), st = nxMiEl(".nxmi-st");
  st.appendChild(v);
  nxMiFit();
  x.addEventListener("click", e => { e.stopPropagation(); if (e.target.closest(".nxmi-sk")) m.tin = 0; nxMiTap(); });
  x.focus({preventScroll: true});                                             // (the screen, not the button: who comes by a link would see the ring of the keyboard round it)
  const c = we.ctx;
  c && !m.wired && (m.wired = 1, c.addEventListener("statechange", () => { if (!m.on || c.state !== "running") return; m.st === "door" ? m.enter(1) : nxMiSound(); }));
  let t0 = performance.now(); const fail = () => { if (run === m.run && m.st === "wait") nxMiQuick(); };
  const go = () => {
    if (run !== m.run || m.st !== "wait") return;
    if (document.hidden) { t0 = performance.now(); return void setTimeout(go, 150); }                    // opened in a tab behind: it waits to be looked at
    const t = performance.now() - t0;
    if (v.error || t > 3500) return fail();
    if (v.readyState < (t > 300 ? 3 : 4) && !(t > 120 && v.networkState === 1) && t < 2200) return void setTimeout(go, 40);       // (1 = idle: it will bring no more by itself)
    if (t < 2400 && nxMiCtx() && !nxMiEar()) return void setTimeout(go, 40);                // the film waits for its first note
    m.st = "film";
    v.currentTime && (v.currentTime = 0);
    const p = v.play(), first = () => { if (run !== m.run || m.st !== "film") return; v.classList.add("on"); nxMiBare(); nxMiSound(); };
    v.requestVideoFrameCallback ? v.requestVideoFrameCallback(first) : v.addEventListener("playing", first, {once: true});
    p && p.catch(() => { if (run === m.run && m.st === "film" && !v.classList.contains("on")) nxMiQuick(); });
    let last = -1, still = performance.now(), kick = 0; const tp = still;
    const tick = () => {
      if (run !== m.run || m.st !== "film") return;
      const t = v.currentTime;
      if (t !== last) { last = t; still = performance.now(); }
      if (t < .05 && !kick && v.readyState > 2 && performance.now() - tp > 500) { kick = 1; v.pause(); v.play().catch(() => {}); }          // Safari sometimes says that it plays, and stays where it is
      if (t > m.e.s - 1.15) nxMiSit();
      if (v.ended || t >= m.e.s - .05) return nxMiLand();
      if (t ? performance.now() - still > 1800 : performance.now() - t0 > 3500) return v.classList.contains("on") && t > .4 ? nxMiSkip() : nxMiQuick();       // it stopped coming, or never came
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  const start = () => { t0 = performance.now(); m.st = "wait"; go(); }, live = () => run === m.run && m.on;
  // PRESS START: a touch is all that browsers ask for. (auto: the browser gave the sound by itself, a moment late)
  // The film is under the picture of the door all the time, never taken out of the page: a film shown and played in the same instant stays black in Safari (25/12/2026)
  m.enter = auto => {
    if (m.st !== "door") return;
    m.st = "ask"; m.tin = performance.now(); auto || nxMiVoice(); nxMiPrime(); nxMiEar();
    x.classList.add("in");
    const t = m.tin, w = () => { if (!live() || m.st !== "ask") return; if (!nxMiCtx() && performance.now() - t < 1500) return void setTimeout(w, 20); auto || nxMfFx("tock", 1); start(); };
    w();
  };
  const z = m.H.z, i = m.H.w, ask = we.on && !nxMiCtx();
  m.H.z = m.H.w = null;
  if (z || ask) {
    m.pic = i || new Image();
    if (i) i.style.animationDelay = `${-(performance.now() - (m.H.wt || performance.now())) / 1000}s`;                  // it was there already (the head of the page): it does not come in again
    else { m.pic.alt = ""; m.pic.src = m.H.d.wait[m.up]; }
    m.pic.className = "wt"; st.appendChild(m.pic);
  }
  z && z.remove();
  if (!ask) return start();
  m.st = "door"; x.classList.add("door");
  setTimeout(() => live() && m.st === "door" && nxMiPrime(), 60);              // a telephone brings nothing of a film until it is asked to play: asked now, while she waits
}
// the picture of the door gives way to the film (or to whatever is under it)
function nxMiBare(ms = 200) {
  const m = nxMi, i = m.pic, x = nxMiEl(".nxmi");
  x && x.classList.remove("door", "in");
  m.pic = null;
  if (!i) return;
  const a = getComputedStyle(i).opacity;
  i.style.animation = "none";
  nxMiGo(i, [{opacity: a}, {opacity: 0}], {duration: ms, fill: "both"}).onfinish = () => i.remove();
}
// a touch, or Enter: at the door it lets her begin; on the film it skips
function nxMiTap() {
  const m = nxMi;
  if (m.st === "door") return m.enter();
  if (m.st === "ask" || performance.now() - (m.tin || -1e4) < 600) return;       // (PRESS START touched twice is not a skip)
  nxMiVoice(); nxMiSkip();
}
// the sound joins the film at the second where the film is (what is started now is heard a moment later: .05 s and the way to the loudspeaker)
function nxMiSound() {
  const m = nxMi, c = nxMiCtx(), v = m.v;
  if (!c || !we.on || m.st !== "film" || v.paused) return;
  const t = c.currentTime + .05, off = v.currentTime + .05 + (c.outputLatency || c.baseLatency || 0) - m.H.d.pre;
  if (!m.src) m.src = nxMiNoise(m.n, off, t);
  if (!(m.snd & 2) && xe.on && nxMfSn.on) {
    xe.run || d();
    const st = nxMfBand();
    if (typeof nxBdFrom !== "function" || nxBdSave()) { NXR.alt = st; xe.step = 0; xe.t = t; m.snd |= 2; }
    else if (nxBdFrom(st, nxMiBand[m.n], off, t)) { NXR.alt = st; m.snd |= 2; }
    if (m.snd & 2) { xe.g.gain.cancelScheduledValues(c.currentTime); xe.g.gain.setValueAtTime(off > .4 ? .02 : .55, c.currentTime); off > .4 && xe.g.gain.linearRampToValueAtTime(.55, t + .15); m.hold = 0; }        // (in the middle of a bar it comes up, it does not burst in)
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
  m.pics = m.pic = null; m.sat = 0; m.q && (m.q = null);
  setTimeout(() => nxMi.on || nxMiNext(), 1500);
}
// the office is there (its words come with the first file of the page) → true
const nxMiReady = () => !!(nxMf.d && document.querySelector("#nxmf .nxmf-body > *"));
function nxMiHello() {
  if (!nxMf.on || nxMi.bye) return;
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
// she sits down at her desk before the picture lets her go: unseen, and already moving. In the middle of the landing it cost it a stumble of its own
// The whole page is put there too, behind the black of the opening: painted, its first pictures decoded. When she lands only that black has to go; nothing of the page moves or fades by itself
// (each piece used to come in on its own, and in Safari a piece that ends its fade may be missing for an instant: the page blinked)
function nxMiSit() {
  const m = nxMi;
  if (m.sat || !nxMf.on || !nxMiReady()) return;
  m.sat = 1; nxMnAt();
  m.el.classList.add("nxmi-go"); m.el.classList.remove("nxmi-on");
  [...m.el.querySelectorAll(".nxmf-body img")].slice(0, 3).forEach(i => i.decode && i.decode().catch(() => {}));
}
// ---- the quick one. el: the office, already under construction behind it
function nxMiLamp(el) {
  const m = nxMi, x = el.querySelector(".nxmi"), run = ++m.run;
  m.el = el; m.on = 1; m.st = "wait"; m.hi = 0;
  nxMiVoice(); nxMiHush(); nxMiGet("go"); nxMiGet("land");
  el.classList.add("nxmi-on");
  nxMiFit(); nxMiCover();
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
    nxMiSet(); nxMiBare();
    x.classList.add("lay", "lit");
    nxMiHit("go", .32, 0, "tock");                                            // the main switch: the light comes on
    setTimeout(() => { if (!here()) return; nxMiSit(); nxMiSeen(() => here() && nxMiLand()); }, 440);      // the page is made ready while nothing moves: she and her name are there, still
  });
}
// the letters of the title, each on its line, whatever the fonts of the system do → where each one is
const nxMiIn = r => ({x: (r.left - nxMi.x) / nxMi.k, y: (r.top - nxMi.y) / nxMi.k, w: r.width / nxMi.k, h: r.height / nxMi.k});
const nxMiBox = (node, i) => { const g = document.createRange(); g.setStart(node, i); g.setEnd(node, i + 1); return nxMiIn(g.getBoundingClientRect()); };
function nxMiSet() {
  const m = nxMi, L = nxMiEl(".lt", 1);
  return m.L.let.map((q, i) => { const s = L[i], r = nxMiBox(s.firstChild, 0); s.style.top = `${(parseFloat(s.style.top) || 0) + q[2] - m.L.asc * m.L.size - r.y}px`; return nxMiBox(s.firstChild, 0); });
}
// where the page keeps the letters of its title and her, told as the way from the big ones (null: this page has none; the archive has another title)
function nxMiSeat(el) {
  const m = nxMi, h2 = el.querySelector(".nxmf-desk h2"), mav = el.querySelector(".nxdv-mav"), tx = h2 && /^Mandy Files/.test(h2.textContent) && h2.firstChild, L = nxMiEl(".lt", 1), big = nxMiSet(), [bx, by, bw] = m.e[m.up].box, r = mav && nxMiIn(mav.getBoundingClientRect()), w = r && r.w * 1220 / 960;      // (her pictures are wider than her place at the desk: 1220 and 960)
  return {h2, mav, L, h: r && r.w ? `translate(${r.x + r.w / 2 - w / 2 - bx}px,${r.y - by}px) scale(${w / bw})` : null,
    t: tx ? L.map((s, i) => { const a = big[i], b = nxMiBox(tx, i < 5 ? i : i + 1), z = b.h / a.h, lx = parseFloat(s.style.left), ly = parseFloat(s.style.top); return `translate(${b.x - (a.x - lx) * z - lx}px,${b.y - (a.y - ly) * z - ly}px) scale(${z})`; }) : null};
}
// An animation whose end is written on the piece from the first moment. Safari moves the pieces by itself, away from the page; when it is done and the page is busy, it goes back for an
// instant to what the page last said: the office came in, went out, and came in again (25/12/2026, seen in its engine)
const nxMiGo = (e, f, o) => { const a = e.animate(f, o); Object.assign(e.style, f[f.length - 1]); return a; };
function nxMiLand() {
  const m = nxMi, run = m.run, x = nxMiEl(".nxmi"), S = nxMiEl(".nxmi-st"), v = m.v;
  if (!nxMiReady()) return void setTimeout(() => run === m.run && nxMiLand(), 60);                       // she waits with her name
  m.st = "land";
  const still = nxMiEl("img", 1).some(i => !i.complete || !i.naturalWidth);
  if (still) { m.st = "film"; return nxMiSkip(); }
  const fast = x.classList.contains("fast"), F = fast ? .6 : 1;
  x.style.pointerEvents = "none";                                           // from here on the page answers
  const el = m.el, body = el.querySelector(".nxmf-body"), h2 = el.querySelector(".nxmf-desk h2"), mav = el.querySelector(".nxdv-mav"), D = 820, E = "cubic-bezier(.62,0,.30,1)";
  body.scrollTop = 0; nxMiBare();
  const {L, t: to, h: seat} = nxMiSeat(el);
  x.classList.add("lay");                                                  // the layers are under the film; it goes, and they are the same picture
  if (v) v.style.opacity = 0;
  nxMiHit("land", fast ? .34 : 0);
  el.classList.add("nxmi-go"); el.classList.remove("nxmi-on");
  const go = (e, f, o) => { if (!e) return; o = {duration: D, delay: 60, easing: E, fill: "both", ...o}; nxMiGo(e, f, {...o, duration: o.duration * F, delay: o.delay * F}); };
  x.style.background = "none";                                              // (only places and transparencies change from here on: the graphics card does it alone, nothing is painted again)
  go(nxMiEl(".bk"), [{opacity: 1}, {opacity: 0}], {duration: 640, delay: 230, easing: "ease-in-out"});
  go(nxMiEl(".rm"), [{opacity: 1}, {opacity: 0}], {duration: 700, delay: 120, easing: "ease-in-out"});
  go(nxMiEl(".sh"), [{opacity: 1}, {opacity: 0}], {duration: 420});
  go(nxMiEl(".nxmi-sk"), [{opacity: 1}, {opacity: 0}], {duration: 200, delay: 0});
  const hr = nxMiEl(".hr");
  if (mav) {
    go(hr, [{transform: "none"}, {transform: seat}]);
    go(hr.querySelector(".a"), [{opacity: 1}, {opacity: 0}], {duration: 520, delay: 200});
  } else go(hr, [{opacity: 1}, {opacity: 0}], {duration: 420});
  L.forEach((s, i) => to ? go(s, [{transform: "none"}, {transform: to[i]}], {delay: 60 + i * 13}) : go(s, [{opacity: 1}, {opacity: 0}], {duration: 300}));
  mav && nxMiSit();
  setTimeout(() => {
    if (run !== m.run) return;
    if (h2) h2.style.visibility = "visible";
    nxMiSeen(() => L.forEach(s => h2 ? nxMiGo(s, [{opacity: 1}, {opacity: 0}], {duration: 160, fill: "both"}).onfinish = () => s.remove() : s.remove()));      // the title of the page is under them, and has been seen
    nxMiHello();
    const t0 = performance.now(), end = () => {
      if (run !== m.run) return;
      if (mav && nxMnHow() && !mav.classList.contains("live") && performance.now() - t0 < 1800) return void setTimeout(end, 50);
      if (mav) mav.style.opacity = 1;
      nxMiSeen(() => {
        if (run !== m.run) return;
        go(hr, [{opacity: 1}, {opacity: 0}], {duration: 420, delay: 0, easing: "linear"});
        setTimeout(() => { if (run !== m.run) return; nxMiOver(); if (h2) h2.style.visibility = ""; if (mav) mav.style.opacity = ""; }, 460);
      });
    };
    end();
  }, (D + 60 + 9 * 13) * F + 10);
}
// ---- the way out (the owner chose it among three in out/mandy-exit: "Use o 3"): the cover of the file shuts on the office, and the closed file falls off the screen; the site is behind it.
// (25/12/2026, the owner, on an iPhone: "aperto o x e não aparece o arquivo sendo fechado". Two things. LEAVE already answered while the opening was landing, and closed with no way out. And
// Safari was asked to make the cover, a page of its own with paper, letters and a mask, in the same instant in which it had to move: when it was drawn it was shut already.) So:
//   the cover is one picture, painted here while the visitor looks at the office (nxMiPaint), and it moves only once the browser has really put it on the screen (nxMiSeen);
//   the site comes back behind the office while the cover shuts, not after: no wait with the file shut; it stays still until the file is gone (html.nxmi-out, perf_pc.js).
// shut: closes the office. It is called when the cover hides everything, and the file only falls when the site has been drawn: however slow the machine, no half-made page is ever seen
const nxMiSeen = f => { let d = 0; const g = () => { d++ || f(); }; requestAnimationFrame(() => requestAnimationFrame(g)); setTimeout(g, 450); };
const nxMiKeyOf = () => [innerWidth, innerHeight, nxV3T("en", "pt")].join();
const nxMiCover = () => {                                                     // its paper, the ink of its stamp and its noise are brought as soon as the opening is on its way, and it is painted in a quiet moment
  const m = nxMi, x = m.H && m.H.d.x;
  if (!x) return;
  we.ctx && we.on && nxMiGet("shut");
  if (m.cov) return;
  m.cov = m.H.can() ? [x.paper, x.ink].map(u => { const i = new Image(); i.src = u; return i; }) : [];
  const soon = () => (self.requestIdleCallback ? f => requestIdleCallback(f, {timeout: 900}) : f => setTimeout(f, 80))(() => { if (nxMf.on && !m.bye && !(m.on && m.st === "land")) nxMiPaint(); });
  Promise.all([...m.cov.map(i => i.decode ? i.decode() : 0), ...["nxLime", "nxElite"].map(f => document.fonts && document.fonts.load("80px " + f, "Mandy Files"))]).then(soon, soon);
};
addEventListener("resize", () => { clearTimeout(nxMi.rz); nxMi.rz = setTimeout(() => nxMf.on && nxMi.art && !nxMi.bye && nxMi.art.key !== nxMiKeyOf() && nxMiPaint(), 350); });
// the cover, for this screen and this language: paper, the worn border, the fold of the spine, the label and the stamp
function nxMiPaint() {
  const m = nxMi, T = nxV3T, W = innerWidth, H = innerHeight, k = Math.min(Math.max(1, devicePixelRatio || 1), 2, Math.sqrt(42e5 / (W * H))), up = W < H, [paper, ink] = (m.cov || []).map(i => i.complete && i.naturalWidth ? i : null);
  const mk = (w, h) => { const c = document.createElement("canvas"), g = c.getContext("2d"); c.width = Math.ceil(w * k); c.height = Math.ceil(h * k); g.scale(k, k); return [c, g]; }, [c, g] = mk(W, H);
  const grad = (q, x0, y0, x1, y1, ...L) => { const r = q.createLinearGradient(x0, y0, x1, y1); L.forEach(([o, f]) => r.addColorStop(o, f)); return r; }, min = (a, b, d) => Math.min(a * W / 100, b, d * H / 100);
  // a line of text round x, its box beginning at y (l = height of the line, s = space between letters, both in letters)
  const say = (q, t, x, y, size, font, l, s) => { q.font = `400 ${size}px ${font}, Georgia, serif`; q.textBaseline = "alphabetic"; const b = q.measureText("M"), A = b.fontBoundingBoxAscent || size * .8, D = b.fontBoundingBoxDescent || size * .2, Y = y + (l * size - A - D) / 2 + A;
    if (!s) { q.textAlign = "center"; return q.fillText(t, x, Y); }
    q.textAlign = "left"; const w = [...t].map(e => q.measureText(e).width + s * size); let X = x - w.reduce((a, e) => a + e, -s * size) / 2; [...t].forEach((e, i) => { q.fillText(e, X, Y); X += w[i]; }); };
  g.fillStyle = grad(g, 0, 0, W, H, [0, "#dcc391"], [1, "#a98650"]); g.fillRect(0, 0, W, H);
  if (paper) { const z = Math.max(W / paper.naturalWidth, H / paper.naturalHeight), w = paper.naturalWidth * z, h = paper.naturalHeight * z; g.drawImage(paper, (W - w) / 2, (H - h) / 2, w, h); }
  const B = Math.max(W, H) * .09, F = Math.max(W, H) * .042;
  g.save(); g.shadowColor = "rgba(76,44,10,.5)"; g.shadowBlur = B * k; g.fillStyle = "#4c2c0a"; g.beginPath(); g.rect(-2 * B, -2 * B, W + 4 * B, H + 4 * B); g.rect(0, 0, W, H); g.fill("evenodd"); g.restore();
  g.fillStyle = "rgba(255,240,205,.35)"; g.fillRect(W - 3, 0, 3, H); g.fillRect(0, 0, W, 3);
  g.fillStyle = grad(g, 0, 0, F, 0, [0, "rgba(60,34,8,.55)"], [.55, "rgba(255,240,205,.25)"], [.88, "rgba(70,40,10,.38)"], [1, "rgba(70,40,10,0)"]); g.fillRect(0, 0, F, H);
  // the label
  const w = up ? W * .8 : Math.min(W * .74, 860, H * 1.25), s1 = min(3.6, 26, 4), s2 = min(14, 126, 18), s3 = min(3.4, 24, 3.8), in1 = Math.min(W * .016, 13);
  g.font = `400 ${s2}px nxLime, Georgia, serif`;
  const L = g.measureText("Mandy Files").width > w ? ["Mandy", "Files"] : ["Mandy Files"], p1 = min(5, 46, 6), m1 = min(2.4, 20, 3), m2 = min(1.8, 14, 2), h = p1 + s1 + m1 + s2 * .95 * L.length + m2 + s3 + min(4.6, 42, 5.5);
  g.save(); g.translate(W / 2, H * (up ? .38 : .41)); g.rotate(-1.2 * Math.PI / 180); g.translate(0, -h / 2);
  g.save(); g.shadowColor = "rgba(50,28,6,.45)"; g.shadowBlur = 8 * k; g.shadowOffsetY = 3 * k; g.fillStyle = "#f3e6c8"; g.fillRect(-w / 2, 0, w, h); g.restore();
  g.strokeStyle = g.fillStyle = "#8e2028"; g.lineWidth = 2; g.strokeRect(-w / 2 + in1 + 1, in1 + 1, w - 2 * in1 - 2, h - 2 * in1 - 2);
  say(g, T("CASE FILE", "ARQUIVO"), 0, p1, s1, "nxElite", 1, .24);
  g.fillStyle = "#221508"; L.forEach((t, i) => say(g, t, 0, p1 + s1 + m1 + i * s2 * .95, s2, "nxLime", .95));
  g.fillStyle = "#5b431d"; say(g, T("Everything in it happened on the chain", "Tudo nele aconteceu na blockchain"), 0, h - min(4.6, 42, 5.5) - s3, s3, "nxElite", 1);
  g.restore();
  // the stamp: red ink, where the ink took
  const t = T("CLOSED", "FECHADO"), z = T(0, 1) ? min(15, 122, 19) : min(17, 132, 20);
  g.font = `400 ${z}px nxElite, monospace`;
  const sw = [...t].reduce((a, e) => a + g.measureText(e).width + .05 * z, 0) + .85 * z, sh = 1.37 * z, [c2, q] = mk(sw, sh);
  q.strokeStyle = q.fillStyle = "#a9121b"; q.lineJoin = "round"; q.lineWidth = .085 * z; q.strokeRect(.0425 * z, .0425 * z, sw - .085 * z, sh - .085 * z);
  say(q, t, sw / 2, .245 * z, z, "nxElite", 1, .05);
  if (ink) { q.globalCompositeOperation = "destination-in"; q.drawImage(ink, 0, 0, sw, sh); }
  g.translate(W * (up ? .54 : .66), H * (up ? .72 : .74)); g.rotate(-11 * Math.PI / 180); g.drawImage(c2, -sw / 2, -sh / 2, sw, sh);
  c.key = nxMiKeyOf(); c.inked = !!ink;
  return m.art = c;
}
const nxMiWay = (n, f) => Array.from({length: n + 1}, (_, i) => f(i / n)), nxMiSg = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
function nxMiBye(shut) {
  const m = nxMi, R = document.documentElement, was = document.getElementById("nxmf"), w = document.createElement("div"), snd = m.H.d.s.shut;
  m.bye = 1;
  if (m.on) { m.run++; nxMiQuiet(); }                                         // she was still coming in: whatever she was doing stops here
  nxDvMOn() && nxDvMStop();
  was.querySelectorAll("video").forEach(v => v.pause());
  const art = m.art && m.art.key === nxMiKeyOf() ? m.art : nxMiPaint();
  w.className = "nxmi-by"; w.setAttribute("aria-hidden", "true"); w.style.perspective = 1.9 * Math.max(innerWidth, innerHeight) + "px";
  w.innerHTML = '<i class="dk"></i><i class="sd"></i><div class="cv"><i class="lo"></i></div>';
  const el = c => w.querySelector("." + c), go = (e, f, ms) => nxMiGo(e, f, {duration: ms, easing: "linear", fill: "both"}), W = innerWidth, H = innerHeight, sg = nxMiSg;
  el("cv").prepend(art);
  R.classList.add("nxmi-out");
  document.body.appendChild(w);
  let gone = 0, off = 0, over = 0;
  // the file is gone: the site goes on. m.fin: it is wanted now (the visitor opens the files again while it falls)
  const end = m.fin = () => { if (over++) return; w.remove(); R.classList.remove("nxmi-out"); m.bye = 0; m.fin = null; const a = m.again; m.again = null; a && a(); };
  const flat = () => {
    if (gone++) return;
    shut();
    el("sd").remove();
    nxMiSeen(fall);
  };
  // it shuts: .24 s, faster and faster
  nxMiSeen(() => {
    const a = k => k ** 1.5, last = go(el("cv"), nxMiWay(12, k => ({transform: `rotateY(${-90 * (1 - a(k))}deg)`})), 240);
    go(el("sd"), nxMiWay(12, k => ({transform: `translateX(${100 * (a(k) - 1)}%)`})), 240);
    go(el("lo"), nxMiWay(12, k => ({opacity: .58 * (1 - a(k))})), 240);
    nxMiNoise("shut", 0, 0, snd.fall - .02) || nxMfFx("paper");
    last.onfinish = flat; setTimeout(flat, 900);
    nxMiSeen(() => { if (gone) return; R.classList.remove("nxmf-on"); nxDv.on || R.classList.remove("nxdv-lock"); });      // the cover is on its way, moved by the browser alone: the site is drawn meanwhile, behind the office
  });
  // it falls: .4 s
  function fall() {
    if (off++) return;
    w.style.pointerEvents = "none"; w.style.perspective = "none"; el("cv").classList.add("off");
    nxMiNoise("shut", snd.fall);
    go(el("dk"), nxMiWay(8, k => { const q = sg(k * .4, .07, .35); return {opacity: .7 * (1 - q * q * (3 - 2 * q))}; }), 400);
    go(el("cv"), nxMiWay(24, k => { const t = k * .4, h = sg(t, 0, .1), b = sg(t, .08, .4) ** 2; return {transform: `translate(${b * W * .1}px,${b * H * 1.35}px) rotate(${1.1 * h + 9 * b}deg) scale(${1 - .1 * (1 - (1 - h) ** 3) - .018 * Math.sin(h * Math.PI)})`}; }), 400).onfinish = end;
    setTimeout(end, 1200);
  }
}
// a key while it plays: Esc, Enter or space = skip. true = it was for the opening
function nxMiKey(e) {
  if (nxMi.bye) { e.preventDefault(); e.stopImmediatePropagation(); return true; }
  if (!nxMi.on) return false;
  if (["Escape", "Enter", " "].includes(e.key)) { e.preventDefault(); e.stopImmediatePropagation(); if (!e.repeat && nxMi.st !== "ask") e.key === "Escape" ? nxMiSkip() : nxMiTap(); }
  else if (e.key === "Tab") e.preventDefault();
  return true;
}
addEventListener("resize", () => nxMi.on && nxMi.st !== "land" && nxMiFit());
document.addEventListener("visibilitychange", () => { if (document.hidden && nxMi.on && nxMi.st !== "land") { if (nxMi.st === "film") nxMiSkip(); } });
self.nxMiDbg = () => ({on: nxMi.on, bye: nxMi.bye, st: nxMi.st, n: nxMi.n, q: nxMi.q, nq: nxMi.nq, seen: nxMi.seen, snd: nxMi.snd, src: !!nxMi.src, hold: nxMi.hold, t: nxMi.v && nxMi.v.currentTime, rs: nxMi.v && nxMi.v.readyState, file: nxMi.v && nxMi.v.currentSrc, k: nxMi.k, bag: (() => { try { return localStorage.getItem("nx_mib"); } catch (e) {} })()});
