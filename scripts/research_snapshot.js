const nxResearchAt = __OBSERVED_AT__;
const nxV3 = __V3__;

function nxResearchText(en, pt) {
  return document.documentElement.lang.toLowerCase().startsWith("pt") ? pt : en;
}

function nxResearchNetworkLegend() {
  return nxResearchText("BLUE = BASE · GREEN = ROBINHOOD", "AZUL = BASE · VERDE = ROBINHOOD");
}

function nxResearchTime(seconds) {
  const date = seconds ? new Date(seconds * 1000) : new Date(nxResearchAt);
  return date.toLocaleString(nxResearchText("en-GB", "pt-BR"), {
    dateStyle: "short", timeStyle: "short", timeZone: "UTC",
  }) + " UTC";
}

function nxResearchState() {
  return nxResearchText("UNDER OBSERVATION", "EM OBSERVAÇÃO");
}

function nxResearchScore() {
  return nxResearchText("PENDING REVIEW", "EM ANÁLISE");
}

function nxResearchPerformance(item) {
  if (item.v3 && item.rank) return item.s.toFixed(1);
  return Number.isFinite(item.performanceScore) ? `${item.performanceScore}/100` : nxResearchScore();
}

function nxResearchPerformanceLabel(wallet = false) {
  if (nxV3 && wallet) return "NEXORA SCORE";
  return wallet ? nxResearchText("PAIRED TRADE SCORE", "NOTA DE OPERAÇÕES PAREADAS")
    : nxResearchText("PERFORMANCE SCORE", "NOTA DE DESEMPENHO");
}

function nxResearchWalletSummary(wallet) {
  if (wallet.v3) return nxV3WalletSummary(wallet);
  const score = nxResearchPerformance(wallet);
  return nxResearchText(
    `Wallet ${wallet.a} on ${wallet.cat}. Paired trade score ${score}.`,
    `Carteira ${wallet.a} na rede ${wallet.cat}. Nota de operações pareadas ${score}.`
  );
}

function nxResearchWalletList(wallets) {
  if (!wallets.length) return `<p class="note">${nxResearchText(
    "There are no wallets in this historical view.", "Nenhuma carteira neste recorte histórico."
  )}</p>`;
  return `<div class="nx-wallet-list" role="group" aria-label="${nxResearchText("Historical wallets", "Carteiras históricas")}">${wallets.map(wallet =>
    `<button class="nx-wallet-row" type="button" data-nx-research-wallet="${_(wallet.id)}">
      <span><strong>#${ee.indexOf(wallet) + 1} · ${_(wallet.a)}</strong><small>${_(wallet.cat)}</small></span>
      <span>${nxResearchPerformance(wallet)}</span>
    </button>`
  ).join("")}</div>`;
}

function nxResearchWalletComparison(wallets) {
  return `<div class="nx-wallet-comparison">${wallets.map(wallet => `<button class="nx-wallet-row" type="button"
    data-nx-research-wallet="${_(wallet.id)}"><span><strong>#${ee.indexOf(wallet) + 1} · ${_(wallet.a)}</strong>
    <small>${_(wallet.cat)} · ${wallet.v3 ? nxResearchText("Closed", "Fechadas") + " " + wallet.closed + " · " + nxV3Pnl(wallet.rpnl)
      : nxResearchText("Verified buys", "Compras verificadas") + " " + wallet.evidence.length}</small></span>
    <span>${nxResearchPerformance(wallet)}</span></button>`).join("")}</div>`;
}

function nxResearchWalletHistory(turn, context) {
  if (context.destination) {
    const prompt = document.createElement("div");
    prompt.innerHTML = nxResearchNavigationButtons(context.destination);
    turn.insertBefore(prompt.firstElementChild, turn.querySelector(".mt-code"));
    return;
  }
  if (!["wallets", "wallet", "compare_wallets"].includes(context.k) || turn.querySelector(".nx-wallet-history")) return;
  const card = document.createElement("div");
  card.className = "nx-wallet-history";
  if (context.k === "wallets") {
    card.innerHTML = nxResearchWalletList(context.wallets ?? ee);
  } else if (context.k === "compare_wallets") {
    card.innerHTML = nxResearchWalletComparison(context.wallets);
  } else {
    const wallet = context.w;
    card.innerHTML = `<strong>${_(wallet.cat)}</strong>
      <code>${_(wallet.full)}</code>
      <span>${nxResearchPerformanceLabel(true)} <strong>${nxResearchPerformance(wallet)}</strong></span>`;
  }
  turn.insertBefore(card, turn.querySelector(".mt-code"));
}

document.addEventListener("click", event => {
  const choice = event.target.closest("[data-nx-navigation-choice]");
  if (choice) {
    const controls = choice.closest(".nx-navigation-choice");
    nxResearchConfirmNavigation(controls.dataset.destination, choice.dataset.nxNavigationChoice === "yes");
    return;
  }
  const row = event.target.closest("[data-nx-research-wallet]");
  if (row && Ht.open) {
    const position = ee.indexOf(ae[row.dataset.nxResearchWallet]);
    if (position >= 0) Ht.send(nxResearchText("Show wallet #", "Mostra a carteira #") + (position + 1));
  }
});

const nxResearchDestinations = {
  wallets: {
    label: ["the wallet map", "o mapa de carteiras"],
    open: () => B("wallets", false),
  },
  tokens: {
    label: nxV3 ? ["the token radar", "o radar de tokens"] : ["the historical token map", "o mapa histórico de tokens"],
    open: () => B("tokens", false),
  },
  roadmap: {
    label: ["the Roadmap", "o Roadmap"],
    open: () => nxrtOpen(),
  },
  cabals: {
    label: ["Cabals", "o Cabals"],
    open: () => nxcbOpen(),
  },
  files: {
    label: ["Mandy Files", "o Mandy Files"],
    open: () => typeof nxMfOpen === "function" && nxMfOpen(),
  },
  fomo: {
    label: ["the FOMO card", "o cartão da Mandy no FOMO"],
    open: () => nxFomo(),
  },
  radio: {
    label: ["NEXORA FM", "a NEXORA FM"],
    open: () => nxfmOpen(),
  },
};

function nxResearchNavigationButtons(destination) {
  return `<div class="nx-navigation-choice" data-destination="${_(destination)}" role="group"
    aria-label="${nxResearchText("Confirm navigation", "Confirmar navegação")}">
    <button type="button" data-nx-navigation-choice="yes">${nxResearchText("Yes", "Sim")}</button>
    <button type="button" data-nx-navigation-choice="no">${nxResearchText("No", "Não")}</button>
  </div>`;
}

function nxResearchConfirmNavigation(destination, confirmed, typed = false) {
  if (!Object.hasOwn(nxResearchDestinations, destination)) return false;
  document.querySelectorAll(`.nx-navigation-choice[data-destination="${destination}"]`).forEach(choice => choice.remove());
  if (Ht.lastCtx?.destination === destination) Ht.lastCtx.destination = null;
  if (!Ht.open) nxResearchChips();
  if (!confirmed) {
    if (Ht.open && !typed) {
      X("#mtin")?.focus({ preventScroll: true });
    } else {
      nxMandyWrite(nxResearchText("All right. What else would you like to explore?",
        "Tudo bem. O que mais você quer explorar?"), false);
    }
    return true;
  }
  if (Ht.open) {
    Ht.hide();
    setTimeout(nxResearchDestinations[destination].open, 450);
  } else {
    nxResearchDestinations[destination].open();
  }
  return true;
}

