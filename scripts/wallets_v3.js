// NEXORA V3 map (carteiras_v3): scored Robinhood wallets, low-cap token radar and live wallet activity.
// Data only: fills the existing map, panels and tables. Nothing here is approved or a buy signal.
// Sigilo do método (Fase V): mostra fatos on-chain (operações, resultado, valores), nunca pesos ou cortes.

const nxV3Pos = {data: null, pending: null, failed: false};
const nxV3Act = {data: null, attempted: false, pending: false, timer: 0};

function nxV3T(en, pt) { return nxResearchText(en, pt); }

function nxV3Num(value, digits = 0) {
  return Number.isFinite(value) ? new Intl.NumberFormat(nxV3T("en-US", "pt-BR"), {maximumFractionDigits: digits}).format(value) : "—";
}

function nxV3Usd(value) {
  if (!Number.isFinite(value)) return "—";
  const abs = Math.abs(value);
  const opts = abs >= 1e6 ? {notation: "compact", maximumFractionDigits: 2} : abs >= 1e4 ? {notation: "compact", maximumFractionDigits: 1}
    : {maximumFractionDigits: abs >= 100 ? 0 : 2};
  return new Intl.NumberFormat(nxV3T("en-US", "pt-BR"), {style: "currency", currency: "USD", ...opts}).format(value);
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
  NEW: ["JUST LAUNCHED", "RECÉM-LANÇADO"], CURVE: ["ON LAUNCHPAD", "NO LAUNCHPAD"], GRADUATED: ["GRADUATED", "GRADUOU"],
  VOLUME: ["STRONG VOLUME", "VOLUME FORTE"], SUPPORT: ["AT SUPPORT", "NO SUPORTE"],
};
const nxV3Reasons = {
  HONEYPOT_CHECKS_MISSING: ["honeypot checks pending", "verificações de honeypot pendentes"],
  INDEPENDENCE_NOT_VERIFIED: ["buyer independence not verified", "independência dos compradores não verificada"],
  NO_BUYS_LAST_60_MIN: ["no buys in the last hour", "sem compras na última hora"],
  LIQUIDITY_BELOW_MIN: ["liquidity too low", "liquidez baixa demais"],
  LIQUIDITY_TO_VALUATION_LOW: ["liquidity low for its value", "liquidez baixa para o valor"],
  DRAWDOWN_ABOVE_MAX: ["deep fall from the top", "queda forte desde o topo"],
  RAPID_DROP: ["fast drop", "queda rápida"],
  HONEYPOT_HOLD_OPEN: ["open honeypot hold", "bloqueio de honeypot em aberto"],
};

function nxV3CatTags(token) {
  return (token.cats || []).filter(c => nxV3Cats[c]).map(c =>
    `<span class="nx-v3-cat" data-cat="${c}">${nxV3T(...nxV3Cats[c])}</span>`).join("") || "—";
}

function nxV3Status(token) {
  if (token.status === "REJECTED") return nxV3T("REJECTED", "REPROVADO");
  if (token.status === "QUARANTINE") return nxV3T("QUARANTINE", "QUARENTENA");
  return nxV3T("NOT REVIEWED", "SEM REVISÃO");
}

// Mandy: what is known about a token on the map (snapshot facts, never a buy signal).
function nxV3TokenSummary(token) {
  const where = token.rel ? nxV3T(`${token.sym} is #${token.rel} on the low-cap radar`, `${token.sym} está em #${token.rel} no radar de baixo valor`)
    : nxV3T(`${token.sym} is on the map`, `${token.sym} está no mapa`);
  const value = token.fdv ?? token.mcap;
  const facts = [
    Number.isFinite(value) ? "FDV " + nxV3Usd(value) : null,
    Number.isFinite(token.liq) && token.liq > 0 ? nxV3T("liquidity ", "liquidez ") + nxV3Usd(token.liq) : null,
    Number.isFinite(token.vol24) ? nxV3T("24h volume ", "volume em 24h ") + nxV3Usd(token.vol24) : null,
  ].filter(Boolean).join(", ");
  const n = token.e.length;
  const linked = nxV3T(`${n} watched ${n === 1 ? "wallet" : "wallets"} traded it`, `${n} ${n === 1 ? "carteira vigiada negociou" : "carteiras vigiadas negociaram"}`);
  return where + (facts ? ": " + facts : "") + ". " + linked + ". " +
    nxV3T(`Status: ${nxV3Status(token)}. Not approved and not a buy signal.`, `Situação: ${nxV3Status(token)}. Não está aprovado e não é sinal de compra.`);
}

