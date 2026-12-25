/*nx-pc*/(()=>{
  // Computador leve (21/12/2026). Uma animação CSS infinita (a Mandy respirando, os anéis do palco, os pulsos, o fluxo das
  // ligações) obriga o navegador a montar um quadro novo a cada atualização da tela (60 a 144 vezes por segundo), e cada
  // quadro recompõe a tela. Aqui elas param de andar sozinhas e são avançadas a ~15 quadros por segundo, nos mesmos quadros
  // em que as TVs laterais e o balanço das bolhas já desenham (nxFr), então a página parada monta ~15 quadros por segundo.
  // Respeita o animation-play-state do CSS (as que só giram com o mouse em cima continuam assim). A NEXORA FM fica de fora
  // (a dança já desenha a 30 qps e os fundos dela seguem o ritmo da música).
  // Descanso: sem mouse, teclado, toque ou rolagem por 20 s, ou com a janela fora de foco, as TVs, o balanço das bolhas e
  // essas animações descem para ~5 quadros por segundo (nxAmb), e voltam no primeiro movimento. Nunca com a Mandy falando
  // nem com o terminal, a rádio, o mandy files, o roadmap, o mapa do dev ou outra janela aberta.
  // BETA 1.1: com a página em uso mas parada, os laços dela também só pedem quadro a cada 66 ms (antes, um quadro vazio a
  // cada atualização da tela), e embaixo da intro ou de uma janela, a cada ~200 ms. Mouse, toque, rolagem ou bolha andando
  // (self.nxSt = 0, escrito pelo laço das bolhas) devolvem o ritmo cheio na hora.
  self.nxAmb = ms => ms; self.nxCov = () => 0; self.nxPx = () => .07; self.nxWin = () => 0;
  if (!self.document || !document.getAnimations || !document.timeline) return;
  const RM = matchMedia("(prefers-reduced-motion: reduce)");
  const MS = 66, SCAN = 400, IDLE = 15000, IDLE_LITE = 8000, HOT = 900;
  const M = new Set();
  let scanAt = -1e9, ticks = 0, frames = 0, rest = 0, lastIn = performance.now(), lastSc = -1e9;
  // resting: the site's three ambient loops (side TVs, bubbles, parallax) and this one stop asking for a frame at every
  // screen refresh; their requests are gathered and run together once per resting window (~200 ms)
  const R0 = requestAnimationFrame.bind(self), C0 = cancelAnimationFrame.bind(self), K = new WeakMap(), Q = new Map();
  let qid = 1e9, qt = 0, qAt = 0;
  // 0 = not one of the page's loops, 1 = one of them, 2 = this file's loop (it also moves the animations of an open window)
  const amb = cb => { let v = K.get(cb); if (v === undefined) { v = cb.__nxb || ((/nxFr\(["']mtc["']/.test(Function.prototype.toString.call(cb)) ? 3 : 0) || /nxFr\(["']tv["']|nxPhy\(|ft-gt/.test(Function.prototype.toString.call(cb)) ? 1 : 0); K.set(cb, v); } return v; };
  // how long (ms window) this loop may wait for its next frame; 0 = next screen refresh. perf.py's phone cap asks it too
  self.nxWin = cb => {
    if (typeof cb !== "function") return 0;
    const k = amb(cb);
    if (!k) return 0;
    if (k === 3) return MS / 2;  // the terminal's background never draws more than 30 times per second
    if (rest) return MS * 3;
    if (cov) return k > 1 ? MS : MS * 3;
    if (!self.nxSt) return 0;
    const n = performance.now();
    if (n - lastIn > HOT) return MS;
    // LITE: mouse moving over a page where nothing else moves: 30 per second is enough (scrolling keeps the full rate)
    return n - lastSc > 250 && document.documentElement.classList.contains("lite") ? MS / 2 : 0;
  };
  function flush() {
    if (qt) clearTimeout(qt);
    qt = 0;
    if (!Q.size) return;
    const now = performance.now() + 4, L = [];
    let next = Infinity;
    for (const [id, x] of Q) { if (x.at <= now) { L.push(x.f); Q.delete(id); } else next = Math.min(next, x.at); }
    if (next < Infinity) arm(next);
    if (L.length) R0(t => { for (const f of L) { try { f(t); } catch (e) { setTimeout(() => { throw e; }); } } });
  }
  function arm(at) { if (qt) { if (qAt <= at) return; clearTimeout(qt); } qAt = at; qt = setTimeout(flush, Math.max(0, at - performance.now())); }
  self.requestAnimationFrame = function (cb) {
    const w = self.nxWin(cb);
    if (!w) return R0(cb);
    const id = ++qid, n = performance.now(), at = n + w - n % w + 1;
    Q.set(id, { f: cb, at }); arm(at);
    return id;
  };
  self.cancelAnimationFrame = function (id) { Q.has(id) ? Q.delete(id) : C0(id); };
  // everything that was waiting runs at the next refresh
  const now1 = () => { for (const x of Q.values()) x.at = 0; flush(); self.nxCapNow && nxCapNow(); };
  const wake = () => { const n = performance.now(), cold = rest || n - lastIn > HOT; lastIn = n; rest = 0; if (cold) now1(); };
  for (const ev of ["pointermove", "pointerdown", "keydown", "wheel", "scroll", "touchstart"]) addEventListener(ev, wake, { passive: true, capture: true });
  for (const ev of ["wheel", "scroll"]) addEventListener(ev, () => { lastSc = performance.now(); }, { passive: true, capture: true });
  addEventListener("focus", wake);
  function resting() {
    const c = document.documentElement.classList;
    if (c.contains("mt-on") || c.contains("fm-on") || c.contains("nxmf-on") || c.contains("nxmi-out") || c.contains("nxdv-lock") || c.contains("nx-wm")) return 0;
    if ((self.nxOvl && nxOvl()) || (self.NXRT && NXRT.mode) || document.querySelector(".talk")) return 0;
    return performance.now() - lastIn > (c.contains("lite") ? IDLE_LITE : IDLE) || !document.hasFocus() ? 1 : 0;
  }
  // covered: a window over the whole page (terminal, dev map, scan queue, premium, FOMO card, wallet) blurs the page behind
  // it; anything that moves behind makes the browser blur the whole screen again. The page's ambient work stops while it is
  // covered (side TVs, bubbles' sway, parallax and the page's own animations); the window's animations go on.
  let cov = 0;
  const BASE = "#app,#scene,#hud,#mandy,#plinth,#crt,#topr,#vig,#grade,#grain,footer";
  function covered() {
    const c = document.documentElement.classList;
    if (c.contains("intro-on") || c.contains("mt-on") || c.contains("nxdv-lock") || c.contains("nxmi-out") || c.contains("nx-wm")) return 1;
    if ((self.NXSC && NXSC.open) || (self.NXPR && NXPR.open)) return 1;
    const f = document.getElementById("nxfo");
    return f && f.classList.contains("on") ? 1 : 0;
  }
  self.nxCov = () => cov;
  // parallax: one easing step per ~33 ms window (the site eased 7% per screen refresh); the step grows with the time since
  // the last one, so the background reaches the mouse in the same time as before. force = the page scrolled (full rate).
  let pxLast = 0;
  self.nxPx = force => {
    const now = performance.now();
    // 22/12: scrolling also stops at ~60 per second (it followed every refresh of a 120/144 Hz screen); in LITE the
    // background stays still
    if (document.documentElement.classList.contains("lite") || !(force ? fr("pxs", 16) : fr("px", 33))) return 0;
    let dt = now - pxLast; pxLast = now;
    if (!(dt > 0) || dt > 120) dt = 16.667;
    return 1 - Math.pow(.93, dt / 16.667);
  };
  self.nxAmb = ms => cov ? 1e12 : rest ? ms * 3 : ms;  // multiples of the same 66 ms window: everything still lands on the same frames
  const fr = (k, ms) => self.nxFr ? nxFr(k, ms) : (() => { const t = document.timeline.currentTime || performance.now(), b = Math.floor(t / ms); if (fr[k] === b) return 0; fr[k] = b; return 1; })();
  function cssOn(a) { // what the page's CSS wants for this animation: running or paused
    const ef = a.effect, el = ef && ef.target;
    if (!el || !el.isConnected) return false;
    const cs = getComputedStyle(el, ef.pseudoElement || null);
    if (cs.display === "none") return false;
    const n = cs.animationName.split(/,\s*/), s = cs.animationPlayState.split(/,\s*/), i = n.indexOf(a.animationName);
    return i >= 0 && s[i % s.length] !== "paused";
  }
  // A finished entrance that holds its last frame (fill forwards) keeps its own layer for ever, and with a filter in the
  // keyframes one more drawing pass per word: Mandy's last answer in the terminal cost ~40% of the whole screen. Once
  // finished, the same final look is written on the element and the animation goes away. Only elements that the site
  // rebuilds with innerHTML (never reused), and the light sweep of the sections, which ends out of sight.
  const DONE = { mtw: "opacity:1;filter:none;transform:none", mtin: "opacity:1;clip-path:none", mtcl: "clip-path:none", sweep: "" };
  function settle(a) {
    const s = DONE[a.animationName], el = a.effect && a.effect.target;
    if (s === undefined || !el) return;
    if (s) el.style.cssText += ";animation:none;" + s; else a.cancel();
  }
  function scan(t) {
    for (const a of document.getAnimations()) {
      if (a.playState === "finished") { settle(a); continue; }
      if (M.has(a) || a.playState !== "running" || !a.effect) continue;
      if (self.CSSAnimation && !(a instanceof CSSAnimation)) continue;  // only the page's CSS animations
      const el = a.effect.target;
      if (el && el.closest && el.closest("#nxfm")) continue;            // NEXORA FM keeps its full rate
      if (a.effect.getTiming().iterations !== Infinity) continue;       // entrances and one-shot effects keep the full rate
      const c = a.currentTime;
      if (c == null) continue;
      try { a.pause(); } catch (e) { continue; }
      a.__nb = t - c; a.__on = 1; M.add(a);
    }
    for (const a of M) {
      if (a.playState === "idle" || !a.effect || !a.effect.target || !a.effect.target.isConnected) { M.delete(a); continue; }
      const on = cssOn(a);
      if (on && !a.__on) a.__nb = t - (a.currentTime || 0);  // the CSS let it run again: go on from where it stopped
      a.__on = on;
      if (a.__base && cov) a.__nb = t - (a.currentTime || 0);  // frozen under a window: resume from the same point later
    }
  }
  function tick(t) {
    for (const a of M) {
      if (!a.__on) continue;
      if (cov) { if (a.__base === undefined) { const el = a.effect.target; a.__base = !!(el.closest && el.closest(BASE)); } if (a.__base) continue; }
      try { a.currentTime = t - a.__nb; } catch (e) { M.delete(a); }
    }
  }
  function release() { // reduced motion: give the animations back to the CSS
    for (const a of M) { try { a.play(); } catch (e) { } }
    M.clear();
  }
  RM.addEventListener && RM.addEventListener("change", () => RM.matches && release());
  const loop = function f() {
    requestAnimationFrame(f);
    frames++;
    if (document.hidden || RM.matches) return;
    cov = covered();
    if (!fr("amb", cov ? MS : nxAmb(document.documentElement.classList.contains("lite") ? MS * 2 : MS))) return;
    const t = document.timeline.currentTime || performance.now();
    if (t - scanAt > SCAN) { scanAt = t; const r = resting(); if (rest && !r) { rest = 0; now1(); } rest = r; scan(t); }
    tick(t); ticks++;
  };
  loop.__nxb = 2;
  requestAnimationFrame(loop);
  // ---- 22/12/2026 (the owner: "o site está extremamente pesado no meu notebook"): the effects level (HIGH / LITE).
  // AUTO (the default) looks at the computer and picks the level; the FX button goes AUTO -> HIGH -> LITE -> AUTO.
  //  - no graphics card (the browser draws on the processor): LITE. failIfMajorPerformanceCaveat is not enough, some
  //    browsers accept it on SwiftShader, so the name of the graphics card is read too;
  //  - weak computer (integrated graphics, few cores, little memory, too many pixels; pcScore): LITE;
  //  - otherwise HIGH, and while the page is in use 2 s windows of frames are measured: two in a row with many late
  //    frames switch to LITE, with a short note. Remembered for 7 days (nx_fxa) for that same graphics card only.
  //  - a HIGH or LITE chosen on the button is kept (nx_fx2) and wins. The old nx_fx only counts when it was LITE: the old
  //    button had no way back to automatic, so an old HIGH would keep a weak computer heavy for ever.
  const FXK = "nx_fx2", FXA = "nx_fxa", lsg = k => { try { return localStorage.getItem(k); } catch (e) { return null; } },
    lss = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) { } };
  self.nxFxSave = t => { lss(FXK, t === "lite" ? "lite" : "high"); lss(FXA, null); };
  self.nxFxNext = () => {
    const ie = self.nxIe;
    if (ie.auto) nxTier("high", true);
    else if (ie.tier === "high") nxTier("lite", true);
    else { lss(FXK, "auto"); lss(FXA, null); MON.bad = MON.wins = 0; ie.auto = true; fxAuto(); }
  };
  const isPT = () => /^pt/i.test(document.documentElement.lang || "");
  function note() {
    const b = document.getElementById("fxb");
    if (!b || document.getElementById("nxfxn")) return;
    const d = document.createElement("div");
    d.id = "nxfxn"; d.setAttribute("role", "status");
    d.textContent = isPT() ? "Efeitos leves ligados: este computador estava pesado. Para voltar, toque em EFEITOS." :
      "Light effects on: this computer was struggling. Tap EFFECTS to switch back.";
    document.body.appendChild(d);
    setTimeout(() => d.classList.add("on"), 30);
    setTimeout(() => { d.classList.remove("on"); setTimeout(() => d.remove(), 600); }, 6500);
  }
  function autoLite(why, quiet) {
    const ie = self.nxIe;
    if (!self.nxTier || !ie || !ie.auto || ie.tier === "lite") return;
    self.nxFxWhy = why; nxTier("lite"); why === "frames" && lss(FXA, Date.now() + "|" + gpu().name);
    quiet || note();
  }
  // late frames in the 3 s right after the intro (the site's w()): LITE for this visit only, the page is still loading
  self.nxFxStart = () => autoLite("start", 1);
  let GPU = null;
  function gpu() { // { name, soft }: soft = drawn by the processor
    if (GPU) return GPU;
    let name = "", soft = true;
    try {
      const g = document.createElement("canvas").getContext("webgl", { failIfMajorPerformanceCaveat: true });
      if (g) {
        const d = g.getExtension("WEBGL_debug_renderer_info");
        name = String(g.getParameter(d ? d.UNMASKED_RENDERER_WEBGL : g.RENDERER) || "");
        soft = /swiftshader|llvmpipe|softpipe|basic render|software/i.test(name);
        const x = g.getExtension("WEBGL_lose_context"); x && x.loseContext();
      }
    } catch (e) { }
    return GPU = { name, soft };
  }
  function pcScore() { // 2 or more = weak. Computers only: phones and tablets keep the check by frames
    if (!matchMedia("(hover:hover) and (pointer:fine)").matches) return 0;
    const n = gpu().name, c = navigator.hardwareConcurrency || 8, m = navigator.deviceMemory || 8,
      px = innerWidth * innerHeight * Math.pow(devicePixelRatio || 1, 2);
    const strong = /\bRTX\b|\bGTX\b|Quadro|Radeon (RX|Pro)|Apple M\d|\bArc\b/i.test(n),
      weak = /Intel.*\b(U?HD|GMA)\b|Radeon.*(\bVega\b|\bR[2-7]\b)|Radeon\(TM\) Graphics|GeForce (GT|MX|[789]\d\dM)\b|Mali|Adreno/i.test(n);
    return (c <= 2 ? 2 : c <= 4 ? 1 : 0) + (m <= 2 ? 2 : m <= 4 ? 1 : 0) + (weak ? 1 : 0) + (px > 3.2e6 && !strong ? 1 : 0) - (strong ? 1 : 0);
  }
  // frames while the page is in use (raw rAF, not the throttled one)
  const MON = { on: 0, n: 0, slow: 0, t0: 0, last: 0, bad: 0, wins: 0, next: 0 };
  function monFrame(t) {
    if (!MON.on) return;
    if (MON.last) { const d = t - MON.last; if (d < 400) { MON.n++; d > 26 && MON.slow++; } }
    MON.last = t;
    if (t - MON.t0 < 2000) { R0(monFrame); return; }
    MON.on = 0; MON.wins++;
    if (MON.n >= 25 && MON.slow / MON.n > .35) { if (++MON.bad >= 2) autoLite("frames"); } else if (MON.n >= 25) MON.bad = 0;
  }
  function monStart() {
    const ie = self.nxIe, n = performance.now();
    if (MON.on || !ie || !ie.auto || ie.tier === "lite" || n < MON.next || MON.wins >= 40 || document.hidden || RM.matches) return;
    const c = document.documentElement.classList;
    if (c.contains("intro-on") || cov) return;
    MON.on = 1; MON.n = MON.slow = 0; MON.last = 0; MON.t0 = n; MON.next = n + 2600;
    R0(monFrame);
  }
  for (const ev of ["pointermove", "wheel", "scroll"]) addEventListener(ev, monStart, { passive: true, capture: true });
  function fxStart() {
    if (!self.nxTier || !self.nxIe) return;
    let man = lsg(FXK);
    if (!man && lsg("nx_fx") === "lite") man = "lite";
    if (man === "lite" || man === "high") { nxTier(man, true); return; }
    fxAuto();
  }
  function fxAuto() {
    self.nxFxWhy = "";
    nxTier("high");
    if (gpu().soft) { autoLite("gpu", 1); return; }
    if (pcScore() >= 2) { autoLite("pc", 1); return; }
    const a = (lsg(FXA) || "").split("|");
    if (a.length > 1 && Date.now() - a[0] < 7 * 864e5 && a.slice(1).join("|") === gpu().name) { autoLite("saved", 1); return; }
    lss(FXA, null);
  }
  document.readyState === "loading" ? addEventListener("DOMContentLoaded", fxStart, { once: true }) : setTimeout(fxStart);
  self.nxPcDbg = () => ({ fx: self.nxIe && nxIe.tier, fxAuto: self.nxIe && nxIe.auto, fxWhy: self.nxFxWhy || "", gpu: gpu(), score: pcScore(), mon: { wins: MON.wins, bad: MON.bad }, rest, cov, focus: document.hasFocus(), managed: M.size, running: [...M].filter(a => a.__on).map(a => a.animationName), ticks, frames });
})();
