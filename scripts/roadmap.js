/* NEXORA ROADMAP: terminal de visita guiada com a Mandy (pedido do dono, 13/12/2026). O item ROADMAP do menu abre um
   terminal de tela cheia (console) com a Mandy, os capítulos e o banco de perguntas; cada capítulo leva para as telas
   reais do site (modo painel: a tela de verdade com destaque dourado e o painel da Mandy no canto, ou uma folha embaixo no
   celular). Quando a pessoa toca em algo da página ou abre uma tela que fala (terminal, FOMO, NEXORA FM, a Mandy da
   NEXORA CABALS), o Roadmap se recolhe num botão "◂ VOLTAR AO ROADMAP" e volta à mesma etapa.
   Catálogo FECHADO (scripts/roadmap_lines.py): as falas são escolhidas por id; nada aqui chama o modelo nem o motor de
   respostas do terminal. O método das notas é segredo da NEXORA: a pergunta sobre o cálculo responde a fala fixa.
   Fonte legível; scripts/roadmap.py injeta no site (dados em NXRTD). Prefixo nxrt / NXRT (o #nxrm é do menu da rádio).
   Usa do site: P/B (abrir carteira/token/lista; o 4º/2º argumento !1 deixa a Mandy da página calada), ut (vista atual),
   se (tokens), Ht (terminal), we/xe (áudio), i() (efeitos), n() (destrava o áudio), Oe.voice, Tt (abertura do site);
   e, quando ligados: nxcbOpen/nxcbClose/NXC/NXCB/nxcbEv/nxcbSel (Cabals), nxcmOn/nxcmTour/nxcmSkip (Mandy na Cabals),
   nxFomo/nxFoX (FOMO), nxTrade/nxTrX (TRADE), nxfmOpen/nxfmClose/NXFM (NEXORA FM). */
const NXRT = {el: null, mode: "", view: "", why: "", c: -1, q: "", sp: null, raf: 0, mute: 0, pose: -1, back: null,
  tg: null, ps: 0, line: null, cut: 0, aseq: 0, tick: 0, said: 0, fw: "", ft: "", ovf: 0, seen: new Set(), qs: 0, hl: []};
self.nxRtCon = false;   // console aberto: as animações do site param (como com a NEXORA CABALS)
const NXRTB = new Map();
const nxrtT = f => { try { return f() } catch (e) { return undefined } };
function nxrtLg() { try { return typeof NXI !== "undefined" && NXI.lang === "pt" ? "pt" : "en" } catch (e) { return "en" } }
function nxrtD() { return NXRTD.L[nxrtLg()] || NXRTD.L.en }
function nxrtU(k) { const u = nxrtD().ui; return u[k] != null ? u[k] : NXRTD.L.en.ui[k] || "" }
function nxrtE(s) { return String(s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]) }
function nxrtRM() { try { return matchMedia("(prefers-reduced-motion: reduce)").matches } catch (e) { return false } }
function nxrtSheet() { return innerWidth <= 640 }
function nxrtPic(p) {
  const B = NXRTD.B;
  return `<picture><source type="image/avif" srcset="${B.avif[p] || ""}"><img alt="" src="${B.webp[p] || ""}" decoding="async" draggable="false"></picture>`;
}
const nxrtSleep = ms => new Promise(r => setTimeout(r, ms));
// espera fn() ficar verdadeira (ou devolver uma lista não vazia); desiste em ms
async function nxrtUntil(fn, ms, seq) {
  const t0 = performance.now();
  for (;;) {
    const v = nxrtT(fn);
    if (v && (!Array.isArray(v) || v.length)) return v;
    if (performance.now() - t0 > ms || (seq != null && seq !== NXRT.aseq) || !NXRT.mode) return Array.isArray(v) ? [] : null;
    await nxrtSleep(100);
  }
}
// elementos visíveis do seletor (fora do próprio Roadmap)
function nxrtQ(sel) {
  return [...document.querySelectorAll(sel)].filter(e => e.getClientRects().length && !(NXRT.el && NXRT.el.contains(e)) &&
    getComputedStyle(e).visibility !== "hidden");
}

/* ---------- o que existe neste build e nesta tela ---------- */
const nxrtHas = {
  cab: () => typeof nxcbOpen === "function", cabm: () => typeof nxcmTour === "function",
  fomo: () => typeof nxFomo === "function", trade: () => typeof nxTrade === "function",
  fm: () => typeof nxfmOpen === "function", mf: () => typeof nxMfOpen === "function" && !!nxV3.mf
};
function nxrtCab() { return nxrtT(() => NXC.on) ? 1 : 0 }
function nxrtFM() { return nxrtT(() => NXFM.on || NXFM.opening) ? 1 : 0 }
function nxrtPage() { return !nxrtCab() && !nxrtFM() }
// telas da Mandy que falam ou cobrem a página: o Roadmap se cala e espera
function nxrtNat() {
  if (nxrtT(() => Ht.open)) return "term";
  const fo = document.getElementById("nxfo"); if (fo && fo.classList.contains("on")) return "fomo";
  if (nxrtFM()) return "fm";
  if (nxrtT(() => nxMf.on)) return "mf";
  if (nxrtCab() && nxrtT(() => nxcmOn())) return "cabm";
  return "";
}
// primeira carteira e primeiro token das listas (lidos da tabela; guardados para quando a lista não está na tela)
// carteira com algo para mostrar: na retrospectiva há carteiras sem nenhuma compra nos tokens do mapa (ficha vazia)
function nxrtBuys(id) { return nxrtT(() => { const w = ae[id]; return !w || !Array.isArray(w.evidence) || w.evidence.length > 0 }) !== false }
function nxrtFirst(k) {
  const rs = [...document.querySelectorAll(`#secs tr[data-open^="${k}:"]`)];
  const r = k === "w" ? rs.find(e => nxrtBuys(e.dataset.open.slice(2))) || rs[0] : rs[0];
  if (r && (ut.view === "wallets" || ut.view === "tokens")) { const id = r.dataset.open.slice(2); k === "w" ? NXRT.fw = id : NXRT.ft = id }
  if (k === "w") return NXRT.fw || nxrtT(() => { const w = ee.find(x => nxrtBuys(x.id)); return w && w.id }) || "w1";
  if (NXRT.ft) return NXRT.ft;
  const t = nxrtT(() => Object.values(se).sort((a, b) => b.s - a.s)[0]);
  return t ? t.id : "t1";
}
function nxrtSphere() {
  const id = nxrtFirst("w"), g = document.querySelector(`#nodes .node.wallet[data-id="${id}"]`) || document.querySelector("#nodes .node.wallet");
  const b = g && (g.querySelector(".body") || g);
  return b && b.getClientRects().length ? [b] : [];
}
function nxrtScoreCol() {
  // a 1ª seção com a coluna da nota (no mapa V3 o radar e a atividade ao vivo vêm antes da tabela de carteiras)
  const secs = nxrtQ("#secs > .sec"), sec = secs.find(s => [...s.querySelectorAll("thead th")].some(e => /score|nota/i.test(e.textContent))) || secs[0];
  if (!sec) return [];
  // coluna da nota pelo título (a tabela da retrospectiva tem outra ordem de colunas); sem título, a 3ª
  const ths = [...sec.querySelectorAll("thead th")];
  let c = ths.findIndex(e => /score|nota/i.test(e.textContent)); if (c < 0) c = 2;
  const th = ths[c], td = [...sec.querySelectorAll("tbody tr")].slice(0, 6).map(r => r.children[c]);
  return [th, ...td].filter(e => e && e.getClientRects().length);
}
function nxrtOwn(sel) { const e = NXRT.el && NXRT.el.querySelector(sel); return e && e.getClientRects().length ? [e] : [] }
// abre o menu TRADE do token aberto (o mesmo do botão "TRADE ▾")
function nxrtTrade() {
  const b = document.querySelector("#nxgal .nxtrb[data-tr]") || document.querySelector("button.nxtrp[data-tr]");
  const t = nxrtT(() => se[ut.id]);
  if (t && t.full) nxrtT(() => nxTrade(b || document.querySelector("#nxgal"), t));
}

