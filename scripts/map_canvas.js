/*nx-cv*/
// THE BUBBLE MAP OF THE PAGE, PAINTED ON A CANVAS (26/12/2026).
// The owner: "eles tem que ter um esquema de só ser renderizado quando são vistos pois estão travando muito, ou então
// renderizar uma vez ao abrir o site e ficarem pré renderizados, aprimore isso e deixe tudo mais fluido e bonito, com
// regras de design".
//
// Before: the map was an SVG of ~3,100 elements. Every movement (the sway, a hover, a drag, each step of a zoom) made the
// browser work out the style, the layout and the painting of the whole drawing again. On a slow processor: 15 to 30
// frames per second and seconds of freezing.
//
// Now:
//  - what paints is this canvas. Every sphere is drawn ONCE per colour and size (nxCvSpr) and every name ONCE per text
//    (nxCvTxt), the names of the overview right after the site opens (nxCvWarm); a frame only copies those ready-made
//    pictures to their places;
//  - only what is in view is drawn (bubbles outside the frame are skipped), and nothing is drawn while the map is off the
//    screen, under a window or in a hidden tab (the site's loop already stops there);
//  - the SVG stays in the page, but it is not painted any more (its bubbles are visibility:hidden with pointer-events:all,
//    its texts and ornaments display:none): it still receives the mouse and the touch, so every click, hover, drag, zoom,
//    keyboard shortcut and the Roadmap's highlights work exactly as before. Nothing that was only for the eyes is written
//    to it any more (lines, labels, spinning rings, the sway of each bubble, the little map of the corner): a gesture only
//    gives it the new zoom, so what the mouse touches is always what is drawn.
//  - the sway lives on the canvas alone. The SVG knows each bubble at its place of rest, and the bubbles next to the mouse
//    stop swaying (nxCvPos), so what the mouse touches is exactly what is drawn.
//  - a computer without a graphics card paints a canvas with its processor: there the map paints at most 30 times per
//    second (NXCV.gap); everywhere else, at every refresh of the screen while something moves.
// The same state as before feeds it: je (bubbles), Xe (links), Qe (link labels), NXvb (zoom), ut (view), C() (highlight).
// If anything fails here the SVG paints again by itself (nxCvFail).
//
// DESIGN RULES OF THE BUBBLES (also in CLAUDE.md; the numbers live here, in NXCVR and NXCVK):
//  1. Colour says what the bubble is. Wallet: the colour of its network (the gradient of its body in the SVG <defs>: Base
//     blue, Robinhood green). Token: dark sphere with a gold ring; NXCVK has its three states (accepted green, observation
//     amber and dashed, rejected red). A colour never means anything else.
//  2. Size says how much (score of the wallet, wallets in the token). Never smaller than NXCVR.min px on screen.
//  3. Names keep the same size on screen at any zoom (the site's nxLbF: 11 px, 9.5 on a narrow frame), always with a dark
//     halo, placed where they cover no other name and no bubble, and never under a control of the map (zoom buttons,
//     little map, arrows: a name that slides under one fades out). A name with no free place waits for the mouse. The
//     first three of the ranking always show. (The bubbles float, each at its own pace: the tip of a name still touches a
//     neighbour for a moment now and then, as it always did. Keeping the names further away takes 1 in 4 off the screen.)
//  4. Light comes from the top left on every sphere. A highlight is a white rim and 8% more size, at once. When the mouse
//     RESTS on a bubble (NXCVR.hold ms) the rest of the map steps back: inside a galaxy, where the highlight shows the links
//     of one bubble, the other bubbles dim to 40% and the other links to 20%; in the overviews, where there are no links to
//     follow, only to 62%. A mouse that only passes over the map dims nothing (no flashing).
//  5. Movement eases in and out (NXCVR.ease / fade ms), nothing pops and nothing jumps: a notch of the wheel glides to the
//     new zoom (NXCVR.glide ms) and a drag keeps its speed for a moment after it is let go (NXCVR.slide). The sway never
//     moves a bubble more than 3 units. "Reduce motion" stops every loop, the glide and the slide.
//  6. Links: gold and solid = holds now (with dots running towards the token), blue and dashed = only traded. Width says
//     how much, from 1.2 to 4.6 units.
const NXCVR = {min: 2.2, ease: 90, fade: 140, hl: 1.08, dim: .4, dimE: .2, dimO: .62, hold: 90, focus: 260, calm: 70, glide: 170, slide: 280};
const NXCVK = {
  tok: {ring: "rgba(255,214,166,.85)", ringH: "#ffe2bf", rw: 1.3, spin: "rgba(143,163,255,.55)", out: "rgba(143,163,255,.16)", tx: "#eef2ff", lb: "#f6e9da", lb2: "rgba(170,186,230,.95)", pop: "#ffe8cc"},
  rej: {fill: "gRj", gf: "gRjG", ga: .55, ring: "#ff4d5e", ringH: "#ff8a95", rw: 2, spin: "rgba(255,77,94,.7)", out: "rgba(255,77,94,.25)", tx: "#ffd2d6", lb: "#ffd2d6", lb2: "#ff8a95", pop: "#ffd2d6"},
  obs: {fill: "gOb", gf: "gObG", ga: .5, ring: "#f0b450", ringH: "#ffd58a", rw: 2, dash: [5, 4], spin: "rgba(240,180,80,.6)", out: "rgba(240,180,80,.22)", tx: "#ffe6b8", lb: "#ffe6b8", lb2: "rgba(170,186,230,.95)", pop: "#ffe6b8"},
  acc: {fill: "gAc", gf: "gAcG", ga: .7, ring: "#5dffa8", ringH: "#b6ffd6", rw: 2, spin: "rgba(93,255,168,.75)", out: "rgba(93,255,168,.25)", tx: "#d6ffe7", lb: "#d6ffe7", lb2: "rgba(170,186,230,.95)", pop: "#d6ffe7"}
};
const NXCV = {on: 0, cv: null, c: null, mc: null, fig: null, g: null, W: 0, H: 0, dpr: 1, gx: 0, gy: 0, gw: 0, gh: 0, k: 1, ox: 0, oy: 0,
  dirty: 1, want: 0, last: -1, lt: -1e9, until: 0, kq: 0, tt0: null, spr: new Map(), glw: new Map(), tx: new Map(), mw: new Map(), gen: 0, gr: {}, f1: "sans-serif", f2: "monospace", f0: "sans-serif", ls: 0,
  hl: null, hlE: null, hid: null, hov: null, hlAt: 0, hlOff: -1e9, fo: 0, lbl: 0, lbQ: 1, lbP: 0, lbT: 0, lf: 11, lf2: 8.58, ga: 0, vbT: 0, vw: 0, zm: 0, gap: 0,
  pin: 0, ppx: 0, ppy: 0, cr: null, crT: 0, tip: null, off: 0, ui: [], uiT: -1e9, ro: null, bar: null, gs: 0, gH: 0, nar: null, sq: 0, zt: null, zTick: -1e9, fl: {q: [], multi: 0, run: 0, to: 0}, mm: null, mmD: 0, wq: null, wi: 0, n: 0, ms: 0, mx: 0, vis: 0, wr: 0, err: ""};

