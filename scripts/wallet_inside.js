// Who each wallet is and who is still in (owner, 25/12/2026: "Mostrar atualizações nas wallets"). Two things a visitor could not see:
//   style   how long a wallet usually stays in a token (hd, minutes: wallets_v3.hold_minutes). Most of them are out within minutes,
//           so its buy may be old news by the time it shows up here.
//   inside  of the wallets that bought a token, which still hold it: the balance of each one, read on the chain by the live watch
//           (scripts/radar/watch.py → /api/activity `holds`). "6 bought" and "5 already left" are different news.
// Same block as wallets_v3.js; prefix nxWi. Put in the page by scripts/wallet_inside.py (key carteiras_por_dentro).
var NXWI = {f: null, h: null, bar: "", sig: ""};
const NXWI_K = {
  f: {n: ["FLASH", "RELÂMPAGO"], d: m => [`up to ${m[0]} min in a token`, `até ${m[0]} min num token`],
    w: ["In and out in moments: when its buy shows up here, it may already be out.", "Entra e sai em instantes: quando a compra dela aparece aqui, ela já pode ter saído."],
    i: '<path d="M1.6-6.6-4.4 1.4H-.6L-1.6 6.6 4.4-1.4H.6Z" class="nx-wi-f"/>'},
  q: {n: ["FAST", "RÁPIDA"], d: m => [`up to ${m[1]} min`, `até ${m[1]} min`],
    w: ["It usually leaves within the hour.", "Costuma sair dentro de uma hora."],
    i: '<circle r="5.4"/><path d="M0-3.2V0L2.4 1.5"/>'},
  p: {n: ["PATIENT", "PACIENTE"], d: m => ["more than an hour", "mais de uma hora"],
    w: ["It usually holds for more than an hour.", "Costuma segurar por mais de uma hora."],
    i: '<path d="M-3.8-6H3.8M-3.8 6H3.8M-3-6C-3-1.6 3 1.6 3 6M3-6C3-1.6-3 1.6-3 6"/>'},
};
function nxWiStyle(w) {
  if (!w || !Number.isFinite(w.hd)) return null;
  const m = nxV3.styles || [5, 60];
  return w.hd < m[0] ? "f" : w.hd < m[1] ? "q" : "p";
}
function nxWiTook(min) {
  if (!Number.isFinite(min)) return "—";
  return min < 1 ? nxV3T("under 1 min", "menos de 1 min") : min < 90 ? "~" + nxV3Num(Math.round(min)) + " min" : min < 2880 ? "~" + nxV3Num(Math.round(min / 60)) + " h" : "~" + nxV3Num(Math.round(min / 1440)) + nxV3T(" days", " dias");
}
function nxWiIcon(k) { return `<svg class="nx-wi-i" data-k="${k}" viewBox="-8 -8 16 16" aria-hidden="true">${NXWI_K[k].i}</svg>`; }
function nxWiTag(w, time) {
  const k = nxWiStyle(w);
  return k ? `<span class="nx-wi-t" data-k="${k}">${nxWiIcon(k)}${nxV3T(...NXWI_K[k].n)}${time ? ` <small>${nxWiTook(w.hd)}</small>` : ""}</span>` : "—";
}

