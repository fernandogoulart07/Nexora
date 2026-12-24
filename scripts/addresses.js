// The address of each page (24/12/2026, the owner: "tudo está com nexorapons.app, está faltando /... o ideal seria mostrar
// nexorapons.app/$name, nome do token, e isso vale pra tudo no site"). Part 1: the tokens of the site, at /$ovrd.
//  - A token opened = its address in the bar; the address opened = the token, without the logo of the site before it.
//  - The view always comes from the address, so back and forward of the browser work (before, back left the site).
//  - The old #token-t1 was the place of the token in the list of that day: another list, another token. A name never moves:
//    data/nexora_names.json keeps which contract each name belongs to (scripts/addresses.py), and another token with the same
//    name gets the end of its contract, /$nodal-3f9a.
//  - The server gives the site at any address of one word (vercel.json): /ovrd and /OVRD become /$ovrd.
// The wallets and the other pages keep the # they had until their part. nxAdDbg() for tests.
const nxAd = {ttl: (document.querySelector('meta[name="nx-t"]') || {}).content || document.title, of: null, n: 0, last: null, app: 0, say: undefined, want: "", y: 0};
const nxAdBase = sym => String(sym || "").split("·")[0].toLowerCase().replace(/[^\p{L}\p{N}_]+/gu, "-").replace(/^[-_]+|[-_]+$/g, "").slice(0, 24) || "token";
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
const nxAdKey = (view, id) => view === "token" && se[id] ? (nxAdMap(), "/$" + encodeURIComponent(se[id].sl)) : view === "wallet" ? "/#wallet-" + id : view === "tokens" ? "/#top-tokens" : "/";
const nxAdNow = () => nxAdKey(ut.view, ut.id);
// {view, id} = a page of the site; {want} = a name that is not (yet) a token here; null = the address of something else
function nxAdAt(path = location.pathname, hash = location.hash) {
  let m, p = path;
  try { p = decodeURIComponent(path); } catch (e) {}
  if (p === "/" || p === "/index.html") {
    if (!hash || hash === "#" || hash === "#top-wallets") return {view: "wallets", id: null};
    if (hash === "#top-tokens" || hash === "#rejected-tokens") return {view: "tokens", id: null};
    if (m = /^#wallet-(\w+)$/.exec(hash)) return ae[m[1]] ? {view: "wallet", id: m[1]} : null;
    // the old link of a token: the ones that came live carry the start of the contract; a place in an old list says nothing
    if (m = /^#token-(\w+)$/.exec(hash)) { const t = /^tk/.test(m[1]) && te.find(t => t.full.slice(2, 10) === m[1].slice(2)); return t ? {view: "token", id: t.id} : {view: "tokens", id: null}; }
    return null;
  }
  m = /^\/([^/]{1,80})\/?$/.exec(p);
  if (!m || /^mandyfiles$/i.test(m[1])) return null;
  const s = nxAdBase(m[1]), of = nxAdMap(), k = s.lastIndexOf("-"), end = s.slice(k + 1);
  // /$ovrd-86c4 (the end of the contract) always opens that contract, also when the token does not need it
  const t = of.get(s) || k > 0 && te.find(t => nxAdBase(t.sym) === s.slice(0, k) && (t.full.endsWith(end) || t.full.startsWith("0x" + end)) && end.length >= 4);
  return t ? {view: "token", id: t.id} : {want: s};
}
const nxAdTitle = () => { document.title = ut.view === "token" && se[ut.id] ? `${se[ut.id].sym} · NEXORA` : nxAd.ttl; };
const nxAdSet = (how, state, to) => { try { history[how](state, "", to); } catch (e) {} nxAd.last = history.state; };
// after every change of view (V): the address follows. A step of the browser, unless the bar is already there
function nxAdView() {
  const to = nxAdNow();
  if (typeof nxMf !== "undefined" && nxMf.on) return void (nxMf.home = to);       // the MANDY FILES has its own address on top
  const at = nxAdAt(), same = at && at.view === ut.view && at.id === ut.id;
  nxAd.want = ""; nxAdNote();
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
// a window over the page (they have no address yet): how to close it, when there is one open
function nxAdCover() {
  const on = id => { const e = document.getElementById(id); return e && e.classList.contains("on"); };
  if (on("nxtr") && typeof nxTrX === "function") return nxTrX;
  if (on("nxfo") && typeof nxFoX === "function") return nxFoX;
  if (self.NXPR && NXPR.open && NXPR.close) return NXPR.close;
  if (typeof nxDv !== "undefined" && nxDv.on) return nxDvClose;
  if (self.NXSC && NXSC.open) return NXSC.closeQ;
  if (typeof NXFM !== "undefined" && NXFM.on) return nxfmClose;
  if (typeof NXRT !== "undefined" && NXRT.mode === "con") return nxrtClose;
  return Ht.open ? Ht.hide : null;
}
function nxAdPop() {
  const app = nxAd.app, say = nxAd.say, at = nxAdAt();
  nxAd.app = 0; nxAd.say = undefined;
  if (Tt || typeof nxMf !== "undefined" && nxMf.on || !at) return;
  const l = nxAd.last, close = !app && nxAdCover();
  if (close) {                                    // back closes the window and the page stays where it was
    nxAdSet("pushState", l, nxAdNow());
    close();
    return nxAdSet("replaceState", l, nxAdNow());     // some of them clean the address when they close
  }
  nxAd.last = history.state;
  if (at.want) return nxAdAsk(at.want);
  const st = history.state || {};
  if (at.view === ut.view && at.id === ut.id) return nxAdTitle();
  ut.stack = (st.st || []).map(a => { const i = a.indexOf("#"); return nxAdAt(i < 0 ? a : a.slice(0, i), i < 0 ? "" : a.slice(i)); }).filter(a => a && a.view);
  ut.view = at.view; ut.id = at.id;
  if (dt(at.view)) ut.list = at.view;
  if (at.view === "wallet") ut.sel = at.id;
  i("rev"); C(null); V(!!app, say);
  if (app) return ht();
  const go = () => scrollTo({top: st.y || 0, behavior: "instant"});
  go(); requestAnimationFrame(go);
}
// a name that this page does not know: the lists of the server may (a token that came in after the last build)
function nxAdAsk(name) {
  nxAd.want = name;
  nxAdNote("wait");
  nxV3Poll();
}
function nxAdLive(end) {
  if (!nxAd.want) return;
  const at = nxAdAt();
  if (!at || at.view && at.view !== "token") return void (nxAd.want = "", nxAdNote());      // the person went somewhere else
  if (at.view) { nxAd.want = ""; ut.list = "tokens"; return P("t", at.id, !1); }
  if (!end && typeof nxV3P2 !== "undefined" && nxV3P2.busy) return;       // the list of the scan queue is still on its way
  nxAdNote("no");
}
function nxAdNote(k) {
  let el = document.getElementById("nxadn");
  if (!k) return void (el && el.remove());
  const T = nxV3T, sym = "$" + nxAd.want.toUpperCase();
  if (!el) {
    el = document.createElement("div");
    el.id = "nxadn"; el.setAttribute("role", "status");
    el.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      nxAd.want = ""; nxAdNote();
      b.hasAttribute("data-l") ? (B("tokens"), nxAdView()) : ut.view === "wallets" ? nxAdSet("replaceState", null, "/") : nxAdView();
    });
    document.body.appendChild(el);
  }
  el.innerHTML = k === "wait" ? `<span>${T("Looking for", "Procurando")} <b>${_(sym)}</b>…</span>`
    : `<span><b>${_(sym)}</b> ${T("is not on NEXORA right now", "não está na NEXORA agora")}</span><button type="button" data-l>TOP TOKENS ›</button><button type="button" data-x aria-label="${T("Close", "Fechar")}">✕</button>`;
}
// first page: called before the first drawing, in the place of the old #top-tokens / #token- / #wallet-
function nxAdStart() {
  const at = nxAdAt(), deep = location.pathname !== "/" && location.pathname !== "/index.html";
  if (at && at.view) {
    ut.view = at.view; ut.id = at.id;
    if (dt(at.view)) ut.list = at.view; else if (at.view === "wallet") ut.sel = at.id; else ut.list = "tokens";
    const to = nxAdNow();
    if (location.pathname + location.hash !== to) nxAdSet("replaceState", history.state, to.replace(/(?=#|$)/, location.search));
    nxAdTitle();
  }
  nxAd.last = history.state;
  addEventListener("popstate", nxAdPop);          // also fires when only the # changes
  if (!at || !deep) return;
  // who comes by the link of a token does not wait for the logo of the site
  setTimeout(() => {
    if (Tt) { n(); K(); X("#intro").style.display = "none"; }
    document.documentElement.classList.remove("nxad-go");
    if (at.want) nxAdAsk(at.want);
  }, 0);
}
self.nxAdDbg = () => ({at: nxAdAt(), view: ut.view, id: ut.id, sym: ut.view === "token" ? se[ut.id].sym : "", want: nxAd.want, stack: ut.stack.map(x => nxAdKey(x.view, x.id)), names: Object.fromEntries([...nxAdMap()].map(([k, t]) => [k, t.full]))});