/* Ações dos botões ("ME MOSTRA ›", "ABRIR FICHA ›"…) e dos destaques durante as falas.
   v = tela necessária (wallets, tokens, wallet, token, profile, graph, score, page, cab); sel = o que acende;
   run = o que abrir depois de chegar na tela; nat = abre uma tela que fala; ring = só o contorno, sem escurecer;
   own = parte do próprio Roadmap; ok = existe neste build. */
const NXRTA = {
  menu: {sel: () => nxrtQ("#menu")},
  mi_wallets: {sel: () => nxrtQ('#menu [data-menu="wallets"]')},
  mi_tokens: {sel: () => nxrtQ('#menu [data-menu="tokens"]')},
  mi_roadmap: {sel: () => nxrtQ("#nxrtb")},
  mi_cabals: {ok: nxrtHas.cab, sel: () => nxrtQ("#nxcabb")},
  mi_files: {ok: nxrtHas.mf, sel: () => nxrtQ("#menu .nxmfm")},
  mi_fomo: {ok: nxrtHas.fomo, sel: () => nxrtQ("#nxfob")},
  map: {v: "wallets", sel: () => nxrtQ(".gwrap")},
  tokens: {v: "tokens", sel: () => nxrtQ(".gwrap")},
  tokens_map: {v: "tokens", sel: () => nxrtQ(".gwrap")},
  questions: {own: 1, sel: () => nxrtOwn(".rt-qs")},
  x: {ok: () => !!document.querySelector("#nxtok .soc.x"), sel: () => nxrtQ("#nxtok .soc.x")},
  sphere: {v: "wallets", sel: nxrtSphere},
  rank_list: {v: "wallets", sel: () => nxrtQ("#secs > .sec .frame").slice(0, 1)},
  wallet_tokens: {v: "wallet", sel: () => nxrtQ("#secs > .sec .frame").slice(0, 1)},
  score_where: {v: "score", sel: () => ut.view === "wallet" ? nxrtQ("#side .kv").slice(0, 1) : nxrtScoreCol()},
  map_controls: {v: "graph", sel: () => nxrtQ("#nxgal .z, #nxgal .zl")},
  wallet_open: {v: "wallet", sel: () => nxrtQ("#side")},
  token_open: {v: "token", sel: () => nxrtQ("#side")},
  token_wallets: {v: "token", sel: () => nxrtQ("#secs > .sec .frame").slice(0, 1)},
  token_contract: {v: "token", ok: nxrtHas.trade, run: nxrtTrade, sel: () => nxrtQ("#nxtr.on [data-copy]")},
  token_links: {v: "profile", sel: () => nxrtQ("#nxgal a[href]")},
  talk_btn: {ok: () => !!document.getElementById("mtopen"), sel: () => nxrtQ("#mtopen")},
  terminal_input: {nat: "term", ring: 1, run: () => Ht.show(), sel: () => nxrtQ("#mtin")},
  back_btn: {pill: 1},
  // o rótulo de dados fixos e, na retrospectiva, o HISTÓRICO ao lado; nunca um "LIVE". Sempre no mapa das carteiras: a
  // fala diz "Dados Fixos", e em TOP TOKENS e no radar o selo é AO VIVO (data-nx-live)
  status: {v: "wallets", sel: () => [...nxrtQ(".tbar .demo:not([data-nx-live])"), ...nxrtQ(".tbar .live").filter(e => !/\bLIVE\b|AO VIVO/i.test(e.textContent))]},
  snapshot: {v: "wallets", sel: () => nxrtQ("#secs > .sec .sh .demo:not([data-nx-live])").filter(e => /SNAPSHOT|FIXOS/i.test(e.textContent)).slice(0, 1)},
  cab_chains: {v: "cab", ok: nxrtHas.cab, sel: () => nxrtQ("#nxcab .cb-chn")},
  net_label: {v: "wallets", sel: () => nxrtQ("#side .note")},
  watchlist: {ok: () => !!document.querySelector('#menu a[href*="research-v3"]'), sel: () => nxrtQ('#menu a[href*="research-v3"]')},
  cab_timeline: {v: "cab", ok: nxrtHas.cab, sel: () => nxrtQ("#nxcab .cb-tlh, #nxcab .cb-tlw")},
  cab_clues: {v: "cab", ok: nxrtHas.cab, run: () => { NXCB.tab = "clues"; nxcbEv() }, sel: () => nxrtQ("#nxcab .cb-ev")},
  cab_wallet: {v: "cab", ok: nxrtHas.cab, run: () => { NXCB.sel < 0 ? nxcbSel(0) : (NXCB.tab = "wallet", nxcbEv()) }, sel: () => nxrtQ("#nxcab .cb-ev")},
  cab_tour: {v: "cab", ok: nxrtHas.cabm, nat: "cabm", run: () => nxcmTour(0)},
  fomo_card: {ok: nxrtHas.fomo, nat: "fomo", ring: 1, run: () => nxFomo(), sel: () => nxrtQ("#nxfo .fo-big")},
  trade_btn: {v: "token", ok: nxrtHas.trade, sel: () => { const a = nxrtQ("#nxgal .nxtrb"); return a.length ? a : nxrtQ("#side .nxbots") }},
  trade_menu: {v: "token", ok: nxrtHas.trade, run: nxrtTrade, sel: () => nxrtQ("#nxtr.on")},
  token_data: {v: "token", sel: () => nxrtQ("#side")},
  fm_open: {ok: nxrtHas.fm, nat: "fm", ring: 1, run: () => nxfmOpen(), sel: () => nxrtQ("#nxfm .dl")},
  mf_open: {ok: nxrtHas.mf, nat: "mf", ring: 1, run: () => nxMfOpen(), sel: () => nxrtQ("#nxmf .nxmf-fd").slice(0, 1)},
  radio: {v: "page", ok: () => !!document.getElementById("nxradio"), sel: () => nxrtQ("#nxradio")},
  voice_btn: {own: 1, sel: () => nxrtOwn(NXRT.mode === "con" ? ".rt-con .rt-vo" : ".rt-dock .rt-vo")},
  lang: {v: "page", ok: () => !!document.getElementById("nxlang"), sel: () => nxrtQ("#nxlang")},
  sound: {v: "page", sel: () => nxrtQ("#mus, #snd")}
};
function nxrtOk(a) { const A = NXRTA[a]; return !!A && (!A.ok || !!nxrtT(A.ok)) }
// a tela pedida já está aberta?
function nxrtVOk(v) {
  if (!v) return true;
  if (v === "cab") return !!nxrtCab() && !nxrtFM();
  if (!nxrtPage()) return false;
  const w = ut.view;
  return v === "page" || v === "graph" || w === v || (v === "profile" && (w === "wallet" || w === "token")) ||
    (v === "score" && (w === "wallet" || w === "wallets"));
}
// a parte já está na tela, sem precisar navegar
function nxrtHere(a) {
  const A = NXRTA[a]; if (!A || A.nat || A.run || A.pill || !nxrtOk(a)) return false;
  if (A.own) return true;
  return nxrtVOk(A.v || "page") && (nxrtT(A.sel) || []).length > 0;
}

