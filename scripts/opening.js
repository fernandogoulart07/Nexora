// ---- The opening of the site (26/12/2026, the owner, of the four trials in out/nexora-intro: "Quero a intro dois, tire o Beta e deixe só o nome Nexora e o start pequeno… faça mais 3 versões com essa
// ideia para gerar aleatoriedades… aprimore o vídeo"). The first screen is the name and a small START. The touch cuts the power of the name and one of four films begins, with its own sound (the browser
// only gives it after a touch). The last picture of every film has the name lit; here each letter is laid over its own neon and flies to the name of the page, while the film goes and the page comes.
//   Which film: the head of the page draws it (nxOpH, opening.py): never the last one seen, and the four pass before one comes back. Only that one is downloaded.
//   To leave: SKIP, a touch anywhere or Esc. No film in 3 s, an error, less motion, data saver or a direct link: the entrance the site had before (Y, in the page's own script).
//   Safari: the film is always on the page, black, behind the name, and never shown from display:none; play() is asked for inside the touch; its sound is its own track, so it cannot drift.
const nxOp = self.nxOpS = { on: 0, t0: 0, v: null, tm: [], dbg: [] };
function nxOpLog(x) { nxOp.dbg.push(Math.round(performance.now()) + " " + x); }
function nxOpFit() {      // the film covers the window; if that would cut a letter or her head, it is made smaller and its border fades into the dark
  const o = nxOp, H = self.nxOpH; if (!o.box || !o.s) return;
  const W = innerWidth, h = innerHeight, [fw, fh] = o.sz, S = H.d.o[o.n].L[o.u].s, k = Math.min(Math.max(W / fw, h / fh), W / (S[2] * fw), h / (S[3] * fh)), w1 = fw * k, h1 = fh * k;
  const at = (z, c, f) => z >= f - 1 ? Math.min(0, Math.max(f - z, f / 2 - c * z)) : (f - z) / 2;
  o.k = k; o.x = at(w1, S[0] + S[2] / 2, W); o.y = at(h1, S[1] + S[3] / 2, h);
  const s = o.s.style; s.width = w1 + "px"; s.height = h1 + "px"; s.left = o.x + "px"; s.top = o.y + "px";
  const gx = (W - w1) / 2, gy = (h - h1) / 2; o.s.classList.toggle("ex", gx > .5); o.s.classList.toggle("ey", gx <= .5 && gy > .5); o.s.style.setProperty("--nxop", Math.min(Math.max(gx, gy) * 3, .12 * (gx > .5 ? w1 : h1)) + "px");
}
function nxOpPut(v, n) {      // the film takes its place on the first screen, behind the name
  const o = nxOp, H = self.nxOpH, I = X("#intro"); if (!I || !v) return;
  o.box && o.box.remove(); o.n = n; o.v = v; o.u = v.nxu; o.sz = o.u === "t" ? [900, 1800] : [1920, 1080];
  o.box = document.createElement("div"); o.box.id = "nxopv"; o.box.setAttribute("aria-hidden", "true"); o.s = document.createElement("div"); o.s.appendChild(v); o.box.appendChild(o.s); I.insertBefore(o.box, I.firstChild); nxOpFit();
}
function nxOpClear() {
  const o = nxOp; o.tm.forEach(clearTimeout); o.tm = []; o.on = 0;
  if (o.v) { try { o.v.pause(); o.v.removeAttribute("src"); o.v.load(); } catch (e) {} } o.box && o.box.remove(); o.box = o.s = o.v = null;
  X("#ilogo").classList.remove("nxop-die", "nxop-w"); X("#intro").classList.remove("nxop-hold", "nxop-out", "nxop-cut", "nxop-run"); document.documentElement.classList.remove("nxop-fly");
}
// called by the site when the first screen is touched (Y). 1: it is ours, 0: the entrance of before
function nxOpGo(ev) {
  const o = nxOp, H = self.nxOpH, now = performance.now();
  if (o.on) { o.on === 2 && now - o.t0 > 700 && nxOpSkip(); return 1; }
  if (!H || o.off) { o.off = 0; return 0; }
  const first = !o.again; o.again = 1;
  if (!o.v && !first) { const n = H.pick(); n && H.can() && nxOpPut(H.film(n), n); }                                       // the INTRO button of the page: another film
  if (!o.v || o.v.error) { nxOpClear(); return 0; }
  o.on = 1; o.t0 = now; const v = o.v, L = X("#ilogo"), late = (ms, f) => o.tm.push(setTimeout(f, ms));
  n(); we.ctx && /^(suspended|interrupted)$/.test(we.ctx.state) && we.ctx.resume();
  X("#cti").style.display = "none"; L.classList.add("on", "nxop-w"); X("#intro").classList.add("nxop-run");
  const ua = navigator.userActivation, hand = ua ? ua.hasBeenActive : !!(ev && ev.isTrusted), quiet = !we.on || !hand;
  try { if (navigator.audioSession && !quiet) navigator.audioSession.type = "playback"; } catch (e) {}
  v.defaultMuted = false; v.removeAttribute("muted"); v.muted = quiet; try { v.volume = 1; } catch (e) {}
  const back = why => { if (o.on !== 1) return; nxOpLog("no film: " + why); nxOpClear(); o.off = 1; Y(); };
  const run = () => {      // the first picture is on: the name loses its power
    if (o.on !== 1) return; o.on = 2; o.t0 = performance.now(); H.took(o.n); nxOpLog("run " + o.n + (v.muted ? " quiet" : "")); L.classList.remove("nxop-w"); L.classList.add("nxop-die"); X("#skip").classList.add("show");
    let last = -1, still = 0; const D = H.d.o[o.n].L[o.u], end = D.dur;
    o.near = o.pre = 0; o.iv = setInterval(() => {
      if (o.on !== 2) return clearInterval(o.iv);
      const t = v.currentTime; if (v.ended || t >= end - .06) { clearInterval(o.iv); return nxOpLand(); }
      if (!o.near && t > end - 1) { o.near = 1; nxOpInk(); } else if (!o.pre && t > end - .5) nxOpPre();
      if (document.hidden) return; if (t === last) { if (++still > 60) { clearInterval(o.iv); nxOpLog("stalled at " + t); nxOpSkip(); } else if (still === 12 && v.paused) v.play().catch(() => {}); } else still = 0; last = t;
    }, 40);
  };
  v.addEventListener("playing", run, { once: true }); v.addEventListener("ended", () => o.on === 2 && nxOpLand(), { once: true }); v.addEventListener("error", () => back("error"), { once: true });
  let p; try { p = v.play(); } catch (e) { back("play"); return 1; }
  p && p.catch(() => { if (o.on !== 1) return; nxOpLog("asked again, quiet"); v.muted = true; const q = v.play(); q && q.catch(() => back("refused")); });
  late(3000, () => back("late")); return 1;
}
// the six letters over their neon, and where each one goes
function nxOpInk() {
  const o = nxOp, D = self.nxOpH.d.o[o.n].L[o.u], w1 = o.sz[0] * o.k, h1 = o.sz[1] * o.k, h = X(".logo h1"); if (!h || o.ink) return;
  const cs = getComputedStyle(h), fs = parseFloat(cs.fontSize), tx = [...h.childNodes].find(x => x.nodeType === 3 && x.data.trim().length === 6), em = D.em * h1; if (!tx) return;
  const off = tx.data.search(/\S/), mk = document.createElement("i"); mk.style.cssText = "display:inline-block;width:0;height:0"; const r0 = document.createRange(), B = document.createElement("div"); B.id = "nxopl"; B.setAttribute("aria-hidden", "true"); B.setAttribute("data-noi18n", "");
  const to = [...tx.data.trim()].map((c, i) => { r0.setStart(tx, off + i); r0.setEnd(tx, off + i + 1); return r0.getBoundingClientRect(); });
  h.appendChild(mk); const by = mk.getBoundingClientRect().bottom; mk.remove();
  o.fly = [...tx.data.trim()].map((c, i) => {
    const s = document.createElement("span"); s.style.cssText = `left:${o.x + D.x[i] * w1}px;top:${o.y + D.y * h1 - .9 * em}px;font-size:${em}px`; s.innerHTML = `<b>${c}</b><i>${c}</i>`; B.appendChild(s);
    return { s, dx: to[i].left - (o.x + D.x[i] * w1), dy: by - (o.y + D.y * h1), k: fs / em, ok: to[i].width > 0 && by > 0 && by < innerHeight };
  });
  document.body.appendChild(o.ink = B);
}
// the page is laid out and painted under the last picture of the film, while it is still going: on a slow telephone that takes a moment, and it must not be seen
function nxOpPre() { const o = nxOp; if (o.pre) return; o.pre = 1; X("#intro").classList.add("nxop-hold"); nxOpBar(1); setTimeout(nxOpBar, 1500); K(); }
function nxOpBar(on) { document.documentElement.classList.toggle("nxop-pre", !!on); }      // the scroll bar of the page stays away until the film leaves
function nxOpLand() {      // the film is over: the name goes to its place and the page is there
  const o = nxOp; if (o.on !== 2) return; o.on = 3; clearInterval(o.iv); nxOpLog("land"); nxOpInk(); const I = X("#intro"), B = o.ink, E = document.documentElement;
  if (!B || !o.fly.every(f => f.ok)) { B && B.remove(); o.ink = null; nxOpPre(); requestAnimationFrame(() => requestAnimationFrame(() => { nxOpBar(); I.classList.replace("nxop-hold", "nxop-out"); setTimeout(nxOpClear, 1100); })); return; }
  B.classList.add("on"); E.classList.add("nxop-fly"); nxOpPre();
  requestAnimationFrame(() => requestAnimationFrame(() => {
    nxOpBar(); I.classList.replace("nxop-hold", "nxop-out"); let left = o.fly.length; const done = () => { if (--left > 0) return; E.classList.remove("nxop-fly"); setTimeout(() => { B.remove(); o.ink = null; }, 60); };
    o.fly.forEach((f, i) => {
      const d = 60 + i * 42, T = 860, ez = "cubic-bezier(.62,.02,.16,1)", go = (e, a, op) => e.animate(a, Object.assign({ duration: T, delay: d, easing: ez, fill: "both" }, op));
      const A = go(f.s, [{ transform: "translate(0,0) scale(1)" }, { transform: `translate(${f.dx}px,${f.dy}px) scale(${f.k})` }]); go(f.s.firstChild, [{ opacity: 1 }, { opacity: 0 }], { easing: "ease-in", duration: T * .8 }); go(f.s.lastChild, [{ opacity: 0 }, { opacity: 1 }], { easing: "ease-in", duration: T * .8 });
      A.finished.then(done, done);
    });
    try { i("wallet"); } catch (e) {} setTimeout(done, 1500); setTimeout(nxOpClear, 1600);
  }));
}
function nxOpSkip() {
  const o = nxOp; if (o.on !== 2) return; o.on = 3; clearInterval(o.iv); nxOpLog("skip"); o.ink && o.ink.remove(); o.ink = null; nxOpPre(); requestAnimationFrame(() => { nxOpBar(); X("#intro").classList.replace("nxop-hold", "nxop-cut"); });
  const v = o.v; let q = 5; const f = () => { if (!v) return; try { v.volume = Math.max(0, --q / 5); } catch (e) {} if (q > 0) setTimeout(f, 40); else v.muted = true; }; f(); setTimeout(nxOpClear, 800);
}
(function nxOpInit() {
  const H = self.nxOpH; if (!H) return; nxOpBar();
  H.go = () => { nxOp.v || nxOp.on || !H.n || nxOpPut(H.film(H.n), H.n); };      // the film is asked for when the page's own script is here
  X("#skip").addEventListener("click", e => { if (nxOp.on === 2) { e.stopImmediatePropagation(); nxOpSkip(); } }, true);      // before the page's own, which knows nothing of the film
  H.go(); addEventListener("resize", nxOpFit);
  document.addEventListener("visibilitychange", () => { const o = nxOp; if (o.on !== 2) return; if (document.hidden) o.v.pause(); else o.v.play().catch(() => nxOpSkip()); });
  addEventListener("keydown", e => {
    if (e.ctrlKey || e.metaKey || e.altKey || !document.documentElement.classList.contains("intro-on") || document.documentElement.matches(".nxmf-go,.fm-on")) return;
    if (e.key === "Escape" && nxOp.on === 2) { e.preventDefault(); e.stopPropagation(); nxOpSkip(); }
    else if ((e.key === "Enter" || e.key === " ") && !nxOp.on && getComputedStyle(X("#cti")).display !== "none" && document.activeElement !== X("#cti")) { e.preventDefault(); X("#cti").click(); }
  }, true);
})();
function nxOpDbg() { const o = nxOp, v = o.v; return { on: o.on, n: o.n, u: o.u, t: v && v.currentTime, src: v && v.currentSrc, muted: v && v.muted, vol: v && v.volume, rs: v && v.readyState, x: o.x, y: o.y, k: o.k, ink: !!o.ink, log: o.dbg }; }