// ---- who is still in
// {n: bought, i: still in, o: left, u: unread, live: read on the chain now, at}. Without a fresh reading: what the last one said.
function nxWiToken(t) {
  const row = NXWI.h && NXWI.h.t[t.full], out = {n: t.e.length, i: 0, o: 0, u: 0, live: !!row, at: row ? NXWI.h.at : Date.parse(nxV3.scoresAt) / 1000};
  for (const e of t.e) {
    if (!row) { e.rc > .5 ? out.i++ : out.u++; continue; }
    e.wi ? e.wi.in ? out.i++ : out.o++ : out.u++;
  }
  return out;
}
function nxWiWords(c) {
  if (!c.live || !c.n) return "";
  return c.i ? nxV3T(`${c.i} still in`, c.i === 1 ? "1 ainda dentro" : `${c.i} ainda dentro`) : c.o === c.n ? c.n === 1 ? nxV3T("it left", "já saiu") : nxV3T("all left", "todas saíram") : "";
}
// next to the number of wallets, on the radar and in the tables
function nxWiCount(t) {
  const c = nxWiToken(t), w = nxWiWords(c);
  return w ? ` <i class="nx-wi-c${c.i ? " in" : ""}">${w}</i>` : "";
}
function nxWiDots(c) {
  const dots = k => n => `<i class="${k}"></i>`.repeat(Math.min(n, 24));
  return `<span class="nx-wi-d" aria-hidden="true">${dots("in")(c.i)}${dots("out")(c.o)}${dots("un")(c.u)}</span>`;
}
function nxWiState(e) {                       // one wallet in one token
  const s = e.wi;
  if (!s) return null;
  return s.in ? `<span class="nx-wi-s in">${nxV3T("STILL IN", "AINDA DENTRO")}${Number.isFinite(s.usd) ? " · " + nxV3Usd(s.usd) : ""}</span>` : `<span class="nx-wi-s out">${nxV3T("LEFT", "SAIU")}</span>`;
}
// A buy of the live feed: is the wallet still in, or how long did that round last? It needs the sale (feed) or the balance (chain).
function nxWiBuy(ev, events) {
  if (ev.side !== "buy") return "";
  let sold = 0, again = 0;
  for (const x of events.filter(x => x.wallet === ev.wallet && x.token === ev.token && x.at >= ev.at && x !== ev).sort((a, b) => a.at - b.at)) {
    if (x.side === "sell") sold = x.at; else if (sold) { again = 1; break; }
  }
  const row = NXWI.h && NXWI.h.t[ev.token], key = ev.wallet.slice(0, 10);
  const now = !row ? null : row.i.some(r => r[0] === key) ? 1 : row.o.includes(key) ? 0 : null;
  if (sold && (again || now === 0)) return `<span class="nx-wi-s out">${nxV3T("LEFT AFTER ", "SAIU EM ")}${nxWiTook((sold - ev.at) / 60).replace("~", "").toUpperCase()}</span>`;
  if (again || now === null) return "";
  return now ? `<span class="nx-wi-s in">${nxV3T("STILL IN", "AINDA DENTRO")}</span>` : `<span class="nx-wi-s out">${nxV3T("LEFT", "SAIU")}</span>`;
}

// New reading: the buys since the last build become links, and every link learns if its wallet is still in (the gold line).
function nxWiSync() {
  const d = nxV3Act.data;
  if (!d) return;
  const h = d.holds, now = Date.now() / 1000;
  NXWI.h = h && h.t && now - h.at < 1800 ? h : null;
  const by = Object.fromEntries(te.map(t => [t.full, t])), more = new Map();
  for (const e of d.events) {
    const t = by[e.token], w = t && nxV3WalletOf(e.wallet);
    if (!w || t.e.some(x => x.w === w.id)) continue;
    const m = more.get(e.token + e.wallet) || {t, a: e.wallet, u: 0, s: 0, at: 0};
    if (e.side === "buy") { m.u += e.usd || 0; m.at = m.at ? Math.min(m.at, e.at) : e.at; } else m.s += e.usd || 0;
    more.set(e.token + e.wallet, m);
  }
  for (const m of more.values()) if (m.u >= 20) nxV3Link(m.t, [{a: m.a, u: m.u, s: m.s, h: 0, at: m.at}]);
  let moved = 0;
  for (const t of te) {
    const row = NXWI.h && NXWI.h.t[t.full];
    for (const e of t.e) {
      const w = ae[e.w], key = w.full.slice(0, 10), r = row && row.i.find(x => x[0] === key);
      e.wi = !row ? null : r ? {in: 1, usd: r[1]} : row.o.includes(key) ? {in: 0} : null;
      if (!e.wi) continue;
      const rc = e.wi.in && !(e.wi.usd < 20) ? 1 : .15, ev = w.evidence.find(x => x.tokenId === t.id);
      if (ev) { if (e.wi.in && Number.isFinite(e.wi.usd)) ev.open = e.wi.usd; else if (!e.wi.in) delete ev.open; }
      if (rc === e.rc) continue;
      e.rc = rc;
      if (rc < 1) e.al = 0;
      const x = Xe.find(x => x.e === e);
      if (x && x.g) x.g.classList.toggle("h", rc > .5);
      moved = 1;
    }
  }
  if (moved && typeof nxTMdata === "function") nxTMdata.d = null;      // the terminal's map reads the links again
  const sig = (NXWI.h ? NXWI.h.at : 0) + ":" + ne.length;
  if (sig === NXWI.sig) return;
  NXWI.sig = sig;
  if (ut.view === "token" || ut.view === "wallet" && moved) { R(); X("#side").innerHTML = q(); if (ut.view === "token") nxV3Sections(); }
}

