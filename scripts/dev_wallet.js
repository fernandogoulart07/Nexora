// ---- CARTEIRA DO DEV (21/12/2026, pedido do dono): a bubble map, opened on top of the page, of what the wallet that
// launched the token did: who sent it money before the launch, the launch itself, its buys, where it sent ETH, WETH and
// USDG, and every move of the token (burns, contracts, other wallets, sales in red), with its side wallets.
// Data: scripts/radar/dev_map.py → assets/dv-<hash>/<token>.json (wallets_v3.write_devmaps), downloaded when the map
// opens. Facts read on-chain, nothing guessed: ETH = direct transfers from 3 h before to 1 h after the launch; token,
// WETH and USDG = every transfer since. The full history stays on DeBank and Blockscout (linked in the header).
// Signs are always from the dev's side: + came into his wallet, − went out.

const nxDv = {cache: {}, on: false, t: null, m: null, g: null, sel: null, opener: null, rs: 0};
// the chain of the open map: explorer, dollar token and names (Base maps: scripts/radar/base_map.py)
const nxDvBase = () => (nxDv.m && nxDv.m.chain || nxDv.t && nxDv.t.chain) === "base";
const nxDvExp = () => nxDvBase() ? "https://basescan.org" : "https://robinhoodchain.blockscout.com";
const nxDvExpN = () => nxDvBase() ? "Basescan" : "Blockscout";
const nxDvUsd = () => nxDvBase() ? "USDC" : "USDG";
const NXDV_IN = new Set(["eth_in", "usdg_in", "weth_in", "swap_in", "tok_in", "tok_mint", "tok_buy", "launch_tok"]);
const NXDV_TOK = new Set(["burn", "sell", "side_sell", "tok_contract", "tok_wallet", "tok_side", "tok_in", "tok_mint"]);

function nxDvOk(t) { return !!(t && t.dv && (nxV3.devmap || t.dvl)); }
// PREMIUM (21/12/2026, owner): the first NXPRC.free tokens of the live radar list are free; the others, and the real cases,
// need NXPRC.min $NEXORA in the connected wallet (scripts/premium.js). Without the premium module everything is open.
function nxDvFree(t) {          // counted among the listed tokens that have a map 
  if (!self.NXPRC) return true;
  const i = nxV3RadarList(100).filter(nxDvOk).indexOf(t);
  return i >= 0 && i < NXPRC.free;
}
function nxDvBadge(t, cas) {
  if (!self.NXPRC) return "";
  const U = NXPRC.U[nxV3T("en", "pt")] || NXPRC.U.en;
  return !cas && nxDvFree(t) ? `<span class="nxpr-tag free">${U.free}</span>`
    : `<span class="nxpr-tag lock">${self.nxPrLock ? nxPrLock() : ""}${U.lock}</span>`;
}
function nxDvShort(a) { return a ? a.slice(0, 6) + "…" + a.slice(-4) : "—"; }
function nxDvDebank(a) { return "https://debank.com/profile/" + a; }
function nxDvGlyph() {
  return `<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M12 12 4.5 6M12 12l7.5-5M12 12v8" stroke="currentColor" stroke-width="1.2" opacity=".55"/>
    <circle cx="12" cy="12" r="4.2" fill="currentColor"/><circle cx="4.5" cy="6" r="2.4" fill="none" stroke="currentColor" stroke-width="1.3"/>
    <circle cx="19.5" cy="7" r="2" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="12" cy="20.5" r="1.9" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>`;
}

// Entry points: a big button in the token panel, a short one in the FILTER list and one on each radar card.
function nxDvCard(t) {
  if (!nxDvOk(t)) return "";
  return `<div class="nxdv-entry">
    <button class="nxdv-cta" data-dv="${t.id}" type="button" aria-haspopup="dialog">
      <span class="nxdv-cta-ico">${nxDvGlyph()}</span>
      <span class="nxdv-cta-tx"><b>${nxV3T("DEV WALLET", "CARTEIRA DO DEV")}${nxDvBadge(t)}</b><small>${nxDvShort(t.dv)} · ${nxV3T("map of his moves", "mapa das movimentações")}</small></span>
      <span class="nxdv-cta-go" aria-hidden="true">›</span>
    </button>
    <a class="nxdv-db" href="${nxDvDebank(t.dv)}" target="_blank" rel="noopener noreferrer" title="${nxV3T("Dev wallet on DeBank", "Carteira do dev no DeBank")}">${nxV3T("DEV WALLET ON DEBANK ↗", "CARTEIRA DO DEV NO DEBANK ↗")}</a>
  </div>`;
}
function nxDvMini(t) {
  return nxDvOk(t) ? ` <button class="nxdv-mini" data-dv="${t.id}" type="button" aria-haspopup="dialog">${nxV3T("SEE THE DEV MAP ›", "VER O MAPA DO DEV ›")}${nxDvBadge(t)}</button>` : "";
}
function nxDvRadarBtn(t) {
  return nxDvOk(t) ? `<button class="nx-v3-open nxdv-rbtn" data-dv="${t.id}" type="button" aria-haspopup="dialog">${nxDvGlyph()}${nxV3T("DEV WALLET ›", "CARTEIRA DO DEV ›")}${nxDvBadge(t)}</button>` : "";
}

