// The address of each page (24/12/2026, the owner: "tudo está com nexorapons.app, está faltando /... o ideal seria mostrar
// nexorapons.app/$name, nome do token, e isso vale pra tudo no site"). Part 1: the tokens of the site, at /$ovrd.
//  - A token opened = its address in the bar; the address opened = the token, without the logo of the site before it.
//  - The view always comes from the address, so back and forward of the browser work (before, back left the site).
//  - The old #token-t1 was the place of the token in the list of that day: another list, another token. A name never moves:
//    data/nexora_names.json keeps which contract each name belongs to (scripts/addresses.py), and another token with the same
//    name gets the end of its contract, /$nodal-3f9a.
//  - The server gives the site at any address of one word (vercel.json): /ovrd and /OVRD become /$ovrd.
// Part 2: the tokens scanned in the queue ("escaneei um token, o ideal seria mostrar nexorapons.app/$name"). The screen of an analysis
// (and the answer about a token, in Mandy's terminal) has the address of its token, on top of the page: back closes it. By the link:
// a token of the site opens its page; one that was only scanned opens its analysis, live or finished (api/_scan_names.cjs); an old
// one, or a contract nobody scanned (/0x…), offers the scan.
// Part 3: the wallets, at /wallet/0x… (the old #wallet-w1 was also a place in a list), and the map of the dev's wallet of a token, at
// /$name/dev, on top of the page, of an analysis or of the terminal. By the link, the map waits for the lists of the server.
// The other pages keep the # they had until their part. nxAdDbg() for tests.
const nxAd = {ttl: (document.querySelector('meta[name="nx-t"]') || {}).content || document.title, of: null, n: 0, last: null, app: 0, say: undefined, want: "", y: 0, href: "", term: null, find: null, t: 0, dev: "", ask: null};
const nxAdClean = v => String(v || "").split("·")[0].toLowerCase().replace(/[^\p{L}\p{N}_]+/gu, "-").replace(/^[-_]+|[-_]+$/g, "");
const nxAdBase = sym => nxAdClean(sym).slice(0, 24) || "token";
// name of the address -> token. Tokens that came live, after the build, get theirs here, by the same rule as addresses.py
function nxAdMap() {
  if (nxAd.of && nxAd.n === te.length) return nxAd.of;
  const of = nxAd.of = new Map(), gone = nxV3.ad || {}, own = Object.fromEntries(Object.entries(gone).map(([k, a]) => [a, k]));      // the names of the tokens that are not in this build
  nxAd.n = te.length;
  for (const t of te) if (t.sl) of.set(t.sl, t);
  for (const t of te) {
    if (t.sl) continue;
    const b = nxAdBase(t.sym), free = s => !of.has(s) && !gone[s];
    t.sl = own[t.full] || [b, b + "-" + t.full.slice(-4), b + "-" + t.full.slice(2, 6), b + "-" + t.full.slice(2)].find(free);
    of.set(t.sl, t);
  }
  return of;
}
// the same wallet can be on the map twice, once per network: the one of the Base says so
const nxAdTwin = w => w.net === "base" && ee.some(o => o !== w && o.net !== "base" && o.full.toLowerCase() === w.full.toLowerCase());
const nxAdKey = (view, id) => view === "token" && se[id] ? (nxAdMap(), "/$" + encodeURIComponent(se[id].sl)) : view === "wallet" && ae[id] ? "/wallet/" + ae[id].full.toLowerCase() + (nxAdTwin(ae[id]) ? "-base" : "") : view === "tokens" ? "/#top-tokens" : "/";
const nxAdCA = /^0x[0-9a-f]{40}$/;
const nxAdNow = () => nxAdKey(ut.view, ut.id);
// {view, id} = a page of the site; {want} = a name (or a contract) that is not on it, or not yet; dev = with the map of the dev; null = the
// address of something else
function nxAdAt(path = location.pathname, hash = location.hash) {
  let m, p = path;
  try { p = decodeURIComponent(path); } catch (e) {}
  if (p === "/" || p === "/index.html") {
    if (!hash || hash === "#" || hash === "#top-wallets") return {view: "wallets", id: null};
    if (hash === "#top-tokens" || hash === "#rejected-tokens") return {view: "tokens", id: null};
    if (/^#wallet-\w+$/.test(hash)) return {view: "wallets", id: null};      // a place in an old list says nothing
    // the old link of a token: the ones that came live carry the start of the contract; a place in an old list says nothing
    if (m = /^#token-(\w+)$/.exec(hash)) { const t = /^tk/.test(m[1]) && te.find(t => t.full.slice(2, 10) === m[1].slice(2)); return t ? {view: "token", id: t.id} : {view: "tokens", id: null}; }
    return null;
  }
  if (/^\/wallet\//i.test(p)) {
    if (!(m = /^\/wallet\/(0x[0-9a-f]{40})(-base)?\/?$/i.exec(p))) return {view: "wallets", id: null};
    const a = m[1].toLowerCase(), all = ee.filter(w => w.full.toLowerCase() === a), w = all.find(w => (w.net === "base") === !!m[2]) || all[0];
    return w ? {view: "wallet", id: w.id} : {want: a, kind: "wallet"};
  }
  if (m = /^(\/[^/]{1,80})\/dev\/?$/i.exec(p)) { const at = nxAdAt(encodeURI(m[1]), ""); return at && (at.want || at.view === "token") ? {...at, dev: 1} : at; }
  m = /^\/([^/]{1,80})\/?$/.exec(p);
  if (!m || /^mandyfiles$/i.test(m[1])) return null;
  const s = nxAdClean(m[1]) || "token", of = nxAdMap(), k = s.lastIndexOf("-"), end = s.slice(k + 1);
  if (nxAdCA.test(s)) {
    const t = te.find(t => t.full === s), w = !t && ee.find(w => String(w.full).toLowerCase() === s);
    return t ? {view: "token", id: t.id} : w ? {view: "wallet", id: w.id} : {want: s};
  }
  // /$ovrd-86c4 (the end of the contract) always opens that contract, also when the token does not need it
  const t = of.get(s) || k > 0 && te.find(t => nxAdBase(t.sym) === s.slice(0, k) && (t.full.endsWith(end) || t.full.startsWith("0x" + end)) && end.length >= 4);
  return t ? {view: "token", id: t.id} : {want: s};
}
const nxAdHref = a => { const i = a.indexOf("#"); return nxAdAt(i < 0 ? a : a.slice(0, i), i < 0 ? "" : a.slice(i)); };
const nxAdShort = a => a.slice(0, 6) + "…" + a.slice(-4);
const nxAdTitle = () => {
  const j = nxAdScanOf(), d = nxAdDevOf();
  document.title = d ? `${d.sym.split("·")[0]} · ${nxV3T("DEV WALLET", "CARTEIRA DO DEV")} · NEXORA` : j && j.address ? `${j.symbol ? "$" + String(j.symbol).replace(/^\$/, "") : nxAdShort(j.address)} · NEXORA` : ut.view === "token" && se[ut.id] ? `${se[ut.id].sym} · NEXORA` : ut.view === "wallet" && ae[ut.id] ? `${nxAdShort(ae[ut.id].full)} · NEXORA` : nxAd.ttl;
};
const nxAdSet = (how, state, to) => { try { history[how](state, "", to); } catch (e) {} nxAd.last = history.state; nxAd.href = to; };
// after every change of view (V): the address follows. A step of the browser, unless the bar is already there
function nxAdView() {
  const to = nxAdNow(), s = history.state || {};
  if (typeof nxMf !== "undefined" && nxMf.on) return void (nxMf.home = to);       // the MANDY FILES has its own address on top
  if ((s.q || s.d) && s.b === to) return nxAdTitle();       // the page under an analysis was only drawn again
  const at = nxAdAt(), same = !s.q && !s.d && at && at.view === ut.view && at.id === ut.id;
  nxAd.want = ""; nxAdNote();
  // from the analysis of a token to its own page: one address, one step
  if (s.q && location.pathname === to) return nxAdSet("replaceState", {nx: 1, st: ut.stack.map(x => nxAdKey(x.view, x.id))}, to), nxAdTitle();
  if (!same) {
    // the page left behind keeps where it was; the new one knows the way of the BACK button, by address
    try { history.scrollRestoration = "manual"; history.replaceState({...history.state, y: nxAd.y}, ""); } catch (e) {}
    nxAdSet("pushState", {nx: 1, st: ut.stack.map(x => nxAdKey(x.view, x.id))}, to);
  } else if (location.pathname + location.hash !== to) nxAdSet("replaceState", history.state, to);
  nxAdTitle();
}
// the BACK button of the page: when the step behind is the same one, it is the back of the browser
function nxAdBack(say) {
  const s = history.state, b = ut.stack[ut.stack.length - 1];
  if (!s || !s.nx || !b || s.st[s.st.length - 1] !== nxAdKey(b.view, b.id) || nxAdNow() !== location.pathname + location.hash) return false;
  nxAd.app = 1; nxAd.say = say;
  history.back();
  return true;
}
// a window over the page without an address of its own: how to close it, when there is one open
function nxAdCover(q, d) {
  const on = id => { const e = document.getElementById(id); return e && e.classList.contains("on"); };
  if (on("nxtr") && typeof nxTrX === "function") return nxTrX;
  if (on("nxfo") && typeof nxFoX === "function") return nxFoX;
  if (self.NXPR && NXPR.open && NXPR.close) return NXPR.close;
  if (d) return null;                             // the map of the dev, or an analysis, has the address left behind or the one ahead: nxAdPop
  if (nxAdDevOf()) return nxDvClose;
  if (q) return null;
  if (self.NXSC && NXSC.open) return NXSC.closeQ;
  if (typeof NXFM !== "undefined" && NXFM.on) return nxfmClose;
  if (typeof NXRT !== "undefined" && NXRT.mode === "con") return nxrtClose;
  return Ht.open ? Ht.hide : null;
}
function nxAdPop() {
  const app = nxAd.app, say = nxAd.say, l = nxAd.last || {}, st = history.state || {};
  nxAd.app = 0; nxAd.say = undefined;
  if (Tt || typeof nxMf !== "undefined" && nxMf.on) return;
  if (app === 2) { nxAd.last = history.state; nxAdView(); return nxAdScan(); }      // the analysis was closed by its own button
  const at = nxAdAt(), close = !app && (at || st.q) && nxAdCover(l.q || st.q && !nxAdCA.test(st.q), l.d || st.d);
  if (close) {                                    // back closes the window and the page stays where it was
    const to = l.q || l.d ? nxAd.href : nxAdNow(), s = nxAd.last;
    nxAdSet("pushState", s, to);
    close();
    return nxAdSet("replaceState", s, to);           // some of them clean the address when they close
  }
  nxAd.last = history.state;
  nxAd.dev = "";
  if (l.d && nxAdDevOf()) nxDvClose();
  if (l.q && !st.q) nxAdScanOff(l);
  if (st.d) {                                     // forward to the map of a dev: the page and the analysis under it, then the map
    const on = nxAdHref(st.b || "/");
    if (on && on.view) nxAdTo(on, st, 0);
    if (st.q && !nxAdCA.test(st.q) && !nxAdSame(st.q)) NXSC.openQ(st.q);
    nxAd.dev = st.d;
    return nxAdDevGo(st.q);
  }
  if (st.q) {
    if (nxAdSame(st.q)) return nxAdTitle();        // it never closed: only the map over it did
    if (!(nxAdCA.test(st.q) && at && at.view)) return nxAdScanGo(st);
    nxAdOwn(st);                                  // Mandy was talking about a token of the site: its page
  }
  if (!at) return;
  if (at.want) return nxAdAsk(at.want, at);
  nxAdTo(at, st, app, say);
}
const nxAdOwn = st => nxAdSet("replaceState", {nx: 1, st: [...(st.st || []), st.b || "/"]}, location.pathname);
function nxAdTo(at, st, app, say) {
  if (at.view === ut.view && at.id === ut.id) return nxAdTitle();
  ut.stack = (st.st || []).map(nxAdHref).filter(a => a && a.view);
  ut.view = at.view; ut.id = at.id;
  if (dt(at.view)) ut.list = at.view;
  if (at.view === "wallet") ut.sel = at.id;
  i("rev"); C(null); V(!!app, say);
  if (app) return ht();
  const go = () => scrollTo({top: st.y || 0, behavior: "instant"});
  go(); requestAnimationFrame(go);
}
// ---- the analysis of a token (part 2). Its step of the browser: {q: the job (or the contract), b: the address of the page under it,
// p: that page is the step before, l: it was opened from the list of the queue}
// what is on the screen now: a job, null, or "wait" while its contract is not known yet
function nxAdScanOf() {
  if (self.NXSC && NXSC.open && NXSC.sel) return NXSC.now() || "wait";
  return Ht.open && nxAd.term || null;
}
const nxAdSame = q => { const j = nxAdScanOf(); return !!j && j !== "wait" && (j.id || j.address) === q; };
const nxAdDevOf = () => typeof nxDv !== "undefined" && nxDv.on && nxDv.t || null;
function nxAdScanKey(j) {
  const a = String(j.address).toLowerCase(), gone = nxV3.ad || {}, t = j.kind !== "wallet" && te.find(t => t.full === a);
  if (t) return nxAdKey("token", t.id);
  if (j.kind === "wallet") return j.wid && ae[j.wid] ? nxAdKey("wallet", j.wid) : "/wallet/" + a;
  const of = nxAdMap(), own = Object.keys(gone).find(k => gone[k] === a);
  let s = own || j.sl || (j.symbol ? nxAdBase(j.symbol) : "");
  if (!own && s && (of.has(s) || gone[s])) s = nxAdBase(j.symbol) + "-" + a.slice(-4);      // that name belongs to a token of the site
  return s ? "/$" + encodeURIComponent(s) : "/" + a;
}
// called by the queue and by the terminal after every change of what they show
const nxAdScan = self.nxAdScan = () => { clearTimeout(nxAd.t); nxAd.t = setTimeout(nxAdScanSet); };
function nxAdScanSet() {
  if (Tt || typeof nxMf !== "undefined" && nxMf.on) return;
  const j = nxAdScanOf(), s = history.state || {}, page = nxAdNow(), d = nxAdDevOf();
  if (d) {                                        // {d: the contract}, on top of what had the address before
    const to = nxAdScanKey({address: d.full, symbol: d.sym}) + "/dev";
    nxAd.dev = "";
    if (!s.d) {
      try { history.replaceState({...history.state, y: scrollY}, "", /^#(fila|queue)$/.test(location.hash) ? page : location.href); } catch (e) {}
      nxAdSet("pushState", {nx: 1, st: s.st || [], q: s.q, l: s.l, b: page, p: 1, d: d.full}, to);
    } else if (s.d !== d.full || location.pathname !== to) nxAdSet("replaceState", {...s, d: d.full}, to);      // from one map to another
    return nxAdTitle();
  }
  if (s.d) {
    if (nxAd.dev) return;                         // it is on its way
    if (s.p) { nxAd.app = 2; return history.back(); }
    return nxAdSet("replaceState", {nx: 1, st: s.st || [], y: s.y}, s.b || page), nxAdTitle();
  }
  if (j === "wait") return;
  if (!j) {
    if (!s.q) return;
    if (s.p) { nxAd.app = 2; return history.back(); }
    nxAdSet("replaceState", {nx: 1, st: s.st || [], y: s.y}, s.b || page);
    return nxAdTitle();
  }
  const to = nxAdScanKey(j), q = j.id || j.address, l = self.NXSC && NXSC.open && NXSC.list ? 1 : 0;
  if (s.q) { if (s.q !== q || location.pathname !== to) nxAdSet("replaceState", {...s, q, l}, to); }
  // who came by the link has no page of the site behind: closing it leaves the page
  else if ((nxAdAt() || {}).want) nxAdSet("replaceState", {nx: 1, st: [], q, b: page, l}, to);
  else {
    // (#fila opens the queue: left behind, it would open it again when the analysis is closed)
    try { history.replaceState({...history.state, y: scrollY}, "", /^#(fila|queue)$/.test(location.hash) ? page : location.href); } catch (e) {}
    nxAdSet("pushState", {nx: 1, st: s.st || [], q, b: page, p: 1, l}, to);
  }
  nxAdTitle();
}
// back from an analysis: its screen closes (or goes to the list it came from), and so does the terminal that had its address
function nxAdScanOff(l) {
  nxAd.term = null;
  if (self.NXSC && NXSC.open) l.l && NXSC.sel ? NXSC.back() : NXSC.closeQ();
  else if (Ht.open) Ht.hide();
}
function nxAdScanGo(st) {
  const at = nxAdHref(st.b || "/");
  if (at && at.view) nxAdTo(at, st, 0);
  NXSC.openQ(st.q);
}
// after each answer of the terminal: the token it is about
function nxAdTurn(c) {
  if (!c) return;
  if (c.k === "token" && c.t && c.t.full) nxAd.term = {id: null, kind: "token", address: c.t.full, symbol: c.t.sym.split("·")[0]};
  else if (c.k === "scan" && c.job) nxAd.term = c.job;
  else if (c.k === "wallet" && c.w && c.w.full) nxAd.term = {id: null, kind: "wallet", address: c.w.full, wid: c.w.id};
  else return;
  nxAdScan();
}
// a name that this page does not know: the lists of the server may (a token that came in after the last build)
function nxAdAsk(name, at) {
  nxAd.want = name; nxAd.ask = at || {};
  nxAdNote("wait");
  nxAd.find = self.NXSC && NXSC.by ? NXSC.by((nxV3.ad || {})[name] || name) : null;      // and the queue may have scanned it
  nxV3Poll();
}
function nxAdLive(end) {
  if (!nxAd.want) return nxAd.dev && nxAdDevGo((history.state || {}).q);
  const at = nxAdAt();
  if (!at || at.view && at.view !== "token" && at.view !== "wallet") return void (nxAd.want = "", nxAdNote());      // the person went somewhere else
  if (at.view) return nxAdHere(at.view, at.id);
  if (!end && typeof nxV3P2 !== "undefined" && nxV3P2.busy) return;       // the list of the scan queue is still on its way
  nxAdScanned();
}
// it is on the site after all: its page (and the map of the dev, when the address asks for it)
function nxAdHere(view, id) {
  const dev = nxAd.ask.dev && view === "token" && se[id].full;
  nxAd.want = ""; ut.list = view === "token" ? "tokens" : "wallets";
  P(view[0], id, !1);
  if (dev) { nxAd.dev = dev; nxAdDevGo(); }
}
// not on the site: its analysis, or the offer to scan the contract, or only the note when nobody knows the name
async function nxAdScanned() {
  const name = nxAd.want, find = nxAd.find, ask = nxAd.ask;
  if (!find) return nxAdNote("no");
  nxAd.find = null;
  const r = await find;
  if (nxAd.want !== name) return;
  const known = nxAdCA.test(name) ? name : (nxV3.ad || {})[name], a = r && (r.job || r.gone) ? (r.job || r.gone).address : known, t = a && ask.kind !== "wallet" && te.find(t => t.full === a);
  if (t) return nxAdHere("token", t.id);
  // the map of a real case: a token that is out for good
  const c = ask.dev && typeof nxDvCaseList === "function" && nxDvCaseList().find(c => c.t === a || c.t === known || nxAdScanKey({address: c.t, symbol: c.s}) === "/$" + encodeURIComponent(name));
  if (c) { nxAd.want = ""; nxAdNote(); nxAdSet("replaceState", null, nxAdNow()); nxAd.dev = c.t; return nxAdDevGo(); }
  if (!a) return nxAdNote("no");
  nxAd.want = ""; nxAdNote();
  NXSC.show(r && (r.job || r.gone) ? r : {gone: {address: a, kind: ask.kind, symbol: a === name ? null : name.toUpperCase()}});
  if (ask.dev && r && r.job) { nxAdScanSet(); nxAd.dev = a; nxAdDevGo(r.job.id); }
}
// ---- the map of the dev's wallet of a contract (nxAd.dev), wherever it is: the list of the site, the real cases, the tokens that passed in
// the queue, or the analysis under it (q). Who comes by a link and has no premium sees Mandy telling what it takes, not the wallet window
function nxAdDevGo(q) {
  const a = nxAd.dev, off = () => { nxAd.dev = ""; nxAdScan(); };
  if (!a || typeof nxDv === "undefined") return off();
  if (nxAdDevOf() && nxDv.t.full === a) return off();
  const t = te.find(t => t.full === a), c = nxDvCaseList().find(c => c.t === a), x = nxV3P2List().find(x => x.token === a && x.map && x.qdv);
  let open, sym = t ? t.sym : c ? "$" + c.s.replace(/^\$/, "") : "", free = !1;
  if (t && nxDvOk(t)) open = () => nxDvOpen(t.id), free = nxDvFree(t);
  else if (c && nxV3.devmap) open = () => nxDvOpenCase(a);
  else if (x) open = () => nxDvOpenScan({t: x.token, s: x.sym, dv: x.qdv, at: x.map, ok: !0, why: []});
  else if (q && self.NXSC && NXSC.map) open = () => NXSC.map(q, off);
  else return off();
  if (!free && self.NXPRC && self.nxPrOk && !nxPrOk()) { off(); return nxPrShow("dev", {sym: sym || "$" + String((NXSC.now() || {}).symbol || "").replace(/^\$/, "")}, () => { nxAd.dev = a; open(); }); }
  open();
}
function nxAdNote(k) {
  let el = document.getElementById("nxadn");
  if (!k) return void (el && el.remove());
  const T = nxV3T, sym = nxAdCA.test(nxAd.want) ? nxAdShort(nxAd.want) : "$" + nxAd.want.toUpperCase(), scan = self.NXSC && NXSC.enabled !== false;
  if (!el) {
    el = document.createElement("div");
    el.id = "nxadn"; el.setAttribute("role", "status");
    el.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      nxAd.want = ""; nxAdNote();
      if (b.hasAttribute("data-l")) return B("tokens"), nxAdView();
      ut.view === "wallets" ? nxAdSet("replaceState", null, "/") : nxAdView();
      b.hasAttribute("data-s") && NXSC.openQ();
    });
    document.body.appendChild(el);
  }
  el.innerHTML = k === "wait" ? `<span>${T("Looking for", "Procurando")} <b>${_(sym)}</b>…</span>`
    : `<span><b>${_(sym)}</b> ${T("is not on NEXORA right now", "não está na NEXORA agora")}</span>${scan ? `<button type="button" data-s>${T("SCAN ›", "ESCANEAR ›")}</button>` : ""}<button type="button" data-l>TOP TOKENS ›</button><button type="button" data-x aria-label="${T("Close", "Fechar")}">✕</button>`;
}
// first page: called before the first drawing, in the place of the old #top-tokens / #token- / #wallet-
function nxAdStart() {
  const st = history.state || {}, deep = location.pathname !== "/" && location.pathname !== "/index.html";
  let at = nxAdAt();
  // the page was loaded again with an analysis or the map of a dev open
  const scan = deep && st.q && !(nxAdCA.test(st.q) && (st.d || at && at.view)) ? st : null, dev = deep && st.d || at && at.dev && at.view === "token" && se[at.id].full || "";
  if (scan || deep && st.d) at = nxAdHref(st.b || "/");
  else if (st.q) nxAdOwn(st);
  if (at && at.view) {
    ut.view = at.view; ut.id = at.id;
    if (dt(at.view)) ut.list = at.view; else if (at.view === "wallet") ut.sel = at.id; else ut.list = "tokens";
    ut.stack = (st.st || []).map(nxAdHref).filter(a => a && a.view);       // loaded again: the BACK button still knows the way
    const to = nxAdNow();
    if (!scan && !st.d && location.pathname + location.hash !== to) nxAdSet("replaceState", history.state, to.replace(/(?=#|$)/, location.search));
    nxAdTitle();
  }
  nxAd.last = history.state; nxAd.href = location.pathname + location.hash; nxAd.dev = dev;
  addEventListener("popstate", nxAdPop);          // also fires when only the # changes
  if (!scan && !at || !deep) return;
  // who comes by the link of a token does not wait for the logo of the site
  const go = () => {
    if (!self.NXSC && document.readyState === "loading") return setTimeout(go, 30);      // the queue is in a script of its own, below
    if (Tt) { n(); K(); X("#intro").style.display = "none"; }
    document.documentElement.classList.remove("nxad-go");
    if (scan) self.NXSC && NXSC.openQ(scan.q);
    else if (at.want) return nxAdAsk(at.want, at);
    if (nxAd.dev && typeof nxV3Act !== "undefined" && nxV3Act.attempted) nxAdDevGo(st.q);      // else nxAdLive opens it, with the lists of the server
  };
  setTimeout(go, 0);
}
self.nxAdDbg = () => ({at: nxAdAt(), view: ut.view, id: ut.id, sym: ut.view === "token" ? se[ut.id].sym : "", want: nxAd.want, dev: nxAd.dev, scan: nxAdScanOf(), st: history.state, stack: ut.stack.map(x => nxAdKey(x.view, x.id)), names: Object.fromEntries([...nxAdMap()].map(([k, t]) => [k, t.full]))});