function nxV3TopRadar(count) {
  return te.filter(t => t.rel).sort((a, b) => a.rel - b.rel).slice(0, count).map(t => t.sym);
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
function nxV3LoadPositions() {
  if (!nxV3 || nxV3Pos.data || nxV3Pos.pending || nxV3Pos.failed) return;
  nxV3Pos.pending = fetch(nxV3.detail, {headers: {Accept: "application/json"}})
    .then(r => r.ok ? r.json() : Promise.reject(Error("positions unavailable")))
    .then(d => { nxV3Pos.data = d; })
    .catch(() => { nxV3Pos.failed = true; })
    .finally(() => { nxV3Pos.pending = null; if (ut.view === "wallet") nxResearchSections(); });
}

function nxV3WalletLabel(wallet) {
  return `#${wallet.rank} · ${wallet.s.toFixed(1)}`;
}

function nxV3WalletSummary(wallet) {
  const wr = Number.isFinite(wallet.wr) ? nxV3Pct(wallet.wr) : "—";
  return nxV3T(
    `Wallet ${wallet.a}, number ${wallet.rank} on Robinhood Chain. NEXORA Score ${wallet.s.toFixed(1)}. ` +
      `${wallet.closed} closed positions in 30 days, ${wr} in profit, realized result ${nxV3Pnl(wallet.rpnl)}.`,
    `Carteira ${wallet.a}, número ${wallet.rank} na Robinhood Chain. NEXORA Score ${wallet.s.toFixed(1)}. ` +
      `${wallet.closed} posições fechadas em 30 dias, ${wr} no lucro, resultado realizado ${nxV3Pnl(wallet.rpnl)}.`
  );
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
      <div>${nxV3T("LAST TRADE", "ÚLTIMA OPERAÇÃO")}<span>${nxV3Ago(item.lastAt)}</span></div>
      <em>${nxV3T("WATCHLIST · NOT APPROVED", "EM OBSERVAÇÃO · NÃO APROVADA")}</em>`;
  }
  return `<h5>${_(item.sym)}</h5><div>Robinhood Chain</div>
    <div>${nxV3T("VALUE (FDV)", "VALOR (FDV)")}<span>${nxV3Usd(nxV3Value(item))}</span></div>
    <div>${nxV3T("LIQUIDITY", "LIQUIDEZ")}<span>${nxV3Usd(item.liq || null)}</span></div>
    <div>${nxV3T("24H VOLUME", "VOLUME 24H")}<span>${nxV3Usd(item.vol24)}</span></div>
    <div>${nxV3T("AGE", "IDADE")}<span>${nxV3Age(item.born)}</span></div>
    <div>${nxV3T("LINKED WALLETS", "CARTEIRAS LIGADAS")}<span>${item.e.length}</span></div>
    <div>${nxV3T("DEX SCREENER PRICE", "PREÇO DEX SCREENER")}<span>${nxMarketSlot(item, "priceUsd")}</span></div>
    <em>${item.rel ? "RADAR #" + item.rel + " · " : ""}${nxV3Status(item)}</em>`;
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
      ${st(nxV3T("NETWORK", "REDE"), nxResearchWalletTag(w))}
      ${st(nxV3T("TOKENS TRADED · 30D", "TOKENS NEGOCIADOS · 30D"), w.npos)}
      ${st(nxV3T("CLOSED POSITIONS", "POSIÇÕES FECHADAS"), w.closed)}
      ${st(nxV3T("IN PROFIT", "NO LUCRO"), nxV3Pct(w.wr))}
      ${st(nxV3T("2× OR MORE", "2× OU MAIS"), w.x2)}
      ${st(nxV3T("REALIZED RESULT", "RESULTADO REALIZADO"), nxV3Pnl(w.rpnl))}
      ${st(nxV3T("HOLDING NOW", "SEGURANDO AGORA"), nxV3Usd(w.openUsd))}
      ${st(nxV3T("TRADES · 24H / 7D", "OPERAÇÕES · 24H / 7D"), w.t24 + " / " + w.t7)}
      ${st(nxV3T("LAST TRADE", "ÚLTIMA OPERAÇÃO"), nxV3Ago(w.lastAt))}
      ${w.sync ? `<p class="note nx-v3-warn">⚠ ${nxV3T("Entered the same tokens in the same block as other wallets. Watch for coordination.",
        "Entrou nos mesmos tokens no mesmo bloco que outras carteiras. Atenção a coordenação.")}</p>` : ""}
      <p class="note">${nxV3T("Watchlist, not approved: buyer independence can't be verified from public data. Result after fees and gas.",
        "Em observação, não aprovada: a independência não dá para confirmar com dados públicos. Resultado depois de taxas e gás.")}</p>`;
  }
  if (ut.view === "token") {
    const t = se[ut.id];
    return `<h3>${t.rel ? "RADAR · #" + t.rel : nxV3T("TOKEN IN WATCHED WALLETS", "TOKEN DAS CARTEIRAS VIGIADAS")}</h3>
      ${st("STATUS", nxV3Status(t), 1)}
      ${st(nxV3T("MOMENT", "MOMENTO"), nxV3CatTags(t))}
      ${st(nxV3T("LINKED WALLETS", "CARTEIRAS LIGADAS"), t.e.length)}
      ${st(nxV3T("HOLDING NOW", "SEGURANDO AGORA"), t.e.filter(e => e.rc > .5).length)}
      ${st(nxV3T("AGE", "IDADE"), nxV3Age(t.born))}
      ${st(nxV3T("BUYS / SELLS · 1H", "COMPRAS / VENDAS · 1H"), nxV3Num(t.buys1) + " / " + nxV3Num(t.sells1))}
      ${Number.isFinite(t.dd) ? st(nxV3T("BELOW 72H TOP", "ABAIXO DO TOPO DE 72H"), nxV3Num(t.dd, 1) + "%") : ""}
      ${nxV3Warnings(t)}
      <p class="note">${nxV3T("Observation only: not approved and not a buy signal.", "Só observação: não aprovado e não é sinal de compra.")}</p>
      ${nxMarketPanel(t)}`;
  }
  const radar = te.filter(t => t.rel).length;
  return `<h3>${nxV3T("NEXORA RADAR", "RADAR NEXORA")}</h3>
    ${st(nxV3T("WALLETS ON THE MAP", "CARTEIRAS NO MAPA"), ee.length, 1)}
    ${st(nxV3T("WALLETS CHECKED", "CARTEIRAS ANALISADAS"), nxV3Num(nxV3.universe))}
    ${st(nxV3T("TAKEN OUT", "RETIRADAS"), nxV3Num(nxV3.rejected))}
    ${st(nxV3T("TOKENS ON THE MAP", "TOKENS NO MAPA"), te.length)}
    ${st(nxV3T("ON THE RADAR", "NO RADAR"), radar)}
    ${st(nxV3T("LINKS", "LIGAÇÕES"), nxV3Num(ne.length))}
    ${st(nxV3T("SCORES FROM", "NOTAS DE"), nxResearchTime(Date.parse(nxV3.scoresAt) / 1000))}
    ${st(nxV3T("LIVE ACTIVITY", "ATIVIDADE AO VIVO"), `<span data-nx-v3-feed-status>${nxV3FeedStatus()}</span>`)}
    <p class="note">${nxV3T("No token is approved: the radar is a watchlist, not a recommendation.",
      "Nenhum token está aprovado: o radar é observação, não recomendação.")}</p>`;
}

