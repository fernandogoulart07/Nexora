/*nx-tmap*/
// Mapa de bolhas dentro do terminal da Mandy (código-fonte legível; o scripts/mandy_map.py injeta no index.html).
// Abre no lugar da Mandy: ela vira um retrato redondo e o mapa ocupa o centro. Clicar numa bolha centraliza essa
// bolha e pergunta à Mandy sobre ela; cada resposta da Mandy sobre um token/wallet também move o mapa.
var nxTMS = null;
// o fundo do terminal (anel e curvas) segue o retrato enquanto o mapa está aberto (R = 0 esconde o anel grande)
function nxTMg(e) { const S = nxTMS; return S && S.on ? {x: e.left + .5 * e.width, y: e.top + .2 * e.height, R: 0, h: e.height} : null; }
function nxTMl() { let l = ""; try { l = NXI.lang; } catch (e) {} if (!l) l = /^pt/i.test(document.documentElement.lang || "") ? "pt" : "en"; return l === "pt" ? "pt" : "en"; }
function nxTML(en, pt) { return nxTMl() === "pt" ? pt : en; }
function nxTMw(s) { const m = {BULLISH: "EM ALTA", ACCUMULATING: "ACUMULANDO", DISTRIBUTING: "DISTRIBUINDO", HIGH: "ALTO", MEDIUM: "MÉDIO", LOW: "BAIXO"}; return nxTMl() === "pt" && m[s] || s; }
function nxTM$(v) { v = +v || 0; return v >= 1e6 ? "$" + (v / 1e6).toFixed(1) + "M" : v >= 1e3 ? "$" + Math.round(v / 1e3) + "K" : "$" + Math.round(v); }
function nxTMh(h) { return h == null || h < 0 ? "" : h < 48 ? (+h).toFixed(1) + "H" : Math.round(h / 24) + "D"; }
function nxTMsnd(n) { try { i(n); } catch (e) {} }
function nxTMlite() { try { return Ie.tier === "lite"; } catch (e) { return document.documentElement.classList.contains("lite") || document.body.classList.contains("lite"); } }
function nxTMesc(s) { return String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"})[c]); }

function nxTMwalletRadius(wallet, base, scale) {
  // Historical wallets have no performance score yet. Size represents observed buys.
  // Same proportions as the page's galaxy spheres (they were ~5 px dots here).
  if (wallet.evidence) return base * 2.2 + Math.min(8, wallet.evidence.length * 1.6) + .04 * (wallet.s || 0);
  return Math.max(3, base + (wallet.s - 60) * scale);
}

function nxTMwalletSubtitle(wallet) {
  if (!wallet.evidence) return wallet.s.toFixed(1);
  const n = wallet.evidence.length;
  return (wallet.net === "base" ? "Base" : "Robinhood") + " · " + n + " " +
    nxTML(n === 1 ? "buy" : "buys", n === 1 ? "compra" : "compras");
}

function nxTMdata() {
  if (nxTMdata.d) return nxTMdata.d;
  const W = {}, T = {}, bW = {}, bT = {}, rk = {};
  ee.forEach((w, k) => { W[w.id] = w; rk[w.id] = k + 1; });
  te.forEach(t => { T[t.id] = t; });
  for (const l of ne) { (bW[l.w] || (bW[l.w] = [])).push(l); (bT[l.t] || (bT[l.t] = [])).push(l); }
  return nxTMdata.d = {W, T, bW, bT, rk, historical: ee.some(w => Array.isArray(w.evidence))};
}

function nxTMspr(c0, c1, c2, rim) {
  const s = 96, cv = document.createElement("canvas"); cv.width = cv.height = s;
  const c = cv.getContext("2d"), r = s / 2 - 3, g = c.createRadialGradient(s / 2 - r * .35, s / 2 - r * .4, r * .05, s / 2, s / 2, r);
  g.addColorStop(0, c0); g.addColorStop(.45, c1); g.addColorStop(1, c2);
  c.fillStyle = g; c.beginPath(); c.arc(s / 2, s / 2, r, 0, 7); c.fill();
  if (rim) { c.strokeStyle = rim; c.lineWidth = 3.2; c.stroke(); }
  return cv;
}
function nxTMglow(rgb) {
  const s = 128, cv = document.createElement("canvas"); cv.width = cv.height = s;
  const c = cv.getContext("2d"), g = c.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  g.addColorStop(0, `rgba(${rgb},.42)`); g.addColorStop(.4, `rgba(${rgb},.14)`); g.addColorStop(1, `rgba(${rgb},0)`);
  c.fillStyle = g; c.fillRect(0, 0, s, s); return cv;
}

function nxTMinit() {
  if (nxTMS) return nxTMS;
  const mt = document.getElementById("mt"); if (!mt) return null;
  const root = document.createElement("div");
  root.id = "nxtm"; root.hidden = !0; root.setAttribute("data-noi18n", "");
  root.innerHTML = '<canvas class="tm-cv" role="img"></canvas><div class="tm-top"><nav class="tm-cr"></nav><p class="tm-hint"></p></div>'
    + '<div class="tm-tools"><button type="button" class="tm-b" data-a="back"></button><button type="button" class="tm-b" data-a="full"></button>'
    + '<button type="button" class="tm-b tm-x" data-a="close">✕</button></div><div class="tm-tip" hidden></div><div class="tm-leg"></div>'
    + '<div class="tm-cap" aria-live="polite"></div><div class="tm-sr"></div>';
  mt.appendChild(root);
  const cs = getComputedStyle(mt), S = nxTMS = {
    on: !1, mt, root, cv: root.querySelector(".tm-cv"), tip: root.querySelector(".tm-tip"), crumbs: root.querySelector(".tm-cr"),
    hint: root.querySelector(".tm-hint"), leg: root.querySelector(".tm-leg"), cap: root.querySelector(".tm-cap"), sr: root.querySelector(".tm-sr"),
    bust: document.getElementById("mtb"), mtl: document.getElementById("mtl"), mtr: document.getElementById("mtr"),
    f1: cs.getPropertyValue("--f1").trim() || "sans-serif", f2: cs.getPropertyValue("--f2").trim() || "monospace",
    nodes: new Map(), edges: [], trail: [], view: {k: "o", id: ""}, hover: null, adj: new Set(), prog: 0, raf: 0, lt: 0, rlUntil: 0, askq: "",
    spr: {
      wE: nxTMspr("#eef2ff", "#4f6dff", "#0f1868"), wS: nxTMspr("#ffffff", "#9aa3bd", "#1a1f33"),
      wR: nxTMspr("#e5ffed", "#31ce81", "#073f2b"),
      tH: nxTMspr("rgba(255,240,222,.95)", "#2b3160", "#0a0d22", "rgba(255,214,166,.95)"),
      tT: nxTMspr("rgba(214,224,255,.85)", "#232a55", "#0a0d22", "rgba(143,163,255,.75)"),
      gB: nxTMglow("79,109,255"), gR: nxTMglow("49,206,129"), gW: nxTMglow("255,206,150")
    }
  };
  S.ctx = S.cv.getContext("2d");
  const pos = e => { const r = S.cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  S.cv.addEventListener("pointermove", e => { if (e.pointerType === "touch") return; const [x, y] = pos(e); nxTMhov(nxTMhit(S, x, y)); });
  S.cv.addEventListener("pointerleave", () => nxTMhov(null));
  S.cv.addEventListener("click", e => { const [x, y] = pos(e), n = nxTMhit(S, x, y); n && nxTMact(n); });
  root.addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b || b.parentNode === null) return;
    const a = b.dataset.a;
    if (a === "close") return nxTMclose();
    if (a === "back") return nxTMback();
    if (a === "full") { const v = S.view; nxTMclose(1); try { Ht.hide(); } catch (e) {} return void setTimeout(() => v.k === "o" ? B("wallets") : P(v.k, v.id), 450); }
    if (b.dataset.k) { const v = {k: b.dataset.k, id: b.dataset.id || ""}; nxTMsnd("swoosh"); nxTMfocus(v); nxTMask(v); }
  });
  addEventListener("resize", () => { if (S.on) { nxTMgeo(S); nxTMfocus(S.view, !1); S.rlUntil = performance.now() + 400; nxTMkick(); } });
  new MutationObserver(() => { if (S.on) { nxTMfocus(S.view, !1); } }).observe(document.documentElement, {attributes: !0, attributeFilter: ["lang"]});
  return S;
}