function nxCvLite() { return document.documentElement.classList.contains("lite") }
function nxCvAmb(ms) { return self.nxAmb ? nxAmb(ms) : ms }
// the map is not being looked at: off the screen, hidden tab, or under the terminal, the Roadmap or the radio
function nxCvOff() { return !Je || document.hidden || Ht.open || self.nxRtCon || typeof NXFM !== "undefined" && NXFM.on }
function nxCvCol(hex, a) {
  if (a >= 1 || hex[0] !== "#") return hex;
  const h = hex.length === 4 ? hex.replace(/#(.)(.)(.)/, "#$1$1$2$2$3$3") : hex, n = parseInt(h.slice(1), 16);
  return `rgba(${n >> 16},${n >> 8 & 255},${n & 255},${a})`;
}
// the gradients of the spheres come from the SVG's own <defs>: one source for both drawings
function nxCvGrads() {
  const G = NXCV.gr = {};
  NXCV.g.querySelectorAll("defs radialGradient").forEach(e => {
    const pc = (a, d) => { const v = e.getAttribute(a); return v == null ? d : parseFloat(v) / (/%/.test(v) ? 100 : 1) };
    G[e.id] = {fx: pc("fx", pc("cx", .5)), fy: pc("fy", pc("cy", .5)),
      st: [...e.querySelectorAll("stop")].map(s => [Math.min(1, Math.max(0, parseFloat(s.getAttribute("offset")) || 0)), nxCvCol(s.getAttribute("stop-color") || "#000", s.getAttribute("stop-opacity") == null ? 1 : +s.getAttribute("stop-opacity"))])};
  });
}
// A sphere, drawn once per colour and size (sizes go in powers of two, so a bubble is never stretched) and reused in
// every frame. rpx = radius in device pixels.
function nxCvSpr(id, rpx) {
  let b = 16; while (b < rpx && b < 512) b *= 2;
  const key = id + ":" + b; let s = NXCV.spr.get(key);
  if (!s) {
    const G = NXCV.gr[id] || NXCV.gr.gW || {fx: .32, fy: .3, st: [[0, "#eef2ff"], [.45, "#4f6dff"], [1, "#0f1868"]]}, pad = Math.ceil(.0225 * b) + 2, Z = 2 * (b + pad), cv = document.createElement("canvas");
    cv.width = cv.height = Z;
    const c = cv.getContext("2d"), m = Z / 2, g = c.createRadialGradient(m + (G.fx - .5) * 2 * b, m + (G.fy - .5) * 2 * b, 0, m, m, b);
    for (const [o, col] of G.st) g.addColorStop(o, col);
    c.fillStyle = g; c.beginPath(); c.arc(m, m, b, 0, 6.2832); c.fill();
    // the thin soft rim of every sphere is part of the picture (one line less to draw per bubble and per frame)
    c.lineWidth = Math.max(1, .045 * b); c.strokeStyle = "rgba(214,224,255,.22)"; c.beginPath(); c.arc(m, m, b, 0, 6.2832); c.stroke();
    s = {cv, f: (b + pad) / b}; NXCV.spr.set(key, s);
  }
  return s;
}
function nxCvGlow(id) {
  let s = NXCV.glw.get(id);
  if (!s) {
    const G = NXCV.gr[id] || NXCV.gr.gG || {st: [[0, "rgba(79,109,255,.42)"], [.4, "rgba(79,109,255,.14)"], [1, "rgba(79,109,255,0)"]]}, Z = 96, cv = document.createElement("canvas");
    cv.width = cv.height = Z;
    const c = cv.getContext("2d"), g = c.createRadialGradient(Z / 2, Z / 2, 0, Z / 2, Z / 2, Z / 2);
    for (const [o, col] of G.st) g.addColorStop(o, col);
    c.fillStyle = g; c.fillRect(0, 0, Z, Z);
    s = cv; NXCV.glw.set(id, s);
  }
  return s;
}
// fam: 1 = the site's display font, 2 = its mono font, 0 = the page's own font
function nxCvFont(fam, wt, px) { return `${wt} ${px}px ${fam === 1 ? NXCV.f1 : fam === 2 ? NXCV.f2 : NXCV.f0}` }
// width of a text and its drawing, with tracking (a browser without canvas letterSpacing gets it letter by letter)
function nxCvW(c, str, lsp) {
  if (NXCV.ls || !lsp) return c.measureText(str).width;
  let w = 0; for (const ch of str) w += c.measureText(ch).width + lsp;
  return w;
}
function nxCvInk(c, str, x, y, lsp, stroke) {
  if (NXCV.ls || !lsp) return stroke ? c.strokeText(str, x, y) : c.fillText(str, x, y);
  for (const ch of str) { stroke ? c.strokeText(ch, x, y) : c.fillText(ch, x, y); x += c.measureText(ch).width + lsp; }
}
// width of a text in units of its font size (measured once per text)
function nxCvMeas(str, fam, wt, ls) {
  const key = fam + "|" + wt + "|" + ls + "|" + str; let w = NXCV.mw.get(key);
  if (w == null) {
    const c = NXCV.mc;
    c.font = nxCvFont(fam, wt, 20); NXCV.ls && (c.letterSpacing = (ls * 20).toFixed(2) + "px");
    w = nxCvW(c, str, ls * 20) / 20; NXCV.mw.set(key, w);
  }
  return w;
}
// every ready-made text is thrown away (the fonts arrived, the screen changed): the next frame draws them again
function nxCvWipe() { const S = NXCV; S.tx.clear(); S.mw.clear(); S.gen++; }
// A piece of text, drawn once (with its dark halo) and reused. px = font size and hw = halo width, in device pixels.
function nxCvTxt(str, fam, wt, px, ls, fill, halo, hw) {
  const key = fam + "|" + wt + "|" + px + "|" + fill + "|" + halo + "|" + hw + "|" + str; let s = NXCV.tx.get(key);
  if (!s) {
    if (NXCV.tx.size > 1600) { NXCV.tx.clear(); NXCV.gen++; }
    const m = NXCV.mc, font = nxCvFont(fam, wt, px), lsp = ls * px;
    m.font = font; NXCV.ls && (m.letterSpacing = lsp.toFixed(2) + "px");
    const w = Math.ceil(nxCvW(m, str, lsp)), pad = Math.ceil(hw / 2) + 2, cv = document.createElement("canvas");
    cv.width = Math.max(1, w + 2 * pad); cv.height = Math.max(1, Math.ceil(px * 1.4) + 2 * pad);
    const c = cv.getContext("2d");
    c.font = font; NXCV.ls && (c.letterSpacing = lsp.toFixed(2) + "px"); c.textBaseline = "middle"; c.textAlign = "left";
    if (halo && hw > 0) { c.lineJoin = "round"; c.lineWidth = hw; c.strokeStyle = halo; nxCvInk(c, str, pad, cv.height / 2, lsp, 1); }
    c.fillStyle = fill; nxCvInk(c, str, pad, cv.height / 2, lsp, 0);
    s = {cv, w, pad}; NXCV.tx.set(key, s);
  }
  return s;
}
// copies a ready-made text to x,y (CSS px). ax: 0 left, .5 centre, 1 right; y = middle of the line; sc = scale;
// snap = land on whole pixels (sharp letters)
function nxCvPut(c, s, x, y, ax, sc, al, snap) {
  if (al < .02) return;
  const d = NXCV.dpr, q = sc / d, w = s.cv.width * q, h = s.cv.height * q;
  let L = x - (s.pad + s.w * ax) * q, T = y - h / 2;
  if (snap) { L = Math.round(L * d) / d; T = Math.round(T * d) / d; }
  c.globalAlpha = al > 1 ? 1 : al;
  c.drawImage(s.cv, L, T, w, h);
}
// A text whose size follows the zoom. At rest it is drawn at its exact size (sharp); while its size is changing it comes
// from a ladder of sizes (steps of 25%) and is scaled down a little, so a zoom does not draw every text again at every
// step. px, hw in CSS px.
function nxCvSay(c, str, fam, wt, px, ls, fill, halo, hw, x, y, ax, al, rest) {
  if (al < .02 || px < 3 || !str) return;
  const d = NXCV.dpr, want = px * d, b = rest ? Math.max(1, Math.round(want * 4) / 4) : +(6 * Math.pow(1.25, Math.ceil(Math.log(Math.max(6, want) / 6) / Math.log(1.25) - 1e-6))).toFixed(1);
  nxCvPut(c, nxCvTxt(str, fam, wt, b, ls, fill, halo, halo ? Math.max(1, +(hw * d * b / want).toFixed(1)) : 0), x, y, ax, want / b, al, rest);
}

// what a bubble looks like: read from its SVG element when it changes (class, text), never per frame
function nxCvInfo(n) {
  const g = n.g, cl = g.classList, b = g.querySelector(".body"), gl = g.querySelector(".glow"), id = v => { const m = /#([\w-]+)/.exec(v || ""); return m ? m[1] : "" }, tx = q => { const e = g.querySelector(q); return e ? e.textContent.replace(/\s+/g, " ").trim() : "" };
  const o = n.cv = {fill: id(b && b.getAttribute("fill")) || (n.k === "w" ? "gW" : "gT"), gf: id(gl && gl.getAttribute("fill")) || (n.k === "w" ? "gG" : "gGt"), ga: gl ? +gl.getAttribute("opacity") || 0 : 0, st: NXCVK.tok, t1: "", t2: "", t3: "", q: 1};
  if (n.k === "w") { o.t1 = tx(".addr"); o.t2 = tx(".sc"); o.t3 = tx(".nxd"); }
  else {
    const st = cl.contains("nx-acc") ? NXCVK.acc : cl.contains("nx-obs") ? NXCVK.obs : cl.contains("nx-rej") ? NXCVK.rej : null;
    if (st) { o.st = st; o.fill = st.fill; o.gf = st.gf; o.ga = st.ga; }
    o.t1 = tx(".sym"); o.q = Math.max(1, +(n.d && n.d.qual) || 1);
  }
  return o;
}

function nxCvInit() {
  const S = NXCV;
  try {
    const g = X("#g"), fig = g && g.parentElement;
    if (!g || !fig || S.on) return;
    const cv = document.createElement("canvas"), c = cv.getContext("2d");
    if (!c) return;
    cv.id = "nxcv"; cv.setAttribute("aria-hidden", "true");
    fig.insertBefore(cv, g);
    S.cv = cv; S.c = c; S.fig = fig; S.g = g; S.mc = document.createElement("canvas").getContext("2d");
    const cs = getComputedStyle(document.documentElement);
    S.f1 = cs.getPropertyValue("--f1").trim() || S.f1; S.f2 = cs.getPropertyValue("--f2").trim() || S.f2;
    S.f0 = getComputedStyle(g).fontFamily || S.f2;
    S.ls = "letterSpacing" in c ? 1 : 0;
    S.vw = NXvb[2]; S.on = 1;
    // no graphics card (the site's own check, perf_pc.js): the processor paints the canvas, so 30 pictures per second
    try { S.gap = self.nxPcDbg && nxPcDbg().gpu.soft ? 30 : 0; } catch (e) {}
    nxCvGrads(); nxCvSize();
    if (typeof ResizeObserver !== "undefined") { const ro = S.ro = new ResizeObserver(() => nxCvSize(1)); ro.observe(fig); ro.observe(g); }
    addEventListener("resize", nxCvSize);
    // a class or a text of a bubble changed outside the loop (rejected, observation, a wallet swapped in): read it again
    new MutationObserver(rs => {
      for (const r of rs) {
        const el = r.target.nodeType === 1 ? r.target : r.target.parentElement, nd = el && el.closest && el.closest(".node"), o = nd && je[nd.dataset.id];
        o && (o.cv = null); r.type !== "attributes" && (S.lbQ = 1);
      }
      S.dirty = 1; nxCvKick();
    }).observe(X("#nodes"), {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["class", "fill"]});
    // the words of the link labels (TRADED, ALLOC...) are read from the page, where the site translates them
    new MutationObserver(() => { for (const e of Qe) e.t1 = null; S.dirty = 1; nxCvKick(); }).observe(X("#elabs"), {subtree: true, childList: true, characterData: true});
    // light mode on or off: the cadence changes
    new MutationObserver(nxCvSize).observe(document.documentElement, {attributes: true, attributeFilter: ["class"]});
    const fonts = () => { nxCvWipe(); S.lbQ = 1; S.dirty = 1; nxCvKick(); };
    if (document.fonts) { document.fonts.ready.then(fonts); document.fonts.addEventListener && document.fonts.addEventListener("loadingdone", fonts); }
    // where the mouse is over the map (canvas px): the bubbles next to it stop swaying (nxCvPos)
    // (the place of the canvas on the screen is asked for at most 4 times per second: asking makes the browser lay out)
    fig.addEventListener("pointermove", e => {
      if (e.pointerType === "touch") return;
      if (!S.cr || e.timeStamp - S.crT > 250) { const r = S.cv.getBoundingClientRect(); S.cr = {l: r.left, t: r.top, sx: r.width / S.W || 1, sy: r.height / S.H || 1}; S.crT = e.timeStamp; }
      S.ppx = (e.clientX - S.cr.l) / S.cr.sx; S.ppy = (e.clientY - S.cr.t) / S.cr.sy; S.pin || (S.pin = 1, nxCvKick(1));
    }, {passive: true});
    fig.addEventListener("pointerleave", () => { S.pin = 0; }, {passive: true});
    fig.addEventListener("pointerenter", () => { S.cr = null; }, {passive: true});
    addEventListener("scroll", () => { S.pin = 0; S.cr = null; }, {passive: true, capture: true});
    nxCvGest(g);
    // the bubbles are not painted in the SVG any more (visibility:hidden), so they have to say that they still feel the mouse
    for (const n of et) n.g.style.pointerEvents = n.to > 0 ? "all" : "none";
    fig.classList.add("nxcv"); document.documentElement.classList.add("nxcv-on");
    // the zoom that the site set before this started: names on or off, the little map
    typeof nxSetVB === "function" && nxSetVB();
  } catch (e) { nxCvFail(e); }
}
// anything wrong: the SVG paints again, as before
function nxCvFail(e) {
  const S = NXCV;
  S.err = String(e && e.message || e); S.on = 0;
  try {
    clearTimeout(S.vbT); nxCvFlingEnd(); S.fig && S.fig.classList.remove("nxcv"); document.documentElement.classList.remove("nxcv-on"); S.cv && S.cv.remove(); S.mm && S.mm.cv.remove();
    S.fig && S.gs && (S.gs = S.gH = 0, S.fig.classList.remove("nxgs"), S.fig.style.height = "", S.fig.style.removeProperty("--nxgs"));
    const tip = X("#tip"); tip && (tip.style.translate = "");
    for (const n of et) { n.lo = null; n.wx = null; n.g.style.pointerEvents = n.to > 0 ? "auto" : "none"; }
    for (const x of Xe) x.lo = null;
    typeof nxSetVB === "function" && nxSetVB(); typeof nxLbGo === "function" && nxLbGo();
  } catch (x) {}
  try { console.error("nxcv", e); } catch (x) {}
}
// Where an element is inside the frame of the map, in the frame's own px. The page may be scaled at this moment (the
// entrance of the site scales it): what the screen says is divided by that scale, so the answer never depends on when
// it was asked.
function nxCvRel(el) {
  const f = NXCV.fig, a = f.getBoundingClientRect(), r = el.getBoundingClientRect(), sx = a.width / (f.offsetWidth || a.width) || 1, sy = a.height / (f.offsetHeight || a.height) || 1;
  return {x: (r.left - a.left) / sx - f.clientLeft, y: (r.top - a.top) / sy - f.clientTop, w: r.width / sx, h: r.height / sy, sx, sy};
}
// NARROW SCREENS, one wallet or one token open: the buttons of the map (zoom, SHOW MORE, DeBank, buy) sat over the lower
// ring and its names (the frame there is exactly as tall as the drawing). They get a strip of their own under the
// drawing: the frame grows by the height of the buttons and the drawing keeps its whole area (rule 3: nothing of the map
// under a control). Wider screens already have that room, and the tokens overview has its own strip (wallets_v3.css).
function nxCvStrip() {
  const S = NXCV, f = S.fig, bar = X("#nxgal");
  if (!f || !bar) return;
  if (S.bar !== bar) { S.bar = bar; S.ro && S.ro.observe(bar); }
  const nar = S.nar || (S.nar = matchMedia("(max-width:860px)")), on = S.on && nar.matches && (ut.view === "wallet" || ut.view === "token"), h = on ? Math.ceil(bar.offsetHeight) + 14 : 0;
  if (!h) { S.gs && (S.gs = S.gH = 0, f.classList.remove("nxgs"), f.style.height = "", f.style.removeProperty("--nxgs")); return; }
  const H = Math.round(.56 * f.clientWidth) + h;
  if (h !== S.gs || H !== S.gH) { S.gs = h; S.gH = H; f.style.setProperty("--nxgs", h + "px"); f.style.height = H + "px"; f.classList.add("nxgs"); }
}
// ro = 1: called by a ResizeObserver. The frame is never resized inside an observer's own delivery (the browser would
// leave a notification undelivered and report it): there the strip waits for the next frame.
function nxCvSize(ro) {
  const S = NXCV;
  if (!S.on) return;
  ro === 1 ? S.sq || (S.sq = requestAnimationFrame(() => { S.sq = 0; S.on && nxCvStrip(); })) : nxCvStrip();
  const gr = nxCvRel(S.g), W = S.fig.clientWidth, H = S.fig.clientHeight;
  if (!W || !H || !gr.w || !gr.h) return;
  // as sharp as the screen (up to 3×); painted by the processor, up to 2× (9 times the pixels of 1× would be too many)
  const dpr = Math.min(window.devicePixelRatio || 1, S.gap ? 2 : 3);
  S.gx = gr.x; S.gy = gr.y; S.gw = gr.w; S.gh = gr.h;
  if (W !== S.W || H !== S.H || dpr !== S.dpr) {
    if (dpr !== S.dpr) { nxCvWipe(); S.spr.clear(); }
    S.W = W; S.H = H; S.dpr = dpr; S.cv.width = Math.round(W * dpr); S.cv.height = Math.round(H * dpr);
  }
  S.lbQ = 1; S.dirty = 1; S.cr = null; S.uiT = -1e9; nxCvNavSize(); nxCvKick();
}
// page px -> map units, from the zoom of now (the SVG's own matrix is stale while a gesture runs)
function nxCvPt(x, y) {
  const r = NXCV.g.getBoundingClientRect(), k = Math.min(r.width / NXvb[2], r.height / NXvb[3]) || 1;
  return {x: (x - r.left - (r.width - NXvb[2] * k) / 2) / k + NXvb[0], y: (y - r.top - (r.height - NXvb[3] * k) / 2) / k + NXvb[1]};
}
// zoom / pan changed (the site's nxSetVB): paint at the next refresh. While the zoom changes the texts come from the
// ladder of sizes; 150 ms after its last step they are drawn again at their exact size.
function nxCvVB() {
  const S = NXCV;
  if (!S.on) return;
  if (Math.abs(NXvb[2] - S.vw) > .01) { S.zm = 1; S.vw = NXvb[2]; clearTimeout(S.vbT); S.vbT = setTimeout(nxCvSettle, 150); }
  S.dirty = 1; S.mmD = 1; nxCvKick();
}
function nxCvSettle() { const S = NXCV; if (S.zm) { S.zm = 0; S.dirty = 1; nxCvKick(); } }
// THE WHEEL GLIDES. Each notch says where the zoom is going and the map glides there (NXCVR.glide ms for a whole notch,
// less for the small steps of a trackpad, which are already smooth); notches that come while it glides add up. The
// point under the mouse stays under the mouse all the way. Called by the site's nxWheel in place of nxZoom.
function nxCvWheel(f, cx, cy) {
  const S = NXCV, now = performance.now(), ms = j ? 0 : Math.min(NXCVR.glide, NXCVR.glide * Math.abs(Math.log(f)) / .3);
  nxCvFlingEnd();
  const cur = NXvb, going = S.zt && now - S.zTick < 60;
  going && (NXvb = S.zt);
  const v = nxZoomV(f, cx, cy);
  NXvb = cur;
  cancelAnimationFrame(NXanim);
  if (ms < 34) { S.zt = null; NXvb = v; return nxSetVB(); }
  const a = cur.slice();
  S.zt = v; S.zTick = now;
  const step = t => {
    const k = Math.min(1, Math.max(0, (t - now) / ms)), e = 1 - Math.pow(1 - k, 3);
    S.zTick = performance.now(); NXvb = a.map((x, i) => x + (v[i] - x) * e); nxSetVB();
    k < 1 ? NXanim = requestAnimationFrame(step) : S.zt = null;
  };
  NXanim = requestAnimationFrame(step);
}
// A DRAG KEEPS ITS SPEED for a moment after the finger or the mouse lets go, and slows down by itself (it loses 63% of
// the speed every NXCVR.slide ms). Only a drag of one finger; any new touch, click or wheel stops it at once. While it
// slides the bubbles do not answer the mouse (class nxglide), as during the drag.
function nxCvGest(g) {
  const S = NXCV, F = S.fl, ids = new Set();
  g.addEventListener("pointerdown", e => { nxCvFlingEnd(); ids.add(e.pointerId); F.q.length = 0; ids.size > 1 && (F.multi = 1); }, true);
  g.addEventListener("pointermove", e => { g.classList.contains("nxdrag") && (F.q.push([e.timeStamp, NXvb[0], NXvb[1]]), F.q.length > 8 && F.q.shift()); });
  // (the end of the touch is heard on the window: a mouse can be let go outside the map)
  const up = e => {
    if (!ids.delete(e.pointerId) || ids.size) return;
    const q = F.q, multi = F.multi, n = q.length;
    F.multi = 0;
    if (j || multi || n < 3 || e.type !== "pointerup" || !g.contains(e.target) || e.timeStamp - q[n - 1][0] > 70 || NXvb[2] >= 999) return void (q.length = 0);
    // the speed over the last 100 ms of the drag, in map units per ms
    let i = n - 2; while (i > 0 && q[n - 1][0] - q[i][0] < 60) i--;
    const dt = q[n - 1][0] - q[i][0]; if (dt < 16) return void (q.length = 0);
    let vx = (q[n - 1][1] - q[i][1]) / dt, vy = (q[n - 1][2] - q[i][2]) / dt;
    q.length = 0;
    if (Math.hypot(vx, vy) * S.k < .25) return;
    const cap = 3 / (Math.hypot(vx, vy) * S.k); cap < 1 && (vx *= cap, vy *= cap);
    let last = performance.now(); const t0 = last, id = F.run = (F.run || 0) + 1;
    g.classList.add("nxglide"); clearTimeout(F.to); F.to = setTimeout(nxCvFlingEnd, 1600);
    cancelAnimationFrame(NXanim);
    const step = t => {
      if (F.run !== id) return;
      const now = Math.max(t, last), d = Math.min(50, now - last), c = Math.exp(-d / NXCVR.slide); last = now;
      // the distance of this frame is the integral of the speed while it decays
      const mv = NXCVR.slide * (1 - c), w = [NXvb[0] + vx * mv, NXvb[1] + vy * mv, NXvb[2], NXvb[3]], v = nxClampV(w);
      Math.abs(v[0] - w[0]) > .01 && (vx = 0); Math.abs(v[1] - w[1]) > .01 && (vy = 0);
      vx *= c; vy *= c; NXvb = v; nxSetVB();
      Math.hypot(vx, vy) * S.k > .02 && now - t0 < 1500 ? NXanim = requestAnimationFrame(step) : nxCvFlingEnd();
    };
    NXanim = requestAnimationFrame(step);
  };
  addEventListener("pointerup", up, true); addEventListener("pointercancel", up, true);
  addEventListener("wheel", nxCvFlingEnd, {passive: true, capture: true});
  addEventListener("keydown", nxCvFlingEnd, true);
}
function nxCvFlingEnd() {
  const S = NXCV, F = S.fl;
  if (!F.run) return;
  F.run = 0; clearTimeout(F.to); S.g && S.g.classList.remove("nxglide");
}
// names on or off for this zoom (the site's nxLbZ); a new arrangement once the zoom rests
function nxCvZoom() {
  const S = NXCV, g = S.g, v = ut.view;
  if (!NXfw) NXfw = g.clientWidth || 707;
  const k = Math.min(S.gw / NXvb[2], S.gh / NXvb[3]) || 1, on = v === "tokens" || k >= .1 * nxLbF();
  if (on !== !!S.lbl) { S.lbl = on ? 1 : 0; g.classList.toggle("nxlbl", on); S.dirty = 1; }
  if (!(Math.abs(S.lbP / k - 1) <= .05)) { clearTimeout(S.lbT); S.lbT = setTimeout(nxCvLb, 90); }
}
function nxCvLb() { const S = NXCV; S.lbQ = 1; S.mmD = 1; S.dirty = 1; nxCvKick(); }
function nxCvHov(id) { const S = NXCV, v = id && je[id] ? id : null; if (v !== S.hov) { S.hov = v; S.dirty = 1; nxCvKick(); } }
// the highlight (the site's C): the bubble under the mouse or picked in a table, its links and the bubbles at their ends
function nxCvHl(id) {
  const S = NXCV, n = id && je[id], had = !!S.hl, now = performance.now();
  if (!n || 0 === n.to) { S.hl = S.hlE = S.hid = null; had && (S.hlOff = now); }
  else {
    S.hid = id; S.hl = new Set([id]); S.hlE = new Set();
    for (const e of Xe) (e.e.w === id || e.e.t === id) && e.top && (S.hlE.add(e), S.hl.add(e.e.w === id ? e.e.t : e.e.w));
    // a new highlight: the rest of the map only steps back after NXCVR.hold ms on it (going from one bubble straight to the
    // next keeps the focus that was already there)
    had || now - S.hlOff < 140 && S.fo > .15 || (S.hlAt = now);
  }
  S.dirty = 1; nxCvKick();
}
// Where every name of the overview goes (the site's nxLbPlace, without the SVG): inside the sphere when it fits, else
// below, above, at the sides or on the diagonals, at the first place that covers no other name and no bubble.
function nxCvLayout() {
  const S = NXCV, v = ut.view;
  S.lbQ = 0;
  if (v !== "wallets" && v !== "tokens") return;
  const P = S.k, f = nxLbF(), f2 = +(.78 * f).toFixed(2), on = v === "tokens" || P >= .1 * f, gp = 3, kind = v === "wallets" ? "w" : "t", L = v === "wallets" ? ee : te.slice(0, 100), C = [], B = [];
  S.lbP = P; S.lf = f; S.lf2 = f2;
  if (on !== !!S.lbl) { S.lbl = on ? 1 : 0; S.g.classList.toggle("nxlbl", on); }
  for (const d of L) {
    const n = je[d.id];
    if (!n || n.k !== kind || !(n.to > 0)) continue;
    const o = n.cv || nxCvInfo(n), cl = n.cl || (n.cl = {s: "t", hide: 0, a: 0, w: 0, h: 0, t1: "", t2: "", gen: -1});
    cl.t1 = o.t1; cl.t2 = kind === "w" ? o.t2 : ""; cl.gen = -1;
    cl.w1 = nxCvMeas(cl.t1, 1, 500, .05) * f; cl.w2 = cl.t2 ? nxCvMeas(cl.t2, 2, 400, .08) * f2 : 0;
    C.push([n.tx * P, n.ty * P, n.r * n.ts * P, n]);
  }
  const x0 = NXvb[0] * P, x1 = (NXvb[0] + NXvb[2]) * P;
  for (let i2 = 0; i2 < C.length; i2++) {
    const c = C[i2], n = c[3], cl = n.cl, w = Math.max(cl.w1, cl.w2) + 4, h = 1.15 * f + (cl.t2 ? 1.3 * f2 : 0), r = c[2];
    let s = "t", best = 0;
    if (on) {
      const d = .71 * r, K = [["b", c[0] - w / 2, c[1] + r + gp], ["t", c[0] - w / 2, c[1] - r - gp - h], ["r", c[0] + r + gp, c[1] - h / 2], ["l", c[0] - r - gp - w, c[1] - h / 2],
        ["br", c[0] + d + gp, c[1] + d], ["bl", c[0] - d - gp - w, c[1] + d], ["tr", c[0] + d + gp, c[1] - d - h], ["tl", c[0] - d - gp - w, c[1] - d - h]];
      1.84 * r >= w && 1.5 * r >= h && K.unshift(["c", c[0] - w / 2, c[1] - h / 2]);
      let bb = null; best = 1e9;
      for (const [k2, x, y] of K) {
        const q = [x, y, x + w, y + h];
        let sc = v === "tokens" && (q[0] < x0 || q[2] > x1) ? 1 : 0;
        for (const z of B) q[0] < z[2] && q[2] > z[0] && q[1] < z[3] && q[3] > z[1] && sc++;
        if (k2 !== "c") for (let m = 0; m < C.length; m++) {
          if (m === i2) continue;
          const e = C[m], rr = e[2] * (e[3].k === "t" ? .9 : 1) + 2, nx = Math.min(Math.max(e[0], q[0]), q[2]), ny = Math.min(Math.max(e[1], q[1]), q[3]);
          (nx - e[0]) ** 2 + (ny - e[1]) ** 2 < rr * rr && sc++;
        }
        if (sc < best) { best = sc; s = k2; bb = q; }
        if (!sc) break;
      }
      best > 0 && i2 > 2 || B.push(bb);
    }
    cl.s = s; cl.w = w; cl.h = h; cl.hide = on && best > 0 && i2 > 2 ? 1 : 0;
  }
  nxCvWarm();
}
// the two lines of a bubble's name, ready-made. hi: 0 = normal, 1 = highlighted (white), 2 = the name that shows only
// under the mouse when the names are off; inn = inside the sphere
function nxCvName(n, hi, inn) {
  const S = NXCV, cl = n.cl, st = (n.cv || nxCvInfo(n)).st, d = S.dpr, tok = n.k === "t", hc = inn ? "rgba(3,5,16,.9)" : "rgba(3,5,16,.82)", hw = +((inn ? 3.4 : 3) * d).toFixed(1);
  cl.p1 = nxCvTxt(cl.t1, 1, 500, +(S.lf * d).toFixed(2), .05, hi === 2 && tok ? st.pop : hi ? "#fff" : tok ? st.lb : "#eef2ff", hc, hw);
  cl.p2 = cl.t2 ? nxCvTxt(cl.t2, 2, 400, +(S.lf2 * d).toFixed(2), .08, inn ? "#dfe6ff" : tok ? st.lb2 : "rgba(170,186,230,.95)", hc, hw) : null;
  cl.hi = hi; cl.inn = inn; cl.gen = S.gen;
}
// the names of the overview are drawn right after the site opens (and after each new arrangement), a few at a time while
// the page is idle, so the first drag across the map finds every name ready
function nxCvWarm() {
  const S = NXCV;
  S.wq = et.filter(n => n.cl && n.cl.t1 && n.to > 0); S.wi = 0;
  const step = dl => {
    if (!S.on) return;
    const t0 = performance.now(), idle = dl && dl.timeRemaining && !dl.didTimeout;
    while (S.wi < S.wq.length && (idle ? dl.timeRemaining() > 2 : performance.now() - t0 < 6)) {
      const n = S.wq[S.wi++];
      try { n.cl.gen !== S.gen && nxCvName(n, 0, n.cl.s === "c" && !n.cl.hide); } catch (e) {}
    }
    S.wi < S.wq.length && go();
  }, go = () => self.requestIdleCallback ? requestIdleCallback(step, {timeout: 1500}) : setTimeout(step, 60);
  go();
}
// asks for one painted frame at the next screen refresh
function nxCvKick(want) {
  const S = NXCV;
  want && (S.want = 1);
  if (!S.on || S.kq) return;
  S.kq = 1;
  requestAnimationFrame(t => {
    S.kq = 0;
    if (!S.on) return;
    // not being looked at: nothing is painted. When it comes back, the frame is measured again (the page may have changed)
    if (nxCvOff()) return void (S.off = 1);
    if (S.off) { S.off = 0; nxCvSize(); }
    if (!(S.dirty || S.want || t < S.until)) return;
    // painted by the processor: not sooner than S.gap ms after the last picture
    if (S.gap && t - S.last < S.gap && t >= S.last) return nxCvKick();
    nxCvDraw(t);
  });
}
// called by the site's loop at the end of each of its frames (i2 = the loop's own "draw now" beat, st = everything is at
// rest): the bubbles have new places, so a frame is asked for. At rest the overview sways at ~15 frames per second (7.5
// in the light mode).
function nxCvFrame(t, i2, st) {
  const S = NXCV;
  if (!S.on) return;
  S.lt = t;
  if (st !== S.tt0) { S.tt0 = st; S.dirty = 1; }
  if (S.dirty || !st || t < S.until) return nxCvKick(1);
  if (j) return;
  (ut.view === "wallets" || ut.view === "tokens" ? nxFr("cv", nxCvAmb(nxCvLite() ? 132 : 66)) : i2) && nxCvKick(1);
}
// The SVG only has to know where a bubble is so that the mouse finds it: its place of rest, written when it really moves
// (a new view, the physics). The sway is never written.
function nxCvNode(e) {
  const x = e.x + (e.px || 0), y = e.y + (e.py || 0);
  if (e.wx == null || Math.abs(x - e.wx) > .2 || Math.abs(y - e.wy) > .2 || Math.abs(e.s - e.ws) > .003 * e.ws) {
    e.wx = x; e.wy = y; e.ws = e.s; NXCV.wr++;
    e.g.setAttribute("transform", `translate(${x.toFixed(1)},${y.toFixed(1)}) scale(${e.s.toFixed(3)})`);
  }
}
// Where each bubble is drawn (n.dx, n.dy, map units): its place with the sway, except next to the mouse, where the sway
// fades out with the distance (nothing left inside the bubble's glow, all of it NXCVR.calm px further), so the bubble under
// the mouse is exactly where the SVG has it. Also: is it in view (n.vz), and its eased highlight values when it is not.
// "Is this name under a control of the map?" is always asked at the bubble's place of REST: asked where the sway has it,
// a name at the edge of a button went in and out of it with the sway, and blinked by itself.
function nxCvPos(k, ox, oy, x0, y0, x1, y1, hl, ctr, dim) {
  const S = NXCV, pin = S.pin && !j, px = S.ppx, py = S.ppy;
  for (const n of et) {
    if (n.rx == null) { n.vz = 0; continue; }
    n.ch == null && (n.ch = 1, n.cd = 1, n.cs = 0, n.ct = 0);
    const bx = n.x + (n.px || 0), by = n.y + (n.py || 0);
    let f = 1;
    if (pin && n.o > .02) {
      const r0 = n.r * n.s * k * 1.8 + 3.5 * k + 6, d = Math.hypot(ox + bx * k - px, oy + by * k - py);
      f = d <= r0 ? 0 : d >= r0 + NXCVR.calm ? 1 : (d - r0) / NXCVR.calm;
      f = f * f * (3 - 2 * f);
    }
    n.dx = bx + (n.rx - bx) * f; n.dy = by + (n.ry - by) * f;
    // (how far the sway has taken it from its place of rest: what must not depend on the sway uses n.dx - n.jx)
    n.jx = n.dx - bx; n.jy = n.dy - by;
    const rr = n.r * n.s * 2.4 + 2;
    if (n.o < .02 || n.dx + rr < x0 || n.dx - rr > x1 || n.dy + rr < y0 || n.dy - rr > y1) {
      const isHl = hl && hl.has(n.id);
      n.vz = 0; n.ch = isHl ? NXCVR.hl : 1; n.cd = isHl || n.id === ctr ? 1 : dim;
    } else n.vz = 1;
  }
}
// The little map of the corner (the site's nxNav), on a small canvas of its own: the dots and the frame of what is in
// view. n = #nxnav.
function nxCvNav(n) {
  const S = NXCV;
  if (!S.mm) {
    const el = n.querySelector(".mm");
    if (!el) return;
    const cv = document.createElement("canvas"); cv.className = "nxcv-mm"; cv.setAttribute("aria-hidden", "true");
    n.appendChild(cv); S.mm = {el, cv, c: cv.getContext("2d"), W: 0, H: 0, d: 1};
    typeof ResizeObserver !== "undefined" && new ResizeObserver(nxCvNavSize).observe(el);
    nxCvNavSize();
  }
  S.mmD = 1;
}
function nxCvNavSize() {
  const S = NXCV, M = S.mm;
  if (!M) return;
  const r = nxCvRel(M.el);
  if (!r.w || !r.h) return;
  const d = Math.min(window.devicePixelRatio || 1, 2);
  M.cv.style.cssText = `left:${r.x.toFixed(1)}px;top:${r.y.toFixed(1)}px;width:${r.w.toFixed(1)}px;height:${r.h.toFixed(1)}px`;
  M.W = r.w; M.H = r.h; M.d = d; M.cv.width = Math.round(r.w * d); M.cv.height = Math.round(r.h * d);
  S.mmD = 1; S.dirty = 1;
}
function nxCvMini() {
  const S = NXCV, M = S.mm, c = M.c;
  S.mmD = 0;
  if (!M.W) return;
  // the little map's own viewBox is -80 -50 1160 660, inside a 1 px border
  const q = (M.W - 2) / 1160 * M.d;
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, M.cv.width, M.cv.height);
  c.setTransform(q, 0, 0, q, M.d + 80 * q, M.d + 50 * q);
  for (const kind of ["w", "t"]) {
    c.beginPath();
    for (const n of et) { if (n.k !== kind || !(n.to > 0)) continue; const r = Math.max(kind === "t" ? 14 : 6, n.r * n.ts); c.moveTo(n.tx + r, n.ty); c.arc(n.tx, n.ty, r, 0, 6.2832); }
    c.globalAlpha = kind === "t" ? .75 : 1; c.fillStyle = kind === "t" ? "#c8d0e0" : "#6f86ff"; c.fill();
  }
  c.globalAlpha = 1; c.fillStyle = "rgba(143,163,255,.16)"; c.fillRect(NXvb[0], NXvb[1], NXvb[2], NXvb[3]);
  c.strokeStyle = "#e4eaff"; c.lineWidth = 1.3 * M.d / q; c.strokeRect(NXvb[0], NXvb[1], NXvb[2], NXvb[3]);
}
// The controls that sit over the map (zoom bar, little map, arrows, the hint), in the canvas' px: no name is painted under
// one of them. Asked for a few times per second at most.
function nxCvUi(t) {
  const S = NXCV, out = [];
  for (const el of [X("#nxgal"), S.mm && S.mm.el, X("#nxnav .pad"), X("#nxhint.on")]) {
    if (!el) continue;
    const r = nxCvRel(el);
    r.w > 4 && r.h > 4 && out.push([r.x - 3, r.y - 3, r.x + r.w + 3, r.y + r.h + 3]);
  }
  S.ui = out; S.uiT = t;
}
// The card that follows the mouse (the site's D) moves without making the browser lay the page out and paint again. On a
// computer that paints with its processor it moves at the pace of the map (S.gap), not at every step of the mouse: each
// step was one more picture of the whole page to put together.
function nxCvTip(t, x, y) {
  const S = NXCV;
  // (a browser without the CSS property `translate`, before 2022: left and top, as the site always did)
  if (S.noTr == null) S.noTr = !(self.CSS && CSS.supports && CSS.supports("translate", "1px 1px"));
  if (S.noTr) { t.style.left = x + "px"; t.style.top = y + "px"; return; }
  const T = S.tip || (S.tip = {x: 0, y: 0, at: -1e9, q: 0, el: t}), put = () => { T.q = 0; T.at = performance.now(); T.el.style.translate = T.x + "px " + T.y + "px"; };
  T.el = t; t.style.left === "0px" || (t.style.left = t.style.top = "0");
  const far = Math.abs(x - T.x) + Math.abs(y - T.y) > 80;
  T.x = x; T.y = y;
  if (!S.gap || far || !t.classList.contains("on")) return put();
  if (T.q) return;
  const wait = S.gap - (performance.now() - T.at);
  wait <= 0 ? put() : (T.q = 1, setTimeout(put, wait));
}

function nxCvDraw(t) {
  const S = NXCV, c = S.c, t0 = performance.now();
  try {
    const el = S.last < 0 ? 16 : Math.min(120, Math.max(1, t - S.last));
    S.dirty = 0; S.want = 0; S.last = t;
    const vb = NXvb, k = Math.min(S.gw / vb[2], S.gh / vb[3]) || 1, ox = S.gx + (S.gw - vb[2] * k) / 2 - vb[0] * k, oy = S.gy + (S.gh - vb[3] * k) / 2 - vb[1] * k;
    S.k = k; S.ox = ox; S.oy = oy;
    if (S.lbQ) nxCvLayout();
    // where the controls of the map are now (no name is painted under one): read again a few times per second at most
    (t - S.uiT > 400 || t < S.uiT) && nxCvUi(t);
    const v = ut.view, ov = v === "wallets" || v === "tokens", lite = nxCvLite(), d = S.dpr, T = j ? 0 : t, still = !S.zm,
      q = j ? 1 : 1 - Math.exp(-el / NXCVR.ease), qf = j ? 1 : 1 - Math.exp(-el / NXCVR.fade), det = vb[2] <= 560, hl = S.hl, hid = S.hid, ctr = ov ? null : ut.id;
    let busy = 0, vis = 0;
    c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, S.W, S.H); c.globalAlpha = 1; c.lineCap = "butt"; c.setLineDash([]); c.lineDashOffset = 0;
    // focus: how far the rest of the map has stepped back (0..1). It starts NXCVR.hold ms after the highlight and comes
    // slowly; it leaves faster.
    const ft = hl && t - S.hlAt >= NXCVR.hold ? 1 : 0;
    S.fo += (ft - S.fo) * (j ? 1 : ft ? 1 - Math.exp(-el / NXCVR.focus) : qf);
    if (Math.abs(ft - S.fo) > .01 || hl && !ft) busy = 1; else S.fo = ft;
    const dimN = 1 - (1 - (ov ? NXCVR.dimO : NXCVR.dim)) * S.fo, dimE = 1 - (1 - NXCVR.dimE) * S.fo;
    // the part of the map that is in view, in map units, and where each bubble goes in this frame
    const ux0 = -ox / k, uy0 = -oy / k, ux1 = (S.W - ox) / k, uy1 = (S.H - oy) / k;
    nxCvPos(k, ox, oy, ux0, uy0, ux1, uy1, hl, ctr, dimN);

    // 1. guide rings around the centre (wallet and token views)
    const gt = ov ? 0 : 1;
    S.ga += (gt - S.ga) * (j ? 1 : 1 - Math.exp(-el / 320));
    if (Math.abs(gt - S.ga) > .01) busy = 1; else S.ga = gt;
    if (S.ga > .02) {
      const R = v === "token" ? [335, 192] : [300, 195];
      c.lineWidth = 1; c.setLineDash([2, 7]); c.lineDashOffset = -(T / 2400 * 18 % 9);
      for (const m of [1, .62]) {
        c.strokeStyle = `rgba(143,163,255,${((m === 1 ? .16 : .1) * S.ga).toFixed(3)})`;
        c.beginPath(); c.ellipse(ox + 500 * k, oy + 280 * k, R[0] * m * k, R[1] * m * k, 0, 0, 6.2832); c.stroke();
      }
      c.setLineDash([]); c.lineDashOffset = 0;
    }

    // 2. links: gold and solid = holds now (with the dots running to the token), blue and dashed = only traded
    c.lineCap = "round";
    for (const e of Xe) {
      if (e.op < .02) continue;
      const a = je[e.e.w], b = je[e.e.t];
      if (!a || !b || a.dx == null || b.dx == null) continue;
      const on = !!(hl && S.hlE.has(e)), tf = on ? 1 : dimE;
      e.cf == null && (e.cf = 1);
      if (e.cf !== tf) { e.cf += (tf - e.cf) * qf; Math.abs(tf - e.cf) > .01 ? busy = 1 : e.cf = tf; }
      const al = e.op * Math.min(a.o, b.o) * e.cf;
      if (al < .02) continue;
      const dx = b.dx - a.dx, dy = b.dy - a.dy, dd = Math.hypot(dx, dy) || 1, ra = a.r * a.s, rb = b.r * b.s * 1.02;
      if (dd <= ra + rb) continue;
      const x1 = ox + (a.dx + dx / dd * ra) * k, y1 = oy + (a.dy + dy / dd * ra) * k, x2 = ox + (b.dx - dx / dd * rb) * k, y2 = oy + (b.dy - dy / dd * rb) * k, hold = e.e.rc > .5;
      if (e.top) e.cw = v === "wallet" ? 1.2 + Math.min(3.4, .06 * e.e.al) : 1.2 + Math.min(3.4, .09 * (e.e.tw || 0));
      c.globalAlpha = Math.min(1, al * (.25 + .6 * e.e.rc));
      c.strokeStyle = hold ? (on ? "#ffe2bf" : "rgba(255,214,166,.95)") : (on ? "#c9d4ff" : "rgba(143,163,255,.75)");
      c.lineWidth = Math.max(.75, (e.cw || 1.2) * k);
      hold ? c.setLineDash([]) : c.setLineDash([3 * k, 5 * k]);
      c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke();
      if (hold && !j) {
        c.globalAlpha = Math.min(1, al * (.12 + .8 * e.e.rc)); c.strokeStyle = "#ffe8cc"; c.lineWidth = Math.max(1, 2 * k);
        c.setLineDash([1.5 * k, 30 * k]); c.lineDashOffset = -(T % e.fd) / e.fd * 31.5 * k;
        c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); c.lineDashOffset = 0;
      }
    }
    c.setLineDash([]); c.lineCap = "butt"; c.globalAlpha = 1;

    // 3. bubbles (the highlighted ones last, on top)
    const top = [];
    for (let pass = 0; pass < 2; pass++) {
      const list = pass ? top : et;
      for (const n of list) {
        if (!n.vz) continue;
        const isHl = !!(hl && hl.has(n.id)), isC = n.id === ctr, th = isHl ? NXCVR.hl : 1, td = isHl || isC ? 1 : dimN;
        if (!pass && (isHl || n.ch > 1.002)) { top.push(n); continue; }
        const o = n.cv || nxCvInfo(n), w = n.k === "w";
        n.ch += (th - n.ch) * q; n.cd += (td - n.cd) * qf;
        if (Math.abs(th - n.ch) > .002 || Math.abs(td - n.cd) > .01) busy = 1; else { n.ch = th; n.cd = td; }
        const al = Math.min(1, n.o) * n.cd, sk = n.s * k, R = n.r * sk * (w ? 1 : .8) * n.ch, x = ox + n.dx * k, y = oy + n.dy * k;
        if (R < .3) continue;
        vis++;
        // glow under the sphere
        const ga = (isC && !w && o.st === NXCVK.tok ? .55 : o.ga) * al;
        if (ga > .03) { const g2 = n.r * sk * (w ? 1.75 : 1.8); c.globalAlpha = ga; c.drawImage(nxCvGlow(o.gf), x - g2, y - g2, 2 * g2, 2 * g2); }
        // the sphere
        const Rd = Math.max(R, NXCVR.min), sp = nxCvSpr(o.fill, Rd * d), sz = Rd * sp.f;
        c.globalAlpha = al; c.drawImage(sp.cv, x - sz, y - sz, 2 * sz, 2 * sz);
        if (w) {
          // highlighted: a white rim over the soft one of the picture
          if (n.ch > 1.002) { c.globalAlpha = al * Math.min(1, (n.ch - 1) / (NXCVR.hl - 1)); c.lineWidth = Math.max(.8, 1.3 * sk); c.strokeStyle = "rgba(255,255,255,.85)"; c.beginPath(); c.arc(x, y, Rd, 0, 6.2832); c.stroke(); }
          // the wallet chosen last: two arcs turning around it and a thin circle
          const ts = n.id === ut.sel ? 1 : 0;
          n.cs += (ts - n.cs) * qf;
          if (Math.abs(ts - n.cs) > .01) busy = 1; else n.cs = ts;
          if (n.cs > .02) {
            const r1 = (n.r + 6) * sk, a0 = T / 7800 * 6.2832;
            c.globalAlpha = al * n.cs; c.lineCap = "round"; c.lineWidth = Math.max(.8, 1.4 * sk); c.strokeStyle = "rgba(200,214,255,.85)";
            c.beginPath(); c.arc(x, y, r1, a0, a0 + 1.5708); c.stroke();
            c.beginPath(); c.arc(x, y, r1, a0 + 3.1416, a0 + 4.2412); c.stroke();
            c.lineCap = "butt"; c.lineWidth = Math.max(.5, .8 * sk); c.strokeStyle = "rgba(143,163,255,.28)";
            c.beginPath(); c.arc(x, y, (n.r + 11) * sk, 0, 6.2832); c.stroke();
          }
        } else {
          const st = o.st, rn = n.r * sk;
          // the ring of the token, in the colour of its state
          c.lineWidth = Math.max(.7, st.rw * sk); c.strokeStyle = isHl ? st.ringH : st.ring;
          st.dash && c.setLineDash([st.dash[0] * sk, st.dash[1] * sk]);
          c.beginPath(); c.arc(x, y, Rd, 0, 6.2832); c.stroke(); st.dash && c.setLineDash([]);
          if (rn > 3.5) {
            // spinning dashed ring (one dash per qualified wallet) and the thin outer circle
            const gold = isC && st === NXCVK.tok, per = 6.2832 * n.r / o.q;
            c.lineWidth = Math.max(.6, (gold ? 1.5 : 1.3) * sk); c.strokeStyle = gold ? "rgba(255,216,172,.9)" : st.spin;
            c.setLineDash([Math.max(1, per - 6) * sk, 6 * sk]); c.lineDashOffset = -(T * .02 % 360) / 360 * 6.2832 * rn;
            c.beginPath(); c.arc(x, y, rn, 0, 6.2832); c.stroke(); c.setLineDash([]); c.lineDashOffset = 0;
            c.lineWidth = Math.max(.5, .8 * sk); c.strokeStyle = st.out;
            c.beginPath(); c.arc(x, y, (n.r + 5) * sk, 0, 6.2832); c.stroke();
          }
        }
        // text inside the sphere (wallet and token views): the centre always, the others under the mouse or with zoom
        let tg = !ov && (isC || n.id === hid || det) ? 1 : 0;
        // (zoomed in, a bubble may slide under the buttons of the map: its words fade there, unless the mouse is on it)
        if (tg && !isC && !isHl) { const x0 = x - n.jx * k, y0 = y - n.jy * k; for (const u of S.ui) if (x0 - R < u[2] && x0 + R > u[0] && y0 - .6 * R < u[3] && y0 + .6 * R > u[1]) { tg = 0; break; } }
        n.ct += (tg - n.ct) * qf;
        if (Math.abs(tg - n.ct) > .01) busy = 1; else n.ct = tg;
        if (n.ct > .02 && o.t1) {
          const ta = al * n.ct, hc = lite ? "" : "rgba(3,5,16,.7)", rest = still && Math.abs(n.ts - n.s) < .004 * n.ts;
          if (w) {
            const fo = Math.max(ee.length > 12 ? 7 : 10, .29 * n.r), p1 = fo * sk;
            nxCvSay(c, o.t1, 1, 500, p1, .03, "#eef2ff", hc, .16 * p1, x, y - .14 * n.r * sk, .5, ta, rest);
            nxCvSay(c, o.t2, 2, 400, .9 * p1, .06, "#c9d4ff", hc, .144 * p1, x, y + (.3 * n.r + 1) * sk, .5, ta, rest);
            det && o.t3 && nxCvSay(c, o.t3, 0, 400, .74 * p1, .08, "#a7b7ff", hc, .118 * p1, x, y + (.3 * n.r + 1.3 * fo) * sk, .5, ta, rest);
          } else {
            const p1 = Math.max(te.length > 12 ? 7 : 12, .38 * n.r) * sk;
            nxCvSay(c, o.t1, 1, 500, p1, .04, o.st.tx, hc, .16 * p1, x, y, .5, ta, rest);
          }
        }
      }
    }
    c.globalAlpha = 1;

    // 4. labels of the links (name + ALLOC / TRADED / SCORE), next to each bubble of the ring
    if (Qe.length) {
      const p1 = 16 * k, p2 = 11 * k, hw = 3 * k, hc = "rgba(3,5,16,.85)";
      for (const e of Qe) {
        const n = e.n, al = e.o * Math.min(1, n.o) * (n.cd == null ? 1 : n.cd);
        if (al < .03 || n.dx == null) continue;
        if (e.t1 == null) {
          const ch = e.g && e.g.children;
          const tx = el => el ? el.textContent.replace(/\s+/g, " ").trim() : "";
          e.t1 = tx(ch && ch[0]); e.t2 = tx(ch && ch[1]); e.al = e.g && e.g.classList.contains("al") ? 1 : 0;
          e.tw = Math.max(nxCvMeas(e.t1, 1, 500, .05) * 16, nxCvMeas(e.t2, 2, 400, .1) * 11);
        }
        const ca = Math.cos(e.a), sa = Math.sin(e.a), l = n.r * n.s + 12, side = ca < -.2 ? 1 : Math.abs(ca) <= .2 ? .5 : 0, W = e.tw;
        // the left edge and the middle line of the label of a bubble that is at px, py (map units)
        const at = (px, py) => { const ux = px + ca * l, vy = py + sa * l * .9 + (side === .5 ? 10 * sa : 0), l0 = side === 0 ? ux + 7 : side === 1 ? ux - 7 - W : ux - W / 2; return [Math.max(8, Math.min(992 - W, l0)), Math.max(14, Math.min(548, vy))]; };
        const [L, uy] = at(n.dx, n.dy), x = ox + (L + W * side) * k, y = oy + uy * k, lit = hl && hl.has(n.id);
        // zoomed in, the ring may slide under the buttons of the map: a label under one fades out (not the one the mouse asked for)
        let tu = 1;
        if (!lit && S.ui.length) { const [L0, u0] = at(n.dx - n.jx, n.dy - n.jy), bx = ox + L0 * k, by = oy + (u0 - 16) * k; for (const u of S.ui) if (bx < u[2] && bx + W * k > u[0] && by < u[3] && by + 32 * k > u[1]) { tu = 0; break; } }
        e.cu == null && (e.cu = tu);
        if (e.cu !== tu) { e.cu += (tu - e.cu) * qf; Math.abs(tu - e.cu) > .02 ? busy = 1 : e.cu = tu; }
        if (e.cu < .03) continue;
        nxCvSay(c, e.t1, 1, 500, p1, .05, lit ? "#fff" : "#eef2ff", hc, hw, x, y - 3 * k, side, al * e.cu, still);
        nxCvSay(c, e.t2, 2, 400, p2, .1, e.al ? "#ffd8ac" : "rgba(170,186,230,.95)", hc, hw, x, y + 12 * k, side, al * e.cu, still);
      }
    }

    // 5. names of the overview: the same size on screen at any zoom, each one at the place the arrangement gave it
    //    (the ones under the mouse last, on top)
    if (ov) {
      const f = S.lf, f2 = S.lf2, gp = 3, kind = v === "wallets" ? "w" : "t", hov = S.hov;
      for (let pass = 0; pass < 2; pass++) for (const n of et) {
        const cl = n.cl;
        if (!cl || n.k !== kind || !cl.t1) continue;
        const isHl = !!(hl && hl.has(n.id)), pop = !S.lbl && (hov === n.id || isHl && hov == null), up = isHl || pop;
        if (up !== !!pass) continue;
        const ta = n.o < .05 || n.dx == null ? 0 : S.lbl ? (cl.hide && !isHl ? 0 : 1) : pop ? 1 : 0;
        cl.a += (ta - cl.a) * qf;
        if (Math.abs(ta - cl.a) > .01) busy = 1; else cl.a = ta;
        if (cl.a < .03) continue;
        const rr = n.r * n.s * 2 + 140 / k;
        if (n.dx + rr < ux0 || n.dx - rr > ux1 || n.dy + rr < uy0 || n.dy - rr > uy1) continue;
        const s = S.lbl && !cl.hide ? cl.s : "t", inn = s === "c", R = n.r * n.s * k * (S.lbl ? 1 : NXCVR.hl), D = .71 * R, x = ox + n.dx * k, y = oy + n.dy * k, X1 = s[1] || s, h = cl.h,
          al = Math.min(1, n.o) * cl.a * (up || n.cd == null ? 1 : n.cd), hi = pop ? 2 : isHl ? 1 : 0;
        (cl.gen !== S.gen || cl.hi !== hi || cl.inn !== inn) && nxCvName(n, hi, inn);
        const ax = x + (s === "r" ? R + gp : s === "l" ? -R - gp : s === "br" || s === "tr" ? D + gp : s === "bl" || s === "tl" ? -D - gp : 0),
          tp = y + (s === "b" ? R + gp : s === "t" ? -R - gp - h : s === "br" || s === "bl" ? D : s === "tr" || s === "tl" ? -D - h : -h / 2),
          an = s === "c" || s === "b" || s === "t" ? .5 : X1 === "r" ? 0 : 1, bx = an === .5 ? ax - cl.w / 2 : an ? ax - cl.w : ax;
        // under a control of the map (and not the name the mouse asked for): it fades out
        let tu = 1; if (!up) { const b0 = bx - n.jx * k, q0 = tp - n.jy * k; for (const u of S.ui) if (b0 < u[2] && b0 + cl.w > u[0] && q0 < u[3] && q0 + h > u[1]) { tu = 0; break; } }
        cl.u == null && (cl.u = tu);
        if (cl.u !== tu) { cl.u += (tu - cl.u) * qf; Math.abs(tu - cl.u) > .02 ? busy = 1 : cl.u = tu; }
        if (cl.u < .03) continue;
        cl.bx = bx; cl.by = tp; cl.fr = S.n;
        nxCvPut(c, cl.p1, ax, tp + .6 * f, an, 1, al * cl.u, 1);
        cl.p2 && nxCvPut(c, cl.p2, ax, tp + 1.12 * f + .68 * f2, an, 1, al * cl.u, 1);
      }
    }
    c.globalAlpha = 1;
    S.vis = vis;
    S.mmD && S.mm && nxCvMini();
    if (busy) { S.until = t + 80; nxCvKick(); }
  } catch (e) { nxCvFail(e); }
  const ms = performance.now() - t0;
  S.n++; S.ms += ms; ms > S.mx && (S.mx = ms);
}
self.nxCvDbg = () => { const S = NXCV; return {on: S.on, err: S.err, W: S.W, H: S.H, dpr: S.dpr, k: +S.k.toFixed(3), g: [S.gx, S.gy, S.gw, S.gh].map(v => +v.toFixed(1)), gap: S.gap, draws: S.n, ms: S.n ? +(S.ms / S.n).toFixed(2) : 0, max: +S.mx.toFixed(1), vis: S.vis, spr: S.spr.size, tx: S.tx.size, wr: S.wr, lbl: S.lbl, hl: S.hl ? [...S.hl] : null, hov: S.hov, fo: +S.fo.toFixed(2), fling: S.fl.run ? 1 : 0, view: ut.view, vb: NXvb.map(x => +x.toFixed(1)), attr: S.g && S.g.getAttribute("viewBox"), warm: S.wq ? S.wi + "/" + S.wq.length : ""} };
self.nxCvReset = () => { NXCV.n = 0; NXCV.ms = 0; NXCV.mx = 0; NXCV.wr = 0 };
// tests: where a bubble was painted in the last frame (screen px), how big, the words and the colour it was read with,
// its name in the overview (nm: how much of it shows, is it under a control, has it no place, which side; nb: its box)
// and how much of the words inside it show (ct)
self.nxCvAt = id => { const S = NXCV, n = je[id], r = S.cv.getBoundingClientRect(), q = r.width / S.W || 1; return n && n.dx != null ? {x: r.left + (S.ox + n.dx * S.k) * q, y: r.top + (S.oy + n.dy * S.k) * q, r: n.r * n.s * S.k * q, vz: n.vz, o: +n.o.toFixed(2), t: n.cv ? [n.cv.t1, n.cv.t2, n.cv.fill] : null, nm: n.cl ? [+n.cl.a.toFixed(2), n.cl.u == null ? null : +n.cl.u.toFixed(2), n.cl.hide, n.cl.s] : null, nb: n.cl && n.cl.fr === S.n - 1 ? [r.left + n.cl.bx * q, r.top + n.cl.by * q, n.cl.w * q, n.cl.h * q] : null, ct: +(n.ct || 0).toFixed(2)} : null };
// tests: the labels of the links of the open galaxy, with how much of each is showing (0 = under a control of the map)
self.nxCvLab = () => Qe.map(e => [e.t1 || "", e.cu == null ? 1 : +e.cu.toFixed(2)]);
// tests: time of n whole frames (the drawing forced to finish each time), and a way to try another number of NXCVR or NXCV
self.nxCvBench = n => { const S = NXCV, t0 = performance.now(); for (let i = 0; i < n; i++) { S.dirty = 1; nxCvDraw(performance.now() + i * 16); S.c.getImageData(0, 0, 1, 1); } return +((performance.now() - t0) / n).toFixed(3); };
self.nxCvSet = (k, v) => { (k in NXCVR ? NXCVR : NXCV)[k] = v; NXCV.dirty = 1; nxCvKick(); return v; };
