/* NEXORA · FILA DO SCAN (Fase AG). Real analysis of a pasted token or wallet (Robinhood Chain), in order; since 22/12/2026
   up to 5 at a time, one on each side TV, and each job has a live screen with its phases (openQ(id)).
   The terminal of Mandy and the box on the home page call nxScanLookup(query, show, fallback): the address goes to
   /api/scan, Mandy says it is being analysed and where it is in the queue, and "VER NA FILA ›" opens this overlay.
   Without the server queue (no storage) it hands back to the old lookup. Prefix nxsc / NXSC. */
(function () {
  "use strict";
  var API = "/api/scan";
  var ADDR = /^0x[0-9a-fA-F]{40}$/;
  var NXSC = window.NXSC = { open: false, skip: 0, enabled: null, snap: null, full: {}, st: {}, sel: null, timer: 0, watch: 0, opener: null };
  var pt = function () { return !!(window.NXI && NXI.lang === "pt"); };
  var T = function (p, e) { return pt() ? p : e; };
  var esc = function (s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  };
  var short = function (a) { return a ? a.slice(0, 6) + "…" + a.slice(-4) : ""; };
  var num = function (v, d) {
    if (v == null || !isFinite(v)) return "—";
    return new Intl.NumberFormat(pt() ? "pt-BR" : "en-US", { maximumFractionDigits: d == null ? 0 : d }).format(v);
  };
  var usd = function (v) {
    if (v == null || !isFinite(v)) return "—";
    var a = Math.abs(v), s = v < 0 ? "−" : "";
    var c = a >= 1e6 ? num(a / 1e6, a >= 1e7 ? 1 : 2) + (pt() ? " mi" : "M") : a >= 1e4 ? num(a / 1e3, 1) + (pt() ? " mil" : "K") : num(a, a < 10 ? 2 : 0);
    return s + "US$ " + c;
  };
  var mins = function (sec) {
    if (sec == null) return "—";
    if (sec < 60) return T("menos de 1 min", "under 1 min");
    var m = Math.round(sec / 60);
    return "~" + m + " min";
  };
  var ago = function (ms) {
    var s = Math.max(0, (Date.now() - ms) / 1000);
    if (s < 60) return T("agora", "just now");
    if (s < 3600) return T("há " + Math.round(s / 60) + " min", Math.round(s / 60) + " min ago");
    if (s < 86400) return T("há " + Math.round(s / 3600) + " h", Math.round(s / 3600) + " h ago");
    return T("há " + Math.round(s / 86400) + " d", Math.round(s / 86400) + " d ago");
  };

  // ------------------------------------------------------------- own jobs (this browser)
  function mine() { try { return JSON.parse(localStorage.getItem("nx_scan") || "[]"); } catch (e) { return []; } }
  function remember(job) {
    var list = mine().filter(function (j) { return j.id !== job.id; });
    list.unshift({ id: job.id, kind: job.kind, address: job.address, at: Date.now(), seen: job.status === "done" ? 1 : 0 });
    try { localStorage.setItem("nx_scan", JSON.stringify(list.slice(0, 12))); } catch (e) {}
  }
  function isMine(id) { return mine().some(function (j) { return j.id === id; }); }
  function markSeen(id) {
    var list = mine();
    list.forEach(function (j) { if (j.id === id) j.seen = 1; });
    try { localStorage.setItem("nx_scan", JSON.stringify(list)); } catch (e) {}
  }

  function api(path, opt) {
    return fetch(API + (path || ""), Object.assign({ cache: "no-store", signal: AbortSignal.timeout(15000) }, opt || {}))
      .then(function (r) { return r.json().catch(function () { return { error: "unavailable" }; }); })
      .catch(function () { return { error: "network" }; });
  }
  function submit(address, kind) {
    return api("", { method: "POST", headers: { "Content-Type": "text/plain;charset=UTF-8" }, body: JSON.stringify({ address: address, kind: kind, holder: self.nxPrHolder ? nxPrHolder() : null }) });
  }

  // ------------------------------------------------------------- labels
  var STAGE = {
    token: {
      meta: ["lendo o contrato", "reading the contract"],
      market: ["lendo o mercado: liquidez, volume e preço", "reading the market: liquidity, volume and price"],
      contract: ["checando o contrato: honeypot, taxas e dono", "checking the contract: honeypot, taxes and owner"],
      trades: ["conferindo quem compra e vende de verdade", "checking who really buys and sells"],
      dev: ["achando o dev e o que ele fez com o token", "finding the dev and what they did with the token"],
      deep: ["seguindo o ETH do dev antes e depois do lançamento", "following the dev's ETH before and after the launch"],
      links: ["fase 2: procurando as carteiras do site no token", "phase 2: looking for the site's wallets in the token"],
      map: ["montando o mapa da carteira do dev", "building the map of the dev's wallet"],
      place: ["fase 2: vendo se cabe no TOP 10", "phase 2: seeing whether it fits in the TOP 10"],
      finish: ["fechando o resultado", "wrapping up the result"],
    },
    wallet: {
      kind: ["conferindo o endereço", "checking the address"],
      window: ["marcando os últimos 30 dias", "marking the last 30 days"],
      discover: ["lendo 30 dias de operações", "reading 30 days of trades"],
      outgoing: ["lendo as vendas", "reading the sales"],
      receipts: ["lendo as transações", "reading the transactions"],
      pools: ["identificando as pools", "identifying the pools"],
      meta: ["lendo os tokens", "reading the tokens"],
      prices: ["preço do ETH hora a hora", "hourly ETH price"],
      market: ["cotando os tokens", "pricing the tokens"],
      finish: ["fechando o resultado", "wrapping up the result"],
    },
  };
  function stageText(j) {
    var st = (STAGE[j.kind] || {})[j.stage];
    var s = st ? T(st[0], st[1]) : j.status === "running" ? T("começando", "starting") : T("na fila", "queued");
    var d = j.detail;
    if (d && j.kind === "token" && d.of && j.stage === "deep") {
      s += d.phase === "backfill" ? " · " + T("completando as carteiras achadas no caminho", "filling in the wallets found on the way")
        : " · " + T("blocos ", "blocks ") + num(d.blocks) + " / " + num(d.of);
    }
    if (d && j.kind === "wallet" && d.days != null && j.stage === "discover") s += " · " + num(d.days, 1) + T(" de 30 dias", " of 30 days");
    return s;
  }
  var REASON = {
    NO_PAIR: ["sem par de negociação na Robinhood", "no trading pair on Robinhood"],
    NO_PRICE: ["sem preço", "no price"], NO_VALUATION: ["sem valor de mercado", "no market value"],
    LIQUIDITY_BELOW_MIN: ["liquidez abaixo do mínimo", "liquidity below the minimum"],
    LIQUIDITY_TO_VALUATION_LOW: ["liquidez pequena para o valor do token", "liquidity too small for the token's value"],
    VALUATION_BELOW_MIN: ["valor de mercado baixo demais", "market value too low"],
    VALUATION_ABOVE_MAX: ["valor de mercado acima do teto da NEXORA", "market value above the NEXORA ceiling"],
    VOLUME_24H_LOW: ["sem volume", "no volume"], VOLUME_6H_LOW: ["sem volume nas últimas 6 horas", "no volume in the last 6 hours"],
    NO_BUYS_LAST_60_MIN: ["nenhuma compra em 24 horas", "no buys in 24 hours"],
    LOW_ACTIVITY_6H: ["pouca atividade em 24h", "little activity in 24h"], WASH_TRADING: ["robô de volume", "volume bot"],
    PRICE_COLLAPSE: ["queda forte de preço", "sharp price drop"], DRAWDOWN_ABOVE_MAX: ["longe demais do topo", "too far below its high"],
    DRAWDOWN_UNREAD: ["o histórico de preço não carregou", "the price history did not load"],
    HONEYPOT_HOLD_OPEN: ["suspeita de honeypot em revisão", "honeypot suspicion under review"],
    GOPLUS_NO_DATA: ["a verificação do contrato não respondeu", "the contract check did not answer"],
    HONEYPOT: ["honeypot", "honeypot"], CANNOT_BUY: ["não dá para comprar", "cannot buy"], CANNOT_SELL_ALL: ["não dá para vender tudo", "cannot sell everything"],
    OWNER_CAN_CHANGE_BALANCE: ["dono pode mudar saldos", "owner can change balances"], HIDDEN_OWNER: ["dono escondido", "hidden owner"],
    CAN_TAKE_BACK_OWNERSHIP: ["dono pode retomar o contrato", "owner can take the contract back"], SELF_DESTRUCT: ["contrato pode se destruir", "contract can self-destruct"],
    TRANSFER_PAUSABLE: ["transferências podem ser pausadas", "transfers can be paused"], BLACKLIST: ["lista negra", "blacklist"], WHITELIST: ["lista branca", "whitelist"],
    TAX_MODIFIABLE: ["taxa ajustável", "adjustable tax"], PERSONAL_TAX_MODIFIABLE: ["taxa por carteira", "per-wallet tax"],
    TRADING_COOLDOWN: ["tempo de espera entre negociações", "trading cooldown"], UPGRADEABLE_PROXY: ["contrato que pode ser trocado", "upgradeable contract"],
    CREATOR_MADE_HONEYPOTS: ["criador já fez honeypots", "creator made honeypots before"],
    BUY_TAX_HIGH: ["taxa de compra alta", "high buy tax"], SELL_TAX_HIGH: ["taxa de venda alta", "high sell tax"], TRANSFER_TAX_HIGH: ["taxa de transferência alta", "high transfer tax"],
    MINTABLE_BY_OWNER: ["dono pode criar mais tokens", "owner can mint more tokens"],
    TRADES_UNAVAILABLE: ["a lista de negociações não carregou", "the trade list did not load"], NO_TRADES_LAST_60_MIN: ["nenhuma negociação em 24 horas", "no trades in 24 hours"],
    FEW_INDEPENDENT_SELLERS: ["poucos vendedores de verdade", "few real sellers"], FEW_TRADERS: ["poucas carteiras negociando", "few wallets trading"],
    DEV_SOLD: ["o dev vendeu", "the dev sold"], DEV_UNKNOWN: ["não deu para achar o dev", "the dev could not be found"],
    DEV_SHARED_DEPLOYER: ["lançado por robô de lançamento (dev desconhecido)", "launched by a launch bot (dev unknown)"],
    DEV_CLUSTER_TOO_WIDE: ["grupo do dev grande demais para checar", "dev group too large to check"],
    DEV_CONTROLS_LIQUIDITY: ["o dev controla a liquidez (pode puxar)", "the dev controls the liquidity (can pull it)"],
    DEV_CHECK_FAILED: ["checagem do dev não terminou", "dev check did not finish"],
    DEV_SIDE_WALLET_SOLD: ["uma carteira abastecida pelo dev vendeu", "a wallet the dev funded sold"],
    DEV_SIBLING_SOLD: ["uma carteira ligada ao financiador do dev vendeu", "a wallet linked to the dev's funder sold"],
    DEV_REMOVED_LIQUIDITY: ["o dev tirou a liquidez do pool", "the dev took the liquidity out of the pool"],
    LINKED_TO_RUG: ["ligado a quem já esvaziou outro pool", "linked to a wallet that emptied another pool"],
    POOL_MONEY_LOW: ["quase não há dinheiro de verdade no pool", "almost no real money in the pool"],
    POOL_UNREAD: ["a leitura do pool não terminou", "the pool could not be read"],
    DEEP_TOO_WIDE: ["carteiras ligadas ao dev demais para liberar", "too many wallets linked to the dev to clear"],
    DEEP_INCOMPLETE: ["análise das carteiras do dev incompleta", "dev wallet check incomplete"],
    SCAN_TIMEOUT: ["a análise passou do tempo", "the analysis ran out of time"], SCAN_FAILED: ["a análise falhou", "the analysis failed"],
    SCAN_INCOMPLETE: ["dados insuficientes da rede", "not enough data from the network"],
    CONTRACT: ["é um contrato, não uma carteira", "it is a contract, not a wallet"], BOT_HIGH_FREQUENCY: ["robô (operações demais)", "bot (too many trades)"],
    SHARED_FUNDING_GROUP: ["grupo com o mesmo financiador", "group with the same funder"], SYNCHRONIZED_ENTRIES: ["entradas sincronizadas com outras carteiras", "entries synced with other wallets"],
    NET_LOSS_LOW_WIN_RATE: ["prejuízo com acerto baixo", "net loss with a low hit rate"], HEAVY_LOSSES: ["perdas pesadas", "heavy losses"],
  };
  // the source did not answer: not a fault of the token (same list as UNREAD in api/_scan_token.cjs)
  var UNREAD = { TRADES_UNAVAILABLE: 1, DRAWDOWN_UNREAD: 1, GOPLUS_NO_DATA: 1, DEV_CHECK_FAILED: 1, DEEP_INCOMPLETE: 1, SCAN_TIMEOUT: 1, POOL_UNREAD: 1 };
  function reason(code) { var r = REASON[code]; return r ? T(r[0], r[1]) : T("outra checagem", "another check"); }

  // ------------------------------------------------------------- the phases of an analysis (5 TVs and the live screen)
  // (22/12/2026) Each job carries `live` from the server: the phases with their state (ok, no, skip, cut, run, wait), the
  // time each one started and the facts read so far (api/_scan_token.cjs and _scan_wallet.cjs, live()). The lists carry
  // only a short code (`p`). Names: [long PT, long EN, short PT, short EN].
  var PH = {
    token: [["meta", "LEITURA DO TOKEN", "TOKEN READ", "TOKEN", "TOKEN"], ["market", "MERCADO", "MARKET", "MERCADO", "MARKET"],
      ["contract", "SEGURANÇA DO CONTRATO", "CONTRACT SAFETY", "CONTRATO", "CONTRACT"], ["trades", "QUEM COMPRA E VENDE", "WHO BUYS AND SELLS", "NEGOCIAÇÃO", "TRADING"],
      ["dev", "O DEV", "THE DEV", "DEV", "DEV"], ["deep", "CARTEIRAS DO DEV", "DEV WALLETS", "CARTEIRAS DO DEV", "DEV WALLETS"],
      ["links", "CARTEIRAS DO SITE", "THE SITE'S WALLETS", "CARTEIRAS DO SITE", "SITE WALLETS"], ["map", "MAPA DO DEV", "DEV MAP", "MAPA DO DEV", "DEV MAP"],
      ["place", "LUGAR NA LISTA", "PLACE ON THE LIST", "LUGAR NA LISTA", "PLACE"]],
    wallet: [["addr", "ENDEREÇO", "ADDRESS", "ENDEREÇO", "ADDRESS"], ["days", "30 DIAS DE OPERAÇÕES", "30 DAYS OF TRADES", "30 DIAS", "30 DAYS"],
      ["sales", "VENDAS", "SALES", "VENDAS", "SALES"], ["txs", "TRANSAÇÕES", "TRANSACTIONS", "TRANSAÇÕES", "TRANSACTIONS"],
      ["prices", "PREÇOS DOS TOKENS", "TOKEN PRICES", "PREÇOS", "PRICES"]],
  };
  var W_OF = { kind: "addr", window: "days", discover: "days", outgoing: "sales", receipts: "txs", pools: "txs", meta: "prices", prices: "prices", market: "prices" };
  var CODE = { o: "ok", x: "no", s: "skip", c: "cut", r: "run", ".": "wait" };
  var SKIP = {
    "earlier check unread": ["não checadas: faltou uma checagem antes", "not checked: an earlier check is missing"],
    "failed earlier checks": ["não checadas: o token já falhou antes", "not checked: the token failed earlier"],
    "no pair": ["não checadas: sem par de negociação", "not checked: no trading pair"], "no market data": ["não checadas: sem dados de mercado", "not checked: no market data"],
    "dev unknown": ["não checadas: o dev não foi achado", "not checked: the dev was not found"],
    "shared deployer": ["não checadas: lançado por robô de lançamento", "not checked: launched by a launch bot"],
    "dev check failed": ["não checadas: a checagem do dev falhou", "not checked: the dev check failed"],
    "analysis timed out": ["não checadas: a análise passou do tempo", "not checked: the analysis ran out of time"],
  };
  // why a token has no dev map (api/_scan_token.cjs, map())
  var NOMAP = {
    passed: ["o mapa não foi montado nesta análise: mande o token de novo", "the map was not built in this analysis: send the token again"],
    automatic: ["análise automática: cole o CA para montar o mapa", "automatic analysis: paste the CA to build the map"],
    "dev unknown": ["sem mapa: o dev não foi achado", "no map: the dev was not found"],
    "shared deployer": ["sem mapa: lançado por robô de lançamento, não dá para saber quem é o dev", "no map: launched by a launch bot, the dev cannot be known"],
    "dev check failed": ["sem mapa: a checagem do dev falhou", "no map: the dev check failed"],
    "analysis timed out": ["sem mapa: a análise passou do tempo", "no map: the analysis ran out of time"],
    "map failed": ["sem mapa: a rede não respondeu", "no map: the network did not answer"],
  };
  function noMap(w) { return NOMAP[w] ? T(NOMAP[w][0], NOMAP[w][1]) : ""; }
  function phaseList(j) {
    var defs = PH[j.kind] || PH.token, lv = j.live && j.live.ph, by = {};
    if (lv) lv.forEach(function (p) { by[p.k] = p; });
    var code = !lv && j.p ? String(j.p) : null;
    // FASE 2 (24/12/2026): its phases show only for a token that passed; an older result has neither
    var two = j.kind !== "wallet" && (code ? code.length > 8 && code.charAt(6) !== "s" && code.charAt(6) !== "." : lv && j.live.p2);
    if (j.kind !== "wallet" && code && code.length > 8 && !two) code = code.slice(0, 6) + code.charAt(7);
    if (!two) defs = defs.filter(function (d) { return d[0] !== "links" && d[0] !== "place"; });
    var cur = j.kind === "wallet" ? W_OF[j.stage] : j.stage, past = true;
    return defs.map(function (d, i) {
      var p = by[d[0]] || {}, st = p.st;
      if (!st && (code || lv) && j.status === "done") st = code && CODE[code.charAt(i)] || "skip";   // a phase newer than this result
      if (!st && code) st = CODE[code.charAt(i)] || "wait";
      if (!st) {                                     // a server from before the live phases: only where it is
        if (j.status === "done") st = "done";
        else if (j.status !== "running") st = "wait";
        else if (d[0] === cur) { st = "run"; past = false; }
        else st = past && cur ? "done" : "wait";
      }
      return { k: d[0], st: st, t: p.t || null, r: p.r || null, w: p.w || null, name: T(d[1], d[2]), short: T(d[3], d[4]) };
    });
  }
  function tax(t) { return t == null ? "—" : num(100 * t, t && t < 0.01 ? 1 : 0) + "%"; }
  function phaseFact(j, ph) {
    var f = (j.live && j.live.f) || {}, k = ph.k, run = ph.st === "run";
    if (j.kind === "wallet") {
      if (k === "addr") return f.kind ? (f.kind === "contract" ? T("é um contrato", "it is a contract") : T("carteira", "wallet")) + (f.rank ? T(" · já está no mapa (#", " · already on the map (#") + f.rank + ")" : "") : "";
      if (k === "days") return f.days != null ? num(f.days, 1) + T(" de ", " of ") + (f.of || 30) + T(" dias", " days") + (f.txs != null ? " · " + num(f.txs) + T(" transações", " transactions") : "") + (f.cut ? T(" · carteira muito ativa", " · very active wallet") : "") : "";
      if (k === "sales") return f.tok != null ? num(f.tok) + T(" tokens negociados", " tokens traded") : "";
      if (k === "txs") return f.bot ? T("robô: operações demais", "bot: too many trades") : f.rc ? T("recibos ", "receipts ") + num(f.rc[0]) + " / " + num(f.rc[1]) : "";
      if (k === "prices") return run ? T("cotando os tokens e o ETH hora a hora", "pricing the tokens and ETH hour by hour") : "";
      return "";
    }
    if (k === "meta") return f.sym ? "$" + String(f.sym).replace(/^\$/, "") + (f.name && f.name !== f.sym ? " · " + f.name : "") : "";
    if (k === "market") {
      if (f.m === null) return T("sem par de negociação", "no trading pair");
      if (!f.m) return run ? T("lendo liquidez, volume e preço", "reading liquidity, volume and price") : "";
      return "FDV " + usd(f.m.fdv) + " · " + T("liquidez ", "liquidity ") + usd(f.m.liq) + " · " + (f.m.vl === 0 ? T("sem volume", "no volume") : (f.m.vl === 2 ? T("volume alto ", "high volume ") : T("vol. 24h ", "24h vol. ")) + usd(f.m.v24)) +
        (f.m.b1 != null ? " · " + T("compras 1h ", "buys 1h ") + num(f.m.b1) : "");
    }
    if (k === "contract") {
      if (f.c === null) return T("sem registro de segurança", "no security record");
      if (!f.c) return run ? T("honeypot, taxas e poderes do dono", "honeypot, taxes and owner powers") : "";
      return (f.c.h ? num(f.c.h) + " holders · " : "") + T("taxa ", "tax ") + tax(f.c.tax && f.c.tax[0]) + " / " + tax(f.c.tax && f.c.tax[1]);
    }
    if (k === "trades") {
      if (ph.st === "skip") return T("não precisou: o token já falhou antes", "not needed: the token already failed");
      if (f.tr === null) return T("a lista de negociações não carregou", "the trade list did not load");
      if (!f.tr) return run ? T("lendo as últimas negociações do pool", "reading the pool's latest trades") : "";
      return num(f.tr.n) + T(" negociações em 24h · ", " trades in 24h · ") + num(f.tr.sel) + T(" vendedores reais · ", " real sellers · ") + num(f.tr.trd) + T(" carteiras", " wallets");
    }
    if (k === "dev") {
      if (!f.dv) return run ? T("achando quem lançou o token", "finding who launched the token") : "";
      var st = { SOLD: T("VENDEU", "SOLD"), CLEAN: T("nunca vendeu", "never sold"), SPREAD: T("grupo grande demais", "group too large"), SHARED_DEPLOYER: T("robô de lançamento", "launch bot") }[f.dv.st];
      return "dev " + short(f.dv.a) + (st ? " · " + st : "") + (f.dv.cl > 1 ? " · " + T("grupo de ", "group of ") + num(f.dv.cl) + T(" carteiras", " wallets") : "") +
        (run && f.dv.cl ? " · " + num(f.dv.read) + "/" + num(f.dv.cl) + T(" lidas", " read") : "") + (f.dv.burn ? " · " + T("queimou ", "burned ") + f.dv.burn + "×" : "");
    }
    if (k === "links") {
      if (ph.st === "skip") return T("a rede não respondeu", "the network did not answer");
      if (!f.lk) return run ? T("marcando a vida inteira do token", "marking the token's whole life") : "";
      if (f.lk.n != null) return f.lk.n ? num(f.lk.n) + T(" de ", " of ") + num(f.lk.of) + T(" negociaram", " traded it") + (f.lk.h ? " · " + num(f.lk.h) + T(f.lk.h === 1 ? " ainda segura" : " ainda seguram", " still holding") : "") : T("nenhuma das ", "none of the ") + num(f.lk.of) + T(" negociou", " traded it");
      if (f.lk.tx != null) return T("conferindo ", "checking ") + num(f.lk.tx) + T(" transações de ", " transactions of ") + num(f.lk.seen) + T(" carteiras", " wallets");
      return T("blocos ", "blocks ") + num(f.lk.b) + " / " + num(f.lk.to) + (f.lk.seen ? " · " + num(f.lk.seen) + T(" carteiras vistas", " wallets seen") : "");
    }
    if (k === "place") return f.pl ? placeText(f.pl) : run ? T("comparando com a lista de agora", "comparing with the list of now") : "";
    if (k === "map") {
      if (ph.st === "skip") return noMap(ph.w);
      if (f.mp && f.mp.n != null) return num(f.mp.n) + T(" movimentos do dev", " moves by the dev") + (f.mp.side ? " · " + num(f.mp.side) + T(" carteiras laterais", " side wallets") : "");
      if (f.mp && f.mp.of) return T("blocos ", "blocks ") + num(f.mp.b) + " / " + num(f.mp.of);
      return run ? T("juntando de onde veio e para onde foi o dinheiro", "putting together where the money came from and went") : "";
    }
    if (k === "deep") {
      if (ph.st === "skip") return ph.w && SKIP[ph.w] ? T(SKIP[ph.w][0], SKIP[ph.w][1]) : T("não checadas", "not checked");
      var dp = f.dp;
      if (!dp) return run ? T("marcando a janela do lançamento", "marking the launch window") : "";
      if (dp.st === "CLEAN") return num(dp.lk || 0) + T(" carteiras ligadas ao dev, nenhuma vendeu", " wallets linked to the dev, none sold");
      if (dp.st === "SOLD" && ph.r && REASON[ph.r[0]]) return reason(ph.r[0]);
      if (dp.st === "SOLD") return T("uma carteira ligada ao dev vendeu", "a wallet linked to the dev sold");
      if (dp.st === "TOO_WIDE") return T("carteiras ligadas demais para liberar", "too many linked wallets to clear");
      if (dp.st === "ERROR") return T("checagem incompleta", "check incomplete");
      if (dp.ph === "scan") return T("blocos ", "blocks ") + num(dp.b) + " / " + num(dp.of) + (dp.w ? " · " + num(dp.w) + T(" carteiras seguidas", " wallets followed") : "");
      if (dp.ph === "backfill") return T("completando ", "filling in ") + num(dp.w || 0) + T(" carteiras achadas no caminho", " wallets found on the way");
      if (dp.fund) return T("fundos ERC-20 das carteiras ", "ERC-20 funding of the wallets ") + num(dp.fund[0]) + " / " + num(dp.fund[1]);
      return T("montando o grupo do dev", "building the dev group") + (dp.w ? " · " + num(dp.w) + T(" carteiras", " wallets") : "");
    }
    return "";
  }
  // Where the token would stand, by the numbers of now (the server's full analysis decides)
  function placeText(p) {
    if (p.st === "on") return T("já está na lista, em #", "already on the list, at #") + p.p;
    if (p.st === "gone") return T("o servidor já tinha tirado este token de vez", "the server had already put this token out for good") + (p.why && p.why[0] ? ": " + reason(p.why[0]) : "");
    if (p.st !== "fit") return T("o servidor vai dizer se ele cabe", "the server will say whether it fits");
    return p.p <= (p.top || 10) ? T("pelos números de agora ele cabe no TOP 10, em #", "by the numbers of now it fits in the TOP 10, at #") + p.p
      : T("pelos números de agora fica fora do TOP 10, em #", "by the numbers of now it stays outside the TOP 10, at #") + p.p;
  }

  // ------------------------------------------------------------- the messages of the process (24/12/2026)
  // Owner: "constantemente tera mensagens mostrando o processo dentro da pesquisa". The server sends only a code and the facts
  // (job.log, say() in api/_scan_token.cjs); the sentence is written here. msg(x) = [css, text].
  function msg(x) {
    var f = x.f || {}, bad = f.r ? oneVol(f.r).map(reason).join(" · ") : "", css = f.st === "no" ? "no" : f.st === "ok" ? "ok" : "inf";
    var cut = function (p, e) { return ["inf", T(p, e) + (bad ? ": " + bad : "")]; };
    switch (x.c) {
      case "meta": return ["ok", T("Achei o token ", "Found the token ") + (f.s ? "$" + String(f.s).replace(/^\$/, "") : "") + (f.n && f.n !== f.s ? " (" + f.n + ")" : "")];
      case "market": return css === "ok" ? ["ok", T("Mercado dentro do filtro: FDV ", "Market inside the filter: FDV ") + usd(f.fdv) + T(", liquidez ", ", liquidity ") + usd(f.liq)]
        : css === "no" ? ["no", T("Mercado fora do filtro: ", "Market outside the filter: ") + bad] : cut("Não deu para ler todo o mercado", "The market could not be fully read");
      case "contract": return css === "ok" ? ["ok", T("Contrato limpo: sem honeypot, taxa alta ou trava do dono", "Clean contract: no honeypot, high tax or owner trap") + (f.h ? " · " + num(f.h) + " holders" : "")]
        : css === "no" ? ["no", T("Problema no contrato: ", "Contract problem: ") + bad] : cut("O contrato não pôde ser checado", "The contract could not be checked");
      case "trades": return css === "ok" ? ["ok", num(f.sel) + T(" vendedores de verdade em 24h: dá para vender", " real sellers in 24h: selling works")]
        : css === "no" ? ["no", T("Negociação fraca: ", "Weak trading: ") + bad] : f.st === "skip" ? ["inf", T("Negociações: não precisou, o token já falhou antes", "Trades: not needed, the token already failed")] : cut("As negociações não carregaram", "The trades did not load");
      case "dev": return css === "ok" ? ["ok", T("Achei o dev ", "Found the dev ") + short(f.a) + T(": nunca vendeu", ": never sold")]
        : css === "no" ? ["no", "Dev " + short(f.a) + ": " + bad] : cut("A checagem do dev não terminou", "The dev check did not finish");
      case "deep": return css === "ok" ? ["ok", f.lk ? num(f.lk) + T(f.lk === 1 ? " carteira ligada ao dev: não vendeu" : " carteiras ligadas ao dev: nenhuma vendeu", f.lk === 1 ? " wallet linked to the dev: it did not sell" : " wallets linked to the dev: none sold") : T("O dev não abasteceu nenhuma carteira no lançamento", "The dev funded no wallet around the launch")]
        : css === "no" ? ["no", T("Carteiras do dev: ", "Dev wallets: ") + bad] : ["inf", T("Carteiras do dev ", "Dev wallets ") + (SKIP[f.w] ? T(SKIP[f.w][0], SKIP[f.w][1]) : T("não checadas", "not checked"))];
      case "p2": return ["p2", T("Passou no filtro! Começa a FASE 2: mais atenção neste token", "It passed the filter! PHASE 2 starts: more attention on this token")];
      case "add": return ["p2", T("Entrou na lista da NEXORA, por enquanto fora do TOP 10", "It joined the NEXORA list, outside the TOP 10 for now")];
      case "links0": return ["inf", T("Procurando as ", "Looking for the ") + num(f.of) + T(" carteiras do site neste token", " wallets of the site in this token")];
      case "link": return ["w", T("Carteira do site ", "Site wallet ") + short(f.a) + T(" comprou ", " bought ") + usd(f.u) + (f.h ? T(" e ainda segura ", " and still holds ") + usd(f.h) : T("; hoje não segura mais", "; it no longer holds it"))];
      case "links": return f.n ? ["ok", num(f.n) + T(f.n === 1 ? " carteira do site negociou este token" : " carteiras do site negociaram este token", f.n === 1 ? " wallet of the site traded this token" : " wallets of the site traded this token") + (f.h ? T("; ", "; ") + num(f.h) + T(f.h === 1 ? " ainda segura" : " ainda seguram", " still holding") : "")]
        : ["inf", T("Nenhuma carteira do site negociou este token ainda", "No wallet of the site traded this token yet")];
      case "map": return ["ok", T("Mapa da carteira do dev pronto: ", "Dev wallet map ready: ") + num(f.n) + T(" movimentos", " moves") + (f.side ? T(" e ", " and ") + num(f.side) + T(f.side === 1 ? " carteira lateral" : " carteiras laterais", f.side === 1 ? " side wallet" : " side wallets") : "")];
      case "place": var t = placeText(f); return [f.st === "gone" ? "no" : "p2", t.charAt(0).toUpperCase() + t.slice(1)];
    }
    return null;
  }
  function lastMsg(j) {
    for (var L = (j && j.log) || [], i = L.length - 1; i >= 0; i--) { var m = msg(L[i]); if (m) return m; }
    return null;
  }
  function lastLine(j) { var m = lastMsg(j); return m ? '<div class="nxsc-last ' + m[0] + '">' + esc(m[1]) + "</div>" : ""; }
  // The feed: newest first, with the minute of the analysis; the last one stands out while it runs.
  function feed(j, live) {
    var L = (j.log || []).map(function (x) { var m = msg(x); return m && [x.t, m]; }).filter(Boolean).reverse();
    if (!L.length) return "";
    return '<section class="nxsc-feed' + (live ? " on" : "") + '"><h4>' + T("O QUE ESTÁ ACONTECENDO", "WHAT IS HAPPENING") + '</h4><ol' + (live ? ' aria-live="polite" aria-relevant="additions"' : "") + ">" + L.map(function (x) {
      return '<li class="' + x[1][0] + '"><time>' + (j.startedAt ? clock(Math.max(0, x[0] - j.startedAt)) : "") + "</time><span>" + esc(x[1][1]) + "</span></li>";
    }).join("") + "</ol></section>";
  }

  // ------------------------------------------------------------- FASE 2 in the result: what the server's own analysis says
  // nxP2 (scripts/wallets_v3.js) follows the live list: st wait, scan, in, below, weak, out.
  function serverState(a) { try { return self.nxP2 ? nxP2.of(a) : null; } catch (e) { return null; } }
  function stateText(x) {
    var why = (x.why || []).map(reason).slice(0, 2).join(" · "), at = x.p ? " · #" + x.p : "";
    switch (x.st) {
      case "in": return ["ok", T("ENTROU NO TOP 10", "IN THE TOP 10") + at, T("A análise completa do servidor também saiu limpa, e ele tem força para estar entre os dez.", "The server's full analysis came out clean too, and it is strong enough to be among the ten.")];
      case "below": return ["watch", T("NA LISTA, FORA DO TOP 10", "ON THE LIST, OUTSIDE THE TOP 10") + at, T("A análise completa saiu limpa. Se ganhar força, ou se alguém do TOP 10 sair, ele sobe.", "The full analysis came out clean. If it gains strength, or someone leaves the TOP 10, it moves up.")];
      case "scan": return ["run", T("ANÁLISE COMPLETA DO SERVIDOR RODANDO", "THE SERVER'S FULL ANALYSIS IS RUNNING"), T("Filtro, dev, carteiras laterais e mapa do dev, tudo de novo, antes de ter um lugar.", "Filter, dev, side wallets and dev map, all over again, before it gets a place.")];
      case "weak": return ["watch", T("MERCADO FRACO AGORA", "WEAK MARKET NOW"), T("Continua sendo acompanhado e volta a ser analisado quando o mercado melhorar", "It is still followed and is analysed again when the market improves") + (why ? ": " + why : "") + "."];
      case "out": return ["no", T("NÃO PASSOU NA ANÁLISE COMPLETA", "DID NOT PASS THE FULL ANALYSIS"), (why || T("não passou no filtro", "did not pass the filter")) + "."];
    }
    return ["run", T("ESPERANDO A ANÁLISE COMPLETA DO SERVIDOR", "WAITING FOR THE SERVER'S FULL ANALYSIS"), T("Está na lista, fora do TOP 10. O servidor olha a fila de tokens a cada poucos minutos.", "It is on the list, outside the TOP 10. The server looks at the waiting tokens every few minutes.")];
  }
  function walletChip(x) {
    var w = null;
    try { w = self.nxP2 && nxP2.wallet(x.a); } catch (e) {}
    var t = "<b>" + (w ? "#" + w.rank + " · " : "") + esc(short(x.a)) + "</b><small>" + T("comprou ", "bought ") + usd(x.u) + (x.h ? T(" · segura ", " · holds ") + usd(x.h) : x.s ? T(" · vendeu ", " · sold ") + usd(x.s) : "") + "</small>";
    return w ? '<button type="button" class="nxsc-w' + (x.h ? " h" : "") + '" data-a="wallet" data-v="' + esc(w.id) + '">' + t + "</button>"
      : '<a class="nxsc-w' + (x.h ? " h" : "") + '" href="https://debank.com/profile/' + esc(x.a) + '" target="_blank" rel="noopener noreferrer">' + t + "</a>";
  }
  function phase2Box(j, r) {
    var p = r.phase2;
    if (!p) return "";
    var sv = serverState(j.address), st = sv ? stateText(sv) : p.place && p.place.st === "gone" ? stateText({ st: "out", why: p.place.why }) : stateText({ st: "wait" });
    var est = !sv && p.place && p.place.st !== "gone" ? placeText(p.place) : "";
    return '<section class="nxsc-p2"><h4><b>' + T("FASE 2", "PHASE 2") + "</b> " + T("O TOKEN PASSOU: MAIS ATENÇÃO NELE", "THE TOKEN PASSED: MORE ATTENTION ON IT") + '</h4><div class="nxsc-p2s ' + st[0] + '"><b>' + esc(st[1]) + "</b><small>" + esc(st[2]) + "</small>" +
      (est ? "<small>" + esc(est.charAt(0).toUpperCase() + est.slice(1)) + ".</small>" : "") + '</div><p class="nxsc-p2w">' +
      (!p.links ? T("As carteiras do site não puderam ser conferidas neste token.", "The site's wallets could not be checked in this token.") : p.links.length
        ? "<b>" + num(p.links.length) + "</b> " + T(p.links.length === 1 ? "carteira do site negociou este token:" : "carteiras do site negociaram este token:", p.links.length === 1 ? "wallet of the site traded this token:" : "wallets of the site traded this token:")
        : T("Nenhuma das ", "None of the ") + num(p.of) + T(" carteiras do site negociou este token ainda.", " wallets of the site traded this token yet.")) + "</p>" +
      (p.links && p.links.length ? '<div class="nxsc-ws">' + p.links.slice(0, 12).map(walletChip).join("") + "</div>" : "") + mapBtn(j, r) +
      (self.nxP2 && sv ? '<button type="button" class="nxsc-top" data-a="top">' + T("VER NO TOP TOKENS ›", "SEE IT IN TOP TOKENS ›") + "</button>" : "") + "</section>";
  }
  function phaseWhy(ph) {
    if (ph.st === "no" && ph.r) return oneVol(ph.r).map(reason).join(" · ");
    if (ph.st === "cut" && ph.r) return oneVol(ph.r).map(reason).join(" · ");
    if (ph.st === "cut") return T("interrompida: a análise passou do tempo", "cut short: the analysis ran out of time");
    return "";
  }
  // The phase on screen now, in one line (the TVs and the cards): the running one, else the last failure.
  function phaseNow(j) {
    var L = phaseList(j), run = L.filter(function (p) { return p.st === "run"; })[0];
    if (run) return { ph: run, text: phaseFact(j, run) };
    var bad = L.filter(function (p) { return p.st === "no"; }).pop() || L.filter(function (p) { return p.st === "cut" && p.r; }).pop();
    return bad ? { ph: bad, text: phaseWhy(bad) } : null;
  }
  function clock(ms) {
    if (ms == null || !isFinite(ms) || ms < 0) return "";
    var s = Math.floor(ms / 1000), m = Math.floor(s / 60);
    return m + ":" + String(s % 60).padStart(2, "0");
  }

  // verdict chip: [css, text]
  function verdict(kind, r) {
    if (!r) return ["q", T("NA FILA", "QUEUED")];
    if (kind === "wallet") {
      if (r.verdict === "REJECTED") return ["no", T("REPROVADA", "REJECTED")];
      if (r.status === "WATCHLIST") return ["watch", T("EM OBSERVAÇÃO", "WATCHLIST")];
      return ["q", T("SEM DADOS SUFICIENTES", "NOT ENOUGH DATA")];
    }
    if (r.verdict === "REJECTED") return ["no", T("REPROVADO", "REJECTED")];
    if (r.passed) return ["ok", T("PASSOU NO FILTRO · QUARENTENA", "PASSED THE FILTER · QUARANTINE")];
    if (r.unchecked) return ["q", T("NÃO DEU PARA CHECAR", "COULD NOT CHECK")];
    return ["watch", T("FORA DO FILTRO", "OUTSIDE THE FILTER")];
  }
  // (23/12/2026) A token that failed one check cannot pass any more: the server says so at once (`early`) and goes on with
  // the dev and the map. [css, verdict, what goes on]
  function early(j) {
    if (!j || !j.early || j.status === "done") return null;
    var v = verdict(j.kind, j.early);
    return [v[0], v[1], j.stage === "map" || j.stage === "deep" ? T("montando o mapa do dev", "building the dev map") : T("conferindo o dev", "checking the dev")];
  }
  function label(j) {
    if (j.kind === "token") return j.symbol ? "$" + esc(String(j.symbol).replace(/^\$/, "")) : short(j.address);
    return isMine(j.id) ? short(j.address) : short(j.address);
  }
  function kindTag(k) { return '<span class="nxsc-k ' + k + '">' + (k === "token" ? "TOKEN" : T("CARTEIRA", "WALLET")) + "</span>"; }

  // ------------------------------------------------------------- Mandy's replies
  function message(job, asked, reused) {
    var tok = job.kind === "token";
    var pre = "";
    if (self.nxqtSay) {
      // (21/12/2026) a recordable line first (scripts/scan_lines.py), the numbers after it; the voice says only the line
      var g = job.status === "done" ? "done" : reused ? "inq" : tok ? "q_t" : "q_w";
      var q = nxqtSay(g);
      var mis = asked === "token" && !tok ? T("Esse endereço é uma carteira, não um token. ", "That address is a wallet, not a token. ")
        : asked === "wallet" && tok ? T("Esse endereço é um token, não uma carteira. ", "That address is a token, not a wallet. ") : "";
      var det;
      if (job.status === "done" && job.result) det = T("Resultado: ", "Result: ") + verdict(job.kind, job.result)[1] + ".";
      else if (job.status === "running" || !job.position) det = T("Analisando agora · resultado em ", "Analysing now · result in ") + mins(job.etaSec) + ".";
      else det = T("Posição " + job.position + " · começa em " + mins(job.startsInSec) + " · resultado em " + mins(job.etaSec) + ".",
        "Position " + job.position + " · starts in " + mins(job.startsInSec) + " · result in " + mins(job.etaSec) + ".");
      return { text: mis + q.text + " " + det, say: q.say };
    }
    if (asked === "token" && !tok) pre = T("Esse endereço é uma carteira, não um token. ", "That address is a wallet, not a token. ");
    if (asked === "wallet" && tok) pre = T("Esse endereço é um token, não uma carteira. ", "That address is a token, not a wallet. ");
    if (job.status === "done" && job.result) {
      var v = verdict(job.kind, job.result)[1];
      return pre + T((tok ? "Esse token" : "Essa carteira") + " foi " + (tok ? "analisado " : "analisada ") + ago(job.doneAt) + ": " + v + ". O resultado completo está na fila.",
        (tok ? "This token" : "This wallet") + " was analysed " + ago(job.doneAt) + ": " + v + ". The full result is in the queue.");
    }
    var what = tok ? T("O token está sendo analisado.", "The token is being analysed.") : T("A carteira está sendo analisada.", "The wallet is being analysed.");
    var how = tok ? T(" Eu confiro o mercado, o contrato, quem vende de verdade, o dev e as carteiras que ele abasteceu.",
      " I check the market, the contract, who really sells, the dev and the wallets they funded.")
      : T(" Eu leio os últimos 30 dias de operações e calculo a nota NEXORA.", " I read the last 30 days of trades and work out the NEXORA score.");
    if (job.position === 0 || !job.position || !job.startsInSec) {
      return pre + what + T(" Começou agora; o resultado sai em " + mins(job.etaSec) + ".", " It started now; the result comes in " + mins(job.etaSec) + ".") + how;
    }
    var p = job.position;
    return pre + what + T(" Entrou na fila na posição " + p + ". Começa em " + mins(job.startsInSec) + "; o resultado sai em " + mins(job.etaSec) + ".",
      " It is number " + p + " in the queue. It starts in " + mins(job.startsInSec) + "; the result comes in " + mins(job.etaSec) + ".") + how;
  }

  window.nxScanActs = function (n) {
    var job = n && n.job;
    if (!job) return [];
    var A = [{ html: '<button type="button" class="mt-act-b go" data-scanq="' + esc(job.id) + '">' + T("VER NA FILA ›", "SEE THE QUEUE ›") + "</button>" }];
    if (self.nxqtCard) A.unshift({ html: nxqtCard(job) });      // the live card of this analysis, inside the terminal
    if (job.kind === "token") A.push({ href: "https://dexscreener.com/robinhood/" + job.address, l: "DEXSCREENER ↗" });
    else A.push({ href: "https://debank.com/profile/" + job.address, l: "DEBANK ↗" });
    A.push({ href: "https://robinhoodchain.blockscout.com/address/" + job.address, l: "BLOCKSCOUT ↗" });
    return A;
  };

  // query: from nxMandyAssetQuery; show(text, ctx) writes Mandy's answer; fallback() runs the old lookup.
  window.nxScanLookup = function (query, show, fallback) {
    if (NXSC.skip || !query || !ADDR.test(query.reference || "")) return false;
    if (query.chain && query.chain !== "unknown" && query.chain !== "robinhood") return false;
    if (NXSC.enabled === false) return false;
    var asked = query.kind === "token" || query.kind === "wallet" ? query.kind : null;
    var again = function () { window.nxScanLookup(query, show, fallback); };
    var premium = function () {
      show(T("Colocar na fila do scan é premium: precisa de 250 mil $NEXORA na carteira conectada.",
        "Putting it in the scan queue is premium: you need 250,000 $NEXORA in the connected wallet."), { k: "scan", job: null });
    };
    // PREMIUM (21/12/2026): putting a token or a wallet in the queue needs the $NEXORA balance (scripts/premium.js)
    if (self.nxPrGate && nxPrGate("queue", null, again)) { premium(); return true; }
    submit(query.reference.toLowerCase(), asked).then(function (r) {
      if (r && r.error === "premium_required") { premium(); return self.nxPrDenied && nxPrDenied("queue", again); }
      if (!r || r.enabled === false) { NXSC.enabled = false; return fallback(); }
      if (r.error === "network" || r.error === "unavailable" || r.error === "no_activity" || r.error === "bad_address") return fallback();
      NXSC.enabled = true;
      if (r.error === "not_a_token") {
        return show(T("Esse endereço é um contrato da Robinhood Chain, mas não é um token nem uma carteira. Não há o que analisar nele.",
          "That address is a Robinhood Chain contract, but it is neither a token nor a wallet. There is nothing to analyse there."),
          { k: "lookup", results: [] });
      }
      if (r.error === "rate_limited") {
        return show(T("Você já mandou várias análises nesta última hora. Espere um pouco e mande de novo; as que você mandou continuam na fila.",
          "You sent several analyses in the last hour. Wait a little and send it again; the ones you sent are still in the queue."), { k: "scan", job: null });
      }
      if (r.error === "read_only") return show(T(TEST[0], TEST[1]), { k: "scan", job: null });
      if (r.error === "queue_full") {
        return show(T("A fila está cheia agora. Tente de novo em alguns minutos.", "The queue is full right now. Try again in a few minutes."), { k: "scan", job: null });
      }
      if (!r.ok || !r.job) return fallback();
      remember(r.job);
      NXSC.st[r.job.id] = { job: r.job, at: Date.now() };
      watch();
      var msg = message(r.job, asked, r.reused);
      if (typeof msg === "string") msg = { text: msg, say: "" };
      show(msg.text, { k: "scan", job: r.job, sayAs: msg.say });
      if (window.NXTV && NXTV.fresh) NXTV.fresh(r.job.id);
    });
    return true;
  };

  NXSC.verdict = verdict; NXSC.stage = stageText; NXSC.label = label; NXSC.mine = isMine;
  NXSC.phases = phaseList; NXSC.phaseFact = phaseFact; NXSC.phaseWhy = phaseWhy; NXSC.phaseNow = phaseNow; NXSC.reason = reason; NXSC.clock = clock; NXSC.early = early;
  NXSC.lastMsg = lastMsg;                                    // [css, text] of the newest message
  NXSC.two = function (j) { return !!(j && j.live && j.live.p2); };   // this analysis is in FASE 2
  // the job's whole list of running analyses (one per side TV), also from a server from before the 5 TVs
  NXSC.runs = function (s) { return s ? s.runs || (s.running ? [Object.assign({ slot: 0 }, s.running)] : []) : []; };

  // ------------------------------------------------------------- watching own jobs (toast when done)
  function watch() {
    clearTimeout(NXSC.watch);
    var pending = mine().filter(function (j) { return !j.seen && Date.now() - j.at < 6 * 3600 * 1000; }).slice(0, 3);
    if (!pending.length) return;
    NXSC.watch = setTimeout(function () {
      if (document.hidden) return watch();
      Promise.all(pending.map(function (j) { return api("?id=" + j.id); })).then(function (res) {
        res.forEach(function (r) {
          if (!r || !r.job) return;
          var was = NXSC.st[r.job.id] && NXSC.st[r.job.id].job.status;
          NXSC.st[r.job.id] = { job: r.job, at: Date.now() };     // the live card in the terminal follows this
          // started or finished: the TVs and the terminal panel ask again now, not at their next look
          if (was && was !== r.job.status && window.NXTV && NXTV.fresh) NXTV.fresh(r.job.id + "-" + r.job.status);
          var told = NXSC.told || (NXSC.told = {});
          if (r.job.status === "done") {
            NXSC.full[r.job.id] = r.job;
            markSeen(r.job.id);
            if (told[r.job.id] !== verdict(r.job.kind, r.job.result)[1] || (r.job.result && r.job.result.map)) toast(r.job, told[r.job.id]);
          } else if (early(r.job) && !told[r.job.id]) {
            told[r.job.id] = early(r.job)[1];
            toast(Object.assign({}, r.job, { result: r.job.early }), "", 1);
          }
        });
        watch();
      });
    }, NXSC.open || document.documentElement.classList.contains("mt-on") ? 6000 : 9000);
  }

  function toast(job, before, soon) {
    // inside Mandy's terminal the live card of this analysis already shows the result (scripts/scan_term.js)
    if (document.documentElement.classList.contains("mt-on") && document.querySelector('.nxqt-job[data-qt="' + String(job.id).replace(/["\\]/g, "") + '"]')) return;
    var el = document.getElementById("nxsc-toast");
    if (!el) {
      el = document.createElement("button");
      el.id = "nxsc-toast";
      el.type = "button";
      el.setAttribute("data-noi18n", "");
      document.body.appendChild(el);
      el.addEventListener("click", function () { el.classList.remove("on"); openQ(el.dataset.id); });
    }
    var v = verdict(job.kind, job.result);
    el.dataset.id = job.id;
    el.className = "on " + v[0];
    el.innerHTML = '<i class="d"></i><span>' + (soon ? T("JÁ TEM RESPOSTA", "ALREADY ANSWERED") : before === v[1] ? T("MAPA DO DEV PRONTO", "DEV MAP READY") : T("ANÁLISE PRONTA", "ANALYSIS READY")) + " · <b>" + label(job) + "</b> · " + esc(v[1]) + '</span><em>' + T("VER ›", "SEE ›") + "</em>";
    clearTimeout(el._t);
    el._t = setTimeout(function () { el.classList.remove("on"); }, 14000);
    if (NXSC.open) render();
  }

  // Puts an address in the queue and opens its own screen (its address on the site is /$name from here on).
  var TEST = ["Este é o site de teste: ele mostra a fila do site oficial, mas não manda endereços novos para ela. Mande lá e cole aqui de novo.",
    "This is the test site: it shows the queue of the official one but does not send new addresses to it. Send it there and paste it here again."];
  function send(v, msg, inp) {
    var say = function (p, e) { if (msg) msg.textContent = T(p, e); };
    var again = function () { send(v, msg && msg.isConnected ? msg : document.querySelector("#nxsc .nxsc-msg, #nxsc .nxsc-say"), inp); };
    var premium = function () { say("Colocar na fila é premium: conecte uma carteira com 250 mil $NEXORA.", "Putting it in the queue is premium: connect a wallet with 250,000 $NEXORA."); };
    if (self.nxPrGate && nxPrGate("queue", null, again)) return premium();
    say("Mandando para a fila…", "Sending to the queue…");
    submit(v, null).then(function (r) {
      if (r && r.error === "premium_required") { premium(); self.nxPrDenied && nxPrDenied("queue", again); }
      else if (r && r.ok && r.job) {
        remember(r.job); watch();
        if (inp) inp.value = "";
        if (window.NXTV && NXTV.fresh) NXTV.fresh(r.job.id);
        if (!NXSC.open) return;
        var list = !NXSC.sel;
        NXSC.show({ job: r.job });
        NXSC.list = list ? 1 : 0;
      } else if (r && r.enabled === false) say("A fila do scan ainda não está ligada neste site.", "The scan queue is not switched on for this site yet.");
      else if (r && r.error === "read_only") say(TEST[0], TEST[1]);
      else if (r && r.error === "not_a_token") say("É um contrato, mas não é um token nem uma carteira.", "It is a contract, but neither a token nor a wallet.");
      else if (r && r.error === "no_activity") say("Esse endereço não tem nenhuma atividade na Robinhood Chain.", "That address has no activity on Robinhood Chain.");
      else if (r && r.error === "rate_limited") say("Você já mandou várias análises nesta hora. Espere um pouco.", "You sent several analyses this hour. Wait a little.");
      else if (r && r.error === "queue_full") say("A fila está cheia agora. Tente de novo em alguns minutos.", "The queue is full right now. Try again in a few minutes.");
      else say("A fila não respondeu agora. Tente de novo em instantes.", "The queue did not answer. Try again in a moment.");
    });
  }

  // ------------------------------------------------------------- the overlay
  function el() {
    var o = document.getElementById("nxsc");
    if (o) return o;
    o = document.createElement("div");
    o.id = "nxsc";
    o.setAttribute("data-noi18n", "");
    o.setAttribute("role", "dialog");
    o.setAttribute("aria-modal", "true");
    o.setAttribute("aria-labelledby", "nxsc-t");
    o.hidden = true;
    document.body.appendChild(o);
    o.addEventListener("click", function (e) {
      if (e.target === o) return closeQ();
      var b = e.target.closest("[data-a]");
      if (!b) return;
      var a = b.getAttribute("data-a");
      if (a === "x") closeQ();
      else if (a === "back") NXSC.back();
      else if (a === "again") send(b.getAttribute("data-v"), o.querySelector(".nxsc-say"));
      else if (a === "open") { NXSC.list = 1; NXSC.focus = null; NXSC.sel = b.getAttribute("data-id"); render(); loadFull(NXSC.sel); livePoll(); }
      else if (a === "map") openMap(NXSC.full[NXSC.sel], b);
      else if (a === "top" || a === "wallet") { closeQ(); try { a === "top" ? nxP2.top() : nxP2.open(b.getAttribute("data-v")); } catch (x) {} }
      else if (a === "copy") { try { navigator.clipboard.writeText(b.getAttribute("data-v")); b.textContent = T("COPIADO", "COPIED"); } catch (x) {} }
    });
    o.addEventListener("submit", function (e) {
      e.preventDefault();
      var inp = o.querySelector(".nxsc-in input"), v = (inp.value || "").trim();
      var msg = o.querySelector(".nxsc-msg");
      if (!ADDR.test(v)) { msg.textContent = T("Cole um endereço 0x… de 42 caracteres (token ou carteira da Robinhood Chain).", "Paste a 42-character 0x… address (a Robinhood Chain token or wallet)."); return; }
      send(v.toLowerCase(), msg, inp);
    });
    return o;
  }

  // id: a job to show, on its own screen: the live investigation while it waits or runs (22/12/2026: "ao clicar na tv mostra
  // o token sendo investigado em tempo real"), the result when it is done.
  function openQ(id) {
    var o = el();
    if (!NXSC.open) NXSC.opener = document.activeElement;
    NXSC.open = true;
    NXSC.sel = id || null;
    NXSC.list = 0;
    NXSC.focus = null;
    NXSC.scrolled = false;
    o.hidden = false;
    requestAnimationFrame(function () { o.classList.add("on"); });
    render();
    refresh();
    if (NXSC.sel) { loadFull(NXSC.sel); livePoll(); if (ADDR.test(NXSC.sel) && !NXSC.old[NXSC.sel]) look(NXSC.sel); }
    var first = o.querySelector(NXSC.sel ? "[data-a=back]" : ".nxsc-x");
    first && setTimeout(function () { first.focus({ preventScroll: true }); }, 60);
  }
  function closeQ() {
    var o = document.getElementById("nxsc");
    if (!o || !NXSC.open) return;
    NXSC.open = false;
    clearTimeout(NXSC.timer);
    clearTimeout(NXSC.ltimer);
    o.classList.remove("on");
    setTimeout(function () { if (!NXSC.open) o.hidden = true; }, 220);
    try { if (location.hash === "#fila" || location.hash === "#queue") history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
    if (NXSC.opener && NXSC.opener.focus) try { NXSC.opener.focus(); } catch (e) {}
    sync();
  }
  NXSC.openQ = openQ;
  NXSC.closeQ = closeQ;

  // The address of a scanned token, /$name (24/12/2026, scripts/addresses.js and api/_scan_names.cjs).
  // NXSC.old: contracts without an analysis to show: contract -> {address, symbol, at, v} (at = when it was analysed, if it was).
  NXSC.old = {};
  NXSC.list = 0;                                             // the analysis on the screen was opened from the list
  function sync() { if (self.nxAdScan) self.nxAdScan(); }
  NXSC.by = function (name) { return api("?name=" + encodeURIComponent(name), { cache: "default" }); };
  NXSC.show = function (r) {
    if (r.job) { NXSC.live[r.job.id] = Object.assign(r.job, { _at: Date.now() }); return openQ(r.job.id); }
    NXSC.old[r.gone.address] = r.gone;
    openQ(r.gone.address);
  };
  // What is on the screen, for the address: the job, the contract, or null while it is not known yet.
  NXSC.now = function () { var id = NXSC.sel, j = pick(id) || NXSC.old[id]; return j && j.address ? { id: j.id || null, kind: j.kind || "token", address: j.address, symbol: j.symbol, sl: j.sl } : null; };
  NXSC.back = function () { NXSC.sel = null; render(); };
  // the dev's map of an analysis, by its address (/$name/dev); no() when it has none
  NXSC.map = function (id, no) {
    var go = function (j) { if (j && j.result && j.result.map && j.result.dev) { openMap(j); return 1; } };
    if (go(NXSC.full[id])) return;
    api("?id=" + encodeURIComponent(id)).then(function (r) { if (!NXSC.open || NXSC.sel !== id || !go(r && r.job)) no && no(); });
  };
  function look(a) {
    NXSC.by(a).then(function (r) {
      if (!NXSC.open || NXSC.sel !== a) return;
      if (r && r.job) { NXSC.live[r.job.id] = Object.assign(r.job, { _at: Date.now() }); NXSC.sel = r.job.id; render(); loadFull(r.job.id); return livePoll(); }
      NXSC.old[a] = r && r.gone || { address: a };
      render();
    });
  }

  function refresh() {
    clearTimeout(NXSC.timer);
    if (!NXSC.open) return;
    api("").then(function (s) {
      if (s && s.enabled === false) NXSC.enabled = false;
      else if (s && !s.error) { NXSC.enabled = true; NXSC.snap = s; NXSC.snapAt = Date.now(); }
      render();
      if (NXSC.sel && !NXSC.full[NXSC.sel]) loadFull(NXSC.sel);
      NXSC.timer = setTimeout(refresh, document.hidden ? 15000 : 5000);
    });
  }
  function loadFull(id) {
    var f = NXSC.full[id];
    if (f && f.status === "done" || ADDR.test(id)) return;
    api("?id=" + encodeURIComponent(id)).then(function (r) {
      if (r && r.error === "not_found" && !pick(id)) {       // the 3 days are over: what this browser still knows of it
        NXSC.old[id] = NXSC.old[id] || Object.assign({ over: 1 }, mine().filter(function (j) { return j.id === id; })[0]);
        if (NXSC.open && NXSC.sel === id) render();
      }
      if (r && r.job) { r.job._at = Date.now(); NXSC.full[id] = r.job; if (NXSC.open && NXSC.sel === id) render(); }
    });
  }
  // The live screen follows its job with GET /api/scan?live=<id> (one Redis command, a CDN copy of 3 s): every 4 s while it
  // runs, every 8 s while it waits; when it ends, the full result is read once.
  NXSC.live = {};
  function livePoll() {
    clearTimeout(NXSC.ltimer);
    var id = NXSC.sel;
    if (!NXSC.open || !id || ADDR.test(id) || NXSC.old[id]) return;
    var j = pick(id);
    if (j && j.status === "done" && NXSC.full[id] && NXSC.full[id].status === "done") return;
    if (document.hidden) { NXSC.ltimer = setTimeout(livePoll, 8000); return; }
    api("?live=" + encodeURIComponent(id), { cache: "default" }).then(function (r) {
      if (NXSC.sel !== id || !NXSC.open) return;
      if (r && r.job) {
        r.job._at = Date.now();
        NXSC.live[id] = r.job;
        if (r.job.status === "done") loadFull(id);
        render();
      }
      NXSC.ltimer = setTimeout(livePoll, r && r.job && r.job.status === "queued" ? 8000 : 4000);
    });
  }
  // The freshest copy of a job among the full read, the live read, the queue and the TV copy (the full result wins when done).
  function pick(id) {
    var full = NXSC.full[id];
    if (full && full.status === "done") return full;
    var c = [];
    if (full) c.push([full, full._at || 0]);
    if (NXSC.live[id]) c.push([NXSC.live[id], NXSC.live[id]._at || 0]);
    var s = NXSC.snap;
    if (s) {
      var x = NXSC.runs(s).filter(function (y) { return y && y.id === id; })[0];
      if (x) x = Object.assign({ status: "running" }, x);
      else x = [].concat(s.waiting || [], s.recent || []).filter(function (y) { return y && y.id === id; })[0];
      if (x) c.push([x, NXSC.snapAt || 0]);
    }
    var d = window.NXTV && NXTV.data;
    if (d) {
      var t = NXSC.runs(d).filter(function (y) { return y.id === id; })[0];
      if (t) c.push([Object.assign({ status: "running" }, t), NXTV.at || 0]);
    }
    if (!c.length) return null;
    var done = c.filter(function (y) { return y[0].status === "done"; })[0];
    if (done) return done[0];
    c.sort(function (a, b) { return b[1] - a[1]; });
    var best = Object.assign({}, c[0][0]);
    if (!best._at) best._at = c[0][1];
    if (!best.live) { var lv = c.filter(function (y) { return y[0].live; })[0]; if (lv) best.live = lv[0].live; }
    // the lists carry only the last messages: the longest copy has the whole feed, plus what is newer in the others
    var log = c.reduce(function (a, y) { return (y[0].log || []).length > a.length ? y[0].log : a; }, []);
    if (log.length) best.log = c.reduce(function (a, y) { return a.concat((y[0].log || []).filter(function (m) { return m.t > a[a.length - 1].t; })); }, log.slice());
    return best;
  }
  // Between two reads the bar keeps moving toward the expected end (never past 97%) and the minutes count down.
  function liveP(j) {
    var dt = Math.max(0, (Date.now() - (j._at || Date.now())) / 1000);
    var p = j.progress || 0, eta = j.etaSec != null ? Math.max(0, j.etaSec - dt) : null;
    if (j.etaSec > 0) p = Math.min(0.97, p + (1 - p) * Math.min(1, dt / j.etaSec));
    return { p: Math.max(0.03, Math.min(1, p)), eta: eta };
  }
  // Once a second, only the moving numbers of the live screen change (the rest is redrawn when new data arrives).
  setInterval(function () {
    if (!NXSC.open || !NXSC.sel || document.hidden) return;
    var o = document.getElementById("nxsc"), j = pick(NXSC.sel);
    if (!o || !j || j.status !== "running") return;
    var l = liveP(j), q = function (k) { return o.querySelector('[data-nx="' + k + '"]'); };
    var e = q("el"), b = q("bar"), pc = q("pct"), et = q("eta");
    if (e && j.startedAt) e.textContent = clock(Date.now() - j.startedAt);
    if (b) b.style.width = Math.round(100 * l.p) + "%";
    if (pc) pc.textContent = Math.round(100 * l.p) + "%";
    if (et) et.textContent = mins(l.eta);
  }, 1000);

  function bar(p, live) { return '<div class="nxsc-bar"><i' + (live ? ' data-nx="bar"' : "") + ' style="width:' + Math.round(Math.max(3, Math.min(100, 100 * (p || 0)))) + '%"></i></div>'; }
  function pips(j) {
    return '<span class="nxsc-pips" aria-hidden="true">' + phaseList(j).map(function (p) { return '<i class="' + p.st + '" title="' + esc(p.name) + '"></i>'; }).join("") + "</span>";
  }
  var PICON = { ok: "✓", no: "✕", skip: "–", cut: "!", run: "", wait: "", done: "✓" };
  // The phases one under the other, with the time each one started, what was read and what failed.
  function timeline(j, live) {
    var L = phaseList(j), t0 = j.startedAt, two = L.some(function (p) { return p.k === "links"; });
    var part = function (n, text) { return '<li class="nxsc-part p' + n + '"><b>' + T("FASE ", "PHASE ") + n + "</b> <span>" + text + "</span></li>"; };
    var rows = L.map(function (p) {
      var fact = phaseFact(j, p), why = phaseWhy(p);
      return (two && p.k === "meta" ? part(1, T("O FILTRO", "THE FILTER")) : two && p.k === "links" ? part(2, T("PASSOU: MAIS ATENÇÃO NELE", "PASSED: MORE ATTENTION ON IT")) : "") + '<li class="' + p.st + '"><i class="nxsc-tl-ic">' + (PICON[p.st] || "") + '</i><span class="nxsc-tl-t">' + (p.t && t0 ? clock(p.t - t0) : "") +
        "</span><div><b>" + esc(p.name) + "</b>" + (fact ? '<span class="nxsc-tl-f">' + esc(fact) + "</span>" : "") + (why ? '<span class="nxsc-tl-w">' + esc(why) + "</span>" : "") + "</div></li>";
    }).join("");
    var end = j.status === "done";
    // what comes after the filter, while it can still pass
    if (!two && !end && j.kind === "token" && !early(j) && j.live && j.live.ph && j.live.ph.some(function (p) { return p.k === "links"; })) {
      rows += part(2, T("SE PASSAR: CARTEIRAS DO SITE, LISTA, MAPA DO DEV E TOP 10", "IF IT PASSES: SITE WALLETS, LIST, DEV MAP AND TOP 10"));
    }
    return '<ol class="nxsc-tl' + (live ? " nxsc-tlv" : "") + '">' + rows + '<li class="end ' + (end ? "ok" : "wait") + '"><i class="nxsc-tl-ic">' + (end ? "◉" : "") + '</i><span class="nxsc-tl-t">' +
      (end && t0 && j.doneAt ? clock(j.doneAt - t0) : "") + "</span><div><b>" + T("RESULTADO", "RESULT") + "</b></div></li></ol>";
  }
  function item(j, extra) {
    var me = isMine(j.id) ? '<span class="nxsc-me">' + T("SUA", "YOURS") + "</span>" : "";
    return '<li class="nxsc-it' + (isMine(j.id) ? " me" : "") + (j.id === NXSC.focus ? " hl" : "") + '"><button type="button" data-a="open" data-id="' + esc(j.id) + '">' +
      kindTag(j.kind) + "<b>" + label(j) + "</b>" + me + '<span class="nxsc-sp"></span>' + (extra || "") + "</button></li>";
  }

  function render() {
    sync();
    var o = el();
    var s = NXSC.snap;
    var n = (s && s.slots) || 5;
    var head = '<header class="nxsc-h"><div><b id="nxsc-t">' + T("FILA DO SCAN", "SCAN QUEUE") + "</b><small>" +
      (n > 1 ? (matchMedia("(max-width: 1240px)").matches   // phones and tablets have no side TVs
        ? T("Até " + n + " ao mesmo tempo, por ordem de chegada · ~10 min cada, máximo 40", "Up to " + n + " at a time, first come first served · ~10 min each, 40 at most")
        : T("Até " + n + " ao mesmo tempo, uma em cada TV, por ordem de chegada · ~10 min cada, máximo 40",
          "Up to " + n + " at a time, one on each TV, first come first served · ~10 min each, 40 at most"))
        : T("Um por vez, por ordem de chegada · ~10 min cada, máximo 40", "One at a time, first come first served · ~10 min each, 40 at most")) +
      '</small></div><button type="button" class="nxsc-x" data-a="x" aria-label="' + T("Fechar", "Close") + '">✕</button></header>';
    if (NXSC.sel) {
      // the live screen is redrawn when new data arrives: same job = keep the scroll and the focused button
      var html = head + detail(NXSC.sel) + foot(), box = o.firstChild;
      if (box && box._h === html) return;
      var same = box && box._sel === NXSC.sel, body = box && box.querySelector(".nxsc-body"), top = body ? body.scrollTop : 0;
      var act = document.activeElement, key = act && o.contains(act) ? act.getAttribute("data-a") : null;
      o.innerHTML = '<div class="nxsc-box nxsc-sel">' + html + "</div>";
      box = o.firstChild; box._h = html; box._sel = NXSC.sel;
      body = box.querySelector(".nxsc-body");
      if (same && body) body.scrollTop = top;
      if (key) { var f2 = o.querySelector('[data-a="' + key + '"]'); if (f2) f2.focus({ preventScroll: true }); }
      return;
    }
    var form = '<form class="nxsc-in"><input type="text" inputmode="text" autocomplete="off" spellcheck="false" maxlength="42" aria-label="' +
      T("Endereço do token ou da carteira", "Token or wallet address") + '" placeholder="' + T("Cole o contrato do token ou a carteira (Robinhood)", "Paste a token contract or a wallet (Robinhood)") +
      '"><button type="submit">' + T("ANALISAR", "ANALYSE") + '</button></form><p class="nxsc-msg" aria-live="polite"></p>';
    var body = "";
    if (NXSC.enabled === false) {
      body = '<p class="nxsc-empty">' + T("A fila do scan ainda não está ligada neste site (falta o armazenamento da fila na Vercel).", "The scan queue is not switched on for this site yet (the queue storage on Vercel is missing).") + "</p>";
    } else if (!s) {
      body = '<p class="nxsc-empty">' + T("Carregando a fila…", "Loading the queue…") + "</p>";
    } else {
      var runs = NXSC.runs(s).slice().sort(function (a, b) { return (a.slot || 0) - (b.slot || 0); });
      body += '<section class="nxsc-now"><h4>' + T("ANALISANDO AGORA", "ANALYSING NOW") + (runs.length ? " · " + runs.length + " / " + n : "") + "</h4>";
      runs.forEach(function (r) {
        var now = phaseNow(r), er = early(r);
        body += '<button type="button" class="nxsc-cur' + (isMine(r.id) ? " me" : "") + (r.id === NXSC.focus ? " hl" : "") + '" data-a="open" data-id="' + esc(r.id) + '"><div class="nxsc-row">' + kindTag(r.kind) + "<b>" + label(r) + "</b>" +
          (isMine(r.id) ? '<span class="nxsc-me">' + T("SUA", "YOURS") + "</span>" : "") + (n > 1 ? '<span class="nxsc-tvn">TV ' + ((r.slot || 0) + 1) + "</span>" : "") +
          '<span class="nxsc-sp"></span><span class="nxsc-eta">' + T("falta ", "") + mins(r.etaSec) + T("", " left") + "</span></div>" +
          bar(r.progress) + pips(r) + '<div class="nxsc-st"><i class="nxsc-pulse"></i>' + esc(now && now.ph.st === "run" ? now.ph.name + (now.text ? " · " + now.text : "") : stageText(r)) +
          '</div>' + lastLine(r) + (NXSC.two(r) ? '<span class="nxsc-v p2">' + T("PASSOU · FASE 2", "PASSED · PHASE 2") + "</span> " : "") + (er ? '<span class="nxsc-v ' + er[0] + '">' + esc(er[1]) + '</span> ' : "") + '<span class="nxsc-go">' + T("VER AO VIVO ›", "WATCH LIVE ›") + "</span></button>";
      });
      if (!runs.length) body += '<p class="nxsc-empty">' + T("Nada rodando agora. Cole um endereço acima.", "Nothing running now. Paste an address above.") + "</p>";
      body += "</section>";
      body += '<section class="nxsc-wait"><h4>' + T("NA FILA", "WAITING") + " · " + s.waiting.length + "</h4>";
      body += s.waiting.length ? "<ol>" + s.waiting.map(function (j) {
        return item(j, '<span class="nxsc-pos">#' + j.position + '</span><span class="nxsc-eta">' + T("começa em ", "starts in ") + mins(j.startsInSec) + "</span>");
      }).join("") + "</ol>" : '<p class="nxsc-empty">' + T("Ninguém esperando.", "Nobody waiting.") + "</p>";
      body += "</section>";
      var own = mine().map(function (m) { return NXSC.full[m.id]; }).filter(function (j) { return j && j.status === "done"; });
      var recent = s.recent.slice(0, 15);
      var res = function (j) {
        var v = verdict(j.kind, j.result);
        return item(j, '<span class="nxsc-v ' + v[0] + '">' + esc(v[1]) + '</span><span class="nxsc-eta">' + ago(j.doneAt) + "</span>");
      };
      if (own.length) body += '<section class="nxsc-done"><h4>' + T("SUAS ANÁLISES", "YOUR ANALYSES") + "</h4><ul>" + own.map(res).join("") + "</ul></section>";
      body += '<section class="nxsc-done"><h4>' + T("ÚLTIMOS RESULTADOS", "LATEST RESULTS") + "</h4>" +
        (recent.length ? "<ul>" + recent.map(res).join("") + "</ul>" : '<p class="nxsc-empty">' + T("Ainda nenhum resultado.", "No results yet.") + "</p>") + "</section>";
    }
    var keep = o.querySelector(".nxsc-in input"), val = keep ? keep.value : "", focused = keep && document.activeElement === keep;
    var msgOld = o.querySelector(".nxsc-msg"), msg = msgOld ? msgOld.textContent : "";
    o.innerHTML = '<div class="nxsc-box">' + head + form + '<div class="nxsc-body">' + body + "</div>" + foot() + "</div>";
    var inp = o.querySelector(".nxsc-in input");
    if (inp) { inp.value = val; if (focused) inp.focus(); }
    var m = o.querySelector(".nxsc-msg");
    if (m) m.textContent = msg;
    var hl = o.querySelector(".hl");
    if (hl && !NXSC.scrolled) { NXSC.scrolled = true; try { hl.scrollIntoView({ block: "center" }); } catch (e) {} }
  }
  function foot() {
    return '<footer class="nxsc-f">' + T("Não é recomendação de compra. Nenhum token ou carteira é aprovado automaticamente: o melhor resultado possível é QUARENTENA.",
      "Not a buy recommendation. No token or wallet is approved automatically: the best possible result is QUARANTINE.") + "</footer>";
  }

  function checks(title, list, okText) {
    var bad = oneVol((list || []).filter(Boolean));
    var nc = bad.length && bad.every(function (c) { return UNREAD[c]; });
    return '<li class="' + (nc ? "skip" : bad.length ? "no" : "ok") + '"><b>' + (nc ? "–" : bad.length ? "✕" : "✓") + " " + esc(title) + "</b><span>" +
      (bad.length ? bad.map(reason).map(esc).join(" · ") : esc(okText)) + "</span></li>";
  }
  function stat(k, v) { return "<div><small>" + esc(k) + "</small><b>" + v + "</b></div>"; }

  // Why a token is out, in a full sentence (22/12/2026, owner: a finished analysis must say why). Facts only, no cuts or weights.
  var WHY = {
    TRANSFER_PAUSABLE: ["Quem controla o contrato pode pausar as transferências. Numa pausa, ninguém consegue vender.", "Whoever controls the contract can pause transfers. During a pause nobody can sell."],
    HONEYPOT: ["É um honeypot: dá para comprar, mas não para vender.", "It is a honeypot: you can buy, but not sell."],
    CANNOT_BUY: ["O contrato não deixa comprar.", "The contract does not allow buying."],
    CANNOT_SELL_ALL: ["O contrato não deixa vender tudo o que você tem.", "The contract does not let you sell everything you hold."],
    OWNER_CAN_CHANGE_BALANCE: ["O dono pode mudar o saldo das carteiras.", "The owner can change wallet balances."],
    HIDDEN_OWNER: ["O contrato tem um dono escondido.", "The contract has a hidden owner."],
    CAN_TAKE_BACK_OWNERSHIP: ["O dono pode retomar o controle do contrato depois de abrir mão dele.", "The owner can take control back after giving it up."],
    SELF_DESTRUCT: ["O contrato pode ser destruído pelo dono.", "The contract can be destroyed."],
    BLACKLIST: ["O contrato pode bloquear carteiras: a sua pode ficar sem vender.", "The contract can block wallets: yours could be unable to sell."],
    WHITELIST: ["Só carteiras liberadas pelo contrato podem negociar.", "Only wallets the contract allows can trade."],
    TAX_MODIFIABLE: ["A taxa de compra e venda pode ser aumentada depois.", "The buy and sell tax can be raised later."],
    PERSONAL_TAX_MODIFIABLE: ["O contrato pode cobrar uma taxa diferente de cada carteira.", "The contract can charge each wallet a different tax."],
    TRADING_COOLDOWN: ["O contrato obriga a esperar entre uma negociação e outra.", "The contract forces a wait between trades."],
    UPGRADEABLE_PROXY: ["O código do contrato pode ser trocado depois.", "The contract's code can be replaced later."],
    CREATOR_MADE_HONEYPOTS: ["Quem criou este token já fez honeypots.", "Whoever made this token made honeypots before."],
    BUY_TAX_HIGH: ["A taxa de compra é alta demais.", "The buy tax is too high."], SELL_TAX_HIGH: ["A taxa de venda é alta demais.", "The sell tax is too high."],
    TRANSFER_TAX_HIGH: ["A taxa de transferência é alta demais.", "The transfer tax is too high."],
    MINTABLE_BY_OWNER: ["O dono pode criar mais tokens e diluir quem comprou.", "The owner can mint more tokens and dilute buyers."],
    DEV_SOLD: ["O dev vendeu tokens. Na NEXORA, qualquer venda do dev reprova.", "The dev sold tokens. On NEXORA, any sale by the dev rejects the token."],
    DEV_SIDE_WALLET_SOLD: ["Uma carteira que o dev abasteceu vendeu o token.", "A wallet the dev funded sold the token."],
    DEV_SIBLING_SOLD: ["Uma carteira ligada a quem financiou o dev vendeu o token.", "A wallet linked to the dev's funder sold the token."],
    DEV_CONTROLS_LIQUIDITY: ["O dev controla a liquidez e pode retirar tudo de uma vez.", "The dev controls the liquidity and can pull it all at once."],
    DEV_REMOVED_LIQUIDITY: ["O dev, ou uma carteira ligada a ele, tirou liquidez do pool. Sem ela, não há dinheiro para pagar quem vende.", "The dev, or a wallet linked to them, took liquidity out of the pool. Without it there is no money to pay sellers."],
    LINKED_TO_RUG: ["Uma carteira ligada ao dev abriu o pool de outro token e tirou o dinheiro dele.", "A wallet linked to the dev opened another token's pool and took its money out."],
    POOL_MONEY_LOW: ["Quase não há dinheiro de verdade no pool: a liquidez que aparece é o próprio token, e quem vender não recebe.", "There is almost no real money in the pool: the liquidity shown is the token itself, and sellers would not get paid."],
    PRICE_COLLAPSE: ["O preço despencou nas últimas horas.", "The price collapsed in the last hours."],
    DRAWDOWN_ABOVE_MAX: ["O preço está longe demais do topo recente.", "The price is too far below its recent high."],
    LIQUIDITY_BELOW_MIN: ["Tem pouca liquidez: vender pode derrubar o preço ou nem ser possível.", "There is little liquidity: selling can sink the price or not work at all."],
    LIQUIDITY_TO_VALUATION_LOW: ["A liquidez é pequena para o valor do token: não há dinheiro para todo mundo sair.", "Liquidity is small for the token's value: there is not enough money for holders to get out."],
    VALUATION_BELOW_MIN: ["O valor de mercado é baixo demais.", "The market value is too low."],
    WASH_TRADING: ["O volume parece feito por robô, com muitas negociações minúsculas.", "The volume looks bot made, with many tiny trades."],
    HONEYPOT_HOLD_OPEN: ["Há uma suspeita de honeypot em revisão.", "A honeypot suspicion is under review."],
    DEV_SHARED_DEPLOYER: ["Foi lançado por um robô de lançamento: não dá para saber quem é o dev nem se ele vendeu.", "It was launched by a launch bot: there is no way to know who the dev is or whether they sold."],
  };
  // "no volume" says it all: the 6 hours do not need a line of their own
  function oneVol(a) { return a.indexOf("VOLUME_24H_LOW") < 0 ? a : a.filter(function (c) { return c !== "VOLUME_6H_LOW"; }); }
  function whyBox(r) {
    var all = oneVol(r.reasons || []), bad = all.filter(function (c) { return !UNREAD[c]; });
    var open = all.filter(function (c) { return UNREAD[c] && (c !== "SCAN_TIMEOUT" || all.every(function (x) { return UNREAD[x] && x === c; })); });
    if (!all.length) return "";
    var li = function (c) { var w = WHY[c], t = w ? T(w[0], w[1]) : reason(c); return "<li>" + esc(t.charAt(0).toUpperCase() + t.slice(1)) + "</li>"; };
    var h = !bad.length ? T("POR QUE NÃO DEU PARA CHECAR", "WHY IT COULD NOT BE CHECKED") : r.verdict === "REJECTED" ? T("POR QUE FOI REPROVADO", "WHY IT WAS REJECTED") : T("POR QUE FICOU FORA DO FILTRO", "WHY IT IS OUTSIDE THE FILTER");
    return '<div class="nxsc-why ' + (!bad.length ? "nc" : r.verdict === "REJECTED" ? "no" : "watch") + '"><b>' + h + "</b><ul>" + (bad.length ? bad : open).map(li).join("") + "</ul>" +
      (bad.length && open.length ? "<p>" + T("Ficou sem checar: ", "Left unchecked: ") + esc(open.map(reason).join(" · ")) + ".</p>" : "") + "</div>";
  }

  // CARTEIRA DO DEV of a token that did not pass (22/12/2026): the bubble map the server built in this analysis.
  function mapBtn(j, r) {
    if (r.map && r.dev && self.nxDvOpenScan) {
      return '<button type="button" class="nxsc-map" data-a="map"><b>' + T("MAPA DA CARTEIRA DO DEV", "MAP OF THE DEV'S WALLET") + (self.nxDvBadge ? nxDvBadge(null, 1) : "") + "</b><small>" + esc(short(r.dev.address)) + " · " +
        num(r.map.moves) + T(" movimentos", " moves") + (r.map.side ? " · " + num(r.map.side) + T(" carteiras laterais", " side wallets") : "") + "</small><i>›</i></button>";
    }
    var w = r.mapWhy && r.mapWhy !== "passed" ? noMap(r.mapWhy) : "";
    return w ? '<p class="nxsc-note">' + w.charAt(0).toUpperCase() + w.slice(1) + ".</p>" : "";
  }
  function openMap(j, btn) {
    var r = j && j.result;
    if (!r || !r.map || !r.dev) return;
    nxDvOpenScan({ t: j.address, s: j.symbol || short(j.address), dv: r.dev.address, at: r.map.at, no: r.verdict === "REJECTED", ok: !!r.passed, lp: (r.reasons || []).indexOf("DEV_REMOVED_LIQUIDITY") >= 0, why: (r.reasons || []).map(reason), seen: j.doneAt }, btn);
  }
  // An address without an analysis to show: it is older than 3 days, or nobody scanned that contract yet.
  function gone(g, back) {
    var END = { no: ["REPROVADO", "REJECTED", "no"], ok: ["PASSOU NO FILTRO", "PASSED THE FILTER", "ok"], watch: ["FORA DO FILTRO", "OUTSIDE THE FILTER", "watch"], nc: ["NÃO DEU PARA CHECAR", "COULD NOT BE CHECKED", "q"] };
    var v = END[g.v], out = '<div class="nxsc-body">' + back;
    if (g.address) {
      out += '<div class="nxsc-dh">' + kindTag(g.kind || "token") + "<b>" + label(Object.assign({ kind: "token" }, g)) + '</b><button type="button" class="nxsc-cp" data-a="copy" data-v="' + esc(g.address) + '">' + esc(short(g.address)) + " ⧉</button>" +
        '<span class="nxsc-sp"></span>' + (g.kind === "wallet" ? '<a href="https://debank.com/profile/' + esc(g.address) + '" target="_blank" rel="noopener noreferrer">DEBANK ↗</a></div>'
          : '<a href="https://dexscreener.com/search?q=' + esc(g.address) + '" target="_blank" rel="noopener noreferrer">DEXSCREENER ↗</a></div>');
    }
    if (g.at) {
      out += '<div class="nxsc-big ' + (v ? v[2] : "q") + '">' + (v ? T("ERA: ", "IT WAS: ") + T(v[0], v[1]) : T("RESULTADO ANTIGO", "OLD RESULT")) + "<small>" + T("escaneado ", "scanned ") + ago(1000 * g.at) + "</small></div>";
    }
    out += '<p class="nxsc-note">' + (g.at || g.over ? T("O resultado completo fica no ar por 3 dias, e o desta análise já saiu. Muita coisa pode ter mudado: escaneie de novo para ver como está agora.",
      "The full result stays up for 3 days, and this one is gone. A lot may have changed: scan it again to see how it is now.")
      : g.kind === "wallet" ? T("Essa carteira não está no mapa da NEXORA agora e não tem uma análise recente. Você pode escanear.", "This wallet is not on the NEXORA map right now and has no recent analysis. You can scan it.")
      : g.symbol ? T("Esse token não está na NEXORA agora e não tem uma análise recente. Você pode escanear.", "This token is not on NEXORA right now and has no recent analysis. You can scan it.")
      : T("Esse contrato ainda não foi escaneado na NEXORA. Você pode escanear agora.", "Nobody scanned this contract on NEXORA yet. You can scan it now.")) + "</p>";
    if (g.address) {
      out += '<button type="button" class="nxsc-map" data-a="again" data-v="' + esc(g.address) + '"><b>' + (g.at || g.over ? T("ESCANEAR DE NOVO", "SCAN IT AGAIN") : T("ESCANEAR", "SCAN IT")) + "</b><small>" +
        T("Robinhood Chain · cerca de 10 min", "Robinhood Chain · about 10 min") + '</small><i>›</i></button><p class="nxsc-note nxsc-say" aria-live="polite"></p>';
    }
    return out + "</div>";
  }
  function detail(id) {
    var j = pick(id);
    var back = '<button type="button" class="nxsc-back" data-a="back">‹ ' + T("VOLTAR À FILA", "BACK TO THE QUEUE") + "</button>";
    if (!j && NXSC.old[id]) return gone(NXSC.old[id], back);
    if (!j) return '<div class="nxsc-body">' + back + '<p class="nxsc-empty">' + T("Carregando…", "Loading…") + "</p></div>";
    var top = '<div class="nxsc-dh">' + kindTag(j.kind) + "<b>" + label(j) + '</b><button type="button" class="nxsc-cp" data-a="copy" data-v="' + esc(j.address) + '">' + esc(short(j.address)) + " ⧉</button>" +
      '<span class="nxsc-sp"></span>' + (j.kind === "token" ? '<a href="https://dexscreener.com/robinhood/' + esc(j.address) + '" target="_blank" rel="noopener noreferrer">DEXSCREENER ↗</a>'
        : '<a href="https://debank.com/profile/' + esc(j.address) + '" target="_blank" rel="noopener noreferrer">DEBANK ↗</a>') +
      '<a href="https://robinhoodchain.blockscout.com/address/' + esc(j.address) + '" target="_blank" rel="noopener noreferrer">BLOCKSCOUT ↗</a></div>';
    if (j.status !== "done") {
      var note = '<p class="nxsc-note">' + T("Cada fase aparece na hora em que é lida da blockchain e do mercado. Esta tela se atualiza sozinha.",
        "Each phase shows up as it is read from the chain and the market. This screen updates by itself.") + "</p>";
      if (j.status !== "running") {
        var w = NXSC.snap && (NXSC.snap.waiting || []).filter(function (x) { return x.id === id; })[0];
        var pos = (w && w.position) || j.position, starts = w ? w.startsInSec : j.startsInSec;
        return '<div class="nxsc-body">' + back + top + '<div class="nxsc-lvh"><span class="nxsc-live wait"><i></i>' + T("NA FILA", "QUEUED") + "</span>" + (pos ? "<span>#" + pos + "</span>" : "") +
          '<span class="nxsc-sp"></span><span>' + (starts != null && starts < 5 ? T("começando…", "starting…") : T("começa em ", "starts in ") + mins(starts)) + "</span></div>" + timeline(j, true) + note + "</div>";
      }
      var er = early(j), l = liveP(j), slots = (NXSC.snap && NXSC.snap.slots) || 5;
      return '<div class="nxsc-body">' + back + top + '<div class="nxsc-lvh"><span class="nxsc-live"><i></i>' + T("AO VIVO", "LIVE") + "</span>" +
        (slots > 1 && j.slot != null ? '<span class="nxsc-tvn">TV ' + (j.slot + 1) + "</span>" : "") + '<span class="nxsc-sp"></span><span>' + T("tempo ", "time ") +
        '<b data-nx="el">' + clock(j.startedAt ? Date.now() - j.startedAt : null) + "</b></span><span>" + T("falta ", "left ") + '<b data-nx="eta">' + mins(l.eta) + "</b></span>" +
        '<span class="nxsc-pct" data-nx="pct">' + Math.round(100 * l.p) + "%</span></div>" + bar(l.p, 1) +
        (er ? '<div class="nxsc-big ' + er[0] + '">' + esc(er[1]) + "<small>" + esc(er[2]) + "…</small></div>" + whyBox(j.early) : "") +
        (NXSC.two(j) ? '<div class="nxsc-big ok">' + T("PASSOU NO FILTRO · FASE 2", "PASSED THE FILTER · PHASE 2") + "<small>" + T("carteiras do site, mapa do dev e TOP 10…", "site wallets, dev map and TOP 10…") + "</small></div>" : "") +
        feed(j, true) + timeline(j, true) + note + "</div>";
    }
    var r = j.result || {};
    var v = verdict(j.kind, r);
    var out = '<div class="nxsc-body">' + back + top + '<div class="nxsc-big ' + v[0] + '">' + esc(v[1]) + "<small>" + ago(j.doneAt) + "</small></div>";
    if (r.unchecked) out += '<p class="nxsc-note">' + T("Nada contra o token foi achado: uma das fontes não respondeu. Sem essa checagem ele não passa no filtro. Você pode mandar de novo para a fila.", "Nothing was found against the token: one of the sources did not answer. Without that check it does not pass the filter. You can send it to the queue again.") + "</p>";
    if (j.kind === "token") out += whyBox(r) + (r.phase2 ? phase2Box(j, r) : mapBtn(j, r));
    if (j.live && j.live.ph) {
      out += '<details class="nxsc-how"><summary>' + T("COMO FOI A ANÁLISE", "HOW THE ANALYSIS WENT") + (j.startedAt && j.doneAt ? " · " + clock(j.doneAt - j.startedAt) : "") + "</summary>" + feed(j) + timeline(j) + "</details>";
    }
    if (j.kind === "token") {
      var c = r.checks || {}, m = r.market || {}, d = r.dev || {}, dp = r.deep;
      out += '<ul class="nxsc-ck">' +
        checks(T("Mercado", "Market"), c.market, T("liquidez, volume, compras e preço dentro do filtro", "liquidity, volume, buys and price inside the filter")) +
        checks(T("Contrato", "Contract"), c.contract, T("sem honeypot, taxa alta ou poder do dono", "no honeypot, high tax or owner powers")) +
        (r.checks && c.trades === null ? '<li class="skip"><b>– ' + T("Negociação", "Trading") + "</b><span>" + T("não precisou: o token já falhou antes", "not needed: the token already failed") + "</span></li>"
          : checks(T("Negociação", "Trading"), c.trades, T("vendedores de verdade e negociação nas últimas 24 horas", "real sellers and trades in the last 24 hours"))) +
        checks("Dev", c.dev, T("o dev nunca vendeu", "the dev never sold")) +
        (dp ? checks(T("Carteiras laterais do dev", "Dev side wallets"), c.deep, T((dp.linked || 0) + " carteiras ligadas ao dev, nenhuma vendeu", (dp.linked || 0) + " wallets linked to the dev, none sold"))
          : '<li class="skip"><b>– ' + T("Carteiras laterais do dev", "Dev side wallets") + "</b><span>" + (SKIP[c.deepSkipped] ? T(SKIP[c.deepSkipped][0], SKIP[c.deepSkipped][1]) : r.unchecked ? T("não checadas: faltou uma checagem antes", "not checked: an earlier check is missing") : T("não checadas: o token já falhou antes", "not checked: the token failed earlier")) + "</span></li>") +
        "</ul>";
      out += '<div class="nxsc-grid">' + stat("FDV", usd(m.fdv)) + stat(T("Liquidez", "Liquidity"), usd(m.liquidity)) + (m.realUsd != null ? stat(T("Dinheiro real no pool", "Real money in the pool"), usd(m.realUsd)) : "") + stat(T("Volume 24h", "24h volume"), m.volumeLevel === 0 ? T("SEM VOLUME", "NO VOLUME") : usd(m.volume24h)) +
        (m.buys24h != null ? stat(T("Compras / vendas 24h", "Buys / sells 24h"), num(m.buys24h) + " / " + num(m.sells24h)) : stat(T("Compras / vendas 1h", "Buys / sells 1h"), num(m.buys1h) + " / " + num(m.sells1h))) + stat(T("Queda desde o topo", "Below the high"), m.drawdownPct != null ? num(m.drawdownPct, 1) + "%" : "—") +
        stat(T("Vendedores reais 24h", "Real sellers 24h"), num(r.sellers24h)) + stat("Holders", num(r.contract && r.contract.holders)) +
        stat(T("Taxa compra / venda", "Buy / sell tax"), r.contract && r.contract.tax ? r.contract.tax.map(function (t) { return t == null ? "—" : num(100 * t, 1) + "%"; }).join(" / ") : "—") + "</div>";
      if (d.address) {
        out += '<p class="nxsc-dev">Dev: <a href="https://debank.com/profile/' + esc(d.address) + '" target="_blank" rel="noopener noreferrer">' + esc(short(d.address)) + " ↗</a> · " +
          (d.status === "SOLD" ? T("VENDEU", "SOLD") : d.status === "CLEAN" ? T("nunca vendeu", "never sold") : esc(d.status || "—")) +
          (d.burns ? " · " + T("queimou ", "burned ") + d.burns + "×" : "") + (dp && dp.holdPct != null ? " · " + T("grupo do dev segura ", "dev group holds ") + num(dp.holdPct, 2) + T("% da oferta", "% of supply") : "") + "</p>";
      }
    } else {
      var st = r.stats || {}, cov = r.coverage || {};
      out += '<div class="nxsc-grid">' + stat("NEXORA SCORE", r.score != null ? num(r.score, 1) : "—") + stat(T("Posições fechadas", "Closed positions"), num(st.closed)) +
        stat(T("Acerto", "Hit rate"), st.winRate != null ? num(100 * st.winRate) + "%" : "—") + stat(T("2× ou mais", "2× or more"), num(st.x2)) +
        stat(T("Resultado realizado", "Realized result"), usd(st.realizedPnlUsd)) + stat(T("Em carteira", "Holding"), usd(st.openValueUsd)) +
        stat(T("Operações 7 dias", "Trades 7 days"), num(st.trades7d)) + stat(T("Dias lidos", "Days read"), num(cov.days, 1) + " / " + (cov.fullDays || 30)) + "</div>";
      if ((r.reasons || []).length) out += '<ul class="nxsc-ck">' + checks(T("Filtros da carteira", "Wallet filters"), r.reasons, "") + "</ul>";
      if (r.onMap) out += '<p class="nxsc-note">' + T("Essa carteira já está no mapa da NEXORA (#" + r.onMap + ").", "This wallet is already on the NEXORA map (#" + r.onMap + ").") + "</p>";
      else if (r.candidate) out += '<p class="nxsc-note">' + T("Pode entrar no mapa numa próxima atualização: ainda precisa da checagem de independência.", "It may join the map in a future update: it still needs the independence check.") + "</p>";
      if (cov.complete === false) out += '<p class="nxsc-note">' + T("Li " + num(cov.days, 1) + " dos 30 dias no tempo da análise (carteira com muitas operações).", "I read " + num(cov.days, 1) + " of the 30 days within the analysis time (a very active wallet).") + "</p>";
      var ps = r.positions || [];
      if (ps.length) {
        out += '<div class="nxsc-tb"><table><thead><tr><th>Token</th><th>' + T("Compra", "Bought") + "</th><th>" + T("Venda", "Sold") + "</th><th>" + T("Resultado", "Result") + "</th><th>×</th></tr></thead><tbody>" +
          ps.map(function (p) {
            return "<tr><td>$" + esc(String(p.sym || "?").replace(/^\$/, "")) + "</td><td>" + usd(p.buyUsd) + "</td><td>" + usd(p.sellUsd) + "</td><td>" + (p.realizedUsd != null ? usd(p.realizedUsd) : "—") +
              "</td><td>" + (p.multiple != null ? num(p.multiple, 2) + "×" : p.closed ? "—" : T("aberta", "open")) + "</td></tr>";
          }).join("") + "</tbody></table></div>";
      }
    }
    return out + "</div>";
  }

  // ------------------------------------------------------------- wiring
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-scanq]");
    if (!b) return;
    e.preventDefault();
    e.stopPropagation();
    openQ(b.getAttribute("data-scanq") || null);
  }, true);
  document.addEventListener("keydown", function (e) {
    if (!NXSC.open || e.defaultPrevented || document.documentElement.classList.contains("nxdv-lock")) return;   // the dev map is open on top
    if (e.key === "Escape") {
      e.preventDefault();
      e.stopPropagation();
      if (NXSC.sel) NXSC.back(); else closeQ();
    } else if (e.key === "Tab") {
      var f = Array.prototype.filter.call(document.querySelectorAll("#nxsc button, #nxsc input, #nxsc a"), function (x) { return x.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  }, true);
  function fromHash() { if (location.hash === "#fila" || location.hash === "#queue") openQ(); }
  window.addEventListener("hashchange", fromHash);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { fromHash(); watch(); });
  else { fromHash(); watch(); }
})();