// ---- numbers, always from the dev's side
function nxDvEth(v) { return Number.isFinite(v) ? nxV3Num(v, v >= 1 ? 3 : v >= .01 ? 4 : 5) + " ETH" : "—"; }
function nxDvPct(v) {
  if (!Number.isFinite(v)) return "—";
  return v > 0 && v < .01 ? nxV3T("<0.01%", "<0,01%") : nxV3Num(v, v >= 10 ? 1 : 2) + "%";
}
function nxDvAmt(e) {
  if (e.asset === "WETH") return nxV3Num(e.amt, e.amt >= 1 ? 3 : 4) + " WETH";
  if (e.asset === "USDG" || e.asset === "USDC") return nxV3Usd(e.amt) + " " + nxV3T("in ", "em ") + e.asset;
  return "";
}
function nxDvRel(ts, launch) {
  if (!Number.isFinite(ts) || !Number.isFinite(launch)) return "—";
  const d = ts - launch, a = Math.abs(d);
  if (a < 60) return nxV3T("at launch", "no lançamento");
  const days = Math.floor(a / 86400), h = Math.floor(a % 86400 / 3600), m = Math.floor(a % 3600 / 60);
  const span = days ? `${days}${nxV3T("d", "d")} ${h}h` : h ? `${h}h ${String(m).padStart(2, "0")}m` : `${m} min`;
  return d < 0 ? nxV3T(`${span} before`, `${span} antes`) : nxV3T(`${span} after`, `${span} depois`);
}
function nxDvDate(ts) {
  if (!Number.isFinite(ts)) return "—";
  return new Date(ts * 1000).toLocaleString(nxV3T("en-US", "pt-BR"), {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit", timeZone: "UTC"}) + " UTC";
}

// ---- the model: one bubble per address the dev dealt with, in four zones around him
function nxDvModel(m) {
  const map = new Map(), dev = m.dev;
  const get = a => map.get(a) || (map.set(a, {a, ev: [], info: (m.nodes || {})[a] || {k: "wallet"}}), map.get(a));
  (m.events || []).forEach(e => get(e.a).ev.push(e));
  (m.side || []).forEach(s => { get(s.a).side = s; });
  for (const n of map.values()) {
    const ks = n.ks = new Set(n.ev.map(e => e.k));
    const s = n.s = {ethIn: 0, ethOut: 0, tokIn: 0, tokOut: 0, burn: 0, buyN: 0, buyEth: 0, buyPct: 0, sellN: 0, sellPct: 0, usdIn: 0, usdOut: 0, wIn: 0, wOut: 0};
    for (const e of n.ev) {
      switch (e.k) {
        case "eth_in": s.ethIn += e.eth || 0; break;
        case "eth_out": case "fund": case "wrap": case "buy_other": s.ethOut += e.eth || 0; break;
        case "launch": s.launch = e; break;
        case "buy": case "tok_buy": s.buyN++; s.buyEth += e.eth || 0; s.buyPct += e.pct || 0; break;
        case "burn": s.burn += e.pct || 0; break;
        case "sell": case "side_sell": s.sellN++; s.sellPct += e.pct || 0; break;
        case "tok_contract": case "tok_wallet": case "tok_side": s.tokOut += e.pct || 0; break;
        case "tok_in": case "tok_mint": case "launch_tok": s.tokIn += e.pct || 0; break;
        case "usdg_in": s.usdIn += e.amt || 0; break;
        case "usdg_out": s.usdOut += e.amt || 0; break;
        case "weth_in": s.wIn += e.amt || 0; break;
        case "weth_out": s.wOut += e.amt || 0; break;
        case "swap_in": e.asset === "WETH" ? s.wIn += e.amt || 0 : s.usdIn += e.amt || 0; break;
        case "swap_out": e.asset === "WETH" ? s.wOut += e.amt || 0 : s.usdOut += e.amt || 0; break;
      }
    }
    n.sold = s.sellN > 0;
    n.grp = n.sold || [...ks].some(k => NXDV_TOK.has(k)) || n.info.k === "burn" ? "tok"
      : ks.has("launch") || ks.has("launch_tok") || ks.has("buy") || ks.has("tok_buy") ? "top"
      : ["eth_in", "usdg_in", "weth_in", "swap_in"].some(k => ks.has(k)) ? "in" : "out";
    // a side wallet reached through another wallet (the dev's funder → its other wallets) hangs next to that wallet
    if (n.side && !n.ev.length) {
      if (n.side.from && n.side.from !== dev && map.has(n.side.from)) n.parent = n.side.from;
      else n.grp = n.side.via === "funder" ? "in" : "out";
    }
    const value = s.ethIn + s.ethOut + (s.launch ? s.launch.eth || 0 : 0) + s.buyEth + s.wIn + s.wOut + (s.usdIn + s.usdOut) / 3000
      + (s.burn + s.tokIn + s.tokOut + s.sellPct + s.buyPct + (n.side && n.side.pct || 0)) / 100 + (n.side && n.side.eth || 0);
    n.v = value;
    n.t0 = Math.min(...n.ev.map(e => e.ts || Infinity), n.side && n.side.ts || Infinity);
  }
  return {nodes: [...map.values()], launch: m.launch && m.launch.ts};
}

function nxDvRole(n) {
  const k = n.info.k, l = n.info.l, ks = n.ks;
  if (k === "burn" || /^0x0{40}$|dead/i.test(n.a)) return nxV3T("BURN", "QUEIMA");
  if (n.info.lc && !n.sold) return nxV3T(`LAUNCHED ${n.info.lc} ${n.info.lc === 1 ? "TOKEN" : "TOKENS"}`, `JÁ LANÇOU ${n.info.lc} ${n.info.lc === 1 ? "TOKEN" : "TOKENS"}`);
  if (n.side) {
    const v = {funder: ["DEV'S FUNDER", "FINANCIADOR DO DEV"], eth: ["FUNDED BY THE DEV", "ABASTECIDA PELO DEV"],
      sibling: ["SAME FUNDER AS THE DEV", "MESMO FINANCIADOR"], token: ["GOT TOKEN FROM THE DEV", "RECEBEU TOKEN DO DEV"],
      weth: ["GOT WETH FROM THE GROUP", "RECEBEU WETH DO GRUPO"], usdg: [`GOT ${nxDvUsd()} FROM THE GROUP`, `RECEBEU ${nxDvUsd()} DO GRUPO`]}[n.side.via];
    return v ? nxV3T(...v) : nxV3T("SIDE WALLET", "CARTEIRA LATERAL");
  }
  if (ks.has("launch") && l === "CREATE2") return nxV3T("OWN LAUNCH · NO LAUNCHPAD", "LANÇAMENTO PRÓPRIO");
  if (ks.has("launch")) return (l && l !== "launchpad" ? l.toUpperCase() : "LAUNCHPAD") + nxV3T(" · LAUNCH", " · LANÇAMENTO");
  if (l === "Uniswap v4") return ks.has("tok_buy") ? nxV3T("UNISWAP V4 · BUYS", "UNISWAP V4 · COMPRAS") : "UNISWAP V4";
  if (l === "WETH") return "WETH";
  if (k === "service") return nxV3T("BRIDGE / SERVICE", "PONTE / SERVIÇO");
  if (k === "contract") return ks.has("buy") ? nxV3T("BUY BOT / ROUTER", "ROBÔ DE COMPRA") : ks.has("tok_contract") ? nxV3T("CONTRACT · GOT TOKEN", "CONTRATO · RECEBEU TOKEN")
    : nxV3T("CONTRACT", "CONTRATO");
  return nxV3T("WALLET", "CARTEIRA");
}
function nxDvCls(n) {
  if (n.sold) return "sell";
  if (n.info.lc) return "serial";
  if (n.info.k === "burn" || n.ks.has("burn")) return "burn";
  if (n.side) return "side";
  if (n.ks.has("launch")) return "launch";
  if (n.ks.has("buy") || n.ks.has("tok_buy")) return "buy";
  return n.info.k === "service" ? "service" : n.info.k === "contract" ? "contract" : "wallet";
}
// what the bubble did, in one short line (two facts at most), from the dev's side
function nxDvLine(n, full) {
  const s = n.s, out = [];
  if (s.sellN) out.push(nxV3T("SOLD ", "VENDEU ") + nxDvPct(s.sellPct));
  if (s.launch) out.push("−" + nxDvEth(s.launch.eth) + (s.launch.pct ? " → " + nxDvPct(s.launch.pct) : ""));
  if (s.buyN) out.push(`${s.buyN}× ${nxV3T(s.buyN === 1 ? "buy" : "buys", s.buyN === 1 ? "compra" : "compras")}` + (s.buyEth ? " · " + nxDvEth(s.buyEth) : ""));
  if (s.burn) out.push(nxDvPct(s.burn) + nxV3T(" burned", " queimado"));
  if (s.tokOut) out.push("−" + nxDvPct(s.tokOut) + nxV3T(" token", " do token"));
  if (s.tokIn) out.push("+" + nxDvPct(s.tokIn) + nxV3T(" token", " do token"));
  if (s.ethIn) out.push("+" + nxDvEth(s.ethIn));
  if (s.ethOut) out.push("−" + nxDvEth(s.ethOut));
  if (s.usdIn) out.push("+" + nxV3Usd(s.usdIn) + " " + nxDvUsd());
  if (s.usdOut) out.push("−" + nxV3Usd(s.usdOut) + " " + nxDvUsd());
  if (s.wIn) out.push("+" + nxV3Num(s.wIn, 4) + " WETH");
  if (s.wOut) out.push("−" + nxV3Num(s.wOut, 4) + " WETH");
  if (!out.length && n.side) out.push(n.side.eth ? "+" + nxDvEth(n.side.eth) : nxV3T("linked", "ligada"));
  return (full ? out : out.slice(0, 2)).join(" · ");
}

function nxDvEvText(e, n) {
  const pct = nxDvPct(e.pct), eth = nxDvEth(e.eth);
  switch (e.k) {
    case "eth_in": return nxV3T(`Received ${eth}`, `Recebeu ${eth}`);
    case "eth_out": return nxV3T(`Sent ${eth} to a contract (nothing came back in that transaction)`, `Mandou ${eth} para um contrato (nada voltou nessa transação)`);
    case "fund": return nxV3T(`Funded a side wallet with ${eth}`, `Abasteceu uma carteira lateral com ${eth}`);
    case "wrap": return nxV3T(`Wrapped ${eth} into WETH`, `Trocou ${eth} por WETH`);
    case "buy_other": return nxV3T(`Bought another token (${e.sym || "?"}) with ${eth}`, `Comprou outro token (${e.sym || "?"}) com ${eth}`);
    case "launch": return e.pct ? nxV3T(`Launched the token: paid ${eth} and got ${pct} of the supply`, `Lançou o token: pagou ${eth} e ficou com ${pct} da oferta`)
      : nxV3T(`Launched the token${e.eth ? " paying " + eth : ""} without buying any`, `Lançou o token${e.eth ? " pagando " + eth : ""} sem comprar nada`);
    case "launch_tok": return nxV3T(`Got ${pct} of the supply at the launch`, `Recebeu ${pct} da oferta no lançamento`);
    case "buy": return nxV3T(`Bought ${pct} of the supply with ${eth}`, `Comprou ${pct} da oferta com ${eth}`);
    case "tok_buy": return nxV3T(`Bought ${pct} of the supply${e.eth ? " with " + eth : ""}`, `Comprou ${pct} da oferta${e.eth ? " com " + eth : ""}`);
    case "tok_in": return nxV3T(`Received ${pct} of the supply`, `Recebeu ${pct} da oferta`);
    case "tok_mint": return nxV3T(`Got ${pct} of the supply minted to him`, `Recebeu ${pct} da oferta na criação`);
    case "tok_contract": return nxV3T(`Sent ${pct} of the supply to a contract, no swap (staking, lock or liquidity: not a sale)`, `Mandou ${pct} da oferta para um contrato, sem troca (staking, trava ou liquidez: não é venda)`);
    case "tok_wallet": return nxV3T(`Sent ${pct} of the supply to another wallet`, `Mandou ${pct} da oferta para outra carteira`);
    case "tok_side": return nxV3T(`Passed ${pct} of the supply to a side wallet`, `Passou ${pct} da oferta para uma carteira lateral`);
    case "burn": return nxV3T(`Burned ${pct} of the supply`, `Queimou ${pct} da oferta`);
    case "sell": return nxV3T(`SOLD ${pct} of the supply`, `VENDEU ${pct} da oferta`);
    case "side_sell": return nxV3T(`A wallet of the dev's group SOLD ${pct} of the supply`, `Uma carteira do grupo do dev VENDEU ${pct} da oferta`);
    case "usdg_in": case "weth_in": return nxV3T(`Received ${nxDvAmt(e)}`, `Recebeu ${nxDvAmt(e)}`);
    case "usdg_out": case "weth_out": return nxV3T(`Sent ${nxDvAmt(e)}`, `Mandou ${nxDvAmt(e)}`);
    case "swap_out": return nxV3T(`Paid ${nxDvAmt(e)} in a swap`, `Pagou ${nxDvAmt(e)} numa troca`);
    case "swap_in": return nxV3T(`Got ${nxDvAmt(e)} from a swap`, `Recebeu ${nxDvAmt(e)} numa troca`);
  }
  return e.k;
}
function nxDvEvCls(e) {
  return e.k === "sell" || e.k === "side_sell" ? "sell" : e.k === "burn" ? "burn" : ["buy", "tok_buy", "launch", "launch_tok"].includes(e.k) ? "buy"
    : NXDV_TOK.has(e.k) ? "tok" : /usdg|weth|swap/.test(e.k) ? "stab" : "eth";
}
function nxDvAbout(n, m) {
  const k = n.info.k, cls = nxDvCls(n);
  if (cls === "burn") return nxV3T("Burn address: the tokens sent here are destroyed for good.", "Endereço de queima: o token mandado para cá é destruído para sempre.");
  const lt = n.info.lt && n.info.lt.length ? ` (${n.info.lt.map(x => _(x)).join(", ")})` : "";
  const serial = n.info.lc ? " " + nxV3T(`This wallet created ${n.info.lc} other ${n.info.lc === 1 ? "token" : "tokens"} on Pons${lt}. Money from a wallet that keeps launching tokens is a warning sign.`,
    `Esta carteira criou ${n.info.lc} ${n.info.lc === 1 ? "outro token" : "outros tokens"} na Pons${lt}. Dinheiro de uma carteira que vive lançando token é sinal de alerta.`) : "";
  if (n.side) {
    const held = n.sold ? nxV3T(` It SOLD ${nxDvPct(n.s.sellPct)} of the supply: for the NEXORA filter, a sale by the dev's group is a sale by the dev.`,
      ` Ela VENDEU ${nxDvPct(n.s.sellPct)} da oferta: para o filtro da NEXORA, venda do grupo do dev é venda do dev.`)
      : Number.isFinite(n.side.pct) ? nxV3T(` It holds ${nxDvPct(n.side.pct)} of the supply now and never sold.`, ` Segura ${nxDvPct(n.side.pct)} da oferta agora e nunca vendeu.`) : "";
    const why = {funder: ["It sent ETH to the dev around the launch, so it counts as the dev's group: a sale here would take the token off the radar.",
      "Mandou ETH para o dev em volta do lançamento, por isso conta como grupo do dev: uma venda aqui tiraria o token do radar."],
      eth: ["The dev sent it ETH around the launch, so it counts as the dev's group.", "O dev mandou ETH para ela em volta do lançamento, por isso conta como grupo do dev."],
      sibling: ["The dev's funder also funded this wallet around the launch.", "O financiador do dev também abasteceu esta carteira em volta do lançamento."],
      token: ["The dev passed token to it, so it counts as the dev's group.", "O dev passou token para ela, por isso conta como grupo do dev."]}[n.side.via]
      || [`Linked to the dev by WETH or ${nxDvUsd()} transfers.`, `Ligada ao dev por envios de WETH ou ${nxDvUsd()}.`];
    return nxV3T(...why) + held + serial;
  }
  if (n.ks.has("launch") && n.info.l === "CREATE2") return nxV3T("The public deployer contract: the dev created the token himself, with no launchpad.", "Contrato público de criação: o dev criou o token por conta própria, sem launchpad.");
  if (n.ks.has("launch")) return nxV3T("The launchpad contract: the transaction that created the token.", "Contrato do launchpad: a transação que criou o token.");
  if (n.info.l === "Uniswap v4") return nxV3T("Swaps on Uniswap v4: the token came into the dev wallet in a trade (a buy).", "Trocas na Uniswap v4: o token entrou na carteira do dev numa troca (compra).");
  if (n.info.l === "WETH") return nxV3T("WETH is ETH in token form: the dev wrapped his own ETH.", "WETH é ETH em formato de token: o dev trocou o próprio ETH.");
  if (n.info.lc) return nxV3T(`It sent money to the dev around the launch.`, `Mandou dinheiro para o dev em volta do lançamento.`) + serial;
  if (k === "service") return nxV3T(`A service wallet (${nxV3Num(n.info.n || 0)} transactions): a bridge, exchange or solver. It is not the dev's; it only shows where his money came from.`,
    `Carteira de serviço (${nxV3Num(n.info.n || 0)} transações): ponte, corretora ou solver. Não é do dev; só mostra de onde veio o dinheiro dele.`);
  if (k === "contract" && n.ks.has("buy")) return nxV3T("The dev sent ETH to this contract and got the token back in the same transaction: a buy through a bot or router.",
    "O dev mandou ETH para este contrato e recebeu o token na mesma transação: compra por robô ou roteador.");
  if (k === "contract" && (n.ks.has("tok_contract") || n.ks.has("tok_in"))) return nxV3T("A contract that got token from the dev without a swap: staking, lock or liquidity. That is not a sale (owner rule).",
    "Contrato que recebeu token do dev sem troca: staking, trava ou liquidez. Isso não é venda (regra do dono).");
  if (k === "contract") return nxV3T("A contract. Nothing came back to the dev in these transactions (bridge, fee or another service).",
    "Contrato. Nada voltou para o dev nessas transações (ponte, taxa ou outro serviço).");
  return nxV3T(`An ordinary wallet${n.info.n != null ? ` (${nxV3Num(n.info.n)} transactions)` : ""}.`, `Carteira comum${n.info.n != null ? ` (${nxV3Num(n.info.n)} transações)` : ""}.`);
}

// ---- the story of the dev, in plain words (the card shown when nothing is selected)
function nxDvStory(m, g) {
  const L = m.launch.ts, ev = m.events || [], li = [];
  const preAll = ev.filter(e => ["eth_in", "usdg_in", "weth_in", "swap_in"].includes(e.k) && e.ts < L);
  // the 3 biggest (a wallet that launched tokens always shown first); the rest in one line
  const pre = preAll.slice().sort((a, b) => !!((m.nodes || {})[b.a] || {}).lc - !!((m.nodes || {})[a.a] || {}).lc || (b.eth || 0) - (a.eth || 0)).slice(0, 3);
  const node = a => g.nodes.find(n => n.a === a);
  if (pre.length) {
    pre.forEach(e => {
      const n = node(e.a), what = e.eth ? nxDvEth(e.eth) : nxDvAmt(e), lc = n && n.info.lc;
      if (lc) {
        const lt = n.info.lt && n.info.lt.length ? ` (${n.info.lt.map(x => _(x)).join(", ")})` : "";
        li.push(["sell", nxV3T(`Before the launch he received <b>${what}</b> from <code>${nxDvShort(e.a)}</code> (${nxDvRel(e.ts, L)}), <b>a wallet that launched ${lc} other ${lc === 1 ? "token" : "tokens"}</b> on Pons${lt}.`,
          `Antes de lançar, recebeu <b>${what}</b> de <code>${nxDvShort(e.a)}</code> (${nxDvRel(e.ts, L)}), <b>uma carteira que já lançou ${lc} ${lc === 1 ? "outro token" : "outros tokens"}</b> na Pons${lt}.`)]);
        return;
      }
      li.push(["in", nxV3T(`Before the launch he received <b>${what}</b> from ${n ? nxDvRole(n).toLowerCase() : "?"} <code>${nxDvShort(e.a)}</code> (${nxDvRel(e.ts, L)}).`,
        `Antes de lançar, recebeu <b>${what}</b> de ${n ? nxDvRole(n).toLowerCase() : "?"} <code>${nxDvShort(e.a)}</code> (${nxDvRel(e.ts, L)}).`)]);
    });
    if (preAll.length > 3) li.push(["in", nxV3T(`…and ${preAll.length - 3} more transfers before the launch (timeline).`, `…e mais ${preAll.length - 3} transferências antes do lançamento (linha do tempo).`)]);
  } else {
    li.push(["in", nxV3T(`He received no ETH, WETH or ${nxDvUsd()} in the ${m.win.pre} h before the launch: the money was already in the wallet (older history on DeBank).`,
      `Não recebeu ETH, WETH nem ${nxDvUsd()} nas ${m.win.pre} h antes do lançamento: o dinheiro já estava na carteira (histórico mais antigo no DeBank).`)]);
  }
  const launch = ev.find(e => e.k === "launch"), lp = launch && node(launch.a);
  const name = lp && lp.info.l && lp.info.l !== "launchpad" ? lp.info.l : "";
  const where = name === "CREATE2" ? nxV3T("the token himself, with no launchpad,", "o token por conta própria, sem launchpad,") : name ? nxV3T(`on ${name}`, `na ${name}`) : nxV3T("on a launchpad", "num launchpad");
  if (launch) li.push(["buy", launch.pct ? nxV3T(`<b>Launched</b> ${where} on ${nxDvDate(L)}: paid ${nxDvEth(launch.eth)} and kept <b>${nxDvPct(launch.pct)}</b> of the supply.`,
    `<b>Lançou</b> ${where} em ${nxDvDate(L)}: pagou ${nxDvEth(launch.eth)} e ficou com <b>${nxDvPct(launch.pct)}</b> da oferta.`)
    : nxV3T(`<b>Launched</b> ${where} on ${nxDvDate(L)} without buying: he kept no token.`, `<b>Lançou</b> ${where} em ${nxDvDate(L)} sem comprar: não ficou com token.`)]);
  const buys = ev.filter(e => e.k === "buy" || e.k === "tok_buy"), burned = ev.filter(e => e.k === "burn"), sum = (l, f) => l.reduce((a, e) => a + (e[f] || 0), 0);
  if (buys.length) li.push(["buy", nxV3T(`Bought <b>${buys.length} more ${buys.length === 1 ? "time" : "times"}</b> (${nxDvPct(sum(buys, "pct"))} of the supply${sum(buys, "eth") ? ", " + nxDvEth(sum(buys, "eth")) : ""}).`,
    `Comprou mais <b>${buys.length} ${buys.length === 1 ? "vez" : "vezes"}</b> (${nxDvPct(sum(buys, "pct"))} da oferta${sum(buys, "eth") ? ", " + nxDvEth(sum(buys, "eth")) : ""}).`)]);
  if (burned.length) li.push(["burn", nxV3T(`<b>Burned</b> ${nxDvPct(sum(burned, "pct"))} of the supply (${burned.length}×).`, `<b>Queimou</b> ${nxDvPct(sum(burned, "pct"))} da oferta (${burned.length}×).`)]);
  const toC = ev.filter(e => e.k === "tok_contract"), toW = ev.filter(e => e.k === "tok_wallet" || e.k === "tok_side");
  if (toC.length) li.push(["tok", nxV3T(`Sent ${nxDvPct(sum(toC, "pct"))} of the supply to contracts without a swap (${toC.length}×): staking, lock or liquidity, not a sale.`,
    `Mandou ${nxDvPct(sum(toC, "pct"))} da oferta para contratos, sem troca (${toC.length}×): staking, trava ou liquidez, não é venda.`)]);
  if (toW.length) li.push(["tok", nxV3T(`Sent ${nxDvPct(sum(toW, "pct"))} of the supply to other wallets (${toW.length}×).`, `Mandou ${nxDvPct(sum(toW, "pct"))} da oferta para outras carteiras (${toW.length}×).`)]);
  const ethOut = ev.filter(e => ["eth_out", "fund", "buy_other"].includes(e.k) && e.ts >= L);
  if (ethOut.length) li.push(["eth", nxV3T(`After the launch he sent ${nxDvEth(sum(ethOut, "eth"))} to ${new Set(ethOut.map(e => e.a)).size} other address(es) (${ethOut.length}×).`,
    `Depois do lançamento mandou ${nxDvEth(sum(ethOut, "eth"))} para ${new Set(ethOut.map(e => e.a)).size} ${new Set(ethOut.map(e => e.a)).size === 1 ? "endereço" : "endereços"} (${ethOut.length}×).`)]);
  const side = m.side || [], ss = ev.filter(e => e.k === "side_sell"), sellers = new Set(ss.map(e => e.a)).size;
  const list = side.length > 4 ? side.slice(0, 3).map(s => nxDvShort(s.a)).join(", ") + nxV3T(` and ${side.length - 3} more`, ` e mais ${side.length - 3}`) : side.map(s => nxDvShort(s.a)).join(", ");
  li.push(ss.length ? ["sell", nxV3T(`Side wallets: <b>${side.length}</b> (${list}); <b>${sellers} SOLD</b> (${ss.length}×, ${nxDvPct(sum(ss, "pct"))} of the supply).`,
    `Carteiras laterais: <b>${side.length}</b> (${list}); <b>${sellers} ${sellers === 1 ? "VENDEU" : "VENDERAM"}</b> (${ss.length}×, ${nxDvPct(sum(ss, "pct"))} da oferta).`)]
    : ["side", side.length ? nxV3T(`Side wallets: <b>${side.length}</b> (${list}); none sold.`, `Carteiras laterais: <b>${side.length}</b> (${list}); nenhuma vendeu.`)
    : nxV3T("No side wallet: he funded no other wallet around the launch and passed the token to none.", "Nenhuma carteira lateral: não abasteceu outra carteira em volta do lançamento nem passou o token para ninguém.")]);
  const dl = m.devLaunches || {};
  if (dl.n) li.push(["tok", nxV3T(`The dev wallet also launched <b>${dl.n} other ${dl.n === 1 ? "token" : "tokens"}</b> on Pons (${(dl.sym || []).map(x => _(x)).join(", ")}).`,
    `A carteira do dev também lançou <b>${dl.n} ${dl.n === 1 ? "outro token" : "outros tokens"}</b> na Pons (${(dl.sym || []).map(x => _(x)).join(", ")}).`)]);
  const sold = ev.filter(e => e.k === "sell");
  li.push(sold.length ? ["sell", nxV3T(`<b>SOLD ${sold.length}×</b> (${nxDvPct(sum(sold, "pct"))} of the supply).`, `<b>VENDEU ${sold.length}×</b> (${nxDvPct(sum(sold, "pct"))} da oferta).`)]
    : ss.length ? ["sell", nxV3T("<b>The dev's group sold</b>: the token is out of the NEXORA radar for good.", "<b>O grupo do dev vendeu</b>: o token está fora do radar da NEXORA para sempre.")]
    : ["ok", nxV3T("<b>Never sold the token</b>, not even through a side wallet.", "<b>Nunca vendeu o token</b>, nem por carteira lateral.")]);
  const now = m.now || {};
  li.push(["now", nxV3T(`Now: holds <b>${nxDvPct(now.pct || 0)}</b> of the supply, ${nxDvEth(now.eth)} in the wallet, ${nxV3Num(now.nonce)} transactions sent.`,
    `Agora: segura <b>${nxDvPct(now.pct || 0)}</b> da oferta, ${nxDvEth(now.eth)} na carteira, ${nxV3Num(now.nonce)} transações enviadas.`)]);
  return `<h4>${nxV3T("WHAT THE DEV DID", "O QUE O DEV FEZ")}</h4><ul class="nxdv-story">${li.map(([c, h], i) => `<li class="k-${c}" style="--i:${i}">${h}</li>`).join("")}</ul>
    <p class="nxdv-hint">${nxV3T("Tap a bubble or a line of the timeline to see the details.", "Toque numa bolha ou numa linha da linha do tempo para ver os detalhes.")}</p>`;
}

function nxDvDetail(n, m) {
  const L = m.launch.ts, wallet = n.info.k !== "contract" && n.info.k !== "burn";
  const evs = n.ev.slice().sort((a, b) => a.b - b.b).map(e => `<li class="k-${nxDvEvCls(e)}"><span class="t">${nxDvRel(e.ts, L)}</span>
    <span class="d">${nxDvEvText(e, n)}</span>${e.tx ? `<a href="${nxDvExp()}/tx/${_(e.tx)}" target="_blank" rel="noopener noreferrer" aria-label="${nxV3T("transaction", "transação")}">TX ↗</a>` : ""}</li>`).join("");
  const side = n.side && n.side.tx ? `<li class="k-side"><span class="t">${nxDvRel(n.side.ts, L)}</span><span class="d">${nxV3T("Linked to the dev's group", "Ligada ao grupo do dev")}${n.side.eth ? " · " + nxDvEth(n.side.eth) : ""}</span>
    <a href="${nxDvExp()}/tx/${_(n.side.tx)}" target="_blank" rel="noopener noreferrer">TX ↗</a></li>` : "";
  return `<button class="nxdv-back" data-dvback type="button">‹ ${nxV3T("BACK TO THE SUMMARY", "VOLTAR AO RESUMO")}</button>
    <h4 class="c-${nxDvCls(n)}">${_(nxDvRole(n))}</h4>
    <div class="nxdv-addr"><code>${_(n.a)}</code><button class="nxdv-copy sm" data-dvcopy="${_(n.a)}" type="button" aria-label="${nxV3T("Copy address", "Copiar endereço")}">⧉</button></div>
    <p class="nxdv-about">${nxDvAbout(n, m)}</p>
    ${nxDvLine(n, 1) ? `<p class="nxdv-sum">${nxDvLine(n, 1)}</p>` : ""}
    <ul class="nxdv-evs">${evs}${side}</ul>
    <div class="nxdv-nlinks"><a href="${nxDvExp()}/address/${_(n.a)}" target="_blank" rel="noopener noreferrer">${nxDvExpN().toUpperCase()} ↗</a>
      ${wallet ? `<a href="${nxDvDebank(n.a)}" target="_blank" rel="noopener noreferrer">DEBANK ↗</a>` : ""}</div>`;
}

// one glass gradient (light top left, colour, dark rim) and one halo per kind: a shared gradient cannot take CSS variables
const NXDV_COL = {dev: ["#fff8ec", "#e9b871", "#3b2508"], launch: ["#f4efff", "#9a7bff", "#1b104a"], buy: ["#eafff4", "#3fd08f", "#053320"],
  service: ["#fbf0ff", "#c48bff", "#2a1048"], contract: ["#eef2ff", "#5f6d9e", "#10152e"], wallet: ["#ffffff", "#9aa3bd", "#1a1f33"],
  side: ["#eef2ff", "#4f6dff", "#0f1868"], burn: ["#fff3e0", "#ff8a3d", "#4a1a00"], sell: ["#fff0f0", "#ff4d5e", "#4a0010"],
  serial: ["#fff4e8", "#ff6a2b", "#4a0f00"]};
function nxDvGrads() {
  return Object.entries(NXDV_COL).map(([k, [a, b, c]]) =>
    `<radialGradient id="nxdvS-${k}" cx="50%" cy="50%" r="50%" fx="32%" fy="30%"><stop offset="0" stop-color="${a}"/><stop offset=".45" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></radialGradient>` +
    `<radialGradient id="nxdvH-${k}"><stop offset="0" stop-color="${b}" stop-opacity=".36"/><stop offset=".45" stop-color="${b}" stop-opacity=".1"/><stop offset="1" stop-color="${b}" stop-opacity="0"/></radialGradient>`).join("");
}

// ---- layout: dev in the middle; IN on the left, LAUNCH AND BUYS on top, OUT on the right, THE TOKEN at the bottom
function nxDvLayout(g, W, H) {
  const narrow = W < 560, cx = W / 2, cy = H / 2 + (narrow ? 4 : 6);
  const rx = narrow ? W / 2 - 58 : Math.min(W * .37, W / 2 - 96), ry = Math.min(H * .32, H / 2 - 92);
  const zones = {top: [-90, narrow ? 100 : 90, 5], in: [180, 64, 4], out: [0, 64, 4], tok: [90, narrow ? 100 : 90, 5]};
  const byZone = {top: [], in: [], out: [], tok: []};
  const k0 = Math.max(.85, Math.min(1.25, Math.min(W, H * 1.4) / 640));    // bubbles a little bigger on a big screen
  g.nodes.forEach(n => { n.r = k0 * Math.max(15, Math.min(30, 15 + 6 * Math.log10(1 + (n.v || 0) * 100))); });
  g.nodes.filter(n => !n.parent).forEach(n => byZone[n.grp].push(n));
  const shown = [];
  for (const [z, list] of Object.entries(byZone)) {
    list.sort((a, b) => a.t0 - b.t0);
    let keep = list;
    const cap = zones[z][2];
    if (list.length > cap) {          // the smallest go together in one "+N" bubble (all their moves stay in the timeline)
      const big = list.slice().sort((a, b) => b.r - a.r).slice(0, cap - 1);
      const rest = list.filter(n => !big.includes(n));
      const merged = {a: "+" + rest.length, ev: rest.flatMap(n => n.ev), info: {k: "contract"}, ks: new Set(rest.flatMap(n => [...n.ks])), many: rest,
        s: {}, r: 18 * k0, grp: z, t0: Math.min(...rest.map(n => n.t0))};
      keep = big.sort((a, b) => a.t0 - b.t0).concat(merged);
    }
    // spread the bubbles of a zone by the size of their labels, so no label touches its neighbour
    const k = keep.length, horiz = z === "top" || z === "tok", side = z === "in" ? -1 : 1;
    const ws = keep.map(nxDvLabW), hs = keep.map(n => n.r * 2 + 52);
    if (horiz) {
      const gaps = keep.slice(1).map((n, i) => (ws[i] + ws[i + 1]) / 2 + 12);
      const need = gaps.reduce((a, b) => a + b, 0), room = W - 16 - (ws[0] + ws[k - 1]) / 2;
      const squeeze = need > room ? room / need : 1;
      const xs = [0];
      gaps.forEach(gp => xs.push(xs[xs.length - 1] + gp * squeeze));
      const off = cx - xs[k - 1] / 2, rxe = Math.max(rx, xs[k - 1] / 2 + 30);
      keep.forEach((n, i) => {
        n.x = off + xs[i];
        const u = Math.min(1, Math.abs(n.x - cx) / rxe);
        n.y = cy + (z === "top" ? -1 : 1) * ry * Math.sqrt(1 - u * u * .7);
        // still too tight (a phone): every other bubble moves toward the middle, its label with it
        if (squeeze < 1 && i % 2) n.y += (z === "top" ? 1 : -1) * Math.min(66, ry * .5);
      });
    } else {
      const gaps = keep.slice(1).map((n, i) => (hs[i] + hs[i + 1]) / 2 + 6);
      const ys = [0];
      gaps.forEach(gp => ys.push(ys[ys.length - 1] + gp));
      const off = cy - ys[k - 1] / 2, rye = Math.max(ry * 1.35, ys[k - 1] / 2 + 40);
      keep.forEach((n, i) => {
        n.y = off + ys[i];
        const u = Math.min(1, Math.abs(n.y - cy) / rye);
        n.x = cx + side * rx * Math.sqrt(1 - u * u * .6);
      });
    }
    keep.forEach(n => { n.zone = z; shown.push(n); });
  }
  // side wallets of a wallet: next to it, further out
  const kids = {};
  g.nodes.filter(n => n.parent).forEach(n => (kids[n.parent] = kids[n.parent] || []).push(n));
  for (const [p, list] of Object.entries(kids)) {
    const par = shown.find(n => n.a === p);
    if (!par) continue;
    const dx = Math.sign(par.x - cx) || 1, dy = Math.sign(par.y - cy) || 1;
    list.forEach((n, i) => {
      n.x = Math.max(n.r + 6, Math.min(W - n.r - 6, par.x + dx * (narrow ? 0 : 92)));
      n.y = Math.max(n.r + 30, Math.min(H - n.r - 40, par.y + dy * (narrow ? 96 : 70) + (i - (list.length - 1) / 2) * 64));
      n.zone = par.zone;
      n.pnode = par;
      shown.push(n);
    });
  }
  shown.forEach(n => {
    n.x = Math.max(n.r + 4, Math.min(W - n.r - 4, n.x));
    n.y = Math.max(n.r + 26, Math.min(H - n.r - 34, n.y));
    n.above = n.zone === "top" || (n.zone !== "tok" && n.y < cy - 10 && narrow);
  });
  const devR = narrow ? 36 : Math.round(44 * Math.max(1, Math.min(1.2, H / 640)));
  const bad = nxDvRelax(shown, W, H, {l: cx - devR - 8, r: cx + devR + 8, t: cy - devR - 8, b: cy + devR + 8}, narrow);
  return {cx, cy, rx, ry, shown, narrow, devR, bad};
}

// the box a bubble takes with its label (same numbers as nxDvLabel)
function nxDvBox(n, W) {
  const k = nxDvLabLines(n).length, lh = 12.5, w = nxDvLabW(n);
  const lx = Math.max(w / 2 + 3, Math.min(W - w / 2 - 3, n.x));
  const t = n.above ? n.y - n.r - 18 - (k - 1) * lh : n.y - n.r, b = n.above ? n.y + n.r : n.y + n.r + 16 + (k - 1) * lh;
  return {l: Math.min(n.x - n.r, lx - w / 2), r: Math.max(n.x + n.r, lx + w / 2), t, b};
}
// last pass: no bubble or label on top of another one or of the dev; returns how many still touch
function nxDvRelax(shown, W, H, dev, narrow) {
  const pad = 5, top = 20, bot = H - 16;
  const clamp = n => {
    n.x = Math.max(n.r + 4, Math.min(W - n.r - 4, n.x));
    const b = nxDvBox(n, W);
    if (b.t < top) n.y += top - b.t; else if (b.b > bot) n.y -= b.b - bot;
  };
  const hit = (a, b) => [Math.min(a.r, b.r) - Math.max(a.l, b.l) + pad, Math.min(a.b, b.b) - Math.max(a.t, b.t) + pad];
  let left = 0;
  for (let it = 0; it < 360; it++) {
    const bx = shown.map(n => nxDvBox(n, W));
    left = 0;
    for (let i = 0; i < shown.length; i++) {
      const a = shown[i], A = bx[i];
      let [ox, oy] = hit(A, dev);
      if (ox > 0 && oy > 0) {                       // off the dev: straight away from it
        left++;
        const vy = (A.t + A.b) / 2 - (dev.t + dev.b) / 2, vx = (A.l + A.r) / 2 - (dev.l + dev.r) / 2;
        if (ox < oy && !narrow) a.x += Math.sign(vx || 1) * ox; else a.y += Math.sign(vy || 1) * Math.min(oy, 8);
      }
      for (let j = i + 1; j < shown.length; j++) {
        [ox, oy] = hit(A, bx[j]);
        if (ox <= 0 || oy <= 0) continue;
        left++;
        const b = shown[j], B = bx[j];
        const useX = !narrow ? ox < oy : (ox < oy * .5 && it < 120);   // a phone has room up and down, not to the sides
        if (useX) { const d = Math.sign((A.l + A.r) - (B.l + B.r)) || (i % 2 ? 1 : -1), m = Math.min(ox, 10) / 2; a.x += d * m; b.x -= d * m; }
        else { const d = Math.sign((A.t + A.b) - (B.t + B.b)) || (a.y < b.y ? -1 : 1), m = Math.min(oy, 10) / 2; a.y += d * m; b.y -= d * m; }
      }
    }
    shown.forEach(clamp);
    if (!left) break;
  }
  return left;
}

function nxDvLabLines(n) {
  const role = nxDvRole(n), line = n.many ? nxV3T(`${n.many.length} addresses`, `${n.many.length} endereços`) : nxDvLine(n);
  return [[role, "r"], [line, "v"], [n.many ? "" : nxDvShort(n.a), "a"]].filter(x => x[0]).map(([t, c]) => [t.length > 30 ? t.slice(0, 29) + "…" : t, c]);
}
function nxDvLabW(n) { return Math.max(...nxDvLabLines(n).map(([t, c]) => t.length * (c === "r" ? 6.1 : 6.3))) + 8; }
function nxDvLabel(n, W, narrow, above) {
  const lines = nxDvLabLines(n), lh = 12.5, w = nxDvLabW(n);
  let x = Math.max(w / 2 + 3, Math.min(W - w / 2 - 3, n.x));
  const y0 = above ? n.y - n.r - 8 - (lines.length - 1) * lh : n.y + n.r + 13;
  return `<g class="nxdv-lab" transform="translate(${(x - n.x).toFixed(1)},0)">${lines.map(([s, c], i) =>
    `<text class="l-${c}" x="${n.x.toFixed(1)}" y="${(y0 + i * lh).toFixed(1)}" text-anchor="middle">${_(s)}</text>`).join("")}</g>`;
}

function nxDvEdges(n, from, cx, cy, devR) {
  // one curve per direction that has moves; colour = the strongest kind in that direction
  const rank = ["sell", "burn", "buy", "tok", "stab", "eth"];
  const dirs = {in: new Set(), out: new Set()};
  const kinds = n.many ? n.ev : n.ev;
  kinds.forEach(e => {
    const cls = nxDvEvCls(e);
    if (e.k === "launch" || e.k === "buy") { dirs.out.add("eth"); if (e.pct) dirs.in.add("buy"); return; }
    (NXDV_IN.has(e.k) ? dirs.in : dirs.out).add(cls);
  });
  if (!n.ev.length && n.side) (n.side.via === "funder" ? dirs.in : dirs.out).add("side");
  const out = [];
  const both = dirs.in.size && dirs.out.size;
  for (const [dir, set] of Object.entries(dirs)) {
    if (!set.size) continue;
    const cls = rank.find(c => set.has(c)) || (set.has("side") ? "side" : "eth");
    const [ax, ay, ar, bx, by, br] = dir === "out" ? [from.x, from.y, from.r, n.x, n.y, n.r] : [n.x, n.y, n.r, from.x, from.y, from.r];
    const dx = bx - ax, dy = by - ay, len = Math.hypot(dx, dy) || 1, ux = dx / len, uy = dy / len;
    const sx = ax + ux * (ar + 3), sy = ay + uy * (ar + 3), ex = bx - ux * (br + 7), ey = by - uy * (br + 7);
    const bend = (both ? (dir === "out" ? 1 : -1) * .16 : .08) * len;
    const mx = (sx + ex) / 2 - uy * bend, my = (sy + ey) / 2 + ux * bend;
    const d = `M${sx.toFixed(1)},${sy.toFixed(1)} Q${mx.toFixed(1)},${my.toFixed(1)} ${ex.toFixed(1)},${ey.toFixed(1)}`;
    out.push(`<g class="nxdv-edge e-${cls}" data-dvn="${_(n.a)}"><path class="b" d="${d}"/><path class="f" d="${d}" marker-end="url(#nxdvA-${cls})"/></g>`);
  }
  return out.join("");
}

// which lines of Mandy light this bubble up (nxDvCue)
function nxDvCueCls(n) {
  const ks = n.ks || new Set(), c = [], any = f => n.many ? n.many.some(f) : f(n);
  if (any(x => x.sold) || ks.has("sell") || ks.has("side_sell")) c.push("c-sell");
  if (any(x => x.info && x.info.lc)) c.push("c-serial");
  if (["eth_in", "usdg_in", "weth_in", "swap_in"].some(k => ks.has(k))) c.push("c-in");
  if ((n.info && n.info.k === "burn") || ks.has("burn")) c.push("c-burn");
  if (ks.has("tok_contract")) c.push("c-lock");
  if (ks.has("buy") || ks.has("tok_buy")) c.push("c-buy");
  if (ks.has("launch")) c.push("c-launch");
  if (any(x => x.side)) c.push("c-side");
  return c.join(" ");
}

function nxDvMap(box) {
  const g = nxDv.g, m = nxDv.m, t = nxDv.t;
  box.style.removeProperty("height");
  const W = Math.max(300, Math.round(box.clientWidth)), H0 = Math.max(380, Math.round(box.clientHeight));
  let H = H0, L = nxDvLayout(g, W, H);
  // a phone: the map grows down (the panel scrolls) until no bubble or label touches another
  while (L.narrow && L.bad && H < H0 + 420 && matchMedia("(max-width: 860px)").matches) { H += 60; L = nxDvLayout(g, W, H); }
  if (H !== H0) box.style.height = H + "px";
  const devR = L.devR;
  const dev = {x: L.cx, y: L.cy, r: devR};
  const markers = ["eth", "stab", "tok", "buy", "burn", "sell", "side"].map(c =>
    `<marker id="nxdvA-${c}" class="mk-${c}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z"/></marker>`).join("");
  const zoneTitle = {top: nxV3T("LAUNCH AND BUYS", "LANÇAMENTO E COMPRAS"), in: nxV3T("← CAME IN", "← ENTROU"), out: nxV3T("WENT OUT →", "SAIU →"),
    tok: nxV3T("WHAT HE DID WITH THE TOKEN", "O QUE ELE FEZ COM O TOKEN")};
  const zonesUsed = new Set(L.shown.map(n => n.zone));
  const zl = [...zonesUsed].map(z => {
    const [x, y, a] = z === "top" ? [L.cx, 15, "middle"] : z === "tok" ? [L.cx, H - 8, "middle"] : z === "in" ? [10, 15, "start"] : [W - 10, 15, "end"];
    if ((z === "in" || z === "out") && L.narrow) return "";
    return `<text class="nxdv-zone" x="${x}" y="${y}" text-anchor="${a}">${zoneTitle[z]}</text>`;
  }).join("");
  const edges = L.shown.map(n => nxDvEdges(n, n.pnode || dev, L.cx, L.cy, devR)).join("");
  const lp = nxV3.lp && t.lp && nxV3.lp[t.lp];
  const nodes = L.shown.map((n, i) => {
    const cls = nxDvCls(n), above = n.above;
    const logo = n.ks.has("launch") && lp && lp.lg ? `<image href="${lp.lg}" x="${(n.x - n.r * .62).toFixed(1)}" y="${(n.y - n.r * .62).toFixed(1)}" width="${(n.r * 1.24).toFixed(1)}" height="${(n.r * 1.24).toFixed(1)}" style="clip-path:circle(50% at 50% 50%)" opacity=".92"/>` : "";
    const icon = cls === "burn" ? `<text class="nxdv-ico" x="${n.x.toFixed(1)}" y="${(n.y + 5).toFixed(1)}" text-anchor="middle">🔥</text>`
      : n.many ? `<text class="nxdv-ico sm" x="${n.x.toFixed(1)}" y="${(n.y + 4).toFixed(1)}" text-anchor="middle">${_(n.a)}</text>` : "";
    return `<g class="nxdv-node n-${cls}${n.side ? " is-side" : ""} ${nxDvCueCls(n)}" data-dvn="${_(n.a)}" tabindex="0" role="button" style="--d:${(i * 45)}ms;--tx:${(L.cx - n.x).toFixed(1)}px;--ty:${(L.cy - n.y).toFixed(1)}px"
      aria-label="${_(nxDvRole(n) + " " + nxDvShort(n.a) + ". " + (nxDvLine(n, 1) || ""))}">
      <circle class="halo" cx="${n.x.toFixed(1)}" cy="${n.y.toFixed(1)}" r="${(n.r * 1.9).toFixed(1)}"/>
      ${n.side ? `<circle class="ring" cx="${n.x.toFixed(1)}" cy="${n.y.toFixed(1)}" r="${(n.r + 5).toFixed(1)}"/>` : ""}
      <circle class="sph" cx="${n.x.toFixed(1)}" cy="${n.y.toFixed(1)}" r="${n.r.toFixed(1)}"/>${logo}${icon}
      <circle class="hit" cx="${n.x.toFixed(1)}" cy="${n.y.toFixed(1)}" r="${(n.r + 8).toFixed(1)}"/>
      ${nxDvLabel(n, W, L.narrow, above)}</g>`;
  }).join("");
  const devNode = `<g class="nxdv-node n-dev" data-dvn="dev" tabindex="0" role="button" aria-label="${_(nxV3T("Dev wallet ", "Carteira do dev ") + m.dev)}">
    <circle class="halo" cx="${L.cx}" cy="${L.cy}" r="${devR * 2.1}"/><circle class="orbit" cx="${L.cx}" cy="${L.cy}" r="${devR + 9}"/>
    <circle class="sph" cx="${L.cx}" cy="${L.cy}" r="${devR}"/>
    <text class="d1" x="${L.cx}" y="${L.cy - 3}" text-anchor="middle">DEV</text>
    <text class="d2" x="${L.cx}" y="${L.cy + 12}" text-anchor="middle">${_(t.sym)}</text>
    <circle class="hit" cx="${L.cx}" cy="${L.cy}" r="${devR + 8}"/></g>`;
  const empty = L.shown.length ? "" : `<text class="nxdv-empty" x="${L.cx}" y="${L.cy + devR + 34}" text-anchor="middle">${nxV3T("No move of this dev in the data read.", "Nenhuma movimentação desse dev nos dados lidos.")}</text>`;
  box.innerHTML = `<svg class="nxdv-svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="group" aria-label="${_(nxV3T("Bubble map of the dev wallet", "Mapa de bolhas da carteira do dev"))}">
    <defs>${markers}${nxDvGrads()}</defs>
    <ellipse class="nxdv-guide" cx="${L.cx}" cy="${L.cy}" rx="${L.rx.toFixed(1)}" ry="${L.ry.toFixed(1)}"/>
    <ellipse class="nxdv-guide g2" cx="${L.cx}" cy="${L.cy}" rx="${(L.rx * .55).toFixed(1)}" ry="${(L.ry * .55).toFixed(1)}"/>
    ${zl}<g class="nxdv-edges">${edges}</g><g class="nxdv-nodes">${nodes}${devNode}</g>${empty}</svg>
    <div class="nxdv-tip" role="tooltip"></div>`;
  nxDv.shownNodes = L.shown;
  requestAnimationFrame(() => requestAnimationFrame(() => box.classList.add("in")));
  nxDvMark();
}

function nxDvTimeline(m, g) {
  const L = m.launch.ts, ev = (m.events || []).slice().sort((a, b) => a.b - b.b || (a.tx < b.tx ? -1 : 1));
  const rows = ev.map(e => {
    const n = g.nodes.find(x => x.a === e.a);
    const who = n ? nxDvRole(n) : "";
    return `<li class="k-${nxDvEvCls(e)}" data-dvn="${_(e.a)}" tabindex="0"><span class="t">${nxDvRel(e.ts, L)}</span>
      <span class="d">${nxDvEvText(e, n)}<small>${_(who)} · ${nxDvShort(e.a)} · ${nxDvDate(e.ts)}</small></span>
      ${e.tx ? `<a href="${nxDvExp()}/tx/${_(e.tx)}" target="_blank" rel="noopener noreferrer" aria-label="${nxV3T("transaction", "transação")}">TX ↗</a>` : ""}</li>`;
  }).join("");
  const more = m.dropped ? `<li class="k-eth"><span class="t">…</span><span class="d">${nxV3T(`${m.dropped} older token moves left out (on ${nxDvExpN()})`, `${m.dropped} movimentações antigas do token fora da lista (no ${nxDvExpN()})`)}</span></li>` : "";
  return `<h4>${nxV3T("TIMELINE", "LINHA DO TEMPO")} <small>${ev.length}</small></h4><ol class="nxdv-tl">${more}${rows}</ol>`;
}

// the checks on top of the map: they come in one by one; the verdict starts as CHECKING and is resolved when Mandy says it
// (nxDvCue), or at once without her. data-c = the line of Mandy that lights the chip up.
// the project vanished (token_gate.FLAGGED): a red flag that is not on the chain, so the verdict about sales stays as it is
function nxDvGone() {
  const a = nxDv.t && nxDv.t.full, t = a && te.find(o => o.full === a), c = a && nxDvCaseList().find(x => x.t === a);
  return !!c && c.k === "gone" || !!t && nxV3Gone(nxV3Rej(t));
}
function nxDvChips(m) {
  const now = m.now || {}, ev = m.events || [], sold = ev.some(e => e.k === "sell") || m.sold, ss = ev.some(e => e.k === "side_sell");
  const side = (m.side || []).length, nodes = m.nodes || {}, dl = (m.devLaunches || {}).n || 0;
  const serial = Math.max(0, ...Object.values(nodes).map(n => n.lc || 0));
  let i = 0;
  const chip = (c, h, k) => `<span class="nxdv-chip ${c}"${k ? ` data-c="${k}"` : ""} style="--i:${i++}">${h}</span>`;
  const lp = nxDvLp();      // the liquidity was taken out: never a green verdict
  const res = lp ? ["bad", nxV3T("✕ LIQUIDITY TAKEN OUT", "✕ TIROU A LIQUIDEZ")] : sold ? ["bad", nxV3T("✕ THE DEV SOLD", "✕ O DEV VENDEU")] : ss ? ["bad", nxV3T("✕ SIDE WALLET SOLD", "✕ CARTEIRA LATERAL VENDEU")]
    : ["ok", nxV3T("✓ DEV NEVER SOLD", "✓ DEV NUNCA VENDEU")];
  return [
    `<span class="nxdv-chip v pend" data-c="v" data-res="${res[0]}" style="--i:${i++}" aria-live="polite"><i class="sp" aria-hidden="true"></i><span class="a">${nxV3T("CHECKING SALES…", "CHECANDO VENDAS…")}</span><span class="b">${res[1]}</span></span>`,
    nxDvGone() ? chip("bad", nxV3T("⚠ RED FLAG · THE PROJECT VANISHED", "⚠ RED FLAG · O PROJETO SUMIU")) : "",
    typeof nxMfChip === "function" ? nxMfChip(sold || ss || nxDvGone()) : "",
    serial ? chip("bad", nxV3T(`⚠ FUNDER LAUNCHED ${serial} TOKENS`, `⚠ FINANCIADOR LANÇOU ${serial} TOKENS`), "serial") : "",
    dl ? chip("warn", nxV3T(`DEV LAUNCHED ${dl} OTHER ${dl === 1 ? "TOKEN" : "TOKENS"}`, `DEV LANÇOU MAIS ${dl} ${dl === 1 ? "TOKEN" : "TOKENS"}`), "serial") : "",
    chip("", nxV3T("LAUNCHED ", "LANÇOU ") + `<b>${nxDvDate(m.launch.ts)}</b>`, "launch"),
    chip(now.pct >= 5 ? "warn" : "", now.pct ? nxV3T("HOLDS ", "SEGURA ") + `<b>${nxDvPct(now.pct)}</b>` + nxV3T(" OF THE SUPPLY", " DA OFERTA") : nxV3T("HOLDS NO TOKEN NOW", "NÃO SEGURA MAIS O TOKEN"), "hold"),
    chip("", `<b>${nxDvEth(now.eth)}</b>` + nxV3T(" IN THE WALLET", " NA CARTEIRA")),
    chip("", `<b>${nxV3Num(now.nonce)}</b>` + nxV3T(" TRANSACTIONS", " TRANSAÇÕES")),
    chip(ss ? "bad" : side ? "warn" : "", `<b>${side}</b> ` + nxV3T(side === 1 ? "SIDE WALLET" : "SIDE WALLETS", side === 1 ? "CARTEIRA LATERAL" : "CARTEIRAS LATERAIS"), "side"),
  ].join("");
}

function nxDvLegend() {
  const it = (c, en, pt) => `<span class="lg-${c}"><i></i>${nxV3T(en, pt)}</span>`;
  return `<div class="nxdv-legend">${it("eth", "ETH", "ETH")}${it("stab", "WETH / " + nxDvUsd(), "WETH / " + nxDvUsd())}${it("buy", "launch / buy", "lançamento / compra")}
    ${it("tok", "token sent", "token enviado")}${it("burn", "burn", "queima")}${it("sell", "sale", "venda")}<span class="lg-side"><i></i>${nxV3T("side wallet", "carteira lateral")}</span>
    <span class="lg-sign">${nxV3T("+ came in · − went out (dev's side)", "+ entrou · − saiu (lado do dev)")}</span></div>`;
}

// ---- Mandy in the dev map (Fase AF): she reads the facts of the map out loud; the checks and the bubbles light up as she
// speaks. Lines: scripts/dev_lines.py (recorded, generic: the numbers stay on the screen). Config nxV3.dvm = {B, L, U}.
// Uses from the site, when they exist: we/xe (audio and music), n() (AudioContext), i() (sound effects), Oe.voice, Ht.spk.
const NXDVM = {root: "#nxdv", pic: null, sp: null, raf: 0, vg: null, pose: -1, run: 0, opened: 0, buf: new Map(), to: 0,
  mute: (() => { try { return localStorage.getItem("nx_dvv") === "1"; } catch (e) { return false; } })(),
  bags: (() => { try { return JSON.parse(localStorage.getItem("nx_dvb") || "{}") || {}; } catch (e) { return {}; } })()};
function nxDvMOn() { return !!(nxV3.dvm && nxV3.dvm.L && nxV3.dvm.B); }
function nxDvMU(k) { const U = nxV3.dvm.U; return (U[nxV3T("en", "pt")] || U.en)[k]; }
function nxDvMPic(p) {
  if (NXDVM.pic) return NXDVM.pic(p);                    // MANDY FILES: the detective
  const B = nxV3.dvm.B;
  return `<picture><source type="image/avif" srcset="${B.avif[p] || ""}"><img alt="" src="${B.webp[p] || ""}" decoding="async" draggable="false"></picture>`;
}
function nxDvMIcon(off) {
  return `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor"/>${off ? '<path d="M16 9l5 6M21 9l-5 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'
    : '<path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>'}</svg>`;
}
function nxDvMRow() {
  if (!nxDvMOn()) return "";
  return `<div class="nxdv-mandy">
    <button class="nxdv-mav" data-dvmagain type="button" aria-label="${_(nxDvMU("again"))}"><span class="nxdv-mfig">${nxDvMPic(0)}</span></button>
    <div class="nxdv-mbub"><small>${_(nxDvMU("who"))} · ${_(nxDvMU("role"))}</small><p class="nxdv-mtx" aria-live="polite"></p></div>
    <button class="nxdv-mvo${NXDVM.mute ? " off" : ""}" data-dvmvo type="button" aria-pressed="${NXDVM.mute}" aria-label="${_(nxDvMU(NXDVM.mute ? "voff" : "von"))}">${nxDvMIcon(NXDVM.mute)}</button>
  </div>`;
}
// Case files the server opened by itself (top10.py): tokens that were on the TOP TOKENS and went out for good, newest first;
// then the first real cases of the build. {t, s, dv, k, live}
function nxDvCaseList() {
  const top = nxV3Top(), live = ((top && top.cases) || []).map(c => ({t: c.token, s: c.sym, dv: c.dev, k: c.k, live: c}));
  return live.concat((nxV3.dvc || []).filter(c => !live.some(x => x.t === c.t)));
}
// The case file of the open token: why it is out, since when, how often it was looked at again, and the wallets it shares
// with other tokens.
function nxDvFile() {
  const c = nxDv.t && nxDvCaseList().find(x => x.t === nxDv.t.full), f = c && c.live;
  if (!f) return "";
  const role = {dev: nxV3T("the dev", "o dev"), side: nxV3T("side wallet", "carteira lateral"), funder: nxV3T("who funded the dev", "quem mandou dinheiro ao dev")};
  const links = f.links.map(l => `<li><a href="${nxDvDebank(l.a)}" target="_blank" rel="noopener noreferrer">${nxDvShort(l.a)}</a> <em>${role[l.r]}</em> → ${l.with.map(o =>
    `<b>${_(o.sym)}</b> <em>${role[o.r]}</em>`).join(" · ")}</li>`).join("");
  return `<div class="nxdv-file"><p><b>${nxV3T("CASE FILE", "ARQUIVO DE CASO")}</b> ${_(nxV3WhyText(f.why))} · ${nxV3T("opened", "aberto")} ${nxDvDate(f.at)}${f.fn ? " · " +
    nxV3T(`checked again ${f.fn}×`, `analisado de novo ${f.fn}×`) : ""}</p>${links ? `<p class="lk">${nxV3T("SAME WALLET IN OTHER TOKENS", "MESMA CARTEIRA EM OUTROS TOKENS")}</p><ul>${links}</ul>`
    : `<p class="no">${nxV3T("No wallet in common with the other tokens the radar read.", "Nenhuma carteira em comum com os outros tokens que o radar leu.")}</p>`}</div>`;
}
// real cases: tokens out of the radar, read on the chain (the same map, with Mandy telling why)
function nxDvCases() {
  const list = nxDvCaseList();
  if (!list.length) return "";
  const why = {sold: nxV3T("dev sold", "dev vendeu"), side: nxV3T("side wallet sold", "carteira lateral vendeu"), serial: nxV3T("suspect funder", "financiador suspeito"), contract: nxV3T("contract problem", "problema no contrato"), gone: nxV3T("the project vanished", "o projeto sumiu")};
  const U = nxDvMOn() ? nxDvMU : k => ({cases: nxV3T("REAL CASES", "CASOS REAIS"), casesT: ""})[k];
  return `<div class="nxdv-cases" role="group" aria-label="${_(U("casesT") || U("cases"))}"><span class="lb">${_(U("cases"))}</span>${list.map(c =>
    `<button class="nxdv-cs${nxDv.t && nxDv.t.k && nxDv.t.full === c.t ? " on" : ""}" data-dvcase="${_(c.t)}" type="button"${nxDv.t && nxDv.t.k && nxDv.t.full === c.t ? ' aria-current="true"' : ""}><b>✕ $${_(c.s.replace(/^\$/, ""))}${nxDvBadge(null, 1)}</b><span>${_(why[c.k] || "")}</span></button>`).join("")}${typeof nxMfCaseBtn === "function" ? nxMfCaseBtn() : ""}</div>`;
}
// "bag" draw among the variations of a line: all of them before a repeat, never the same twice in a row (kept between visits)
function nxDvMPick(key) {
  const L = nxV3.dvm.L[nxV3T("en", "pt")] || nxV3.dvm.L.en, list = L[key];
  if (!list || !list.length) return null;
  let b = NXDVM.bags[key];
  if (!b || !Array.isArray(b.o) || b.o.length !== list.length || b.p >= list.length) {
    const last = b && Array.isArray(b.o) && b.o.length === list.length ? b.o[b.o.length - 1] : -1, o = [...list.keys()];
    for (let j = o.length - 1; j > 0; j--) { const r = Math.random() * (j + 1) | 0; [o[j], o[r]] = [o[r], o[j]]; }
    if (o.length > 1 && o[0] === last) [o[0], o[1]] = [o[1], o[0]];
    b = NXDVM.bags[key] = {o, p: 0};
  }
  const it = list[b.o[b.p++]];
  try { localStorage.setItem("nx_dvb", JSON.stringify(NXDVM.bags)); } catch (e) {}
  return it;
}
// the facts of a map that Mandy can say (nothing else: she never says a number, the numbers are on the screen)
function nxDvFacts(m) {
  const ev = m.events || [], L = m.launch.ts, nodes = m.nodes || {}, now = m.now || {};
  const has = k => ev.some(e => e.k === k), sum = ks => ev.filter(e => ks.includes(e.k)).reduce((a, e) => a + (e.pct || 0), 0);
  const launch = ev.find(e => e.k === "launch");
  const kept = (launch && launch.pct || 0) + sum(["buy", "tok_buy", "tok_in", "launch_tok", "tok_mint"]), burn = sum(["burn"]);
  const f = {
    sold: has("sell"), side: has("side_sell"),
    spread: new Set(ev.filter(e => e.k === "side_sell" && e.via === "token").map(e => e.a)).size >= 2,
    serial: ev.some(e => ["eth_in", "usdg_in", "weth_in"].includes(e.k) && (nodes[e.a] || {}).lc) || (m.side || []).some(x => (nodes[x.a] || {}).lc),
    funded: ev.some(e => ["eth_in", "usdg_in", "weth_in", "swap_in"].includes(e.k) && e.ts < L),
    burn: burn > 0, burnall: burn > 0 && (now.pct || 0) < .01 && burn >= .9 * kept,
    lock: has("tok_contract"), buy: ev.some(e => e.k === "buy" || e.k === "tok_buy"),
    big: (now.pct || 0) >= 5 || ((m.deep || {}).holdPct || 0) >= 5,
    sideok: (m.side || []).length > 0 && !has("side_sell"), nobuy: !!launch && !launch.pct,
  };
  f.bad = f.sold || f.side;
  return f;
}
// opening → verdict → up to 2 details → closing; kept short (about 8 to 10 seconds)
const nxDvLp = () => !!(nxDv.t && nxDv.t.scan && nxDv.t.scan.lp);
function nxDvScript(m, again) {
  const f = nxDvFacts(m), first = !NXDVM.opened++, lp = nxDvLp();
  if (lp && !f.sold && !f.side) return [first && !again ? "open" : "intro", ...(f.serial ? ["serial"] : [])];      // no line about sales: the chip says it
  const q = [first && !again ? "open" : "intro", f.sold ? "sold" : f.side ? "side" : "clean"];
  const det = (f.bad ? [f.spread && "spread", f.serial && "serial", !f.serial && f.funded && "funded"]
    : [f.big && "big", f.serial && "serial", f.burnall ? "burnall" : f.burn && "burn", f.lock && "lock", f.buy && "buy", f.sideok && "sideok",
      f.nobuy && "nobuy", !f.serial && f.funded && "funded"]).filter(Boolean).slice(0, 2);
  q.push(...det);
  if (det.length < 2) { const c = first ? "hint" : f.bad || nxDvGone() ? "" : "list"; c && q.push(c); }
  return q;
}
// what lights up with each line: the verdict chip, the chip of the line and its bubbles on the map
const NXDV_CUE = {spread: ["side", "c-sell"], serial: ["serial", "c-serial"], funded: ["", "c-in"], burn: ["", "c-burn"], burnall: ["hold", "c-burn"],
  lock: ["", "c-lock"], buy: ["", "c-buy"], big: ["hold", ""], sideok: ["side", "c-side"], nobuy: ["", "c-launch"], sold: ["", "c-sell"], side: ["side", "c-sell"]};
function nxDvCue(key) {
  const el = document.getElementById("nxdv");
  if (!el) return;
  if (["clean", "sold", "side"].includes(key) || nxDvLp()) nxDvVerdict();
  el.querySelectorAll(".cue").forEach(x => x.classList.remove("cue"));
  const [chip, node] = NXDV_CUE[key] || [];
  const on = [...(chip ? el.querySelectorAll(`.nxdv-chip[data-c="${chip}"]`) : []), ...(node ? el.querySelectorAll(`.nxdv-map .nxdv-node.${node}`) : [])];
  if (key === "big") on.push(...el.querySelectorAll(".nxdv-node.n-dev"));
  requestAnimationFrame(() => on.forEach(x => x.classList.add("cue")));
  clearTimeout(NXDVM.cueTo);
  NXDVM.cueTo = setTimeout(() => el.querySelectorAll(".cue").forEach(x => x.classList.remove("cue")), 2600);
}
// the verdict chip: CHECKING → ✓ / ✕ (green pulse or red shake), the dev bubble answers in the same colour
function nxDvVerdict() {
  const el = document.getElementById("nxdv"), c = el && el.querySelector(".nxdv-chip.v.pend");
  if (!c) return;
  c.classList.remove("pend");
  c.classList.add("res", c.dataset.res);
  const dev = el.querySelector(".nxdv-node.n-dev");
  dev && dev.classList.add(c.dataset.res === "ok" ? "v-ok" : "v-bad");
  try { i(c.dataset.res === "ok" ? "blip" : "tick"); } catch (e) {}
}
function nxDvMVoice() {
  NXDVM.mute = !NXDVM.mute;
  try { localStorage.setItem("nx_dvv", NXDVM.mute ? "1" : "0"); } catch (e) {}
  const b = document.querySelector(NXDVM.root + " .nxdv-mvo");
  if (b) { b.classList.toggle("off", NXDVM.mute); b.setAttribute("aria-pressed", String(NXDVM.mute)); b.setAttribute("aria-label", nxDvMU(NXDVM.mute ? "voff" : "von")); b.innerHTML = nxDvMIcon(NXDVM.mute); }
  try { i("tick"); } catch (e) {}
  if (NXDVM.mute && NXDVM.sp && NXDVM.sp.src) { try { NXDVM.sp.src.stop(); } catch (e) {} }
}
function nxDvMFig(p) {
  const f = document.querySelector(NXDVM.root + " .nxdv-mfig");
  if (!f || NXDVM.pose === p) return;
  NXDVM.pose = p;
  if (f.parentNode.classList.contains("live")) return;        // MANDY FILES: she is moving, the picture under her is not seen
  const w = document.createElement("div");
  w.innerHTML = nxDvMPic(p);
  const pic = w.firstChild, img = pic.querySelector("img");
  f.appendChild(pic);
  const on = () => {
    if (!pic.isConnected) return;
    pic.classList.add("on");
    setTimeout(() => { if (pic.isConnected && f.lastElementChild === pic) f.querySelectorAll("picture").forEach(x => x !== pic && x.remove()); }, 320);
  };
  img.complete && img.naturalWidth ? requestAnimationFrame(on) : (img.onload = on, img.onerror = on);
}
function nxDvMDuck(on) {
  try { Ht.spk = !!on; } catch (e) {}
  try { xe.run && xe.g && xe.g.gain.setTargetAtTime(on ? .2 : .55, we.ctx.currentTime, .25); } catch (e) {}
}
function nxDvMVoiceOn() { return !NXDVM.mute && !(typeof Oe !== "undefined" && Oe.voice === false); }
function nxDvMStop() {
  NXDVM.run++;
  clearTimeout(NXDVM.to);
  const sp = NXDVM.sp;
  NXDVM.sp = null;
  cancelAnimationFrame(NXDVM.raf);
  if (sp) { clearTimeout(sp.to); try { sp.src && (sp.src.onended = null, sp.src.stop()); } catch (e) {} sp.fin(1); }
  const el = document.querySelector(NXDVM.root + " .nxdv-mandy");
  el && el.classList.remove("talk");
}
// one line [text, voice, poses]: the words light up in time with the voice, the pose follows the line; done() at the end
function nxDvMSay(item, done) {
  const tx = document.querySelector(NXDVM.root + " .nxdv-mtx"), row = document.querySelector(NXDVM.root + " .nxdv-mandy");
  if (!tx || !row) return done();
  const [text, url, P] = item, W = text.split(/\s+/);
  tx.innerHTML = W.map(w => "<span>" + _(w) + "</span>").join(" ");
  const S = [...tx.children], at = [];
  let c = 0;
  W.forEach(w => { at.push(c); c += w.length + 1; });
  const sp = NXDVM.sp = {dur: Math.max(1.6, text.length / 15), t0: performance.now(), done: 0};
  const talk = url && nxDvMVoiceOn() && typeof we !== "undefined";
  const pose = f => { let p = P[0][1]; P.forEach(([t, q]) => { if (f >= t) p = q; }); nxDvMFig(p); };
  const show = f => { const lim = f * c + 1; S.forEach((x, j) => x.classList.toggle("v", at[j] <= lim)); pose(f); };
  sp.fin = cut => {
    if (sp.done) return;
    sp.done = 1;
    if (NXDVM.sp === sp) NXDVM.sp = null;
    cancelAnimationFrame(NXDVM.raf);
    if (sp.talking) nxDvMDuck(0);
    row.classList.remove("talk");
    NXDVM.act && NXDVM.act(0);                             // MANDY FILES: her mouth stops
    S.forEach(x => x.classList.add("v"));
    if (!cut) done();
  };
  const loop = () => {
    if (NXDVM.sp !== sp) return;
    const f = Math.min(1, (performance.now() - sp.t0) / 1000 / sp.dur);
    show(f);
    f < 1 ? NXDVM.raf = requestAnimationFrame(loop) : sp.fin(0);
  };
  const silent = () => { if (NXDVM.sp !== sp) return; sp.t0 = performance.now(); row.classList.add("talk"); NXDVM.act && NXDVM.act(1); NXDVM.raf = requestAnimationFrame(loop); };
  show(0);
  if (!talk) return silent();
  try { if (!we.ctx) n(); } catch (e) {}
  const ctx = we.ctx;
  if (!ctx) return silent();
  const play = buf => {
    if (NXDVM.sp !== sp) return;
    if (!NXDVM.vg) {
      // voice → limiter → output (as in NEXORA FM and the FOMO card): with the music on, the voice never clips
      NXDVM.vg = ctx.createGain();
      const lim = ctx.createDynamicsCompressor(), pre = ctx.createGain();
      pre.gain.value = .565;
      lim.threshold.value = -9; lim.knee.value = 3; lim.ratio.value = 12; lim.attack.value = .003; lim.release.value = .15;
      NXDVM.vg.connect(pre); pre.connect(lim); lim.connect(ctx.destination);
    }
    const src = ctx.createBufferSource();
    src.buffer = buf; src.connect(NXDVM.vg); sp.src = src;
    sp.t0 = performance.now(); sp.dur = buf.duration; sp.talking = 1;
    src.onended = () => sp.fin(0);
    nxDvMDuck(1);
    row.classList.add("talk");
    src.start();
    NXDVM.act && NXDVM.act(1);
    cancelAnimationFrame(NXDVM.raf);
    NXDVM.raf = requestAnimationFrame(loop);
  };
  const get = () => {
    const b = NXDVM.buf.get(url);
    if (b) return void play(b);
    fetch(url).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); })
      .then(ab => new Promise((res, rej) => ctx.decodeAudioData(ab, res, rej)))
      .then(buf => { NXDVM.buf.size > 24 && NXDVM.buf.delete(NXDVM.buf.keys().next().value); NXDVM.buf.set(url, buf); play(buf); })
      .catch(silent);
  };
  if (ctx.state !== "running") {           // the iPhone pauses the site audio: wake it up before speaking
    let tries = 0;
    try { ctx.resume(); } catch (e) {}
    const wait = () => {
      if (NXDVM.sp !== sp) return;
      if (ctx.state === "running") return get();
      if (++tries < 8) return void (sp.to = setTimeout(wait, 150));
      silent();
    };
    return void (sp.to = setTimeout(wait, 120));
  }
  get();
}
// the whole talk of a map; without Mandy (key data missing) the verdict is resolved at once
function nxDvMTalk(m, again) {
  nxDvMStop();
  const run = NXDVM.run;
  if (!nxDvMOn()) { NXDVM.to = setTimeout(nxDvVerdict, 700); return; }
  if (again) {
    const el = document.getElementById("nxdv");
    el && el.querySelectorAll(".nxdv-chip.v.res").forEach(c => { c.classList.remove("res", "ok", "bad"); c.classList.add("pend"); });
    el && el.querySelectorAll(".nxdv-node.n-dev").forEach(x => x.classList.remove("v-ok", "v-bad"));
  }
  const q = nxDvScript(m, again);
  let k = 0;
  const next = () => {
    if (run !== NXDVM.run || !nxDv.on || nxDv.m !== m) return;
    if (k >= q.length) { nxDvVerdict(); return; }
    const key = q[k++], item = nxDvMPick(key);
    if (!item) return next();
    nxDvCue(key);
    nxDvMSay(item, () => { NXDVM.to = setTimeout(next, 220); });
  };
  NXDVM.to = setTimeout(next, again ? 120 : 520);       // after the bubbles come in
}

