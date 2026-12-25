// NEXORA V3 map (carteiras_v3): scored Robinhood wallets, low-cap token radar and live wallet activity.
// Data only: fills the existing map, panels and tables. Nothing here is approved or a buy signal.
// Sigilo do método (Fase V): mostra fatos on-chain (operações, resultado, valores), nunca pesos ou cortes.

const nxV3Pos = {data: {}, pending: {}, failed: {}};
const nxV3Act = {data: null, attempted: false, pending: false, timer: 0};
const NXV3_TOP_FRESH = 45 * 60;          // live top 10: the server's list counts while it is younger than this (s)
let nxV3TopSig = "";

function nxV3T(en, pt) { return nxResearchText(en, pt); }

// one Intl.NumberFormat per locale + options (building one costs more than formatting)
const nxV3NFc = {};
function nxV3NF(locale, opts, key) {
  const k = locale + (key || JSON.stringify(opts));
  return nxV3NFc[k] || (nxV3NFc[k] = new Intl.NumberFormat(locale, opts));
}

function nxV3Num(value, digits = 0) {
  return Number.isFinite(value) ? nxV3NF(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: digits}, "n" + digits).format(value) : "—";
}

function nxV3Usd(value) {
  if (!Number.isFinite(value)) return "—";
  const abs = Math.abs(value);
  const opts = abs >= 1e6 ? {notation: "compact", maximumFractionDigits: 2} : abs >= 1e4 ? {notation: "compact", maximumFractionDigits: 1}
    : {maximumFractionDigits: abs >= 100 ? 0 : 2};
  return nxV3NF(nxV3T("en-US", "pt-BR"), {style: "currency", currency: "USD", ...opts}, abs >= 1e6 ? "u2" : abs >= 1e4 ? "u1" : abs >= 100 ? "u0" : "uc").format(value);
}

function nxV3Pnl(value) {
  if (!Number.isFinite(value)) return "—";
  return (value > 0 ? "+" : value < 0 ? "−" : "") + nxV3Usd(Math.abs(value));
}

function nxV3Pct(value) {
  return Number.isFinite(value) ? nxV3Num(100 * value, 0) + "%" : "—";
}

function nxV3Ago(seconds) {
  if (!Number.isFinite(seconds) || !seconds) return "—";
  const d = Math.max(0, Date.now() / 1000 - seconds);
  const [n, en, pt] = d < 3600 ? [Math.max(1, Math.round(d / 60)), "min", "min"] : d < 86400 ? [Math.round(d / 3600), "h", "h"]
    : [Math.round(d / 86400), "d", "d"];
  return nxV3T(`${n}${en} ago`, `há ${n}${pt}`);
}

function nxV3Age(born) {
  if (!Number.isFinite(born) || !born) return "—";
  const h = Math.max(0, Date.now() / 1000 - born) / 3600;
  return h < 48 ? nxV3Num(h, 0) + "h" : nxV3Num(h / 24, 0) + nxV3T("d", " dias");
}

function nxV3Multiple(value) {
  return Number.isFinite(value) ? nxV3Num(value, 2) + "×" : "—";
}

const nxV3Cats = {
  NEW: ["JUST LAUNCHED / NEW TICKER", "RECÉM-LANÇADO / TICKER NOVO"], CURVE: ["ON LAUNCHPAD", "NO LAUNCHPAD"], GRADUATED: ["GRADUATED", "GRADUOU"],
  VOLUME: ["HIGH VOLUME", "VOLUME ALTO"], SUPPORT: ["AT SUPPORT", "NO SUPORTE"],
};
const nxV3Reasons = {
  HONEYPOT_CHECKS_MISSING: ["honeypot checks pending", "verificações de honeypot pendentes"],
  HONEYPOT_SIMULATION_MISSING: ["sale not simulated on-chain", "venda não simulada na blockchain"],
  INDEPENDENCE_NOT_VERIFIED: ["buyer independence not verified", "independência dos compradores não verificada"],
  NO_BUYS_LAST_60_MIN: ["no buys in 24 hours", "sem compras em 24 horas"],
  LIQUIDITY_BELOW_MIN: ["liquidity too low", "liquidez baixa demais"],
  LIQUIDITY_TO_VALUATION_LOW: ["liquidity low for its value", "liquidez baixa para o valor"],
  DRAWDOWN_ABOVE_MAX: ["deep fall from the top", "queda forte desde o topo"],
  DEV_REMOVED_LIQUIDITY: ["the dev took the liquidity out", "o dev tirou a liquidez"], LINKED_TO_RUG: ["linked to a wallet that emptied another pool", "ligado a quem já esvaziou outro pool"],
  POOL_MONEY_LOW: ["almost no real money in the pool", "quase sem dinheiro de verdade no pool"],
  RAPID_DROP: ["fast drop", "queda rápida"],
  VALUATION_BELOW_MIN: ["value below the minimum", "valor abaixo do mínimo"],
  VALUATION_ABOVE_MAX: ["value above US$ 1 million (not a cheap token)", "valor acima de US$ 1 milhão (não é token barato)"],
  VOLUME_24H_LOW: ["no volume", "sem volume"],
  LOW_ACTIVITY_6H: ["few trades in 24h", "poucas negociações em 24h"],
  WASH_TRADING: ["tiny trades in bulk (volume bot)", "negociações minúsculas em massa (robô de volume)"],
  PRICE_COLLAPSE: ["price collapsed", "preço desabou"],
  DEV_SOLD: ["the dev sold", "o dev vendeu"],
  FEW_TRADERS: ["few different traders", "poucas carteiras diferentes negociando"],
  FEW_INDEPENDENT_SELLERS: ["few real sellers", "poucos vendedores reais"],
  HONEYPOT_HOLD_OPEN: ["open honeypot hold", "bloqueio de honeypot em aberto"],
};

// Moment tags, one color each. "On launchpad" is only the launchpad logo, linking to the token there (owner, 18/12/2026).
function nxV3CatTags(token) {
  return (token.cats || []).filter(c => nxV3Cats[c]).map(c => c === "CURVE" && nxV3LpUrl(token) ? nxV3LpLogo(token)
    : `<span class="nx-v3-cat" data-cat="${c}">${nxV3T(...nxV3Cats[c])}</span>`).join("") || "—";
}

// ---- logo squares (launchpad, DEX Screener) and the buy menu (FOMO, Altcoinist, BasedBot: scripts/trade.py)
function nxV3LpUrl(token) {
  const c = nxV3.lp && token.lp && nxV3.lp[token.lp];
  return c ? (c.u ? c.u.replace("{ca}", token.full) : c.s) || null : null;
}

function nxV3LpLogo(token) {
  const c = nxV3.lp && nxV3.lp[token.lp], url = nxV3LpUrl(token);
  if (!url) return "";
  const what = c.u ? nxV3T(`${token.sym} on ${c.n}`, `${token.sym} na ${c.n}`) : nxV3T(`Launched on ${c.n}`, `Lançado na ${c.n}`);
  return `<a class="nx-v3-lg" href="${_(url)}" target="_blank" rel="noopener noreferrer" title="${_(what)}" aria-label="${_(what)}"><img src="${c.lg}" alt="" width="20" height="20" loading="lazy"></a>`;
}

function nxV3DexLogo(token) {
  const c = nxV3.lp && nxV3.lp.dex;
  if (!c || !token.dex) return "";
  const what = nxV3T(`${token.sym} on DEX Screener`, `${token.sym} no DEX Screener`);
  return `<a class="nx-v3-lg" href="${_(token.dex)}" target="_blank" rel="noopener noreferrer" title="${_(what)}" aria-label="${_(what)}"><img src="${c.lg}" alt="" width="20" height="20" loading="lazy"></a>`;
}

function nxV3BuyButton(token) {
  if (typeof nxTrade !== "function" || !token.full) return "";
  if ((nxV3Rej(token) || {}).k === "obs") return `<span class="nx-v3-shop nx-v3-off">${nxV3T("UNDER OBSERVATION · NO BUY", "EM OBSERVAÇÃO · SEM COMPRA")}</span>`;
  if (nxV3Rej(token)) return `<span class="nx-v3-shop nx-v3-off nx-v3-rejbuy">${nxV3T("REJECTED · NO BUY", "REJEITADO · SEM COMPRA")}</span>`;
  if (nxV3LiveFail(token)) return `<span class="nx-v3-shop nx-v3-off" title="${_(nxV3T(...nxV3LiveWhy[nxV3LiveFail(token)]))}">${nxV3T("OUT OF THE FILTER NOW", "FORA DO FILTRO AGORA")}</span>`;
  if (token.acc) return `<span class="nx-v3-shop nx-v3-off">${nxV3T("FULL ANALYSIS RUNNING · NO BUY YET", "ANÁLISE COMPLETA RODANDO · AINDA SEM COMPRA")}</span>`;
  return `<button class="nx-v3-shop" type="button" data-shop="${token.id}" data-tr="${token.id}" aria-haspopup="dialog">${nxV3T("BUY TOKEN ▾", "COMPRAR TOKEN ▾")}</button>`;
}

// Project website and X: only when the project paid its DEX Screener profile (owner, 20/12/2026: "se a dex tiver paga,
// coloque site e o x do projeto"). Same squares as the launchpad and DEX Screener logos, no text.
const nxV3Icon = {
  x: '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#000"/><path fill="#fff" d="M13.6 10.9 19.2 4.5h-1.3l-4.9 5.6-3.9-5.6H4.6l5.9 8.5-5.9 6.7h1.3l5.2-5.9 4.1 5.9h4.5l-6.1-8.8Zm-1.8 2.1-.6-.9-4.8-6.7h2l3.9 5.4.6.9 5 7h-2l-4.1-5.7Z"/></svg>',
  web: '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect width="24" height="24" rx="4" fill="#101a33"/><g fill="none" stroke="#cfe0ff" stroke-width="1.5"><circle cx="12" cy="12" r="7"/><path d="M5 12h14M12 5c2.2 2.1 2.2 11.9 0 14M12 5c-2.2 2.1-2.2 11.9 0 14"/></g></svg>',
};
function nxV3Socials(token) {
  if (nxV3Gone(nxV3Rej(token))) return "";                // a dead account may come back in other hands
  const a = (url, icon, en, pt) => `<a class="nx-v3-lg nx-v3-so" href="${_(url)}" target="_blank" rel="noopener noreferrer nofollow" title="${_(nxV3T(en, pt))}" aria-label="${_(nxV3T(en, pt))}">${icon}</a>`;
  return (token.web ? a(token.web, nxV3Icon.web, `${token.sym} website`, `Site do ${token.sym}`) : "") +
    (token.xu ? a(token.xu, nxV3Icon.x, `${token.sym} on X`, `${token.sym} no X`) : "");
}

// Launchpad logo once per card: in the tags while the token is on the launchpad, else next to DEX Screener.
function nxV3Links(token, inTags) {
  const lp = inTags && (token.cats || []).includes("CURVE") ? "" : nxV3LpLogo(token);
  const all = lp + nxV3DexLogo(token) + nxV3Socials(token);
  return all ? `<span class="nx-v3-lgs">${all}</span>` : "";
}

document.addEventListener("click", e => {
  const el = e.target.closest && e.target.closest(".nx-v3-lg,.nx-v3-shop");
  if (!el) return;
  e.stopPropagation();                    // a logo or buy button inside a clickable row opens only itself
  if (el.classList.contains("nx-v3-shop")) {
    e.preventDefault();
    const t = se[el.dataset.shop];
    t && !nxV3LiveFail(t) && nxTrade(el, t, 1);       // checked again at the click: the live quote may have changed
  }
}, true);

// ---- the hard gate (scripts/radar/token_gate.py) and its live part in the browser.
// Every token here passed the gate when the radar ran. The live DEX Screener quote (same pool, < 30 s) is checked
// again: if liquidity, value or the price fall break the rule now, or nobody bought in the last 24 h, the token leaves the
// radar list and loses the buy button until the quote recovers. Little volume alone never takes out a token of the site
// (owner, 24/12/2026: "somente tokens com mais de 24 horas sem compras entram pra observação"): it is marked and goes last.
const nxV3LiveWhy = {
  liq: ["Liquidity is below the minimum right now.", "A liquidez está abaixo do mínimo agora."],
  money: ["Almost no real money in the pool right now.", "Quase não há dinheiro de verdade no pool agora."],
  vol: ["No volume right now.", "Sem volume agora."],
  dead: ["No buys in the last 24 hours.", "Nenhuma compra nas últimas 24 horas."],
  fall: ["The price collapsed in the last hours.", "O preço desabou nas últimas horas."],
  small: ["The value is below the minimum right now.", "O valor está abaixo do mínimo agora."],
  big: ["The value is above the maximum right now (not a cheap token).", "O valor está acima do máximo agora (não é token barato)."],
  dev: ["The dev group sold or took the liquidity out: the token is out for good.", "O grupo do dev vendeu ou tirou a liquidez: o token saiu de vez."],
  quiet: ["Too few trades in the last 24 hours.", "Poucas negociações nas últimas 24 horas."],
  wash: ["Trades too small on average (volume bot).", "Negociações pequenas demais na média (robô de volume)."],
  gone: ["Red flag: the project vanished (its X account or its website is gone).", "Red flag: o projeto sumiu (a conta no X ou o site dele não existe mais)."],
};
// Fresh DEX Screener quote of the token's own pool (< 30 s), or null.
function nxV3Quote(token) {
  const q = typeof nxMarket === "object" && nxMarket.quotes[nxMarketKey(token)];
  if (!q || !Number.isFinite(q.queriedAt) || Date.now() - q.queriedAt > 30000 || (token.pool && q.pairAddress !== token.pool)) return null;
  return q;
}
// Volume by the standard of the market today (owner, 23/12/2026: "tire do site o valor minimo, deixe apenas que esta sem volume
// ou quando tiver volume alto voce mostra"). The server compares and sends only the level: 0 = no volume, 1 = fine, 2 = high.
function nxV3VolLevel(token) {
  const q = nxV3Quote(token);
  if (q && Number.isFinite(q.volumeLevel)) return q.volumeLevel;
  return Number.isFinite(token.vl) ? token.vl : token.kr && (token.kr.why || []).includes("VOLUME_24H_LOW") ? 0 : null;
}
function nxV3Vol(token, value = token.vol24) {
  return nxV3VolLevel(token) === 0 ? nxV3T("NO VOLUME", "SEM VOLUME") : nxV3Usd(value);
}
function nxV3VolTag(t) {
  if (!Array.isArray(t.cats)) return;
  const rest = t.cats.filter(c => c !== "VOLUME");
  t.cats = nxV3VolLevel(t) === 2 ? rest.concat("VOLUME") : rest;
}
// Tokens vetoed by the live watch of the dev's side wallets (radar/activity.json → veto). A veto never expires.
function nxV3Vetoed(token) {
  const v = nxV3Act.data && nxV3Act.data.veto;
  return !!(token && token.full && Array.isArray(v) && v.some(x => x && x.token === token.full));
}
// The market part of the hard gate, the same rule as scripts/radar/token_gate.market_reasons (fields the quote lacks
// are skipped). The live top 10 (scripts/radar/top10.py) uses the same rule to decide who is in it.
// A token the owner keeps in the ranking (token_gate.KEEP): being quiet does not take it out.
function nxV3Kept(token) { return ((nxV3.gate || {}).keep || []).includes(token.full); }
// On the list with too little trading today ("vol", "quiet" or, for a kept one, any of the others): a mark, never an exit.
function nxV3Quiet(token) { return nxV3LiveFail(token) ? "" : nxV3LiveFail(token, 1) || (token.kth ? "quiet" : ""); }
// After the tokens that have trading (token_gate.thin, the same order as the server's).
function nxV3Thin(token) { return !nxV3Kept(token) && !!nxV3Quiet(token); }
// strict = every rule a new token has to pass; without it, what takes out a token already on the site
function nxV3LiveFail(token, strict) {
  if (nxV3Vetoed(token)) return "dev";
  if (token.kl === 2) return "dev";                     // the live scan found a sale by the dev or a side wallet
  if (token.fl) return "gone";                          // RED FLAG: the project vanished (nxV3Gone)
  const g = nxV3.gate || {};
  const q = nxV3Quote(token);
  if (!q) return "";
  if (Number.isFinite(q.liquidityUsd) && q.liquidityUsd < (g.minLiquidity || 2000)) return "liq";
  if (Number.isFinite(q.poolMoneyUsd) && q.poolMoneyUsd < 1000) return "money";
  const value = Number.isFinite(q.fdv) ? q.fdv : q.marketCap;
  if (Number.isFinite(q.liquidityUsd) && Number.isFinite(value) && value > 0 && q.liquidityUsd / value < (g.minLiqToFdv || .05)) return "liq";
  if (Number.isFinite(value) && value < (g.minFdv || 5000)) return "small";
  if (Number.isFinite(value) && value > (g.maxFdv || 1e6)) return "big";
  const calm = !strict && nxV3Kept(token);
  if (!calm && q.buys24h === 0) return "dead";
  if (strict && q.volumeLevel === 0) return "vol";
  if (!calm && Number.isFinite(q.buys24h) && Number.isFinite(q.sells24h)) {
    const n = q.buys24h + q.sells24h, few = n < (g.minTxns6h || 10);
    if (strict && few) return "quiet";
    if (!few && Number.isFinite(q.volume24h) && q.volume24h / n < (g.minAvgTrade || 5)) return "wash";
  }
  if ((Number.isFinite(q.change5m) && q.change5m <= -(g.rapidDrop || 50)) || (Number.isFinite(q.change1h) && q.change1h <= -40) ||
      (Number.isFinite(q.change6h) && q.change6h <= -50) || (Number.isFinite(q.change24h) && q.change24h <= -70)) return "fall";
  return "";
}

// After each live quote: the radar list, the TOP TOKENS map and table, the feed, the side panel and the terminal map
// follow the live part of the gate. A token that falls out leaves every list and the ones below take its place.
let nxV3LiveSig = "";
function nxV3OnMarket() {
  if (!nxV3) return;
  nxV3LiveValues();
  nxV3Map.at = 0;
  const list = nxV3RadarList(10);
  // redraw when a token leaves or enters, the live top 10 changes or a number shown in the radar list changes
  const fails = te.map(t => nxV3LiveFail(t) ? t.id : "").join(",") + (nxV3.rejOn ? "|" + nxV3RejList().map(t => t.id + nxV3Rej(t).k).join(",") : "");
  const sig = fails + "|" + te.filter(nxV3Quiet).map(t => t.id).join(",") + "|" + nxV3TopSig + "|" +
    list.map(t => [t.id, nxV3Usd(nxV3Value(t)), nxV3Usd(t.liq || null), nxV3Vol(t), nxV3VolLevel(t), t.krf || 0].join(":")).join(",");
  if (sig === nxV3LiveSig) return;
  const first = !nxV3LiveSig;
  nxV3LiveSig = sig;
  document.querySelectorAll("[data-nx-v3-radar]").forEach(el => { el.innerHTML = nxV3RadarTable(+el.dataset.nxV3Radar || 10); });
  document.querySelectorAll("[data-nx-v3-top]").forEach(el => { el.innerHTML = nxV3TopTable(); });
  document.querySelectorAll("[data-nx-v3-rej]").forEach(el => { el.innerHTML = nxV3RejTable(); });
  nxV3P2Draw();
  nxV3Paint();
  nxV3RenderFeed();
  if (ut.view === "tokens" && !(first && !fails.replace(/,/g, ""))) nxV3MapDraw();
  if (ut.view !== "wallet") X("#side").innerHTML = q();
  typeof nxTMlive === "function" && nxTMlive();
}