/* ---------- navegação pelas telas de verdade ---------- */
// fecha as telas da Mandy que estão por cima (antes de ir para outra parte do site)
async function nxrtLeave(keep) {
  if (keep !== "term" && nxrtT(() => Ht.open)) { nxrtT(() => Ht.hide()); await nxrtSleep(420) }
  if (keep !== "fomo") nxrtT(() => nxFoX());
  nxrtT(() => nxTrX());
  if (keep !== "mf") nxrtT(() => nxMfClose());
  if (keep !== "fm" && nxrtFM()) { nxrtT(() => nxfmClose()); await nxrtUntil(() => !nxrtFM(), 2500) }
  if (keep !== "cab" && nxrtCab()) { nxrtT(() => nxcbClose()); await nxrtUntil(() => !nxrtCab(), 2500); await nxrtSleep(200) }
}
async function nxrtGo(v, seq) {
  if (v === "cab") {
    await nxrtLeave("cab");
    if (!nxrtCab()) { nxrtT(() => nxcbOpen()); await nxrtUntil(() => nxrtCab() && NXCB.el, 6000, seq) }
    // a Mandy da NEXORA CABALS fala primeiro (uma vez a cada abertura do site); o Roadmap espera ela terminar
    await nxrtSleep(650);
    await nxrtUntil(() => !nxrtT(() => nxcmOn()), 120000, seq);
    return;
  }
  await nxrtLeave();
  if (nxrtVOk(v)) return;
  const w = ut.view;
  if (v === "wallets" || v === "tokens" || v === "score") B(v === "score" ? "wallets" : v, !1);
  else if (v === "wallet") P("w", nxrtFirst("w"), !0, !1);
  else if (v === "token" || v === "profile") P("t", nxrtFirst("t"), !0, !1);
  else if (v === "graph" && w !== "wallets" && w !== "tokens" && w !== "wallet" && w !== "token") B("wallets", !1);
  await nxrtSleep(120);
}

/* ---------- montagem ---------- */
const NXRT_VO = '<button class="rt-vo" type="button" data-c="vo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path class="w" d="M16 8.5a5 5 0 0 1 0 7M18.6 6a8.5 8.5 0 0 1 0 12"/><path class="x" d="M16.5 9.5l5 5M21.5 9.5l-5 5"/></svg></button>';
const NXRT_EQ = '<span class="rt-eq" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>';
function nxrtMount() {
  if (NXRT.el) return;
  try { NXRT.mute = +localStorage.getItem("nx_rtv") === 1 ? 1 : 0 } catch (e) {}
  const el = document.createElement("div");
  el.id = "nxrt"; el.hidden = true; el.dataset.noi18n = 1;
  el.innerHTML = '<div class="rt-spot" aria-hidden="true"></div>' +
    '<div class="rt-hud" aria-hidden="true"><small></small><b>NEXORA ROADMAP</b><em></em><i></i></div>' +
    '<section class="rt-con" role="dialog" aria-modal="true">' +
      '<header class="rt-top"><div class="rt-brand"><b class="rt-tt"></b><small class="rt-sub"></small></div><span></span>' +
        '<button class="rt-navt" type="button" data-c="navt" aria-expanded="false"></button>' + NXRT_VO +
        '<button class="rt-exit" type="button" data-c="exit"></button></header>' +
      '<nav class="rt-nav"><small class="rt-cap"></small><ol></ol></nav>' +
      '<main class="rt-stage"><div class="rt-fig" aria-hidden="true"><i class="rt-floor"></i></div>' +
        '<div class="rt-bub"><header class="rt-hd"><b class="who"></b><small class="role"></small>' + NXRT_EQ + '</header>' +
          '<p class="rt-tx" aria-hidden="true"></p><div class="rt-act"></div></div>' +
        '<div class="rt-bank" hidden><header><button class="rt-bk" type="button" data-c="home"></button><b></b></header><div class="rt-bl"></div></div>' +
      '</main></section>' +
    '<section class="rt-dock" role="dialog" aria-modal="false">' +
      '<header class="rt-dh"><div class="rt-av" aria-hidden="true"><div class="rt-avi"></div><i class="ring"></i></div>' +
        '<div class="rt-dt"><small class="rt-n"></small><b class="rt-h"></b></div>' + NXRT_VO +
        '<button class="rt-ib" type="button" data-c="chaps">☰</button><button class="rt-ib" type="button" data-c="exit">✕</button></header>' +
      '<div class="rt-cv"><p class="rt-you" hidden><small></small><span></span></p><div class="rt-say"><p class="rt-tx" aria-hidden="true"></p>' + NXRT_EQ + '</div></div>' +
      '<p class="rt-note" hidden></p><div class="rt-act"></div>' +
      '<div class="rt-qs"><button class="rt-qt" type="button" data-c="qs" aria-expanded="true"></button><div class="rt-ql"></div></div>' +
      '<footer class="rt-df"><button class="rt-prev" type="button" data-c="prev"></button><button class="rt-rep" type="button" data-c="rep"></button><span></span>' +
        '<button class="rt-next" type="button" data-c="next"></button></footer></section>' +
    '<button class="rt-pill" type="button" data-c="resume"><span class="rt-av" aria-hidden="true"><span class="rt-avi"></span></span><b></b></button>' +
    '<p class="rt-sr" aria-live="polite"></p>';
  document.body.appendChild(el); NXRT.el = el;
  el.addEventListener("click", nxrtClick);
  // reposiciona o destaque quando a tela muda de tamanho ou rola
  let q = 0; const re = () => { if (!NXRT.mode || q) return; q = requestAnimationFrame(() => { q = 0; nxrtPlace(0) }) };
  addEventListener("resize", re, {passive: true});
  document.addEventListener("scroll", re, {capture: true, passive: true});
  addEventListener("keydown", nxrtKey, true);
  // tocar em algo de verdade da página (fora do Roadmap): o painel se recolhe e a pessoa explora; o botão volta à etapa
  document.addEventListener("pointerdown", e => {
    if (NXRT.mode !== "dock" || el.contains(e.target)) return;
    const t = e.target.closest && e.target.closest('a,button,input,select,textarea,label,[data-open],[data-go],[data-menu],[tabindex],[role="button"],#g,.node');
    if (!t) return;
    const tr = document.getElementById("nxtr"); if (tr && tr.classList.contains("on") && tr.contains(e.target)) return;
    nxrtPill("page");
  }, true);
  // troca de idioma: redesenha no idioma novo (a fala para; o texto aparece inteiro; ↻ REPETIR fala de novo)
  new MutationObserver(() => { if (!NXRT.mode) return; nxrtStop(1); nxrtRender(1) })
    .observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});
  addEventListener("pagehide", () => nxrtSave());
}
function nxrtVoBtn() {
  NXRT.el.querySelectorAll(".rt-vo").forEach(b => {
    const on = !NXRT.mute; b.classList.toggle("off", !on); b.setAttribute("aria-pressed", on ? "true" : "false");
    b.title = nxrtU(on ? "von" : "voff"); b.setAttribute("aria-label", b.title);
  });
}
function nxrtSave() {
  try {
    sessionStorage.setItem("nx_rt", JSON.stringify({c: NXRT.c >= 0 && NXRTD.S[NXRT.c] ? NXRTD.S[NXRT.c].id : "", q: NXRT.q,
      live: NXRT.mode === "dock" || NXRT.mode === "pill" ? 1 : 0, seen: [...NXRT.seen]}));
  } catch (e) {}
}
function nxrtLoad() { try { return JSON.parse(sessionStorage.getItem("nx_rt") || "null") } catch (e) { return null } }

/* ---------- capítulos e perguntas deste build ---------- */
function nxrtQOk(ch, q) {
  if (q.el && !NXRTA[q.el === "watch" ? "watchlist" : q.el].ok()) return false;
  return q.secret || q.acts.some(nxrtOk);
}
function nxrtChs() { return NXRTD.S.map((c, k) => k).filter(k => NXRTD.S[k].qs.some(q => nxrtQOk(NXRTD.S[k], q))) }
function nxrtL(k) { return nxrtD().ch[k] }                     // [rótulo, título, [fala, voz]]
function nxrtA(k, qid) { return nxrtD().q[NXRTD.S[k].id + "." + qid] }   // [pergunta, [resposta, voz]]

