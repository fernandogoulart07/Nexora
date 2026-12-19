const nxLookupNetworks = {
  robinhood: "Robinhood Chain",
  base: "Base",
  elysium: "Elysium",
};
const nxLookupAddress = /^0x[0-9a-f]{40}$/i;
const nxLookupText = (pt, en) => NXI.lang === "pt" ? pt : en;

function nxMandyWrite(say, cue = true) {
  m(say, false);
  const line = "Here's what I found. The details are on the screen.";
  if (cue && Oe.on && Oe.voice && nxVoH(vk(nxT(line)))) Sp(line);
}

function nxMandyAssetQuery(question) {
  const text = Fe(question);
  if (nxSecQ(text) === 1) return null;
  const addresses = [...new Set(text.match(/\b0x[0-9a-f]{40}\b/g) || [])];
  if (addresses.length > 1) return { multiple: true };
  const chainName = text.match(/\b(?:on|em|na|no|da|do|rede|chain) (robinhood|base|elysium)\b|\b(robinhood|base|elysium) chain\b/);
  const chain = chainName?.[1] || chainName?.[2] || text.match(/\b(robinhood|base|elysium)$/)?.[1] || "unknown";
  const inChain = (network) => chain === "unknown" || network === chain;
  if (addresses.length) {
    const reference = addresses[0];
    const saysWallet = /\b(wallets?|carteiras?)\b/.test(text);
    const saysToken = /\b(tokens?|ca|contracts?|contratos?|coins?|moedas?)\b/.test(text);
    const wallet = !saysToken && ee.find((entry) => entry.full?.toLowerCase() === reference && inChain(entry.net));
    const token = !saysWallet && te.find((entry) => entry.full?.toLowerCase() === reference && inChain(entry.chain));
    if (wallet && !token) return { kind: "wallet", reference, chain: wallet.net, known: wallet };
    if (token && !wallet) return { kind: "token", reference, chain: token.chain, known: token };
    return { kind: saysWallet && !saysToken ? "wallet" : saysToken ? "token" : "address", reference, chain };
  }
  const number = text.match(/^(?:(?:open|show(?: me)?|abrir|abre|mostre|mostra|me mostra|ver)(?: (?:a|the))? )?(?:wallet|carteira)\s*(?:(?:numero|number)\s*)?#?\s*([0-9]{1,3})$/);
  const wallet = number && (typeof nxResearchWalletNumber === "function"
    ? nxResearchWalletNumber(number[1]) : ae["w" + number[1]]);
  if (wallet) return { kind: "wallet", reference: wallet.full.toLowerCase(), chain: wallet.net, known: wallet };
  if (nxMandyCoverageQuestion(text)) return null;
  const assetText = text.replace(/\s+(?:on|em|na|no|da|do|rede) (?:robinhood|base|elysium)(?: chain)?$/, "");
  const tag = question.match(/(?:^|\s)\$([a-z0-9][a-z0-9._-]{0,23})(?![a-z0-9._-])/i);
  const named = assetText.match(/^(?:(?:find|search(?: for)?|look up|open|show(?: me)?|buscar|busque|pesquisar|procure|mostre|me mostra|me fale sobre|abrir|ver)(?: (?:o|a|the))? )?(?:token|moeda|coin) ([a-z0-9][a-z0-9 ._-]{0,39})$/);
  const command = assetText.match(/^(?:find|look up|search for|buscar|busque|pesquisar|procure) (?:(?:o|the) )?([a-z0-9][a-z0-9._-]{0,23})$/);
  const bare = /^[A-Z][A-Z0-9._-]{1,14}$/.test(question.trim()) && !/^(?:HI|HELLO|OK|YES|NO|SOS|FAQ|PNL|FDV|TVL|ROI|HYPE|CA|DEX|API|NEXORA|MANDY|FOMO|ROADMAP|TEST|OI|SIM|NAO)$/.test(question.trim());
  const token = te.find((entry) => inChain(entry.chain)
    && [text, tag?.[1]?.toLowerCase(), named?.[1], command?.[1]].includes(entry.sym.slice(1).toLowerCase()))
    || (typeof nxV3FindTicker === "function" && nxV3 && tag && nxV3FindTicker(tag[1].toLowerCase()));
  if (token) return { kind: "token", reference: token.full.toLowerCase(), chain: token.chain, known: token };
  const reference = tag?.[1]?.toLowerCase() || named?.[1] || command?.[1] || (bare ? text : "");
  if (!reference || /^(?:is|e|de|do|o|a|list|lista|top|risk|risco|score|pontuacao|info|review|overview|mapa|map|maps|radar|bolhas|bubbles?|roadmap|cabals|fomo|nexora|mandy|wallets?|carteiras?|tokens?)(?: |$)/.test(reference)) return null;
  return { kind: "token", reference, chain };
}

async function nxMandySubmitLookup(query) {
  const result = await fetch(Pe.endpoint + "/search", {
    method: "POST",
    headers: { "Content-Type": "text/plain;charset=UTF-8" },
    body: JSON.stringify({
      id: crypto.randomUUID(), kind: query.kind, reference: query.reference, chain: query.chain, local: Boolean(query.known),
    }),
    signal: AbortSignal.timeout(11200),
  });
  if (!result.ok && result.status !== 429) throw new Error("lookup unavailable");
  return result.json();
}

function nxMandyLookup(question, show) {
  const query = nxMandyAssetQuery(question);
  if (!query) return false;
  if (query.multiple) {
    show(nxLookupText("Envie um endereço por vez para eu identificar a rede e abrir a fonte certa.",
      "Send one address at a time so I can identify the network and open the right source."), { k: "network" });
    return true;
  }
  const task = nxMandySubmitLookup(query).catch(() => ({ outcome: "unavailable", results: [], saved: false }));
  if (query.known) {
    const context = query.kind === "token" ? { k: "token", t: query.known } : { k: "wallet", w: query.known };
    const present = (saved) => {
      const profile = query.kind === "wallet" && typeof nxResearchWalletSummary === "function"
        ? nxResearchWalletSummary(query.known)
        : query.known.v3 && typeof nxV3TokenSummary === "function" ? nxV3TokenSummary(query.known)
        : nxLookupText("Encontrei este perfil na amostra histórica do Nexora.",
          "I found this profile in Nexora's historical sample.");
      const receipt = saved ? nxLookupText(" Guardei a busca para avaliação.", " I saved the search for review.") : "";
      show(profile + receipt, context);
    };
    task.then(({ saved }) => present(saved)).catch(() => present(false));
    return true;
  }
  async function withPublicFallback(state) {
    if (state.outcome !== "unavailable") return state;
    try {
      const result = await nxMandyMarket.lookupMarket(query, 2400);
      return result.outcome === "unavailable" ? state : { ...result, saved: state.saved };
    } catch {
      return state;
    }
  }
  task.then(withPublicFallback).then(({ outcome, results, saved }) => {
    const context = { k: "lookup", results: Array.isArray(results) ? results : [] };
    const receipt = saved ? nxLookupText(" Guardei a busca para avaliação.", " I saved the search for review.") : "";
    let message;
    if (outcome === "match" && results[0]?.kind === "token") {
      message = nxLookupOffMap(results[0]);
    } else if (outcome === "match") {
      message = nxLookupText("Encontrei um contrato compatível. O link para conferir o par está abaixo.",
        "I found a matching contract. The link to check its pair is below.");
    } else if (outcome === "ambiguous") {
      message = nxLookupText("Encontrei mais de um contrato compatível. Confira a rede e o contrato de cada resultado.",
        "I found multiple matching contracts. Check the network and contract for each result.");
    } else if (outcome === "activity_found") {
      const networks = results.filter((item) => item.active === true).map((item) => nxLookupNetworks[item.chain]).filter(Boolean);
      message = nxLookupText(`Encontrei transações de saída em ${networks.join(", ")}. Os exploradores estão abaixo.`,
        `I found outgoing transactions on ${networks.join(", ")}. The explorers are below.`);
    } else if (outcome === "activity_unconfirmed") {
      message = nxLookupText("A consulta não confirmou transações de saída. Você pode abrir os exploradores abaixo.",
        "The lookup did not confirm outgoing transactions. You can open the explorers below.");
    } else if (outcome === "not_found" && query.kind === "address") {
      message = nxLookupText("Não encontrei um par para esse endereço. Você quer verificar uma carteira ou o contrato de um token?",
        "I did not find a pair for that address. Do you want to look up a wallet or a token contract?");
      context.chips = [
        [nxLookupText("Carteira", "Wallet"), "wallet " + query.reference],
        [nxLookupText("Contrato", "Token contract"), "token " + query.reference],
      ];
    } else if (outcome === "not_found") {
      message = nxLookupText("Não encontrei um par compatível nas redes consultadas. Tente o contrato e a rede se tiver esses dados.",
        "I did not find a matching pair on the networks I checked. Try the contract and network if you have them.");
    } else if (outcome === "limited") {
      message = nxLookupText("Você pode tentar a busca novamente em instantes.", "You can try the search again in a moment.");
    } else {
      message = nxLookupText("A consulta à fonte está indisponível agora.", "The data source is unavailable right now.");
    }
    show(message + receipt, context);
  }).catch(() => show(nxLookupText("A busca está indisponível agora. Você ainda pode explorar o mapa e o Cabals.",
    "Search is unavailable right now. You can still explore the map and Cabals."), { k: "network" }));
  return true;
}

// A token that is not on the map did not pass the NEXORA filter (or was not checked yet): never a score, never a buy
// button. The numbers come from the public pair, so the visitor sees why (owner, 19/12/2026: "$3 de liquidez").
function nxLookupOffMap(result) {
  const money = (v) => Number.isFinite(v) ? "US$ " + new Intl.NumberFormat("en-US", { notation: v >= 1e4 ? "compact" : "standard",
    maximumFractionDigits: v >= 1e4 ? 1 : 0 }).format(v) : "—";
  const min = (typeof nxV3 === "object" && nxV3 && nxV3.gate) || {};
  const minLiq = min.minLiquidity || 2000, minVol = min.minVolume24h || 5000;
  const why = [];
  if (Number.isFinite(result.liquidity) && result.liquidity < minLiq) why.push(nxLookupText("liquidez abaixo do mínimo", "liquidity below the minimum"));
  if (Number.isFinite(result.volume24) && result.volume24 < minVol) why.push(nxLookupText("volume de 24h baixo", "low 24h volume"));
  if (result.buys1h === 0) why.push(nxLookupText("nenhuma compra na última hora", "no buys in the last hour"));
  if (Number.isFinite(result.fdv) && result.fdv > (min.maxFdv || 1e6)) why.push(nxLookupText("valor acima do teto: a NEXORA procura token barato", "value above the ceiling: NEXORA looks for cheap tokens"));
  const facts = nxLookupText(`Liquidez ${money(result.liquidity)} · volume 24h ${money(result.volume24)}`,
    `Liquidity ${money(result.liquidity)} · 24h volume ${money(result.volume24)}`) +
    (Number.isFinite(result.buys1h) ? nxLookupText(` · compras na última hora ${result.buys1h}`, ` · buys in the last hour ${result.buys1h}`) : "");
  return nxLookupText(`$${result.symbol || "TOKEN"} não está no mapa: está fora do filtro da NEXORA`, `$${result.symbol || "TOKEN"} is not on the map: it is outside the NEXORA filter`) +
    (why.length ? " (" + why.join(", ") + ")" : nxLookupText(" (não passou nas checagens ou ainda não foi checado)", " (it failed the checks or was not checked yet)")) + ". " +
    facts + ". " + nxLookupText("Não abro compra para token fora do filtro. O botão do par, abaixo, serve só para conferir.",
      "I don't open a buy for a token outside the filter. The pair link below is only for checking.");
}

function nxMandyLookupLinks(results) {
  return results.flatMap((result) => {
    const network = nxLookupNetworks[result.chain];
    const address = result.address;
    if (!Object.hasOwn(nxLookupNetworks, result.chain) || !nxLookupAddress.test(address)) return [];
    const label = address.slice(0, 6) + "…" + address.slice(-4);
    if (result.kind === "token" && nxLookupAddress.test(result.pair)) {
      const source = result.source === "geckoterminal" ? "https://www.geckoterminal.com/" + result.chain + "/pools/"
        : "https://dexscreener.com/" + result.chain + "/";
      return [{ href: source + result.pair,
        l: [result.symbol || "TOKEN", network, label, "↗"].join(" · ") }];
    }
    if (result.kind === "wallet" && NXEX[result.chain]) {
      return [{ href: NXEX[result.chain] + address, l: network + " · " + label + " ↗" }];
    }
    return [];
  });
}