function nxResearchOfferNavigation(question, destination, answer = "", kind = "navigation") {
  if (!Object.hasOwn(nxResearchDestinations, destination)) return false;
  const [en, pt] = nxResearchDestinations[destination].label;
  const prompt = nxResearchText(`Would you like me to open ${en}?`, `Quer que eu abra ${pt}?`);
  const reply = answer ? `${answer} ${prompt}` : prompt;
  if (Ht.open) {
    typeof nxTMclose === "function" && nxTMclose(true);
    Ht.nextCtx = { k: kind, destination };
  } else {
    if (kind === "top_tokens") {
      B("tokens", false);
      setTimeout(() => X("[data-nx-top-empty]")?.closest("section")?.scrollIntoView({
        behavior: "smooth", block: "start"
      }), 450);
    }
    nxResearchChips(destination);
  }
  nxMandyWrite(reply);
  M(question, reply);
  return true;
}

function nxResearchSiteRequest(question) {
  const text = Fe(question);
  if (nxSecQ(text)) return false;
  if (nxV3 && nxV3Answer(question, text)) return true;
  if (nxMarketQuestion(question,text)) return true;
  if (/^(?:sim|yes|nao|no)$/.test(text)) {
    const destination = Ht.open ? Ht.lastCtx?.destination : X("#chips .nx-navigation-choice")?.dataset.destination;
    if (destination) return nxResearchConfirmNavigation(destination, text === "sim" || text === "yes", true);
  }
  if (/\b(?:melhor token|melhores tokens|top tokens?|best tokens?|latest signal|sinal atual|sinais atuais)\b/.test(text)) {
    return nxResearchOfferNavigation(question, "tokens", nxResearchNoTokens(), "top_tokens");
  }
  const request = text.match(/^(?:mandy )?(?:(?:me )?(?:mostra|mostre|abre|abra|abrir|ver|open|show)(?: me)? (?:(?:o|a|the) )?|(?:quero (?:ver|abrir) )(?:(?:o|a) )?)(roadmap|cabals|mandy files|files|fomo|nexora fm|radio|mapa de carteiras|mapa historico de tokens|wallet map|historical token map)$/);
  if (!request || /cabals|files/.test(request[1]) && typeof nxMfOpen !== "function" && typeof nxcbOpen !== "function") return false;
  const destination = {
    "nexora fm": "radio",
    "mandy files": "files",
    cabals: typeof nxcbOpen === "function" ? "cabals" : "files",      // NEXORA CABALS gave place to Mandy Files
    "mapa de carteiras": "wallets",
    "wallet map": "wallets",
    "mapa historico de tokens": "tokens",
    "historical token map": "tokens",
  }[request[1]] ?? request[1];
  return nxResearchOfferNavigation(question, destination);
}

function nxResearchWalletNumber(number) {
  return ee[Number(number) - 1];
}

function nxResearchBestWallet(wallets) {
  return wallets.reduce((best, wallet) =>
    Number.isFinite(wallet.performanceScore) && (!best || wallet.performanceScore > best.performanceScore) ? wallet : best, null);
}

function nxResearchBestWalletResult(question, wallets, voice = true) {
  const best = nxResearchBestWallet(wallets);
  if (best) {
    const intro = nxV3 ? nxResearchText("Highest NEXORA Score among the watched wallets. ", "Maior NEXORA Score entre as carteiras vigiadas. ")
      : nxResearchText("Highest available score in the historical sample. ", "Maior nota disponível no recorte histórico. ");
    return nxResearchWalletResult(question, { k: "wallet", w: best }, intro + nxResearchWalletSummary(best), voice);
  }
  const answer = wallets.length
    ? nxResearchText("The scores are still under review. Here are the wallets in the sample.",
      "As notas ainda estão em análise. Aqui estão as carteiras da amostra.")
    : nxResearchText("There are no wallets in this historical view.", "Nenhuma carteira neste recorte histórico.");
  return nxResearchWalletResult(question, { k: "wallets", wallets }, answer, voice);
}

function nxResearchWalletResult(question, context, answer, voice = true) {
  if (Ht.open) {
    typeof nxTMclose === "function" && nxTMclose(true);
    Ht.nextCtx = context;
    m(answer, voice);
  } else if (context.k === "wallet") {
    P("w", context.w.id, true, answer);
  } else if (context.k === "compare_wallets") {
    Ht.show(question);
    return true;
  } else {
    B("wallets", answer);
    setTimeout(() => X(nxV3 ? "#secs > .sec:last-child" : "#secs > .sec")?.scrollIntoView({ behavior: "smooth", block: "start" }), 450);
  }
  M(question, answer);
  return true;
}

function nxResearchCompareWallets(question, text) {
  const addresses = [...text.matchAll(/\b0x[0-9a-f]{40}\b/g)].map(match => match[0]);
  const numbers = [...text.replace(/\b0x[0-9a-f]{40}\b/g, "").matchAll(/\b\d{1,3}\b/g)].map(match => match[0]);
  const wallets = [...addresses.map(address => {
    const matches = ee.filter(wallet => wallet.full === address);
    return matches.length === 1 ? matches[0] : null;
  }), ...numbers.map(nxResearchWalletNumber)];
  if (wallets.length !== 2 || !wallets[0] || !wallets[1] || wallets[0] === wallets[1]) {
    m(nxResearchText("Which two wallets should I compare? Send their numbers in the list.",
      "Quais duas carteiras você quer comparar? Me mande os números da lista."), false);
    return true;
  }
  const [first, second] = wallets;
  const answer = nxV3 ? nxResearchText(`Here are ${first.a} and ${second.a}, with their NEXORA Scores.`,
    `Aqui estão ${first.a} e ${second.a}, com a NEXORA Score de cada uma.`) : nxResearchText(
    `Here are ${first.a} and ${second.a}, with their scores in the historical sample.`,
    `Aqui estão ${first.a} e ${second.a}, com as notas do recorte histórico.`
  );
  return nxResearchWalletResult(question, { k: "compare_wallets", wallets }, answer, false);
}