/* ---------- abrir e fechar ---------- */
function nxrtOpen() {
  if (NXRT.mode === "pill") return nxrtResume();
  if (NXRT.mode) return;
  nxrtMount();
  const a = document.activeElement; NXRT.back = a && a !== document.body ? a : document.getElementById("nxrtb");
  try { n() } catch (e) {}
  nxrtT(() => nxFoX()); nxrtT(() => nxTrX());
  if (nxrtT(() => Ht.open)) nxrtT(() => Ht.hide());
  if (ut.view === "wallets" || ut.view === "tokens") { nxrtFirst("w"); nxrtFirst("t") }
  const s = nxrtLoad(); if (s && Array.isArray(s.seen)) s.seen.forEach(x => NXRT.seen.add(x));
  NXRT.said = 0; NXRT.pose = -1;
  try { i("metal"); setTimeout(() => i("swoosh"), 120) } catch (e) {}
  const el = NXRT.el; el.hidden = false; el.className = "hud";
  el.querySelector(".rt-hud small").textContent = nxrtU("hud"); el.querySelector(".rt-hud em").textContent = nxrtU("hud2");
  NXRT.mode = "con"; NXRT.view = ""; self.nxRtCon = true; nxrtBlock(1);
  NXRT.tick || (NXRT.tick = setInterval(nxrtTick, 300));
  requestAnimationFrame(() => el.classList.add("hin"));
  setTimeout(() => NXRT.mode === "con" && nxrtCon("home"), nxrtRM() ? 60 : 760);
}
function nxrtBlock(on) {
  const h = document.documentElement;
  if (on && !NXRT.ovf) { NXRT.ovf = 1; NXRT.ovs = h.style.overflow; h.style.overflow = "hidden" }
  else if (!on && NXRT.ovf) { NXRT.ovf = 0; nxrtT(() => Ht.open) || (h.style.overflow = NXRT.ovs || "") }
}
function nxrtClose() {
  if (!NXRT.mode) return;
  nxrtStop(1); NXRT.tg = null; NXRT.ps = 0; nxrtHl([]); NXRT.aseq++;
  const el = NXRT.el; NXRT.mode = ""; self.nxRtCon = false; nxrtBlock(0); nxrtSave();
  clearInterval(NXRT.tick); NXRT.tick = 0;
  el.classList.remove("in", "hin"); el.querySelector(".rt-spot").classList.remove("on");
  try { i("rev") } catch (e) {}
  if (location.hash === "#roadmap") try { history.replaceState(null, "", location.pathname + location.search) } catch (e) {}
  setTimeout(() => { if (!NXRT.mode) { el.hidden = true; el.className = "" } }, nxrtRM() ? 0 : 360);
  const b = NXRT.back && NXRT.back.isConnected ? NXRT.back : document.getElementById("nxrtb");
  b && b.focus && b.focus({preventScroll: true});
}

/* ---------- console (tela cheia): abertura, perguntas e fim ---------- */
function nxrtCon(view) {
  const el = NXRT.el, was = NXRT.mode;
  nxrtStop(1); NXRT.tg = null; NXRT.ps = 0; nxrtHl([]); NXRT.aseq++;
  NXRT.mode = "con"; NXRT.view = view; self.nxRtCon = true; nxrtBlock(1);
  el.hidden = false; el.className = "con" + (was === "con" && el.classList.contains("in") ? " in" : "");
  el.querySelector(".rt-spot").classList.remove("on");
  requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add("in")));
  nxrtRender(0);
  const f = el.querySelector(view === "bank" ? ".rt-bl button" : ".rt-con .rt-act button");
  setTimeout(() => { NXRT.mode === "con" && f && f.focus({preventScroll: true}) }, 90);
}
function nxrtRender(again) {
  if (!NXRT.el) return;
  nxrtVoBtn();
  if (NXRT.mode === "con") return nxrtConDraw(again);
  if (NXRT.mode === "dock" || NXRT.mode === "pill") nxrtDockDraw(again);
}
function nxrtConDraw(again) {
  const el = NXRT.el, d = nxrtD(), u = d.ui, c = el.querySelector(".rt-con"), V = NXRT.view, ks = nxrtChs();
  c.setAttribute("aria-label", u.dlg);
  c.querySelector(".rt-tt").textContent = u.title; c.querySelector(".rt-sub").textContent = u.sub;
  const ex = c.querySelector(".rt-exit"); ex.textContent = u.exit + " ✕"; ex.title = u.close; ex.setAttribute("aria-label", u.close);
  const nt = c.querySelector(".rt-navt"); nt.textContent = u.chaps;
  const nav = c.querySelector(".rt-nav"); nav.setAttribute("aria-label", u.nav); nav.querySelector(".rt-cap").textContent = u.chapters;
  nav.querySelector("ol").innerHTML = ks.map((k, j) => {
    const s = NXRTD.S[k], L = d.ch[k], st = s.state === "test" ? `<em>${nxrtE(u.test)}</em>` : "", seen = NXRT.seen.has(s.id);
    return `<li><button type="button" data-ch="${k}"${k === NXRT.c ? ' aria-current="step"' : ""} class="${seen ? "seen" : ""}"><span class="no">${String(j + 1).padStart(2, "0")}</span><span class="lb"><b>${nxrtE(L[0])}</b><small>${nxrtE(L[1])}</small></span>${st}${seen ? '<i aria-hidden="true">✓</i>' : ""}</button></li>`;
  }).join("");
  const bub = c.querySelector(".rt-bub"), bank = c.querySelector(".rt-bank");
  bub.querySelector(".who").textContent = u.who; bub.querySelector(".role").textContent = u.role;
  bank.hidden = V !== "bank"; bub.hidden = V === "bank";
  c.classList.toggle("bk", V === "bank");
  if (V === "bank") {
    bank.querySelector(".rt-bk").textContent = u.prev; bank.querySelector("b").textContent = u.questions;
    bank.querySelector(".rt-bl").innerHTML = ks.map(k => {
      const s = NXRTD.S[k], L = d.ch[k];
      const qs = s.qs.filter(q => nxrtQOk(s, q)).map(q => `<button type="button" data-ch="${k}" data-q="${q.id}">${nxrtE(nxrtA(k, q.id)[0])}</button>`).join("");
      return `<section><h4>${nxrtE(L[1])}${s.state === "test" ? ` <em>${nxrtE(u.test)}</em>` : ""}</h4>${qs}</section>`;
    }).join("");
    nxrtFig(1);
    return;
  }
  const act = bub.querySelector(".rt-act"), s = nxrtLoad(), cont = s && s.c && nxrtChs().some(k => NXRTD.S[k].id === s.c);
  let line, P;
  if (V === "end") {
    act.innerHTML = `<button class="go" type="button" data-c="explore">${nxrtE(u.explore)}</button><button type="button" data-c="home">${nxrtE(u.backch)}</button>`;
    line = d.outro; P = [[0, 17], [.55, 6]];
  } else {
    act.innerHTML = (cont ? `<button class="go" type="button" data-c="cont">${nxrtE(u.cont)}</button>` : "") +
      `<button class="${cont ? "" : "go"}" type="button" data-c="start">▶ ${nxrtE(u.start)}</button>` +
      `<button type="button" data-c="pick">${nxrtE(u.pick)}</button><button class="sk" type="button" data-c="skip">${nxrtE(u.skip)} ›</button>`;
    line = d.intro; P = [[0, 0], [.42, 1], [.78, 6]];
  }
  const cue = f => { let p = 0; P.forEach(([t, q]) => { if (f >= t) p = q }); nxrtFig(p) };
  // a abertura fala uma vez a cada vez que o Roadmap abre; depois (ou ao trocar de idioma) o texto aparece inteiro
  const quiet = again || (V === "home" && NXRT.said);
  if (V === "home") NXRT.said = 1;
  nxrtLine(bub.querySelector(".rt-tx"), line, cue, quiet, 340);
}
// troca de pose da figura grande: a nova imagem entra por cima da antiga quando já carregou (sem piscar)
function nxrtFig(p) {
  if (NXRT.pose === p) return; NXRT.pose = p;
  const f = NXRT.el.querySelector(".rt-fig"), w = document.createElement("div");
  w.innerHTML = nxrtPic(p); const pic = w.firstChild, img = pic.querySelector("img");
  f.appendChild(pic);
  const on = () => {
    if (!pic.isConnected) return; pic.classList.add("on");
    setTimeout(() => { if (pic.isConnected && f.lastElementChild === pic) f.querySelectorAll("picture").forEach(x => x !== pic && x.remove()) }, 340);
  };
  img.complete ? requestAnimationFrame(on) : (img.onload = on, img.onerror = on);
}

