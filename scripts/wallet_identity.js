// NEXORA wallet identity (V0.2): one metadata source (NXID, built by scripts/wallet_identity.py from
// risk-intelligence/wallet-labels.mjs + convergence.mjs) and one set of helpers used by every surface:
// ranking, filters, Bubble Map, wallet and token panels, terminal map, Mandy cards and cabals.
// Labels are cumulative: SMART MONEY (lime), WHALE (cobalt), INFLUENCER (violet) + FOMO (verified profile).
// Nothing here guesses: no entry in NXID.ix => no label, no photo, no profile button.
// Prefix nxId / NXID. This file is stripped of comments and indentation by the build (wallet_identity.py).
const NXIDB = {SM: 1, WH: 2, IN: 4, FO: 8};
const NXIDT = {
  en: {sm: "SMART MONEY", wh: "WHALE", in: "INFLUENCER", fo: "FOMO", all: "ALL WALLETS", fot: "FOMO TRADERS", roi: "HIGH ROI", acc: "RECENT ACCUMULATION",
    wis: "INFLUENCERS", whs: "WHALES", open: "OPEN FOMO PROFILE", join: "JOIN FOMO VIA NEXORA", graph: "OPEN IN GRAPH ›", demo: "DEMO",
    demoBan: "DEMO MODE · FICTIONAL IDENTITIES ON SNAPSHOT WALLETS · NOT REAL PROFILES · NOT FOR PRODUCTION",
    demoClick: "Demo mode: this is a fictional profile, so there is no real FOMO page to open.",
    filt: "FILTER", srch: "Search @handle or 0x…", none: "No wallet matches these filters.", noneWhy: "Labels need verified evidence; live feeds are not connected yet, so most filters are empty. Zero is a valid result.",
    ident: "WALLET IDENTITY", verified: "VERIFIED", score: "NEXORA SCORE", snap: "SNAPSHOT", roiR: "REALIZED ROI", pnlR: "REALIZED PNL", win: "WIN RATE",
    fol: "PUBLIC FOLLOWERS", upd: "LAST UPDATE", net: "NETWORK", addr: "ADDRESS", copy: "COPY", copied: "COPIED", notv: "NOT VERIFIED",
    hold: "CURRENT TOKENS", trades: "LATEST BUYS & SELLS", hist: "OPERATIONS HISTORY", plat: "OTHER PUBLIC PROFILES", selfrep: "SELF-REPORTED",
    src: "SOURCE", feed: "Needs the live position feed (not connected yet).", lead: "Third-party labels are leads, not proof. Labels never change the Nexora Score.",
    conv: "INFLUENCER CONVERGENCE", sup: "SUPPRESSED · TOKEN DID NOT PASS SAFETY", risk: "RISK FLAGS", buyers: "VERIFIED BUYERS (PAID, STILL HOLDING)",
    creators: "INFLUENCERS (PEOPLE)", clusters: "INFLUENCER CLUSTERS", smi: "SMART MONEY", whi: "WHALES", ment: "MENTIONS ONLY (NOT BUYS)",
    st: "TOKEN SAFETY", entry: "ENTRY", netb: "NET BUY", ago: "AGO", overlap: "OVERLAP", ovsi: "SMART MONEY ∩ INFLUENCER", ovsw: "SMART MONEY ∩ WHALE",
    convNote: "People, not wallets: wallets of the same creator or funding cluster count once. Promotion without an on-chain buy adds nothing. Social signals never override the safety filter.",
    SMART_MONEY_CONVERGENCE: "SMART MONEY CONVERGENCE", INFLUENCER_CONVERGENCE: "INFLUENCER CONVERGENCE", WHALE_ACCUMULATION: "WHALE ACCUMULATION",
    EARLY_CONVICTION: "EARLY CONVICTION", DISTRIBUTION_ALERT: "DISTRIBUTION ALERT", CABAL_WARNING: "CABAL WARNING",
    APPROVED: "APPROVED", QUARANTINE: "QUARANTINE", REJECTED: "REJECTED", UNKNOWN: "NOT EVALUATED", disc: "Disclosure",
    more: "MORE", sold: "EXITED", side: "PUBLIC PROFILE", fx: "FOMO TRADER", fxn: "Outside the Nexora Top 50 · picked at random among verified FOMO profiles · not a ranking",
    fxleg: "● FOMO TRADERS IN THE BUBBLE MAP · PICKED AT RANDOM · NO RANKING · GOLD LINE = HOLDS THE TOKEN", fxh: "FOMO TRADERS", close: "Close"},
  pt: {sm: "SMART MONEY", wh: "BALEIA", in: "INFLUENCER", fo: "FOMO", all: "TODAS AS CARTEIRAS", fot: "TRADERS NO FOMO", roi: "ROI ALTO", acc: "ACUMULAÇÃO RECENTE",
    wis: "INFLUENCERS", whs: "BALEIAS", open: "ABRIR PERFIL NO FOMO", join: "ENTRAR NO FOMO PELA NEXORA", graph: "ABRIR NO GRÁFICO ›", demo: "DEMO",
    demoBan: "MODO DEMONSTRAÇÃO · IDENTIDADES FICTÍCIAS EM CARTEIRAS DO SNAPSHOT · NÃO SÃO PERFIS REAIS · NÃO PUBLICAR",
    demoClick: "Modo demonstração: este perfil é fictício, então não há página real no FOMO para abrir.",
    filt: "FILTRO", srch: "Buscar @perfil ou 0x…", none: "Nenhuma carteira com esses filtros.", noneWhy: "As etiquetas exigem evidência verificada; os dados ao vivo ainda não estão ligados, então a maioria dos filtros fica vazia. Zero é um resultado válido.",
    ident: "IDENTIDADE DA CARTEIRA", verified: "VERIFICADO", score: "NEXORA SCORE", snap: "SNAPSHOT", roiR: "ROI REALIZADO", pnlR: "PNL REALIZADO", win: "TAXA DE ACERTO",
    fol: "SEGUIDORES PÚBLICOS", upd: "ÚLTIMA ATUALIZAÇÃO", net: "REDE", addr: "ENDEREÇO", copy: "COPIAR", copied: "COPIADO", notv: "NÃO VERIFICADO",
    hold: "TOKENS ATUAIS", trades: "ÚLTIMAS COMPRAS E VENDAS", hist: "HISTÓRICO DE OPERAÇÕES", plat: "OUTROS PERFIS PÚBLICOS", selfrep: "AUTODECLARADO",
    src: "FONTE", feed: "Precisa dos dados de posições ao vivo (ainda não ligados).", lead: "Etiquetas de terceiros são pistas, não prova. Etiquetas nunca mudam o Nexora Score.",
    conv: "CONVERGÊNCIA DE INFLUENCERS", sup: "SUSPENSO · O TOKEN NÃO PASSOU NA SEGURANÇA", risk: "ALERTAS DE RISCO", buyers: "COMPRADORES VERIFICADOS (PAGOS, AINDA SEGURANDO)",
    creators: "INFLUENCIADORES (PESSOAS)", clusters: "GRUPOS DE INFLUENCIADORES", smi: "SMART MONEY", whi: "BALEIAS", ment: "SÓ DIVULGAÇÃO (SEM COMPRA)",
    st: "SEGURANÇA DO TOKEN", entry: "ENTRADA", netb: "COMPRA LÍQUIDA", ago: "ATRÁS", overlap: "SOBREPOSIÇÃO", ovsi: "SMART MONEY ∩ INFLUENCER", ovsw: "SMART MONEY ∩ BALEIA",
    convNote: "Pessoas, não carteiras: carteiras do mesmo criador ou do mesmo grupo de financiamento contam uma vez. Divulgação sem compra on-chain não soma nada. Sinal social nunca passa por cima do filtro de segurança.",
    SMART_MONEY_CONVERGENCE: "CONVERGÊNCIA DE SMART MONEY", INFLUENCER_CONVERGENCE: "CONVERGÊNCIA DE INFLUENCERS", WHALE_ACCUMULATION: "ACUMULAÇÃO DE BALEIAS",
    EARLY_CONVICTION: "CONVICÇÃO ANTECIPADA", DISTRIBUTION_ALERT: "ALERTA DE DISTRIBUIÇÃO", CABAL_WARNING: "ALERTA DE CABALA",
    APPROVED: "APROVADO", QUARANTINE: "QUARENTENA", REJECTED: "REPROVADO", UNKNOWN: "NÃO AVALIADO", disc: "Aviso",
    more: "MAIS", sold: "SAIU", side: "PERFIL PÚBLICO", fx: "TRADER NO FOMO", fxn: "Fora do Top 50 da Nexora · sorteado entre perfis verificados no FOMO · não é ranking",
    fxleg: "● TRADERS DO FOMO NO MAPA · SORTEADOS · SEM RANKING · DOURADA = SEGURA O TOKEN", fxh: "TRADERS NO FOMO", close: "Fechar"}
};
function nxIdL() { let l = ""; try { l = NXI.lang; } catch (e) {} if (!l) l = /^pt/i.test(document.documentElement.lang || "") ? "pt" : "en"; return l === "pt" ? "pt" : "en"; }
function nxIdT(k) { const d = NXIDT[nxIdL()]; return d[k] != null ? d[k] : NXIDT.en[k] != null ? NXIDT.en[k] : k; }
function nxIdE(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]); }
function nxId$(v) { v = +v || 0; const a = Math.abs(v), s = v < 0 ? "−" : ""; return s + (a >= 1e6 ? "$" + (a / 1e6).toFixed(1) + "M" : a >= 1e3 ? "$" + (a / 1e3).toFixed(a >= 1e4 ? 0 : 1) + "K" : "$" + Math.round(a)); }
function nxIdAgo(sec) { const m = Math.max(0, Math.round((Date.now() / 1e3 - sec) / 60)); return m < 60 ? m + "M" : m < 2880 ? Math.round(m / 60) + "H" : Math.round(m / 1440) + "D"; }
function nxIdDate(sec) { if (!sec) return "—"; const d = new Date(sec * 1e3); return d.toISOString().slice(0, 16).replace("T", " ") + " UTC"; }
// safe URL check (client side too: the build already validated every link)
function nxIdU(u, hosts) { try { const x = new URL(u); return x.protocol === "https:" && (!hosts || hosts.includes(x.hostname)) ? x.href : ""; } catch (e) { return ""; } }

