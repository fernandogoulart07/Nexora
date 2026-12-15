const nxResearchAt = __OBSERVED_AT__;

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
  return Number.isFinite(item.performanceScore) ? `${item.performanceScore}/100` : nxResearchScore();
}

function nxResearchPerformanceLabel(wallet = false) {
  return wallet ? nxResearchText("PAIRED TRADE SCORE", "NOTA DE OPERAÇÕES PAREADAS")
    : nxResearchText("PERFORMANCE SCORE", "NOTA DE DESEMPENHO");
}

function nxResearchReturn(value) {
  return Number.isFinite(value) ? new Intl.NumberFormat(nxResearchText("en-US", "pt-BR"), {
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
  return new Intl.NumberFormat(nxResearchText("en-US", "pt-BR"), {
    style: "currency", currency: "USD",
  }).format(value);
}

function nxResearchWalletTag(wallet) {
  return `<span class="nx-history-tag" data-network="${wallet.net}">${_(wallet.cat)}</span>`;
}

function nxResearchMapLabel(wallet) {
  const n = wallet.evidence.length;
  const network = wallet.net === "base" ? "Base" : "Robinhood";
  return `${network} · ${n} ${nxResearchText(n === 1 ? "buy" : "buys", n === 1 ? "compra" : "compras")}`;
}

function nxResearchTooltip(node) {
  const item = node.d;
  if (node.k === "w") {
    return `<h5>${_(item.a)}</h5><div>${nxResearchWalletTag(item)}</div>
      <div>${nxResearchText("VERIFIED BUYS", "COMPRAS VERIFICADAS")}<span>${item.evidence.length}</span></div>
      <div>${nxResearchText("OBSERVED SALES", "VENDAS OBSERVADAS")}<span>${nxResearchSales(item)}</span></div>
      <div>${nxResearchPerformanceLabel(true)}<span>${nxResearchPerformance(item)}</span></div>
      <em>${nxResearchState()}</em>`;
  }
  return `<h5>${_(item.sym)}</h5><div>${item.chain === "base" ? "Base" : "Robinhood Chain"}</div>
    <div>${nxResearchPerformanceLabel()}<span>${nxResearchPerformance(item)}</span></div>
    <div>${nxResearchRiskLabel(item)}<span>${nxResearchRiskValue(item)}</span></div>
    <div>${nxResearchText("BUYERS IN SAMPLE", "COMPRADORES NA AMOSTRA")}<span>${item.e.length}</span></div>
    <em>${nxResearchText("HISTORICAL TOKEN", "TOKEN HISTÓRICO")}</em>`;
}

function nxResearchNoTokens() {
  return nxResearchText(
    "No token cleared the checks for a current signal.",
    "Nenhum token passou pelas verificações para virar sinal atual."
  );
}

function nxResearchHint() {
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

function nxResearchSidebar() {
  if (ut.view === "wallet") {
    const wallet = ae[ut.id];
    return `<h3>${nxResearchState()}</h3>${st(nxResearchPerformanceLabel(true), nxResearchPerformance(wallet))}
      ${st(nxResearchText("MATCHED BUY–SELL PAIRS", "COMPRAS E VENDAS PAREADAS"), wallet.pairedTrades)}
      ${st(nxResearchText("NETWORK", "REDE"), nxResearchWalletTag(wallet))}
      ${st(nxResearchText("VERIFIED BUYS", "COMPRAS VERIFICADAS"), wallet.evidence.length)}
      ${st(nxResearchText("OBSERVED SALES", "VENDAS OBSERVADAS"), nxResearchSales(wallet))}
      <p class="note">${nxResearchText("Partial score from matched quantities in the trade sample, before fees.", "Nota parcial de operações com a mesma quantidade comprada e vendida, antes de taxas.")}</p>`;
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
      ${st("STATUS", nxResearchState())}
      ${st(nxResearchText("VERIFIED BUYERS IN SAMPLE", "COMPRADORES VERIFICADOS NA AMOSTRA"), token.e.length)}
      <p class="note">${nxResearchText("Higher scores mean more observed risk.", "Quanto maior a nota, maior o risco observado.")}</p>`;
  }
  return `<h3>${nxResearchText("PERIOD STUDIED", "RECORTE HISTÓRICO")}</h3>${st("WALLETS", ee.length)}
    ${st(nxResearchText("MAPPED TOKENS", "TOKENS NO MAPA"), te.length)}
    ${st(nxResearchText("SNAPSHOT", "RECORTE"), nxResearchTime())}
    <p class="note">${nxResearchNoTokens()}</p>`;
}

function nxResearchChart(wallet) {
  if (!wallet.evidence.length) return "";
  const max = Math.max(1, ...wallet.evidence.flatMap(evidence => [evidence.usd, evidence.saleUsd ?? 0]));
  const bar = (label, amount, kind) => `<div class="nx-history-bar ${kind}">
    <span>${label}</span><span class="nx-history-track" aria-hidden="true"><i style="width:${100 * amount / max}%"></i></span>
    <b>${nxResearchMoney(amount)}</b></div>`;
  const rows = wallet.evidence.map(evidence => `<li><strong>${_(se[evidence.tokenId].sym)}</strong>
    ${bar(nxResearchText("Buy", "Compra"), evidence.usd, "buy")}
    ${evidence.saleUsd == null ? "" : bar(nxResearchText("Later sale", "Venda posterior"), evidence.saleUsd, "sale")}</li>`).join("");
  return it(nxResearchText("OBSERVED TRADE VALUES", "VALORES DAS TRANSAÇÕES OBSERVADAS"),
    `<ul class="nx-history-chart">${rows}</ul>`);
}

function nxResearchSections() {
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
        <td>${nxResearchTime(evidence.at)}</td><td>${amount}</td><td>${multiple}</td>
        <td><a href="${evidence.tx}" target="_blank" rel="noopener noreferrer">${nxResearchText("Buy transaction", "Transação de compra")}</a>${sale}</td>
      </tr>`;
    }).join("");
    const purchases = body ? ot([["TOKEN"], ["UTC"], [nxResearchText("BUY SIZE", "VALOR DA COMPRA")],
      [nxResearchText("LATER MARKET MOVE", "ALTA POSTERIOR DO TOKEN")], [nxResearchText("TRANSACTIONS", "TRANSAÇÕES")]], body)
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
      <td>${nxResearchRiskValue(token)}</td>
    </tr>`).join("");
    const summary = `<p class="note">${nxResearchText("Lower performance scores reflect weaker returns. Higher risk scores reflect more observed risk.", "Notas de desempenho mais baixas refletem retornos piores. Notas de risco mais altas indicam mais risco observado.")}</p>`;
    const table = body ? ot([["TOKEN"], [nxResearchText("NETWORK", "REDE")], [nxResearchText("BUYERS", "COMPRADORES")],
      [nxResearchPerformanceLabel()], [nxResearchText("OBSERVED RISK", "RISCO OBSERVADO")]], body)
      : `<p class="note">${nxResearchText("No tokens on the map.", "Nenhum token no mapa.")}</p>`;
    sections.innerHTML = it(nxResearchText("HISTORICAL TOKEN MAP", "MAPA HISTÓRICO DE TOKENS"),
      summary + table, "half") + top;
    return;
  }
  const body = ee.map(wallet => `<tr data-open="w:${wallet.id}" data-hl="${wallet.id}" data-nav tabindex="0">
    <td>${wallet.a}</td><td>${nxResearchWalletTag(wallet)}</td><td>${wallet.evidence.length}</td><td>${nxResearchPerformance(wallet)}</td>
  </tr>`).join("");
  sections.innerHTML = it(nxResearchText("WALLETS UNDER OBSERVATION", "WALLETS EM OBSERVAÇÃO"),
    ot([["WALLET"], [nxResearchText("NETWORK", "REDE")], [nxResearchText("BUYS", "COMPRAS")], [nxResearchPerformanceLabel(true)]], body), "half") + top;
}

function nxResearchChips() {
  const element = X("#chips");
  if (!element || !Oe.on) return;
  const questions = [
    nxResearchText("Top token?", "Melhor token?"),
    nxResearchText("About the sample", "Sobre a amostra"),
  ];
  element.innerHTML = questions.map(question => `<button class="chip" type="button">${_(question)}</button>`).join("");
}

function nxResearchContext(context, ct, lt, rt) {
  if (context.k === "wallet" && context.w) {
    const wallet = context.w;
    return ct(nxResearchState(), wallet.cat) + lt(wallet.a, 1) +
      rt(nxResearchPerformanceLabel(true), nxResearchPerformance(wallet)) +
      rt(nxResearchText("VERIFIED BUYS", "COMPRAS VERIFICADAS"), wallet.evidence.length) +
      rt(nxResearchText("OBSERVED SALES", "VENDAS OBSERVADAS"), nxResearchSales(wallet));
  }
  if (context.k === "token" && context.t) {
    const token = context.t;
    return ct(nxResearchText("HISTORICAL", "HISTÓRICO"), token.chain.toUpperCase()) + lt(token.sym) +
      rt(nxResearchPerformanceLabel(), nxResearchPerformance(token)) +
      rt(nxResearchRiskLabel(token), nxResearchRiskValue(token)) +
      rt(nxResearchText("BUYERS IN SAMPLE", "COMPRADORES NA AMOSTRA"), token.e.length);
  }
  return ct(nxResearchText("HISTORICAL", "HISTÓRICO"), nxResearchTime()) + lt(nxResearchText("Research sample", "Amostra de pesquisa")) +
    rt("WALLETS", ee.length) + rt("TOKENS", te.length);
}

function nxResearchAnswer(question) {
  // Sigilo do método (Fase V): pergunta sobre como a nota é feita vai para o motor da Mandy, que responde a fala fixa.
  const text = Fe(question);
  if (typeof nxSecQ === "function" && nxSecQ(text) === 1) return false;
  const exactAddress = text.match(/0x[0-9a-f]{40}/)?.[0];
  const walletNumber = text.match(/\b(?:wallet|carteira|w)\s*(\d+)\b/)?.[1];
  const knownWallet = exactAddress && ee.find(wallet => wallet.full === exactAddress) || ae["w" + walletNumber];
  const ticker = text.match(/\$([\w.-]+)/)?.[1];
  const knownToken = exactAddress && te.find(token => token.full === exactAddress) ||
    ticker && te.find(token => token.sym.slice(1).toLowerCase() === ticker);
  let answer;
  if (typeof nxSecQ === "function" && nxSecQ(text) === 2) {
    // "onde vejo a nota?": a nota fica na última coluna da tabela e no topo da ficha (fala gravada, chave no SAY do pt.py)
    answer = nxResearchText(
      "The NEXORA Score is in the last column of the wallet table and at the top of each wallet profile. In this historical sample it shows as pending review.",
      "A NEXORA Score fica na última coluna da tabela de carteiras e no topo da ficha de cada carteira. Nesta amostra histórica ela aparece como em análise."
    );
    m(answer);
    if (ut.view === "wallets") setTimeout(() => { const sec = document.querySelector("#secs > .sec"); sec && sec.scrollIntoView({behavior: "smooth", block: "start"}) }, 450);
  } else if (knownWallet) {
    answer = nxResearchText(
      `Wallet ${knownWallet.a} is under observation. There are ${knownWallet.evidence.length} verified buys in this sample.`,
      `A wallet ${knownWallet.a} está em observação. Há ${knownWallet.evidence.length} compras verificadas nesta amostra.`
    );
    P("w", knownWallet.id, true, answer);
  } else if (knownToken) {
    answer = nxResearchText(`${knownToken.sym} is in the historical sample.`, `${knownToken.sym} faz parte da amostra histórica.`);
    P("t", knownToken.id, true, answer);
  } else if (nxMandyCoverageQuestion(text)) {
    answer = NX_COVERAGE;
    m(answer);
  } else if (/\b(tokens?|coin|buy|sell|signals?|sina(is|l)|trade|comprar|vender|alpha|liquidity|liquidez)\b/.test(text) || exactAddress) {
    answer = nxResearchNoTokens();
    m(answer);
  } else if (/\b(nexora|wallets?|carteiras?|pnl|profit|lucro|whale|baleia|score|pontuacao|posicao|risk|risco|elite|smart money|sample|amostra|data|dados|explain|explique|best|melhor|ranking|lead|lider)\b/.test(text)) {
    answer = nxResearchText(
      `There are ${ee.length} wallets under observation. Open a wallet to see verified historical buys.`,
      `Há ${ee.length} wallets em observação. Abra uma wallet para ver as compras históricas verificadas.`
    );
    m(answer);
  }
  if (!answer) return false;
  M(question, answer);
  return true;
}