// área do mapa: entre a conversa (esquerda) e o painel de dados (direita); no celular, a tela toda acima do campo de texto
function nxTMgeo(S) {
  const mt = S.mt, mob = innerWidth < 860, tp = mt.querySelector(".mt-top").getBoundingClientRect(), bt = mt.querySelector(".mt-bot").getBoundingClientRect();
  let x0, x1, y0, y1;
  if (mob) { x0 = 0; x1 = innerWidth; y0 = tp.bottom + 2; y1 = bt.top - 2; }
  else { const l = S.mtl.getBoundingClientRect(), r = S.mtr.getBoundingClientRect(); x0 = l.right + 18; x1 = r.left - 18; y0 = tp.bottom + 4; y1 = bt.top - 26; }
  const W = Math.max(220, x1 - x0), H = Math.max(240, y1 - y0);
  S.mob = mob; S.x0 = x0; S.y0 = y0; S.W = W; S.H = H;
  Object.assign(S.root.style, {left: x0 + "px", top: y0 + "px", width: W + "px", height: H + "px"});
  S.lite = nxTMlite();
  const dpr = Math.min(2, devicePixelRatio || 1) * (S.lite ? .75 : 1);
  S.cv.width = W * dpr | 0; S.cv.height = H * dpr | 0; S.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  let rp, px, py, gy0, gy1;
  if (mob) { rp = 27; px = 14 + rp; py = H - 10 - rp; gy0 = 46; gy1 = H - 2 * rp - 34; }
  else { rp = Math.round(Math.max(38, Math.min(54, H * .075))); px = rp + 12; py = rp + 10; gy0 = 2 * rp + 34; gy1 = H - 28; }
  S.root.style.setProperty("--rp", rp + "px");
  const cx = W / 2, cy = (gy0 + gy1) / 2, Rv = (gy1 - gy0) / 2 - (mob ? 16 : 22), Rh = W / 2 - (mob ? 34 : 64), R2 = Math.max(70, Math.min(Rv, Rh));
  S.g = {cx, cy, R2, R1: R2 * .56, ax: Math.max(1, Math.min(1.35, Rh / R2)), hub: Math.round(Math.max(20, Math.min(32, R2 * .12)))};
  // a Mandy encolhe e vira um retrato redondo (mesmo elemento do busto: continua falando e mexendo a boca)
  const b = S.bust;
  if (b) {
    const bh = b.offsetHeight || 1, k = rp / (.2 * bh);
    b.style.setProperty("--tmk", k.toFixed(4));
    b.style.setProperty("--tmx", (x0 + px - b.offsetLeft).toFixed(1) + "px");
    b.style.setProperty("--tmy", (y0 + py - (b.offsetTop + .2 * bh)).toFixed(1) + "px");
  }
}