// ---- lookup with expiry: a label disappears when its evidence is older than the policy allows
const NXIDC = {};
function nxIdGet(a) {
  if (!a || !NXID.on) return null;
  const k = String(a).toLowerCase(), r = NXID.ix[k];
  if (!r) return null;
  const now = Date.now() / 1e3, c = NXIDC[k];
  if (c && now - c.t < 60) return c.v;
  let lab = 0;
  [NXIDB.SM, NXIDB.WH, NXIDB.IN, NXIDB.FO].forEach((b, j) => { if ((r.l & b) && (r.u[j] || 0) > now) lab |= b; });
  const v = lab ? Object.assign({}, r, {k, lab, f: lab & NXIDB.FO ? r.f : ""}) : null;
  NXIDC[k] = {t: now, v};
  return v;
}
function nxIdWal(addr) { const k = String(addr || "").toLowerCase(); return ee.find(w => w.full && w.full.toLowerCase() === k) || null; }
function nxIdTok(addr) { const k = String(addr || "").toLowerCase(); return te.find(t => t.full && t.full.toLowerCase() === k) || null; }
function nxIdName(d) { return d.h ? d.h : d.n ? d.n : ""; }

// ---- small pieces
function nxIdChips(d, small) {
  if (!d) return "";
  let h = "";
  if (d.lab & NXIDB.SM) h += `<i class="sm">${nxIdT("sm")}</i>`;
  if (d.lab & NXIDB.WH) h += `<i class="wh">${nxIdT("wh")}</i>`;
  if (d.lab & NXIDB.IN) h += `<i class="in">${nxIdT("in")}</i>`;
  if (d.lab & NXIDB.FO) h += `<i class="fo"><img src="${NXID.logo}" alt="" width="12" height="12">FOMO</i>`;
  if (NXID.m === "demo") h += `<i class="dm">${nxIdT("demo")}</i>`;
  return `<span class="nxid-ch${small ? " s" : ""}" data-noi18n>${h}</span>`;
}
function nxIdPhoto(d, cls) {
  const ini = nxIdE((nxIdName(d) || "?").replace(/^@/, "").slice(0, 1).toUpperCase());
  const img = d.a ? `<img class="av" src="${nxIdE(d.a)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">` : "";
  const fo = d.lab & NXIDB.FO ? `<img class="fo" src="${NXID.logo}" alt="FOMO" width="20" height="20">` : "";
  const ring = ["r-sm", "r-wh", "r-in"].filter((c, j) => d.lab & [1, 2, 4][j]).join(" ");
  return `<span class="nxid-ph ${cls || ""} ${ring}" aria-hidden="true"><b>${ini}</b>${img}${fo}</span>`;
}
// FOMO button: the verified profile, opened directly (never the referral). Demo profiles have no URL.
function nxIdFoBtn(d, cls) {
  if (!(d.lab & NXIDB.FO)) return "";
  const u = nxIdU(d.f, ["fomo.family"]), big = /\b(lg|wm)\b/.test(cls || "");
  const inner = big && NXID.wm ? `<img src="${NXID.logo}" alt="" width="36" height="36"><span class="tx">${NXID.wm}<span>${nxIdT("open")}</span></span><em>↗</em>`
    : `<img src="${NXID.logo}" alt="" width="18" height="18"><span>${nxIdT("open")}</span><em>↗</em>`;
  if (u) return `<a class="nxid-fob ${cls || ""}" href="${nxIdE(u)}" target="_blank" rel="noopener noreferrer" data-noi18n>${inner}</a>`;
  return NXID.m === "demo" ? `<button type="button" class="nxid-fob ${cls || ""}" data-iddemo data-noi18n>${inner}<small>${nxIdT("demo")}</small></button>` : "";
}
function nxIdJoin() {
  const r = NXID.ref;
  if (!r || !nxIdU(r.u, ["fomo.family"])) return "";
  return `<div class="nxid-join" data-noi18n><a class="nxid-jb" href="${nxIdE(r.u)}" target="_blank" rel="noopener noreferrer">${nxIdT("join")} ↗</a><small>${nxIdE(nxIdL() === "pt" ? r.dp : r.de)}</small></div>`;
}
function nxIdTo(d, html, cls) {
  const u = d.lab & NXIDB.FO ? nxIdU(d.f, ["fomo.family"]) : "";
  if (u) return `<a class="${cls}" href="${nxIdE(u)}" target="_blank" rel="noopener noreferrer" data-idstop title="${nxIdT("open")}">${html}</a>`;
  if (NXID.m === "demo" && d.lab & NXIDB.FO) return `<button type="button" class="${cls}" data-iddemo title="${nxIdT("open")}">${html}</button>`;
  return `<span class="${cls}">${html}</span>`;
}
// face + handle + dots: for table rows and lists
function nxIdMini(addr) {
  const d = nxIdGet(addr);
  if (!d) return "";
  const dots = ["sm", "wh", "in"].filter((c, j) => d.lab & [1, 2, 4][j]).map(c => `<i class="${c}"></i>`).join("");
  const nm = nxIdName(d);
  const face = (d.a || d.lab & NXIDB.FO ? nxIdPhoto(d, "xs") : "") + (nm ? `<b>${nxIdE(nm)}</b>` : "");
  return `<span class="nxid-mini" data-noi18n>${face ? nxIdTo(d, face, "pf") : ""}<span class="dots">${dots}</span>${NXID.m === "demo" ? `<em>${nxIdT("demo")}</em>` : ""}</span>`;
}
function nxIdTip(addr) { const d = nxIdGet(addr); return d ? `<span class="nxid-tip">${nxIdE(nxIdName(d))} ${nxIdChips(d, 1)}</span>` : ""; }

// ---- compact card (Mandy answers, convergence buyers, cabals)
function nxIdCard(addr, o) {
  const d = nxIdGet(addr);
  if (!d) return "";
  o = o || {};
  const w = nxIdWal(addr), nm = nxIdName(d), fo = d.lab & NXIDB.FO ? nxIdU(d.f, ["fomo.family"]) : "";
  const ph = nxIdTo(d, nxIdPhoto(d, "md"), "pl");
  const hn = nm ? nxIdTo(d, nxIdE(nm), "hn") : `<b class="hn">${nxIdE(w ? w.a : addr.slice(0, 6) + "…" + addr.slice(-4))}</b>`;
  const kv = [];
  w && kv.push(`${nxIdT("score")} <b>${w.s.toFixed(1)}</b>`);
  d.r != null && kv.push(`ROI <b>${d.r >= 0 ? "+" : ""}${Math.round(d.r)}%</b>`);
  o.extra && kv.push(o.extra);
  const links = (d.ln || []).slice(0, 4).map(l => nxIdLink(l, 1)).join("");
  const graph = w ? `<button type="button" class="nxid-gb" data-idgraph="${w.id}">${nxIdT("graph")}</button>` : "";
  return `<div class="nxid-card${fo || NXID.m === "demo" && d.lab & NXIDB.FO ? " fo" : ""}" data-noi18n>${ph}<div class="bd"><div class="nm">${hn}${nxIdChips(d, 1)}</div>`
    + `${kv.length ? `<div class="nxid-kv">${kv.join(" · ")}</div>` : ""}<div class="ac">${nxIdFoBtn(d, "sm")}${graph}${links}</div></div></div>`;
}
const NXIDP = {x: "X", basedbot: "BASEDBOT", coingecko: "COINGECKO", okx: "OKX", debank: "DEBANK", explorer: "EXPLORER", other: "LINK"};
function nxIdLink(l, small) {
  const u = nxIdU(l[1]);
  if (!u && NXID.m === "demo") return `<button type="button" class="nxid-lk${small ? " s" : ""}" data-iddemo>${NXIDP[l[0]] || "LINK"} ↗ <small>${nxIdT("demo")}</small></button>`;
  if (!u) return "";
  return `<a class="nxid-lk${small ? " s" : ""}" href="${nxIdE(u)}" target="_blank" rel="noopener noreferrer">${NXIDP[l[0]] || "LINK"}${l[2] ? ` <small>${nxIdT("selfrep")}</small>` : ""} ↗</a>`;
}