/* ---------- painel (sobre a tela de verdade) ---------- */
function nxrtChapter(k, qid, quiet) {
  if (!NXRTD.S[k]) return;
  nxrtStop(1); NXRT.aseq++;
  const first = NXRT.mode === "con";
  // pergunta que não existe mais (progresso salvo de um roteiro antigo, chave desligada): volta para a demonstração
  if (qid && !NXRTD.S[k].qs.some(q => q.id === qid && nxrtQOk(NXRTD.S[k], q))) qid = "";
  NXRT.c = k; NXRT.q = qid || ""; NXRT.mode = "dock"; NXRT.why = ""; self.nxRtCon = false; nxrtBlock(0);
  NXRT.seen.add(NXRTD.S[k].id); NXRT.qs = !nxrtSheet() || !qid ? 1 : 0;
  const el = NXRT.el; el.hidden = false; el.className = "dock" + (first ? "" : " in");
  requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add("in")));
  try { i(first ? "swoosh" : "tick") } catch (e) {}
  NXRT.tg = null; NXRT.ps = 0; nxrtHl([]);
  nxrtDockDraw(0, quiet);
  nxrtSave();
  setTimeout(() => { const b = el.querySelector(qid ? ".rt-dock .rt-act button" : ".rt-dock .rt-next"); NXRT.mode === "dock" && b && b.focus({preventScroll: true}) }, 80);
}
function nxrtDockDraw(again, quiet) {
  const el = NXRT.el, d = nxrtD(), u = d.ui, k = NXRT.c, s = NXRTD.S[k]; if (!s) return;
  const L = d.ch[k], ks = nxrtChs(), j = ks.indexOf(k), dk = el.querySelector(".rt-dock");
  dk.setAttribute("aria-label", u.conv);
  dk.querySelector(".rt-n").innerHTML = `${nxrtE(u.chapter)} ${j + 1} / ${ks.length}${s.state === "test" ? ` <em>${nxrtE(u.test)}</em>` : ""}`;
  dk.querySelector(".rt-h").textContent = L[1];
  const [ch, ex] = dk.querySelectorAll(".rt-ib"); ch.title = u.chapters; ch.setAttribute("aria-label", u.chapters); ex.title = u.close; ex.setAttribute("aria-label", u.close);
  const pv = dk.querySelector(".rt-prev"); pv.textContent = u.prev; pv.disabled = j <= 0;
  dk.querySelector(".rt-rep").textContent = u.repeat;
  const nx = dk.querySelector(".rt-next"); nx.textContent = j === ks.length - 1 ? u.end + " ›" : u.next;
  dk.querySelector(".rt-you small").textContent = u.asked;
  el.querySelector(".rt-pill b").textContent = u.resume; el.querySelector(".rt-pill").title = u.resumeT;
  // perguntas do capítulo
  const qt = dk.querySelector(".rt-qt"); qt.textContent = (NXRT.qs ? u.questions : u.more) + (NXRT.qs ? " ▴" : " ▾");
  qt.setAttribute("aria-expanded", NXRT.qs ? "true" : "false"); dk.classList.toggle("qo", !!NXRT.qs);
  dk.querySelector(".rt-ql").innerHTML = s.qs.filter(q => nxrtQOk(s, q)).map(q =>
    `<button type="button" data-q="${q.id}"${q.id === NXRT.q ? ' aria-current="true"' : ""}>${nxrtE(nxrtA(k, q.id)[0])}</button>`).join("");
  const av = dk.querySelector(".rt-avi"), pose = NXRT.q ? (nxrtQ1().secret ? 16 : 10) : s.pose;
  if (+av.dataset.p !== pose) { av.dataset.p = pose; av.innerHTML = nxrtPic(pose) }
  const pa = el.querySelector(".rt-pill .rt-avi"); if (+pa.dataset.p !== s.pose) { pa.dataset.p = s.pose; pa.innerHTML = nxrtPic(s.pose) }
  const you = dk.querySelector(".rt-you"), act = dk.querySelector(".rt-act"), note = dk.querySelector(".rt-note");
  note.hidden = true;
  if (!NXRT.q) {
    // demonstração do capítulo: a fala acende as partes da tela na ordem em que ela fala delas
    you.hidden = true; act.innerHTML = "";
    const cues = s.cues.filter(c => nxrtOk(c[1])); let at = 0;
    const cue = f => { while (at < cues.length && f >= cues[at][0]) nxrtShow(cues[at++][1], 1) };
    // sem fala (voltando de outra tela, trocando o idioma): só a última parte acende, sem passar pelas outras telas
    if ((again || quiet) && cues.length) { at = cues.length; nxrtShow(cues[at - 1][1], 1) }
    nxrtPlace(0);
    nxrtLine(dk.querySelector(".rt-tx"), L[2], cue, again || quiet, 0);
    return;
  }
  const q = nxrtQ1(), A = nxrtA(k, q.id);
  you.hidden = false; you.querySelector("span").textContent = A[0];
  const acts = q.acts.filter(nxrtOk);
  act.innerHTML = acts.map(a => `<button type="button" data-a="${a}">${nxrtE(u["a_" + a] || u.show)}</button>`).join("");
  if (!acts.length) { note.hidden = false; note.textContent = u.gone }
  // a 1ª ação acende junto com a fala quando a parte já está na tela; senão, o botão leva até ela
  const a0 = acts[0];
  if (!again && a0 && nxrtHere(a0)) nxrtShow(a0, 1);
  nxrtPlace(0);
  nxrtLine(dk.querySelector(".rt-tx"), A[1], null, again || quiet, 0);
}
function nxrtQ1() { const s = NXRTD.S[NXRT.c]; return s && s.qs.find(q => q.id === NXRT.q) || {acts: [], id: ""} }
function nxrtAsk(qid) {
  if (NXRT.mode !== "dock" || !NXRTD.S[NXRT.c].qs.some(q => q.id === qid)) return;
  nxrtStop(1); NXRT.aseq++; NXRT.q = qid;
  if (nxrtSheet()) NXRT.qs = 0;
  try { i("tick") } catch (e) {}
  NXRT.tg = null; NXRT.ps = 0; nxrtHl([]);
  nxrtDockDraw(0); nxrtSave();
  const b = NXRT.el.querySelector(".rt-dock .rt-act button"); b && b.focus({preventScroll: true});
}
function nxrtStep(dir) {
  const ks = nxrtChs(), j = ks.indexOf(NXRT.c) + dir;
  if (j < 0) return;
  if (j >= ks.length) { try { i("swoosh") } catch (e) {} return void nxrtCon("end") }
  nxrtChapter(ks[j]);
}

