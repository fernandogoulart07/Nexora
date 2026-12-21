/*nx-pc*/(()=>{
  // Computador leve (21/12/2026). Uma animação CSS infinita (a Mandy respirando, os anéis do palco, os pulsos, o fluxo das
  // ligações) obriga o navegador a montar um quadro novo a cada atualização da tela (60 a 144 vezes por segundo), e cada
  // quadro recompõe a tela. Aqui elas param de andar sozinhas e são avançadas a ~15 quadros por segundo, nos mesmos quadros
  // em que as TVs laterais e o balanço das bolhas já desenham (nxFr), então a página parada monta ~15 quadros por segundo.
  // Respeita o animation-play-state do CSS (as que só giram com o mouse em cima continuam assim). A NEXORA FM fica de fora
  // (a dança já desenha a 30 qps e os fundos dela seguem o ritmo da música).
  // Descanso: sem mouse, teclado, toque ou rolagem por 20 s, ou com a janela fora de foco, as TVs, o balanço das bolhas e
  // essas animações descem para ~5 quadros por segundo (nxAmb), e voltam no primeiro movimento. Nunca com a Mandy falando
  // nem com o terminal, a rádio, as cabalas, o roadmap, o mapa do dev ou outra janela aberta.
  self.nxAmb = ms => ms; self.nxCov = () => 0; self.nxPx = () => .07;
  if (!self.document || !document.getAnimations || !document.timeline) return;
  const RM = matchMedia("(prefers-reduced-motion: reduce)");
  const MS = 66, SCAN = 400, IDLE = 20000;
  const M = new Set();
  let scanAt = -1e9, ticks = 0, frames = 0, rest = 0, lastIn = performance.now();
  // resting: the site's three ambient loops (side TVs, bubbles, parallax) and this one stop asking for a frame at every
  // screen refresh; their requests are gathered and run together once per resting window (~200 ms)
  const R0 = requestAnimationFrame.bind(self), C0 = cancelAnimationFrame.bind(self), K = new WeakMap(), Q = new Map();
  let qid = 1e9, qt = 0;
  const amb = cb => { let v = K.get(cb); if (v === undefined) { v = !!cb.__nxb || /nxFr\("tv"|nxPhy\(|ft-gt/.test(Function.prototype.toString.call(cb)); K.set(cb, v); } return v; };
  function flush() {
    if (qt) clearTimeout(qt);
    qt = 0;
    if (!Q.size) return;
    const L = [...Q.values()]; Q.clear();
    R0(t => { for (const f of L) { try { f(t); } catch (e) { setTimeout(() => { throw e; }); } } });
  }
  self.requestAnimationFrame = function (cb) {
    if (!rest || typeof cb !== "function" || !amb(cb)) return R0(cb);
    const id = ++qid; Q.set(id, cb);
    if (!qt) { const w = MS * 3; qt = setTimeout(flush, w - performance.now() % w + 1); }
    return id;
  };
  self.cancelAnimationFrame = function (id) { Q.has(id) ? Q.delete(id) : C0(id); };
  const wake = () => { lastIn = performance.now(); if (rest) { rest = 0; flush(); } };
  for (const ev of ["pointermove", "pointerdown", "keydown", "wheel", "scroll", "touchstart"]) addEventListener(ev, wake, { passive: true, capture: true });
  addEventListener("focus", wake);
  function resting() {
    const c = document.documentElement.classList;
    if (c.contains("mt-on") || c.contains("fm-on") || c.contains("cab-on") || c.contains("nxdv-lock") || c.contains("nx-wm")) return 0;
    if ((self.nxOvl && nxOvl()) || (self.NXRT && NXRT.mode) || document.querySelector(".talk")) return 0;
    return performance.now() - lastIn > IDLE || !document.hasFocus() ? 1 : 0;
  }
  // covered: a window over the whole page (terminal, dev map, scan queue, premium, FOMO card, wallet) blurs the page behind
  // it; anything that moves behind makes the browser blur the whole screen again. The page's ambient work stops while it is
  // covered (side TVs, bubbles' sway, parallax and the page's own animations); the window's animations go on.
  let cov = 0;
  const BASE = "#app,#scene,#hud,#mandy,#plinth,#crt,#topr,#vig,#grade,#grain,footer";
  function covered() {
    const c = document.documentElement.classList;
    if (c.contains("mt-on") || c.contains("nxdv-lock") || c.contains("nx-wm")) return 1;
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
    if (!force && !fr("px", 33)) return 0;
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
  function scan(t) {
    for (const a of document.getAnimations()) {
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
    if (!fr("amb", cov ? MS : nxAmb(MS))) return;
    const t = document.timeline.currentTime || performance.now();
    if (t - scanAt > SCAN) { scanAt = t; const r = resting(); if (rest && !r) { rest = 0; flush(); } rest = r; scan(t); }
    tick(t); ticks++;
  };
  loop.__nxb = 1;
  requestAnimationFrame(loop);
  self.nxPcDbg = () => ({ rest, cov, focus: document.hasFocus(), managed: M.size, running: [...M].filter(a => a.__on).map(a => a.animationName), ticks, frames });
})();