// ---- sections under the map
function nxV3PositionsTable(wallet) {
  const rows = nxV3Pos.data?.[wallet.id];
  if (!rows) {
    if (nxV3Pos.failed) return `<p class="note">${nxV3T("Couldn't load the trades now. Try again later.", "Não deu para carregar as operações agora. Tente de novo mais tarde.")}</p>`;
    nxV3LoadPositions();
    return `<p class="note">${nxV3T("Loading trades…", "Carregando operações…")}</p>`;
  }
  const explorer = "https://robinhoodchain.blockscout.com/tx/";
  const body = rows.map(([tid, address, sym, buys, sells, buyUsd, sellUsd, multiple, realized, openUsd, firstAt, lastAt, firstTx, lastTx, closed]) => {
    const token = tid && se[tid];
    const name = token ? `<button data-open="t:${tid}" data-nav type="button">${_(sym)} ↗</button>`
      : `<a href="https://dexscreener.com/robinhood/${address}" target="_blank" rel="noopener noreferrer">${_(sym)} ↗</a>`;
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
    [nxV3T("TRANSACTIONS", "TRANSAÇÕES")]], body);
}

function nxV3RadarTable(limit) {
  const list = te.filter(t => t.rel).sort((a, b) => a.rel - b.rel).slice(0, limit);
  if (!list.length) return `<p class="note">${nxV3T("No token on the radar right now.", "Nenhum token no radar agora.")}</p>`;
  return `<div class="nx-v3-radar">${list.map(t => `<div class="nx-v3-rt" data-hl="${t.id}">
      <div class="nx-v3-rh"><b>#${t.rel} ${_(t.sym)}</b><span>${nxV3CatTags(t)}</span></div>
      <div class="nx-v3-rs"><span>FDV <b>${nxV3Usd(nxV3Value(t))}</b></span><span>${nxV3T("LIQ.", "LIQ.")} <b>${nxV3Usd(t.liq || null)}</b></span>
        <span>${nxV3T("VOL 24H", "VOL 24H")} <b>${nxV3Usd(t.vol24)}</b></span><span>${nxV3T("WALLETS", "CARTEIRAS")} <b>${t.e.length}</b></span>
        <span>${nxV3T("AGE", "IDADE")} <b>${nxV3Age(t.born)}</b></span></div>
      <button class="nx-v3-open" data-open="t:${t.id}" data-nav type="button">${nxV3T("OPEN GALAXY ›", "ABRIR GALÁXIA ›")}</button>
    </div>`).join("")}</div>
    <p class="note">${nxV3T("Tokens under observation, ordered by relevance to the watched wallets. Not approved, not a recommendation.",
      "Tokens em observação, pela relevância para as carteiras vigiadas. Não aprovados, não é recomendação.")}</p>`;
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
        <td>${ev.at ? nxV3Ago(ev.at) : "—"}</td><td class="n">${nxV3Usd(ev.usd)}</td><td>${state}</td></tr>`;
    }).join("");
    sections.innerHTML = it(nxV3T("WATCHED WALLETS IN THIS TOKEN", "CARTEIRAS VIGIADAS NESTE TOKEN"),
      `<p class="note"><a href="${t.dex}" target="_blank" rel="noopener noreferrer">${t.full} · DEX Screener ↗</a></p>` +
      (body ? ot([[nxV3T("WALLET", "CARTEIRA")], ["NEXORA SCORE", "n"], [nxV3T("FIRST BUY", "1ª COMPRA")], [nxV3T("BOUGHT", "COMPROU"), "n"],
        [nxV3T("NOW", "AGORA")]], body) : `<p class="note">${nxV3T("No watched wallet traded it yet.", "Nenhuma carteira vigiada negociou ainda.")}</p>`)) +
      it(nxV3T("LIVE · WATCHED WALLETS TRADING IT", "AO VIVO · CARTEIRAS VIGIADAS NEGOCIANDO"), `<div data-nx-v3-feed-token="${_(t.full)}">${nxV3Feed(null, t.full)}</div>`);
    nxV3Tags();
    nxV3Poll();
    return;
  }
  const radar = it(nxV3T("RADAR · LOW-CAP TOKENS", "RADAR · TOKENS DE BAIXO VALOR"), nxV3RadarTable(10), "half r");
  const feed = it(nxV3T("LIVE · WATCHED WALLETS", "AO VIVO · CARTEIRAS VIGIADAS"), `<div data-nx-v3-feed>${nxV3Feed()}</div>`);
  if (ut.view === "tokens") {
    const list = te.slice().sort((a, b) => (a.rel ? a.rel : 1e4 - a.e.length) - (b.rel ? b.rel : 1e4 - b.e.length));
    const body = list.map(t => `<tr data-open="t:${t.id}" data-hl="${t.id}" data-nav tabindex="0">
      <td>${t.rel ? "#" + t.rel + " " : ""}${_(t.sym)}</td><td>${nxV3CatTags(t)}</td><td class="n">${t.e.length}</td>
      <td class="n">${nxMarketSlot(t, "fdv")}</td><td class="n">${nxMarketSlot(t, "liquidityUsd")}</td><td class="n">${nxMarketSlot(t, "volume24h")}</td>
      <td>${nxV3Age(t.born)}</td><td>${nxV3Status(t)}</td></tr>`).join("");
    sections.innerHTML = it(nxV3T("TOKENS ON THE MAP", "TOKENS NO MAPA"),
      `<p class="note">${nxV3T("Radar first, then the tokens the watched wallets trade. Quotes: DEX Screener, refreshed every 10 s.",
        "Primeiro o radar, depois os tokens que as carteiras vigiadas negociam. Cotações: DEX Screener, a cada 10 s.")}</p>` +
      ot([["TOKEN"], [nxV3T("MOMENT", "MOMENTO")], [nxV3T("WALLETS", "CARTEIRAS"), "n"], ["FDV", "n"], [nxV3T("LIQUIDITY", "LIQUIDEZ"), "n"],
        [nxV3T("24H VOLUME", "VOLUME 24H"), "n"], [nxV3T("AGE", "IDADE")], ["STATUS"]], body), "half") + radar + feed;
    nxV3Tags();
    nxV3Poll();
    return;
  }
  const body = ee.map(w => `<tr data-open="w:${w.id}" data-hl="${w.id}" data-nav tabindex="0">
    <td>#${w.rank} · ${w.a}</td><td class="n">${w.closed}</td><td class="n">${nxV3Pct(w.wr)}</td><td class="n">${nxV3Pnl(w.rpnl)}</td>
    <td>${nxV3Ago(w.lastAt)}</td><td class="n">${w.s.toFixed(1)}</td></tr>`).join("");
  sections.innerHTML = it(nxV3T("WALLETS UNDER WATCH", "CARTEIRAS VIGIADAS"),
    `<p class="note">${nxV3T(`${ee.length} of ${nxV3Num(nxV3.universe)} Robinhood wallets checked over 30 days. Bots, contracts, coordinated groups and losing wallets were taken out.`,
      `${ee.length} de ${nxV3Num(nxV3.universe)} carteiras da Robinhood analisadas em 30 dias. Robôs, contratos, grupos coordenados e carteiras no prejuízo ficaram de fora.`)}</p>` +
    ot([[nxV3T("WALLET", "CARTEIRA")], [nxV3T("CLOSED", "FECHADAS"), "n"], [nxV3T("IN PROFIT", "NO LUCRO"), "n"], [nxV3T("REALIZED", "REALIZADO"), "n"],
      [nxV3T("LAST TRADE", "ÚLTIMA OPERAÇÃO")], ["NEXORA SCORE", "n"]], body));
  sections.innerHTML = radar.replace('class="sec in half r"', 'class="sec in"') + feed + sections.innerHTML;
  nxV3Tags();
  nxV3Poll();
}

// The live sections say so in their tag (the helper prints the snapshot tag on every section).
function nxV3Tags() {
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
  const conv = !wallet && !token ? (d.convergence || []).filter(c => c.buyers >= 2).slice(0, 6) : [];
  const head = conv.length ? `<div class="nx-v3-conv">${conv.map(c => {
    const t = byTok[c.token];
    const name = t ? `<button data-open="t:${t.id}" data-nav type="button">${_(t.sym)} ↗</button>`
      : `<a href="https://dexscreener.com/robinhood/${c.token}" target="_blank" rel="noopener noreferrer">$${_(c.symbol)} ↗</a>`;
    return `<span>${name} <b>${c.buyers}</b> ${nxV3T("wallets buying · 6h", "carteiras comprando · 6h")}</span>`;
  }).join("")}</div>` : "";
  if (!events.length) return head + `<p class="note">${nxV3T("No trades by the watched wallets in the last 48 hours.", "Nenhuma operação das carteiras vigiadas nas últimas 48 horas.")}</p>`;
  const rows = events.slice(0, wallet || token ? 25 : 40).map(e => {
    const w = byAddr[e.wallet], t = byTok[e.token], m = d.market?.[e.token] || {};
    const name = t ? `<button data-open="t:${t.id}" data-nav type="button">${_(t.sym)}</button>`
      : `<a href="${m.url || "https://dexscreener.com/robinhood/" + e.token}" target="_blank" rel="noopener noreferrer">$${_(e.symbol)} ↗</a>`;
    const side = e.side === "buy" ? `<span class="nx-v3-buy">${nxV3T("BUY", "COMPRA")}${e.firstBuy ? " · " + nxV3T("NEW", "NOVA") : ""}</span>`
      : `<span class="nx-v3-sell">${nxV3T("SELL", "VENDA")}</span>`;
    return `<tr><td>${nxV3Ago(e.at)}</td><td><button data-open="w:${w.id}" data-nav type="button">#${w.rank} · ${w.a}</button></td>
      <td>${side}</td><td>${name}</td><td class="n">${nxV3Usd(e.usd)}</td><td class="n">${nxV3Usd(Number.isFinite(m.fdv) ? m.fdv : m.mcap)}</td>
      <td><a href="https://robinhoodchain.blockscout.com/tx/${e.tx}" target="_blank" rel="noopener noreferrer">TX ↗</a></td></tr>`;
  }).join("");
  return head + ot([[nxV3T("WHEN", "QUANDO")], [nxV3T("WALLET", "CARTEIRA")], [nxV3T("SIDE", "LADO")], ["TOKEN"], ["US$", "n"], ["FDV", "n"], ["TX"]], rows) +
    `<p class="note">${nxV3T("Swaps signed by the watched wallets, read from the chain every minute. Observation only, not a buy signal.",
      "Trocas assinadas pelas carteiras vigiadas, lidas da blockchain a cada minuto. Só observação, não é sinal de compra.")}</p>`;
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
    nxV3RenderFeed();
    if (!document.hidden) nxV3Act.timer = setTimeout(nxV3Poll, 30000);
  }
}
document.addEventListener("visibilitychange", () => { if (nxV3 && !document.hidden) nxV3Poll(); });

// ---- Mandy (fixed answers; voice falls back to the short recorded line)
function nxV3TopTokensContext(ct) {
  const list = te.filter(t => t.rel).sort((a, b) => a.rel - b.rel).slice(0, 5);
  return ct("RADAR", nxV3T("UNDER OBSERVATION", "EM OBSERVAÇÃO")) +
    (list.length ? `<div class="nx-wallet-list">${list.map(t => `<div class="nx-wallet-row"><span><strong>#${t.rel} · ${_(t.sym)}</strong>
      <small>FDV ${nxV3Usd(nxV3Value(t))} · ${t.e.length} ${nxV3T("wallets", "carteiras")}</small></span><span>${nxV3Status(t)}</span></div>`).join("")}</div>` : "") +
    `<p class="note">${nxV3T("Not approved, not a recommendation.", "Não aprovados, não é recomendação.")}</p>`;
}

// The Portuguese pack arrives after the first render: draw the panel and the sections again in the new language.
if (nxV3) new MutationObserver(() => {
  try { const side = X("#side"); if (side) side.innerHTML = q(); nxResearchSections(); } catch {}
}).observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});