// ---- the map
function nxWiF() { return NXWI && ut.view === "wallets" ? NXWI.f : null; }
function nxWiList(k) { return ee.filter(w => nxWiStyle(w) === k); }
function nxWiPos(w) {                          // with a style chosen, only its wallets stay on the map, gathered in the middle
  const f = nxWiF();
  if (!f) return _e[w.id];
  const list = nxWiList(f), i = list.indexOf(w);
  return i < 0 ? null : nxV3Ring(list.length)[i];
}
function nxWiView() {
  const n = nxWiList(NXWI.f).length, ps = nxV3Ring(n), dx = Math.max(150, ...ps.map(p => Math.abs(p[0] - 500))) + 70, dy = Math.max(90, ...ps.map(p => Math.abs(p[1] - 280))) + 44;
  const low = innerWidth <= 860 ? 34 : 0;     // on a phone the zoom buttons take the bottom of the map
  const w = Math.min(1000, Math.max(2 * dx, 2 * (dy + low) / .56));
  return w > 930 ? [0, 0, 1000, 560] : [500 - w / 2, 280 - .28 * w + low, w, .56 * w];
}
function nxWiPick(k) {
  NXWI.f = NXWI.f === k ? null : k;
  R();
  nxGo(NXWI.f ? nxWiView() : nxIV("wallets"), 420);
  NXusr = 0;
  nxV3Sections();
}
// the second line of the names around a wallet or a token (in the language of now: the free place for a name is measured with it)
function nxWiLab(e) {
  if (!e.wi) return null;
  if (ut.view === "token") return (e.wi.in ? nxV3T("IN", "DENTRO") : nxV3T("LEFT", "SAIU")) + " · " + ae[e.w].s.toFixed(1);
  return e.wi.in ? nxV3T("IN", "DENTRO") + (Number.isFinite(e.wi.usd) ? " · $" + Math.round(e.wi.usd) : "") : null;
}
function nxWiPaint() {
  if (NXWI.f && ut.view !== "wallets") NXWI.f = null;
  const t = ut.view === "token" ? se[ut.id] : null, left = new Set(t ? t.e.filter(e => e.wi && !e.wi.in).map(e => e.w) : []);
  for (const w of ee) {
    const n = je[w.id];
    if (!n || !n.g) continue;
    const k = nxWiStyle(w) || "";
    n.g.classList.toggle("nx-left", left.has(w.id));
    if (n.wi === k) continue;                 // the mark on the bubble: how long it stays
    n.wi = k;
    n.g.querySelectorAll(".nx-wi-b").forEach(x => x.remove());
    if (!k) continue;
    const r = n.r, b = N("g", {class: "nx-wi-b", "data-k": k, transform: `translate(${(.74 * r).toFixed(2)} ${(-.74 * r).toFixed(2)}) scale(${(r / 22).toFixed(3)})`, "aria-hidden": "true"}, n.g);
    b.innerHTML = `<circle r="9.5" class="d"/>${NXWI_K[k].i}`;
  }
  nxWiBar();
}
// The strip over the map: the styles (a filter) on the overview, how long a wallet stays, who is still in a token.
function nxWiBar() {
  const bar = document.querySelector(".tbar");
  if (!bar) return;
  let el = X("#nxwib");
  if (!el) { el = document.createElement("div"); el.id = "nxwib"; el.className = "nx-wi-bar"; bar.after(el); }
  let h = "";
  if (ut.view === "wallets") {
    const m = nxV3.styles || [5, 60];
    h = `<b>${nxV3T("HOW LONG THEY STAY", "QUANTO TEMPO FICAM")}</b><span class="nx-wi-ch">${["f", "q", "p"].map(k => `<button type="button" data-wi="${k}" aria-pressed="${NXWI.f === k}">${nxWiIcon(k)}<span>${nxV3T(...NXWI_K[k].n)}</span><strong>${nxWiList(k).length}</strong><small>${nxV3T(...NXWI_K[k].d(m))}</small></button>`).join("")}</span>`;
  } else if (ut.view === "wallet") {
    const w = ae[ut.id], k = nxWiStyle(w);
    if (k) h = `${nxWiTag(w)}<b>${nxV3T("STAYS ", "FICA ")}${nxWiTook(w.hd).toUpperCase()} ${nxV3T("IN A TOKEN", "NUM TOKEN")}</b><span class="nx-wi-n">${nxV3T(...NXWI_K[k].w)}</span>`;
  } else if (ut.view === "token") {
    const c = nxWiToken(se[ut.id]);
    if (c.n && c.live) h = `${nxWiDots(c)}<b>${nxV3T(`${c.n} BOUGHT`, c.n === 1 ? "1 COMPROU" : `${c.n} COMPRARAM`)}</b><b class="${c.i ? "in" : "none"}">${nxV3T(`${c.i} STILL IN`, `${c.i} AINDA DENTRO`)}</b><b class="out">${nxV3T(`${c.o} LEFT`, c.o === 1 ? "1 SAIU" : `${c.o} SAÍRAM`)}</b>${c.u ? `<b class="out">${nxV3T(`${c.u} NOT READ`, c.u === 1 ? "1 NÃO LIDA" : `${c.u} NÃO LIDAS`)}</b>` : ""}<span class="nx-wi-n">${nxV3T("balances read on the chain", "saldos lidos na blockchain")} · ${nxV3Mins(c.at)}</span>`;
  }
  el.hidden = !h;
  if (h !== NXWI.bar) { NXWI.bar = h; el.innerHTML = h; }
}
document.addEventListener("click", ev => {
  const b = ev.target.closest && ev.target.closest("#nxwib [data-wi]");
  if (b) nxWiPick(b.dataset.wi);
});
typeof MutationObserver === "function" && new MutationObserver(() => { NXWI.bar = ""; ut.view === "token" || ut.view === "wallet" ? R() : nxWiBar(); }).observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});