function nxResearchWalletCommand(question) {
  const text = Fe(question);
  if (nxSecQ(text) || /\b(?:tokens?|moedas?|coins?)\b/.test(text)) return false;
  const previous = Ht.open ? Ht.lastCtx : { k: ut.view, w: ae[ut.id] };
  const asksBest = /\b(?:melhor|maior (?:nota|pontuacao)|(?:nota|pontuacao) mais alta|mais bem pontuada|best|highest (?:score|scoring)|top)\b/.test(text);
  const namesWallet = /\b(?:wallets?|carteiras?)\b/.test(text);
  const followsWallet = ["wallet", "wallets", "compare_wallets"].includes(previous?.k);
  if (/\b(?:compar\w*|vs|versus|diferenca entre|difference between)\b/.test(text) &&
      (namesWallet || followsWallet || /\b0x[0-9a-f]{40}\b/.test(text))) {
    return nxResearchCompareWallets(question, text);
  }
  const asksBestOfList = followsWallet && /^(?:(?:e|entao|agora|me|mostra|mostre|show|which|qual|is|e|the|a) )*(?:melhor|best)(?: delas| one)?$/.test(text);
  const opens = /\b(?:mostra[rs]?|mostre|abre|abra|abrir|ver|veja|listar|lista|liste|exibe|exiba|exibir|show|open|display|list|see)\b/.test(text);
  const pointsToWallet = followsWallet && /\b(?:dessa|dessas|desta|dela|essa|esta|that|this)\b/.test(text);
  const asksScore = /\b(?:nota|pontuacao|score)\b/.test(text);
  const namesNumber = /\b(?:wallet|carteira|w)\s*(?:(?:numero|number)\s*)?#?\s*\d+\b/.test(text);
  if (namesNumber || /\b0x[0-9a-f]+\b/.test(text) ||
      !asksBestOfList && !(namesWallet && (opens || asksBest)) && !(pointsToWallet && (opens || asksScore))) return false;

  const network = text.match(/\b(?:na|da|no|do|em|on|from|in) (?:rede )?(base|robinhood|elysium|solana|ethereum)\b/)?.[1];
  const wallets = network ? ee.filter(wallet => wallet.net === network) : ee;
  const top = text.match(/\btop (\d{1,2}|cinco|five|dez|ten)\b/)?.[1];
  if (top && (namesWallet || followsWallet)) {
    const count = Number(top) || ({ cinco: 5, five: 5, dez: 10, ten: 10 })[top] || 1;
    const ranked = wallets.filter(wallet => Number.isFinite(wallet.performanceScore))
      .sort((a, b) => b.performanceScore - a.performanceScore).slice(0, count);
    if (!ranked.length) return nxResearchBestWalletResult(question, wallets);
    return nxResearchWalletResult(question, { k: "wallets", wallets: ranked },
      nxResearchText(`Here are the ${ranked.length} highest scored wallets in the historical sample.`,
        `Aqui estão as ${ranked.length} maiores notas do recorte histórico.`));
  }
  if (asksBest || asksBestOfList) return nxResearchBestWalletResult(question, wallets);
  const one = /\b(?:uma(?: das| dessas)? (?:carteiras?|wallets?)|(?:one|any|a) (?:of (?:the|these|those) )?wallets?)\b/.test(text);
  const asksList = !one && /\b(?:wallets|carteiras|lista|list|todas|all)\b/.test(text);
  const wallet = asksList ? null : pointsToWallet && wallets.includes(previous.w)
    ? previous.w : nxResearchBestWallet(wallets) ?? wallets[0];
  const result = wallet ? { k: "wallet", w: wallet } : { k: "wallets", wallets };
  let answer;
  if (wallet) {
    answer = nxResearchWalletSummary(wallet);
  } else if (!wallets.length) {
    answer = nxResearchText("There are no wallets in this historical view.", "Nenhuma carteira neste recorte histórico.");
  } else {
    answer = nxResearchText(`Here are the ${wallets.length} wallets under observation.`,
      `Aqui estão as ${wallets.length} carteiras em observação.`);
  }
  return nxResearchWalletResult(question, result, answer);
}

function nxResearchModelAction(question, result) {
  if (nxV3 && nxV3ModelAction(question, result)) return true;
  if (result.action === "offer_navigation") {
    return nxResearchOfferNavigation(question, result.target, result.say);
  }
  if (result.action === "top_tokens") {
    return nxResearchOfferNavigation(question, "tokens", nxResearchNoTokens(), "top_tokens");
  }
  if (!["show_wallets", "open_wallet", "compare_wallets", "best_wallet"].includes(result.action)) return false;
  if (result.action === "best_wallet") return nxResearchBestWalletResult(question, ee, false);
  const wallet = reference => /^#?\d{1,3}$/.test(reference)
    ? nxResearchWalletNumber(reference.replace("#", "")) : /^w\d+$/.test(reference) ? ae[reference] : undefined;
  if (result.action === "show_wallets") {
    return nxResearchWalletResult(question, { k: "wallets", wallets: ee },
      nxResearchText("Here are the wallets under observation.", "Aqui estão as carteiras em observação."), false);
  }
  if (result.action === "open_wallet") {
    const match = wallet(result.target);
    if (match) {
      return nxResearchWalletResult(question, { k: "wallet", w: match }, nxResearchWalletSummary(match), false);
    }
  }
  if (result.action === "compare_wallets") {
    const first = wallet(result.target), second = wallet(result.target2);
    if (first && second && first !== second) {
      return nxResearchWalletResult(question, { k: "compare_wallets", wallets: [first, second] },
        nxResearchText("Here are both profiles from the historical sample.", "Aqui estão as duas fichas da amostra histórica."), false);
    }
  }
  m(nxResearchText("Which wallet numbers from the list should I open?",
    "Quais números da lista de carteiras você quer abrir?"), false);
  return true;
}

function nxResearchRoadmapAnswer(text) {
  if (typeof NXRTD === "undefined") return;
  const entries = NXRTD.L[nxResearchText("en", "pt")].q;
  const id = [
    "start.start", "start.menu", "start.news", "map.bubbles", "map.list", "map.zoom",
    "tokens.links", "terminal.name", "terminal.where", "data.snapshot", "data.network", "data.verify",
    "cabals.clues", "cabals.wallet", "cabals.tour", "fomo.profile", "fm.fm", "fm.station", "fm.quiet", "fm.lang",
  ].find(key => entries[key] && Fe(entries[key][0]) === text);
  return id && entries[id][1][0];
}

// Intl.NumberFormat is slow to build: one formatter per locale + options, reused
const nxNFc = {};
function nxNF(locale, opts) {
  const k = locale + JSON.stringify(opts || {});
  return nxNFc[k] || (nxNFc[k] = new Intl.NumberFormat(locale, opts));
}

function nxResearchReturn(value) {
  return Number.isFinite(value) ? nxNF(nxResearchText("en-US", "pt-BR"), {
    style: "percent", maximumFractionDigits: 2, signDisplay: "exceptZero",
  }).format(value / 100) : "—";
}

function nxResearchRiskLabel(token) {
  return token.status === "APPROVED" ? nxResearchText("OBSERVED RISK", "RISCO OBSERVADO")
    : nxResearchText("PARTIAL RISK", "RISCO PARCIAL");
}

function nxResearchRiskValue(token) {
  return token.riskScore === null ? nxResearchScore() : `${token.riskScore}/100`;
}

function nxResearchSales(wallet) {
  return wallet.evidence.filter(evidence => evidence.sale).length;
}

function nxResearchMoney(value) {
  if (!Number.isFinite(value)) return "—";
  return nxNF(nxResearchText("en-US", "pt-BR"), {
    style: "currency", currency: "USD",
  }).format(value);
}

function nxResearchWalletTag(wallet) {
  return `<span class="nx-history-tag" data-network="${wallet.net}">${_(wallet.cat)}</span>`;
}

