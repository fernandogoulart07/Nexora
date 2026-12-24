// Relógio virtual para gravar o site de verdade quadro a quadro (injetado antes de qualquer script da página).
// performance.now, Date, setTimeout/setInterval, requestAnimationFrame e as animações CSS (document.getAnimations)
// só andam quando o gravador chama __vc.advance(ms). Math.random tem semente fixa (prévia = gravação final).
(() => {
  let vt = 0; const base = window.__BASE || 1765400000000; let warp = 0; let seq = 0;
  let s = 99901 >>> 0; Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const P = performance; P.now = () => vt;
  const RD = Date;
  class VD extends RD { constructor(...a) { if (a.length) super(...a); else super(base + vt + warp); } static now() { return base + vt + warp; } }
  VD.parse = RD.parse; VD.UTC = RD.UTC; window.Date = VD;
  const timers = new Map(); let tid = 1;
  const add = (fn, d, a, iv) => { const id = tid++; timers.set(id, {t: vt + warp + Math.max(0, +d || 0), fn, a, iv, q: ++seq}); return id; };
  window.setTimeout = (fn, d, ...a) => add(fn, d, a, 0);
  window.setInterval = (fn, d, ...a) => add(fn, d, a, Math.max(4, +d || 0));
  window.clearTimeout = window.clearInterval = id => { timers.delete(id); };
  window.requestIdleCallback = fn => add(() => fn({didTimeout: false, timeRemaining: () => 8}), 1, [], 0);
  window.cancelIdleCallback = id => timers.delete(id);
  const rafs = new Map(); let rid = 1;
  window.requestAnimationFrame = fn => { const id = rid++; rafs.set(id, fn); return id; };
  window.cancelAnimationFrame = id => { rafs.delete(id); };
  // áudio do site congelado (o som do vídeo é montado depois): o contexto existe, mas não anda
  const AC = window.AudioContext || window.webkitAudioContext;
  if (AC) { AC.prototype.resume = function () { return Promise.resolve(); };
    const W = class extends AC { constructor(o) { super(o); try { super.suspend(); } catch (e) {} } }; window.AudioContext = window.webkitAudioContext = W; }
  try { HTMLMediaElement.prototype.play = function () { return Promise.resolve(); }; } catch (e) {}
  try { speechSynthesis.speak = () => {}; } catch (e) {}
  const seen = new WeakMap();
  function syncAnims() {
    for (const a of document.getAnimations()) {
      let m = seen.get(a);
      if (!m) { m = {t0: vt, c0: a.currentTime || 0}; seen.set(a, m); try { a.pause(); } catch (e) {} }
      const ct = m.c0 + (vt - m.t0) * (a.playbackRate || 1);
      try {
        const tm = a.effect && a.effect.getComputedTiming ? a.effect.getComputedTiming() : null;
        if (tm && isFinite(tm.endTime) && ct >= tm.endTime) a.finish(); else a.currentTime = ct;
      } catch (e) {}
    }
  }
  function runTimers(end) {
    for (let guard = 0; guard < 5000; guard++) {
      let best = null, bid = 0;
      for (const [id, x] of timers) if (x.t <= end + warp && (!best || x.t < best.t || (x.t === best.t && x.q < best.q))) { best = x; bid = id; }
      if (!best) break;
      vt = Math.max(vt, best.t - warp);
      if (best.iv) { best.t += best.iv; best.q = ++seq; } else timers.delete(bid);
      try { typeof best.fn === 'function' ? best.fn(...best.a) : 0; } catch (e) { console.error('timer', e && e.message); }
    }
  }
  window.__vc = {
    get now() { return vt; }, warp(ms) { warp += ms; },
    // avança `ms`: timers em ordem (em passos de 4 ms, para as animações CSS criadas no meio do quadro começarem na hora certa),
    // depois um quadro de requestAnimationFrame e a sincronização das animações CSS
    advance(ms) {
      const end = vt + ms;
      while (vt < end - 1e-6) { const nx = Math.min(end, vt + 8); runTimers(nx); vt = nx; syncAnims(); }
      const cbs = [...rafs.values()]; rafs.clear();
      for (const f of cbs) { try { f(vt); } catch (e) { console.error('raf', e && e.message); } }
      syncAnims();
    },
    // every interval of that period, now (the page asks again without waiting for its turn)
    fire(iv) { for (const x of [...timers.values()]) if (x.iv === iv) x.fn(...x.a); },
    pending() { return timers.size; }
  };
})();