// ---- open, close and interaction
function nxDvShell(t) {
  let el = document.getElementById("nxdv");
  if (!el) {
    el = document.createElement("div");
    el.id = "nxdv";
    el.className = "nxdv";
    el.setAttribute("data-noi18n", "");
    document.body.appendChild(el);
    el.addEventListener("click", nxDvClick);
    el.addEventListener("keydown", nxDvKey);
    el.addEventListener("pointerover", nxDvHover);
    el.addEventListener("pointerout", nxDvHover);
    el.addEventListener("focusin", nxDvHover);
    el.addEventListener("focusout", nxDvHover);
  }
  el.setAttribute("role", "dialog");
  el.setAttribute("aria-modal", "true");
  el.setAttribute("aria-labelledby", "nxdv-h");
  el.innerHTML = `<div class="nxdv-bg" data-dvx></div><div class="nxdv-box">
    <header class="nxdv-top">
      <div class="nxdv-tt"><small>${nxDvGlyph()}${nxV3T("DEV WALLET", "CARTEIRA DO DEV")} · ${_(t.sym)}${t.k ? `<em class="nxdv-case"><span class="w">${nxV3T("OUT OF THE RADAR · ", "FORA DO RADAR · ")}</span>${nxV3T("REAL CASE", "CASO REAL")}</em>` : t.scan ? `<em class="nxdv-case">${nxV3T("COMMUNITY SCAN", "SCAN DA COMUNIDADE")}</em>` : ""}</small>
        <h2 id="nxdv-h"><span class="nxdv-full">${_(t.dv)}</span><span class="nxdv-sh">${nxDvShort(t.dv)}</span>
        <button class="nxdv-copy" data-dvcopy="${_(t.dv)}" type="button" aria-label="${nxV3T("Copy address", "Copiar endereço")}">⧉</button></h2></div>
      <div class="nxdv-acts">
        ${t.k && nxDv.home ? `<button class="nxdv-link back" data-dvhome type="button">‹ ${nxV3T("BACK TO", "VOLTAR PARA")} ${_(nxDv.home.sym)}</button>` : ""}
        <a class="nxdv-link db" href="${nxDvDebank(t.dv)}" target="_blank" rel="noopener noreferrer">DEBANK ↗</a>
        <a class="nxdv-link" href="${nxDvExp()}/address/${_(t.dv)}" target="_blank" rel="noopener noreferrer">${nxDvExpN().toUpperCase()} ↗</a>
        <button class="nxdv-x" data-dvx type="button" aria-label="${nxV3T("Close", "Fechar")}">✕</button>
      </div>
    </header>
    <div class="nxdv-body"><div class="nxdv-load"><i></i>${nxV3T("Reading the dev wallet…", "Lendo a carteira do dev…")}</div></div>
  </div>`;
  el.classList.add("on");
  document.documentElement.classList.add("nxdv-lock");
  nxDv.on = true;
  requestAnimationFrame(() => el.querySelector(".nxdv-x").focus({preventScroll: true}));
  return el;
}