// monta os nós da vista: centro + anel 1 (ligações diretas) + anel 2 (2º grau)
function nxTMbuild(S, v) {
  const D = nxTMdata(), g = S.g, N = [], E = [], mob = S.mob, cap1 = mob ? 9 : 12, cap2 = mob ? 12 : 22, ax = g.ax;
  const at = (a, R) => [g.cx + Math.cos(a) * R * ax, g.cy + Math.sin(a) * R];
  if (v.k === "o") {
    const ws = [...ee].sort((a, b) => b.s - a.s), n = ws.length, Ro = g.R2 * 1.02;
    ws.forEach((w, j) => {
      const r = Ro * Math.sqrt((j + .5) / n), a = j * 2.39996 - Math.PI / 2, [x, y] = at(a, r);
      // Historical sample (evidence): spheres sized like the page galaxy, every bubble named.
      const ev = !!w.evidence, rWallet = ev ? Math.min(Ro * Math.sqrt(Math.PI / n) * .3, (14 + Math.min(8, 2 * w.evidence.length) + .18 * (w.s || 0)) * Ro / 330) : nxTMwalletRadius(w, 3.5, mob ? .22 : .3);
      const sub = ev ? nxTMwalletSubtitle(w) : "#" + (j + 1) + " · " + w.s.toFixed(1), named = j < 3 || (ev && n <= (mob ? 16 : 30));
      N.push({key: "w:" + w.id, k: "w", id: w.id, ring: 1, x, y, r: rWallet, j, lab: named ? w.a : "", sub: named ? sub : "", ov: 1});
    });
    return {N, E};
  }
  const AL = nxTML("ALLOC ", "FATIA "), TR = nxTML("TRADED", "NEGOCIADO");
  if (v.k === "w") {
    const w = D.W[v.id], hk = "w:" + w.id;
    N.push({key: hk, k: "w", id: w.id, ring: 0, x: g.cx, y: g.cy, r: g.hub});
    const L1 = (D.bW[w.id] || []).filter(l => D.T[l.t]).sort((a, b) => b.rv - a.rv).slice(0, cap1), n1 = L1.length;
    const seen = new Set([hk]), held = L1.filter(l => l.rc > .5).length, per = Math.max(1, Math.min(5, Math.floor(cap2 / Math.max(1, held))));
    let n2 = 0;
    L1.forEach((l, j) => {
      const t = D.T[l.t], a = -Math.PI / 2 + (j + .5) * 2 * Math.PI / n1, [x, y] = at(a, g.R1 * (n1 > 8 && j % 2 ? 1.08 : 1)), key = "t:" + t.id, h = l.rc > .5;
      seen.add(key);
      N.push({key, k: "t", id: t.id, ring: 1, x, y, r: h ? 7 + 11 * Math.sqrt(Math.min(100, Math.max(0, l.al)) / 100) : 5, a0: a, j, l, lab: t.sym, sub: h ? AL + Math.round(l.al) + "%" : "", sub2: TR});
      E.push({a: hk, b: key, h, wt: l.al, hub: 1});
    });
    N.filter(x => x.ring === 1 && x.l.rc > .5).forEach(p => {
      const os = (D.bT[p.id] || []).filter(o => o.w !== w.id && D.W[o.w]).sort((a, b) => D.W[b.w].s - D.W[a.w].s), kids = [];
      for (const o of os) { const key = "w:" + o.w; if (seen.has(key)) { E.push({a: key, b: p.key, h: o.rc > .5, x: 1}); continue; } if (kids.length >= per || n2 >= cap2) continue; seen.add(key); kids.push(o); n2++; }
      kids.forEach((o, q) => {
        const ww = D.W[o.w], sp = Math.min(.26, 2 * Math.PI / n1 / (kids.length + .6)), a = p.a0 + (q - (kids.length - 1) / 2) * sp, [x, y] = at(a, g.R2 * (q % 2 ? .93 : 1));
        N.push({key: "w:" + ww.id, k: "w", id: ww.id, ring: 2, x, y, r: nxTMwalletRadius(ww, 3, .16), par: p.key, a0: a, j: q, l: o, lab: ww.a, sub: nxTMwalletSubtitle(ww)});
        E.push({a: p.key, b: "w:" + ww.id, h: o.rc > .5});
      });
    });
    return {N, E};
  }
  const t = D.T[v.id], hk = "t:" + t.id;
  N.push({key: hk, k: "t", id: t.id, ring: 0, x: g.cx, y: g.cy, r: g.hub});
  const L1 = (D.bT[t.id] || []).filter(l => D.W[l.w]).sort((a, b) => (b.rc - a.rc) || (D.W[b.w].s - D.W[a.w].s)).slice(0, cap1), n1 = L1.length;
  const seen = new Set([hk]), per = Math.max(1, Math.min(8, Math.floor(cap2 / Math.max(1, n1)))), co = {};
  let n2 = 0;
  L1.forEach((l, j) => {
    const w = D.W[l.w], a = -Math.PI / 2 + (j + .5) * 2 * Math.PI / n1, [x, y] = at(a, g.R1 * (n1 > 8 && j % 2 ? 1.08 : 1)), key = "w:" + w.id, h = l.rc > .5;
    seen.add(key);
    N.push({key, k: "w", id: w.id, ring: 1, x, y, r: nxTMwalletRadius(w, 5, .36), a0: a, j, l, lab: w.a, sub: nxTMwalletSubtitle(w) + (h ? " · " + AL + Math.round(l.al) + "%" : ""), sub2: TR});
    E.push({a: hk, b: key, h, wt: l.al, hub: 1});
    (D.bW[w.id] || []).forEach(o => { if (o.t !== t.id && o.rc > .5 && D.T[o.t]) co[o.t] = (co[o.t] || 0) + 1; });
  });
  // o que mais essas wallets seguram (token segurado por 2+ delas ganha nome e destaque)
  N.filter(x => x.ring === 1).forEach(p => {
    const os = (D.bW[p.id] || []).filter(o => o.t !== t.id && o.rc > .5 && D.T[o.t]).sort((a, b) => (co[b.t] - co[a.t]) || (b.rv - a.rv)), kids = [];
    for (const o of os) { const key = "t:" + o.t; if (seen.has(key)) { E.push({a: p.key, b: key, h: !0, x: 1}); continue; } if (kids.length >= per || n2 >= cap2) continue; seen.add(key); kids.push(o); n2++; }
    kids.forEach((o, q) => {
      const tt = D.T[o.t], c = co[o.t] || 1, sp = Math.min(.3, 2 * Math.PI / n1 / (kids.length + .6)), a = p.a0 + (q - (kids.length - 1) / 2) * sp, [x, y] = at(a, g.R2 * (q % 2 ? .93 : 1));
      N.push({key: "t:" + tt.id, k: "t", id: tt.id, ring: 2, x, y, r: 3.5 + Math.min(6, c * 1.6), par: p.key, a0: a, j: q, co: c, l: o, lab: tt.sym, sub: c > 1 ? "×" + c : ""});
      E.push({a: p.key, b: "t:" + tt.id, h: !0});
    });
  });
  return {N, E};
}