function nxResearchMapLabel(wallet) {
  if (wallet.v3) return nxV3WalletLabel(wallet);
  const n = wallet.evidence.length;
  const network = wallet.net === "base" ? "Base" : "Robinhood";
  return `${network} · ${n} ${nxResearchText(n === 1 ? "buy" : "buys", n === 1 ? "compra" : "compras")}`;
}

function nxResearchTooltip(node) {
  if (nxV3) return nxV3Tooltip(node);
  const item = node.d;
  if (node.k === "w") {
    return `<h5>${_(item.a)}</h5><div>${nxResearchWalletTag(item)}</div>
      <div>${nxResearchText("VERIFIED BUYS", "COMPRAS VERIFICADAS")}<span>${item.evidence.length}</span></div>
      <div>${nxResearchText("OBSERVED SALES", "VENDAS OBSERVADAS")}<span>${nxResearchSales(item)}</span></div>
      <div>${nxResearchPerformanceLabel(true)}<span>${nxResearchPerformance(item)}</span></div>
      ${item.lead ? `<div>${nxResearchText("HISTORICAL LEAD", "LEAD HISTÓRICO")}<span>${nxResearchText("NOT VALIDATED", "NÃO VALIDADO")}</span></div>` : ""}
      <em>${nxResearchState()}</em>`;
  }
  return `<h5>${_(item.sym)}</h5><div>${item.chain === "base" ? "Base" : "Robinhood Chain"}</div>
    <div>${nxResearchPerformanceLabel()}<span>${nxResearchPerformance(item)}</span></div>
    <div>${nxResearchRiskLabel(item)}<span>${nxResearchRiskValue(item)}</span></div>
    <div>${nxResearchText("BUYERS IN SAMPLE", "COMPRADORES NA AMOSTRA")}<span>${item.e.length}</span></div>
    <div>${nxResearchText("DEX SCREENER PRICE","PREÇO DEX SCREENER")}<span>${nxMarketSlot(item,"priceUsd")}</span></div>
    ${item.lot ? `<div>${nxResearchText("LAST REVIEW", "ÚLTIMA REVISÃO")}<span>${nxRadarSlot(item,"reviewedAt")}</span></div>` : ""}
    <em>${item.lot ? nxRadarSlot(item,"decision") : nxResearchText("HISTORICAL TOKEN", "TOKEN HISTÓRICO")}</em>`;
}

function nxResearchNoTokens() {
  if (nxV3) {
    const top = nxV3TopRadar(5), list = top.join(", ");
    return nxResearchText("No token is approved yet. The radar shows tokens under observation, not recommendations." +
      (top.length ? ` At the top of the radar now: ${list}.` : ""),
      "Nenhum token está aprovado ainda. O radar mostra tokens em observação, não recomendações." +
      (top.length ? ` No topo do radar agora: ${list}.` : ""));
  }
  return nxResearchText(
    "No token cleared the checks for a current signal.",
    "Nenhum token passou pelas verificações para virar sinal atual."
  );
}

function nxResearchHint() {
  if (nxV3) return nxV3Hint();
  if (ut.view === "wallet") {
    return nxResearchText("These are verified historical buys by this wallet.", "Estas são compras históricas confirmadas desta wallet.");
  }
  if (ut.view === "token") {
    return nxResearchText("These wallets bought this token in the period studied.", "Estas wallets compraram este token no período analisado.");
  }
  return nxResearchText(
    "Explore the Robinhood Chain and Base wallets and their historical trades.",
    "Explore as wallets da Robinhood Chain e da Base e seus trades históricos."
  );
}