async function nxDvOpen(tid, opener) {
  const t = se[tid];
  if (!nxDvOk(t)) return;
  if (!nxDvFree(t) && self.nxPrGate && nxPrGate("dev", {sym: t.sym}, () => nxDvOpen(tid, opener))) return;
  nxDv.home = t;
  nxDvLoad(t, opener);
}
// a real case (scripts/radar/dev_cases.py): a token out of the radar, opened in the same map
function nxDvOpenCase(token) {
  const c = nxDvCaseList().find(x => x.t === token);
  if (!c || !nxV3.devmap) return;
  if (self.NXPRC && self.nxPrGate && nxPrGate("dev", {sym: c.s}, () => nxDvOpenCase(token))) return;
  nxDvLoad({full: c.t, sym: "$" + c.s.replace(/^\$/, ""), dv: c.dv, k: c.k, dvl: c.live ? c.live.mapAt || c.live.at : 0}, nxDv.opener);
}
// a token the community scanned and that did not pass (scripts/scan_queue.js): the map the queue built (api/_scan_map.cjs)
function nxDvOpenScan(q, opener) {
  if (self.NXPRC && self.nxPrGate && nxPrGate("dev", {sym: q.s}, () => nxDvOpenScan(q, opener))) return;
  nxDv.home = null;
  nxDvLoad({full: q.t, sym: "$" + q.s.replace(/^\$/, ""), dv: q.dv, scan: q}, opener);
}
self.nxDvOpenScan = nxDvOpenScan;
self.nxDvBadge = nxDvBadge;
function nxDvScanFile() {
  const q = nxDv.t && nxDv.t.scan;
  if (q && q.ok) return `<div class="nxdv-file nxdv-fok"><p><b>${nxV3T("PASSED THE FILTER · PHASE 2", "PASSOU NO FILTRO · FASE 2")}</b> ${nxV3T("Under observation, not a buy signal: the server analyses it in full again before it gets a place on the list.", "Em observação, não é sinal de compra: o servidor faz a análise completa de novo antes de ele ter um lugar na lista.")}</p></div>`;
  return q ? `<div class="nxdv-file"><p><b>${q.no ? nxV3T("REJECTED IN THE SCAN", "REPROVADO NO SCAN") : nxV3T("OUTSIDE THE FILTER", "FORA DO FILTRO")}</b> ${_(q.why.join(" · "))}</p></div>` : "";
}
async function nxDvLoad(t, opener) {
  nxDvMStop();
  nxDv.t = t;
  nxDv.m = null;
  nxDv.sel = null;
  nxDv.opener = opener || nxDv.opener || document.activeElement;
  const el = nxDvShell(t);
  try {
    // a token of the live top 10 (t.dvl = when the server rebuilt its map): the map of the server's last scan
    const key = t.full + (t.scan ? ":s" + t.scan.at : t.dvl ? ":" + t.dvl : "");
    const url = t.scan ? "/api/scan?map=" + t.full + "&v=" + t.scan.at : t.dvl ? "/api/activity?dv=" + t.full : nxV3.devmap + t.full + ".json";
    const m = nxDv.cache[key] || await fetch(url, {headers: {Accept: "application/json"}}).then(r => {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
    if (!m || typeof m !== "object" || !m.dev) throw new Error("no map");
    nxDv.cache[key] = m;
    if (nxDv.t !== t || !nxDv.on) return;
    nxDv.m = m;
    nxDv.g = nxDvModel(m);
    nxDvRender(el);
  } catch (err) {
    if (nxDv.t !== t || !nxDv.on) return;
    el.querySelector(".nxdv-body").innerHTML = `<div class="nxdv-load err">${nxV3T("Could not load the dev map now.", "Não deu para carregar o mapa do dev agora.")}
      <button class="nx-v3-open" data-dvretry type="button">${nxV3T("TRY AGAIN", "TENTAR DE NOVO")}</button></div>`;
  }
}

function nxDvRender(el) {
  const m = nxDv.m, g = nxDv.g;
  el.querySelector(".nxdv-body").innerHTML = `<div class="nxdv-lead">${nxDvMRow()}<div class="nxdv-chips">${nxDvChips(m)}</div></div>${nxDvCases()}${nxDvScanFile() || nxDvFile()}
    <div class="nxdv-main">
      <div class="nxdv-mapw"><div class="nxdv-map"></div>${nxDvLegend()}</div>
      <aside class="nxdv-side"><div class="nxdv-card" aria-live="polite"></div>${nxDvTimeline(m, g)}
        <p class="nxdv-note">${nxV3T(`Read on ${nxDvBase() ? "Base" : "the Robinhood chain"} on ${nxDvDate(m.builtAt)}. ETH: direct transfers from ${m.win.pre} h before to ${m.win.post} h after the launch (ETH moved inside contracts, and older transfers, do not show). Token, WETH and ${nxDvUsd()}: every transfer since the launch. Side wallets: the deep check of the radar. The whole history of the wallet is on DeBank and ${nxDvExpN()}. Not a recommendation.`,
          `Lido na blockchain da ${nxDvBase() ? "Base" : "Robinhood"} em ${nxDvDate(m.builtAt)}. ETH: transferências diretas de ${m.win.pre} h antes a ${m.win.post} h depois do lançamento (ETH movido por dentro de contratos, e transferências mais antigas, não aparecem). Token, WETH e ${nxDvUsd()}: todas as transferências desde o lançamento. Carteiras laterais: a análise profunda do radar. O histórico inteiro da carteira está no DeBank e no ${nxDvExpN()}. Não é recomendação.`)}</p>
      </aside>
    </div>`;
  nxDvMap(el.querySelector(".nxdv-map"));
  nxDvCardSet();
  nxDvMTalk(m);
}

function nxDvCardSet() {
  const el = document.getElementById("nxdv"), card = el && el.querySelector(".nxdv-card");
  if (!card || !nxDv.m) return;
  const n = nxDv.sel && nxDv.g.nodes.find(x => x.a === nxDv.sel) || nxDv.sel && (nxDv.shownNodes || []).find(x => x.a === nxDv.sel);
  card.innerHTML = n ? (n.many ? nxDvManyCard(n) : nxDvDetail(n, nxDv.m)) : nxDvStory(nxDv.m, nxDv.g);
  nxDvMark();
}
function nxDvManyCard(n) {
  return `<button class="nxdv-back" data-dvback type="button">‹ ${nxV3T("BACK TO THE SUMMARY", "VOLTAR AO RESUMO")}</button>
    <h4>${nxV3T(`${n.many.length} SMALLER ADDRESSES`, `${n.many.length} ENDEREÇOS MENORES`)}</h4>
    <ul class="nxdv-evs">${n.many.map(x => `<li class="k-${nxDvEvCls(x.ev[0] || {k: ""})}" data-dvn="${_(x.a)}" tabindex="0"><span class="d">${_(nxDvRole(x))} · ${nxDvShort(x.a)}<small>${nxDvLine(x)}</small></span></li>`).join("")}</ul>`;
}
// highlight the selected bubble, its curves and its lines in the timeline
function nxDvMark() {
  const el = document.getElementById("nxdv");
  if (!el) return;
  const sel = nxDv.sel;
  const group = sel && (nxDv.shownNodes || []).find(n => n.many && n.many.some(x => x.a === sel));
  el.classList.toggle("has-sel", !!sel);
  el.querySelectorAll(".nxdv-node,.nxdv-edge").forEach(x => x.classList.toggle("sel", !!sel && (x.dataset.dvn === sel || (group && x.dataset.dvn === group.a))));
  el.querySelectorAll(".nxdv-tl li").forEach(x => x.classList.toggle("sel", !!sel && x.dataset.dvn === sel));
}
function nxDvSelect(a, fromList) {
  nxDv.sel = a === "dev" || a === nxDv.sel && !fromList ? null : a;
  nxDvCardSet();
  const el = document.getElementById("nxdv");
  if (nxDv.sel && el) {
    const li = el.querySelector(`.nxdv-tl li.sel`);
    li && !fromList && li.scrollIntoView({block: "nearest", behavior: "smooth"});
    const card = el.querySelector(".nxdv-card");
    if (fromList && card) card.scrollIntoView({block: "nearest", behavior: "smooth"});
  }
}

function nxDvClick(e) {
  e.stopPropagation();                     // the page under the map does not see these clicks
  const tg = e.target;
  if (tg.closest("a")) return;
  if (tg.closest("[data-dvx]")) return nxDvClose();
  const cp = tg.closest("[data-dvcopy]");
  if (cp) {
    navigator.clipboard && navigator.clipboard.writeText(cp.dataset.dvcopy).then(() => {
      cp.classList.add("ok");
      cp.textContent = "✓";
      setTimeout(() => { cp.classList.remove("ok"); cp.textContent = "⧉"; }, 1400);
    }, () => {});
    return;
  }
  if (tg.closest("[data-dvretry]")) return nxDv.t && nxDvLoad(nxDv.t, nxDv.opener);
  if (tg.closest("[data-dvhome]")) return nxDv.home && nxDvLoad(nxDv.home, nxDv.opener);
  const cs = tg.closest("[data-dvcase]");
  if (cs) return nxDvOpenCase(cs.dataset.dvcase);
  if (tg.closest("[data-dvmvo]")) return nxDvMVoice();
  if (tg.closest("[data-dvmagain]")) return nxDv.m && nxDvMTalk(nxDv.m, 1);
  if (tg.closest("[data-dvback]")) { nxDv.sel = null; return nxDvCardSet(); }
  const n = tg.closest("[data-dvn]");
  if (n) nxDvSelect(n.dataset.dvn, !!n.closest(".nxdv-side"));
}
function nxDvKey(e) {
  if ((e.key === "Enter" || e.key === " ") && e.target.matches("[data-dvn]")) {
    e.preventDefault();
    nxDvSelect(e.target.dataset.dvn, !!e.target.closest(".nxdv-side"));
  }
  if (e.key === "Tab") {                    // keep the focus inside the map while it is open
    const f = [...document.querySelectorAll("#nxdv .nxdv-box :is(a,button,[tabindex='0'])")].filter(x => x.getClientRects().length);
    if (!f.length) return;
    if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
    else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
  }
}
function nxDvHover(e) {
  const el = document.getElementById("nxdv"), tip = el && el.querySelector(".nxdv-tip");
  if (!tip) return;
  const g = e.target.closest && e.target.closest(".nxdv-map [data-dvn]");
  const on = (e.type === "pointerover" || e.type === "focusin") && g;
  el.querySelectorAll(".nxdv-map .hov").forEach(x => x.classList.remove("hov"));
  if (!on || (e.pointerType && e.pointerType !== "mouse")) { tip.classList.remove("on"); return; }
  const a = g.dataset.dvn;
  el.querySelectorAll(`.nxdv-map [data-dvn="${CSS.escape(a)}"]`).forEach(x => x.classList.add("hov"));
  const n = a === "dev" ? null : (nxDv.shownNodes || []).find(x => x.a === a);
  tip.innerHTML = n ? `<b>${_(nxDvRole(n))}</b><span>${n.many ? "" : _(nxDvShort(n.a))}</span><em>${_(n.many ? nxV3T(`${n.many.length} addresses`, `${n.many.length} endereços`) : nxDvLine(n, 1))}</em>`
    : `<b>DEV · ${_(nxDv.t.sym)}</b><span>${_(nxDvShort(nxDv.m.dev))}</span><em>${nxV3T("click for the summary", "clique para o resumo")}</em>`;
  const box = el.querySelector(".nxdv-map").getBoundingClientRect(), r = g.querySelector(".sph").getBoundingClientRect();
  tip.style.left = Math.max(6, Math.min(box.width - 236, r.left - box.left + r.width / 2 - 115)) + "px";
  tip.style.top = Math.max(6, r.top - box.top - 64) + "px";
  tip.classList.add("on");
}

function nxDvClose() {
  const el = document.getElementById("nxdv");
  if (!el || !nxDv.on) return;
  nxDv.on = false;
  nxDvMStop();
  el.classList.remove("on");
  document.documentElement.classList.remove("nxdv-lock");
  setTimeout(() => { if (!nxDv.on) el.innerHTML = ""; }, 260);
  const back = nxDv.opener;
  nxDv.opener = null;
  back && back.isConnected && back.focus && back.focus({preventScroll: true});
}

document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("[data-dv]");
  if (!b) return;
  e.preventDefault();
  e.stopPropagation();                     // inside a clickable row (radar, TOP TOKENS) only the map opens
  nxDvOpen(b.dataset.dv, b);
}, true);
addEventListener("keydown", e => {
  if (nxDv.on && e.key === "Escape") {
    e.preventDefault();
    e.stopImmediatePropagation();
    nxDv.sel ? (nxDv.sel = null, nxDvCardSet()) : nxDvClose();
  }
}, true);
addEventListener("resize", () => {
  if (!nxDv.on || !nxDv.m) return;
  clearTimeout(nxDv.rs);
  nxDv.rs = setTimeout(() => {
    const box = document.querySelector("#nxdv .nxdv-map");
    box && (box.classList.remove("in"), nxDvMap(box));
  }, 160);
});
