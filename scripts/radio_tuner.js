/* Sintonizador da NEXORA FM (Fase D9 do CLAUDE.md): um rádio de verdade dentro da FM. Fonte legível; o radio_fm.py injeta
   este arquivo depois do radio_fm.js (mesmo escopo: NXR, xe, we, Ht, nxfmSt, NXFMD...).
   - Cada estação mora numa frequência (88.1 a 107.9 MHz, de 1,1 em 1,1) e o ponteiro do dial anda de verdade.
   - Botão giratório (arrastar girando, roda do mouse, ↑ ↓ com o botão em foco), arrastar no dial (mouse) e as setinhas.
   - Fora de estação: chiado. Chegando perto: a música aparece abafada e misturada com o chiado; na estação: só a música.
   - Setinhas (o jeito rápido): o ponteiro varre o dial até a próxima estação (ou favorita), passando pelo chiado; apertar
     de novo durante a varredura já mira a seguinte. Soltar perto de uma estação puxa o ponteiro para ela (sintonia fina).
   O som: xe.g (música) → filtro → ganho do sinal → mistura ← chiado (ruído filtrado); mistura → we.m (volume do site).
   Ao fechar a FM a ligação original (xe.g → we.m) volta. Tudo com prefixo nxtu. */
const NXTU = {f: 98, sw: null, lk: -1, drag: 0, s: 1, k: 0, idleT: 0, moving: 0, quiet: 0, ui: {}};
const NXTU_T = {
  en: {lock: "STEREO", tun: "TUNING", nos: "NO SIGNAL", nosig: "NO SIGNAL", help: "← → STATIONS · TURN THE KNOB TO TUNE", knob: "Tuning knob"},
  pt: {lock: "ESTÉREO", tun: "SINTONIZANDO", nos: "SEM SINAL", nosig: "SEM SINAL", help: "← → ESTAÇÕES · GIRE O BOTÃO PARA SINTONIZAR", knob: "Botão de sintonia"}
};
const NXTU_LO = 87.5, NXTU_HI = 108.0;
function nxtuT(k) { return (NXTU_T[nxfmL()] || NXTU_T.en)[k] }
function nxtuFq(k) { return Math.round((88.1 + k * 1.1) * 10) / 10 }             // frequência da estação k
function nxtuPos(f) { return 3.5 + (f - 88.1) / ((NXR.st.length - 1) * 1.1) * 93 } // % no dial (bate com os rótulos)
function nxtuNear(f) {
  let k = Math.round((f - 88.1) / 1.1); k = Math.max(0, Math.min(NXR.st.length - 1, k));
  return {k, d: Math.abs(f - nxtuFq(k))};
}
// força do sinal: 1 na estação (±0,06 MHz), cai até 0 a 0,5 MHz dela
function nxtuSig(d) { if (d <= .06) return 1; if (d >= .5) return 0; const x = (.5 - d) / .44; return x * x * (3 - 2 * x) }

/* ---------- som ---------- */
function nxtuAttach() {
  const T = NXTU, c = we.ctx; if (T.tg || !c || !xe.g) return;
  T.tf = c.createBiquadFilter(); T.tf.type = "lowpass"; T.tf.frequency.value = 20000; T.tf.Q.value = .7;
  T.tg = c.createGain(); T.mx = c.createGain();
  try { xe.g.disconnect() } catch (e) {}
  xe.g.connect(T.tf); T.tf.connect(T.tg); T.tg.connect(T.mx); T.mx.connect(we.m);
  // chiado: ruído branco do site (we.nb) com graves e agudos cortados = "shhh" de rádio fora de estação
  const nb = we.nb || (() => { const n = 2 * c.sampleRate, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); for (let j = 0; j < n; j++) d[j] = 2 * Math.random() - 1; return b })();
  T.ns = c.createBufferSource(); T.ns.buffer = nb; T.ns.loop = !0;
  const hp = c.createBiquadFilter(); hp.type = "highpass"; hp.frequency.value = 420;
  const lp = c.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 7200;
  T.sg = c.createGain(); T.sg.gain.value = 0;
  T.ns.connect(hp); hp.connect(lp); lp.connect(T.sg); T.sg.connect(T.mx); T.ns.start();
  T.last = null; T.dirty = 1;
}
function nxtuDetach() {
  const T = NXTU; if (!T.tg) return;
  try { T.ns.stop() } catch (e) {}
  [T.ns, T.sg, T.tf, T.tg, T.mx].forEach(n => { try { n.disconnect() } catch (e) {} });
  try { xe.g.disconnect() } catch (e) {}
  try { xe.g.connect(we.m) } catch (e) {}
  T.tg = T.tf = T.sg = T.mx = T.ns = null;
}
function nxtuAudio(now) {
  const T = NXTU; if (!T.tg) return;
  const s = T.s, c = we.ctx, ct = c.currentTime;
  // parado na estação: nada a fazer (só uma vez)
  if (s >= 1 && !T.dirty && T.last === 1) return;
  T.last = s >= 1 ? 1 : 0; T.dirty = 0;
  const fade = s < 1 ? (1 - s) * .45 * (.5 + .5 * Math.sin(now / 97) * Math.sin(now / 41.3)) : 0; // o sinal "respira" perto da estação
  const gm = s <= 0 ? 0 : Math.pow(s, .9) * (1 - fade);
  const gs = (s >= 1 || !xe.run) ? 0 : .06 * Math.pow(1 - s, 1.1) * (.8 + .4 * Math.random()) * (Ht.spk ? .35 : 1);
  T.tg.gain.setTargetAtTime(gm, ct, .025);
  T.tf.frequency.setTargetAtTime(700 + 19300 * Math.pow(s, 2.2), ct, .03);
  T.sg.gain.setTargetAtTime(gs, ct, .02);
}