// DEX Screener quotes are a separate market layer, never a historical holding or signal.
const nxMarket = {quotes: {}, pending: false, attempted: false, timer: 0};
function nxMarketKey(token) { return token.chain + ":" + token.full.toLowerCase(); }
function nxMarketFormat(value, field) {
  if (!Number.isFinite(value)) return "—";
  const locale = nxResearchText("en-US","pt-BR");
  if (field === "priceUsd") {
    return nxNF(locale,{style:"currency",currency:"USD",maximumSignificantDigits:6}).format(value);
  }
  if (field === "change24h") return nxResearchReturn(value);
  if (field === "buys5m" || field === "sells5m") return nxNF(locale).format(value);
  return nxResearchMoney(value);
}
function nxMarketValue(token, field) {
  if (field === "volume24h" && token.v3 && nxV3VolLevel(token) === 0) return nxV3Vol(token);
  const q = nxMarket.quotes[nxMarketKey(token)];
  if (!q || !Number.isFinite(q.queriedAt) || Date.now()-q.queriedAt > 30000 || (token.pool && q.pairAddress !== token.pool)) {
    // No fresh exact-pool quote: the radar's last valid quote, visibly dated. Never a zero.
    const old = nxRadar.tokens[nxMarketKey(token)]?.lastValidQuote;
    if (old && old.pool === token.pool && Number.isFinite(Date.parse(old.quotedAt))) {
      if (field === "time") return nxResearchTime(Date.parse(old.quotedAt) / 1000) + " · " + nxResearchText("STALE", "DESATUALIZADO");
      const v = field === "change24h" ? old.change24h : old[field];
      return Number.isFinite(v) ? nxMarketFormat(v, field) : "—";
    }
    if (token.v3) return nxV3Snapshot(token, field);
    if (token.lot && field === "time" && nxMarket.attempted) return nxResearchText("NO QUOTE", "SEM COTAÇÃO");
    return nxMarket.attempted ? "—" : "…";
  }
  if (field === "time") return nxResearchTime(q.queriedAt / 1000);
  return nxMarketFormat(q[field],field);
}
// Radar decisions (hourly backend review). Data only: it fills existing text slots.
const nxRadar = {tokens: {}, engine: null, attempted: false, timer: 0, pending: false};
function nxRadarValue(token, field) {
  const r = nxRadar.tokens[nxMarketKey(token)];
  if (!r || r.pool !== token.pool) return nxRadar.attempted ? (field === "decision" ? nxResearchState() : "—") : "…";
  if (field === "decision") {
    const label = r.decision === "APROVADO" ? nxResearchText("APPROVED", "APROVADO") : r.decision === "DESCARTADO" ?
      nxResearchText("DISCARDED", "DESCARTADO") : nxResearchState();
    return nxRadar.engine && nxRadar.engine.stale ? label + " · " + nxResearchText("REVIEW STALE", "REVISÃO DESATUALIZADA") : label;
  }
  if (field === "marketScore") return Number.isFinite(r.marketScore) ? r.marketScore + "/100" : nxResearchScore();
  if (field === "reviewedAt") return r.decisionAt ? nxResearchTime(Date.parse(r.decisionAt) / 1000) : "—";
  return "—";
}
function nxRadarSlot(token, field) {
  return '<span data-nx-radar-token="'+_(token.id)+'" data-noi18n data-nx-radar-field="'+field+'">' + _(nxRadarValue(token,field)) + '</span>';
}
async function nxRadarPoll() {
  clearTimeout(nxRadar.timer);
  if (document.hidden || nxRadar.pending || !te.some(token => token.lot)) return;
  nxRadar.pending = true;
  try {
    const res = await fetch("/api/radar",{headers:{Accept:"application/json"},signal:AbortSignal.timeout(8000)});
    if (!res.ok) throw Error("radar unavailable");
    const data = await res.json();
    if (data.version !== 1 || !Array.isArray(data.tokens)) throw Error("invalid radar response");
    const tokens = {};
    for (const t of data.tokens) if (t && t.engine) tokens[t.key] = {...t.engine, pool: t.pool};
    nxRadar.tokens = tokens; nxRadar.engine = data.engine || null;
  } catch {} finally {
    nxRadar.attempted = true; nxRadar.pending = false;
    document.querySelectorAll("[data-nx-radar-token]").forEach(el => {
      const token = se[el.dataset.nxRadarToken];
      if (token) { const v = nxRadarValue(token, el.dataset.nxRadarField); if (el.textContent !== v) el.textContent = v; }
    });
    nxMarketRefreshSlots();
    if (!document.hidden) nxRadar.timer = setTimeout(nxRadarPoll, 60000);
  }
}
document.addEventListener("visibilitychange",()=>{ clearTimeout(nxRadar.timer); if(!document.hidden) nxRadarPoll(); });
document.addEventListener("DOMContentLoaded",nxRadarPoll,{once:true});
function nxMarketSlot(token, field) {
  return '<span data-nx-market-token="'+_(token.id)+'" data-noi18n data-nx-market-field="'+field+'">' +
    _(nxMarketValue(token,field)) + '</span>';
}
function nxMarketPanel(token) {
  return '<div data-noi18n class="nx-market-panel"><p class="note">' +
    nxResearchText("DEX SCREENER · MARKET QUOTE (NOT A SIGNAL)","DEX SCREENER · COTAÇÃO DE MERCADO (NÃO É SINAL)") + '</p>' +
    [
      ["PRICE","PREÇO","priceUsd"],["MARKET CAP","CAPITALIZAÇÃO","marketCap"],
      ["FDV","FDV","fdv"],["LIQUIDITY","LIQUIDEZ","liquidityUsd"],
      ["24H VOLUME","VOLUME 24H","volume24h"],["24H CHANGE","VARIAÇÃO 24H","change24h"],
      ["POOL BUYS · 5M","COMPRAS DO POOL · 5 MIN","buys5m"],
      ["POOL SELLS · 5M","VENDAS DO POOL · 5 MIN","sells5m"],
      ["FETCHED AT","CONSULTADO ÀS","time"]
    ].map(([en,pt,field])=>st(nxResearchText(en,pt),nxMarketSlot(token,field))).join("") +
    '<p class="note">' + nxResearchText("Pool totals, not tracked wallet trades. — = unavailable. Source may lag.",
      "Totais do pool, não operações das carteiras monitoradas. — = indisponível. A fonte pode ter atraso.") + '</p></div>';
}
function nxMarketRefreshSlots() {
  document.querySelectorAll("[data-nx-market-token]").forEach(el=>{
    const token = se[el.dataset.nxMarketToken];
    if (!token) return;
    const value = nxMarketValue(token,el.dataset.nxMarketField);
    if(el.textContent!==value) el.textContent=value;
  });
  typeof nxV3OnMarket === "function" && nxV3OnMarket();
}
async function nxMarketPoll() {
  clearTimeout(nxMarket.timer);
  if (document.hidden || nxMarket.pending) return;
  nxMarket.pending = true;
  let delay = 10000;
  try {
    const res = await fetch("/api/market",{headers:{Accept:"application/json"},signal:AbortSignal.timeout(8000)});
    if(!res.ok) throw Error("market unavailable");
    const data = await res.json();
    if(data.source !== "dexscreener" || !data.quotes || typeof data.quotes !== "object") throw Error("invalid market response");
    nxMarket.quotes = data.quotes;
    if (Object.values(data.status || {}).includes("provider_error")) delay = 30000;
  } catch {
    nxMarket.quotes = {};
    delay = 30000;
  } finally {
    nxMarket.attempted = true;
    nxMarket.pending = false;
    nxMarketRefreshSlots();
    if(!document.hidden) nxMarket.timer = setTimeout(nxMarketPoll,delay);
  }
}
document.addEventListener("visibilitychange",()=>{
  clearTimeout(nxMarket.timer);
  if(!document.hidden) { nxMarketRefreshSlots(); nxMarketPoll(); }
});
document.addEventListener("DOMContentLoaded",nxMarketPoll,{once:true});
function nxMarketQuestion(question,text) {
  if (!/\b(?:preco|cotacao|price|market cap|capitalizacao|liquidez|liquidity)\b/.test(text)) return false;
  const contract = text.match(/\b0x[0-9a-f]{40}\b/)?.[0];
  const ticker = text.match(/\$([\w.-]+)/)?.[1];
  const matches = te.filter(token => contract ? token.full.toLowerCase()===contract :
    ticker ? token.sym.slice(1).toLowerCase()===ticker :
    (/^\$[a-z0-9]+$/i.test(token.sym) && text.split(/[^a-z0-9]+/).includes(token.sym.slice(1).toLowerCase())));
  const contextToken = Ht.open && Ht.lastCtx?.k==="token" ? Ht.lastCtx.t : ut.view==="token" ? se[ut.id] : null;
  const token = matches.length===1 ? matches[0] : !contract && !ticker && matches.length===0 ? contextToken : null;
  if (!token) return false;
  const field = /market cap|capitalizacao/.test(text) ? "marketCap" : /liquidez|liquidity/.test(text) ? "liquidityUsd" : "priceUsd";
  const value = nxMarketValue(token,field);
  const reply = value==="—" || value==="…" ?
    nxResearchText("I don't have a recent DEX Screener quote for "+token.sym+".","Ainda não tenho uma cotação recente do DEX Screener para "+token.sym+".") :
    nxResearchText(token.sym+": "+value+" (DEX Screener quote, fetched "+nxMarketValue(token,"time")+").",token.sym+": "+value+" (cotação DEX Screener, consultada "+nxMarketValue(token,"time")+").");
  if (Ht.open) { typeof nxTMclose === "function" && nxTMclose(true); Ht.nextCtx={k:"token",t:token}; m(reply,false); }
  else P("t",token.id,true,reply);
  M(question,reply);
  return true;
}

