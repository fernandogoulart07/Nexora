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
// Part 4: the other screens: /tokens, /scan (the queue), /radio, /roadmap, /fomo and /terminal; /wallets is the first page. The $ tells a
// token from a screen: /$scan is a token, /scan is the queue. The old links (#fila, #fm, #roadmap, #fomo, #top-tokens) still open them.
// Every window over the page is a step of the browser (the list `o` of its state, below). nxAdDbg() for tests.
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
const nxAdKey = (view, id) => view === "token" && se[id] ? (nxAdMap(), "/$" + encodeURIComponent(se[id].sl)) : view === "wallet" && ae[id] ? "/wallet/" + ae[id].full.toLowerCase() + (nxAdTwin(ae[id]) ? "-base" : "") : view === "tokens" ? "/tokens" : "/";
const nxAdCA = /^0x[0-9a-f]{40}$/;
const nxAdNow = () => nxAdKey(ut.view, ut.id);
// {view, id} = a page of the site; {want} = a name (or a contract) that is not on it, or not yet; dev = with the map of the dev; null = the
// address of something else; {win} = a window over the page
const nxAdWinOf = {scan: "scan", radio: "radio", roadmap: "roadmap", fomo: "fomo", terminal: "terminal"}, nxAdOld = {"#fila": "scan", "#queue": "scan", "#fm": "radio", "#roadmap": "roadmap", "#fomo": "fomo"};
function nxAdAt(path = location.pathname, hash = location.hash) {
  let m, p = path;
  try { p = decodeURIComponent(path); } catch (e) {}
  if (p === "/" || p === "/index.html") {
    if (!hash || hash === "#" || hash === "#top-wallets") return {view: "wallets", id: null};
    if (hash === "#top-tokens" || hash === "#rejected-tokens") return {view: "tokens", id: null};
    if (Object.hasOwn(nxAdOld, hash)) return {win: nxAdOld[hash]};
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
  const pg = m[1].toLowerCase();
  if (Object.hasOwn(nxAdWinOf, pg)) return {win: pg};
  if (pg === "tokens") return {view: "tokens", id: null};
  if (pg === "wallets" || pg === "wallet") return {view: "wallets", id: null};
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
const nxAdName = {scan: ["SCAN QUEUE", "FILA DO SCAN"], radio: ["RADIO", "RÁDIO"], roadmap: ["ROADMAP", "ROADMAP"], fomo: ["MANDY ON FOMO", "MANDY NO FOMO"], terminal: ["MANDY TERMINAL", "TERMINAL DA MANDY"]};
const nxAdTitle = () => {
  if (typeof nxMf !== "undefined" && nxMf.on) return;                 // the MANDY FILES write their own
  const x = (nxAdWins(1) || []).pop(), j = x && (x.j || x.t);
  const t = !x ? ut.view === "token" && se[ut.id] ? se[ut.id].sym : ut.view === "wallet" && ae[ut.id] ? nxAdShort(ae[ut.id].full) : ut.view === "tokens" ? "TOP TOKENS" : ""
    : x.k === "dev" ? `${x.s.split("·")[0]} · ${nxV3T("DEV WALLET", "CARTEIRA DO DEV")}` : j && j.address ? j.symbol ? "$" + String(j.symbol).replace(/^\$/, "") : nxAdShort(j.address) : nxV3T(...nxAdName[x.k === "job" ? "scan" : x.k]);
  document.title = t ? t + " · NEXORA" : nxAd.ttl;
};
const nxAdHere = () => location.pathname + location.hash;
const nxAdMark = () => { nxAd.last = history.state; nxAd.href = nxAdHere(); };
const nxAdSet = (how, state, to) => { try { history[how](state, "", to); } catch (e) {} nxAdMark(); };
const nxAdStack = () => ut.stack.map(x => nxAdKey(x.view, x.id));
// after every change of view (V): the address follows. A step of the browser, unless the bar is already there
function nxAdView() {
  const to = nxAdNow(), s = history.state || {}, o = s.o || [];
  if (typeof nxMf !== "undefined" && nxMf.on) return void (nxMf.home = to);       // the MANDY FILES has its own address on top
  if (o.length && s.b === to) return nxAdTitle();       // the page under a window was only drawn again
  const at = nxAdAt(), same = !o.length && at && at.view === ut.view && at.id === ut.id;
  nxAd.want = ""; nxAdNote();
  // from the analysis of a token to its own page: one address, one step
  if (o.length && location.pathname === to) nxAdSet("replaceState", {nx: 1, st: nxAdStack()}, to);
  else if (!same) {
    // the page left behind keeps where it was; the new one knows the way of the BACK button, by address
    try { history.scrollRestoration = "manual"; history.replaceState({...history.state, y: nxAd.y}, ""); } catch (e) {}
    nxAdSet("pushState", {nx: 1, st: nxAdStack()}, to);
  } else if (nxAdHere() !== to) nxAdSet("replaceState", history.state, to);
  nxAdTitle();
}
// the BACK button of the page: when the step behind is the same one, it is the back of the browser
function nxAdBack(say) {
  const s = history.state, b = ut.stack[ut.stack.length - 1];
  if (!s || !s.nx || !b || s.st[s.st.length - 1] !== nxAdKey(b.view, b.id) || nxAdNow() !== nxAdHere()) return false;
  nxAd.app = 1; nxAd.say = say;
  history.back();
  return true;
}
const nxAdOwn = st => nxAdSet("replaceState", {nx: 1, st: [...(st.st || []), st.b || "/"]}, location.pathname);
function nxAdTo(at, st, app, say) {
  if (at.view === ut.view && at.id === ut.id) return;
  ut.stack = (st.st || []).map(nxAdHref).filter(a => a && a.view);
  ut.view = at.view; ut.id = at.id;
  if (dt(at.view)) ut.list = at.view;
  if (at.view === "wallet") ut.sel = at.id;
  i("rev"); C(null); V(!!app, say);
  if (app) return ht();
  const go = () => scrollTo({top: st.y || 0, behavior: "instant"});
  go(); requestAnimationFrame(go);
}
// ---- the windows over the page (parts 2 to 4). Each one is a step of the browser, and its address is the one of the window on top.
// The state of a step: {b: the address of the page under them, o: the windows, from the bottom to the top}, and each window is
// {k: "terminal" (t: what Mandy is talking about in it: the address is of that token or wallet) | "radio" | "roadmap" | "scan" | "job" (an
// analysis, q: its id, or the contract) | "fomo" | "dev" (d: the contract), p: 1 = the step before is this one without it}
const nxAdDevOf = () => typeof nxDv !== "undefined" && nxDv.on && nxDv.t || null;
const nxAdOnCls = id => { const e = document.getElementById(id); return !!e && e.classList.contains("on"); };
// what is open now. null while the contract of an analysis is not known yet (all = 1: the list anyway)
function nxAdWins(all) {
  const w = [], d = nxAdDevOf();
  if (Ht.open) w.push({k: "terminal", t: nxAd.term});
  if (typeof NXFM !== "undefined" && (NXFM.on || NXFM.opening) && !NXFM.off) w.push({k: "radio"});
  if (typeof NXRT !== "undefined" && NXRT.mode === "con") w.push({k: "roadmap"});
  if (self.NXSC && NXSC.open) {
    const j = NXSC.sel && NXSC.now();
    if (NXSC.sel && !j && !all) return null;
    if (!NXSC.sel || NXSC.list) w.push({k: "scan"});
    if (NXSC.sel) w.push({k: "job", q: j ? j.id || j.address : NXSC.sel, j});
  }
  if (nxAdOnCls("nxfo")) w.push({k: "fomo"});
  if (d) w.push({k: "dev", d: d.full, s: d.sym});
  return w;
}
const nxAdEq = (a, b) => a.k === b.k && a.q === b.q && a.d === b.d;
const nxAdWinAt = x => x.k === "job" ? nxAdScanKey(x.j) : x.k === "dev" ? nxAdScanKey({address: x.d, symbol: x.s}) + "/dev" : x.t ? nxAdScanKey(x.t) : "/" + x.k;
function nxAdScanKey(j) {
  const a = String(j.address).toLowerCase(), gone = nxV3.ad || {}, t = j.kind !== "wallet" && te.find(t => t.full === a);
  if (t) return nxAdKey("token", t.id);
  if (j.kind === "wallet") return j.wid && ae[j.wid] ? nxAdKey("wallet", j.wid) : "/wallet/" + a;
  const of = nxAdMap(), own = Object.keys(gone).find(k => gone[k] === a);
  let s = own || j.sl || (j.symbol ? nxAdBase(j.symbol) : "");
  if (!own && s && (of.has(s) || gone[s])) s = nxAdBase(j.symbol) + "-" + a.slice(-4);      // that name belongs to a token of the site
  return s ? "/$" + encodeURIComponent(s) : "/" + a;
}
// called by every window after it opens, closes or changes what it shows: the address follows, one step for each window
const nxAdScan = self.nxAdScan = () => { clearTimeout(nxAd.t); nxAd.t = setTimeout(nxAdScanSet); };
self.nxAdPage = nxAdNow;
function nxAdScanSet() {
  if (Tt || typeof nxMf !== "undefined" && nxMf.on) return;
  const s = history.state || {}, o = s.o || [], w = nxAdWins(), page = nxAdNow(), at = nxAdAt() || {};
  if (nxAd.dev && (nxAdDevOf() || {}).full === nxAd.dev) nxAd.dev = "";
  if (!w || nxAd.dev && o.some(x => x.d)) return;        // on its way
  const link = !o.length && (at.want || at.win);         // who came by the link has no page of the site behind: closing it leaves the page
  const set = (how, k) => nxAdSet(how, {nx: 1, st: s.st || [], y: how === "pushState" ? scrollY : s.y, ...(k ? {b: page, o: w.slice(0, k).map((x, i) => ({k: x.k, q: x.q, d: x.d, t: x.t || undefined, p: o[i] ? o[i].p : link && !i ? 0 : 1}))} : {})}, k ? nxAdWinAt(w[k - 1]) : page);
  const more = o.length - w.length;
  let n = o.length;
  if (more > 0) {                                        // closed by its own button
    let k = 0;
    while (k < more && o[o.length - 1 - k].p) k++;
    if (k) { nxAd.app = 2; return history.go(-k); }
    set("replaceState", n = w.length);
  } else if (n) {                                        // another one in the same place, or another subject
    if (!w.slice(0, n).every((x, i) => nxAdEq(x, o[i])) || n === w.length && (nxAdHere() !== nxAdWinAt(w[n - 1]) || JSON.stringify(w[n - 1].t || 0) !== JSON.stringify(o[n - 1].t || 0))) set("replaceState", n);
  } else if (at.win && !w.length) set("replaceState", 0);  // a window that this build does not have
  else if (link && w.length) set("replaceState", n = 1);
  if (n < w.length) {
    // (an old #fila left behind would open the queue again when it is closed)
    try { history.scrollRestoration = "manual"; history.replaceState({...history.state, y: scrollY}, "", Object.hasOwn(nxAdOld, location.hash) ? page : location.href); } catch (e) {}
    while (n < w.length) set("pushState", ++n);
  }
  nxAdMark();
  nxAdTitle();
}
// a window over the page without an address of its own: how to close it, when there is one open
function nxAdCover() {
  if (nxAdOnCls("nxtr") && typeof nxTrX === "function") return nxTrX;
  return self.NXPR && NXPR.open && NXPR.close || null;
}
function nxAdPop() {
  const app = nxAd.app, say = nxAd.say, last = nxAd.last, was = nxAd.href, st = history.state || {}, at = nxAdAt();
  nxAd.app = 0; nxAd.say = undefined;
  if (Tt || typeof nxMf !== "undefined" && nxMf.on) return;
  const close = !app && (at || st.o) && nxAdCover();
  if (close) {                                    // back closes it and the rest stays where it was
    nxAdSet("pushState", last, was);
    close();
    return nxAdSet("replaceState", last, was);
  }
  nxAdMark();
  if (app === 2) { nxAdView(); return nxAdScan(); }      // a window was closed by its own button
  nxAd.dev = "";
  if (!at && !st.o) return;
  const o = st.o || (at.win ? [{k: at.win}] : []), on = o.length ? nxAdHref(st.b || "/") : at;
  nxAdOff(o);
  if (!o.length && on.want) return nxAdAsk(on.want, on);
  if (on && on.view) nxAdTo(on, st, app, say);
  nxAdOpen(o);
  nxAdTitle();
}
// back and forward: the windows of the step that are not open, open; the others close
const nxAdFam = k => k === "job" ? "scan" : k;
function nxAdOff(o) {
  for (const x of nxAdWins(1).reverse()) if (!o.some(y => nxAdFam(y.k) === nxAdFam(x.k)))
    x.k === "dev" ? nxDvClose() : x.k === "fomo" ? nxFoX() : x.k === "roadmap" ? nxrtClose() : x.k === "radio" ? nxfmClose() : x.k === "terminal" ? Ht.hide() : NXSC.open && NXSC.closeQ();
}
function nxAdOpen(o) {
  const w = nxAdWins(1), on = x => w.some(y => nxAdEq(x, y));
  o.forEach((x, i) => {
    if (x.k === "terminal") { Ht.open || Ht.show(); nxAd.term = x.t || null; }
    else if (x.k === "dev") { if (!on(x)) { nxAd.dev = x.d; typeof nxV3Act !== "undefined" && nxV3Act.attempted && nxAdDevGo(); } }      // else nxAdLive opens it, with the lists of the server
    else if (x.k === "job") { if (self.NXSC) { on(x) || NXSC.openQ(x.q); NXSC.list = i && o[i - 1].k === "scan" ? 1 : 0; } }
    else if (x.k === "scan") { if (self.NXSC && !(o[i + 1] && o[i + 1].k === "job")) NXSC.open ? NXSC.sel && NXSC.back() : NXSC.openQ(); }
    else if (on(x)) return;
    else if (x.k === "radio") typeof nxfmOpen === "function" && nxfmOpen();
    else if (x.k === "fomo") typeof nxFomo === "function" && nxFomo();
    else if (x.k === "roadmap") typeof nxrtOpen === "function" && (NXRT.mode ? nxrtCon("home") : nxrtOpen());
  });
  nxAdScan();
}
// after each answer of the terminal: the token or the wallet it is about
function nxAdTurn(c) {
  if (!c) return;
  if (c.k === "token" && c.t && c.t.full) nxAd.term = {id: null, kind: "token", address: c.t.full, symbol: c.t.sym.split("·")[0]};
  else if (c.k === "scan" && c.job) nxAd.term = {id: c.job.id, kind: c.job.kind, address: c.job.address, symbol: c.job.symbol, sl: c.job.sl};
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
  if (!nxAd.want) return nxAd.dev && nxAdDevGo();
  const at = nxAdAt();
  if (!at || at.win || at.view && at.view !== "token" && at.view !== "wallet") return void (nxAd.want = "", nxAdNote());      // the person went somewhere else
  if (at.view) return nxAdFound(at.view, at.id);
  if (!end && typeof nxV3P2 !== "undefined" && nxV3P2.busy) return;       // the list of the scan queue is still on its way
  nxAdScanned();
}
// it is on the site after all: its page (and the map of the dev, when the address asks for it)
function nxAdFound(view, id) {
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
  if (t) return nxAdFound("token", t.id);
  // the map of a real case: a token that is out for good
  const c = ask.dev && typeof nxDvCaseList === "function" && nxDvCaseList().find(c => c.t === a || c.t === known || nxAdScanKey({address: c.t, symbol: c.s}) === "/$" + encodeURIComponent(name));
  if (c) { nxAd.want = ""; nxAdNote(); nxAdSet("replaceState", null, nxAdNow()); nxAd.dev = c.t; return nxAdDevGo(); }
  if (!a) return nxAdNote("no");
  nxAd.want = ""; nxAdNote();
  NXSC.show(r && (r.job || r.gone) ? r : {gone: {address: a, kind: ask.kind, symbol: a === name ? null : name.toUpperCase()}});
  if (ask.dev && r && r.job) { nxAdScanSet(); nxAd.dev = a; nxAdDevGo(); }
}
// ---- the map of the dev's wallet of a contract (nxAd.dev), wherever it is: the list of the site, the real cases, the tokens that passed in
// the queue, or the analysis under it. Who comes by a link and has no premium sees Mandy telling what it takes, not the wallet window
function nxAdDevGo() {
  const a = nxAd.dev, q = self.NXSC && NXSC.open && NXSC.sel && !nxAdCA.test(NXSC.sel) && NXSC.sel, off = () => { nxAd.dev = ""; nxAdScan(); };
  if (!a || typeof nxDv === "undefined") return off();
  if (nxAdDevOf() && nxDv.t.full === a) return off();
  const t = te.find(t => t.full === a), c = nxDvCaseList().find(c => c.t === a), x = nxV3P2List().find(x => x.token === a && x.map && x.qdv);
  let open, sym = t ? t.sym : c ? "$" + c.s.replace(/^\$/, "") : "", free = !1;
  if (t && nxDvOk(t)) open = () => nxDvOpen(t.id), free = nxDvFree(t);
  else if (c && nxV3.devmap) open = () => nxDvOpenCase(a);
  else if (x) open = () => nxDvOpenScan({t: x.token, s: x.sym, dv: x.qdv, at: x.map, ok: !0, why: []});
  else if (q && NXSC.map) open = () => NXSC.map(q, off);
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
  let st = history.state || {};
  const at = nxAdAt(), deep = location.pathname !== "/" && location.pathname !== "/index.html" || at && at.win, root = document.documentElement;
  let o = deep && st.o || (at && at.win ? [{k: at.win}] : []);
  const top = o[o.length - 1];
  if (st.o) {
    // loaded again: what Mandy was saying in the terminal is gone; its address is the one of the token or the wallet she was talking about
    if (top && top.k === "terminal" && top.t) {
      if (at && at.view) { nxAdOwn(st); st = history.state || {}; o = []; } else o = [{k: "job", q: top.t.id || top.t.address, p: top.p}];
    } else o = o.filter((x, i) => x.k !== "terminal" || i === o.length - 1);
    if (o.length) nxAdSet("replaceState", {...st, o}, location.pathname);
  }
  const on = o.length ? nxAdHref(st.b || "/") : at;
  if (on && on.view) {
    ut.view = on.view; ut.id = on.id;
    if (dt(on.view)) ut.list = on.view; else if (on.view === "wallet") ut.sel = on.id; else ut.list = "tokens";
    ut.stack = (st.st || []).map(nxAdHref).filter(a => a && a.view);       // loaded again: the BACK button still knows the way
    const to = nxAdNow();
    if (!o.length && nxAdHere() !== to) nxAdSet("replaceState", history.state, to.replace(/(?=#|$)/, location.search));
    nxAdTitle();
  }
  nxAdMark();
  nxAd.dev = !o.length && at && at.dev && at.view === "token" && se[at.id].full || "";
  addEventListener("popstate", nxAdPop);          // also fires when only the # changes
  new MutationObserver(() => Tt || nxAdTitle()).observe(root, {attributes: true, attributeFilter: ["lang"]});
  if (!o.length && !at || !deep) return root.classList.remove("nxad-go");
  // who comes by a link does not wait for the logo of the site. The windows wait for the pack of the visitor's language (it comes a
  // moment after the page), or their first texts would be in English
  let k = 0;
  const late = () => { try { return localStorage.getItem("nx_lang") === "pt" && !/^pt/.test(root.lang); } catch (e) { return false; } };
  const go = () => {
    if (!self.NXSC && document.readyState === "loading" || o.length && late() && k++ < 100) return setTimeout(go, 30);      // the queue is in a script of its own, below
    if (Tt) { n(); K(); X("#intro").style.display = "none"; }
    root.classList.remove("nxad-go");
    if (!o.length && at.want) return nxAdAsk(at.want, at);
    if (nxAd.dev && typeof nxV3Act !== "undefined" && nxV3Act.attempted) nxAdDevGo();      // else nxAdLive opens it, with the lists of the server
    if (o.length) nxAdOpen(o);
  };
  setTimeout(go, 0);
}
self.nxAdDbg = () => ({at: nxAdAt(), view: ut.view, id: ut.id, sym: ut.view === "token" ? se[ut.id].sym : "", want: nxAd.want, dev: nxAd.dev, wins: (nxAdWins(1) || []).map(x => x.k), st: history.state, stack: nxAdStack(), names: Object.fromEntries([...nxAdMap()].map(([k, t]) => [k, t.full]))});