// ---- details (links, stats, history): one small file, downloaded only when a profile opens, then cached
let NXIDD = null, NXIDDp = null;
function nxIdDet() {
  if (NXIDD) return Promise.resolve(NXIDD);
  if (!NXID.det) return Promise.resolve(NXIDD = {});
  return NXIDDp || (NXIDDp = fetch(NXID.det).then(r => r.json()).then(j => NXIDD = j).catch(() => (NXIDDp = null, {})));
}

// ---- side panel (WALLET PROFILE): photo, handle, labels and the FOMO button right next to the graph
function nxIdSide(w) {
  const d = w && nxIdGet(w.full);
  if (!d) return "";
  return `<div class="nxid-side" data-noi18n><div class="tp">${nxIdTo(d, nxIdPhoto(d, "lg"), "pl")}<div><span class="k">${nxIdT("side")}</span>${nxIdTo(d, nxIdE(nxIdName(d) || w.a), "hn")}</div></div>${nxIdChips(d)}${nxIdFoBtn(d, "wm")}</div>`;
}
// Mandy terminal, right panel (WALLET PROFILE): the same identity block, compact
function nxIdMtSide(w) {
  const d = w && nxIdGet(w.full);
  if (!d) return "";
  return `<div class="nxid-mts" data-noi18n><div class="tp">${nxIdTo(d, nxIdPhoto(d, "md"), "pl")}<div class="bd">${nxIdName(d) ? nxIdTo(d, nxIdE(nxIdName(d)), "hn") : ""}${nxIdChips(d, 1)}</div></div>${nxIdFoBtn(d, "sm")}</div>`;
}
// ---- full profile section (wallet view)
function nxIdProf(w) {
  const d = w && nxIdGet(w.full);
  if (!d) return "";
  queueMicrotask(() => nxIdFill(w.full));
  const fo = d.lab & NXIDB.FO ? nxIdU(d.f, ["fomo.family"]) : "";
  const net = {elysium: "ELYSIUM", robinhood: "ROBINHOOD", base: "BASE", eth: "ETHEREUM"}[w.net] || String(w.net || "").toUpperCase();
  const big = nxIdTo(d, nxIdPhoto(d, "xl"), "pl");
  const nm = nxIdName(d);
  const head = `<div class="nxid-hd">${big}<div class="who">${d.n && d.h ? `<span class="dn">${nxIdE(d.n)}</span>` : ""}`
    + `${nm ? nxIdTo(d, nxIdE(nm), "hn") : ""}`
    + `${nxIdChips(d)}<div class="ad"><span>${nxIdT("addr")}</span><code>${nxIdE(w.full)}</code><button type="button" class="nxid-cp" data-idcopy="${nxIdE(w.full)}">${nxIdT("copy")}</button></div>`
    + `<div class="ad"><span>${nxIdT("net")}</span><b>${net}</b><span>${nxIdT("score")}</span><b>${w.s.toFixed(1)}</b><small>${nxIdT("snap")}</small></div></div>`
    + `<div class="cta">${nxIdFoBtn(d, "lg")}${nxIdJoin()}</div></div>`;
  const body = `<div class="nxid-more" data-idmore="${nxIdE(w.full)}"><div class="nxid-load"></div></div>`;
  return `<section class="sec nxid-sec" data-noi18n><div class="ln"></div><div class="frame"><div class="sh"><h3>${nxIdT("ident")}</h3><span class="demo">${NXID.m === "demo" ? nxIdT("demo") : nxIdT("verified")}</span></div><div class="sb">${head}${body}</div></div></section>`;
}
function nxIdStat(k, v, note) { return `<div class="stt"><b>${nxIdT(k)}</b><span>${v}</span>${note ? `<small>${note}</small>` : ""}</div>`; }
function nxIdFill(addr) {
  nxIdDet().then(D => {
    const el = document.querySelector(`[data-idmore="${addr}"]`);
    if (!el) return;
    const k = addr.toLowerCase(), x = D[k] || {}, s = x.st || null, f = x.fl || null, nv = `<em class="nv">${nxIdT("notv")}</em>`;
    const pct = v => v == null ? nv : (v >= 0 ? "+" : "") + (Math.abs(v) >= 1e3 ? Math.round(v).toLocaleString("en-US") : v.toFixed(1)) + "%";
    let h = `<div class="nxid-stats">${nxIdStat("roiR", s ? pct(s.roi) : nv)}${nxIdStat("pnlR", s && s.pnl != null ? nxId$(s.pnl) : nv)}`
      + `${nxIdStat("win", s && s.win != null ? Math.round(100 * s.win) + "%" : nv, s && s.cp != null ? s.cp + " CLOSED" : "")}`
      + `${nxIdStat("fol", f ? Number(f.n).toLocaleString("en-US") : nv, f ? nxIdE(f.src || "") : "")}${nxIdStat("upd", x.up ? nxIdDate(x.up) : "—")}</div>`;
    const tl = (rows, cols) => rows && rows.length ? `<div class="scroll"><table class="nxid-tb"><tbody>${rows.map(r => `<tr>${cols(r)}</tr>`).join("")}</tbody></table></div>` : `<p class="note">${nxIdT("feed")}</p>`;
    h += `<div class="nxid-cols"><div><h4>${nxIdT("hold")}</h4>${tl(x.hold, r => `<td>${nxIdE(r[0])}</td><td class="n">${nxId$(r[1])}</td>`)}</div>`
      + `<div><h4>${nxIdT("trades")}</h4>${tl(x.tr, r => `<td>${nxIdAgo(r[0])} ${nxIdT("ago")}</td><td><span class="pill ${r[1] === "SELL" ? "s" : "b"}">${r[1]}</span></td><td>${nxIdE(r[2])}</td><td class="n">${nxId$(r[3])}</td>`)}</div></div>`;
    const lk = (x.ln || nxIdGet(addr) && nxIdGet(addr).ln || []).map(l => nxIdLink(l)).join("");
    const w = nxIdWal(addr), ex = {elysium: "https://elysium.kinetiq.xyz/explorer/address/", robinhood: "https://robinhoodchain.blockscout.com/address/", base: "https://basescan.org/address/", eth: "https://etherscan.io/address/"}[w && w.net];
    const base = `<a class="nxid-lk" href="https://debank.com/profile/${nxIdE(addr)}" target="_blank" rel="noopener noreferrer">DEBANK ↗</a>${ex ? `<a class="nxid-lk" href="${ex}${nxIdE(addr)}" target="_blank" rel="noopener noreferrer">EXPLORER ↗</a>` : ""}`;
    h += `<div class="nxid-plat"><h4>${nxIdT("plat")}</h4><div>${lk}${base}</div></div>`;
    const src = (x.src || []).map(z => z[1] && nxIdU(z[1]) ? `<a href="${nxIdE(z[1])}" target="_blank" rel="noopener noreferrer">${nxIdE(z[0])} ↗</a>` : nxIdE(z[0])).join(" · ");
    h += `<p class="note">${src ? nxIdT("src") + ": " + src + " · " : ""}${nxIdT("lead")}</p>`;
    el.innerHTML = h;
  });
}