/* ---------- ações: chegar na tela, esperar montar, rolar e acender ---------- */
// auto = destaque durante a fala (sem barulho); btn = botão tocado (mostra CARREGANDO… se demorar)
async function nxrtShow(a, auto, btn) {
  const A = NXRTA[a]; if (!A || !nxrtOk(a)) return;
  if (A.pill) return void nxrtPill("demo");
  if (A.own) { NXRT.tg = {fn: A.sel, own: 1}; return void nxrtPlace(0) }
  const seq = ++NXRT.aseq, note = NXRT.el.querySelector(".rt-dock .rt-note");
  note.hidden = true;
  let wt = 0;
  if (btn) { btn.dataset.t = btn.textContent; wt = setTimeout(() => { btn.classList.add("busy"); btn.textContent = nxrtU("wait") }, 380) }
  const done = () => { clearTimeout(wt); if (btn) { btn.classList.remove("busy"); btn.dataset.t && (btn.textContent = btn.dataset.t) } };
  if (!auto) { try { i("tick") } catch (e) {} if (A.nat || A.v === "cab") { nxrtStop(1); NXRT.cut = 0 } }
  if (A.nat !== "term") await nxrtGo(A.v || (A.nat ? "" : "page"), seq);
  if (seq !== NXRT.aseq || !NXRT.mode) return done();
  if (A.run) { try { A.run() } catch (e) {} }
  if (!A.sel) return done();
  const els = await nxrtUntil(A.sel, A.nat ? 6000 : 4500, seq);
  done();
  if (seq !== NXRT.aseq || !NXRT.mode) return;
  if (!els.length) { if (!auto) { note.hidden = false; note.textContent = nxrtU("gone") } return }
  NXRT.tg = {fn: A.sel, ring: !!(A.ring || A.nat)};
  nxrtPlace(1);
}
// recolhe o painel no botão "◂ VOLTAR AO ROADMAP"; why: page (a pessoa explora), nat (tela da Mandy), demo
function nxrtPill(why) {
  if (NXRT.mode !== "dock" && NXRT.mode !== "pill") return;
  nxrtStop(1); NXRT.mode = "pill"; NXRT.why = why;
  if (why !== "nat" || !(NXRT.tg && NXRT.tg.ring)) NXRT.tg = null;
  nxrtHl(why === "demo" ? [NXRT.el.querySelector(".rt-pill")] : []);
  const el = NXRT.el; el.classList.remove("dock"); el.classList.add("pill");
  el.querySelector(".rt-pill b").textContent = nxrtU("resume");
  nxrtPlace(0); nxrtSave();
  if (why === "demo") setTimeout(() => NXRT.mode === "pill" && el.querySelector(".rt-pill").focus({preventScroll: true}), 60);
}
// volta do botão para a mesma etapa (fecha a tela da Mandy que estiver por cima)
function nxrtResume() {
  if (NXRT.mode !== "pill") return;
  const nat = nxrtNat();
  if (nat === "term") nxrtT(() => Ht.hide());
  else if (nat === "fomo") nxrtT(() => nxFoX());
  else if (nat === "fm") nxrtT(() => nxfmClose());
  else if (nat === "mf") nxrtT(() => nxMfClose());
  else if (nat === "cabm") nxrtT(() => nxcmSkip());
  nxrtT(() => nxTrX());
  try { i("swoosh") } catch (e) {}
  const s = nxrtLoad();
  if (NXRT.c < 0 && s && s.c) NXRT.c = NXRTD.S.findIndex(x => x.id === s.c), NXRT.q = s.q || "";
  if (NXRT.c < 0) return void nxrtCon("home");
  NXRT.mode = "dock"; NXRT.why = ""; NXRT.tg = null; NXRT.ps = 0; nxrtHl([]);
  const el = NXRT.el; el.hidden = false; el.className = "dock in";
  NXRT.tick || (NXRT.tick = setInterval(nxrtTick, 300));
  nxrtDockDraw(0, !NXRT.cut); NXRT.cut = 0; nxrtSave();
  const b = el.querySelector(".rt-dock .rt-act button") || el.querySelector(".rt-dock .rt-next"); b && b.focus({preventScroll: true});
}
// a cada 0,3 s: telas da Mandy abrindo e fechando por cima, e o destaque acompanhando a tela
function nxrtTick() {
  if (!NXRT.mode || NXRT.mode === "con") return;
  const nat = nxrtNat();
  if (NXRT.mode === "dock" && nat) { NXRT.cut = NXRT.sp ? 1 : NXRT.cut; nxrtPill("nat") }
  else if (NXRT.mode === "pill" && NXRT.why === "nat" && !nat) {
    NXRT.mode = "dock"; NXRT.why = ""; const el = NXRT.el; el.className = "dock in";
    nxrtDockDraw(0, !NXRT.cut); NXRT.cut = 0;
    if (NXRT.ps) { NXRT.ps = 0; return void requestAnimationFrame(() => nxrtPlace(1)) }
  }
  nxrtPlace(0);
}

/* ---------- destaque dourado e posição do painel ---------- */
function nxrtHl(els) {
  NXRT.hl.forEach(e => e.classList.remove("rt-hl"));
  NXRT.hl = els.filter(Boolean); NXRT.hl.forEach(e => e.classList.add("rt-hl"));
}
function nxrtBox(els) {
  let l = 1e9, t = 1e9, r = -1e9, b = -1e9;
  els.forEach(e => { const q = e.getBoundingClientRect(); l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom) });
  return {l, t, r, b};
}
function nxrtScroller(e) {
  for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
    const o = getComputedStyle(p).overflowY;
    if ((o === "auto" || o === "scroll") && p.scrollHeight > p.clientHeight + 2) return p;
  }
  return null;
}
// elemento preso na tela (position: fixed) e sem rolagem própria: não adianta rolar a página até ele
function nxrtFixed(e) {
  for (let p = e; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).position === "fixed") return p;
  return null;
}
// faixas que rolam para o lado (o menu no celular): traz o alvo para o meio da faixa
function nxrtHScroll(e, sm) {
  for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
    const o = getComputedStyle(p).overflowX;
    if ((o === "auto" || o === "scroll") && p.scrollWidth > p.clientWidth + 2) {
      const r = e.getBoundingClientRect(), q = p.getBoundingClientRect();
      if (r.left >= q.left - 1 && r.right <= q.right + 1) return 0;
      p.scrollTo({left: Math.max(0, p.scrollLeft + (r.left + r.width / 2) - (q.left + q.width / 2)), behavior: sm});
      return 1;
    }
  }
  return 0;
}
// scroll: 1 = rola até a parte e confere de novo depois; 2 = a conferência (rola na hora, se ainda precisar)
function nxrtPlace(scroll) {
  if (!NXRT.el || !NXRT.mode) return;
  const el = NXRT.el, spot = el.querySelector(".rt-spot"), dk = el.querySelector(".rt-dock"), tg = NXRT.tg;
  const W = innerWidth, H = innerHeight, sheet = nxrtSheet(), M = 12, docked = NXRT.mode === "dock";
  dk.classList.toggle("sheet", sheet);
  let els = tg ? (nxrtT(tg.fn) || []) : [];
  if (tg && tg.own) { nxrtHl(els); els = [] } else if (NXRT.mode !== "pill" || NXRT.why !== "demo") nxrtHl([]);
  if (NXRT.mode === "con" || !els.length || (NXRT.mode === "pill" && !tg.ring)) {
    // pedido de rolagem enquanto a conversa está recolhida: cumpre quando ela voltar
    if (scroll && els.length && NXRT.mode === "pill") NXRT.ps = 1;
    spot.classList.remove("on"); delete spot.dataset.p; dk.classList.remove("up"); docked && nxrtDock(null); return;
  }
  const dh = docked ? dk.offsetHeight : 0;
  let R = nxrtBox(els);
  // celular: a folha fica embaixo; sobe para o topo quando a parte está presa no pé da tela (não dá para rolar até ela)
  const up = sheet && docked && nxrtFixed(els[0]) && !nxrtScroller(els[0]) && R.b > H - dh - 16 && R.t > dh + 40;
  dk.classList.toggle("up", !!up);
  const top0 = up ? dh + 24 : 74, bot0 = H - (sheet && docked && !up ? dh + 16 : 16);
  if (scroll && !up) {
    const sm = nxrtRM() || scroll === 2 ? "auto" : "smooth", hs = nxrtHScroll(els[0], sm);
    const sc = nxrtScroller(els[0]), h = R.b - R.t, room = bot0 - top0;
    let moved = hs;
    if (R.t < top0 || R.b > bot0) {
      const want = h <= room ? top0 + (room - h) / 2 : top0 + 6, dy = R.t - want;
      if (sc) sc.scrollTo({top: Math.max(0, Math.min(sc.scrollHeight - sc.clientHeight, sc.scrollTop + dy)), behavior: sm});
      else scrollBy({top: dy, behavior: sm});
      moved = 1;
    }
    clearTimeout(NXRT.pt);
    if (scroll === 1) NXRT.pt = setTimeout(() => nxrtPlace(2), moved ? 560 : 700);
  }
  R = nxrtBox(els);
  const pad = 7, S = {l: Math.max(3, R.l - pad), t: Math.max(3, R.t - pad), r: Math.min(W - 3, R.r + pad), b: Math.min(H - 3, R.b + pad)};
  if (S.b - S.t < 20) S.b = S.t + 20;
  const jump = !spot.dataset.p; if (jump) spot.style.transition = "none";
  spot.style.left = S.l + "px"; spot.style.top = S.t + "px"; spot.style.width = Math.max(20, S.r - S.l) + "px"; spot.style.height = (S.b - S.t) + "px";
  if (jump) { spot.dataset.p = 1; void spot.offsetWidth; spot.style.transition = "" }
  spot.classList.toggle("ring", !!tg.ring); spot.classList.add("on");
  docked && nxrtDock(S);
}
// painel no canto que menos cobre a parte acesa (no celular, folha embaixo)
function nxrtDock(S) {
  const dk = NXRT.el.querySelector(".rt-dock"), W = innerWidth, H = innerHeight, M = 16;
  if (nxrtSheet()) { dk.style.left = ""; dk.style.top = ""; return }
  const w = dk.offsetWidth, h = dk.offsetHeight, T = 76;
  const C = [[W - w - M, H - h - M], [M, H - h - M], [W - w - M, T], [M, T]];
  let pick = C[0];
  if (S) {
    const ov = ([x, y]) => Math.max(0, Math.min(x + w, S.r) - Math.max(x, S.l)) * Math.max(0, Math.min(y + h, S.b) - Math.max(y, S.t));
    pick = C.reduce((a, b) => ov(b) < ov(a) - 1 ? b : a);
  }
  const cur = dk.dataset.p; if (!cur) dk.style.transition = "none";
  dk.style.left = Math.round(Math.max(M, pick[0])) + "px"; dk.style.top = Math.round(Math.max(T, pick[1])) + "px";
  if (!cur) { dk.dataset.p = 1; void dk.offsetWidth; dk.style.transition = "" }
}