// troca de vista: o que já está na tela desliza para o lugar novo, o que entra nasce do centro, o que sai some
function nxTMfocus(v, push) {
  const S = nxTMS; if (!S) return;
  S.view = v;
  if (push !== !1) { const k = S.trail.findIndex(x => x.k === v.k && x.id === v.id); v.k === "o" ? S.trail = [v] : k >= 0 ? S.trail.length = k + 1 : S.trail.push(v); }
  const {N, E} = nxTMbuild(S, v), now = performance.now(), old = S.nodes, nw = new Map(), hub = N.find(n => n.ring === 0);
  N.forEach(n => {
    const o = old.get(n.key);
    if (o && !(o.die && o.a < .15)) {
      Object.assign(o, {ring: n.ring, tx: n.x, ty: n.y, tr: n.r, ta: 1, lab: n.lab, sub: n.sub, l: n.l, co: n.co, par: n.par, a0: n.a0, ov: n.ov, j: n.j, die: 0, dl: 0});
      nw.set(n.key, o);
    } else {
      const hn = hub && (nw.get(hub.key) || old.get(hub.key)), p = n.par && (nw.get(n.par) || old.get(n.par)),
        s = n.ring === 0 ? (old.get(n.key) || n) : p || hn || {x: S.g.cx, y: S.g.cy};
      nw.set(n.key, Object.assign(n, {tx: n.x, ty: n.y, tr: n.r, ta: 1, x: s.x, y: s.y, r: 0, a: 0, t0: now,
        dl: n.ring === 2 ? 260 + n.j * 14 : n.ring === 1 ? (n.ov ? n.j * 9 : 70 + n.j * 30) : 0}));
    }
  });
  old.forEach((o, k) => { if (!nw.has(k)) { o.ta = 0; o.die = 1; o.tx = o.x + (o.x - S.g.cx) * .18; o.ty = o.y + (o.y - S.g.cy) * .18; nw.set(k, o); } });
  S.nodes = nw; S.edges = E; S.hover = null; S.adj = new Set(); S.tip.hidden = !0; S.cv.classList.remove("hand");
  nxTMui();
}