// ---- token: side panel faces + convergence section
function nxIdCv(t) { return t && t.full && NXID.cv[t.full.toLowerCase()] || null; }
function nxIdFaces(c, n) {
  const ws = [];
  (c.b || []).forEach(b => b.w.forEach(a => { const d = nxIdGet(a); d && (d.lab & (NXIDB.IN | NXIDB.FO)) && !ws.some(x => x.t && x.t === d.t) && ws.push(d); }));
  return ws.slice(0, n).map(d => `<button type="button" class="nxid-face" data-idcard="${nxIdE(d.k)}" title="${nxIdE(nxIdName(d))}">${nxIdPhoto(d, "sm")}</button>`).join("");
}
function nxIdPill(code, kind) { return `<span class="nxid-ind ${kind}">${nxIdT(code)}</span>`; }
function nxIdTokSide(t) {
  const c = nxIdCv(t);
  if (!c) return "";
  const inds = c.i.map(x => nxIdPill(x, "on")).concat(c.s.map(x => nxIdPill(x.code, "off")), c.rf.map(x => nxIdPill(x, "rk"))).join("");
  const f = nxIdFaces(c, 6);
  return `<div class="nxid-tside" data-noi18n>${f ? `<div class="fc">${f}</div>` : ""}${inds ? `<div class="pl">${inds}</div>` : ""}</div>`;
}
function nxIdConvSec(t) {
  const c = nxIdCv(t);
  if (!c) return "";
  const n = c.n, L = nxIdT;
  const stat = `<span class="nxid-st ${c.st.toLowerCase()}">${L("st")}: ${L(c.st)}</span>`;
  const inds = (c.i.length ? c.i.map(x => nxIdPill(x, "on")).join("") : "")
    + (c.s.length ? `<div class="supr"><small>${L("sup")}</small>${c.s.map(x => nxIdPill(x.code, "off")).join("")}</div>` : "")
    + (c.rf.length ? `<div class="supr"><small>${L("risk")}</small>${c.rf.map(x => nxIdPill(x, "rk")).join("")}</div>` : "");
  const cnt = [["creators", n.influencer_creators], ["clusters", n.influencer_independent_clusters], ["smi", n.smart_money_independent], ["whi", n.whales_independent], ["ment", c.so]]
    .map(([k, v]) => `<div class="stt"><b>${L(k)}</b><span>${v}</span></div>`).join("");
  const ov = `<p class="note">${L("overlap")}: ${L("ovsi")} ${c.ov.smart_money_and_influencer} · ${L("ovsw")} ${c.ov.smart_money_and_whale}</p>`;
  const buyers = (c.b || []).filter(b => b.w.some(a => nxIdGet(a))).map(b => {
    const a = b.w.find(a => nxIdGet(a)), extra = `${L("entry")} ${b.fb ? nxIdAgo(b.fb) + " " + L("ago") : "—"}${b.ev ? " @ " + nxId$(b.ev) : ""} · ${L("netb")} ${nxId$(b.usd)}${b.w.length > 1 ? " · " + b.w.length + " WALLETS" : ""}`;
    return nxIdCard(a, {extra});
  }).join("");
  const sellers = (c.sl || []).map(s => s.find(a => nxIdGet(a))).filter(Boolean).map(a => nxIdCard(a, {extra: `<span class="nxid-ind rk">${L("sold")}</span>`})).join("");
  return `<section class="sec nxid-sec" data-noi18n><div class="ln"></div><div class="frame"><div class="sh"><h3>${L("conv")}</h3><span class="demo">${NXID.m === "demo" ? L("demo") : nxIdDate(NXID.g)}</span></div><div class="sb">`
    + `<div class="nxid-cvh">${stat}<div class="inds">${inds}</div></div><div class="nxid-stats">${cnt}</div>${ov}`
    + `${buyers ? `<h4 class="nxid-h4">${L("buyers")}</h4><div class="nxid-cards">${buyers}</div>` : ""}${sellers ? `<h4 class="nxid-h4">${L("DISTRIBUTION_ALERT")}</h4><div class="nxid-cards">${sellers}</div>` : ""}`
    + `<p class="note">${L("convNote")}${c.tr && c.tr.length ? " · " + nxIdE(c.tr.join(", ")) : ""}</p></div></div></section>`;
}

// ---- filters (cumulative, combinable) over the ranking table + Bubble Map overview
const NXIDF = {f: new Set(), q: ""};
const NXIDFK = [["sm", "sm"], ["wh", "whs"], ["in", "wis"], ["fo", "fot"], ["roi", "roi"], ["acc", "acc"]];
function nxIdOk(w) {
  const q = NXIDF.q, d = nxIdGet(w.full);
  if (q) { const hay = (w.full + " " + w.a + " " + (d ? (d.h || "") + " " + (d.n || "") : "")).toLowerCase(); if (!hay.includes(q)) return !1; }
  for (const f of NXIDF.f) {
    if (!d) return !1;
    if (f === "sm" && !(d.lab & NXIDB.SM) || f === "wh" && !(d.lab & NXIDB.WH) || f === "in" && !(d.lab & NXIDB.IN) || f === "fo" && !(d.lab & NXIDB.FO)) return !1;
    if (f === "roi" && !d.x) return !1;
    if (f === "acc" && !((d.z || 0) > Date.now() / 1e3)) return !1;
  }
  return !0;
}
function nxIdFB() {
  queueMicrotask(nxIdFApply);
  const cnt = k => ee.filter(w => { const d = nxIdGet(w.full); return d && (k === "sm" ? d.lab & 1 : k === "wh" ? d.lab & 2 : k === "in" ? d.lab & 4 : k === "fo" ? d.lab & 8 : k === "roi" ? d.x : (d.z || 0) > Date.now() / 1e3); }).length;
  const b = (k, l, n) => `<button type="button" class="nxid-fb ${k}${k === "all" ? (NXIDF.f.size ? "" : " on") : NXIDF.f.has(k) ? " on" : ""}" data-idf="${k}" aria-pressed="${k === "all" ? !NXIDF.f.size : NXIDF.f.has(k)}">${k === "fo" ? `<img src="${NXID.logo}" alt="" width="12" height="12">` : ""}${nxIdT(l)}${n != null ? `<b>${n}</b>` : ""}</button>`;
  return `<div class="nxid-fbar" data-idfbar data-noi18n><div class="row">${b("all", "all", ee.length)}${NXIDFK.map(([k, l]) => b(k, l, cnt(k))).join("")}</div>`
    + `<input type="search" class="nxid-q" placeholder="${nxIdT("srch")}" value="${nxIdE(NXIDF.q)}" aria-label="${nxIdT("srch")}" data-idq>${NXID.m === "demo" ? `<div class="nxid-ban">${nxIdT("demoBan")}</div>` : ""}</div>`;
}
function nxIdFApply() {
  const bar = document.querySelector("[data-idfbar]"), on = NXIDF.f.size || NXIDF.q;
  if (bar) {
    const tb = bar.parentElement.querySelector("tbody");
    let n = 0;
    tb && tb.querySelectorAll("tr[data-hl]").forEach(r => { const w = ae[r.dataset.hl], ok = !w || nxIdOk(w); r.hidden = !ok; ok && n++; });
    let em = bar.parentElement.querySelector(".nxid-empty");
    if (!n && tb) { if (!em) { em = document.createElement("p"); em.className = "nxid-empty"; bar.parentElement.appendChild(em); } em.innerHTML = `<b>${nxIdT("none")}</b> ${nxIdT("noneWhy")}`; }
    else em && em.remove();
    bar.querySelectorAll("[data-idf]").forEach(x => { const k = x.dataset.idf, o = k === "all" ? !NXIDF.f.size : NXIDF.f.has(k); x.classList.toggle("on", o); x.setAttribute("aria-pressed", o); });
  }
  const g = document.getElementById("g");
  if (g) {
    g.classList.toggle("nxid-f", !!on);
    g.querySelectorAll(".node.wallet").forEach(e => { const w = ae[e.dataset.id]; e.classList.toggle("nxid-ok", !!(on && w && nxIdOk(w))); });
    g.querySelectorAll(".nxfx").forEach(e => { const a = e.dataset.idfx; e.classList.toggle("nxid-ok", !!(on && nxIdOk({full: a, a: nxIdShort(a)}))); });
  }
}