function nxResearchSidebar() {
  if (nxV3) return nxV3Sidebar();
  if (ut.view === "wallet") {
    const wallet = ae[ut.id];
    return `<h3>${nxResearchState()}</h3>${st(nxResearchPerformanceLabel(true), nxResearchPerformance(wallet))}
      ${st(nxResearchText("MATCHED BUY–SELL PAIRS", "COMPRAS E VENDAS PAREADAS"), wallet.pairedTrades)}
      ${st(nxResearchText("NETWORK", "REDE"), nxResearchWalletTag(wallet))}
      ${st(nxResearchText("VERIFIED BUYS", "COMPRAS VERIFICADAS"), wallet.evidence.length)}
      ${st(nxResearchText("OBSERVED SALES", "VENDAS OBSERVADAS"), nxResearchSales(wallet))}
      <p class="note">${nxResearchText("Partial score from matched quantities in the trade sample, before fees.", "Nota parcial de operações com a mesma quantidade comprada e vendida, antes de taxas.")}</p>`;
  }
  if (ut.view === "token" && se[ut.id]?.lot) {
    const token = se[ut.id];
    return `<h3>${nxResearchText("TOKEN UNDER OBSERVATION", "TOKEN EM OBSERVAÇÃO")}</h3>
      ${st(nxResearchText("NETWORK", "REDE"), token.chain === "base" ? "Base" : "Robinhood Chain")}
      ${st("STATUS", nxRadarSlot(token,"decision"))}
      ${st(nxResearchText("HOURLY MARKET SCORE", "NOTA HORÁRIA DE MERCADO"), nxRadarSlot(token,"marketScore"))}
      ${st(nxResearchText("LAST REVIEW", "ÚLTIMA REVISÃO"), nxRadarSlot(token,"reviewedAt"))}
      ${st(nxResearchText("WALLETS SEEN TRADING IT", "CARTEIRAS VISTAS NEGOCIANDO"), token.e.length)}
      <p class="note">${nxResearchText("Observation only: not approved and not a signal.", "Só observação: não aprovado e não é sinal.")}</p>${nxMarketPanel(token)}`;
  }
  if (ut.view === "token") {
    const token = se[ut.id];
    return `<h3>${nxResearchText("HISTORICAL TOKEN", "TOKEN HISTÓRICO")}</h3>
      ${st(nxResearchPerformanceLabel(), nxResearchPerformance(token))}
      ${st(token.performanceBasis === "paper_entry" ? nxResearchText("SINCE SIMULATED ENTRY", "DESDE A ENTRADA SIMULADA") :
        nxResearchText("SINCE PRIOR MARKET REVIEW", "DESDE A REVISÃO ANTERIOR"), nxResearchReturn(token.performanceReturn))}
      ${st(nxResearchRiskLabel(token), nxResearchRiskValue(token))}
      ${st(nxResearchText("RISK SNAPSHOT", "RECORTE DO RISCO"), nxResearchTime(token.riskAt ? token.riskAt / 1000 : undefined))}
      ${st(nxResearchText("NETWORK", "REDE"), token.chain === "base" ? "Base" : "Robinhood Chain")}
      ${st("STATUS", token.lot ? nxRadarSlot(token,"decision") : nxResearchState())}
      ${token.lot ? st(nxResearchText("HOURLY MARKET SCORE", "NOTA HORÁRIA DE MERCADO"), nxRadarSlot(token,"marketScore")) +
        st(nxResearchText("LAST REVIEW", "ÚLTIMA REVISÃO"), nxRadarSlot(token,"reviewedAt")) : ""}
      ${st(nxResearchText("VERIFIED BUYERS IN SAMPLE", "COMPRADORES VERIFICADOS NA AMOSTRA"), token.e.length)}
      <p class="note">${nxResearchText("Higher scores mean more observed risk.", "Quanto maior a nota, maior o risco observado.")}</p>${nxMarketPanel(token)}`;
  }
  return `<h3>${nxResearchText("PERIOD STUDIED", "RECORTE HISTÓRICO")}</h3>${st("WALLETS", ee.length)}
    ${st(nxResearchText("MAPPED TOKENS", "TOKENS NO MAPA"), te.length)}
    ${st(nxResearchText("SNAPSHOT", "RECORTE"), nxResearchTime())}
    <p class="note">${nxResearchNoTokens()}</p>`;
}

function nxResearchChart(wallet) {
  if (!wallet.evidence.some(evidence => Number.isFinite(evidence.usd))) return "";
  const max = Math.max(1, ...wallet.evidence.flatMap(evidence => [evidence.usd ?? 0, evidence.saleUsd ?? 0]));
  const bar = (label, amount, kind) => `<div class="nx-history-bar ${kind}">
    <span>${label}</span><span class="nx-history-track" aria-hidden="true"><i style="width:${100 * amount / max}%"></i></span>
    <b>${nxResearchMoney(amount)}</b></div>`;
  const rows = wallet.evidence.map(evidence => `<li><strong>${_(se[evidence.tokenId].sym)}</strong>
    ${evidence.usd == null ? "" : bar(nxResearchText("Buy", "Compra"), evidence.usd, "buy")}
    ${evidence.saleUsd == null ? "" : bar(nxResearchText("Later sale", "Venda posterior"), evidence.saleUsd, "sale")}</li>`).join("");
  return it(nxResearchText("OBSERVED TRADE VALUES", "VALORES DAS TRANSAÇÕES OBSERVADAS"),
    `<ul class="nx-history-chart">${rows}</ul>`);
}