function nxTMhit(S, x, y) {
  let b = null, bd = 1e9;
  for (const n of S.nodes.values()) { if (n.die || n.a < .5) continue; const d = Math.hypot(n.x - x, n.y - y); if (d < Math.max(n.r + 7, 13) && d < bd) { bd = d; b = n; } }
  return b;
}
function nxTMhov(n) {
  const S = nxTMS; if (!S || S.hover === n) return;
  S.hover = n; S.adj = new Set();
  if (n) { S.edges.forEach(e => { e.a === n.key && S.adj.add(e.b); e.b === n.key && S.adj.add(e.a); }); nxTMsnd("tick"); }
  S.cv.classList.toggle("hand", !!n && n.ring !== 0);
  nxTMtip(n);
}
function nxTMtip(n) {
  const S = nxTMS, el = S.tip; if (!n || S.mob) { el.hidden = !0; return; }
  const D = nxTMdata(), L = nxTML, l = n.l, h = l && l.rc > .5;
  let html;
  if (n.k === "w") {
    const w = D.W[n.id];
    html = `<b>${nxTMesc(w.a)}</b>`;
    if (w.evidence) {
      const sales = w.evidence.filter(evidence => evidence.sale).length;
      html += `<span>${nxTMesc(nxTMwalletSubtitle(w))}</span><span>${L("OBSERVED SALES", "VENDAS OBSERVADAS")} · ${sales}</span><span>${nxResearchPerformanceLabel(true)} · ${nxResearchPerformance(w)}</span>`;
    } else {
      html += `<span>#${D.rk[w.id]} · SCORE ${w.s.toFixed(1)}${w.s >= 90 ? " · ELITE" : ""}</span><span>${L("BEST TRADE ", "MELHOR OPERAÇÃO ")}${w.win}×</span>`;
      if (l && S.view.k === "t" && n.ring === 1) html += `<span>${h ? L("HOLDS · ALLOC ", "SEGURA · FATIA ") + Math.round(l.al) + "%" : L("TRADED", "NEGOCIOU")}${l.hl >= 0 ? " · " + L("IN ", "ENTROU ") + nxTMh(l.hl) + L(" AFTER LAUNCH", " APÓS O LANÇAMENTO") : ""}</span>`;
    }
  } else {
    const t = D.T[n.id], c = (D.bT[t.id] || []).length;
    if (t.sig === "HISTORICAL") {
      html = `<b>${nxTMesc(t.sym)}</b><span>${nxResearchPerformanceLabel()} · ${nxResearchPerformance(t)}</span><span>${nxResearchRiskLabel(t)} · ${nxResearchRiskValue(t)}</span><span>${L("BUYERS IN SAMPLE", "COMPRADORES NA AMOSTRA")} · ${c}</span>`;
    } else {
      html = `<b>${nxTMesc(t.sym)}</b><span>SCORE ${t.s.toFixed(1)} · ${nxTMw(t.sig)}</span><span>LIQ ${t.liq > 0 ? nxTM$(t.liq) : "—"} · ${c} ${L(c === 1 ? "WALLET" : "WALLETS", c === 1 ? "CARTEIRA" : "CARTEIRAS")}</span>`;
      if (l && S.view.k === "w" && n.ring === 1) html += `<span>${h ? L("HELD · ALLOC ", "SEGURA · FATIA ") + Math.round(l.al) + "%" : L("TRADED", "NEGOCIADO")}${l.hl >= 0 ? " · " + L("IN ", "ENTROU ") + nxTMh(l.hl) + L(" AFTER LAUNCH", " APÓS O LANÇAMENTO") : ""}</span>`;
      if (n.co > 1) html += `<span>${L("HELD BY ", "SEGURADO POR ")}${n.co}${L(" OF THESE WALLETS", " DESTAS CARTEIRAS")}</span>`;
    }
  }
  if (n.ring !== 0) html += `<em>${L("CLICK · MANDY EXPLAINS IT", "CLIQUE · A MANDY EXPLICA")}</em>`;
  el.innerHTML = html; el.hidden = !1;
  const right = n.x + n.r + 16 + 240 < S.W;
  el.style.left = (right ? n.x + n.r + 16 : Math.max(4, n.x - n.r - 16 - el.offsetWidth)) + "px";
  el.style.top = Math.max(4, Math.min(S.H - el.offsetHeight - 4, n.y - el.offsetHeight / 2)) + "px";
}

function nxTMact(n) {
  if (n.ring === 0) { nxTMsnd("metal"); n.r *= 1.18; return; }
  nxTMopen(n.k, n.id, !0);
}
function nxTMback() {
  const S = nxTMS; if (!S) return;
  if (S.trail.length > 1) S.trail.pop(); else if (S.view.k === "o") return nxTMclose();
  const v = S.trail[S.trail.length - 1] || {k: "o", id: ""};
  if (!S.trail.length) S.trail.push(v);
  nxTMsnd("rev"); nxTMfocus(v, !1); nxTMask(v);
}

// pergunta à Mandy sobre a bolha (a resposta aparece na conversa, no painel da direita e na voz dela)
function nxTMask(v) {
  const S = nxTMS; if (!S || v.k === "o") return;
  const D = nxTMdata();
  S.askq = v.k === "w" ? nxTML("wallet ", "carteira ") + D.rk[v.id] : D.T[v.id].sym;
  nxTMsendQ(0);
}
function nxTMsendQ(n) {
  const S = nxTMS, q = S && S.askq; if (!q || !S.on) return;
  const last = () => { const a = document.querySelectorAll("#mtl .mt-turn"); return a[a.length - 1]; }, b = last();
  try { Ht.send(q); } catch (e) {}
  setTimeout(() => { if (S.askq !== q) return; if (last() === b && n < 14) setTimeout(() => nxTMsendQ(n + 1), 280); else S.askq = ""; }, 40);
}

// chamado depois de cada resposta da Mandy: o mapa acompanha a conversa
function nxTMctx(turn, n) {
  if (!n) return;
  const S = nxTMS, q = ((turn && turn.querySelector(".mt-q") || {}).textContent || "").replace(/^\s*(YOU|VOCÊ)\s*/i, "");
  let v = null;
  if (n.k === "token" && n.t) v = {k: "t", id: n.t.id};
  else if (n.k === "wallet" && n.w) v = {k: "w", id: n.w.id};
  else if (n.k === "cmp" && n.a) v = {k: "t", id: n.a.id};
  else if (n.k === "wallets") v = {k: "o", id: ""};
  if (S && S.on) {
    if (v && !(S.view.k === v.k && S.view.id === v.id)) { nxTMsnd("swoosh"); nxTMfocus(v); }
    nxTMcap(turn);
  } else if (/\b(maps?|mapa|bolhas?|bubbles?|esferas?|spheres?|gal[aá]xia|galaxy|graph|gr[aá]fico)\b/i.test(q)) {
    setTimeout(() => nxTMopen(v ? v.k : "o", v ? v.id : ""), 700);
  }
}
function nxTMcap(turn) {
  const S = nxTMS; if (!S) return;
  const t = turn || [...document.querySelectorAll("#mtl .mt-turn")].pop(), a = t && t.querySelector(".mt-a");
  const put = () => { S.cap.textContent = a ? a.textContent.trim() : ""; };
  put(); setTimeout(put, 120); setTimeout(put, 1400);
}