// ---- Bubble Map (page): concentric rings + photo inside the sphere + FOMO badge. Photos load when the map is on screen.
function nxIdG(g, w, r) {
  try { nxIdG1(g, w, r); } catch (e) {}   // never break the graph
}
function nxIdG1(g, w, r) {
  const d = nxIdGet(w.full);
  if (!d) return;
  const NS = "http://www.w3.org/2000/svg", kids = [...g.children], before = kids.find(c => c.classList.contains("sel")) || kids.find(c => c.tagName === "text") || null, mk = (t, at) => { const e = document.createElementNS(NS, t); for (const k in at) e.setAttribute(k, at[k]); g.insertBefore(e, before); return e; };
  g.classList.add("nxid-n");
  d.a && g.classList.add("nxid-p");
  let k = 0;
  [[1, "sm"], [2, "wh"], [4, "in"]].forEach(([b, c]) => { if (d.lab & b) mk("circle", {r: (r + 2.4 + 2.8 * k++).toFixed(1), class: "nxid-r " + c}); });
  if (d.a) { const q = r * .9; mk("image", {"data-href": d.a, x: -q, y: -q, width: 2 * q, height: 2 * q, class: "nxid-av", "clip-path": "url(#nxidclip)", preserveAspectRatio: "xMidYMid slice"}); }
  if (d.lab & NXIDB.FO) { const s = Math.max(7, r * .5); mk("image", {"data-href": NXID.logo, x: r * .72 - s / 2, y: r * .72 - s / 2, width: s, height: s, class: "nxid-fo"}); }
  nxIdGLazy();
}
// first time: wait until the map is near the screen; after that (wallet / token views redraw the map) load right away,
// once per redraw (one timer for all the bubbles of that redraw)
let NXIDio = null, NXIDgo = 0;
function nxIdGGo() { NXIDgo = 0; document.querySelectorAll("#g image[data-href]").forEach(e => { e.setAttribute("href", e.getAttribute("data-href")); e.removeAttribute("data-href"); }); }
function nxIdGLazy() {
  if (NXIDio === 1 || !("IntersectionObserver" in window)) { NXIDgo || (NXIDgo = setTimeout(nxIdGGo, 0)); return; }
  if (NXIDio) return;
  const g = document.getElementById("g");
  if (!g) { NXIDgo || (NXIDgo = setTimeout(nxIdGGo, 0)); return; }
  NXIDio = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { NXIDio.disconnect(); NXIDio = 1; nxIdGGo(); } }, {rootMargin: "200px"});
  NXIDio.observe(g);
}
// ---- terminal Bubble Map (canvas): same rings; photo only when the sphere is big enough and not in lite mode
const NXIDI = {};
function nxIdTM(c, n, w, r, lite) {
  n.nxph = 0;
  const d = nxIdGet(w.full);
  if (!d) return;
  let k = 0;
  c.lineWidth = 1.4;
  [[1, "rgba(180,255,58,.9)"], [2, "rgba(70,110,255,.95)"], [4, "rgba(176,120,255,.95)"]].forEach(([b, col]) => { if (d.lab & b) { c.strokeStyle = col; c.beginPath(); c.arc(n.x, n.y, r + 2.5 + 2.8 * k++, 0, 7); c.stroke(); } });
  // photo on the bigger bubbles only (also in lite mode: a cached 128 px image is cheap); far / small bubbles keep just the rings
  if (r >= (lite ? 12 : 9)) {
    const im = d.a && (NXIDI[d.a] || (NXIDI[d.a] = Object.assign(new Image(), {src: d.a, decoding: "async", referrerPolicy: "no-referrer"})));
    if (im && im.complete && im.naturalWidth) { c.save(); c.beginPath(); c.arc(n.x, n.y, r * .9, 0, 7); c.clip(); c.drawImage(im, n.x - r * .9, n.y - r * .9, 1.8 * r, 1.8 * r); c.restore(); n.nxph = 1; }
    if (d.lab & NXIDB.FO) { const fo = NXIDI.fo || (NXIDI.fo = Object.assign(new Image(), {src: NXID.logo})); const s = Math.max(8, r * .5); fo.complete && fo.naturalWidth && c.drawImage(fo, n.x + r * .72 - s / 2, n.y + r * .72 - s / 2, s, s); }
  }
}

// ---- FOMO traders in the Bubble Map: verified FOMO profiles OUTSIDE the Top 50 (NXID.fx: built without cabal wallets, one
// wallet per person). On each visit up to NXID.fn of them are picked at random and placed among the bubbles of TOP WALLETS:
// no ranking and no list. Tapping one opens its identity card. The terminal map shows the same picks ("FOMO bubbles").
const NXIDX = {sel: null, all: null, g: null, n: [], want: 0, pop: null, el: null};
function nxIdShuf(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; }
function nxIdShort(a) { a = String(a); return "0x" + a.slice(2, 6).toUpperCase() + "..." + a.slice(-4).toUpperCase(); }
function nxIdFxSel() {
  if (!NXIDX.sel) NXIDX.sel = NXID.on ? nxIdShuf((NXID.fx || []).filter(a => { const d = nxIdGet(a); return d && d.lab & NXIDB.FO; })).slice(0, NXID.fn || 5) : [];
  return NXIDX.sel.filter(a => nxIdGet(a));
}
// every FOMO trader of the map: the random picks + the tracked wallets with a verified FOMO profile (one per person), shuffled once per visit
function nxIdFxAll() {
  if (!NXIDX.all) {
    const seen = new Set(), L = [];
    if (NXID.on) ee.forEach(w => { const d = nxIdGet(w.full); if (d && d.lab & NXIDB.FO) { const k = d.t || d.h || w.full.toLowerCase(); seen.has(k) || (seen.add(k), L.push({w, a: w.full.toLowerCase()})); } });
    nxIdFxSel().forEach(a => { const d = nxIdGet(a), k = d.t || d.h || a; seen.has(k) || (seen.add(k), L.push({w: null, a})); });
    NXIDX.all = nxIdShuf(L);
  }
  return NXIDX.all.filter(x => nxIdGet(x.a));
}
// free spots among the bubbles of TOP WALLETS (same coordinates as the map): the most central ones, then a random few of them
function nxIdFxSpots(n, rf) {
  const big = ee.length > 12, C = [], S = [];
  const O = ee.map(w => { const p = _e[w.id]; return p && [p[0], p[1], big ? 12 + .6 * (w.s - 60) : 34 + 1.9 * (w.s - 74)]; }).filter(Boolean);
  for (let x = 130; x <= 870; x += 6) for (let y = 70; y <= 490; y += 6) {
    let d = 1e9;
    for (const o of O) { d = Math.min(d, Math.hypot(x - o[0], y - o[1]) - o[2]); if (d < rf + 9) break; }
    d >= rf + 9 && C.push([Math.hypot(x - 500, (y - 280) * 1.78), x, y]);
  }
  C.sort((p, q) => p[0] - q[0]);
  for (const [, x, y] of C) { S.every(s => Math.hypot(x - s[0], y - s[1]) > 2 * rf + 30) && S.push([x, y]); if (S.length >= 2 * n + 2) break; }
  return nxIdShuf(S).slice(0, n);
}
function nxIdFxG() {
  if (NXIDX.g || !NXID.on) return;
  const nodes = document.getElementById("nodes"), sel = nxIdFxSel();
  if (!nodes || !sel.length || typeof _e === "undefined") return;
  const NS = "http://www.w3.org/2000/svg", mk = (t, at, p) => { const e = document.createElementNS(NS, t); for (const k in at) e.setAttribute(k, at[k]); p.appendChild(e); return e; };
  const rf = 11, sp = nxIdFxSpots(sel.length, rf), root = mk("g", {id: "nxidfx"}, nodes);
  NXIDX.g = root;
  sp.forEach(([x, y], j) => {
    const a = sel[j], d = nxIdGet(a), nm = nxIdName(d) || nxIdShort(a);
    const g = mk("g", {class: "node nxfx", "data-idfx": a, transform: `translate(${x},${y})`, tabindex: 0, role: "button", "aria-label": `${nm} · ${nxIdT("fx")}`}, root);
    mk("circle", {r: (rf * 1.75).toFixed(1), fill: "url(#gG)", opacity: ".45", class: "glow"}, g);
    mk("circle", {r: rf, fill: "url(#gWs)", class: "body"}, g);
    nxIdG1(g, {full: a}, rf);
    const o = mk("g", {class: "nxlb", "aria-hidden": "true"}, g), t1 = mk("text", {class: "n1", x: 0, y: rf + 11, "text-anchor": "middle"}, o), t2 = mk("text", {class: "n2", x: 0, y: rf + 20, "text-anchor": "middle"}, o);
    t1.textContent = nm; t2.textContent = "FOMO";
    o.style.setProperty("--i", "1");
    NXIDX.n.push({k: "w", x, y, r: rf, ts: 1, g, lb: {o, a: t1, b: t2, s: "", w1: 0, w2: 0}});
  });
  typeof nxLbPlace === "function" && nxLbPlace();
}
// labels of the FOMO bubbles take part in the label placement of TOP WALLETS (nobody's name covers another)
function nxIdFxC(C, P) { NXIDX.n.forEach(n => C.push([n.x * P, n.y * P, n.r * P, n])); }
function nxIdFxV() { nxIdFxClose(); nxIdFxG(); }
// identity card of a FOMO bubble: next to it on the computer, a sheet at the bottom on the phone
function nxIdFxPop(a, el) {
  const d = nxIdGet(a);
  if (!d) return;
  let p = document.getElementById("nxidfxp");
  if (!p) { p = document.createElement("div"); p.id = "nxidfxp"; p.setAttribute("role", "dialog"); p.setAttribute("data-noi18n", ""); p.tabIndex = -1; document.body.appendChild(p); }
  p.innerHTML = `<div class="hd"><img src="${NXID.logo}" alt="" width="16" height="16"><b>${nxIdT("fx")}</b>${NXID.m === "demo" ? `<i class="dm">${nxIdT("demo")}</i>` : ""}`
    + `<button type="button" class="x" data-idfxx aria-label="${nxIdT("close")}">✕</button></div>${nxIdCard(a)}<p class="nt">${nxIdT("fxn")}</p>`;
  p.setAttribute("aria-label", (nxIdName(d) || nxIdShort(a)) + " · " + nxIdT("fx"));
  const mob = innerWidth < 640;
  p.classList.toggle("nxsh", mob);
  p.style.left = p.style.top = p.style.width = "";
  p.classList.add("on");
  if (!mob) {
    const r = el.getBoundingClientRect(), w = Math.min(340, innerWidth - 24);
    p.style.width = w + "px";
    const h = p.offsetHeight;
    let x = r.right + 12, y = r.top + r.height / 2 - h / 2;
    if (x + w > innerWidth - 12) x = r.left - 12 - w;
    if (x < 12) { x = Math.max(12, Math.min(innerWidth - w - 12, r.left + r.width / 2 - w / 2)); y = r.bottom + 10; }
    p.style.left = x + "px"; p.style.top = Math.max(12, Math.min(innerHeight - h - 12, y)) + "px";
  }
  document.querySelectorAll("#nxidfx .nxfx.on").forEach(x => x.classList.remove("on"));
  el.classList && el.classList.add("on");
  NXIDX.pop = a; NXIDX.el = el;
  try { i("tick"); } catch (z) {}
  setTimeout(() => { const x = p.querySelector(".x"); x && x.focus({preventScroll: !0}); }, 30);
}
function nxIdFxClose(back) {
  const p = document.getElementById("nxidfxp");
  if (!p || !p.classList.contains("on")) return;
  p.classList.remove("on");
  document.querySelectorAll("#nxidfx .nxfx.on").forEach(x => x.classList.remove("on"));
  const el = NXIDX.el;
  NXIDX.pop = NXIDX.el = null;
  back && el && el.focus && el.focus({preventScroll: !0});
}
addEventListener("keydown", e => {
  if (NXIDX.pop && e.key === "Escape") { e.preventDefault(); e.stopPropagation(); nxIdFxClose(1); return; }
  const x = e.target && e.target.closest && e.target.closest("[data-idfx]");
  if (x && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); e.stopPropagation(); nxIdFxPop(x.dataset.idfx, x); }
}, !0);
addEventListener("resize", () => nxIdFxClose());
addEventListener("scroll", () => { NXIDX.pop && innerWidth >= 640 && nxIdFxClose(); }, {passive: !0});
document.readyState === "loading" ? addEventListener("DOMContentLoaded", () => setTimeout(nxIdFxG, 0)) : setTimeout(nxIdFxG, 0);
document.fonts && document.fonts.ready.then(() => { NXIDX.n.forEach(n => { n.lb.w1 = 0; n.lb.s = ""; }); typeof nxLbPlace === "function" && NXIDX.n.length && nxLbPlace(); });