// The numbers of the radar list follow the live quote of the token's own pool (owner, 21/12/2026: "atualize em tempo
// real esses dados apenas do top 10"). A field the quote lacks keeps the value of the last scan.
function nxV3LiveValues() {
  for (const t of te) {
    if (!t.kl && !t.dp && !t.dpb) continue;
    const q = nxV3Quote(t);
    if (!q) continue;
    const set = (k, v) => { if (Number.isFinite(v)) t[k] = v; };
    set("fdv", q.fdv); set("mcap", q.marketCap); set("liq", q.liquidityUsd); set("vol24", q.volume24h); set("vol1", q.volume1h);
    set("chg1", q.change1h); set("chg24", q.change24h); set("buys1", q.buys1h); set("sells1", q.sells1h); set("px", q.priceUsd);
    t.lq = q.queriedAt;
    if (Number.isFinite(q.volumeLevel)) t.vl = q.volumeLevel;
    nxV3VolTag(t);
  }
}

// ---- live top 10 (scripts/radar/top10.py on GitHub Actions → radar/top10.json → /api/activity `top`)
// Every ~10 minutes the server scans again the tokens of the top 10 (filter, dev, side wallets, dev map) and, when a
// token leaves, scans the one that enters before it is shown. The page follows that list while it is fresh; without it
// (job stopped for 45 min) the list of the last build comes back.
function nxV3Top() {
  const t = nxV3.top10 && nxV3Act.data && nxV3Act.data.top;
  return t && Array.isArray(t.list) && Number.isFinite(t.at) && Date.now() / 1000 - t.at < NXV3_TOP_FRESH ? t : null;
}
// The live Base list (scripts/radar/base_live.py → radar/base.json → /api/activity `base`), the same idea: the server reads
// the dev of every token of the list again and again, a bad one goes to the rejected at once and new ones enter.
function nxV3Base() {
  const t = nxV3.top10 && nxV3Act.data && nxV3Act.data.base;
  return t && Array.isArray(t.list) && Number.isFinite(t.at) && Date.now() / 1000 - t.at < 5400 ? t : null;
}
function nxV3Inject(x, chain = "robinhood") {
  const base = te.find(t => t.v3) || te[0];
  if (!base) return null;
  const t = {};
  for (const [k, v] of Object.entries(base)) t[k] = Array.isArray(v) ? [] : typeof v === "number" ? 0 : typeof v === "string" ? "" : v && typeof v === "object" ? {} : null;
  let sym = x.sym || "$TOKEN";
  if (te.some(o => o.sym === sym)) sym += "·" + x.token.slice(-4).toUpperCase();
  Object.assign(t, {id: "tk" + x.token.slice(2, 10), sym, full: x.token, chain, pool: x.pool || null, v3: 1, s: base.s, c: base.c,
    status: "QUARANTINE", sig: "WATCHLIST", risk: "UNREVIEWED", x: 500, y: 280, comp: [0, 0, 0, 0, 0], e: [], elite: 0, qual: 0, rel: null,
    nw: 0, net: 0, reasons: ["HONEYPOT_SIMULATION_MISSING", "INDEPENDENCE_NOT_VERIFIED"], gate: {}, fl: null, pj: null, kx: 1,
    dex: x.url || "https://dexscreener.com/" + chain + "/" + (x.pool || x.token)});
  te.push(t);
  se[t.id] = t;
  nxV3Node(t, base);
  return t;
}
// The bubble of a token that entered after the build: a copy of the bubble of a token of the build (same look, same
// size), with its own symbol and the same mouse and click behavior as the others.
function nxV3Node(t, base) {
  const tpl = je[base.id];
  if (!tpl || !tpl.g || !tpl.g.parentNode || je[t.id]) return;
  const g = tpl.g.cloneNode(true);
  g.querySelectorAll(".nxlb").forEach(x => x.remove());
  g.setAttribute("data-id", t.id);
  g.classList.remove("hl", "sel");
  const sym = g.querySelector(".sym");
  if (sym) sym.textContent = t.sym;
  tpl.g.parentNode.appendChild(g);
  g.style.display = "";                                                  // the copied bubble may be hidden now: the copy would stay hidden for good
  je[t.id] = {id: t.id, k: "t", d: t, g, r: tpl.r, sp: g.querySelector(".spin"), x: 500, y: 280, s: 1, o: 0, tx: 500, ty: 280, ts: 1, to: 0, ph: 6 * Math.random()};
  if (typeof et !== "undefined" && Array.isArray(et)) et.push(je[t.id]);   // the drawing loop's list of bubbles
  g.addEventListener("mouseenter", ev => { C(t.id); F(t.id, ev); i("tick"); });
  g.addEventListener("mousemove", ev => D(ev));
  g.addEventListener("mouseleave", () => { C(null); F(null); });
  g.addEventListener("click", () => { F(null); P("t", t.id); });
}
// ---- FASE 2 (owner, 24/12/2026): "se o token passar no filtro, de uma atenção a ele, veja se ele está ligado a wallets do
// site, e acrescente o na lista […] fora do top 10, analisar […] gere o dev wallet e depois veja se o cabe no top 10".
// The scan queue finds the wallets of the map that traded an accepted token (api/_scan_links.cjs, only swaps they signed),
// the server scans it in full and gives it a place (scripts/radar/top10.py). Here: its real links, and the board that says
// where each accepted token is in the process.
function nxV3Link(t, links) {
  if (!nxV3.p2 && !nxV3.rot) return;
  let n = 0;
  for (const l of links) {
    const w = nxV3WalletOf(l.a);
    if (!w || t.e.some(e => e.w === w.id)) continue;
    const e = {w: w.id, t: t.id, al: l.h ? Math.round(1000 * l.h / ((w.openUsd || 0) + l.h)) / 10 : 0, rc: l.h ? 1 : .15, d: 0, ch: 0, hl: 0, rv: l.h ? 300 : 150, tw: 0};
    ne.push(e); t.e.push(e); w.e.push(e); n++;
    Xe.push({e, g: null, b: null, f: null, op: 0, top: 0, hid: 1, fd: 1e3 * (2.6 - 1.8 * e.rc), P: X("#edges")});
    w.evidence.push({tokenId: t.id, at: l.at, usd: l.u, ...(l.h ? {open: l.h} : l.s ? {saleUsd: l.s} : {})});
  }
  if (!n) return;
  t.e.forEach(e => { e.tw = 100 / t.e.length; });
  t.elite = t.e.filter(e => ae[e.w].s >= 90).length; t.nw = t.e.length;
  if (typeof nxTMdata === "function") nxTMdata.d = null;                // the terminal's map reads the links again
  if (ut.view === "token" && ut.id === t.id || ut.view === "wallet" && t.e.some(e => e.w === ut.id)) setTimeout(() => { R(); nxV3Sections(); }, 0);
}
function nxV3WalletOf(address) {
  if (!nxV3WalletOf.by) nxV3WalletOf.by = Object.fromEntries(ee.map(w => [w.full, w]));
  return nxV3WalletOf.by[address] || null;
}
const nxV3P2 = {data: null, at: 0, busy: 0, ask: new Set()};
// The queue's own list (GET /api/scan?passed=1, a CDN copy of 1 min): a token accepted a moment ago is there before the
// server's next look. Asked only while the TOP TOKENS page is open.
// `id`: the queue has just accepted this analysis, so the CDN copy is asked for again now.
function nxV3P2Load(id) {
  if (!nxV3.p2 || nxV3P2.busy || document.hidden || !id && Date.now() - nxV3P2.at < 60000) return;
  nxV3P2.busy = 1; nxV3P2.at = Date.now();
  fetch("/api/scan?passed=1" + (id ? "&j=" + encodeURIComponent(id) : ""), {headers: {Accept: "application/json"}, signal: AbortSignal.timeout(8000)}).then(r => r.ok ? r.json() : null).then(d => {
    if (d && Array.isArray(d.tokens)) nxV3P2.data = d.tokens.filter(x => x && /^0x[0-9a-f]{40}$/.test(x.token) && Number.isFinite(x.at)).slice(0, 30);
  }).catch(() => {}).then(() => { nxV3P2.busy = 0; nxV3AccSync(); nxV3P2Draw(); });
}
// An accepted token is on both bubble maps at once (owner, 24/12/2026: "tokens bons entram no mapa de bolhas imediatamente, tanto
// no mapa das wallets quanto no mapa de tokens, deixando o sistema de revisar sempre ativo"): on TOP TOKENS, in green, outside the
// numbered ones, and in the galaxy of each wallet of the site that traded it. It is not on the list yet: the server's full
// analysis goes on, and then it gets a number, turns amber, or leaves. No buy button until then.
const nxV3Acc = {ids: null};
function nxV3AccSync() {
  if (!nxV3.p2 || !nxV3P2.data && !nxV3Top()) return;
  const on = [], now = Date.now() / 1000;
  for (const x of nxV3P2List()) {
    if (x.st !== "wait" && x.st !== "scan" || now - x.at > 24 * 3600) continue;
    const t = x.t || nxV3Inject({token: x.token, sym: x.sym});
    if (!t || t.kl === 1 || nxV3Rej(t)) continue;
    if (t.kx && !nxV3Quote(t) && Number.isFinite(x.fdv)) t.fdv = x.fdv;
    nxV3Link(t, x.lk || []);
    on.push(t);
  }
  const ids = on.map(t => t.id).join(), was = nxV3Acc.ids;
  if (ids === was) return;
  nxV3Acc.ids = ids;
  te.forEach(t => { t.acc = on.includes(t) ? 1 : 0; });
  nxV3Map.at = 0;
  nxV3Paint();
  if (ut.view === "tokens") nxV3MapDraw();
  const fresh = was == null ? [] : on.filter(t => !was.split(",").includes(t.id));
  if (fresh.length && typeof nxToast === "function") nxToast(nxV3T(`${fresh[0].sym} PASSED THE SCAN · ON THE MAP NOW`, `${fresh[0].sym} PASSOU NO SCAN · JÁ ESTÁ NO MAPA`));
}
function nxV3P2Sym(s) { return "$" + String(s || "TOKEN").replace(/^\$/, "").replace(/[^\w .$#·-]/g, "").slice(0, 20); }
// Every accepted token with its state now. The page's own live list has the last word on the place.
function nxV3P2List() {
  if (!nxV3.p2) return [];
  const top = nxV3Top(), out = new Map(), now = Date.now() / 1000;
  for (const x of (top && top.phase2) || []) out.set(x.token, {...x});
  for (const x of nxV3P2.data || []) {
    const had = out.get(x.token);
    if (had) { had.id = x.id || had.id; had.map = x.map; had.qdv = x.dv; if (x.at > had.at) had.at = x.at; if ((x.links || []).length > (had.lk || []).length) had.lk = x.links; }
    else if (now - x.at < 72 * 3600) out.set(x.token, {token: x.token, sym: x.sym, at: x.at, st: "wait", why: [], lk: x.links || [], id: x.id, fdv: x.fdv, map: x.map, qdv: x.dv});
  }
  return [...out.values()].map(x => {
    const t = te.find(o => o.full === x.token), rank = t ? nxV3Rank(t) : null, rej = t && !rank ? nxV3Rej(t) : null;
    const e = {...x, t, sym: t ? t.sym : nxV3P2Sym(x.sym)};
    if (rank) { e.st = rank <= 10 ? "in" : "below"; e.p = rank; }
    else { delete e.p; if (rej) { e.st = rej.k === "perm" ? "out" : "weak"; e.why = rej.why; } else if (e.st === "in" || e.st === "below") e.st = t && t.kl === 1 ? "weak" : "scan"; }
    return e;
  }).sort((a, b) => b.at - a.at);
}
function nxV3P2State(x) {
  const why = (x.why || []).length ? nxV3WhyText(x.why, x.t || {chain: "robinhood"}) : "";
  return {
    in: ["ok", nxV3T("IN THE TOP 10", "ENTROU NO TOP 10") + ` · #${x.p}`, nxV3T("The full analysis came out clean and it has the strength to be among the ten.", "A análise completa saiu limpa e ele tem força para estar entre os dez.")],
    below: ["watch", nxV3T("OUTSIDE THE TOP 10", "FORA DO TOP 10") + ` · #${x.p}`, nxV3T("On the list, clean. It moves up if it gains strength or if one of the ten leaves.", "Na lista, limpo. Sobe se ganhar força ou se um dos dez sair.")],
    scan: ["run", nxV3T("FULL ANALYSIS RUNNING", "ANÁLISE COMPLETA RODANDO"), nxV3T("Filter, dev, side wallets and dev map, all over again, before it gets a place.", "Filtro, dev, carteiras laterais e mapa do dev, tudo de novo, antes de ter um lugar.")],
    wait: ["run", nxV3T("WAITING FOR THE FULL ANALYSIS", "ESPERANDO A ANÁLISE COMPLETA"), nxV3T("It passed in the scan queue. The server analyses it in full before it gets a place.", "Passou na fila do scan. O servidor faz a análise completa antes de ele ter um lugar.")],
    weak: ["watch", nxV3T("WEAK MARKET NOW", "MERCADO FRACO AGORA"), (why ? why[0].toUpperCase() + why.slice(1) + ". " : "") + nxV3T("It is still followed.", "Continua sendo acompanhado.")],
    out: ["no", nxV3T("FAILED THE FULL ANALYSIS", "REPROVADO NA ANÁLISE COMPLETA"), why ? why[0].toUpperCase() + why.slice(1) + "." : ""],
  }[x.st];
}
function nxV3P2Board() {
  const list = nxV3P2List();
  if (!list.length) return `<p class="note">${nxV3T("No token passed in the scan queue in the last 3 days. When one passes, it shows up here with each step: the site's wallets in it, the dev map, the server's full analysis and whether it fits in the TOP 10.",
    "Nenhum token passou na fila do scan nos últimos 3 dias. Quando um passar, ele aparece aqui com cada passo: as carteiras do site nele, o mapa do dev, a análise completa do servidor e se ele cabe no TOP 10.")}</p>`;
  return `<div class="nx-v3-p2">${list.map(x => {
    const [css, head, text] = nxV3P2State(x), t = x.t, lk = x.lk || [], done = x.st === "in" || x.st === "below";
    const step = (st, label) => `<li class="${st}"><i aria-hidden="true">${st === "ok" ? "✓" : st === "no" ? "✕" : ""}</i>${label}</li>`;
    // the server's map of the dev when it has one, else the one the scan queue built (kept for 3 days)
    const dv = !!(t && typeof nxDvOk === "function" && nxDvOk(t)), qm = !dv && x.map && x.qdv && x.st !== "out" && typeof nxDvOpenScan === "function";
    return `<article class="${css}"${t ? ` data-hl="${t.id}"` : ""}><header><b>${_(x.sym)}</b><span class="nx-v3-p2k ${css}">${head}</span><time>${nxV3T("passed", "passou")} ${nxV3Mins(x.at)}</time></header>
      <ol>${step("ok", nxV3T("Filter", "Filtro"))}${step("ok", nxV3T(`Site wallets: ${lk.length}`, `Carteiras do site: ${lk.length}`))}${step(dv || qm || done || x.st === "out" ? "ok" : "run", nxV3T("Dev map", "Mapa do dev"))}${step(done ? "ok" : x.st === "out" ? "no" : x.st === "weak" ? "wait" : "run", nxV3T("Full analysis", "Análise completa"))}${step(done ? "ok" : "wait", nxV3T("Place", "Lugar"))}</ol>
      <p>${_(text)}</p>
      ${lk.length ? `<div class="nx-v3-p2w">${lk.slice(0, 6).map(l => { const w = nxV3WalletOf(l.a); return w ? `<button type="button" data-open="w:${w.id}" data-nav class="${l.h ? "h" : ""}">#${w.rank} · ${w.a}<small>${nxV3T("bought", "comprou")} ${nxV3Usd(l.u)}${l.h ? ` · ${nxV3T("holds", "segura")} ${nxV3Usd(l.h)}` : ""}</small></button>` : ""; }).join("")}${lk.length > 6 ? `<span>+${lk.length - 6}</span>` : ""}</div>` : ""}
      <div class="nx-v3-act">${t && t.kl === 1 ? `<button class="nx-v3-open" data-open="t:${t.id}" data-nav type="button">${nxV3T("OPEN GALAXY ›", "ABRIR GALÁXIA ›")}</button>` : ""}${dv ? nxDvRadarBtn(t) : qm ? `<button class="nx-v3-open nxdv-rbtn" data-p2map="${x.token}" type="button" aria-haspopup="dialog">${nxDvGlyph()}${nxV3T("DEV WALLET ›", "CARTEIRA DO DEV ›")}${nxDvBadge(null, 1)}</button>` : ""}${x.id ? `<button class="nx-v3-open" data-scanq="${_(x.id)}" type="button">${nxV3T("SEE THE SCAN ›", "VER A PESQUISA ›")}</button>` : ""}</div></article>`;
  }).join("")}</div>`;
}
document.addEventListener("click", ev => {
  const b = ev.target.closest && ev.target.closest("[data-p2map]"), x = b && nxV3P2List().find(o => o.token === b.dataset.p2map);
  if (x) nxDvOpenScan({t: x.token, s: x.sym, dv: x.qdv, at: x.map, ok: true, why: []}, b);
});
function nxV3P2Draw() {
  document.querySelectorAll("[data-nx-v3-p2]").forEach(el => { const h = nxV3P2Board(); if (el._h !== h) { el.innerHTML = h; el._h = h; } });
}
if (nxV3 && nxV3.p2) self.nxP2 = {     // for the queue's screens (scripts/scan_queue.js)
  of: address => nxV3P2List().find(x => x.token === address && !(x.st === "wait" && !nxV3Top())) || null,
  // the TVs saw an analysis end well: the token goes on the map without waiting for the next look
  seen: list => { const x = (list || []).find(j => j && j.kind === "token" && j.v === "ok" && !(nxV3P2.data || []).some(o => o.id === j.id || o.token === j.address) && !nxV3P2.ask.has(j.id) && Date.now() - j.doneAt < 6e5); if (x && nxV3P2.data) { nxV3P2.ask.add(x.id); nxV3P2Load(x.id); } },
  wallet: address => { const w = nxV3WalletOf(address); return w ? {id: w.id, rank: w.rank} : null; },
  open: id => P("w", id),
  top: () => { B("tokens"); setTimeout(() => { const s = document.querySelector("[data-nx-v3-p2]"); s && s.closest(".sec").scrollIntoView({block: "start"}); }, 350); },
};
function nxV3ApplyTop() {
  const top = nxV3Top(), bt = nxV3Base();
  const sig = [top, bt].map(d => d ? d.at + ":" + d.list.map(x => x.token + (x.mk ? "+" : "-") + (x.rf || 0)).join() + "|" +
    (d.rejected || []).map(x => x.token + x.rk + x.rj + (x.fn || 0)).join() + "|" + (d.phase2 || []).map(x => x.token + x.st + (x.p || 0)).join() : "").join("||");
  if (sig === nxV3TopSig) return false;
  nxV3TopSig = sig;
  const by = Object.fromEntries(te.map(t => [t.full, t]));
  te.forEach(t => { if (t.kl !== 2) t.kl = 0; t.kr = null; t.bl = t.kth = 0; });
  // numbers of the server's last scan: a token injected now, or one without a live quote
  const nums = (t, x) => {
    if (!t.kx && nxV3Quote(t)) return;
    for (const k of ["fdv", "mcap", "liq", "vol1", "vol24", "chg1", "chg24", "buys1", "sells1", "px", "born", "vl"]) if (Number.isFinite(x[k])) t[k] = x[k];
    if (!t.kx) nxV3VolTag(t);
    if (t.kx) { t.cats = x.cats || []; t.band = x.band; t.dexId = x.dexId; t.pool = x.pool || t.pool; }
  };
  const facts = (t, x) => {
    t.gate = Object.assign({}, t.gate, Object.fromEntries(Object.entries(x.g || {}).filter(([, v]) => v != null)));
    if (x.dv) { t.dv = x.dv; t.dvl = x.dvAt || 1; }
    if (x.web) t.web = x.web;
    if (x.xu) t.xu = x.xu;
    if (x.pj) t.pj = x.pj;
    if (x.lp) t.lp = t.lp || x.lp;
    if (x.lk) nxV3Link(t, x.lk);
    nums(t, x);
  };
  for (const x of bt ? bt.list : []) {
    const t = by[x.token] || nxV3Inject(x, "base");
    if (!t) continue;
    by[x.token] = t;
    Object.assign(t, {bl: 1, kth: x.th, bo: x.o ?? t.bo ?? 1e3, br: t.br ?? x.o ?? 1e3, dpb: 1, krf: x.rf, kin: x.in, kmc: x.mc});
    facts(t, x);
  }
  for (const x of (nxV3.rejOn && bt && bt.rejected) || []) {
    const t = by[x.token] || nxV3Inject(x, "base");
    if (!t) continue;
    by[x.token] = t;
    t.kr = x; t.dpb = 1; t.bo ??= 1e3; t.br ??= 1e3;
    if (x.dv) { t.dv = x.dv; t.dvl = x.dvAt || 1; }
    nums(t, x);
  }
  if (!top) return true;
  // TOKENS REJEITADOS: tokens that were on the server's list and fail now (rk perm = out for good, mkt = weak market)
  for (const x of (nxV3.rejOn && top.rejected) || []) {
    const t = by[x.token] || nxV3Inject(x);
    if (!t) continue;
    by[x.token] = t;
    t.kr = x;
    if (x.dv) { t.dv = x.dv; t.dvl = x.dvAt || 1; }
    if (x.lp) t.lp = t.lp || x.lp;
    if (x.lk) nxV3Link(t, x.lk);
    nums(t, x);
  }
  for (const x of top.gone || []) if (by[x.token] && !by[x.token].fl) by[x.token].fl = {why: x.why, at: x.at, g: 1};      // g: never on the list, red in the galaxies only
  for (const x of top.list) {
    const t = by[x.token] || nxV3Inject(x);
    if (!t || t.kl === 2) continue;
    Object.assign(t, {kl: 1, kth: x.th, ko: x.o, km: x.mk, ksc: x.sc, krf: x.rf, kin: x.in, dp: 1});
    facts(t, x);
  }
  // the live scan found a sale (it rejected a token that was clean): out for good on this page too
  for (const e of top.events || []) if (e.k === "out" && (e.why || []).some(w => /SOLD/.test(w)) && by[e.token]) by[e.token].kl = 2;
  return true;
}
// Who is shown: clean on the server's list, its full scan done again in the last 2 hours (the job refreshes the top 10
// first on every run), inside the filter now (live quote, or the server's own market check without a live quote yet).
function nxV3TopOk(t, top) {
  return t.kl === 1 && top.at - (t.krf || 0) <= 2 * 3600 && !nxV3LiveFail(t) && (nxV3Quote(t) ? true : !!t.km);
}

const nxV3Why = {
  NO_BUYS_LAST_60_MIN: ["no buys in the last 24 hours", "nenhuma compra nas últimas 24 horas"], VOLUME_24H_LOW: ["no volume", "sem volume"],
  LOW_ACTIVITY_6H: ["too few trades in 24h", "poucas negociações em 24h"],
  WASH_TRADING: ["volume bot", "robô de volume"], LIQUIDITY_BELOW_MIN: ["liquidity below the minimum", "liquidez abaixo do mínimo"],
  LIQUIDITY_TO_VALUATION_LOW: ["liquidity too low for its value", "liquidez baixa para o valor"], VALUATION_BELOW_MIN: ["value below US$ 5 thousand", "valor abaixo de US$ 5 mil"],
  VALUATION_ABOVE_MAX: ["value above US$ 1 million", "valor acima de US$ 1 milhão"], PRICE_COLLAPSE: ["price collapse", "queda forte do preço"],
  DRAWDOWN_ABOVE_MAX: ["too far below its recent high", "muito abaixo do topo recente"], BELOW_THE_TOP: ["a better-ranked token came in", "um token mais bem colocado entrou"],
  DEV_SOLD: ["the dev sold", "o dev vendeu"], DEV_SIDE_WALLET_SOLD: ["a side wallet of the dev sold", "uma carteira lateral do dev vendeu"],
  DEV_SIBLING_SOLD: ["a wallet of the dev's funder sold", "uma carteira do financiador do dev vendeu"], DEV_SHARED_DEPLOYER: ["launch bot (dev unknown)", "robô de lançamento (dev desconhecido)"],
  DEV_REMOVED_LIQUIDITY: ["the dev took the liquidity out", "o dev tirou a liquidez"], LINKED_TO_RUG: ["linked to a wallet that emptied another pool", "ligado a quem já esvaziou outro pool"],
  POOL_MONEY_LOW: ["almost no real money in the pool", "quase sem dinheiro de verdade no pool"],
  DEV_CONTROLS_LIQUIDITY: ["the dev controls the liquidity", "o dev controla a liquidez"], DEV_CLUSTER_TOO_WIDE: ["dev group too wide", "grupo do dev grande demais"],
  DEEP_TOO_WIDE: ["dev group too wide", "grupo do dev grande demais"], FEW_INDEPENDENT_SELLERS: ["few real sellers", "poucos vendedores reais"],
  FEW_TRADERS: ["few different traders", "poucas carteiras negociando"], NO_TRADES_LAST_60_MIN: ["no trade in the last 24 hours", "nenhuma negociação nas últimas 24 horas"],
  TRANSFER_PAUSABLE: ["transfers can be paused", "transferência pausável"], MINTABLE_BY_OWNER: ["the owner can mint", "o dono pode emitir"],
  HONEYPOT: ["honeypot", "honeypot"], CANNOT_SELL_ALL: ["cannot sell everything", "não dá para vender tudo"], UPGRADEABLE_PROXY: ["upgradeable contract", "contrato atualizável"],
  NO_VOLUME_48H: ["48 hours under observation without a buy", "48 horas em observação sem nenhuma compra"], GOPLUS_NO_DATA: ["contract not checked yet", "contrato ainda não checado"], NO_QUOTE: ["no quote", "sem cotação"],
  X_GONE: ["the project's X account is gone", "a conta do projeto no X sumiu"], SITE_GONE: ["the project's website is offline", "o site do projeto saiu do ar"],
};
function nxV3WhyText(codes) {
  // a day without a buy says it all: the volume and the number of trades do not need words of their own
  const dead = (codes || []).includes("NO_BUYS_LAST_60_MIN");
  const out = (codes || []).filter(c => !(dead && /^(VOLUME_24H_LOW|LOW_ACTIVITY_6H|NO_TRADES_LAST_60_MIN|FEW_)/.test(c))).map(c => nxV3Why[c]).map(x => x ? nxV3T(...x) : null).filter(Boolean);
  return out.length ? out.slice(0, 2).join(", ") : nxV3T("did not pass the filter", "não passou no filtro");
}
function nxV3Mins(sec) {
  if (!Number.isFinite(sec)) return "—";
  const m = Math.max(0, Math.round((Date.now() / 1000 - sec) / 60));
  if (m >= 120) return nxV3T(`${Math.round(m / 60)} h ago`, `há ${Math.round(m / 60)} h`);
  return m < 1 ? nxV3T("just now", "agora") : nxV3T(`${m} min ago`, `há ${m} min`);
}
// Status line above the radar list: the job, what it is scanning now and the last entries and exits.
function nxV3TopBar() {
  const top = nxV3Top();
  if (!nxV3.top10) return "";
  if (!top) return `<div class="nx-v3-live off"><b>${nxV3T("TOP 10", "TOP 10")}</b><span>${nxV3T("live scan unavailable right now: list of the last radar run", "scan ao vivo indisponível agora: lista da última rodada do radar")}</span></div>`;
  const sym = x => _(String(x.sym || "").replace(/^\$?/, "$"));
  const p2 = top.scanning && nxV3.p2 && (top.phase2 || []).some(x => x.token === top.scanning.token);
  const scan = top.scanning ? `<span class="nx-v3-scan"><i aria-hidden="true"></i>${p2 ? nxV3T("PHASE 2", "FASE 2") : nxV3T("SCANNING", "ANALISANDO")} <b>${sym(top.scanning)}</b> · ${p2 ? nxV3T("passed in the scan queue: full analysis before it gets a place", "passou na fila do scan: análise completa antes de ter um lugar") : nxV3T("entering the top 10: filter, dev, side wallets", "entrando no top 10: filtro, dev, carteiras laterais")}</span>` : "";
  const bt = nxV3Base();
  const ev = (top.events || []).concat(bt ? (bt.events || []).map(e => ({...e, chain: "base"})) : []).sort((a, b) => b.at - a.at).filter(e => e.at > top.at - 6 * 3600).filter(e => nxV3.p2 || e.k !== "acc" && e.k !== "below").slice(0, nxV3.p2 ? 4 : 3).map(e => e.k === "acc"
    ? `<span class="acc">★ ${sym(e)} ${nxV3T("passed in the scan queue: phase 2", "passou na fila do scan: fase 2")} · ${nxV3Mins(e.at)}</span>`
    : e.k === "below" ? `<span class="acc">◇ ${sym(e)} ${nxV3T("clean, outside the top 10", "limpo, fora do top 10")} · ${nxV3Mins(e.at)}</span>`
    : e.k === "in"
    ? `<span class="in">↑ ${sym(e)} ${nxV3T("entered", "entrou")} · ${nxV3T("clean scan", "scan limpo")} ${nxV3Mins(e.sc || e.at)}</span>`
    : e.k === "out" ? `<span class="out">↓ ${sym(e)} ${nxV3T("left", "saiu")} · ${_(nxV3WhyText(e.why, e))}</span>`
    : `<span class="rej">✕ ${sym(e)} ${nxV3T("failed the scan", "reprovado no scan")} · ${_(nxV3WhyText(e.why, e))}</span>`).join("");
  return `<div class="nx-v3-live"><div class="nx-v3-lh"><b><i class="dot" aria-hidden="true"></i>${nxV3T("TOP 10 LIVE", "TOP 10 AO VIVO")}</b>
    <span>${nxV3T("quotes every 10 s · full scan every ~10 min · last", "cotação a cada 10 s · scan completo a cada ~10 min · último")} ${nxV3Mins(top.at)}</span></div>
    ${scan}${ev ? `<div class="nx-v3-ev">${ev}</div>` : ""}</div>`;
}
function nxV3QuietChip(t) {
  const q = nxV3Quiet(t);
  return q ? `<span class="nx-v3-qt">${q === "vol" ? nxV3T("NO VOLUME NOW", "SEM VOLUME AGORA") : q === "dead" ? nxV3T("NO BUYS IN 24 HOURS", "SEM COMPRA EM 24 HORAS") : nxV3T("FEW TRADES NOW", "POUCAS NEGOCIAÇÕES AGORA")}</span>` : "";
}
function nxV3ScanChip(t) {
  return (t.kl === 1 || t.bl === 1) && t.krf ? `<span class="nx-v3-sc" title="${_(nxV3T("Last full scan of this token (filter, dev, side wallets, dev map)", "Último scan completo deste token (filtro, dev, carteiras laterais, mapa do dev)"))}">SCAN ✓ ${nxV3Mins(t.krf)}</span>` : "";
}

// What the gate checked for this token, in plain words (token panel and Mandy).
function nxV3Checks(token) {
  const g = token.gate || {}, cfg = nxV3.gate || {};
  const fail = nxV3LiveFail(token), low = fail || nxV3Quiet(token);
  // the rows come in one by one and each mark pops when a token panel opens (only the first render of that token animates:
  // the live quotes redraw the panel every few seconds)
  const anim = nxV3._ck !== token.id;
  nxV3._ck = token.id;
  let n = 0;
  const row = (ok, en, pt, extra = "") => `<li class="${ok ? "ok" : "no"}" style="--i:${n++}"><i class="mk" aria-hidden="true">${ok ? "✓" : "✕"}</i> ${_(nxV3T(en, pt))}${extra}</li>`;
  const minLiq = nxV3Usd(cfg.minLiquidity || 2000), vl = nxV3VolLevel(token), vol = nxV3Usd(token.vol24);
  const dev = g.dev === "CLEAN";
  return `<ul class="nx-v3-checks${anim ? " anim" : ""}">
    ${fail === "gone" ? row(false, "RED FLAG: " + nxV3WhyText((nxV3Rej(token) || {}).why), "RED FLAG: " + nxV3WhyText((nxV3Rej(token) || {}).why)) : ""}
    ${row(fail !== "liq", `Liquidity ${nxV3Usd(token.liq || null)} (minimum ${minLiq})`, `Liquidez ${nxV3Usd(token.liq || null)} (mínimo ${minLiq})`)}
    ${low === "vol" || vl === 0 ? row(false, "No volume", "Sem volume") : vl === 2 ? row(true, `High volume: ${vol} in 24h`, `Volume alto: ${vol} em 24h`) : row(true, `24h volume ${vol}`, `Volume 24h ${vol}`)}
    ${row(low !== "dead", `Last trade ${nxV3Ago(g.lt)} · buys in the last 24 hours`, `Última transação ${nxV3Ago(g.lt)} · compras nas últimas 24 horas`)}
    ${row(dev, dev ? `Dev never sold${g.bn ? " (burned " + g.bn + "×)" : ""}` : "Dev not verified", dev ? `Dev nunca vendeu${g.bn ? " (queimou " + g.bn + "×)" : ""}` : "Dev não verificado",
      typeof nxDvMini === "function" ? nxDvMini(token) : "")}
    ${fail === "dev" ? row(false, nxV3LiveWhy.dev[0], nxV3LiveWhy.dev[1])
      : token.dp || token.dpb ? (g.dl ? row(true, `Side wallets of the dev: ${g.dl} ${g.dl === 1 ? "wallet" : "wallets"} linked to him by ETH or token transfers, none sold${Number.isFinite(g.dh) ? ` · the group holds ${nxV3Num(g.dh, 1)}% of the supply` : ""}`,
          `Carteiras laterais do dev: ${g.dl} ${g.dl === 1 ? "carteira ligada" : "carteiras ligadas"} a ele por envios de ETH ou de token, nenhuma vendeu${Number.isFinite(g.dh) ? ` · o grupo segura ${nxV3Num(g.dh, 1)}% da oferta` : ""}`)
        : row(true, `Side wallets of the dev: he funded no wallet from 3 h before to 1 h after the launch${Number.isFinite(g.dh) ? ` · he holds ${nxV3Num(g.dh, 1)}% of the supply` : ""}`,
          `Carteiras laterais do dev: ele não abasteceu nenhuma carteira de 3 h antes a 1 h depois do lançamento${Number.isFinite(g.dh) ? ` · ele segura ${nxV3Num(g.dh, 1)}% da oferta` : ""}`))
      : row(false, "Side wallets of the dev not checked yet (only the radar list is checked deep)", "Carteiras laterais do dev ainda não checadas (só a lista do radar passa pela análise profunda)")}
    ${row(true, "Contract checked: no honeypot, tax or owner trap (GoPlus)", "Contrato checado: sem honeypot, taxa ou trava do dono (GoPlus)")}
    ${token.pj && fail !== "gone" && (token.pj.x || token.pj.w) ? row(true, `Project online: ${[token.pj.x && "X account", token.pj.w && "website"].filter(Boolean).join(" and ")}, checked ${nxV3Mins(token.pj.at)} (every 24 hours)`,
      `Projeto no ar: ${[token.pj.x && "conta no X", token.pj.w && "site"].filter(Boolean).join(" e ")}, conferido ${nxV3Mins(token.pj.at)} (a cada 24 horas)`) : ""}
    ${(token.kl === 1 || token.bl === 1) && token.krf ? row(true, `Full scan ${nxV3Mins(token.krf)}: filter, dev, side wallets and dev map, done again every ~10 min while it is in the top 10`,
      `Scan completo ${nxV3Mins(token.krf)}: filtro, dev, carteiras laterais e mapa do dev, refeito a cada ~10 min enquanto está no top 10`) : ""}
    ${row((g.sl || 0) >= (cfg.minSellers || 8), `${g.sl ?? "—"} real sellers and ${g.tr ?? "—"} different traders in 24h (selling works, not a volume bot)`, `${g.sl ?? "—"} vendedores reais e ${g.tr ?? "—"} carteiras diferentes negociando em 24h (dá para vender, não é robô de volume)`)}
  </ul>`;
}

function nxV3Status(token) {
  if (token.acc && !nxV3LiveFail(token)) return nxV3T("PASSED THE SCAN · FULL ANALYSIS RUNNING", "PASSOU NO SCAN · ANÁLISE COMPLETA RODANDO");
  const live = nxV3LiveFail(token);
  if (live === "dead") return nxV3ObsWord();
  if (token.status === "REJECTED" || nxV3LiveFail(token)) return nxV3T("REJECTED", "REPROVADO");
  if (token.status === "QUARANTINE") return nxV3T("PASSED THE FILTER · WATCH", "PASSOU NO FILTRO · OBSERVAÇÃO");
  return nxV3T("NOT REVIEWED", "SEM REVISÃO");
}

// Mandy: what is known about a token on the map (snapshot facts, never a buy signal).
function nxV3TokenSummary(token) {
  const rank = nxV3Rank(token);
  const where = rank ? nxV3T(`${token.sym} is #${rank} on the low-cap radar right now`, `${token.sym} está em #${rank} no radar de baixo valor agora`)
    : nxV3T(`${token.sym} is on the map`, `${token.sym} está no mapa`);
  const value = token.fdv ?? token.mcap;
  const facts = [
    Number.isFinite(value) ? "FDV " + nxV3Usd(value) : null,
    Number.isFinite(token.liq) && token.liq > 0 ? nxV3T("liquidity ", "liquidez ") + nxV3Usd(token.liq) : null,
    nxV3VolLevel(token) === 0 ? nxV3T("no volume", "sem volume") : Number.isFinite(token.vol24) ? (nxV3VolLevel(token) === 2 ? nxV3T("high 24h volume ", "volume alto em 24h ") : nxV3T("24h volume ", "volume em 24h ")) + nxV3Usd(token.vol24) : null,
  ].filter(Boolean).join(", ");
  const n = token.e.length;
  const linked = nxV3T(`${n} watched ${n === 1 ? "wallet" : "wallets"} traded it`, `${n} ${n === 1 ? "carteira vigiada negociou" : "carteiras vigiadas negociaram"}`);
  const g = token.gate || {}, fail = nxV3LiveFail(token);
  const gate = fail ? nxV3T("It is out of the filter right now: ", "Está fora do filtro agora: ") + nxV3T(...nxV3LiveWhy[fail]) + " "
    : nxV3T(`It passed the filter: dev never sold${token.dp ? ", nor any wallet he funded" : ""}, contract checked, ${g.sl ?? "—"} real sellers in 24h, last trade ${nxV3Ago(g.lt)}. `,
      `Passou no filtro: o dev nunca vendeu${token.dp ? ", nem as carteiras que ele abasteceu" : ""}, contrato checado, ${g.sl ?? "—"} vendedores reais em 24h, última transação ${nxV3Ago(g.lt)}. `);
  return where + (facts ? ": " + facts : "") + ". " + linked + ". " + gate +
    nxV3T(`Status: ${nxV3Status(token)}. Not approved and not a buy signal.`, `Situação: ${nxV3Status(token)}. Não está aprovado e não é sinal de compra.`);
}

function nxV3TopRadar(count) {
  return nxV3RadarList(count).map(t => t.sym);
}

function nxV3Warnings(token) {
  const list = (token.reasons || []).filter(r => nxV3Reasons[r]).map(r => nxV3T(...nxV3Reasons[r]));
  return list.length ? `<p class="note nx-v3-warn">⚠ ${list.map(_).join(" · ")}</p>` : "";
}

function nxV3Value(token) { return Number.isFinite(token.fdv) ? token.fdv : token.mcap; }

// Snapshot values for tokens outside the live quote list (dated, never a zero).
function nxV3Snapshot(token, field) {
  const pick = {priceUsd: token.px || null, marketCap: token.mcap, fdv: token.fdv, liquidityUsd: token.liq || null,
    volume24h: token.vol24, change24h: token.chg24}[field];
  if (field === "time") return nxResearchTime(Date.parse(nxV3.radarAt) / 1000) + " · " + nxV3T("SNAPSHOT", "RECORTE");
  return Number.isFinite(pick) ? nxMarketFormat(pick, field) : "—";
}

// ---- wallet positions (separate asset, loaded when a wallet opens)
// one small file per wallet: opening a wallet downloads only its own trades
function nxV3LoadPositions(id) {
  if (!nxV3 || nxV3Pos.data[id] || nxV3Pos.pending[id] || nxV3Pos.failed[id]) return;
  nxV3Pos.pending[id] = fetch(nxV3.detail + id + ".json", {headers: {Accept: "application/json"}})
    .then(r => r.ok ? r.json() : Promise.reject(Error("positions unavailable")))
    .then(d => { if (!ae[id].swapAt) nxV3Pos.data[id] = d; })
    .catch(() => { nxV3Pos.failed[id] = true; })
    .finally(() => { delete nxV3Pos.pending[id]; if (ut.view === "wallet" && ut.id === id) nxResearchSections(); });
}

// ---- rotation of the map's wallets (owner, 24/12/2026: "Wallets aprovadas entram para a analise para substituir wallets que nao
// sao mais interessantes"). scripts/radar/wallet_rotation.py decides the changes, once a day at 00:00 in Brasília; here the
// approved wallet takes the bubble, the place and the row of the one that left, with its own numbers, trades and token links.
const nxV3Rot = {done: new Set(), sig: ""};
function nxV3RotData() {
  const d = nxV3.rot && nxV3Act.data && nxV3Act.data.wallets;
  return d && d.scoresAt === nxV3.scoresAt && (d.rule || 1) === (nxV3.rule || 1) ? d : null;           // a change counts from the build it was made for
}
function nxV3ApplyWallets() {
  const d = nxV3RotData();
  if (!d) return;
  let n = 0;
  // the wallets of the map the queue read again: their numbers of now, no new build needed
  for (const x of d.now || []) {
    const w = nxV3WalletOf(x.a);
    if (!w || (w.seenAt || 0) >= x.at) continue;
    Object.assign(w, {seenAt: x.at, s: Math.round(10 * x.s) / 10, closed: x.n || 0, wr: x.n ? (x.w || 0) / x.n : null, x2: x.x2 || 0, rpnl: x.pnl || 0, pnl: x.pnl || 0,
      openUsd: x.open || 0, lastAt: x.last || w.lastAt, t24: x.t24 || 0, t7: x.t7 || 0, npos: x.np || w.npos, hd: Number.isFinite(x.hd) ? x.hd : w.hd, performanceScore: Math.round(x.s), pairedTrades: x.n || 0});
    n++;
  }
  for (const x of d.swaps || []) {
    const key = x.out.a + x.in.a;
    if (nxV3Rot.done.has(key)) continue;
    const w = nxV3WalletOf(x.out.a);
    if (!w || nxV3WalletOf(x.in.a)) { nxV3Rot.done.add(key); continue; }
    if (ut.view === "wallet" && ut.id === w.id) continue;         // somebody is reading it: it changes when they leave
    nxV3Rot.done.add(key);
    nxV3Swap(w, x);
    n++;
  }
  if (n) {
    ee.sort((a, b) => b.s - a.s).forEach((w, i) => { w.rank = i + 1; });
    for (const w of ee) {                                         // names and places on the bubbles
      const b = je[w.id], label = nxV3WalletLabel(w);
      if (!b) continue;
      const a1 = b.g.querySelector(".addr"), a2 = b.g.querySelector(".sc");
      if (a1) a1.textContent = w.a;
      if (a2) a2.textContent = label;
      if (b.lb) { b.lb.a.textContent = w.a; if (b.lb.b) b.lb.b.textContent = label; b.lb.w1 = b.lb.w2 = 0; b.lb.s = ""; }
    }
    if (typeof nxTMdata === "function") nxTMdata.d = null;
    setTimeout(() => { R(); nxV3Sections(); if (ut.view !== "wallet") X("#side").innerHTML = q(); typeof nxLbGo === "function" && nxLbGo(); }, 0);
  }
  const sig = d.at + ":" + nxV3Rot.done.size;
  if (sig === nxV3Rot.sig) return;
  nxV3Rot.sig = sig;
  document.querySelectorAll("[data-nx-v3-rot]").forEach(el => { el.innerHTML = nxV3RotBoard(); });
}
function nxV3Swap(w, x) {
  const i = x.in, short = i.a.slice(0, 6) + "..." + i.a.slice(-4), by = nxV3WalletOf.by;
  for (const e of w.e) {                                          // the links of the one that left
    const t = se[e.t], k = ne.indexOf(e), m = Xe.findIndex(o => o.e === e);
    if (t) { t.e = t.e.filter(o => o !== e); t.nw = t.e.length; t.e.forEach(o => { o.tw = 100 / t.e.length; }); }
    if (k >= 0) ne.splice(k, 1);
    if (m >= 0) { [Xe[m].g, Xe[m].b, Xe[m].f].forEach(el => el && el.remove && el.remove()); Xe.splice(m, 1); }
  }
  delete by[w.full];
  const mult = (i.ps || []).map(p => p[6]).filter(Number.isFinite);
  Object.assign(w, {a: short, full: i.a, s: Math.round(10 * i.s) / 10, closed: i.n || 0, wr: i.n ? (i.w || 0) / i.n : null, x2: i.x2 || 0, rpnl: i.pnl || 0, pnl: i.pnl || 0,
    openUsd: i.open || 0, paid: i.paid || 0, delay: i.delay, hd: i.hd, lastAt: i.last, t24: i.t24 || 0, t7: i.t7 || 0, npos: i.np || (i.ps || []).length, sync: 0, meets: 0, src: ["queue"],
    win: mult.length ? Math.round(10 * Math.max(...mult)) / 10 : 0, performanceScore: Math.round(i.s), pairedTrades: i.n || 0, age: (i.t7 || 0) + " TRADES 7D",
    explorer: "https://robinhoodchain.blockscout.com/address/" + i.a, evidence: [], e: [], swapAt: x.at, swapFrom: x.out.a});
  delete w.ein; delete w.xb;
  by[i.a] = w;
  const on = Object.fromEntries(te.map(t => [t.full, t]));
  nxV3Pos.data[w.id] = (i.ps || []).map(p => [on[p[0]] && !nxV3Rej(on[p[0]]) ? on[p[0]].id : "", p[0], on[p[0]] ? on[p[0]].sym : "$" + p[1], p[2] || 0, p[3] || 0, p[4] || 0, p[5] || 0, p[6], null, p[7], p[8] || p[9], p[9],
    null, null, p[10] ? 1 : 0, p[6] != null ? 1 : 0, ""]);
  for (const p of i.ps || []) if (on[p[0]] && p[4] >= 20) nxV3Link(on[p[0]], [{a: i.a, u: p[4], s: p[5] || 0, h: p[7] >= 20 ? p[7] : 0, at: p[8] || p[9]}]);
  w.early = w.e.length;
}
const nxV3RotWhy = {
  FAILED_REVIEW: ["the new reading no longer reaches what the map asks", "a leitura nova não alcança mais o que o mapa pede"],
  SHARED_FUNDER: ["its first money came from the same wallet as another one of the map", "o primeiro dinheiro dela veio da mesma carteira que outra do mapa"],
  IDLE: ["it signed nothing in 7 days", "não assinou nada em 7 dias"],
  NO_TOKENS: ["no token in the filter now", "sem token no filtro agora"],
  SYNCHRONIZED_ENTRIES: ["it buys in the same instant as other wallets", "compra no mesmo instante que outras carteiras"],
  COORDINATED_GROUP: ["it belongs to a coordinated group", "faz parte de um grupo coordenado"],
  SHARED_FUNDING_GROUP: ["it belongs to a group with one funder", "faz parte de um grupo com um só financiador"],
  BOT_HIGH_FREQUENCY: ["it trades like a robot", "opera como robô"],
  NET_LOSS_LOW_WIN_RATE: ["it is losing money", "está no prejuízo"],
  HEAVY_LOSSES: ["heavy losses", "perdas pesadas"],
  NO_DATA: ["no trades to read in 30 days", "sem operações para ler em 30 dias"],
  RAISED_BAR: ["the map asks for more proof now", "o mapa agora pede mais prova"],
};
function nxV3RotChip(a, s, extra) {
  const w = nxV3WalletOf(a), short = a.slice(0, 6) + "..." + a.slice(-4);
  const inner = `<b>${short}</b>${Number.isFinite(s) ? `<i>${s.toFixed(1)}</i>` : ""}${extra ? `<small>${extra}</small>` : ""}`;
  return w ? `<button type="button" data-open="w:${w.id}" data-nav>${inner}</button>` : `<a href="https://robinhoodchain.blockscout.com/address/${a}" target="_blank" rel="noopener noreferrer">${inner}</a>`;
}
function nxV3RotBoard() {
  const d = nxV3RotData(), b = nxV3.rot, why = c => nxV3RotWhy[c] ? nxV3T(...nxV3RotWhy[c]) : "";
  const swaps = d ? d.swaps.slice().reverse() : [], col = (css, title, sub, body) => `<div class="${css}"><h4>${title}</h4>${sub ? `<p>${sub}</p>` : ""}${body}</div>`;
  const none = t => `<p class="note">${t}</p>`;
  let out = `<p class="note">${nxV3T("The review never stops: the side TVs read wallets five by five, some from the map (are they still good?) and some from outside. The ones that pass wait in line, and at midnight in Brasília up to 5 of them take the place of wallets that are no longer interesting. Only with a higher score. Under observation, never a buy signal.",
    "A revisão não para: as mini TVs leem carteiras de 5 em 5, umas do mapa (ainda são boas?) e outras de fora. As que passam ficam na fila e, à meia-noite de Brasília, até 5 delas entram no lugar das que não são mais interessantes. Só com nota maior. Em observação, nunca é sinal de compra.")}</p>`;
  if (swaps.length) out += `<div class="nx-v3-swaps">${swaps.slice(0, 10).map(x => `<div><time>${nxV3Mins(x.at)}</time><span class="in">↑ ${nxV3RotChip(x.in.a, x.in.s, nxV3T("entered", "entrou"))}</span><span class="out">↓ ${nxV3RotChip(x.out.a, x.out.s, nxV3T("left", "saiu") + (why(x.out.why) ? ": " + why(x.out.why) : ""))}</span></div>`).join("")}</div>`;
  if (d) {
    const left = Math.max(0, (d.nextTurn || 0) - Date.now() / 1000), hm = left > 3600 ? `~${Math.round(left / 3600)} h` : `~${Math.max(1, Math.round(left / 60))} min`;
    out += `<div class="nx-v3-rot">` +
      col("line", nxV3T("WAITING TO ENTER", "NA FILA PARA ENTRAR"), nxV3T(`next change in ${hm}`, `próxima troca em ${hm}`), d.line.length ? d.line.slice(0, 8).map(x => nxV3RotChip(x.a, x.s, x.st !== "ready" ? nxV3T("checking who funded it", "conferindo quem financiou") : x.live ? nxV3T("ready", "pronta") : nxV3T("ready · waits for a token of its own that passes the filter", "pronta · espera um token dela que passe no filtro"))).join("") : none(nxV3T("Nobody in line right now.", "Ninguém na fila agora."))) +
      col("weak", nxV3T("MAY LEAVE", "PODEM SAIR"), nxV3T(`${d.weak.length} of ${d.map}`, `${d.weak.length} de ${d.map}`), d.weak.length ? d.weak.slice(0, 8).map(x => nxV3RotChip(x.a, x.s, why(x.why))).join("") : none(nxV3T("Nobody flagged.", "Nenhuma marcada."))) +
      col("no", nxV3T("PASSED IN THE QUEUE, STOPPED HERE", "PASSARAM NA FILA, PARARAM AQUI"), nxV3T("independence check", "checagem de independência"), d.refused.length ? d.refused.slice(0, 6).map(x => nxV3RotChip(x.a, x.s, why(x.why))).join("") : none(nxV3T("None.", "Nenhuma."))) + `</div>`;
  }
  if (b && b.at && (b.in.length || b.out.length)) {
    const day = nxResearchTime(Date.parse(b.at) / 1000), left = b.out.map(x => nxV3RotChip(x.a, null, b.bar ? "" : why(x.why))).join("");
    out += b.bar      // the bar went up (wallets_v3.RULE): one line, and the list for whoever wants it
      ? `<p class="nx-v3-bar"><b>${nxV3T("THE MAP ASKS FOR MORE NOW", "O MAPA AGORA PEDE MAIS")}</b> ${nxV3T("Fewer wallets, with a longer record and a profit that did not come from one single trade. The ones that left can come back when their own record grows.", "Menos carteiras, com mais histórico e um lucro que não veio de uma operação só. As que saíram podem voltar quando o histórico delas crescer.")}</p>
        <details class="nx-v3-rotb"><summary>${nxV3T(`${b.out.length} wallets left`, `${b.out.length} carteiras saíram`)}${b.in.length ? nxV3T(` · ${b.in.length} entered`, ` · ${b.in.length} entraram`) : ""} · ${day}</summary><div class="nx-v3-rot all"><div class="weak">${left}</div></div></details>`
      : `<details class="nx-v3-rotb"${d && swaps.length ? "" : " open"}><summary>${nxV3T(`LAST FULL READING · ${day} · ${b.in.length} entered, ${b.out.length} left`,
        `ÚLTIMA LEITURA COMPLETA · ${day} · ${b.in.length} entraram, ${b.out.length} saíram`)}</summary><div class="nx-v3-rot two">` +
        col("line", nxV3T("ENTERED", "ENTRARAM"), "", b.in.map(x => nxV3RotChip(x.a, x.s)).join("") || none("—")) +
        col("weak", nxV3T("LEFT", "SAÍRAM"), "", left || none("—")) + `</div></details>`;
  }
  return out;
}

function nxV3WalletLabel(wallet) {
  return `#${wallet.rank} · ${wallet.s.toFixed(1)}`;
}

function nxV3WalletSummary(wallet) {
  const wr = Number.isFinite(wallet.wr) ? nxV3Pct(wallet.wr) : "—";
  return nxV3T(
    `Wallet ${wallet.a}, number ${wallet.rank} on ${wallet.net === "base" ? "Base" : "Robinhood Chain"}. NEXORA Score ${wallet.s.toFixed(1)}. ` +
      `${wallet.closed} closed positions in 30 days, ${wr} in profit, realized result ${nxV3Pnl(wallet.rpnl)}.`,
    `Carteira ${wallet.a}, número ${wallet.rank} na ${wallet.net === "base" ? "Base" : "Robinhood Chain"}. NEXORA Score ${wallet.s.toFixed(1)}. ` +
      `${wallet.closed} posições fechadas em 30 dias, ${wr} no lucro, resultado realizado ${nxV3Pnl(wallet.rpnl)}.`
  ) + (typeof nxWiSay === "function" ? nxWiSay(wallet) : "");
}

function nxV3Tooltip(node) {
  const item = node.d;
  if (node.k === "w") {
    return `<h5>${_(item.a)}</h5><div>${nxResearchWalletTag(item)}</div>
      <div>NEXORA SCORE<span>${item.s.toFixed(1)}</span></div>
      <div>${nxV3T("CLOSED POSITIONS · 30D", "POSIÇÕES FECHADAS · 30D")}<span>${item.closed}</span></div>
      <div>${nxV3T("IN PROFIT", "NO LUCRO")}<span>${nxV3Pct(item.wr)}</span></div>
      <div>${nxV3T("REALIZED RESULT", "RESULTADO REALIZADO")}<span>${nxV3Pnl(item.rpnl)}</span></div>
      <div>${nxV3T("HOLDING NOW", "SEGURANDO AGORA")}<span>${nxV3Usd(item.openUsd)}</span></div>
      ${typeof nxWiTag === "function" ? `<div>${nxV3T("USUALLY STAYS", "COSTUMA FICAR")}<span>${nxWiTag(item, 1)}</span></div>` : ""}
      <div>${nxV3T("LAST TRADE", "ÚLTIMA OPERAÇÃO")}<span>${nxV3Ago(item.lastAt)}</span></div>
      <em>${nxV3T("WATCHLIST · NOT APPROVED", "EM OBSERVAÇÃO · NÃO APROVADA")}</em>`;
  }
  const rj = nxV3Rej(item);
  return `<h5>${_(item.sym)}</h5>${rj ? `<div class="nx-v3-tiprej ${rj.k}">${rj.k === "obs" ? nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO") : nxV3T("REJECTED", "REJEITADO")} · ${_(nxV3WhyText(rj.why, item))}</div>` : ""}<div>${item.chain === "base" ? "Base" : "Robinhood Chain"}</div>
    <div>${nxV3T("VALUE (FDV)", "VALOR (FDV)")}<span>${nxV3Usd(nxV3Value(item))}</span></div>
    <div>${nxV3T("LIQUIDITY", "LIQUIDEZ")}<span>${nxV3Usd(item.liq || null)}</span></div>
    <div>${nxV3T("24H VOLUME", "VOLUME 24H")}<span>${nxV3Vol(item)}</span></div>
    <div>${nxV3T("AGE", "IDADE")}<span>${nxV3Age(item.born)}</span></div>
    <div>${nxV3T("LINKED WALLETS", "CARTEIRAS LIGADAS")}<span>${item.e.length}${typeof nxWiCount === "function" ? nxWiCount(item) : ""}</span></div>
    <div>${nxV3T("DEX SCREENER PRICE", "PREÇO DEX SCREENER")}<span>${nxMarketSlot(item, "priceUsd")}</span></div>
    <em>${nxV3Rank(item) ? "RADAR #" + nxV3Rank(item) + " · " : ""}${nxV3Status(item)}</em>`;
}

function nxV3Hint() {
  if (ut.view === "wallet") return nxV3T("Everything this wallet traded in the last 30 days, straight from the chain.",
    "Tudo o que essa carteira negociou nos últimos 30 dias, direto da blockchain.");
  if (ut.view === "token") return nxV3T("These watched wallets traded this token. Gold line = still holding.",
    "Essas carteiras vigiadas negociaram este token. Linha dourada = ainda segura.");
  return nxV3T("Robinhood wallets ranked by NEXORA Score, plus the low-cap token radar.",
    "Carteiras da Robinhood pela NEXORA Score e o radar de tokens de baixo valor de mercado.");
}

// ---- side panel
function nxV3Sidebar() {
  if (ut.view === "wallet") {
    const w = ae[ut.id];
    return `<h3>${nxV3T("WALLET UNDER WATCH", "CARTEIRA VIGIADA")}</h3>
      ${st("NEXORA SCORE", w.s.toFixed(1) + " · #" + w.rank, 1)}
      ${st(nxV3T("NETWORK", "REDE"), nxResearchWalletTag(w) + (w.xb ? ` <span class="nx-history-tag" data-network="base">+ Base</span>` : ""))}
      ${w.ein && w.ein.length ? `<div class="kv nx-v3-mom"><b>${nxV3T("EARLY IN (BASE TOKENS THAT ROSE THE MOST)", "ENTROU CEDO (TOKENS DA BASE QUE MAIS SUBIRAM)")}</b><span>${w.ein.map(x => `<span class="nx-v3-ein">${_(x)}</span>`).join(" ")}</span></div>` : ""}
      ${st(nxV3T("TOKENS TRADED · 30D", "TOKENS NEGOCIADOS · 30D"), w.npos)}
      ${st(nxV3T("CLOSED POSITIONS", "POSIÇÕES FECHADAS"), w.closed)}
      ${st(nxV3T("IN PROFIT", "NO LUCRO"), nxV3Pct(w.wr))}
      ${st(nxV3T("2× OR MORE", "2× OU MAIS"), w.x2)}
      ${st(nxV3T("REALIZED RESULT", "RESULTADO REALIZADO"), nxV3Pnl(w.rpnl))}
      ${st(nxV3T("HOLDING NOW", "SEGURANDO AGORA"), nxV3Usd(w.openUsd))}
      ${typeof nxWiTag === "function" && nxWiStyle(w) ? st(nxV3T("STAYS", "FICA"), nxWiTag(w, 1)) : ""}
      ${st(nxV3T("TRADES · 24H / 7D", "OPERAÇÕES · 24H / 7D"), w.t24 + " / " + w.t7)}
      ${st(nxV3T("LAST TRADE", "ÚLTIMA OPERAÇÃO"), nxV3Ago(w.lastAt))}
      ${w.swapAt ? st(nxV3T("ENTERED THE MAP", "ENTROU NO MAPA"), nxV3Mins(w.swapAt)) : w.seenAt ? st(nxV3T("READ AGAIN", "LIDA DE NOVO"), nxV3Mins(w.seenAt)) : ""}
      ${(w.e || []).length ? "" : `<p class="note nx-v3-warn">${nxV3T("None of this wallet's tokens passes the NEXORA filter right now (liquidity, volume, contract, dev never sold), so the map shows no token. Its trades are in the table below.",
        "Nenhum token desta carteira passa no filtro da NEXORA agora (liquidez, volume, contrato, dev que nunca vendeu), então o mapa não mostra token. As operações estão na tabela abaixo.")}</p>`}
      ${w.sync ? `<p class="note nx-v3-warn">⚠ ${nxV3T("Entered the same tokens in the same block as other wallets. Watch for coordination.",
        "Entrou nos mesmos tokens no mesmo bloco que outras carteiras. Atenção a coordenação.")}</p>` : ""}
      <p class="note">${nxV3T("Watchlist, not approved: buyer independence can't be verified from public data. Result after fees and gas.",
        "Em observação, não aprovada: a independência não dá para confirmar com dados públicos. Resultado depois de taxas e gás.")}</p>`;
  }
  if (ut.view === "token") {
    const t = se[ut.id], rank = nxV3Rank(t);
    return `<h3>${rank ? "RADAR · #" + rank : nxV3T("TOKEN IN WATCHED WALLETS", "TOKEN DAS CARTEIRAS VIGIADAS")}</h3>
      ${nxV3RejBanner(t)}
      ${st("STATUS", `<span class="nx-v3-st">${nxV3Rej(t) ? nxV3Rej(t).k === "obs" ? nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO") : nxV3T("REJECTED", "REJEITADO") : nxV3Status(t)}</span>`, 1)}
      ${st(nxV3T("NETWORK", "REDE"), `<span class="nx-history-tag" data-network="${t.chain === "base" ? "base" : "robinhood"}">${t.chain === "base" ? "Base" : "Robinhood Chain"}</span>`)}
      <div class="kv nx-v3-mom"><b>${nxV3T("MOMENT", "MOMENTO")}</b><span>${nxV3CatTags(t)}</span></div>
      <div class="nx-v3-act nx-v3-side">${nxV3Links(t, 1)}${nxV3BuyButton(t)}</div>
      ${typeof nxDvCard === "function" ? nxDvCard(t) : ""}
      ${st(nxV3T("LINKED WALLETS", "CARTEIRAS LIGADAS"), t.e.length)}
      ${st(typeof nxWiToken === "function" && nxWiToken(t).live ? nxV3T("STILL IN · NOW", "AINDA DENTRO · AGORA") : nxV3T("HOLDING NOW", "SEGURANDO AGORA"), typeof nxWiToken === "function" && nxWiToken(t).live ? nxWiToken(t).i + " " + nxV3T("of", "de") + " " + t.e.length : t.e.filter(e => e.rc > .5).length)}
      ${st(nxV3T("AGE", "IDADE"), nxV3Age(t.born))}
      ${st(nxV3T("BUYS / SELLS · 1H", "COMPRAS / VENDAS · 1H"), nxV3Num(t.buys1) + " / " + nxV3Num(t.sells1))}
      ${Number.isFinite(t.dd) ? st(nxV3T("BELOW 72H TOP", "ABAIXO DO TOPO DE 72H"), nxV3Num(t.dd, 1) + "%") : ""}
      ${st(nxV3T("HOLDERS", "HOLDERS"), Number.isFinite(t.gate?.hc) && t.gate.hc ? nxV3Num(t.gate.hc) : "—")}
      <div class="kv nx-v3-mom"><b>${nxV3T("FILTER", "FILTRO")}</b></div>${nxV3Checks(t)}
      ${nxV3Warnings(t)}
      <p class="note">${nxV3T("Observation only: not approved and not a buy signal.", "Só observação: não aprovado e não é sinal de compra.")}</p>
      ${nxMarketPanel(t)}`;
  }
  const radar = nxV3RadarList(100).length;
  return `<h3>${nxV3T("NEXORA RADAR", "RADAR NEXORA")}</h3>
    ${st(nxV3T("WALLETS ON THE MAP", "CARTEIRAS NO MAPA"), ee.length, 1)}
    ${nxV3.base ? st(nxV3T("ROBINHOOD · BASE", "ROBINHOOD · BASE"), `${ee.length - nxV3.base.kept} · ${nxV3.base.kept}`) : ""}
    ${st(nxV3T("WALLETS CHECKED", "CARTEIRAS ANALISADAS"), nxV3Num(nxV3.universe + (nxV3.base ? nxV3.base.checked : 0)))}
    ${st(nxV3T("TAKEN OUT", "RETIRADAS"), nxV3Num(nxV3.rejected))}
    ${st(nxV3T("TOKENS ON THE MAP", "TOKENS NO MAPA"), te.length + (nxV3.base && nxV3.base.tokens ? ` <small>(${nxV3.base.tokens} Base)</small>` : ""))}
    ${st(nxV3T("ON THE RADAR", "NO RADAR"), radar)}
    ${nxV3.rejOn ? st(nxV3T("REJECTED", "REJEITADOS"), nxV3RejList().length) : ""}
    ${st(nxV3T("LINKS", "LIGAÇÕES"), nxV3Num(ne.length))}
    ${st(nxV3T("SCORES FROM", "NOTAS DE"), `<i class="nx-dt" style="font-style:normal">${nxResearchTime(Date.parse(nxV3.scoresAt) / 1000)}</i>`)}
    ${st(nxV3T("LIVE ACTIVITY", "ATIVIDADE AO VIVO"), `<span data-nx-v3-feed-status>${nxV3FeedStatus()}</span>`)}
    <p class="note">${nxV3T("No token is approved: the radar is a watchlist, not a recommendation.",
      "Nenhum token está aprovado: o radar é observação, não recomendação.")}</p>`;
}

// ---- sections under the map
function nxV3PositionsTable(wallet) {
  const rows = nxV3Pos.data[wallet.id];
  if (!rows) {
    if (nxV3Pos.failed[wallet.id]) return `<p class="note">${nxV3T("Couldn't load the trades now. Try again later.", "Não deu para carregar as operações agora. Tente de novo mais tarde.")}</p>`;
    nxV3LoadPositions(wallet.id);
    return `<p class="note">${nxV3T("Loading trades…", "Carregando operações…")}</p>`;
  }
  const body = rows.map(([tid, address, sym, buys, sells, buyUsd, sellUsd, multiple, realized, openUsd, firstAt, lastAt, firstTx, lastTx, closed, , ch]) => {
    const explorer = ch === "b" ? "https://basescan.org/tx/" : "https://robinhoodchain.blockscout.com/tx/";
    const token = tid && se[tid];
    const name = token ? `<button data-open="t:${tid}" data-nav type="button">${_(sym)} ↗</button>`
      : `<span class="nx-v3-off" title="${nxV3T("Outside the NEXORA filter: no link", "Fora do filtro da NEXORA: sem link")}">${_(sym)}</span>`;
    const result = closed && Number.isFinite(multiple) ? nxV3Multiple(multiple) : sells ? nxV3T("PARTIAL", "PARCIAL") : nxV3T("OPEN", "ABERTA");
    const links = [firstTx && `<a href="${explorer}${firstTx}" target="_blank" rel="noopener noreferrer">${nxV3T("Buy", "Compra")}</a>`,
      lastTx && `<a href="${explorer}${lastTx}" target="_blank" rel="noopener noreferrer">${nxV3T("Sell", "Venda")}</a>`].filter(Boolean).join(" · ");
    return `<tr${token ? ` data-hl="${tid}"` : ""}><td>${name}</td><td>${firstAt ? nxV3Ago(firstAt) : "—"}</td>
      <td class="n">${nxV3Usd(buyUsd || null)}</td><td class="n">${sells ? nxV3Usd(sellUsd) : "—"}</td>
      <td class="n">${result}</td><td class="n">${nxV3Pnl(realized)}</td><td class="n">${Number.isFinite(openUsd) && openUsd >= 1 ? nxV3Usd(openUsd) : "—"}</td>
      <td>${links || "—"}</td></tr>`;
  }).join("");
  return ot([["TOKEN"], [nxV3T("FIRST BUY", "1ª COMPRA")], [nxV3T("BOUGHT", "COMPROU"), "n"], [nxV3T("SOLD", "VENDEU"), "n"],
    [nxV3T("RESULT", "RESULTADO"), "n"], [nxV3T("REALIZED", "REALIZADO"), "n"], [nxV3T("HOLDS NOW", "SEGURA AGORA"), "n"],
    [nxV3T("TRANSACTIONS", "TRANSAÇÕES")]], body) + (rows.some(r => !(r[0] && se[r[0]])) ? `<p class="note">${nxV3T(
      "Tokens without a link are outside the NEXORA filter today (dev sold, low liquidity, no volume or a failed contract check). They stay here only as this wallet's record.",
      "Tokens sem link estão fora do filtro da NEXORA hoje (dev vendeu, liquidez baixa, sem volume ou contrato reprovado). Ficam aqui só como histórico desta carteira.")}</p>` : "");
}

// The radar list and its top 5 (owner, 20/12/2026: "o top 5 deve ser 100% limpo"): only tokens that passed the deep
// dev check (deep_dev.py: wallets the dev funded never sold) and the live part of the gate. When one leaves, the next
// one is already checked (the radar checks the top 5 and 5 in reserve).
function nxV3RadarList(limit) {
  const top = nxV3Top();
  const list = top ? te.filter(t => t.dpb ? nxV3BaseOk(t) : nxV3TopOk(t, top)).map(t => [t.dpb ? t.bo : t.ko, t])
    : te.filter(t => t.dpb ? nxV3BaseOk(t) : t.rel && t.dp && !nxV3LiveFail(t)).map(t => [t.dpb ? t.br : t.rel, t]);
  return list.map(x => [nxV3Thin(x[1]) ? 1 : 0, ...x]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).slice(0, limit).map(x => x[2]);
}
// Base tokens are on the same list (owner, 21/12/2026: "os tokens da base não aparecem em top token"). A Base token needs its
// own live quote inside the filter (no quote = not shown) and, while the live Base list is fresh, to be on it with a full
// reading of the last 2 hours; its place (bo / br, wallets_v3.base_places) comes from the same relevance as the Robinhood ones.
function nxV3BaseOk(t) {
  const b = nxV3Base();
  return !!nxV3Quote(t) && !nxV3LiveFail(t) && (!b || t.bl === 1 && b.at - (t.krf || 0) <= 2 * 3600);
}
function nxV3Net(t) {
  return `<span class="nx-history-tag" data-network="${t.chain === "base" ? "base" : "robinhood"}">${t.chain === "base" ? "Base" : "Robinhood"}</span>`;
}

// The position shown everywhere is the live one (owner, 21/12/2026: "se o token do top 2 sai, o top 3 vira top 2"):
// the place in the radar list right now, not the number of the last radar run. null = not on the radar list now.
function nxV3Rank(token) {
  const i = nxV3RadarList(100).indexOf(token);
  return i < 0 ? null : i + 1;
}

// TOP TOKENS map (owner, 23/12/2026: "eles precisam entrar e sair […] alterando a cor quando estiver em observação, ao ser
// rejeitado sair"): the radar list, each token on the ring spot of its live position (#1 in the middle), then the tokens
// under observation (a day without a buy), in amber on the outer spots. A rejected token leaves the map. It is drawn
// again only when a token enters, leaves or changes state, never on every quote.
const nxV3Map = {at: 0, list: [], sig: ""};
function nxV3MapList() {
  const now = Date.now();
  if (nxV3Map.at && now - nxV3Map.at < 300) return nxV3Map.list;
  const top = nxV3RadarList(100), on = new Set(top);
  const obs = nxV3.rejOn ? nxV3RejList().filter(t => !on.has(t) && nxV3Rej(t).k === "obs").sort((a, b) => (a.ko ?? a.rel ?? 1e9) - (b.ko ?? b.rel ?? 1e9)) : [];
  const acc = te.filter(t => t.acc && !on.has(t) && !obs.includes(t));      // accepted a moment ago
  nxV3Map.at = now;
  return nxV3Map.list = top.concat(acc, obs);
}
function nxV3MapDraw() {
  const n = nxV3RadarList(100).length, sig = nxV3MapList().map((t, i) => t.id + (i < n ? "" : t.acc ? "a" : "o")).join();
  if (sig === nxV3Map.sig) return;
  nxV3Map.sig = sig;
  R();
  if (typeof NXusr !== "undefined" && !NXusr) { NXvb = nxIV("tokens"); nxSetVB(); }   // nobody moved the map: every token stays in view
  typeof nxLbGo === "function" && nxLbGo();
}
// The view the map opens with: every token of the map and its name, as close as they allow.
function nxV3MapView() {
  const ps = nxV3Ring(nxV3MapList().length), dx = Math.max(150, ...ps.map(p => Math.abs(p[0] - 500))) + 70, dy = Math.max(90, ...ps.map(p => Math.abs(p[1] - 280))) + 44;
  const w = Math.min(1000, Math.max(2 * dx, 2 * dy / .56));
  return w > 930 ? [0, 0, 1000, 560] : [500 - w / 2, 280 - .28 * w, w, .56 * w];
}
const nxV3Rings = {};
function nxV3Ring(n) {
  if (nxV3Rings[n]) return nxV3Rings[n];
  const caps = [1], out = [];
  let sum = 1;
  while (sum < n) { const c = 8 * caps.length - 1; caps.push(c); sum += c; }   // 7, 15, 23…
  const last = caps.length - 1, left = n - (sum - caps[last]);
  if (last > 1 && left < 6) { caps.pop(); caps[last - 1] += left; }   // a few more go on the ring before, not alone on a far one
  const k = caps.length - 1;
  caps.forEach((cap, ri) => {
    const m = Math.min(cap, n - out.length), f = ri / Math.max(2, k);   // a short list stays near the middle
    for (let j = 0; j < m; j++) {
      const a = -Math.PI / 2 + ri * .45 + 2 * Math.PI * j / Math.max(1, m);
      out.push([Math.round(500 + 430 * f * Math.cos(a)), Math.round(280 + 236 * f * Math.sin(a))]);
    }
  });
  return nxV3Rings[n] = out;
}
function nxV3MapPos(token) {
  const list = nxV3MapList(), i = list.indexOf(token);
  return i < 0 ? null : nxV3Ring(list.length)[i];
}

// ---- TOKENS REJEITADOS (owner, 21/12/2026): "tokens bons sobem para o top tokens, tokens ruins caem para os rejeitados".
// Only a token that was approved on the site can be rejected (never one that was always rejected). Two kinds (owner:
// "mercado fraco volta pro top"): perm = out for good (the dev or a wallet linked to him sold, honeypot, contract
// problem); mkt = a weak market now (it goes back to the top when the market passes again). Sources: the server's list
// (scripts/radar/top10.py → top.rejected), and on this page a token of the top list that fails now (live quote, live
// veto of the dev's side wallets, or a sale found by the live scan). A rejected token never shows on the TOP TOKENS
// map (one only under observation does, in amber); it shows red in the wallet galaxies and in the TOKENS REJEITADOS section at the bottom of the TOP TOKENS page (owner,
// 21/12/2026: no menu item or page of its own), and its panel says REJEITADO in big.
const nxV3RejCodes = {liq: ["LIQUIDITY_BELOW_MIN"], money: ["POOL_MONEY_LOW"], dead: ["NO_BUYS_LAST_60_MIN"], fall: ["PRICE_COLLAPSE"],
  small: ["VALUATION_BELOW_MIN"], big: ["VALUATION_ABOVE_MAX"], dev: ["DEV_SIDE_WALLET_SOLD"], wash: ["WASH_TRADING"]};
const nxV3RejSeen = {};          // first time this page saw a token fall (no time from the server)
function nxV3Rej(t) {
  if (!nxV3.rejOn || !t) return null;
  if (t.fl) return {k: "perm", why: t.fl.why.concat(nxV3Vetoed(t) || t.kl === 2 ? ["DEV_SIDE_WALLET_SOLD"] : []), at: t.fl.at, list: !t.fl.g};      // before the server's list: it holds without it too
  if (t.kr && (t.chain === "base" ? nxV3Base() : nxV3Top())) return {k: t.kr.rk || "mkt", why: t.kr.why || [], at: t.kr.rj, ob: t.kr.ob, fn: t.kr.fn, nx: t.kr.nx, list: 1};
  const live = nxV3LiveFail(t);
  if (!live) { delete nxV3RejSeen[t.id]; return null; }
  const at = nxV3RejSeen[t.id] || (nxV3RejSeen[t.id] = Math.floor(Date.now() / 1000));
  // on the TOKENS REJEITADOS list only the tokens that were on the top list (the radar list); the others were approved in
  // the wallet galaxies only: they turn red there
  // with the server's list, only a token on it falls here; one the server discarded (48 h without volume) does not come back
  const list = nxV3Top() && !t.dpb ? !!t.kl : t.dpb && nxV3Base() ? t.bl === 1 : !!(t.dp || t.dpb || t.kl || t.kr);
  return {k: live === "dev" ? "perm" : live === "dead" ? "obs" : "mkt", why: t.kr && t.kr.why || nxV3RejCodes[live], at, list};
}
function nxV3RejList() {
  return te.filter(t => { const r = nxV3Rej(t); return r && r.list && !(!t.dpb && nxV3Top() && nxV3TopOk(t, nxV3Top())); })
    .sort((a, b) => (nxV3Rej(b).at || 0) - (nxV3Rej(a).at || 0) || (a.ko ?? a.rel ?? 1e9) - (b.ko ?? b.rel ?? 1e9));
}
// "check 1 of 4 done · next in ~7 h · 31 h left"
function nxV3ObsText(r) {
  if (!Number.isFinite(r.ob)) return "";
  const now = Date.now() / 1000, h = s => Math.max(1, Math.ceil(s / 3600)), left = r.ob + 48 * 3600 - now;
  if (!Number.isFinite(r.nx)) return left > 0 ? nxV3T(`${h(left)} h left`, `faltam ${h(left)} h`) : "";      // Base: read again on every turn
  return nxV3T(`${r.fn || 0} of 4 checks`, `${r.fn || 0} de 4 checagens`) +
    (Number.isFinite(r.nx) && (r.fn || 0) < 4 && r.nx < r.ob + 48 * 3600 ? r.nx > now ? nxV3T(` · next in ~${h(r.nx - now)} h`, ` · próxima em ~${h(r.nx - now)} h`) : nxV3T(" · next one soon", " · próxima em breve") : "") +
    (left > 0 ? nxV3T(` · ${h(left)} h left`, ` · faltam ${h(left)} h`) : "");
}
// under observation: only a whole day without a single buy puts a token here (owner, 24/12/2026)
function nxV3ObsWord() { return nxV3T("UNDER OBSERVATION · 24 H WITHOUT A BUY", "EM OBSERVAÇÃO · 24 H SEM COMPRA"); }
function nxV3RejKind(r) {
  if (r.k === "obs") return nxV3ObsWord();
  if (nxV3Gone(r)) return nxV3T("RED FLAG · OUT FOR GOOD", "RED FLAG · SAIU DE VEZ");
  return r.k === "perm" ? nxV3T("OUT FOR GOOD", "SAIU DE VEZ") : nxV3T("WEAK MARKET · MAY COME BACK", "MERCADO FRACO · PODE VOLTAR");
}
// RED FLAG: the project vanished (its X or website, read every day by scripts/radar/project_check.py, or token_gate.FLAGGED)
const nxV3Gone = r => !!r && (r.why || []).some(c => c === "X_GONE" || c === "SITE_GONE");
// red bubbles: the wallet galaxies and the token view
function nxV3Paint() {
  for (const t of te) { const n = je[t.id]; if (n && n.g) n.g.classList.toggle("nx-acc", !!t.acc && !nxV3Rej(t)); }
  if (!nxV3.rejOn) return;
  for (const t of te) { const n = je[t.id]; if (n && n.g) { const r = nxV3Rej(t); n.g.classList.toggle("nx-rej", !!r && r.k !== "obs"); n.g.classList.toggle("nx-obs", !!r && r.k === "obs"); } }
}
function nxV3RejBanner(t) {
  const r = nxV3Rej(t);
  if (!r) return "";
  return `<div class="nx-v3-rejb ${r.k}" role="status"><b>${r.k === "obs" ? nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO") : nxV3T("REJECTED", "REJEITADO")}</b>
    <span>${_(nxV3WhyText(r.why, t))}</span><em>${nxV3RejKind(r)}${r.at ? " · " + nxV3Mins(r.at) : ""}</em>
    <small>${r.k === "obs" ? _(nxV3ObsText(r)) + (nxV3ObsText(r) ? ". " : "") + (!Number.isFinite(r.ob) ? nxV3T("Nothing against the token: nobody bought it in the last 24 hours. It goes back to the list with the first buy.", "Nada contra o token: ninguém comprou nas últimas 24 horas. Volta para a lista com a primeira compra.") : nxV3T("Nothing against the token: nobody bought it in the last 24 hours. It is watched for up to 48 hours, with the dev checked again. The first buy brings it back to the list; without any, it is discarded.",
        "Nada contra o token: ninguém comprou nas últimas 24 horas. Fica até 48 horas em observação, com o dev checado de novo. A primeira compra traz ele de volta para a lista; sem nenhuma, é descartado."))
      : nxV3Gone(r) ? nxV3T("The project vanished: nobody answers for the token anymore. The X account and the website of every token are checked every 24 hours, and the one that disappears leaves the TOP TOKENS for good. A vanished team is a warning of its own, even without a sale by the dev.",
        "O projeto sumiu: ninguém mais responde pelo token. O X e o site de todos os tokens são conferidos a cada 24 horas, e o que some sai do TOP TOKENS de vez. Equipe que some já é um alerta, mesmo sem venda do dev.")
      : r.k === "perm" ? nxV3T("It left the TOP TOKENS for good: it never comes back.", "Saiu do TOP TOKENS de vez: não volta mais.")
      : nxV3T("It left the TOP TOKENS while the market is weak. When it passes the filter again, it goes back to the top.",
        "Saiu do TOP TOKENS enquanto o mercado está fraco. Quando passar no filtro de novo, volta para o top.")}</small></div>`;
}
// The map of the section: one red bubble per rejected token (size = linked wallets); a click opens the token.
function nxV3RejMap(list) {
  return `<div class="nx-v3-rejmap">${list.map(t => {
    const r = nxV3Rej(t), d = Math.round(58 + Math.min(34, Math.sqrt(t.e.length) * 11));
    return `<button class="${r.k}" type="button" data-open="t:${t.id}" data-hl="${t.id}" data-nav title="${_(nxV3WhyText(r.why, t))}">
      <i style="width:${d}px;height:${d}px" aria-hidden="true"></i><b>${_(t.sym)}</b>${r.k === "obs" ? `<span class="nx-v3-rejk obs">${nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO")}</span>` : ""}<small>${_(nxV3WhyText(r.why.slice(0, 1), t))}</small></button>`;
  }).join("")}</div>`;
}
function nxV3RejTable() {
  const list = nxV3RejList();
  if (!list.length) return `<p class="note">${nxV3T("No token fell from the top. When one fails (the dev sold, a contract problem or a weak market), it shows up here with the reason.",
    "Nenhum token caiu do top. Quando um reprovar (o dev vendeu, problema no contrato ou mercado fraco), ele aparece aqui com o motivo.")}</p>`;
  const dv = typeof nxDvRadarBtn === "function" && list.some(t => nxDvOk(t));
  const body = list.map(t => {
    const r = nxV3Rej(t);
    return `<tr class="nx-v3-rejr ${r.k}" data-open="t:${t.id}" data-hl="${t.id}" data-nav tabindex="0">
      <td>${_(t.sym)}</td><td><span class="nx-v3-rejk ${r.k}">${r.k === "obs" ? nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO") : nxV3RejKind(r)}</span>${r.k === "obs" && nxV3ObsText(r) ? `<small class="nx-v3-obst">${_(nxV3ObsText(r))}</small>` : ""}</td><td>${nxV3Net(t)}</td><td><b class="nx-v3-rejw">${_(nxV3WhyText(r.why, t))}</b></td>
      <td>${r.at ? nxV3Mins(r.at) : "—"}</td><td class="n">${nxV3Usd(nxV3Value(t))}</td><td class="n">${nxV3Usd(t.liq || null)}</td>
      <td class="n">${nxV3Vol(t)}</td>${dv ? `<td>${nxDvRadarBtn(t)}</td>` : ""}</tr>`;
  }).join("");
  return nxV3RejMap(list) + `<div class="nx-v3-ttbl nx-v3-rejt">` + ot([["TOKEN"], [nxV3T("KIND", "TIPO")], [nxV3T("NETWORK", "REDE")], [nxV3T("REASON", "MOTIVO")], [nxV3T("SINCE", "DESDE")],
    ["FDV", "n"], [nxV3T("LIQUIDITY", "LIQUIDEZ"), "n"], [nxV3T("24H VOLUME", "VOLUME 24H"), "n"]].concat(dv ? [["DEV"]] : []), body) + `</div>`;
}
function nxV3RejNote() {
  return `<p class="note">${nxV3T("Tokens that were on the TOP TOKENS and failed later. Out for good: the dev or a wallet linked to him sold, honeypot, a contract problem or a project that vanished (red flag). Under observation: only a token that went more than 24 hours without a single buy; watched for up to 48 hours, back to the list with the first buy, or discarded. Weak market: liquidity or value below the minimum, price collapse… it goes back to the top by itself when the market passes the filter again. A token that was never approved never shows here. Red in the wallet galaxies.",
    "Tokens que estavam no TOP TOKENS e reprovaram depois. Saiu de vez: o dev ou uma carteira ligada a ele vendeu, honeypot, problema no contrato ou projeto que sumiu (red flag). Em observação: só o token que ficou mais de 24 horas sem nenhuma compra; fica até 48 horas, volta para a lista com a primeira compra ou é descartado. Mercado fraco: liquidez ou valor abaixo do mínimo, queda forte… volta sozinho para o top quando o mercado passar no filtro de novo. Token que nunca foi aprovado nunca aparece aqui. Ficam vermelhos nas galáxias das carteiras.")}</p>`;
}
if (nxV3 && nxV3.rejOn) {
  // no buy for a rejected token: the BUY / TRADE buttons of the map bar, the terminal and the panels stop here
  document.addEventListener("click", ev => {
    const b = ev.target.closest && ev.target.closest("[data-tr],[data-bot]");
    const t = b && se[b.dataset.tr || b.dataset.t];
    if (!t || !nxV3Rej(t)) return;
    ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation();
    typeof nxToast === "function" && nxToast(nxV3Rej(t).k === "obs" ? nxV3T("UNDER OBSERVATION · NO BUY", "EM OBSERVAÇÃO · SEM COMPRA") : nxV3T("REJECTED TOKEN · NO BUY", "TOKEN REJEITADO · SEM COMPRA"));
  }, true);
}

// TOP TOKENS table: the same list and the same live positions as the radar (struck tokens never show).
function nxV3TopTable() {
  const list = nxV3RadarList(100);
  if (!list.length) return `<p class="note">${nxV3T("No token on the radar right now.", "Nenhum token no radar agora.")}</p>`;
  const dv = typeof nxDvRadarBtn === "function" && list.some(t => nxDvOk(t));
  const acc = new Set(nxV3P2List().map(x => x.token));
  const body = list.map((t, i) => `${nxV3.p2 && i === 10 ? `<tr class="nx-v3-cut"><td colspan="${dv ? 10 : 9}">${nxV3T("OUTSIDE THE TOP 10 · clean too: they move up when they gain strength or when one of the ten leaves", "FORA DO TOP 10 · limpos também: sobem quando ganham força ou quando um dos dez sai")}</td></tr>` : ""}<tr data-open="t:${t.id}" data-hl="${t.id}" data-nav tabindex="0">
      <td>#${i + 1} ${_(t.sym)}${acc.has(t.full) ? ` <span class="nx-v3-p2k">${nxV3T("PHASE 2", "FASE 2")}</span>` : ""}</td><td>${nxV3Net(t)}</td><td>${nxV3CatTags(t)}</td><td class="n">${t.e.length}${typeof nxWiCount === "function" ? nxWiCount(t) : ""}</td>
      <td class="n">${nxMarketSlot(t, "fdv")}</td><td class="n">${nxMarketSlot(t, "liquidityUsd")}</td><td class="n">${nxMarketSlot(t, "volume24h")}</td>
      <td>${nxV3Age(t.born)}</td><td>${nxV3Status(t)}</td>${dv ? `<td>${nxDvRadarBtn(t)}</td>` : ""}</tr>`).join("");
  return `<div class="nx-v3-ttbl">` + ot([["TOKEN"], [nxV3T("NETWORK", "REDE")], [nxV3T("MOMENT", "MOMENTO")], [nxV3T("WALLETS", "CARTEIRAS"), "n"], ["FDV", "n"], [nxV3T("LIQUIDITY", "LIQUIDEZ"), "n"],
    [nxV3T("24H VOLUME", "VOLUME 24H"), "n"], [nxV3T("AGE", "IDADE")], ["STATUS"]].concat(dv ? [["DEV"]] : []), body) + `</div>`;
}

function nxV3RadarTable(limit) {
  const list = nxV3RadarList(limit);
  if (!list.length) return nxV3TopBar() + (typeof nxMfBar === "function" ? nxMfBar() : "") + `<p class="note">${nxV3T("No token on the radar right now.", "Nenhum token no radar agora.")}</p>`;
  return nxV3TopBar() + (typeof nxMfBar === "function" ? nxMfBar() : "") + `<div class="nx-v3-radar">${list.map((t, i) => `<div class="nx-v3-rt" data-hl="${t.id}">
      <div class="nx-v3-rh"><b>#${i + 1} ${_(t.sym)}</b>${nxV3Net(t)}${nxV3QuietChip(t)}${nxV3ScanChip(t)}<span>${nxV3CatTags(t)}</span></div>
      <div class="nx-v3-rs"><span>FDV <b>${nxV3Usd(nxV3Value(t))}</b></span><span>${nxV3T("LIQ.", "LIQ.")} <b>${nxV3Usd(t.liq || null)}</b></span>
        <span>${nxV3T("VOL 24H", "VOL 24H")} <b>${nxV3Vol(t)}</b></span><span>${nxV3T("WALLETS", "CARTEIRAS")} <b>${t.e.length}</b>${typeof nxWiCount === "function" ? nxWiCount(t) : ""}</span>
        <span>${nxV3T("AGE", "IDADE")} <b>${nxV3Age(t.born)}</b></span></div>
      <div class="nx-v3-act">${nxV3Links(t, 1)}<button class="nx-v3-open" data-open="t:${t.id}" data-nav type="button">${nxV3T("OPEN GALAXY ›", "ABRIR GALÁXIA ›")}</button>${typeof nxDvRadarBtn === "function" ? nxDvRadarBtn(t) : ""}${nxV3BuyButton(t)}</div>
    </div>`).join("")}</div>
    <p class="note">${nxV3T(`Only tokens that passed the filter: value from ${nxV3Usd(nxV3.gate?.minFdv || 5000)} to ${nxV3Usd(nxV3.gate?.maxFdv || 1e6)}, liquidity of ${nxV3Usd(nxV3.gate?.minLiquidity || 2000)} or more, real volume in 24h, recent buys, no price collapse, contract checked (honeypot, taxes, owner traps), real sellers, no volume bot and a dev who never sold, not even through a wallet he funded (checked on-chain around the launch, and watched every 5 minutes). Ordered by relevance to the watched wallets. Not approved, not a recommendation.`,
      `Só tokens que passaram no filtro: valor de ${nxV3Usd(nxV3.gate?.minFdv || 5000)} a ${nxV3Usd(nxV3.gate?.maxFdv || 1e6)}, liquidez de ${nxV3Usd(nxV3.gate?.minLiquidity || 2000)} ou mais, com volume em 24h, compras recentes, sem queda forte, contrato checado (honeypot, taxas, travas do dono), vendedores reais, sem robô de volume e dev que nunca vendeu, nem por carteira que ele abasteceu (checado na blockchain em volta do lançamento e vigiado a cada 5 minutos). Pela relevância para as carteiras vigiadas. Não aprovados, não é recomendação.`)}</p>`;
}

function nxV3Sections() {
  const sections = X("#secs");
  if (ut.view === "wallet") {
    const w = ae[ut.id];
    sections.innerHTML = it(nxV3T("TRADES · LAST 30 DAYS", "OPERAÇÕES · ÚLTIMOS 30 DIAS"),
      `<p class="note"><a href="${w.explorer}" target="_blank" rel="noopener noreferrer">${w.full} ↗</a> · ${w.npos} ${nxV3T("tokens", "tokens")}</p>` +
      nxV3PositionsTable(w)) + it(nxV3T("LIVE · WHAT THIS WALLET IS DOING", "AO VIVO · O QUE ESSA CARTEIRA ESTÁ FAZENDO"),
      `<div data-nx-v3-feed="${_(w.full)}">${nxV3Feed(w.full)}</div>`);
    nxV3Tags();
    nxV3Poll();
    nxV3Paint();
    return;
  }
  if (ut.view === "token") {
    const t = se[ut.id];
    const body = t.e.map(edge => {
      const w = ae[edge.w];
      const ev = w.evidence.find(row => row.tokenId === t.id) || {};
      const state = edge.rc > .5 ? nxV3T("HOLDING", "SEGURA") + (Number.isFinite(ev.open) ? " " + nxV3Usd(ev.open) : "")
        : ev.saleUsd != null ? (Number.isFinite(ev.multiple) ? nxV3T("SOLD ", "VENDEU ") + nxV3Multiple(ev.multiple) : nxV3T("SOLD", "VENDEU"))
        : nxV3T("TRADED", "NEGOCIOU");
      return `<tr data-open="w:${w.id}" data-hl="${w.id}" data-nav tabindex="0"><td>#${w.rank} · ${w.a}</td><td class="n">${w.s.toFixed(1)}</td>
        ${typeof nxWiTag === "function" ? `<td>${nxWiTag(w, 1)}</td>` : ""}<td>${ev.at ? nxV3Ago(ev.at) : "—"}</td><td class="n">${nxV3Usd(ev.usd)}</td><td>${typeof nxWiState === "function" && nxWiState(edge) ? nxWiState(edge) + (edge.wi.in ? "" : Number.isFinite(ev.multiple) ? ` <small>${nxV3Multiple(ev.multiple)}</small>` : "") : state}</td></tr>`;
    }).join("");
    sections.innerHTML = it(nxV3T("WATCHED WALLETS IN THIS TOKEN", "CARTEIRAS VIGIADAS NESTE TOKEN"),
      `<div class="nx-v3-act nx-v3-act-l" data-nx-v3-now>${nxV3Links(t)}${nxV3BuyButton(t)}<a class="nx-v3-ca" href="${t.dex}" target="_blank" rel="noopener noreferrer">${t.full} ↗</a></div>` +
      (body ? ot([[nxV3T("WALLET", "CARTEIRA")], ["NEXORA SCORE", "n"], ...(typeof nxWiTag === "function" ? [[nxV3T("USUALLY STAYS", "COSTUMA FICAR")]] : []), [nxV3T("FIRST BUY", "1ª COMPRA")], [nxV3T("BOUGHT", "COMPROU"), "n"],
        [nxV3T("NOW", "AGORA")]], body) : `<p class="note">${nxV3T("No watched wallet traded it yet.", "Nenhuma carteira vigiada negociou ainda.")}</p>`)) +
      it(nxV3T("LIVE · WATCHED WALLETS TRADING IT", "AO VIVO · CARTEIRAS VIGIADAS NEGOCIANDO"), `<div data-nx-v3-feed-token="${_(t.full)}">${nxV3Feed(null, t.full)}</div>`);
    nxV3Tags();
    nxV3Poll();
    nxV3Paint();
    return;
  }
  const radar = it(nxV3T("RADAR · LOW-CAP TOKENS", "RADAR · TOKENS DE BAIXO VALOR"), `<div data-nx-v3-radar="10">${nxV3RadarTable(10)}</div>`, "half r");
  const feed = it(nxV3T("LIVE · WATCHED WALLETS", "AO VIVO · CARTEIRAS VIGIADAS"), `<div data-nx-v3-feed>${nxV3Feed()}</div>`);
  if (ut.view === "tokens") {
    sections.innerHTML = it("TOP TOKENS",
      `<p class="note">${nxV3T("The radar list, live: only tokens that pass the filter right now and whose dev never sold, not even through a wallet he funded. When one falls out, it leaves the list and the ones below move up. Quotes: DEX Screener, refreshed every 10 s.",
        "A lista do radar, ao vivo: só tokens que passam no filtro agora e cujo dev nunca vendeu, nem por uma carteira que ele abasteceu. Quando um sai do filtro, ele sai da lista e os de baixo sobem. Cotações: DEX Screener, a cada 10 s.")}</p>` +
      `<div data-nx-v3-top>${nxV3TopTable()}</div>`) +
      (nxV3.p2 ? it(nxV3T("PHASE 2 · ACCEPTED IN THE SCAN QUEUE", "FASE 2 · ACEITOS NA FILA DO SCAN"),
        `<p class="note">${nxV3T("Every token that passes in the scan queue gets more attention: the wallets of the site that traded it, the map of its dev, a place on the list outside the TOP 10 and a full analysis by the server, which then says whether it fits in the TOP 10. Not approved, not a recommendation.",
          "Todo token que passa na fila do scan ganha mais atenção: as carteiras do site que negociaram ele, o mapa do dev, um lugar na lista fora do TOP 10 e uma análise completa do servidor, que depois diz se ele cabe no TOP 10. Não aprovados, não é recomendação.")}</p><div data-nx-v3-p2>${nxV3P2Board()}</div>`, "p2") : "") +
      (nxV3.rejOn ? it(nxV3T("REJECTED TOKENS", "TOKENS REJEITADOS"), nxV3RejNote() + `<div data-nx-v3-rej>${nxV3RejTable()}</div>`, "rej") : "") + radar + feed;
    nxV3Tags();
    nxV3Poll();
    nxV3P2Load();
    nxV3Paint();
    return;
  }
  const wi = typeof nxWiTag === "function", wf = wi && nxWiF();
  const body = (wf ? nxWiList(wf) : ee).map(w => `<tr data-open="w:${w.id}" data-hl="${w.id}" data-nav tabindex="0">
    <td>#${w.rank} · ${w.a}</td><td class="n">${w.closed}</td><td class="n">${nxV3Pct(w.wr)}</td><td class="n">${nxV3Pnl(w.rpnl)}</td>
    ${wi ? `<td>${nxWiTag(w, 1)}</td>` : ""}<td>${nxV3Ago(w.lastAt)}</td><td class="n">${w.s.toFixed(1)}</td></tr>`).join("");
  sections.innerHTML = it(nxV3T("WALLETS UNDER WATCH", "CARTEIRAS VIGIADAS"),
    `<p class="note">${nxV3T(`${ee.length} of ${nxV3Num(nxV3.universe + (nxV3.base ? nxV3.base.checked : 0))} wallets checked over 30 days. Bots, contracts, coordinated groups, losing wallets${nxV3.rule > 1 ? " and short records" : ""} were taken out.`,
      `${ee.length} de ${nxV3Num(nxV3.universe + (nxV3.base ? nxV3.base.checked : 0))} carteiras analisadas em 30 dias. Robôs, contratos, grupos coordenados, carteiras no prejuízo${nxV3.rule > 1 ? " e históricos curtos" : ""} ficaram de fora.`)}</p>` +
    ot([[nxV3T("WALLET", "CARTEIRA")], [nxV3T("CLOSED", "FECHADAS"), "n"], [nxV3T("IN PROFIT", "NO LUCRO"), "n"], [nxV3T("REALIZED", "REALIZADO"), "n"],
      ...(wi ? [[nxV3T("USUALLY STAYS", "COSTUMA FICAR")]] : []), [nxV3T("LAST TRADE", "ÚLTIMA OPERAÇÃO")], ["NEXORA SCORE", "n"]], body));
  const rot = nxV3.rot ? it(nxV3T("ROTATION OF THE WALLETS", "ROTAÇÃO DAS CARTEIRAS"), `<div data-nx-v3-rot>${nxV3RotBoard()}</div>`, "rot") : "";
  sections.innerHTML = radar.replace('class="sec in half r"', 'class="sec in"') + feed + rot + sections.innerHTML;
  nxV3Tags();
  nxV3Poll();
  nxV3Paint();
}

// The live sections say so in their tag (the helper prints the snapshot tag on every section). The radar list, TOP TOKENS
// (map and table) and the rejected tokens are LIVE only while the server's list is fresh, the same rule as the TOP 10 LIVE
// bar; without it the snapshot tag comes back. The wallets keep the snapshot tag: their scores do not refresh by themselves.
// The tag is written in English and translated by the page, and only when its state changes.
function nxV3LiveTag(el, on) {
  if (!el || el.hasAttribute("data-nx-live") === on) return;
  el.toggleAttribute("data-nx-live", on);
  el.textContent = on ? "LIVE" : "SNAPSHOT DATA";
}
function nxV3Tags() {
  const live = !!nxV3Top();
  nxV3LiveTag(document.querySelector(".tbar .demo"), live && ut.view === "tokens");
  document.querySelectorAll("[data-nx-v3-radar],[data-nx-v3-top],[data-nx-v3-p2],[data-nx-v3-rej]").forEach(el => {
    const sec = el.closest(".sec");
    sec && nxV3LiveTag(sec.querySelector(".sh .demo"), live);
  });
  const now = ut.view === "token" && typeof nxWiToken === "function" && document.querySelector("[data-nx-v3-now]");
  now && nxV3LiveTag(now.closest(".sec").querySelector(".sh .demo"), nxWiToken(se[ut.id]).live);
  const rot = document.querySelector("[data-nx-v3-rot]");
  rot && nxV3LiveTag(rot.closest(".sec").querySelector(".sh .demo"), !!nxV3RotData());
  document.querySelectorAll("#secs .sec").forEach(sec => {
    if (sec.querySelector("[data-nx-v3-feed],[data-nx-v3-feed-token]")) {
      const tag = sec.querySelector(".sh .demo");
      if (tag) tag.textContent = nxV3T("ON-CHAIN · AUTO", "ON-CHAIN · AUTOMÁTICO");
    }
  });
}

// ---- live activity (/api/activity, written every minute by the radar-wallets workflow)
function nxV3FeedStatus() {
  const d = nxV3Act.data;
  if (!d) return nxV3Act.attempted ? nxV3T("UNAVAILABLE", "INDISPONÍVEL") : "…";
  const at = Date.parse(d.updatedAt) / 1000;
  return (d.stale ? nxV3T("DELAYED · ", "ATRASADA · ") : nxV3T("ON · ", "LIGADA · ")) + nxV3Ago(at);
}

function nxV3Feed(wallet, token) {
  const d = nxV3Act.data;
  if (!d) return `<p class="note">${nxV3Act.attempted ? nxV3T("The live feed is unavailable right now.", "A atividade ao vivo está indisponível agora.")
    : nxV3T("Loading live activity…", "Carregando a atividade ao vivo…")}</p>`;
  const byAddr = Object.fromEntries(ee.map(w => [w.full, w]));
  const byTok = Object.fromEntries(te.map(t => [t.full, t]));
  let events = d.events.filter(e => byAddr[e.wallet]);
  if (wallet) events = events.filter(e => e.wallet === wallet);
  if (token) events = events.filter(e => e.token === token);
  // Trades in tokens outside the filter are not shown (no name, no link): only tokens that passed the gate.
  const hidden = events.filter(e => !byTok[e.token] || nxV3LiveFail(byTok[e.token])).length;
  events = events.filter(e => byTok[e.token] && !nxV3LiveFail(byTok[e.token]));
  const off = hidden ? `<p class="note">${nxV3T(`${hidden} ${hidden === 1 ? "trade" : "trades"} in tokens outside the filter hidden (low liquidity or volume, dev sold, unchecked contract or new token not checked yet).`,
    `${hidden} ${hidden === 1 ? "operação" : "operações"} em tokens fora do filtro ${hidden === 1 ? "escondida" : "escondidas"} (liquidez ou volume baixos, dev vendeu, contrato não checado ou token novo ainda não checado).`)}</p>` : "";
  const conv = !wallet && !token ? (d.convergence || []).filter(c => c.buyers >= 2 && byTok[c.token] && !nxV3LiveFail(byTok[c.token])).slice(0, 6) : [];
  const head = conv.length ? `<div class="nx-v3-conv">${conv.map(c => {
    const t = byTok[c.token];
    const name = t ? `<button data-open="t:${t.id}" data-nav type="button">${_(t.sym)} ↗</button>`
      : `<a href="https://dexscreener.com/robinhood/${c.token}" target="_blank" rel="noopener noreferrer">$${_(c.symbol)} ↗</a>`;
    if (typeof nxWiTag === "function" && Number.isFinite(c.still)) return `<span>${name} <b>${c.buyers}</b> ${nxV3T("bought in 6h", "compraram em 6h")} · <i class="nx-wi-c${c.still ? " in" : ""}">${c.still ? nxV3T(`${c.still} still in`, `${c.still} ainda dentro`) : nxV3T("all left", "todas saíram")}</i></span>`;
    return `<span>${name} <b>${c.buyers}</b> ${nxV3T("wallets buying · 6h", "carteiras comprando · 6h")}</span>`;
  }).join("")}</div>` : "";
  if (!events.length) return head + `<p class="note">${nxV3T("No trades by the watched wallets in filtered tokens in the last 48 hours.", "Nenhuma operação das carteiras vigiadas em tokens filtrados nas últimas 48 horas.")}</p>` + off;
  const rows = events.slice(0, wallet || token ? 25 : 40).map(e => {
    const w = byAddr[e.wallet], t = byTok[e.token], m = d.market?.[e.token] || {};
    const name = t ? `<button data-open="t:${t.id}" data-nav type="button">${_(t.sym)}</button>`
      : `<a href="${m.url || "https://dexscreener.com/robinhood/" + e.token}" target="_blank" rel="noopener noreferrer">$${_(e.symbol)} ↗</a>`;
    const side = e.side === "buy" ? `<span class="nx-v3-buy">${nxV3T("BUY", "COMPRA")}${e.firstBuy ? " · " + nxV3T("NEW", "NOVA") : ""}</span>`
      : `<span class="nx-v3-sell">${nxV3T("SELL", "VENDA")}</span>`;
    return `<tr><td>${nxV3Ago(e.at)}</td><td><button data-open="w:${w.id}" data-nav type="button">#${w.rank} · ${w.a}${typeof nxWiIcon === "function" && nxWiStyle(w) ? " " + nxWiIcon(nxWiStyle(w)) : ""}</button></td>
      <td>${side}${typeof nxWiBuy === "function" ? " " + nxWiBuy(e, d.events) : ""}</td><td>${name}</td><td class="n">${nxV3Usd(e.usd)}</td><td class="n">${nxV3Usd(Number.isFinite(m.fdv) ? m.fdv : m.mcap)}</td>
      <td><a href="https://robinhoodchain.blockscout.com/tx/${e.tx}" target="_blank" rel="noopener noreferrer">TX ↗</a></td></tr>`;
  }).join("");
  return head + ot([[nxV3T("WHEN", "QUANDO")], [nxV3T("WALLET", "CARTEIRA")], [nxV3T("SIDE", "LADO")], ["TOKEN"], ["US$", "n"], ["FDV", "n"], ["TX"]], rows) +
    `<p class="note">${nxV3T("Swaps signed by the watched wallets, read from the chain every minute. Observation only, not a buy signal.",
      "Trocas assinadas pelas carteiras vigiadas, lidas da blockchain a cada minuto. Só observação, não é sinal de compra.")}</p>` + off;
}

function nxV3RenderFeed() {
  document.querySelectorAll("[data-nx-v3-feed]").forEach(el => { el.innerHTML = nxV3Feed(el.dataset.nxV3Feed || null); });
  document.querySelectorAll("[data-nx-v3-feed-token]").forEach(el => { el.innerHTML = nxV3Feed(null, el.dataset.nxV3FeedToken); });
  document.querySelectorAll("[data-nx-v3-feed-status]").forEach(el => { el.textContent = nxV3FeedStatus(); });
}

async function nxV3Poll() {
  if (!nxV3 || nxV3Act.pending) return;
  clearTimeout(nxV3Act.timer);
  if (document.hidden) return;
  nxV3Act.pending = true;
  try {
    const res = await fetch("/api/activity", {headers: {Accept: "application/json"}, signal: AbortSignal.timeout(8000)});
    if (!res.ok) throw Error("activity unavailable");
    const data = await res.json();
    if (data.version !== 1 || !Array.isArray(data.events)) throw Error("invalid activity");
    nxV3Act.data = data;
  } catch {} finally {
    nxV3Act.attempted = true; nxV3Act.pending = false;
    nxV3ApplyTop();
    nxV3ApplyWallets();
    typeof nxWiSync === "function" && nxWiSync();
    nxV3RenderFeed();
    nxV3OnMarket();
    nxV3P2Load();
    nxV3AccSync();
    if (ut.view === "tokens") nxV3P2Draw();
    nxV3Tags();
    if (!document.hidden) nxV3Act.timer = setTimeout(nxV3Poll, 30000);
  }
}
document.addEventListener("visibilitychange", () => { if (nxV3 && !document.hidden) nxV3Poll(); });

// ---- Mandy (fixed answers; voice falls back to the short recorded line)
function nxV3TopTokensContext(ct) {
  const list = nxV3RadarList(5);
  return ct("RADAR", nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO")) +
    (list.length ? `<div class="nx-wallet-list">${list.map((t, i) => `<div class="nx-wallet-row"><span><strong>#${i + 1} · ${_(t.sym)}</strong>
      <small>FDV ${nxV3Usd(nxV3Value(t))} · ${t.e.length} ${nxV3T("wallets", "carteiras")}</small></span><span>${nxV3Status(t)}</span></div>`).join("")}</div>` : "") +
    `<p class="note">${nxV3T("Not approved, not a recommendation.", "Não aprovados, não é recomendação.")}</p>`;
}

// The Portuguese pack arrives after the first render: draw the panel and the sections again in the new language.
if (nxV3) new MutationObserver(() => {
  try { const side = X("#side"); if (side) side.innerHTML = q(); nxResearchSections(); } catch {}
}).observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});

// ---- Mandy commands with the scored wallets (owner, 18/12/2026: "many commands are not obeyed, she repeats lines").
// Answered here, before the model: map, radar, live activity, buy menu, help and greetings. Fixed lines are recorded
// (SAY in scripts/i18n/pt.py); lines with data use the short recorded phrase. Never a buy signal (V3), never the method (Fase V).
const nxV3Bags = {};
let nxV3Last = {w: null, t: null};

// a different line each time: goes through all of them, in random order, and never repeats the last one said
function nxV3Pick(key, lines) {
  const bag = nxV3Bags[key] || (nxV3Bags[key] = {left: [], last: -1});
  if (!bag.left.length) {
    bag.left = lines.map((_, i) => i).filter(i => lines.length < 2 || i !== bag.last);
    for (let i = bag.left.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [bag.left[i], bag.left[j]] = [bag.left[j], bag.left[i]]; }
  }
  const i = bag.left.shift(); bag.last = i;
  return nxV3T(...lines[i]);
}

const NXV3_LINES = {
  greet: [
    ["Hi! Want the bubble map, the token radar, or a look at what the watched wallets are buying right now?",
      "Oi! Quer o mapa de bolhas, o radar de tokens ou ver o que as carteiras vigiadas estão comprando agora?"],
    ["Hey, good to see you. Tap BUBBLE MAP up top, or ask me about any wallet or token.",
      "Oi, que bom te ver. Toque em MAPA DE BOLHAS lá em cima ou me pergunte sobre qualquer carteira ou token."],
    ["Hello! Ask me for the token radar, a wallet number or a token ticker, and I'll open it.",
      "Olá! Peça o radar de tokens, o número de uma carteira ou o ticker de um token, e eu abro pra você."],
    ["Hi there. I keep an eye on the watched wallets all day. Ask what they're buying now.",
      "Oi. Eu fico de olho nas carteiras vigiadas o dia todo. Pergunte o que elas estão comprando agora."],
  ],
  help: [
    ["I can open the bubble map, show the low-cap token radar, tell you what the watched wallets are buying now, open any wallet or token, and open the buy menu.",
      "Eu abro o mapa de bolhas, mostro o radar de tokens de baixo valor, conto o que as carteiras vigiadas estão comprando agora, abro qualquer carteira ou token e abro o menu de compra."],
    ["Try: bubble map, token radar, buying now, wallet one, or a token ticker. I'll take you there.",
      "Experimente: mapa de bolhas, radar de tokens, comprando agora, carteira um ou o ticker de um token. Eu te levo até lá."],
  ],
  map: [
    ["Here's the bubble map. Radar tokens in the middle, the best wallets around them. Tap any bubble.",
      "Aqui está o mapa de bolhas. Os tokens do radar no meio e as melhores carteiras em volta. Toque em qualquer bolha."],
    ["Map's open. Colors show each token's moment, and the lines show which wallets traded it.",
      "Mapa aberto. As cores mostram o momento de cada token e as linhas mostram quais carteiras negociaram."],
    ["There you go. Switch between RADAR and TOP WALLETS at the top of the map.",
      "Pronto. Alterne entre RADAR e TOP CARTEIRAS no alto do mapa."],
  ],
  buy: [
    ["Open any token and tap BUY TOKEN. It shows FOMO, Altcoinist and BasedBot and copies the contract for you. Nothing here is a buy signal.",
      "Abra qualquer token e toque em COMPRAR TOKEN. Aparecem o FOMO, o Altcoinist e o BasedBot, e o contrato já vai copiado. Nada aqui é sinal de compra."],
    ["Pick a token on the radar, then tap BUY TOKEN: FOMO, Altcoinist or BasedBot. Paste the contract there. Always do your own research.",
      "Escolha um token no radar e toque em COMPRAR TOKEN: FOMO, Altcoinist ou BasedBot. Cole o contrato lá. Sempre faça sua própria pesquisa."],
  ],
  liveNone: [["No trades from the watched wallets in the last two days.", "Nenhuma operação das carteiras vigiadas nos últimos dois dias."]],
  liveOff: [["The live feed is unavailable right now. Try again in a minute.", "A atividade ao vivo está indisponível agora. Tente de novo em um minuto."]],
  liveWait: [["Loading the live feed. Ask me again in a few seconds.", "Estou carregando a atividade ao vivo. Pergunte de novo em alguns segundos."]],
};

const nxV3CatProse = {NEW: ["new", "novo"], CURVE: ["on launchpad", "no launchpad"], GRADUATED: ["graduated", "graduou"],
  VOLUME: ["high volume", "volume alto"], SUPPORT: ["at support", "no suporte"]};
function nxV3CatWord(token) {
  return (token.cats || []).filter(x => nxV3CatProse[x]).map(x => nxV3T(...nxV3CatProse[x])).join(", ");
}

function nxV3RadarAnswer() {
  const top = nxV3RadarList(3);
  if (!top.length) return nxResearchNoTokens();
  const part = t => `${t.sym} (${[nxV3CatWord(t), Number.isFinite(nxV3Value(t)) ? "FDV " + nxV3Usd(nxV3Value(t)) : "",
    t.e.length + " " + nxV3T(t.e.length === 1 ? "wallet" : "wallets", t.e.length === 1 ? "carteira" : "carteiras")].filter(Boolean).join(", ")})`;
  return nxV3T(`Top of the radar now: ${top.map(part).join("; ")}. All under observation, not approved.`,
    `No topo do radar agora: ${top.map(part).join("; ")}. Todos em observação, nenhum aprovado.`);
}

function nxV3LiveEvents() {
  const d = nxV3Act.data; if (!d) return null;
  const byAddr = Object.fromEntries(ee.map(w => [w.full, w]));
  return d.events.filter(e => byAddr[e.wallet]).map(e => ({...e, w: byAddr[e.wallet], t: te.find(t => t.full === e.token) || null}));
}

function nxV3LiveAnswer(wallet) {
  if (!nxV3Act.data) {
    if (!nxV3Act.attempted) { nxV3Poll(); return nxV3Pick("liveWait", NXV3_LINES.liveWait); }
    return nxV3Pick("liveOff", NXV3_LINES.liveOff);
  }
  // only tokens that pass the filter (on the map and not failing the live quote): the rest is never mentioned
  let ev = nxV3LiveEvents();
  if (wallet) ev = ev.filter(e => e.w === wallet);
  const raw = ev.length;
  ev = ev.filter(e => e.t && !nxV3LiveFail(e.t));
  const name = e => e.t ? e.t.sym : "$" + e.symbol, side = e => e.side === "buy" ? nxV3T("bought", "comprou") : nxV3T("sold", "vendeu");
  if (!ev.length) {
    if (!wallet && raw) return nxV3T(`The watched wallets only traded tokens outside the NEXORA filter in the last hours (${raw} ${raw === 1 ? "trade" : "trades"}). I don't show those.`,
      `As carteiras vigiadas só negociaram tokens fora do filtro da NEXORA nas últimas horas (${raw} ${raw === 1 ? "operação" : "operações"}). Esses eu não mostro.`);
    if (!wallet) return nxV3Pick("liveNone", NXV3_LINES.liveNone);
    // nothing live: the latest buys from its 30-day history
    const buys = (wallet.evidence || []).filter(x => se[x.tokenId]).sort((a, b) => b.at - a.at).slice(0, 3);
    if (!buys.length) return nxV3T(`${wallet.a} has no trade in a token that passes the NEXORA filter right now. I don't show the others.`, `${wallet.a} não tem operação em token que passa no filtro da NEXORA agora. Os outros eu não mostro.`);
    return nxV3T(`No live trades from ${wallet.a} in the last two days. Its latest buys: `, `Nenhuma operação ao vivo de ${wallet.a} nos últimos dois dias. Últimas compras: `) +
      buys.map(x => `${se[x.tokenId].sym} ${nxV3Ago(x.at)} (${nxV3Usd(x.usd)})`).join(", ") + ".";
  }
  const last = ev[0], hour = ev.filter(e => Date.now() / 1000 - e.at < 3600), ws = new Set(hour.map(e => e.w.id)).size;
  const lead = wallet ? nxV3T(`Latest from ${wallet.a}: `, `Último de ${wallet.a}: `)
    : hour.length ? nxV3T(`In the last hour, ${ws} watched ${ws === 1 ? "wallet" : "wallets"} made ${hour.length} ${hour.length === 1 ? "trade" : "trades"}. Latest: `,
      `Na última hora, ${ws} ${ws === 1 ? "carteira vigiada fez" : "carteiras vigiadas fizeram"} ${hour.length} ${hour.length === 1 ? "operação" : "operações"}. A mais recente: `)
    : nxV3T("Latest trade: ", "Última operação: ");
  let say = lead + (wallet ? "" : `#${last.w.rank} ${last.w.a} `) + `${side(last)} ${name(last)} ` + nxV3T("for ", "por ") + nxV3Usd(last.usd) + ", " + nxV3Ago(last.at) + ".";
  const conv = !wallet && (nxV3Act.data.convergence || []).find(c => { const t = c.buyers >= 2 && te.find(x => x.full === c.token); return t && !nxV3LiveFail(t); });
  if (conv) {
    const t = te.find(x => x.full === conv.token);
    say += " " + (typeof nxWiTag === "function" && Number.isFinite(conv.still) ? nxV3T(`${t.sym}: ${conv.buyers} wallets bought in 6 hours, ${conv.still || "none"} still in.`, `${t.sym}: ${conv.buyers} carteiras compraram em 6 horas, ${conv.still ? conv.still + " ainda dentro" : "nenhuma ficou"}.`)
      : nxV3T(`${t.sym}: ${conv.buyers} wallets buying in 6 hours.`, `${t.sym}: ${conv.buyers} carteiras comprando em 6 horas.`));
  }
  return say + " " + nxV3T("Observation only, not a buy signal.", "Só observação, não é sinal de compra.");
}

function nxV3WhoTrades(token) {
  const links = (token.e || []).filter(l => ae[l.w]).sort((a, b) => ae[b.w].s - ae[a.w].s), held = links.filter(l => l.rc > .5).length;
  const top = links.slice(0, 3).map(l => `#${ae[l.w].rank} ${ae[l.w].a}`).join(", ");
  const live = typeof nxWiTokenSay === "function" && nxWiTokenSay(token);
  if (live) return live + (top ? nxV3T(` Highest scores: ${top}.`, ` Maiores notas: ${top}.`) : "");
  return nxV3T(`${links.length} watched ${links.length === 1 ? "wallet" : "wallets"} traded ${token.sym}, ${held} still ${held === 1 ? "holds" : "hold"} it.` + (top ? ` Highest scores: ${top}.` : ""),
    `${links.length} ${links.length === 1 ? "carteira vigiada negociou" : "carteiras vigiadas negociaram"} ${token.sym}, ${held} ainda ${held === 1 ? "segura" : "seguram"}.` + (top ? ` Maiores notas: ${top}.` : ""));
}

function nxV3BestTrade(wallet) {
  const best = (wallet.evidence || []).filter(x => Number.isFinite(x.multiple) && se[x.tokenId]).sort((a, b) => b.multiple - a.multiple)[0];
  if (!best) return nxV3T(`${wallet.a} has no closed trade with a known result yet.`, `${wallet.a} ainda não tem operação fechada com resultado conhecido.`);
  return nxV3T(`Best closed trade of ${wallet.a}: ${se[best.tokenId].sym}, ${nxV3Multiple(best.multiple)}, ${nxV3Usd(best.usd)} in and ${nxV3Usd(best.saleUsd)} out.`,
    `Melhor operação fechada de ${wallet.a}: ${se[best.tokenId].sym}, ${nxV3Multiple(best.multiple)}, ${nxV3Usd(best.usd)} de entrada e ${nxV3Usd(best.saleUsd)} de saída.`);
}

// "$hrgl" finds "$HRGL·F086" (clones keep a suffix of the contract); the exact symbol first, then the highest on the radar
function nxV3FindTicker(ticker) {
  const low = t => t.sym.slice(1).toLowerCase();
  return te.find(t => low(t) === ticker) || te.filter(t => low(t).split("·")[0] === ticker).sort((a, b) => (a.rel || 1e9) - (b.rel || 1e9))[0] || null;
}

// deliver: in the terminal (with the map following), or on the page
function nxV3Reply(question, say, ctx, view) {
  ctx = ctx || {k: "network"};
  if (Ht.open) {
    Ht.nextCtx = ctx; m(say);
    if (view && typeof nxTMopen === "function") setTimeout(() => nxTMopen(view.k, view.id || ""), 350);
  } else if (ctx.k === "token") P("t", ctx.t.id, true, say);
  else if (ctx.k === "wallet") P("w", ctx.w.id, true, say);
  else if (view) B(view.k === "v" ? "wallets" : "tokens", say);
  else m(say);
  M(question, say);
  return true;
}

function nxV3Answer(question, text) {
  const ticker = text.match(/\$([\w.\-·]+)/)?.[1], addr = text.match(/0x[0-9a-f]{40}/)?.[0];
  const num = text.match(/\b(?:wallet|carteira)\s*(?:(?:numero|number)\s*)?#?\s*(\d+)\b/)?.[1];
  const token = (addr && te.find(t => t.full === addr)) || (ticker && nxV3FindTicker(ticker)) || null;
  const wallet = (addr && ee.find(w => w.full === addr)) || (num && nxResearchWalletNumber(num)) || null;
  const specific = !!(token || wallet || ticker || addr || num);
  const ctxW = wallet || (ut.view === "wallet" && ae[ut.id]) || nxV3Last.w, ctxT = token || (ut.view === "token" && se[ut.id]) || nxV3Last.t;
  if (/\b(?:should i|vale a pena|devo comprar|is it a good|good investment|bom investimento|will it (?:go up|pump|moon)|vai subir|price target|financial advice|conselho financeiro)\b/.test(text)) return false;
  if (/^(?:hi|hello|hey|hiya|yo|oi|oie|ola|e ai|eai|opa|bom dia|boa tarde|boa noite|good (?:morning|afternoon|evening))(?: mandy)?$/.test(text))
    return nxV3Reply(question, nxV3Pick("greet", NXV3_LINES.greet));
  if (/\b(?:what can you do|what do you do|what can i ask|commands|help me|o que (?:voce|vc) (?:faz|pode fazer|sabe fazer|sabe)|comandos|o que (?:eu )?posso (?:perguntar|pedir))\b|^(?:help|ajuda|me ajuda)$/.test(text))
    return nxV3Reply(question, nxV3Pick("help", NXV3_LINES.help));
  const wi = !specific && typeof nxWiAnswer === "function" && nxWiAnswer(text);
  if (wi) return nxV3Reply(question, wi.say, {k: "wallets", wallets: wi.list}, {k: "v"});
  if (/\b(?:best trade|melhor (?:operacao|trade))\b/.test(text) && ctxW) {
    nxV3Last.w = ctxW;
    return nxV3Reply(question, nxV3BestTrade(ctxW), {k: "wallet", w: ctxW});
  }
  if ((/\b(?:what is it buying|what (?:is|has) (?:it|this wallet) (?:been )?(?:buying|doing)|o que (?:ela|essa carteira) (?:esta|ta) (?:comprando|fazendo))\b/.test(text) ||
      wallet && /\b(?:buying|doing|bought|comprando|fazendo|comprou)\b/.test(text)) && ctxW) {
    nxV3Last.w = ctxW;
    return nxV3Reply(question, nxV3LiveAnswer(ctxW), {k: "wallet", w: ctxW});
  }
  if (/\b(?:who trades it|who (?:holds|leads|is in|is still in|trades) ?(?:it|this)?|still in|ainda (?:esta|estao) dentro|quem (?:negocia|segura|lidera|ficou|saiu|esta nele)|quem esta nesse token)\b/.test(text) && ctxT) {
    nxV3Last.t = ctxT;
    return nxV3Reply(question, nxV3WhoTrades(ctxT), {k: "token", t: ctxT});
  }
  if (/\b(?:how (?:do|can|to) (?:i )?buy|where (?:do|can) i buy|buy|como (?:eu )?compr\w*|onde (?:eu )?compr\w*|comprar|quero comprar)\b/.test(text)) {
    if (token) {
      nxV3Last.t = token;
      return nxV3Reply(question, nxV3T(`To buy ${token.sym}, tap BUY TOKEN: FOMO, Altcoinist or BasedBot, with the contract copied. `,
        `Para comprar ${token.sym}, toque em COMPRAR TOKEN: FOMO, Altcoinist ou BasedBot, com o contrato copiado. `) + nxV3TokenSummary(token), {k: "token", t: token});
    }
    if (!specific) return nxV3Reply(question, nxV3Pick("buy", NXV3_LINES.buy), {k: "radar"}, {k: "o"});
  }
  if (!specific && /\b(?:buying now|comprando agora|(?:what|o que) (?:are|is|estao|esta) (?:the )?(?:watched )?(?:wallets? |carteiras? )?(?:vigiadas )?(?:buying|doing|comprando|fazendo)|live|ao vivo|atividade|activity|latest (?:signal|buys?|trades?|moves?)|ultim[oa]s? (?:sinal|sinais|compras?|operac\w*|movimentos?)|right now|agora mesmo|convergen\w*)\b/.test(text))
    return nxV3Reply(question, nxV3LiveAnswer(null), {k: "live"});
  if (!specific && /\b(?:radar|top tokens?|best tokens?|melhor(?:es)? tokens?|tokens? (?:novos|em alta|bons)|new tokens?|low ?caps?|baixo valor|quais tokens?|what tokens?)\b/.test(text))
    return nxV3Reply(question, nxV3RadarAnswer(), {k: "radar"}, {k: "o"});
  if (!specific && /\b(?:bubble ?maps?|mapa(?: de bolhas)?|maps?|bolhas|bubbles|galaxy|galaxia|grafico|graph)\b/.test(text)) {
    const v = /\b(?:wallets?|carteiras?)\b/.test(text) ? "v" : "o";
    return nxV3Reply(question, nxV3Pick("map", NXV3_LINES.map), {k: "network"}, {k: v});
  }
  if (token) nxV3Last.t = token;
  if (wallet) nxV3Last.w = wallet;
  return false;
}

// suggestions under each answer (the questions the commands above understand)
function nxV3Chips(e, recent) {
  const t = "token" === ut.view, w = "wallet" === ut.view;
  if (e.k === "token" && e.t) {
    nxV3Last.t = e.t;
    return t && ut.id === e.t.id ? ["Who trades it?", "Buy " + e.t.sym, "Bubble map", "Go back"] : ["Open " + e.t.sym, "Buy " + e.t.sym, "Who trades it?", "Token radar"];
  }
  if (e.k === "wallet" && e.w) {
    nxV3Last.w = e.w;
    return ["What is it buying?", "Best trade?", w && ut.id === e.w.id ? "Go back" : "Open wallet " + e.w.rank, "Bubble map"];
  }
  if (e.k === "radar") return [...nxV3TopRadar(1).map(s => "Open " + s), "Buying now?", "Bubble map", "How do I buy?"];
  if (e.k === "live") return ["Token radar", typeof nxWiAnswer === "function" ? "Patient wallets?" : "Best wallet?", "Bubble map", "How do I buy?"];
  if (e.k === "method" || e.k === "xtoken" || e.k === "xwallet" || e.k === "cmp" || e.k === "askaddr" || e.k === "limit") return null;
  return [...(recent || []), "Bubble map", "Token radar", "Buying now?", "Best wallet?", "How do I buy?"];
}

// buttons under the radar and live answers
function nxV3Acts(A, kind) {
  if (kind === "radar") nxV3RadarList(3).forEach(t => A.push({k: "t", id: t.id, l: "OPEN " + t.sym + " ›"}));
  if (kind === "live") {
    const seen = new Set();
    for (const e of nxV3LiveEvents() || []) { if (e.side === "buy" && e.t && !seen.has(e.t.id) && seen.size < 2) { seen.add(e.t.id); A.push({k: "t", id: e.t.id, l: "OPEN " + e.t.sym + " ›"}); } }
  }
  A.push({k: "o", id: "", l: "BUBBLE MAP ›"});
}

// right panel of the terminal for the live answer
function nxV3LiveContext(ct) {
  const ev = (nxV3LiveEvents() || []).slice(0, 6);
  return ct(nxV3T("LIVE", "AO VIVO"), nxV3FeedStatus()) + (ev.length ? `<div class="nx-wallet-list">${ev.map(e => `<div class="nx-wallet-row"><span><strong>#${e.w.rank} · ${_(e.w.a)}</strong>
    <small>${e.side === "buy" ? nxV3T("BUY", "COMPRA") : nxV3T("SELL", "VENDA")} ${_(e.t ? e.t.sym : "$" + e.symbol)} · ${nxV3Usd(e.usd)}</small></span><span>${nxV3Ago(e.at)}</span></div>`).join("")}</div>`
    : `<p class="note">${nxV3T("No trades by the watched wallets in the last 48 hours.", "Nenhuma operação das carteiras vigiadas nas últimas 48 horas.")}</p>`) +
    `<p class="note">${nxV3T("Observation only, not a buy signal.", "Só observação, não é sinal de compra.")}</p>`;
}

// actions chosen by the model (/api/mandy) for what the commands above did not catch
function nxV3ModelAction(question, r) {
  const target = String(r.target || "").trim(), say = r.say || "";
  const tok = () => se[target] || (target && nxV3FindTicker(target.replace(/^\$/, "").toLowerCase()));
  const wal = () => /^#?\d{1,3}$/.test(target) ? nxResearchWalletNumber(target.replace("#", "")) : ae[target];
  if (r.action === "top_tokens" || r.action === "show_radar") return nxV3Reply(question, nxV3RadarAnswer(), {k: "radar"}, {k: "o"});
  if (r.action === "live_activity") return nxV3Reply(question, nxV3LiveAnswer(null), {k: "live"});
  if (r.action === "open_map") {
    const t = tok(), w = !t && wal();
    return nxV3Reply(question, say || nxV3Pick("map", NXV3_LINES.map), t ? {k: "token", t} : w ? {k: "wallet", w} : {k: "network"},
      t ? {k: "t", id: t.id} : w ? {k: "w", id: w.id} : {k: /wallet|carteira/i.test(target) ? "v" : "o"});
  }
  if (r.action === "buy_token") {
    const t = tok();
    return t ? nxV3Reply(question, say, {k: "token", t}) : nxV3Reply(question, say || nxV3Pick("buy", NXV3_LINES.buy), {k: "radar"}, {k: "o"});
  }
  return false;
}