/* ---------- movimento do ponteiro ---------- */
function nxtuReady() { return NXFM.on && !!NXTU.tg && xe.run }
// setinhas: próxima estação (ou favorita) acima/abaixo da frequência de agora; durante a varredura, conta a partir do alvo
function nxtuStep(dir) {
  const T = NXTU; if (!nxtuReady()) return !1;
  const Fv = (NXR.fav.length ? NXR.fav : NXR.st.map((x, j) => j)).slice().sort((a, b) => a - b);
  const ref = T.sw ? T.sw.f1 : T.f;
  let j = dir > 0 ? Fv.find(x => nxtuFq(x) > ref + .05) : [...Fv].reverse().find(x => nxtuFq(x) < ref - .05);
  if (j === undefined) j = dir > 0 ? Fv[0] : Fv[Fv.length - 1];
  return nxtuSeek(j);
}
// varre até a estação i (setinhas, dial, "a seguir", aleatório: tudo que chamaria nxRSet com a FM aberta)
function nxtuSeek(i, dur) {
  const T = NXTU; if (!nxtuReady() || !NXR.st[i]) return !1;
  const f1 = nxtuFq(i), dist = Math.abs(f1 - T.f);
  T.drag = 0; clearTimeout(T.idleT);
  if (dist < .02 && !T.sw) { nxtuLock(i); return !0 }
  T.sw = {f0: T.f, f1, t0: performance.now(), dur: dur || Math.max(650, Math.min(1700, 520 + 300 * Math.pow(dist, .75))), i};
  T.moving = 1; NXFMD.el.classList.add("tuning");
  return !0;
}
function nxtuSet(f) {                                   // botão, roda, arrastar no dial
  const T = NXTU; T.sw = null; T.f = Math.max(NXTU_LO, Math.min(NXTU_HI, f)); T.moving = 1; T.dirty = 1;
  NXFMD.el.classList.add("tuning");
}
// a pessoa parou de mexer: perto de uma estação, o ponteiro é puxado para ela; longe, fica no chiado
function nxtuSettle() {
  const T = NXTU; if (T.drag || T.sw) return;
  const {k, d} = nxtuNear(T.f);
  if (d <= .06) return nxtuLock(k);
  if (d <= .32) return void nxtuSeek(k, 280);
  T.moving = 0; T.lk = -1; NXFMD.el.classList.remove("tuning"); NXFMD.el.classList.add("nosig");
  clearTimeout(T.parkT); T.parkT = setTimeout(() => { if (T.lk === -1 && NXFM.on) nxfmUse("chill", 76) }, 900); // no chiado ela só balança
}
function nxtuLock(k) {
  const T = NXTU; T.sw = null; T.drag = 0; T.moving = 0; T.f = nxtuFq(k); T.dirty = 1; clearTimeout(T.parkT);
  const el = NXFMD.el; el.classList.remove("tuning", "nosig");
  NXR.i = k;
  if (T.lk !== k) {
    T.lk = k;
    try { localStorage.setItem("nx_radio", k) } catch (e) {}
    try { nxRName() } catch (e) {}
    nxfmSt(k);                                          // tema, painel, dança e o anúncio da Mandy
  } else { nxfmRender(); nxfmMandy(k) }
  nxtuUI(1);
}
function nxtuTick(now) {
  const T = NXTU; if (!NXFM.on) return;
  if (!T.tg && xe.g && we.ctx && xe.run) { nxtuAttach(); NXFM.an && T.mx.connect(NXFM.an) }
  if (T.intro && T.tg) { T.intro = 0; nxtuSeek(T.lk, 1100) }
  if (T.sw) {
    const e = Math.min(1, (now - T.sw.t0) / T.sw.dur), q = e < .5 ? 2 * e * e : 1 - Math.pow(-2 * e + 2, 2) / 2;
    T.f = T.sw.f0 + (T.sw.f1 - T.sw.f0) * q; T.dirty = 1;
    if (e >= 1) { const i = T.sw.i; T.sw = null; nxtuLock(i) }
  }
  const {k, d} = nxtuNear(T.f); T.s = nxtuSig(d); T.k = k;
  // o motor da rádio toca a estação mais perto (a troca acontece no meio do caminho, onde só tem chiado)
  if (k !== NXR.i && (T.moving || T.lk === -1)) NXR.i = k;
  nxtuAudio(now);
  if (T.moving || T.dirty || T.lk === -1) nxtuUI(0);
}