// ---- Mandy
function nxWiSay(w) {
  const k = nxWiStyle(w);
  return k ? nxV3T(` It usually stays ${nxWiTook(w.hd).replace("~", "about ")} in a token.`, ` Costuma ficar ${nxWiTook(w.hd).replace("~", "cerca de ")} num token.`) : "";
}
function nxWiAnswer(text) {                    // "patient wallets", "fast wallets", "which wallets hold longer?"
  const k = /\b(?:patient|pacientes?|hold(?:s|ers?)? (?:the )?long(?:er|est)?|seguram? (?:por )?mais(?: tempo)?|long(?:er)? holders?)\b/.test(text) ? "p"
    : /\b(?:flash|relampagos?)\b/.test(text) ? "f" : /\b(?:fast|quick|rapidas?)\b.*\b(?:wallets?|carteiras?)\b|\b(?:wallets?|carteiras?)\b.*\b(?:fast|quick|rapidas?)\b/.test(text) ? "q" : null;
  if (!k) return null;
  const list = nxWiList(k), top = list.slice(0, 3).map(w => `#${w.rank} ${w.a} (${nxWiTook(w.hd)})`).join(", ");
  if (!list.length) return {list, say: nxV3T("No wallet of the map is in that group right now.", "Nenhuma carteira do mapa está nesse grupo agora.")};
  const n = list.length, d = {f: [`${n} of the ${ee.length} wallets are in and out of a token within minutes`, `${n} das ${ee.length} carteiras entram e saem de um token em minutos`],
    q: [`${n} of the ${ee.length} wallets usually leave within the hour`, `${n} das ${ee.length} carteiras costumam sair dentro de uma hora`],
    p: [`${n} of the ${ee.length} wallets usually hold for more than an hour`, `${n} das ${ee.length} carteiras costumam segurar por mais de uma hora`]}[k];
  return {list, say: nxV3T(`${d[0]}. Highest scores: ${top}. Observation only, not a buy signal.`, `${d[1]}. Maiores notas: ${top}. Só observação, não é sinal de compra.`)};
}
function nxWiTokenSay(t) {
  const c = nxWiToken(t);
  if (!c.live || !c.n) return null;
  return c.i ? nxV3T(`${c.n} ${c.n === 1 ? "wallet" : "wallets"} of the map bought ${t.sym}: ${c.i} still in, ${c.o} already left.`, `${c.n} ${c.n === 1 ? "carteira do mapa comprou" : "carteiras do mapa compraram"} ${t.sym}: ${c.i} ainda dentro, ${c.o} já ${c.o === 1 ? "saiu" : "saíram"}.`)
    : nxV3T(`${c.n} ${c.n === 1 ? "wallet" : "wallets"} of the map bought ${t.sym}, and ${c.n === 1 ? "it already left" : "all of them already left"}.`, `${c.n} ${c.n === 1 ? "carteira do mapa comprou" : "carteiras do mapa compraram"} ${t.sym}, e ${c.n === 1 ? "já saiu" : "todas já saíram"}.`);
}
self.nxWiDbg = () => ({f: NXWI.f, at: NXWI.h && NXWI.h.at, styles: ["f", "q", "p"].map(k => nxWiList(k).length), links: ne.length, in: ne.filter(e => e.wi && e.wi.in).length, out: ne.filter(e => e.wi && !e.wi.in).length, unread: ne.filter(e => !e.wi).length});