function nxTMui() {
  const S = nxTMS, D = nxTMdata(), L = nxTML, v = S.view;
  const tr = S.trail.filter(x => x.k !== "o"), items = [{k: "o", id: ""}, ...tr.slice(-3)];
  S.crumbs.innerHTML = items.map((x, j) => {
    const lab = x.k === "o" ? L("TOP WALLETS", "TOP CARTEIRAS") : x.k === "w" ? D.W[x.id].a : D.T[x.id].sym, on = x.k === v.k && x.id === v.id;
    return (j === 1 && tr.length > 3 ? "<i>…</i>" : "") + `<button type="button" data-k="${x.k}" data-id="${nxTMesc(x.id)}"${on ? ' class="on" aria-current="true"' : ""}>${nxTMesc(lab)}</button>`;
  }).join("<i>›</i>");
  S.crumbs.setAttribute("aria-label", L("Map path", "Caminho no mapa"));
  S.hint.textContent = L("TAP A BUBBLE AND I'LL EXPLAIN IT", "TOQUE NUMA BOLHA E EU EXPLICO");
  const bk = S.root.querySelector('[data-a="back"]'), fu = S.root.querySelector('[data-a="full"]'), cl = S.root.querySelector('[data-a="close"]');
  bk.textContent = "‹ " + L("BACK", "VOLTAR"); bk.disabled = v.k === "o" && S.trail.length < 2;
  fu.textContent = S.mob ? "↗" : L("FULL GRAPH ↗", "GRÁFICO COMPLETO ↗"); fu.title = L("Open in the full graph", "Abrir no gráfico completo");
  cl.setAttribute("aria-label", L("Close map", "Fechar mapa"));
  const networkLegend = L("BLUE = BASE · GREEN = ROBINHOOD", "AZUL = BASE · VERDE = ROBINHOOD");
  const historyLegend = (v.k === "o" ? L("SIZE = VERIFIED BUYS", "TAMANHO = COMPRAS VERIFICADAS")
    : L("DASHED = VERIFIED BUY", "TRACEJADO = COMPRA VERIFICADA")) + " · " + networkLegend;
  S.leg.textContent = D.historical ? historyLegend
    : v.k === "o" ? L("● SIZE = NEXORA SCORE · BLUE = ELITE (≥90) · SILVER = TOP 50", "● TAMANHO = NEXORA SCORE · AZUL = ELITE (≥90) · PRATA = TOP 50")
    : v.k === "w" ? L("● SIZE = ALLOCATION · GOLD LINE = HOLDING ≥ $20 · DASHED = TRADED · OUTER RING = OTHER WALLETS IN THOSE TOKENS", "● TAMANHO = FATIA · DOURADA = SEGURA ≥ $20 · TRACEJADA = NEGOCIOU · ANEL EXTERNO = OUTRAS CARTEIRAS NOS TOKENS")
    : L("● SIZE = WALLET SCORE · GOLD LINE = HOLDING ≥ $20 · DASHED = TRADED · OUTER RING = WHAT ELSE THEY HOLD", "● TAMANHO = SCORE DA CARTEIRA · DOURADA = SEGURA ≥ $20 · TRACEJADA = NEGOCIOU · ANEL EXTERNO = O QUE MAIS SEGURAM");
  const ring = [...S.nodes.values()].filter(n => n.ring === 1 && !n.die).slice(0, 14);
  const name = v.k === "o" ? (D.historical ? L(`${ee.length} wallets under observation`, `${ee.length} carteiras em observação`) :
    L("top 50 smart wallets", "top 50 carteiras inteligentes")) : v.k === "w" ? D.W[v.id].a : D.T[v.id].sym;
  const relations = v.k === "o" ? "" : " · " + (v.k === "w" ? (D.bW[v.id] || []).length : (D.bT[v.id] || []).length) + L(" connections", " conexões");
  S.cv.setAttribute("aria-label", L("Bubble map: ", "Mapa de bolhas: ") + name + relations);
  S.sr.innerHTML = ring.map(n => `<button type="button" data-k="${n.k}" data-id="${n.id}">${nxTMesc(L("Open ", "Abrir ") + (n.k === "w" ? D.W[n.id].a : D.T[n.id].sym))}</button>`).join("");
}

function nxTMopen(k, id, ask) {
  const S = nxTMinit(); if (!S || !Ht.open) return;
  const D = nxTMdata();
  if (k === "w" && !D.W[id] || k === "t" && !D.T[id] || k !== "w" && k !== "t") { k = "o"; id = ""; }
  const v = {k, id: id || ""};
  if (!S.on) {
    S.on = !0; S.trail = []; S.nodes = new Map(); S.rm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    S.root.hidden = !1; if (innerWidth < 860) S.mt.scrollTop = 0; S.mt.classList.add("nxm"); nxTMgeo(S);
    requestAnimationFrame(() => S.root.classList.add("on"));
    S.rlUntil = performance.now() + 1300; nxTMcap();
  }
  if (S.view.k !== v.k || S.view.id !== v.id || !S.nodes.size) nxTMsnd("swoosh");
  nxTMfocus(v);
  ask && nxTMask(v);
  nxTMkick();
}
function nxTMclose(quick) {
  const S = nxTMS; if (!S || !S.on) return;
  S.on = !1; S.askq = ""; S.mt.classList.remove("nxm"); S.root.classList.remove("on"); S.tip.hidden = !0;
  S.rlUntil = performance.now() + 1300; quick || nxTMsnd("rev"); nxTMkick();
}
function nxTMkick() { const S = nxTMS; if (S && !S.raf) { S.lt = 0; S.raf = requestAnimationFrame(nxTMloop); } }