/* ---------- tela: ponteiro, mostrador, botão ---------- */
function nxtuMount(el) {
  const T = NXTU, dl = el.querySelector(".dl"); if (!dl || dl.querySelector(".tun")) return;
  const tun = document.createElement("div"); tun.className = "tun";
  tun.innerHTML = '<div class="lcd"><div class="rd"><b class="fq">98.0</b><span>MHz</span></div><div class="row"><span class="sm"><i></i><i></i><i></i><i></i><i></i></span><span class="ts"></span></div></div>' +
    '<div class="kn" role="slider" tabindex="0" aria-valuemin="87.5" aria-valuemax="108" aria-valuenow="98"><div class="kr"><i></i></div></div>';
  dl.appendChild(tun);
  const hp = document.createElement("small"); hp.className = "hp"; dl.insertBefore(hp, el.querySelector(".dw"));   // dica na linha do "todas as estações"
  const kn = tun.querySelector(".kn"), tr = el.querySelector(".tr"), dw = el.querySelector(".dw");
  T.ui = {fq: tun.querySelector(".fq"), sm: [...tun.querySelectorAll(".sm i")], ts: tun.querySelector(".ts"), hp, kn, kr: tun.querySelector(".kr"), nd: el.querySelector(".nd"), tr, dw};
  // girar o botão: o ângulo do dedo/mouse em volta do centro; uma volta = 2 MHz
  let a0 = 0;
  const ang = e => { const r = kn.getBoundingClientRect(); return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) };
  kn.addEventListener("pointerdown", e => {
    if (!nxtuReady()) return; e.preventDefault(); kn.setPointerCapture(e.pointerId); a0 = ang(e); T.drag = 1; clearTimeout(T.idleT); kn.classList.add("on");
  });
  kn.addEventListener("pointermove", e => {
    if (!T.drag) return; const a = ang(e); let da = a - a0; if (da > Math.PI) da -= 2 * Math.PI; if (da < -Math.PI) da += 2 * Math.PI; a0 = a;
    nxtuSet(T.f + da / (2 * Math.PI) * 2);
  });
  const up = () => { if (!T.drag) return; T.drag = 0; kn.classList.remove("on"); nxtuSettle() };
  kn.addEventListener("pointerup", up); kn.addEventListener("pointercancel", up); kn.addEventListener("lostpointercapture", up);
  // roda do mouse no botão ou no dial: 0,1 MHz por dente
  const wheel = e => {
    if (!nxtuReady() || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return; e.preventDefault();
    T.wacc = (T.wacc || 0) + e.deltaY; const n = Math.trunc(T.wacc / 50); if (!n) return; T.wacc -= n * 50;
    nxtuSet(Math.round((T.f - n * .1) * 10) / 10); clearTimeout(T.idleT); T.idleT = setTimeout(nxtuSettle, 320);
  };
  kn.addEventListener("wheel", wheel, {passive: !1}); dw.addEventListener("wheel", wheel, {passive: !1});
  // teclado com o botão em foco: ↑ ↓ sintonia fina, PageUp/PageDown 1 MHz (← → continuam trocando de estação)
  kn.addEventListener("keydown", e => {
    const st = {ArrowUp: .1, ArrowDown: -.1, PageUp: 1, PageDown: -1}[e.key]; if (!st || !nxtuReady()) return;
    e.preventDefault(); e.stopPropagation(); nxtuSet(Math.round((T.f + st) * 10) / 10); clearTimeout(T.idleT); T.idleT = setTimeout(nxtuSettle, 450);
  });
  // arrastar no dial com o mouse (no celular o dedo rola o dial; para sintonizar, o botão e as setinhas)
  tr.addEventListener("pointerdown", e => {
    if (e.pointerType === "touch" || e.target.closest(".lb") || !nxtuReady()) return;
    e.preventDefault(); tr.setPointerCapture(e.pointerId); T.drag = 2; tr.classList.add("drag");
    const go = ev => { const r = tr.getBoundingClientRect(), p = (ev.clientX - r.left) / r.width * 100; nxtuSet(88.1 + (p - 3.5) / 93 * (NXR.st.length - 1) * 1.1) };
    go(e); tr.onpointermove = ev => T.drag === 2 && go(ev);
    tr.onpointerup = tr.onpointercancel = () => { tr.onpointermove = tr.onpointerup = tr.onpointercancel = null; tr.classList.remove("drag"); T.drag = 0; nxtuSettle() };
  });
  nxtuLabels();
}
function nxtuLabels() {
  const u = NXTU.ui; if (!u.kn) return;
  u.hp.textContent = nxtuT("help"); u.kn.setAttribute("aria-label", nxtuT("knob")); nxtuUI(1);
}
// chamados pela FM (radio_fm.js); com o sintonizador desligado, o radio_fm.py põe substitutos com os mesmos nomes
function nxtuOpen() {     // abre um pouco fora da estação e entra nela, como um rádio ligando
  Object.assign(NXTU, {lk: NXR.i, f: nxtuFq(NXR.i) - .48, s: 0, sw: null, drag: 0, moving: 0, intro: 1, dirty: 1}); nxtuUI(1);
}
function nxtuClose() {    // parado no chiado: fica valendo a estação mais perto; o som volta para a ligação original
  if (NXTU.lk === -1) { NXTU.lk = NXR.i; try { localStorage.setItem("nx_radio", NXR.i); nxRName() } catch (e) {} }
  NXTU.sw = null; NXTU.drag = 0; NXTU.moving = 0; nxtuDetach();
}
function nxtuLbl(j) { return nxtuFq(j).toFixed(1) }   // rótulo do dial: a frequência
function nxtuUI(force) {
  const T = NXTU, u = T.ui; if (!u.kn) return;
  const f = T.f, s = T.s, el = NXFMD.el;
  u.nd.style.left = nxtuPos(f) + "%";
  u.kr.style.transform = "rotate(" + ((f - NXTU_LO) / 2 * 360).toFixed(1) + "deg)";
  const txt = f.toFixed(1); if (u.fq.textContent !== txt) { u.fq.textContent = txt; u.kn.setAttribute("aria-valuenow", txt); u.kn.setAttribute("aria-valuetext", txt + " MHz") }
  const bars = Math.round(s * 5); u.sm.forEach((b, j) => b.classList.toggle("on", j < bars));
  const st = s >= 1 && !T.moving ? "lock" : s < .15 ? "nos" : "tun";
  if (force || u.st !== st) { u.st = st; u.ts.textContent = nxtuT(st); u.ts.dataset.s = st }
  el.classList.toggle("nosig", s < .15);
  // enquanto mexe: o painel TOCANDO AGORA mostra a estação que está entrando (ou "sem sinal"); ao travar, o painel volta
  if (T.moving || T.lk === -1) {
    const nm = s >= .45 ? nxfmName(T.k) : nxtuT("nosig"), q = el.querySelector(".np .nm");
    q.textContent !== nm && (q.textContent = nm);
    el.querySelectorAll(".tr .lb").forEach(b => b.classList.toggle("on", +b.dataset.i === T.k && s >= .45));
    // o dial acompanha o ponteiro quando é mais largo que a tela (celular)
    const dw = u.dw; if (dw.scrollWidth > dw.clientWidth + 4) {
      const x = u.tr.offsetLeft + nxtuPos(f) / 100 * u.tr.offsetWidth, l = dw.scrollLeft, w = dw.clientWidth;
      if (x < l + 60 || x > l + w - 60) dw.scrollLeft = l + (x - w / 2 - l) * .25;
    }
  }
}
