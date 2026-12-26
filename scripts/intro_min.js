// ---- The entrance of the site (scripts/intro_min.py, 26/12/2026): one line of light under the name, then the name goes to its place at the top of the page, over the black, and the page comes.
const nxIm = { n: 0, tm: [], go: null };      // go: while the line is being drawn, what a key would do at once
function nxImEnd() { nxIm.go = null; nxIm.tm.forEach(clearTimeout); nxIm.tm = []; nxIm.B && nxIm.B.remove(); nxIm.B = nxIm.F = null; document.documentElement.classList.remove("nxim-fly"); }
// where each letter is, and where it goes
function nxImInk() {
  const h = X(".logo h1"), L = [...document.querySelectorAll("#ilogo .ch")]; if (!h || L.length !== 6) return 0;
  const tx = [...h.childNodes].find(x => x.nodeType === 3 && x.data.trim().length === 6); if (!tx) return 0;
  const em = parseFloat(getComputedStyle(L[0]).fontSize), fs = parseFloat(getComputedStyle(h).fontSize), off = tx.data.search(/\S/), R = document.createRange(), B = document.createElement("div"); B.id = "nximl"; B.setAttribute("aria-hidden", "true"); B.setAttribute("data-noi18n", "");
  const base = el => { const m = document.createElement("i"); m.style.cssText = "display:inline-block;width:0;height:0"; el.appendChild(m); const y = m.getBoundingClientRect().bottom; m.remove(); return y; }, y0 = base(L[0].parentNode), y1 = base(h);
  const F = [...tx.data.trim()].map((c, i) => {
    const a = L[i].getBoundingClientRect(); R.setStart(tx, off + i); R.setEnd(tx, off + i + 1); const b = R.getBoundingClientRect(), s = document.createElement("span");
    s.style.cssText = `left:${a.left}px;top:${y0 - .9 * em}px;font-size:${em}px`; s.innerHTML = `${c}<i>${c}</i>`; B.appendChild(s); return { s, dx: b.left - a.left, dy: y1 - y0, k: fs / em, ok: b.width > 0 && y1 > 0 && y1 < innerHeight };
  });
  const a0 = L[0].getBoundingClientRect().left, a1 = L[5].getBoundingClientRect().left + .391 * em, p = X(".logo p"), q = p && p.getBoundingClientRect(), r = document.createElement("hr"), w = a1 - a0, y = Math.round(y0 + .20 * em);      // the line: as wide as the name; its place in the page is the short one under the name there
  r.style.cssText = `left:${a0}px;top:${y}px;width:${w}px;transform:scaleX(0)`; r.innerHTML = "<b></b><b></b>"; B.appendChild(r); return { B, F, r, w, dx: q ? q.left - a0 : 0, dy: q ? q.bottom - 1 - y : 0, lp: !!q && q.height > 0 };
}
function nxImGo() {
  const o = nxIm, I = X("#intro"), again = o.n++; nxImEnd(); bt = !0; n(); we.ctx && /^(suspended|interrupted)$/.test(we.ctx.state) && we.ctx.resume(); I.classList.remove("nxim", "nxim-fly", "nxim-hold"); void I.offsetWidth;
  const late = (ms, f) => { const t = setTimeout(f, ms); o.tm.push(t); kt.push(t); }, ez = "cubic-bezier(.62,.02,.16,1)"; X("#ilogo").classList.add("on"); I.classList.add("nxim");
  if (j) { K(); return 1; }
  const line = () => {
    i("swell"); const D = o.F = nxImInk(); if (!D) return K(); o.B = D.B; document.body.appendChild(D.B); I.classList.add("nxim-fly");
    D.r.style.transformOrigin = "50% 0"; D.r.animate([{ transform: "scaleX(0)" }, { transform: "scaleX(1)" }], { duration: 620, easing: "cubic-bezier(.16,1,.3,1)", fill: "both" }); o.go = go; late(640, go);
  };
  const go = () => {      // the page is laid out and painted under the black first: on a slow telephone that takes a moment, and it must not be seen
    if (!o.go) return; o.go = null; const D = o.F, E = document.documentElement, fly = D.F.every(f => f.ok); I.classList.add("nxim-hold"); E.classList.toggle("nxim-fly", fly); K();
    requestAnimationFrame(() => requestAnimationFrame(() => {
      I.classList.remove("nxim-hold"); if (!fly) { D.B.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 400, fill: "both" }); return void setTimeout(nxImEnd, 460); }
      let left = 7; const done = () => { if (--left) return; E.classList.remove("nxim-fly"); setTimeout(nxImEnd, 60); }, an = (e, a, d, T, x) => e.animate(a, { duration: T, delay: d, easing: x || ez, fill: "both" });
      D.F.forEach((f, i) => { an(f.s, [{ transform: "none" }, { transform: `translate(${f.dx}px,${f.dy}px) scale(${f.k})` }], 0, 900).finished.then(done, done); an(f.s.lastChild, [{ opacity: 0 }, { opacity: 1 }], 480, 400, "linear"); });
      const [a, b] = D.r.children; D.r.style.transformOrigin = "0 0"; an(D.r, [{ transform: "none" }, D.lp ? { transform: `translate(${D.dx}px,${D.dy}px) scaleX(${56 / D.w})` } : { transform: "scaleX(0)" }], 0, 900).finished.then(done, done); an(a, [{ opacity: 1 }, { opacity: 0 }], 400, 480, "linear"); an(b, [{ opacity: 0 }, { opacity: 1 }], 400, 480, "linear");
      setTimeout(() => { E.classList.remove("nxim-fly"); nxIm.F === D && nxImEnd(); }, 2000);
    }));
  };
  if (again) { X("#ilogo").style.animation = "none"; document.querySelectorAll("#ilogo .ch").forEach(c => { c.style.animation = "none"; void c.offsetWidth; c.style.animation = ""; }); late(1250, line); }      // the INTRO button of the page: the name comes first
  else line();
  return 1;
}
addEventListener("keydown", e => { if (nxIm.go && (e.key === "Escape" || e.key === "Enter" || e.key === " ")) { e.preventDefault(); e.stopImmediatePropagation(); nxIm.go(); } }, true);