function nxTMloop(now) {
  const S = nxTMS; S.raf = 0;
  if (S.on && !Ht.open) { S.on = !1; S.mt.classList.remove("nxm"); S.root.classList.remove("on"); S.prog = 0; S.root.hidden = !0; return; }
  const dt = Math.min(.05, S.lt ? (now - S.lt) / 1e3 : .016); S.lt = now;
  S.prog += ((S.on ? 1 : 0) - S.prog) * Math.min(1, dt * 4);
  if (now < S.rlUntil) try { Ht.rl(); } catch (e) {}
  if (!S.on && S.prog < .02 && now > S.rlUntil) { S.root.hidden = !0; S.ctx.clearRect(0, 0, S.W, S.H); return; }
  S.acc = (S.acc || 0) + dt;
  if (!(S.lite && (S.fr = (S.fr | 0) + 1) % 2)) { nxTMstep(S, S.acc, now); S.acc = 0; nxTMdraw(S, now); }
  S.raf = requestAnimationFrame(nxTMloop);
}
function nxTMstep(S, dt, now) {
  const k = S.rm ? 1 : 1 - Math.exp(-dt * 6.5), ka = Math.min(1, k * 1.5);
  S.nodes.forEach((n, key) => {
    if (n.dl && now - n.t0 < n.dl) return;
    n.x += (n.tx - n.x) * k; n.y += (n.ty - n.y) * k; n.r += (n.tr - n.r) * k; n.a += (n.ta - n.a) * ka;
    if (n.die && n.a < .02) S.nodes.delete(key);
  });
}