/* ---------- voz: gravação pela Web Audio, com limitador; a música abaixa como no site; uma fala por vez ---------- */
function nxrtDuck(on) {
  try { Ht.spk = !!on } catch (e) {}
  try { xe.run && xe.g && xe.g.gain.setTargetAtTime(on ? .2 : .55, we.ctx.currentTime, .25) } catch (e) {}
}
function nxrtStop(cut) {
  const sp = NXRT.sp; NXRT.sp = null; cancelAnimationFrame(NXRT.raf);
  if (sp) { clearTimeout(sp.to); try { sp.src && (sp.src.onended = null, sp.src.stop()) } catch (e) {} sp.fin(cut ? 1 : 0) }
  NXRT.el && NXRT.el.classList.remove("talk");
}
function nxrtVoice() { return !NXRT.mute && !(typeof Oe !== "undefined" && Oe.voice === false) }
// fala atual: guardada para o ↻ REPETIR
function nxrtLine(tx, item, cue, quiet, delay) {
  NXRT.line = {tx, item, cue};
  const sr = NXRT.el.querySelector(".rt-sr"); sr.textContent = ""; setTimeout(() => { sr.textContent = nxrtU("who") + ": " + item[0] }, 40);
  if (quiet) return void nxrtSay(tx, [item[0], ""], cue, 1);
  clearTimeout(NXRT.dt);
  delay ? (tx.innerHTML = "", NXRT.dt = setTimeout(() => NXRT.line && NXRT.line.tx === tx && nxrtSay(tx, item, cue), delay)) : nxrtSay(tx, item, cue);
}
function nxrtSay(tx, item, cue, still) {
  nxrtStop(1);
  const [text, url] = item, W = text.split(/\s+/);
  tx.innerHTML = W.map(w => "<span>" + nxrtE(w) + "</span>").join(" ");
  const S = [...tx.children], at = []; let c = 0; W.forEach(w => { at.push(c); c += w.length + 1 });
  if (still) { tx.classList.add("all"); cue && cue(1); return }
  const sp = NXRT.sp = {dur: Math.max(2.2, text.length / 15), t0: performance.now(), done: 0};
  const talk = url && nxrtVoice() && typeof we !== "undefined";
  tx.classList.toggle("all", !talk);
  const show = f => { const lim = f * c + 1; S.forEach((s, j) => s.classList.toggle("v", at[j] <= lim)); cue && cue(f) };
  sp.fin = cut => {
    if (sp.done) return; sp.done = 1; if (NXRT.sp === sp) NXRT.sp = null; cancelAnimationFrame(NXRT.raf);
    if (sp.duck) nxrtDuck(0); NXRT.el && NXRT.el.classList.remove("talk"); S.forEach(s => s.classList.add("v"));
    if (!cut) { cue && cue(1); NXRT.cut = 0; NXRT.el && NXRT.el.querySelectorAll(".rt-act .go,.rt-dock .rt-next").forEach(b => b.classList.add("pulse")) }
  };
  const loop = () => { if (NXRT.sp !== sp) return; const f = Math.min(1, (performance.now() - sp.t0) / 1000 / sp.dur); show(f); f < 1 ? NXRT.raf = requestAnimationFrame(loop) : sp.fin(0) };
  NXRT.el.querySelectorAll(".pulse").forEach(b => b.classList.remove("pulse"));
  show(0);
  if (!talk) { NXRT.raf = requestAnimationFrame(loop); return }
  try { if (!we.ctx) n() } catch (e) {}
  const ctx = we.ctx;
  if (!ctx) { tx.classList.add("all"); NXRT.raf = requestAnimationFrame(loop); return }
  const mute = () => { if (NXRT.sp === sp) { tx.classList.add("all"); sp.t0 = performance.now(); NXRT.raf = requestAnimationFrame(loop) } };
  const play = buf => {
    if (NXRT.sp !== sp) return;
    if (!NXRT.vg) {
      // voz → limitador → saída (como na NEXORA FM e na Cabals): somada à música, a voz nunca estoura
      NXRT.vg = ctx.createGain(); const L = ctx.createDynamicsCompressor(), pre = ctx.createGain(); pre.gain.value = .565;
      L.threshold.value = -9; L.knee.value = 3; L.ratio.value = 12; L.attack.value = .003; L.release.value = .15;
      NXRT.vg.connect(pre); pre.connect(L); L.connect(ctx.destination);
    }
    const s = ctx.createBufferSource(); s.buffer = buf; s.connect(NXRT.vg); sp.src = s;
    sp.t0 = performance.now(); sp.dur = buf.duration; s.onended = () => sp.fin(0);
    sp.duck = 1; nxrtDuck(1); NXRT.el.classList.add("talk");
    try { i("blip") } catch (e) {}
    s.start(); cancelAnimationFrame(NXRT.raf); NXRT.raf = requestAnimationFrame(loop);
  };
  const get = () => {
    const b = NXRTB.get(url); if (b) return void play(b);
    fetch(url).then(r => { if (!r.ok) throw 0; return r.arrayBuffer() })
      .then(ab => new Promise((res, rej) => ctx.decodeAudioData(ab, res, rej)))
      .then(buf => { NXRTB.size > 24 && NXRTB.delete(NXRTB.keys().next().value); NXRTB.set(url, buf); play(buf) })
      .catch(mute);
  };
  // o iPhone pausa o áudio do site: religa antes de falar, em vez de ficar muda
  if (ctx.state !== "running") {
    let tries = 0; try { ctx.resume() } catch (e) {}
    const wait = () => {
      if (NXRT.sp !== sp) return;
      if (ctx.state === "running") return get();
      if (++tries < 8) return void (sp.to = setTimeout(wait, 150));
      mute();
    };
    return void (sp.to = setTimeout(wait, 120));
  }
  get();
}