// ---- terminal Bubble Map, view "f" (FOMO bubbles): FOMO in the centre, the map's FOMO traders around it (shuffled, no ranking)
// and, outside, the tokens the tracked ones hold. "x" = a FOMO trader outside the Top 50 (tap: Mandy says who it is).
function nxIdTMw(a) { const k = String(a).toLowerCase(); return {id: k, full: k, a: nxIdShort(k), s: 0}; }
function nxIdTMf(S, at) {
  const D = nxTMdata(), g = S.g, N = [], E = [], hk = "f:", L = nxIdFxAll().slice(0, S.mob ? 9 : 12), n1 = L.length, co = {};
  N.push({key: hk, k: "f", id: "", ring: 0, x: g.cx, y: g.cy, r: g.hub});
  L.forEach((q, j) => {
    const a = -Math.PI / 2 + (j + .5) * 2 * Math.PI / n1, [x, y] = at(a, g.R1 * (n1 > 8 && j % 2 ? 1.08 : 1)), d = nxIdGet(q.a);
    const nd = q.w ? {key: "w:" + q.w.id, k: "w", id: q.w.id, r: (S.mob ? 11 : 13) + (q.w.s - 60) * .12, lab: q.w.a, sub: q.w.s.toFixed(1)}
      : {key: "x:" + q.a, k: "x", id: q.a, r: S.mob ? 12 : 14, lab: nxIdName(d) || nxIdShort(q.a), sub: "FOMO"};
    N.push(Object.assign(nd, {ring: 1, x, y, a0: a, j}));
    E.push({a: hk, b: nd.key, h: !1, hub: 1});
    q.w && (D.bW[q.w.id] || []).forEach(o => { if (o.rc > .5 && D.T[o.t]) co[o.t] = (co[o.t] || 0) + 1; });
  });
  const seen = new Set(N.map(n => n.key)), cap2 = S.mob ? 10 : 18;
  let n2 = 0;
  N.filter(x => x.ring === 1 && x.k === "w").forEach(p => {
    const os = (D.bW[p.id] || []).filter(o => o.rc > .5 && D.T[o.t]).sort((a, b) => (co[b.t] - co[a.t]) || (b.rv - a.rv)), kids = [];
    for (const o of os) { const key = "t:" + o.t; if (seen.has(key)) { E.push({a: p.key, b: key, h: !0, x: 1}); continue; } if (kids.length >= 3 || n2 >= cap2) continue; seen.add(key); kids.push(o); n2++; }
    kids.forEach((o, q) => {
      const tt = D.T[o.t], c = co[o.t] || 1, sp = Math.min(.3, 2 * Math.PI / Math.max(1, n1) / (kids.length + .6)), a = p.a0 + (q - (kids.length - 1) / 2) * sp, [x, y] = at(a, g.R2 * (q % 2 ? .93 : 1));
      N.push({key: "t:" + tt.id, k: "t", id: tt.id, ring: 2, x, y, r: 3.5 + Math.min(6, c * 1.6), par: p.key, a0: a, j: q, co: c, l: o, lab: tt.sym, sub: c > 1 ? "×" + c : ""});
      E.push({a: p.key, b: "t:" + tt.id, h: !0});
    });
  });
  return {N, E};
}
function nxIdTMhub(c, S, n) {
  const fo = NXIDI.fo || (NXIDI.fo = Object.assign(new Image(), {src: NXID.logo})), r = n.r * .74;
  if (fo.complete && fo.naturalWidth) { c.save(); c.globalAlpha = n.a; c.beginPath(); c.arc(n.x, n.y, r, 0, 7); c.clip(); c.drawImage(fo, n.x - r, n.y - r, 2 * r, 2 * r); c.restore(); }
  c.font = `400 10px ${S.f2}`;
  nxTMtxt(c, nxIdT("fxh") + " · " + nxIdFxAll().length + (NXID.m === "demo" ? " · " + nxIdT("demo") : ""), n.x, n.y + n.r + 22, "center", "rgba(220,204,255,.95)", n.a);
}
function nxIdTMtip(n) {
  if (n.k === "f") return `<b>${nxIdT("fxh")}</b><span>${nxIdFxAll().length}${NXID.m === "demo" ? " · " + nxIdT("demo") : ""}</span><span>${nxIdT("fxn")}</span>`;
  const d = nxIdGet(n.id);
  if (!d) return `<b>${nxIdShort(n.id)}</b>`;
  return `<b>${nxIdE(nxIdName(d) || nxIdShort(n.id))}</b>${nxIdTip(n.id)}<span>${nxIdT("fx")} · ${nxIdShort(n.id)}</span>${d.r != null ? `<span>${nxIdT("roiR")} ${d.r >= 0 ? "+" : ""}${Math.round(d.r)}%</span>` : ""}`;
}
// tap on a FOMO trader outside the Top 50: Mandy answers who it is (identity card under the answer)
function nxIdTMx(a) {
  const S = nxTMS;
  if (!S) return;
  nxTMsnd("tick");
  S.askq = (nxIdL() === "pt" ? "quem é " : "who is ") + a;
  nxTMsendQ(0);
}
function nxIdFxWant() { const w = NXIDX.want && Date.now() - NXIDX.want < 8e3; NXIDX.want = 0; return !!w; }