function nxTMtxt(c, s, x, y, al, col, a) { c.globalAlpha = a; c.textAlign = al; c.fillStyle = col; c.fillText(s, x, y); c.globalAlpha = 1; }
function nxTMdraw(S, now) {
  const c = S.ctx, g = S.g, t = now / 1e3, hk = S.hover && S.hover.key, D = nxTMdata(), lite = S.lite;
  c.clearRect(0, 0, S.W, S.H);
  c.globalAlpha = 1;
  const hub = [...S.nodes.values()].find(n => n.ring === 0 && !n.die);
  // anéis-guia
  if (S.view.k !== "o") {
    c.save(); c.translate(g.cx, g.cy); c.scale(g.ax, 1); c.setLineDash([2, 7]); c.lineDashOffset = -t * 6;
    c.strokeStyle = `rgba(143,163,255,${(.11 * S.prog).toFixed(3)})`; c.lineWidth = 1;
    for (const R of [g.R1, g.R2]) { c.beginPath(); c.arc(0, 0, R, 0, 7); c.stroke(); }
    c.restore(); c.setLineDash([]);
  }
  // ligações
  for (const e of S.edges) {
    const A = S.nodes.get(e.a), B = S.nodes.get(e.b); if (!A || !B) continue;
    let al = Math.min(A.a, B.a); if (al < .02) continue;
    const on = hk && (e.a === hk || e.b === hk); al *= hk ? (on ? 1.7 : .35) : 1;
    const base = e.x ? .1 : e.hub ? (e.h ? .55 : .34) : .24;
    c.lineWidth = e.hub && e.h ? 1 + Math.min(3, (e.wt || 0) / 18) : 1;
    c.strokeStyle = e.h ? `rgba(255,214,166,${Math.min(1, base * al).toFixed(3)})` : `rgba(143,163,255,${Math.min(1, base * al).toFixed(3)})`;
    c.setLineDash(e.h ? [] : [3, 5]);
    c.beginPath(); c.moveTo(A.x, A.y); c.lineTo(B.x, B.y); c.stroke();
  }
  c.setLineDash([]);
  // fluxo: pontos dourados correndo das posições seguradas até o centro
  if (!lite && !S.rm && hub) for (const e of S.edges) {
    if (!e.hub || !e.h) continue;
    const A = S.nodes.get(e.a), B = S.nodes.get(e.b); if (!A || !B) continue;
    const al = Math.min(A.a, B.a); if (al < .3) continue;
    const ph = (t * .4 + (e.b.charCodeAt(e.b.length - 1) * .137 + e.b.length * .071)) % 1, x = B.x + (A.x - B.x) * ph, y = B.y + (A.y - B.y) * ph;
    c.fillStyle = `rgba(255,226,190,${(.85 * al * Math.sin(ph * Math.PI)).toFixed(3)})`; c.beginPath(); c.arc(x, y, 1.7, 0, 7); c.fill();
  }
  // bolhas: anel 2, anel 1 e o centro por cima
  const ns = [...S.nodes.values()].sort((a, b) => b.ring - a.ring || a.r - b.r);
  for (const n of ns) {
    if (n.a < .02 || n.r < .4) continue;
    const w = n.k === "w" ? D.W[n.id] : null, tk = n.k === "t" ? D.T[n.id] : null, hov = n.key === hk;
    const dim = hk && !hov && !S.adj.has(n.key) ? .38 : 1, r = n.r * (hov ? 1.15 : 1) * (n.ring === 0 ? 1 + .03 * Math.sin(t * 2.2) : 1);
    const blue = w && (w.evidence ? w.net === "base" : w.s >= 90);
    const green = w && w.evidence && w.net === "robinhood";
    const spr = w ? (green ? S.spr.wR : blue ? S.spr.wE : S.spr.wS) : (n.l && !(n.l.rc > .5) && n.ring === 1 ? S.spr.tT : S.spr.tH);
    c.globalAlpha = n.a * dim;
    if (!lite && (n.ring === 0 || hov || n.co > 1)) { const gs = w ? (green ? S.spr.gR : S.spr.gB) : S.spr.gW, q = r * (n.ring === 0 ? 3.2 : 2.6); c.drawImage(gs, n.x - q, n.y - q, 2 * q, 2 * q); }
    c.drawImage(spr, n.x - r, n.y - r, 2 * r, 2 * r);
    if (n.ring === 0) {
      c.strokeStyle = w ? "rgba(200,214,255,.75)" : "rgba(255,216,172,.85)"; c.lineWidth = 1.3;
      for (const [a0, l0] of [[t * .8, 1.6], [t * .8 + Math.PI, 1.1]]) { c.beginPath(); c.arc(n.x, n.y, r + 7, a0, a0 + l0); c.stroke(); }
    }
    if (tk && tk.sig === "BULLISH" && n.ring < 2) { c.fillStyle = "#b6f36a"; c.beginPath(); c.arc(n.x + r * .72, n.y - r * .72, Math.max(2, r * .16), 0, 7); c.fill(); }
    c.globalAlpha = 1;
  }
  // rótulos (para fora do centro, para não cobrir as ligações)
  c.textBaseline = "alphabetic"; c.save(); c.shadowColor = "rgba(2,3,8,.95)"; c.shadowBlur = lite ? 0 : 5;
  for (const n of S.nodes.values()) {
    if (n.a < .25) continue;
    const hov = n.key === hk, dim = hk && !hov && !S.adj.has(n.key) ? .35 : 1;
    if (n.ring === 0) {
      const tk = n.k === "t" ? D.T[n.id] : null, w = n.k === "w" ? D.W[n.id] : null, s = tk ? tk.sym : "#" + D.rk[w.id];
      let fs = Math.min(n.r * .62, 22); c.font = `500 ${fs}px ${S.f1}`;
      while (c.measureText(s).width > n.r * 1.72 && fs > 8) { fs -= 1; c.font = `500 ${fs}px ${S.f1}`; }
      nxTMtxt(c, s, n.x, n.y + fs * .36, "center", "#fff", n.a);
      c.font = `400 10px ${S.f2}`;
      const sub = tk ? (tk.sig === "HISTORICAL" ? nxResearchRiskLabel(tk) + " · " + nxResearchRiskValue(tk) : "SCORE " + tk.s.toFixed(1) + " · " + nxTMw(tk.sig)) :
        w.a + " · " + nxTMwalletSubtitle(w);
      nxTMtxt(c, sub, n.x, n.y + n.r + 22, "center", tk ? "rgba(255,216,172,.95)" : "rgba(201,212,255,.95)", n.a);
      continue;
    }
    const show = n.ov ? n.lab : n.ring === 1 || n.co > 1 || hov;
    if (!show || !n.lab) continue;
    let ux, uy;
    { const dx = (n.x - g.cx) / g.ax, dy = n.y - g.cy, d = Math.hypot(dx, dy) || 1; ux = dx / d; uy = dy / d; }
    const al = Math.abs(ux) < .38 ? "center" : ux > 0 ? "left" : "right", gap = n.r + 7;
    let ox = n.x + ux * gap, oy = n.y + uy * gap;
    const fs = S.mob ? 10.5 : 12, up = uy < -.38;
    if (al === "center") oy += up ? -4 : fs + 2; else oy += 4;
    c.font = `500 ${fs}px ${S.f1}`;
    const subY = up ? oy - fs - 1 : oy + 11;
    nxTMtxt(c, n.lab, ox, oy, al, n.co > 1 ? "#ffe2bf" : "#e9eeff", n.a * dim);
    const sb = n.sub || (hov ? n.sub2 : "");
    if (sb) { c.font = `400 9px ${S.f2}`; nxTMtxt(c, sb, ox, subY, al, "rgba(170,186,230,.9)", n.a * dim); }
  }
  c.restore();
  // anel do retrato da Mandy (reage quando ela fala)
  const b = S.bust && S.bust.getBoundingClientRect();
  if (b && b.height > 0) {
    const x = b.left + .5 * b.width - S.x0, y = b.top + .2 * b.height - S.y0, r = .2 * b.height, talk = S.mt.classList.contains("talk");
    c.save(); c.globalAlpha = S.prog;
    if (!lite) { const gr = c.createRadialGradient(x, y, r * .5, x, y, r * 2); gr.addColorStop(0, "rgba(79,109,255,.32)"); gr.addColorStop(1, "rgba(79,109,255,0)"); c.fillStyle = gr; c.fillRect(x - 2 * r, y - 2 * r, 4 * r, 4 * r); }
    c.strokeStyle = "rgba(200,214,255,.5)"; c.lineWidth = 1.2; c.beginPath(); c.arc(x, y, r + 3, 0, 7); c.stroke();
    c.strokeStyle = "rgba(210,222,255,.62)";
    for (let j = 0; j < 2; j++) { const a = t * (j ? -.5 : .35) + j * 2; c.beginPath(); c.arc(x, y, r + 9 + j * 5, a, a + .9); c.stroke(); }
    const P2 = new Path2D();
    for (let s = 0; s < 48; s++) {
      const a = s / 48 * Math.PI * 2, amp = talk ? (.5 * Math.sin(11 * t + .9 * s) + .5) * (.5 * Math.sin(3.7 * t + .31 * s) + .5) * 9 : 0, r0 = r + 20, r1 = r0 + (s % 6 ? 2 : 5) + amp;
      P2.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0); P2.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1);
    }
    c.strokeStyle = "rgba(200,214,255,.34)"; c.lineWidth = 1; c.stroke(P2);
    c.restore();
  }
}