/* ---------- cliques e teclas ---------- */
function nxrtClick(e) {
  const b = e.target.closest("button"); if (!b || !NXRT.el.contains(b)) return;
  const c = b.dataset.c;
  if (b.dataset.a) return void nxrtShow(b.dataset.a, 0, b);
  if (b.dataset.ch != null) {
    NXRT.el.querySelector(".rt-con").classList.remove("nav");
    return void nxrtChapter(+b.dataset.ch, b.dataset.q || "");
  }
  if (b.dataset.q) return void nxrtAsk(b.dataset.q);
  if (c === "exit" || c === "explore") return nxrtClose();
  if (c === "start") { const ks = nxrtChs(); return void (ks.length && nxrtChapter(ks[0])) }
  if (c === "cont") {
    const s = nxrtLoad(), k = s ? nxrtChs().find(j => NXRTD.S[j].id === s.c) ?? -1 : -1;
    return void (k >= 0 ? nxrtChapter(k, s.q || "", 0) : nxrtCon("home"));
  }
  if (c === "pick") { try { i("tick") } catch (x) {} return void nxrtCon("bank") }
  if (c === "home" || c === "chaps") { try { i("tick") } catch (x) {} return void nxrtCon("home") }
  if (c === "skip") {
    // pula a abertura: a fala para e o foco vai para os capítulos
    nxrtStop(1); const t = NXRT.line && NXRT.line.tx; t && t.classList.add("all");
    const f = NXRT.el.querySelector(".rt-nav button"); NXRT.el.querySelector(".rt-con").classList.add("nav");
    f && f.focus({preventScroll: true}); nxrtHl(f ? [NXRT.el.querySelector(".rt-nav ol")] : []);
    setTimeout(() => NXRT.mode === "con" && nxrtHl([]), 2400);
    return;
  }
  if (c === "navt") { const con = NXRT.el.querySelector(".rt-con"), on = con.classList.toggle("nav"); b.setAttribute("aria-expanded", on ? "true" : "false"); return }
  if (c === "prev") return nxrtStep(-1);
  if (c === "next") return nxrtStep(1);
  if (c === "rep") { const L = NXRT.line; L && (L.tx.isConnected && nxrtSay(L.tx, L.item, L.cue)); return }
  if (c === "resume") return nxrtResume();
  if (c === "qs") { NXRT.qs = NXRT.qs ? 0 : 1; nxrtDockDraw(1); return void requestAnimationFrame(() => nxrtPlace(0)) }
  if (c === "vo") {
    NXRT.mute = NXRT.mute ? 0 : 1; try { localStorage.setItem("nx_rtv", NXRT.mute) } catch (x) {}
    try { i("tick") } catch (x) {}
    nxrtVoBtn();
    if (NXRT.mute) return void nxrtStop(1);
  }
}
function nxrtKey(e) {
  if (!NXRT.mode || !NXRT.el) return;
  const inUI = NXRT.el.contains(document.activeElement);
  if (NXRT.mode === "con") {
    e.stopPropagation();   // os atalhos do site (T abre o terminal, setas no menu) ficam parados com o console aberto
    if (e.key === "Escape") { e.preventDefault(); return void (NXRT.view === "bank" ? nxrtCon("home") : nxrtClose()) }
    if (e.key === "Tab") {
      const f = [...NXRT.el.querySelectorAll(".rt-con button")].filter(b => b.offsetParent !== null && !b.disabled);
      if (!f.length) return;
      const k = f.indexOf(document.activeElement), to = e.shiftKey ? (k <= 0 ? f.length - 1 : k - 1) : (k < 0 || k >= f.length - 1 ? 0 : k + 1);
      e.preventDefault(); f[to].focus();
    }
    return;
  }
  if (NXRT.mode !== "dock" || nxrtNat()) return;   // com o terminal, o FOMO ou a FM por cima, as teclas são deles
  if (e.key === "Escape") {
    const tr = document.getElementById("nxtr"); if (tr && tr.classList.contains("on")) return;
    e.preventDefault(); e.stopPropagation(); return void nxrtCon("home");
  }
  if (inUI) e.stopPropagation();
}
// com o console aberto ou o foco no painel, o terminal da Mandy não captura as teclas (nxOvl)
function nxrtOvl() { return NXRT.mode === "con" || !!(NXRT.el && NXRT.mode && NXRT.el.contains(document.activeElement)) }
// link direto #roadmap; e, ao voltar de outra página (Watchlist) com a visita aberta, o botão de voltar ao Roadmap
(function () {
  const ready = f => { let k = 0; const w = () => { try { if (!Tt) return void f() } catch (x) {} ++k < 200 && setTimeout(w, 300) }; w() };
  if (location.hash === "#roadmap") ready(nxrtOpen);
  else { const s = nxrtLoad(); s && s.live && s.c && ready(() => { if (NXRT.mode) return; nxrtMount(); (s.seen || []).forEach(x => NXRT.seen.add(x)); NXRT.c = NXRTD.S.findIndex(x => x.id === s.c); NXRT.q = s.q || ""; if (NXRT.c < 0) return; NXRT.mode = "dock"; nxrtPill("page"); NXRT.el.hidden = false; NXRT.el.className = "pill in"; NXRT.tick || (NXRT.tick = setInterval(nxrtTick, 300)) }) }
  addEventListener("hashchange", () => { location.hash === "#roadmap" && !NXRT.mode && ready(nxrtOpen) });
})();
// para testes: estado do Roadmap
function nxrtIx(id) { return NXRTD.S.findIndex(s => s.id === id) }   // testes: posição de um capítulo pelo id
function nxrtDbg() {
  return {mode: NXRT.mode, view: NXRT.view, why: NXRT.why, c: NXRT.c, ch: NXRT.c >= 0 && NXRTD.S[NXRT.c] ? NXRTD.S[NXRT.c].id : "", q: NXRT.q,
    say: NXRT.sp ? 1 : 0, talk: !!(NXRT.el && NXRT.el.classList.contains("talk")), mute: NXRT.mute, line: NXRT.line ? NXRT.line.item[0] : "",
    url: NXRT.line ? NXRT.line.item[1] : "", spot: !!(NXRT.el && NXRT.el.querySelector(".rt-spot.on")), ring: !!(NXRT.tg && NXRT.tg.ring),
    nat: nxrtNat(), uv: typeof ut !== "undefined" ? ut.view : "", uid: typeof ut !== "undefined" ? ut.id : "", con: self.nxRtCon,
    chs: nxrtChs().map(k => NXRTD.S[k].id), fw: NXRT.fw, ft: NXRT.ft, lang: nxrtLg(),
    tb: (() => { try { const s = NXRT.tg && NXRT.tg.fn && NXRT.tg.fn(), e = Array.isArray(s) ? s[0] : s; if (!e) return null; const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map(Math.round) } catch (e) { return null } })(),
    ctx: typeof we !== "undefined" && we.ctx ? we.ctx.state : "", g: typeof xe !== "undefined" && xe.g ? +xe.g.gain.value.toFixed(2) : -1};
}