// labels: the public @handle replaces the short address wherever a verified identity exists
function nxIdHandle(addr) { const d = nxIdGet(addr); return d && d.h ? d.h : ""; }
function nxIdLab(n) { if (!n || n.k !== "w" || !n.lab) return n && n.lab; try { const w = nxTMdata().W[n.id]; return w && nxIdHandle(w.full) || n.lab; } catch (e) { return n.lab; } }

// ---- cabals: identity strip in the wallet record (only when that member has a verified identity)
function nxIdStrip(addr) { const d = nxIdGet(addr); return d ? `<div class="nxid-strip" data-noi18n>${nxIdMini(addr)}${nxIdFoBtn(d, "sm")}</div>` : ""; }

// ---- Mandy: questions about identities. t = normalized question (lowercase, no accents); a = tokens named;
// s = wallet named; i = token open on the page; o = wallet open on the page. Returns {text, act} or null.
let NXIDpend = null;
const NXIDWHO = /\b(who is|whos|who owns|quem e|quem eh|de quem e|quem esta por tras|dono d[ae]|trader profile|perfil d[oa] trader|identidade d[ae])\b/;
// a full address in a "who is this trader?" question about a tracked wallet: answer with identity, not the simulated scan
function nxIdWho(e) {
  if (!NXID.on) return false;
  const t = String(e || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""), m = t.match(/0x[0-9a-f]{40}/);
  return !!(m && NXIDWHO.test(t) && (nxIdWal(m[0]) || nxIdGet(m[0])));
}
function nxIdAsk(t, a, s, i, o) {
  if (!NXID.on) return null;
  const pt = nxIdL() === "pt", L = (en, p) => pt ? p : en, has = re => re.test(t);
  const inf = /\b(influencers?|influenciador(es|a|as)?|kols?|creators?|criador(es)?)\b/, wh = /\b(whales?|baleias?)\b/, sm = /\b(smart money|smart wallets?)\b/;
  const all = ee.map(w => [w, nxIdGet(w.full)]).filter(x => x[1]);
  const uniq = rows => { const seen = new Set(); return rows.filter(([w, d]) => { const k = d.t || d.h || w.full; if (seen.has(k)) return false; seen.add(k); return true; }); };
  const list = (rows, max) => rows.slice(0, max).map(([w, d]) => `${nxIdName(d) || w.a} · ${w.s.toFixed(1)}`).join(", ");
  const pend = (ws, n) => { NXIDpend = {w: ws.slice(0, n || 3).map(x => x[0].full), t: Date.now()}; };
  const dm = NXID.m === "demo" ? L(" (demo profiles)", " (perfis de demonstração)") : "";
  // who is this trader?
  if (has(NXIDWHO) && (has(/\b(trader|wallet|carteira|this|essa|esse|isso|address|endereco|dono)\b/) || s || /0x[0-9a-f]{3,}/.test(t))) {
    const fa = t.match(/0x[0-9a-f]{40}/), w = s || (fa && nxIdWal(fa[0])) || o;
    if (fa && !nxIdWal(fa[0]) && nxIdGet(fa[0])) {
      const d = nxIdGet(fa[0]), lb = [d.lab & 1 && nxIdT("sm"), d.lab & 2 && nxIdT("wh"), d.lab & 4 && nxIdT("in")].filter(Boolean).join(" + "), roi = d.r != null ? (d.r >= 0 ? "+" : "") + Math.round(d.r) + "%" : "";
      NXIDpend = {w: [fa[0]], t: Date.now()};
      return {text: L(`${nxIdShort(fa[0])} is ${nxIdName(d) || "a labeled wallet"}${dm}: a FOMO trader outside the Nexora Top 50${lb ? ", " + lb : ""}${roi ? ", verified realized ROI " + roi : ""}. Their verified FOMO profile is on the card.`,
        `${nxIdShort(fa[0])} é ${nxIdName(d) || "uma carteira com etiqueta"}${dm}: um trader do FOMO fora do Top 50 da Nexora${lb ? ", " + lb : ""}${roi ? ", ROI realizado verificado " + roi : ""}. O perfil verificado no FOMO está no cartão.`)};
    }
    if (!w) return {text: L("Open a wallet or paste its address and I'll tell you what is verified about it.", "Abra uma carteira ou cole o endereço e eu digo o que está verificado sobre ela.")};
    const d = nxIdGet(w.full);
    if (!d) return {text: L(`I have no verified public identity for ${w.a}. I never guess who is behind a wallet: labels need verified evidence.`, `Não tenho identidade pública verificada para ${w.a}. Eu nunca adivinho quem está por trás de uma carteira: as etiquetas precisam de evidência verificada.`)};
    pend([[w, d]]);
    const labs = [d.lab & 1 && nxIdT("sm"), d.lab & 2 && nxIdT("wh"), d.lab & 4 && nxIdT("in")].filter(Boolean).join(" + ");
    return {text: L(`${w.a} is ${nxIdName(d) || "a labeled wallet"}${dm}: ${labs || "no public label"}, Nexora Score ${w.s.toFixed(1)}.${d.lab & 8 ? " Their verified FOMO profile is on the card." : ""}`,
      `${w.a} é ${nxIdName(d) || "uma carteira com etiqueta"}${dm}: ${labs || "sem etiqueta pública"}, Nexora Score ${w.s.toFixed(1)}.${d.lab & 8 ? " O perfil verificado no FOMO está no cartão." : ""}`), act: e => P("w", w.id, !0, e)};
  }
  // which tokens have multiple influencers buying?
  if (has(/\b(tokens?|moedas?)\b/) && has(inf) && has(/\b(multiple|several|many|more than one|varios|varias|mais de um|muitos)\b/)) {
    const rows = te.map(x => [x, nxIdCv(x)]).filter(([x, c]) => c && c.n.influencer_independent_clusters >= 2).sort((p, q) => (q[1].st === "APPROVED") - (p[1].st === "APPROVED") || q[1].n.influencer_independent_clusters - p[1].n.influencer_independent_clusters);
    if (!rows.length) return {text: L("No token has two or more independent verified influencers with fresh paid buys right now.", "Nenhum token tem agora dois ou mais influenciadores verificados e independentes com compras pagas recentes.")};
    const tx = rows.slice(0, 5).map(([x, c]) => `${x.sym} · ${c.n.influencer_creators} ${L("influencers", "influenciadores")} · ${nxIdT(c.st)}`).join(", ");
    return {text: L(`Tokens with several independent influencers buying${dm}: ${tx}. Only approved tokens light up the convergence signal.`, `Tokens com vários influenciadores independentes comprando${dm}: ${tx}. Só tokens aprovados acendem o sinal de convergência.`), act: e => P("t", rows[0][0].id, !0, e)};
  }
  // which influencers are buying this token?
  if (has(inf) && has(/\b(buying|bought|buy|comprando|compraram|comprou|compram|in this token|neste token|nesse token|holding|segurando)\b/)) {
    const x = a && a[0] || i;
    if (!x) return {text: L("Open a token or name it, like $SYMBOL, and I'll show the verified influencers with real on-chain buys.", "Abra um token ou diga o nome, como $SIMBOLO, e eu mostro os influenciadores verificados com compras reais on-chain.")};
    const c = nxIdCv(x), rows = [];
    c && c.b.forEach(b => { const ad = b.w.find(z => { const d = nxIdGet(z); return d && d.lab & NXIDB.IN; }); if (ad) { const w = nxIdWal(ad); w && rows.push([w, nxIdGet(ad)]); } });
    if (!rows.length) return {text: L(`No verified influencer has a fresh paid buy of ${x.sym} that is still held. Posts and mentions don't count as buys.`, `Nenhum influenciador verificado tem uma compra paga recente de ${x.sym} que ainda segura. Posts e menções não contam como compra.`), act: e => P("t", x.id, !0, e)};
    pend(rows);
    return {text: L(`Verified influencers buying ${x.sym}${dm}: ${list(rows, 5)}. Token safety: ${nxIdT(c.st)}.`, `Influenciadores verificados comprando ${x.sym}${dm}: ${list(rows, 5)}. Segurança do token: ${nxIdT(c.st)}.`), act: e => P("t", x.id, !0, e)};
  }
  // FOMO bubbles: the FOMO traders of the Bubble Map (random picks among verified profiles, never a ranking)
  if (has(/\bfomo\b/) && !has(sm) && !has(inf) && has(/\b(bubbles?|bolhas?|maps?|mapa|traders?|perfis|profiles?|wallets?|carteiras?)\b/)) {
    const fx = nxIdFxAll();
    if (!fx.length) return {text: L("No wallet has a verified FOMO profile yet, so there are no FOMO bubbles. I never fill them with guesses.", "Nenhuma carteira tem perfil verificado no FOMO ainda, então não há bolhas do FOMO. Eu nunca completo com palpites.")};
    NXIDX.want = Date.now();
    NXIDpend = {w: fx.slice(0, 3).map(x => x.a), t: Date.now()};
    const nm = fx.slice(0, 6).map(x => nxIdName(nxIdGet(x.a)) || (x.w ? x.w.a : nxIdShort(x.a))).join(", ");
    return {text: L(`FOMO bubbles${dm}: ${nm}. They're picked at random among verified FOMO profiles on each visit, so there's no ranking. Tap one and I'll tell you who it is.`,
      `Bolhas do FOMO${dm}: ${nm}. Elas são sorteadas entre perfis verificados no FOMO a cada visita, então não existe ranking. Toque numa e eu digo quem é.`), act: e => B("wallets", e)};
  }
  // smart money on FOMO
  if (has(sm) && has(/\bfomo\b/)) {
    const rows = uniq(all.filter(([w, d]) => d.lab & NXIDB.SM && d.lab & NXIDB.FO).sort((p, q) => q[0].s - p[0].s));
    if (!rows.length) return {text: L("No approved smart money wallet has a verified FOMO profile yet.", "Nenhuma carteira smart money aprovada tem perfil verificado no FOMO ainda.")};
    pend(rows);
    return {text: L(`Smart money with a verified FOMO profile${dm}: ${list(rows, 5)}.`, `Smart money com perfil verificado no FOMO${dm}: ${list(rows, 5)}.`)};
  }
  // whales accumulating
  if (has(wh) && has(/\b(accumulat\w*|acumulando|acumulam|acumulacao|buying|comprando)\b/)) {
    const rows = uniq(all.filter(([w, d]) => d.lab & NXIDB.WH && (d.z || 0) > Date.now() / 1e3).sort((p, q) => q[0].s - p[0].s));
    if (!rows.length) return {text: L("No verified whale shows fresh accumulation right now. Accumulation needs live paid buys that are still held.", "Nenhuma baleia verificada mostra acumulação recente agora. Acumulação exige compras pagas ao vivo que ainda estão na carteira.")};
    pend(rows);
    return {text: L(`Whales accumulating${dm}: ${list(rows, 5)}.`, `Baleias acumulando${dm}: ${list(rows, 5)}.`)};
  }
  // influencers with the highest ROI
  if (has(inf) && has(/\b(roi|return|retorno|lucro|profit)\b/)) {
    const rows = uniq(all.filter(([w, d]) => d.lab & NXIDB.IN && d.r != null).sort((p, q) => q[1].r - p[1].r));
    if (!rows.length) return {text: L("No verified influencer has a verified realized ROI yet. I don't use self-reported numbers as ROI.", "Nenhum influenciador verificado tem ROI realizado verificado ainda. Eu não uso números autodeclarados como ROI.")};
    pend(rows);
    return {text: L(`Influencers by verified realized ROI${dm}: ${rows.slice(0, 5).map(([w, d]) => `${nxIdName(d)} +${Math.round(d.r)}%`).join(", ")}.`, `Influenciadores por ROI realizado verificado${dm}: ${rows.slice(0, 5).map(([w, d]) => `${nxIdName(d)} +${Math.round(d.r)}%`).join(", ")}.`)};
  }
  // top influencers
  if (has(inf) && (has(/\b(top|best|show|list|who are|melhores|principais|mostra|mostre|lista|quais|quem sao)\b/) || t.split(" ").length <= 3)) {
    const rows = uniq(all.filter(([w, d]) => d.lab & NXIDB.IN).sort((p, q) => q[0].s - p[0].s));
    if (!rows.length) return {text: L("No verified influencer is linked to the tracked wallets yet. I only show public identities with confirmed wallet ownership.", "Nenhum influenciador verificado está ligado às carteiras acompanhadas ainda. Eu só mostro identidades públicas com posse da carteira confirmada.")};
    pend(rows);
    return {text: L(`Verified influencers${dm}: ${list(rows, 6)}. Influencer is a social label, not a quality grade.`, `Influenciadores verificados${dm}: ${list(rows, 6)}. Influenciador é uma etiqueta social, não uma nota de qualidade.`)};
  }
  return null;
}
// after each Mandy answer: compact identity cards under the text (pending list, or the wallet the answer is about)
function nxIdTurn(turn, n) {
  if (!turn || !NXID.on || turn.querySelector(".nxid-cards")) return;
  let ws = [];
  if (NXIDpend && Date.now() - NXIDpend.t < 8e3) ws = NXIDpend.w;
  else if (n && n.k === "wallet" && n.w) ws = [n.w.full];
  else if (n && n.k === "xwallet" && n.d && n.d.a) ws = [n.d.a];
  NXIDpend = null;
  ws = ws.filter(a => nxIdGet(a));
  if (!ws.length) return;
  const d = document.createElement("div");
  d.className = "nxid-cards mt";
  d.setAttribute("data-noi18n", "");
  d.innerHTML = ws.map(a => nxIdCard(a)).join("");
  turn.insertBefore(d, turn.querySelector(".mt-acts") || turn.querySelector(".mt-code"));
}