function nxResearchSections() {
  if (nxV3) return nxV3Sections();
  const sections = X("#secs");
  const titlePurchases = nxResearchText("VERIFIED HISTORICAL BUYS", "COMPRAS HISTÓRICAS VERIFICADAS");
  if (ut.view === "wallet") {
    const wallet = ae[ut.id];
    const body = wallet.evidence.map(evidence => {
      const token = se[evidence.tokenId];
      const amount = nxResearchMoney(evidence.usd);
      const multiple = evidence.multiple == null ? "—" : evidence.multiple.toFixed(2) + "×";
      const sale = evidence.sale ? ` · <a href="${evidence.sale}" target="_blank" rel="noopener noreferrer">${nxResearchText("Later sale", "Venda posterior")}</a>` : "";
      return `<tr data-hl="${token.id}">
        <td><button data-open="t:${token.id}" data-nav type="button">${_(token.sym)} ↗</button></td>
        <td>${nxResearchTime(evidence.at)}</td><td>${amount}</td><td>${multiple}</td><td>${nxMarketSlot(token,"priceUsd")}</td>
        <td><a href="${evidence.tx}" target="_blank" rel="noopener noreferrer">${nxResearchText("Buy transaction", "Transação de compra")}</a>${sale}</td>
      </tr>`;
    }).join("");
    const purchases = body ? ot([["TOKEN"], ["UTC"], [nxResearchText("BUY SIZE", "VALOR DA COMPRA")],
      [nxResearchText("LATER MARKET MOVE", "ALTA POSTERIOR DO TOKEN")], [nxResearchText("CURRENT QUOTE", "COTAÇÃO ATUAL")], [nxResearchText("TRANSACTIONS", "TRANSAÇÕES")]], body)
      : `<p class="note">${nxResearchText("No purchases among tokens shown on the map.", "Nenhuma compra nos tokens exibidos no mapa.")}</p>`;
    sections.innerHTML = nxResearchChart(wallet) +
      it(titlePurchases, `<p class="note"><a href="${wallet.explorer}" target="_blank" rel="noopener noreferrer">${wallet.full} ↗</a></p>` + purchases);
    return;
  }
  if (ut.view === "token") {
    const token = se[ut.id];
    const body = token.e.map(edge => {
      const wallet = ae[edge.w];
      const evidence = wallet.evidence.find(row => row.tokenId === token.id);
      return `<tr data-open="w:${wallet.id}" data-hl="${wallet.id}" data-nav tabindex="0">
        <td>${wallet.a}</td><td>${nxResearchTime(evidence.at)}</td><td>${nxResearchPerformance(wallet)}</td>
      </tr>`;
    }).join("");
    const source = token.dex.includes("geckoterminal.com") ? "GeckoTerminal" : "DEX Screener";
    sections.innerHTML = it(titlePurchases, `<p class="note"><a href="${token.dex}" target="_blank" rel="noopener noreferrer">${token.full} · ${source} ↗</a></p>` +
      ot([["WALLET"], ["UTC"], [nxResearchPerformanceLabel(true)]], body));
    return;
  }
  const top = it("TOP TOKENS", `<p class="note" data-nx-top-empty>${nxResearchNoTokens()}</p>`, "half r");
  if (ut.view === "tokens") {
    const body = te.map(token => `<tr data-open="t:${token.id}" data-hl="${token.id}" data-nav tabindex="0">
      <td>${_(token.sym)}</td><td>${token.chain === "base" ? "Base" : "Robinhood Chain"}</td><td>${token.e.length}</td>
      <td>${nxResearchPerformance(token)}</td>
      <td>${nxResearchRiskValue(token)}</td><td>${nxMarketSlot(token,"priceUsd")}</td>
    </tr>`).join("");
    const summary = `<p class="note">${nxResearchText("Lower performance scores reflect weaker returns. Higher risk scores reflect more observed risk.", "Notas de desempenho mais baixas refletem retornos piores. Notas de risco mais altas indicam mais risco observado.")}</p>`;
    const table = body ? ot([["TOKEN"], [nxResearchText("NETWORK", "REDE")], [nxResearchText("BUYERS", "COMPRADORES")],
      [nxResearchPerformanceLabel()], [nxResearchText("OBSERVED RISK", "RISCO OBSERVADO")], [nxResearchText("CURRENT QUOTE", "COTAÇÃO ATUAL")]], body)
      : `<p class="note">${nxResearchText("No tokens on the map.", "Nenhum token no mapa.")}</p>`;
    sections.innerHTML = it(nxResearchText("HISTORICAL TOKEN MAP", "MAPA HISTÓRICO DE TOKENS"),
      summary + '<p class="note">'+nxResearchText("Quotes: DEX Screener · refreshed every 10s when available, not a signal.","Cotações: DEX Screener · atualização a cada 10s quando disponível, não é sinal.")+'</p>' + table, "half") + top;
    return;
  }
  const body = ee.map(wallet => `<tr data-open="w:${wallet.id}" data-hl="${wallet.id}" data-nav tabindex="0">
    <td>${wallet.a}</td><td>${nxResearchWalletTag(wallet)}</td><td>${wallet.evidence.length}</td><td>${nxResearchPerformance(wallet)}</td>
  </tr>`).join("");
  sections.innerHTML = it(nxResearchText("WALLETS UNDER OBSERVATION", "WALLETS EM OBSERVAÇÃO"),
    ot([["WALLET"], [nxResearchText("NETWORK", "REDE")], [nxResearchText("BUYS", "COMPRAS")], [nxResearchPerformanceLabel(true)]], body), "half") + top +
    it(nxResearchText("MARKET QUOTES · HISTORICAL TOKENS","COTAÇÕES · TOKENS HISTÓRICOS"),
      '<p class="note">'+nxResearchText("DEX Screener · refreshed every 10s when available. Not current signals.",
      "DEX Screener · atualização a cada 10s quando disponível. Não são sinais atuais.")+'</p>'+
      ot([["TOKEN"],["NETWORK"],[nxResearchText("PRICE","PREÇO")],[nxResearchText("MARKET CAP","CAPITALIZAÇÃO")],[nxResearchText("FETCHED AT","CONSULTADO ÀS")]],
        te.map(token=>'<tr data-open="t:'+_(token.id)+'" data-nav tabindex="0"><td>'+_(token.sym)+'</td><td>'+_(token.chain)+'</td><td>'+nxMarketSlot(token,"priceUsd")+'</td><td>'+nxMarketSlot(token,"marketCap")+'</td><td>'+nxMarketSlot(token,"time")+'</td></tr>').join("")));
}

function nxResearchChips(destination) {
  const element = X("#chips");
  if (!element || !Oe.on) return;
  if (Object.hasOwn(nxResearchDestinations, destination)) {
    element.innerHTML = nxResearchNavigationButtons(destination);
    return;
  }
  const questions = [
    nxResearchText("Show wallets", "Mostrar carteiras"),
    nxResearchText("Best wallet?", "Melhor carteira?"),
    nxResearchText("Top token?", "Melhor token?"),
    nxResearchText("Where do I start?", "Por onde começo?"),
  ];
  element.innerHTML = questions.map(question => `<button class="chip" type="button">${_(question)}</button>`).join("");
}

function nxResearchContext(context, ct, lt, rt) {
  if (nxV3 && context.k === "radar") return nxV3TopTokensContext(ct);
  if (nxV3 && context.k === "live") return nxV3LiveContext(ct);
  if (context.k === "top_tokens") {
    if (nxV3) return nxV3TopTokensContext(ct);
    return ct("TOP TOKENS", nxResearchText("CURRENT SIGNALS", "SINAIS ATUAIS")) +
      `<p class="note">${nxResearchNoTokens()}</p>`;
  }
  if (context.k === "compare_wallets") {
    return ct(nxResearchText("WALLET COMPARISON", "COMPARAÇÃO DE CARTEIRAS"), nxResearchText("HISTORICAL", "HISTÓRICO")) +
      nxResearchWalletComparison(context.wallets);
  }
  if (context.k === "wallets") {
    return ct(nxResearchText("WALLETS UNDER OBSERVATION", "CARTEIRAS EM OBSERVAÇÃO"),
      String((context.wallets ?? ee).length)) + nxResearchWalletList(context.wallets ?? ee);
  }
  if (context.k === "wallet" && context.w) {
    const wallet = context.w;
    if (wallet.v3) return ct(nxResearchText("WATCHED", "VIGIADA"), "#" + wallet.rank) + lt(wallet.a, 1) +
      `<code class="nx-wallet-address">${_(wallet.full)}</code>` + rt("NEXORA SCORE", wallet.s.toFixed(1)) +
      rt(nxResearchText("CLOSED POSITIONS", "POSIÇÕES FECHADAS"), wallet.closed) + rt(nxResearchText("IN PROFIT", "NO LUCRO"), nxV3Pct(wallet.wr)) +
      rt(nxResearchText("REALIZED RESULT", "RESULTADO REALIZADO"), nxV3Pnl(wallet.rpnl));
    return ct(nxResearchState(), wallet.cat) + lt(wallet.a, 1) +
      `<code class="nx-wallet-address">${_(wallet.full)}</code>` +
      rt(nxResearchPerformanceLabel(true), nxResearchPerformance(wallet)) +
      rt(nxResearchText("VERIFIED BUYS", "COMPRAS VERIFICADAS"), wallet.evidence.length) +
      rt(nxResearchText("OBSERVED SALES", "VENDAS OBSERVADAS"), nxResearchSales(wallet));
  }
  if (context.k === "token" && context.t) {
    const token = context.t;
    if (token.v3) return ct(nxV3Rank(token) ? "RADAR #" + nxV3Rank(token) : "ON-CHAIN", nxV3Status(token)) + lt(token.sym) +
      rt(nxResearchText("VALUE (FDV)", "VALOR (FDV)"), nxMarketSlot(token, "fdv")) +
      rt(nxResearchText("LIQUIDITY", "LIQUIDEZ"), nxMarketSlot(token, "liquidityUsd")) +
      rt(nxResearchText("LINKED WALLETS", "CARTEIRAS LIGADAS"), token.e.length) +
      rt(nxResearchText("DEX SCREENER PRICE","PREÇO DEX SCREENER"), nxMarketSlot(token,"priceUsd"));
    return ct(nxResearchText("HISTORICAL", "HISTÓRICO"), token.chain.toUpperCase()) + lt(token.sym) +
      rt(nxResearchPerformanceLabel(), nxResearchPerformance(token)) +
      rt(nxResearchRiskLabel(token), nxResearchRiskValue(token)) +
      rt(nxResearchText("BUYERS IN SAMPLE", "COMPRADORES NA AMOSTRA"), token.e.length) +
      rt(nxResearchText("DEX SCREENER PRICE","PREÇO DEX SCREENER"),nxMarketSlot(token,"priceUsd")) +
      rt(nxResearchText("QUOTE FETCHED AT","COTAÇÃO CONSULTADA ÀS"),nxMarketSlot(token,"time"));
  }
  if (nxV3) return ct("ON-CHAIN", nxResearchTime()) + lt(nxResearchText("Watched wallets", "Carteiras vigiadas")) + rt("WALLETS", ee.length) + rt("TOKENS", te.length);
  return ct(nxResearchText("HISTORICAL", "HISTÓRICO"), nxResearchTime()) + lt(nxResearchText("Research sample", "Amostra de pesquisa")) +
    rt("WALLETS", ee.length) + rt("TOKENS", te.length);
}