// ---- events (one delegated listener, capture phase so it also works inside the terminal)
function nxIdToast(msg) {
  let el = document.getElementById("nxidtoast");
  if (!el) { el = document.createElement("div"); el.id = "nxidtoast"; el.setAttribute("role", "status"); el.setAttribute("data-noi18n", ""); document.body.appendChild(el); }
  el.textContent = msg; el.classList.add("on"); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove("on"), 2600);
}
document.addEventListener("click", e => {
  if (NXIDX.pop && !e.target.closest("#nxidfxp,[data-idfx]")) nxIdFxClose();
  const x = e.target.closest("[data-iddemo],[data-idcopy],[data-idgraph],[data-idf],[data-idcard],[data-idstop],[data-idfx],[data-idfxx],.nxid-fob,.nxid-lk,.nxid-jb");
  if (!x) return;
  if (x.hasAttribute("data-idfxx")) { e.stopPropagation(); nxIdFxClose(1); return; }
  if (x.dataset.idfx) { e.stopPropagation(); let mv = 0; try { mv = NXmoved; } catch (z) {} if (mv >= 5) return; NXIDX.pop === x.dataset.idfx ? nxIdFxClose() : nxIdFxPop(x.dataset.idfx, x); return; }
  if (x.tagName === "A") { e.stopPropagation(); return; }
  if (x.hasAttribute("data-iddemo")) { e.preventDefault(); e.stopPropagation(); nxIdToast(nxIdT("demoClick")); return; }
  if (x.dataset.idcopy) { e.stopPropagation(); try { navigator.clipboard.writeText(x.dataset.idcopy); } catch (z) {} x.textContent = nxIdT("copied"); setTimeout(() => x.textContent = nxIdT("copy"), 1400); return; }
  if (x.dataset.idgraph) { e.stopPropagation(); const id = x.dataset.idgraph; let open = !1; try { open = Ht.open; } catch (z) {} if (open && typeof nxTMopen === "function") nxTMopen("w", id); else if (open) nxOpen("w", id); else { P("w", id); const g = document.querySelector(".gwrap"); g && g.scrollIntoView({behavior: "smooth", block: "center"}); } return; }
  if (x.dataset.idcard) { e.stopPropagation(); const w = nxIdWal(x.dataset.idcard); w && P("w", w.id); return; }
  if (x.dataset.idf) { e.stopPropagation(); const k = x.dataset.idf; k === "all" ? NXIDF.f.clear() : NXIDF.f.has(k) ? NXIDF.f.delete(k) : NXIDF.f.add(k); try { i("tick"); } catch (z) {} nxIdFApply(); }
}, !0);
document.addEventListener("input", e => { if (e.target.matches && e.target.matches("[data-idq]")) { NXIDF.q = e.target.value.trim().toLowerCase(); nxIdFApply(); } });
// language switch: re-render only the identity blocks
new MutationObserver(() => {
  const w = ut && ut.view === "wallet" && ae[ut.id], t = ut && ut.view === "token" && se[ut.id];
  document.querySelectorAll(".nxid-sec").forEach(s => { const h = w ? nxIdProf(w) : t ? nxIdConvSec(t) : ""; if (h) s.outerHTML = h; });
  const fb = document.querySelector("[data-idfbar]"); fb && (fb.outerHTML = nxIdFB());
  const sd = document.querySelector(".nxid-side"); sd && w && (sd.outerHTML = nxIdSide(w));
  nxIdFxClose();
}).observe(document.documentElement, {attributes: !0, attributeFilter: ["lang"]});