function nxResearchAnswer(question) {
  // Sigilo do método (Fase V): pergunta sobre como a nota é feita vai para o motor da Mandy, que responde a fala fixa.
  const text = Fe(question);
  if (typeof nxSecQ === "function" && nxSecQ(text) === 1) return false;
  if (nxResearchSiteRequest(question) || nxResearchWalletCommand(question)) return true;
  const exactAddress = text.match(/0x[0-9a-f]{40}/)?.[0];
  const walletNumber = text.match(/\b(?:wallet|carteira)\s*(?:(?:numero|number)\s*)?#?\s*(\d+)\b/)?.[1];
  const walletId = text.match(/\bw\d+\b/)?.[0];
  const knownWallet = (exactAddress && ee.find(wallet => wallet.full === exactAddress)) ||
    (walletNumber ? nxResearchWalletNumber(walletNumber) : ae[walletId]);
  const ticker = text.match(/\$([\w.\-·]+)/)?.[1];
  const knownToken = exactAddress && te.find(token => token.full === exactAddress) ||
    ticker && (nxV3 ? nxV3FindTicker(ticker) : te.find(token => token.sym.slice(1).toLowerCase() === ticker));
  let answer;
  if (typeof nxSecQ === "function" && nxSecQ(text) === 2) {
    // "onde vejo a nota?": a nota fica na última coluna da tabela e no topo da ficha (fala gravada, chave no SAY do pt.py)
    answer = nxV3 ? nxResearchText(
      "The NEXORA Score is in the last column of the wallet table, next to each bubble and at the top of each wallet profile.",
      "A NEXORA Score fica na última coluna da tabela de carteiras, ao lado de cada bolha e no topo da ficha de cada carteira."
    ) : nxResearchText(
      "The NEXORA Score is in the last column of the wallet table and at the top of each wallet profile. In this historical sample it shows as pending review.",
      "A NEXORA Score fica na última coluna da tabela de carteiras e no topo da ficha de cada carteira. Nesta amostra histórica ela aparece como em análise."
    );
    m(answer);
    if (ut.view === "wallets") setTimeout(() => { const sec = document.querySelector(nxV3 ? "#secs > .sec:last-child" : "#secs > .sec"); sec && sec.scrollIntoView({behavior: "smooth", block: "start"}) }, 450);
  } else if (knownWallet) {
    answer = nxResearchWalletSummary(knownWallet);
    if (Ht.open) {
      Ht.nextCtx = { k: "wallet", w: knownWallet };
      m(answer);
    } else {
      P("w", knownWallet.id, true, answer);
    }
  } else if (walletNumber) {
    answer = nxResearchText("I couldn't find that wallet number in the sample. Try asking for the list.",
      "Essa carteira não aparece na amostra. Peça a lista de carteiras para ver quais estão disponíveis.");
    m(answer, false);
  } else if (knownToken) {
    answer = nxV3 ? nxV3TokenSummary(knownToken)
      : nxResearchText(`${knownToken.sym} is in the historical sample.`, `${knownToken.sym} faz parte da amostra histórica.`);
    P("t", knownToken.id, true, answer);
  } else if (nxMandyCoverageQuestion(text)) {
    answer = NX_COVERAGE;
    m(answer);
  } else if ((answer = nxResearchRoadmapAnswer(text))) {
    m(answer);
  } else if (/\b(?:qi|iq)\b/.test(text)) {
    answer = nxResearchText("I've never taken an IQ test. Give me a Nexora question and let's see how I do.",
      "Nunca fiz um teste de QI. Me faz uma pergunta sobre o Nexora e vamos ver como eu me saio.");
    m(answer, false);
  } else if (/^(?:mandy )?(?:tenho (?:uma|alguma) duvida|(?:pode )?me tira(?:r)? uma duvida|tira uma duvida|me ajuda|i have a question|can you help|can i ask a question)(?: sobre (?:o site|o nexora)| about the site)?$/.test(text)) {
    answer = nxResearchText("Sure. What do you want to know about Nexora?", "Claro. O que você quer saber sobre o Nexora?");
    m(answer, false);
  } else if (/\b(?:what should i buy|o que devo comprar)\b/.test(text) || Ye(text)) {
    answer = nxResearchNoTokens();
    m(answer);
  } else if (/\b(?:quantas (?:carteiras|wallets)|how many wallets|sobre a amostra|about the sample)\b/.test(text)) {
    answer = nxV3 ? nxResearchText(`${ee.length} Robinhood wallets are being watched, each with a NEXORA Score. Open a profile to see its trades.`,
      `${ee.length} carteiras da Robinhood estão sendo vigiadas, cada uma com a NEXORA Score. Abra uma ficha para ver as operações.`) : nxResearchText(
      `The historical sample contains ${ee.length} wallets. Open a profile to see its verified buys.`,
      `O recorte histórico tem ${ee.length} carteiras. Abra uma ficha para ver as compras verificadas.`
    );
    m(answer);
  } else if (/\b(?:nexora|site|mandy|roadmap|cabals|mapa|bubbles?|map|wallets?|carteiras?|tokens?|nota|pontuacao|score|historico|sample|amostra|dados|radio|fomo)\b/.test(text)) {
    I.f = 1;
    Ht.via = 1;
    try { I(question); } finally { Ht.via = 0; }
    return true;
  }
  if (!answer) return false;
  M(question, answer);
  return true;
}
