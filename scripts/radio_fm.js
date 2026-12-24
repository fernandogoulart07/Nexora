/* NEXORA FM (Fase D9 do CLAUDE.md): o estúdio da rádio com a Mandy de locutora. Sem dados, só diversão.
   Fonte legível; scripts/radio_fm.py injeta este arquivo no index.html (mesmo escopo do motor da rádio: NXR, nxRSet,
   nxRadio, nxRFav, we, xe, Ht, i() = efeitos do site). O pacote assets/fm.<hash>.json (falas com as vozes, temas, loops da
   Mandy) só é baixado ao abrir. Tudo com prefixo nxfm. */
const NXFMD = {u: "__URL__", d: null, el: null};
const NXFMT = {
  en: {back: "‹ NEXORA", tag: "LIVE WITH MANDY · 19 ORIGINAL STATIONS", von: "VOICE ON", voff: "VOICE OFF", air: "ON AIR", auto: "AUTO DJ",
    np: "NOW PLAYING", bar: "BAR", what: "WHAT IS IT?", like: "DO YOU LIKE IT?", dance: "DANCE!", shuf: "SHUFFLE", next: "UP NEXT",
    arrows: "ON THE ARROWS", all: "ALL STATIONS", sess: "SESSION", lis: "LISTENING", played: "STATIONS PLAYED", chat: "MANDY: CHATTY",
    quiet: "MANDY: QUIET", live: "LIVE", dm: "DANCE MODE", hud1: "LOADING MODULE", hud2: "LIVE WITH MANDY", menu: "NEXORA FM", menu2: "LIVE WITH MANDY",
    fav: "Favorite", prev: "Previous station", nx: "Next station", close: "Back to NEXORA", orig: "ORIGINAL", wm: "Mandy talks less: only the station names",
    ask: "ASK ▾", askT: "CALL IN · ASK MANDY", caller: "LISTENER", askX: "Close questions"},
  pt: {back: "‹ NEXORA", tag: "AO VIVO COM A MANDY · 19 ESTAÇÕES ORIGINAIS", von: "VOZ LIGADA", voff: "VOZ DESLIGADA", air: "NO AR", auto: "AUTO DJ",
    np: "TOCANDO AGORA", bar: "COMPASSO", what: "O QUE É?", like: "VOCÊ GOSTA?", dance: "DANÇA!", shuf: "ALEATÓRIO", next: "A SEGUIR",
    arrows: "NAS SETINHAS", all: "TODAS AS ESTAÇÕES", sess: "SESSÃO", lis: "OUVINDO", played: "ESTAÇÕES TOCADAS", chat: "MANDY: FALANTE",
    quiet: "MANDY: QUIETA", live: "AO VIVO", dm: "MODO DANÇA", hud1: "CARREGANDO MÓDULO", hud2: "AO VIVO COM A MANDY", menu: "NEXORA FM", menu2: "AO VIVO COM A MANDY",
    fav: "Favorita", prev: "Estação anterior", nx: "Próxima estação", close: "Voltar para a NEXORA", orig: "ORIGINAL", wm: "A Mandy fala menos: só os nomes das estações",
    ask: "PERGUNTAR ▾", askT: "LIGUE PRO PROGRAMA · PERGUNTE À MANDY", caller: "OUVINTE", askX: "Fechar perguntas"}
};
function nxfmL() { return window.NXI && NXI.lang === "pt" ? "pt" : "en" }
function nxfmT(k) { return NXFMT[nxfmL()][k] || NXFMT.en[k] || k }
function nxfmLS(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) {} return null }
function nxfmName(i) { const n = NXR.st[i] ? NXR.st[i].n : ""; return nxfmL() === "pt" && n === "ORCHESTRAL" ? "ORQUESTRAL" : n }
function nxfmBpm(i) { const s = NXR.st[i]; return s && s.e ? Math.round(15 / s.e) : 66 }
function nxfmKey(i) { return NXFMD.d ? NXFMD.d.K[i] : "fm" }
function nxfmEsc(s) { return String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"})[c]) }

/* ---------- carregamento ---------- */
function nxfmHud(on, big) {
  let h = document.getElementById("nxfmhud");
  if (!h) {
    h = document.createElement("div"); h.id = "nxfmhud"; h.dataset.noi18n = 1; h.setAttribute("aria-hidden", "true");
    h.innerHTML = '<div class="b"><span class="t"></span><span class="n"></span><span class="s"></span><span class="bar"><i></i></span></div>';
    document.body.appendChild(h);
  }
  if (on) {
    h.querySelector(".t").textContent = big === "NEXORA" ? "" : nxfmT("hud1");
    h.querySelector(".n").innerHTML = big === "NEXORA" ? "NEXORA" : 'NEXORA <u>FM</u>';
    h.querySelector(".s").textContent = big === "NEXORA" ? "" : nxfmT("hud2");
    h.classList.remove("on"); void h.offsetWidth; h.classList.add("on");
  } else h.classList.remove("on");
}
// pacote da FM (falas, temas, danças): baixado uma vez, ao abrir a FM
function nxfmPack() {
  if (NXFMD.d) return Promise.resolve(NXFMD.d);
  return NXFMD.pk || (NXFMD.pk = fetch(NXFMD.u).then(r => { if (!r.ok) throw 0; return r.json() })
    .then(j => (NXFMD.d = j)).catch(e => { NXFMD.pk = null; throw e }));
}
function nxfmOpen() {
  const F = NXFM;
  if (F.off) { clearTimeout(F.off); F.off = 0; nxfmHud(0); return void (self.nxAdScan && nxAdScan()) }   // voltou antes de fechar de vez
  if (F.on || F.opening) return;
  F.opening = 1;
  self.nxAdScan && nxAdScan();                         // o endereço dela: /radio (scripts/addresses.js)
  try { n() } catch (e) {}
  try { i("swell") } catch (e) {}
  try { nxRMenu(!1) } catch (e) {}
  nxfmHud(1, "FM");
  const t0 = performance.now();
  nxfmPack()
    .then(() => setTimeout(() => {
      if (!F.opening) return;                          // fechada enquanto abria
      nxfmMount(); F.on = !0; F.opening = 0;
      document.documentElement.classList.add("fm-on");
      F.title = document.title; document.title = "NEXORA FM";
      if (self.nxAdScan) nxAdScan(); else try { history.replaceState(null, "", "#fm") } catch (e) {}
      F.t0 = performance.now(); F.played = new Set([NXR.i]); F.k = NXR.i; F.said = {}; F.visit = performance.now();
      nxfmTheme(NXR.i, 1); nxfmLabels(); nxfmRender();
      requestAnimationFrame(() => NXFMD.el.classList.add("in"));
      if (!(xe.run && we.on && xe.on)) { F.mute = 1; nxRSet(NXR.i); F.mute = 0 }
      nxfmSize(); nxfmMandy(NXR.i);
      nxtuOpen();                                      // sintonizador: abre um pouco fora da estação e entra nela
      cancelAnimationFrame(F.raf); F.raf = requestAnimationFrame(nxfmFrame);
      setTimeout(() => nxfmHud(0), 180);
      const back = +nxfmLS("nx_fmn") > 0; nxfmLS("nx_fmn", (+nxfmLS("nx_fmn") || 0) + 1);
      setTimeout(() => { F.on && nxfmSay(back ? "_back" : "_hello") }, 900);
      nxfmPlan();
    }, Math.max(0, 760 - (performance.now() - t0))))
    .catch(() => { F.opening = 0; nxfmHud(0); self.nxAdScan && nxAdScan() });
}
function nxfmClose() {
  const F = NXFM;
  if (F.opening) { F.opening = 0; nxfmHud(0); return void (self.nxAdScan && nxAdScan()) }
  if (!F.on || F.off) return;
  try { i("rev") } catch (e) {}
  const long = performance.now() - F.t0 > 20000;
  if (long && F.voice !== 0 && !F.sp) nxfmSay("_bye", null, 1); else if (!(F.sp && F.sp.bye)) nxfmStop();
  nxfmHud(1, "NEXORA");
  F.off = setTimeout(() => {
    F.on = !1; F.off = 0; clearTimeout(F.tA); clearTimeout(F.tB); clearTimeout(F.tI); clearTimeout(F.stT); cancelAnimationFrame(F.raf);
    NXFMD.el.classList.remove("in", "dance", "tune"); nxfmAskShow(0);
    document.documentElement.classList.remove("fm-on");
    document.title = F.title || document.title;
    nxfmVid();
    nxtuClose();                                       // sintonizador: solta o som e fica valendo a estação mais perto
    if (F.an) { try { F.an.disconnect() } catch (e) {} F.an = null }
    if (self.nxAdScan) nxAdScan(); else try { history.replaceState(null, "", location.pathname + location.search) } catch (e) {}
    setTimeout(() => nxfmHud(0), 160);
  }, 420);
  self.nxAdScan && nxAdScan();
}

/* ---------- tela ---------- */
function nxfmMount() {
  if (NXFMD.el) return;
  const el = document.createElement("div"); el.id = "nxfm"; el.dataset.noi18n = 1; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "NEXORA FM");
  el.innerHTML = `<div class="bgc"><i class="l1"></i><i class="l2"></i><i class="l3"></i></div><div class="sc"></div><div class="st"></div>
<header class="tb"><button type="button" class="bk" data-a="close"></button><div class="lg"><span class="w">NEXORA</span><span class="fm">FM</span></div>
<div class="tg"></div><span class="sp"></span><button type="button" class="vo" data-a="voice" aria-pressed="true"><i></i><span></span></button>
<div class="air"><i></i><span></span></div><div class="ck"><b></b><small></small></div></header>
<main class="bd"><section class="mz"><div class="halo"></div><canvas class="mc" aria-hidden="true"></canvas><img class="mp" alt="" hidden>
<div class="lt"><div class="hd"><span class="lv"></span><b>MANDY</b><span class="dm"></span><span class="mt"><i></i><i></i><i></i><i></i><i></i></span></div><div class="qq"><small></small><span></span></div><div class="tx" aria-live="polite"></div></div>
<div class="ch"><button type="button" data-a="what"></button><button type="button" data-a="like"></button><button type="button" class="d" data-a="dance"></button><button type="button" data-a="shuf"></button><button type="button" class="ak" data-a="ask" aria-haspopup="dialog" aria-expanded="false"></button></div><div class="akp" role="dialog" hidden><div class="akh"><b></b><button type="button" class="akx" data-a="askx">✕</button></div><div class="akg"></div><i class="akf" aria-hidden="true"></i></div></section>
<section class="rt"><div class="pn np"><div class="ph"><b class="h1"></b><span class="br"></span></div><div class="nm"></div><div class="set"></div><div class="pl"></div>
<div class="ctl"><button type="button" data-a="prev">‹</button><button type="button" class="fv" data-a="fav">☆</button><button type="button" data-a="next">›</button></div>
<div class="disc"><i></i></div><div class="pg"><span class="t0"></span><span class="bar"><i></i></span><span class="t1"></span></div></div>
<div class="pn vz"><canvas aria-hidden="true"></canvas></div>
<div class="duo"><div class="pn nx"><div class="ph"><b class="h2"></b><span class="h2b"></span></div><div class="ls"></div></div>
<div class="pn wk"><div class="ph"><b class="h3"></b></div><svg class="rg" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="42"/><circle class="p" cx="50" cy="50" r="42"/></svg>
<div class="wt"><b class="t"></b><small class="w1"></small><small class="w2"></small><button type="button" class="q" data-a="quiet"></button></div></div></div></section></main>
<footer class="dl"><div class="dh"></div><div class="dw"><div class="tr"><div class="tk"></div><div class="nd"></div></div></div></footer>`;
  document.body.appendChild(el); NXFMD.el = el;
  const tr = el.querySelector(".tr");
  NXR.st.forEach((s, k) => {
    const b = document.createElement("button"); b.type = "button"; b.className = "lb"; b.dataset.i = k;
    b.style.left = (3.5 + k * 93 / (NXR.st.length - 1)) + "%"; b.innerHTML = "<span></span><em></em>"; tr.appendChild(b);
  });
  el.addEventListener("click", e => {
    if (nxfmAskOpen() && !e.target.closest(".akp,.ak")) nxfmAskShow(0);
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.q) { try { i("tick") } catch (x) {} return void nxfmAsk(b.dataset.q) }
    if (b.classList.contains("lb")) { try { i("tick") } catch (x) {} return void nxRSet(+b.dataset.i) }
    const a = b.dataset.a; if (!a) return;
    try { i("tick") } catch (x) {}
    if (a === "close") nxfmClose();
    else if (a === "prev" || a === "next") nxtuStep(a === "next" ? 1 : -1) || nxRadio(a === "next" ? 1 : -1);
    else if (a === "fav") { nxRFav(NXR.i); nxfmRender() }
    else if (a === "what" || a === "like") nxfmSay(a, nxfmKey(NXR.i));
    else if (a === "dance") nxfmDance();
    else if (a === "shuf") nxfmShuffle();
    else if (a === "ask") nxfmAskShow(!nxfmAskOpen());
    else if (a === "askx") nxfmAskShow(0, 1);
    else if (a === "voice") { NXFM.voice = NXFM.voice === 0 ? 1 : 0; nxfmLS("nx_fmv", NXFM.voice); NXFM.voice === 0 && nxfmStop(); nxfmLabels() }
    else if (a === "quiet") { NXFM.quiet = NXFM.quiet ? 0 : 1; nxfmLS("nx_fmq", NXFM.quiet); nxfmLabels(); nxfmPlan() }
  });
  // aberto pelo link #fm sem toque na página: o som só pode começar no primeiro toque
  el.addEventListener("pointerdown", () => { try { n() } catch (e) {} if (NXFM.on && !(xe.run && we.on && xe.on)) { NXFM.mute = 1; nxRSet(NXR.i); NXFM.mute = 0 } }, !0);
  NXFM.voice = nxfmLS("nx_fmv") === "0" ? 0 : 1; NXFM.quiet = nxfmLS("nx_fmq") === "1" ? 1 : 0;
  addEventListener("resize", () => NXFM.on && nxfmSize());
  nxtuMount(el);
}
function nxfmLabels() {
  const el = NXFMD.el, T = nxfmT, F = NXFM; if (!el) return;
  const q = s => el.querySelector(s);
  q(".bk").textContent = T("back"); q(".bk").title = T("close"); q(".tg").textContent = T("tag");
  q(".vo span").textContent = F.voice === 0 ? T("voff") : T("von"); q(".vo").setAttribute("aria-pressed", F.voice !== 0); q(".vo").classList.toggle("off", F.voice === 0);
  q(".h1").textContent = T("np"); q(".h2").textContent = T("next"); q(".h3").textContent = T("sess"); q(".dh").textContent = T("all");
  q(".lv").textContent = "● " + T("live"); q(".dm").textContent = T("dm");
  el.querySelectorAll(".ch button").forEach(b => b.textContent = T(b.dataset.a));
  q(".wt .w1").textContent = T("lis"); q(".q").textContent = F.quiet ? T("quiet") : T("chat"); q(".q").title = T("wm"); q(".q").classList.toggle("on", !!F.quiet);
  nxtuLabels(); nxfmAskBuild();
  q('[data-a="prev"]').setAttribute("aria-label", T("prev")); q('[data-a="next"]').setAttribute("aria-label", T("nx")); q(".fv").setAttribute("aria-label", T("fav"));
}
function nxfmTheme(k, now) {
  const el = NXFMD.el, th = NXFMD.d.TH[nxfmKey(k)]; if (!el || !th) return;
  el.style.setProperty("--a", th.a); el.style.setProperty("--b", th.b); el.style.setProperty("--g", th.g); el.style.setProperty("--bg", th.bg);
  el.className = el.className.replace(/\bm-\w+/g, "").trim() + " m-" + th.m;
  el.style.setProperty("--spb", (60 / nxfmBpm(k)).toFixed(3) + "s");
  if (!now) { el.classList.remove("tune"); void el.offsetWidth; el.classList.add("tune"); clearTimeout(NXFM.tuT); NXFM.tuT = setTimeout(() => el.classList.remove("tune"), 700) }
}
function nxfmRender() {
  const el = NXFMD.el, F = NXFM, k = NXR.i, th = NXFMD.d.TH[nxfmKey(k)], L = nxfmL(); if (!el) return;
  const q = s => el.querySelector(s);
  q(".nm").textContent = nxfmName(k);
  q(".set").innerHTML = "<small>SET</small>" + nxfmEsc(th.set);
  const tags = (L === "pt" ? th.tp : th.te) || th.te;
  q(".pl").innerHTML = `<span class="pill k">${NXR.st[k].e ? nxfmBpm(k) + " BPM" : nxfmT("orig")}</span>` + tags.map(t => `<span class="pill">${nxfmEsc(t)}</span>`).join("");
  const fav = NXR.fav.includes(k); q(".fv").textContent = fav ? "★" : "☆"; q(".fv").classList.toggle("on", fav); q(".fv").setAttribute("aria-pressed", fav);
  // a seguir = a ordem das setinhas (favoritas; sem favoritas, todas)
  const Fv = (NXR.fav.length ? NXR.fav : NXR.st.map((x, j) => j)).slice().sort((a, b) => a - b);
  let p = Fv.indexOf(k); if (p < 0) p = Fv.findIndex(j => j > k) - 1;
  const nx = []; for (let j = 1; j <= Math.min(3, Fv.length); j++) { const x = Fv[(p + j + Fv.length) % Fv.length]; x !== k && !nx.includes(x) && nx.push(x) }
  q(".h2b").textContent = NXR.fav.length ? nxfmT("arrows") : "";
  q(".ls").innerHTML = nx.map((x, j) => { const t = NXFMD.d.TH[nxfmKey(x)]; return `<button type="button" class="lb lb2" data-i="${x}"><i style="background:${t.a}"></i>${nxfmEsc(nxfmName(x))}<span>${NXR.st[x].e ? nxfmBpm(x) + " BPM" : nxfmT("orig")}</span></button>` }).join("");
  el.querySelectorAll(".tr .lb").forEach(b => {
    const j = +b.dataset.i; b.classList.toggle("on", j === k); b.classList.toggle("pl", F.played.has(j)); b.classList.toggle("fav", NXR.fav.includes(j));
    b.querySelector("span").textContent = nxfmName(j); b.querySelector("em").textContent = (NXR.fav.includes(j) ? "★ " : "") + nxtuLbl(j);
  });
  nxtuUI(1);
  q(".wt .w2").textContent = F.played.size + " " + nxfmT("played");
  const dw = q(".dw"), on = q(".tr .lb.on");
  if (dw.scrollWidth > dw.clientWidth + 4 && on) dw.scrollTo({left: on.offsetLeft - dw.clientWidth / 2, behavior: "smooth"});
}

/* ---------- troca de estação (chamado pelo nxRSet, venha de onde vier: dial, setinhas do site, menu) ---------- */
function nxfmSt(k) {
  const F = NXFM; if (!F.on || F.mute) return;
  const same = k === F.k; F.k = k; F.played.add(k); F.visit = performance.now(); F.danceUntil = 0;
  NXFMD.el.classList.remove("dance");
  nxfmTheme(k); nxfmRender(); nxfmMandy(k);
  if (same) return;
  if (F.sp && !F.sp.bye) nxfmStop();
  if (F.noOn != null && F.noOn !== k) F.noOn = null;
  clearTimeout(F.stT); F.stT = setTimeout(() => {
    if (!F.on || NXR.i !== k) return;
    if (F.noOn === k) { F.noOn = null; (F.said[nxfmKey(k)] || (F.said[nxfmKey(k)] = {})).on = 1; return }   // a resposta já disse o nome
    nxfmSay("on", nxfmKey(k));
  }, 650);
  nxfmPlan();
}
function nxfmShuffle() {
  let k = NXR.i; while (k === NXR.i) k = Math.random() * NXR.st.length | 0;
  nxfmSay("_shuffle"); setTimeout(() => NXFM.on && nxRSet(k), 1700);
}
// comentários automáticos: depois do anúncio, explica o gênero; mais tarde diz se gosta ou dança; e de vez em quando um
// comentário de locutora. No modo "quieta" ela só anuncia as estações.
function nxfmPlan() {
  const F = NXFM; clearTimeout(F.tA); clearTimeout(F.tB); clearTimeout(F.tI);
  if (F.quiet) return;
  const k = NXR.i, key = nxfmKey(k), s = F.said[key] || (F.said[key] = {});
  const later = (fn, ms) => setTimeout(function go() { if (!F.on || NXR.i !== k) return; if (F.sp) return void setTimeout(go, 2500); fn() }, ms);
  if (!s.what) F.tA = later(() => nxfmSay("what", key), 16000);
  if (!s.like || !s.dance) F.tB = later(() => (!s.dance && Math.random() < .6) ? nxfmDance(1) : nxfmSay(s.like ? "dance" : "like", key), 44000);
  F.tI = later(function idle() { nxfmSay("_idle"); F.tI = later(idle, 95000 + Math.random() * 40000) }, 80000 + Math.random() * 30000);
}
function nxfmDance(auto) {
  const F = NXFM, k = NXR.i, key = nxfmKey(k);
  nxfmSay("dance", key);
  F.danceUntil = performance.now() + 14000 + Math.random() * 8000;   // dança por 2 ou 3 animações da estação
  NXFMD.el.classList.add("dance"); nxfmMandy(k, "cut");
  clearTimeout(F.dT); F.dT = setTimeout(function back() {
    if (!F.on) return; if (performance.now() < F.danceUntil) return void (F.dT = setTimeout(back, 400));
    NXFMD.el.classList.remove("dance"); nxfmMandy(NXR.i, "cut");
  }, 1000);
}

/* ---------- voz: a gravação da frase toca pela Web Audio (dá para medir o microfone) e abaixa a música como no site ---------- */
const NXFMB = new Map();
// analisadores precisam estar ligados até a saída para o Safari processar: ganho zero
function nxfmZero() { const F = NXFM; if (!F.z) { F.z = we.ctx.createGain(); F.z.gain.value = 0; F.z.connect(we.ctx.destination) } return F.z }
function nxfmDuck(on) {
  Ht.spk = !!on;
  if (xe.run && xe.g) try { xe.g.gain.setTargetAtTime(on ? .2 : .55, we.ctx.currentTime, .25) } catch (e) {}
}
function nxfmStop() {
  const F = NXFM, sp = F.sp; F.sp = null;
  if (sp) { try { sp.src && (sp.src.onended = null, sp.src.stop()) } catch (e) {} clearTimeout(sp.to); nxfmDuck(0) }
  NXFMD.el && NXFMD.el.classList.remove("talk");
}
// sorteio "de saquinho": passa por todas as falas de um grupo, em ordem embaralhada, antes de repetir alguma; a nova rodada
// nunca começa pela última que ela disse. A posição fica guardada no navegador (nx_fmb), então também não repete de uma
// visita para a outra. O índice vale para os dois idiomas (as falas estão na mesma ordem em inglês e em português).
function nxfmBag(id, n) {
  const F = NXFM;
  if (!F.bag) { try { F.bag = JSON.parse(localStorage.getItem("nx_fmb") || "{}") } catch (e) { F.bag = {} } }
  let b = F.bag[id];
  if (!b || !Array.isArray(b.o) || b.o.length !== n || b.p >= n) {
    const last = b && Array.isArray(b.o) && b.o.length === n ? b.o[n - 1] : -1, o = [...Array(n).keys()];
    for (let i = n - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [o[i], o[j]] = [o[j], o[i]] }
    if (n > 1 && o[0] === last) [o[0], o[1]] = [o[1], o[0]];
    b = F.bag[id] = {o, p: 0};
  }
  const j = b.o[b.p++];
  try { localStorage.setItem("nx_fmb", JSON.stringify(F.bag)) } catch (e) {}
  return j;
}
function nxfmPick(group) { const arr = NXFMD.d.L[nxfmL()][group]; return arr[nxfmBag(group, arr.length)] }
function nxfmSay(kind, key, bye) {
  const F = NXFM, d = NXFMD.d; if (!d) return;
  let item = kind[0] === "_" ? nxfmPick(kind) : d.L[nxfmL()].st[key] && d.L[nxfmL()].st[key][kind];
  if (item && Array.isArray(item[0])) item = item[nxfmBag(key + "." + kind, item.length)];   // várias falas: sem repetir
  if (!item) return;
  if (key) (F.said[key] || (F.said[key] = {}))[kind] = 1;
  nxfmSpeak(item, {bye});
}
// fala um item [texto, voz]. o.q = pergunta do ouvinte (aparece acima da resposta); o.then = depois de falar (ex.: sintonizar)
function nxfmSpeak(item, o) {
  const F = NXFM; o = o || {};
  nxfmStop(); nxfmSeqKick();                                   // cada fala dela puxa uma animação nova
  const [text, url] = item, sp = F.sp = {text, t0: performance.now(), dur: Math.max(1.6, text.length / 15), bye: !!o.bye, w: text.split(/\s+/)};
  const el = NXFMD.el, tx = el && el.querySelector(".lt .tx");
  if (el) { const lt = el.querySelector(".lt"); clearTimeout(F.qT); lt.classList.toggle("ask", !!o.q); if (o.q) { lt.querySelector(".qq small").textContent = nxfmT("caller"); lt.querySelector(".qq span").textContent = "“" + o.q + "”" } }
  if (tx) { tx.innerHTML = sp.w.map(w => "<span>" + nxfmEsc(w) + "</span>").join(" "); sp.spans = [...tx.children] }
  el && el.classList.add("talk");
  const end = () => {
    if (F.sp !== sp) return; F.sp = null; nxfmDuck(0); el && el.classList.remove("talk"); sp.spans && sp.spans.forEach(s => s.classList.add("v"));
    if (o.q) F.qT = setTimeout(() => el && el.querySelector(".lt").classList.remove("ask"), 7000);
    if (o.then) setTimeout(() => F.on && o.then(), 250);
  };
  if (F.voice === 0 || !url || !we.ctx) { sp.to = setTimeout(end, sp.dur * 1000 + 600); return }
  // o iPhone pausa o áudio do site (outra fala, chamada, tela bloqueada): religa antes de falar, em vez de ficar muda
  if (we.ctx.state !== "running") {
    const c = we.ctx; let ok = 0;
    try { c.resume().then(() => { ok = 1 }).catch(() => {}) } catch (e) {}
    sp.to = setTimeout(function wait(t) {
      if (F.sp !== sp) return;
      if (c.state === "running") return nxfmSpeak(item, o);
      if ((t = (t || 0) + 1) < 8 && !ok) return void (sp.to = setTimeout(wait, 150, t));
      F.vfail = (F.vfail || 0) + 1; sp.t0 = performance.now(); sp.to = setTimeout(end, sp.dur * 1000);
    }, 150);
    return;
  }
  nxfmDuck(1);
  const play = buf => {
    if (F.sp !== sp) return;
    const c = we.ctx, s = c.createBufferSource(); s.buffer = buf;
    if (!F.vg) {
      // voz → limitador → saída: somada à música, a voz nunca estoura (estalo no alto-falante do celular)
      F.vg = c.createGain(); F.vg.gain.value = 1; F.va = c.createAnalyser(); F.va.fftSize = 256; F.vg.connect(F.va); F.va.connect(nxfmZero());
      // o compressor do navegador soma um ganho automático de ~+5 dB com esse ajuste: o pré-ganho de 0,565 desfaz, então
      // abaixo de 0,63 a voz sai igual e só os picos acima disso são segurados
      const L = c.createDynamicsCompressor(), pre = c.createGain(); pre.gain.value = .565;
      L.threshold.value = -9; L.knee.value = 3; L.ratio.value = 12; L.attack.value = .003; L.release.value = .15;
      F.vg.connect(pre); pre.connect(L); L.connect(c.destination); F.vb = new Uint8Array(F.va.fftSize);
    }
    s.connect(F.vg); sp.src = s; sp.t0 = performance.now(); sp.dur = buf.duration; s.onended = end;
    try { i("blip") } catch (e) {}
    s.start();
  };
  const b = NXFMB.get(url);
  if (b) return void play(b);
  fetch(url).then(r => { if (!r.ok) throw 0; return r.arrayBuffer() })
    .then(ab => new Promise((res, rej) => we.ctx.decodeAudioData(ab, res, rej)))
    .then(buf => { NXFMB.size > 40 && NXFMB.delete(NXFMB.keys().next().value); NXFMB.set(url, buf); play(buf) })
    .catch(() => { if (F.sp === sp) { sp.t0 = performance.now(); sp.to = setTimeout(end, sp.dur * 1000) } });
}

/* ---------- PERGUNTAR: perguntas prontas, como um ouvinte ligando para o programa (radio_fm_lines.py, QA) ---------- */
function nxfmAskOpen() { const p = NXFMD.el && NXFMD.el.querySelector(".akp"); return !!(p && !p.hidden) }
function nxfmAskBuild() {
  const el = NXFMD.el, d = NXFMD.d; if (!el || !d) return;
  const L = d.L[nxfmL()], chip = el.querySelector(".ak");
  chip.hidden = !(d.QA && L.qg);
  if (chip.hidden) return;
  el.querySelector(".akh b").textContent = nxfmT("askT"); el.querySelector(".akx").setAttribute("aria-label", nxfmT("askX"));
  el.querySelector(".akp").setAttribute("aria-label", nxfmT("askT"));
  el.querySelector(".akg").innerHTML = L.qg.map(([g, lab, ids]) => `<section><small>${nxfmEsc(lab)}</small>` +
    ids.map(id => `<button type="button" data-q="${id}">${nxfmEsc(L.qq[id])}</button>`).join("") + "</section>").join("");
}
// esfumado embaixo enquanto houver perguntas escondidas (o painel rola)
function nxfmAskMore() { const p = NXFMD.el && NXFMD.el.querySelector(".akp"); p && p.classList.toggle("more", p.scrollHeight - p.scrollTop - p.clientHeight > 6) }
function nxfmAskShow(on, focusBack) {
  const el = NXFMD.el; if (!el) return;
  const p = el.querySelector(".akp"), chip = el.querySelector(".ak");
  if (on) {
    // o painel fica acima do terço inferior, sem passar do topo da área da Mandy
    const mr = el.querySelector(".mz").getBoundingClientRect(), lr = el.querySelector(".lt").getBoundingClientRect();
    p.style.bottom = Math.round(mr.bottom - lr.top + 10) + "px"; p.style.maxHeight = Math.max(170, Math.round(lr.top - mr.top - 14)) + "px";
    p.hidden = false; chip.setAttribute("aria-expanded", "true"); chip.classList.add("on");
    p.scrollTop = 0; p.onscroll = nxfmAskMore; nxfmAskMore();
    const f = p.querySelector("[data-q]"); f && f.focus({preventScroll: true});
  } else if (!p.hidden) {
    p.hidden = true; chip.setAttribute("aria-expanded", "false"); chip.classList.remove("on");
    focusBack && chip.focus({preventScroll: true});
  }
}
function nxfmAsk(id) {
  const F = NXFM, d = NXFMD.d; if (!d || !d.QA || !d.QA[id]) return;
  const L = d.L[nxfmL()], meta = d.QA[id], k = NXR.i;
  nxfmAskShow(0);
  let item, to = -1;
  if (id === "when" || id === "next") { item = L.st[nxfmKey(k)][id]; if (id === "next") to = d.NX[k] }
  else {
    const all = L.qa[id].map((x, j) => j);
    let c = all.filter(j => !meta.to || meta.to[j] !== k);              // não indica a estação que já está tocando
    const prev = (F.lastQ || (F.lastQ = {}))[id];
    if (c.length > 1) c = c.filter(j => j !== prev);
    if (!c.length) c = all;
    const j = c[Math.random() * c.length | 0]; F.lastQ[id] = j;
    item = L.qa[id][j]; if (meta.to) to = meta.to[j];
  }
  if (!item) return;
  nxfmSpeak(item, {q: L.qq[id], then: to >= 0 && to !== NXR.i ? () => { NXFM.noOn = to; nxRSet(to) } : null});
}

/* ---------- Mandy dançando: loops em alfa empilhado (cor em cima, transparência embaixo) desenhados em WebGL ---------- */
const NXFMV = {vids: {}, cur: null, next: null, want: null, request: 0, swT: -9, gl: null};
function nxfmCodec() {
  if (NXFMV.codec) return NXFMV.codec;
  const v = document.createElement("video"), av1 = v.canPlayType('video/mp4; codecs="av01.0.05M.08"'), avc = v.canPlayType('video/mp4; codecs="avc1.640028"');
  return NXFMV.codec = av1 === "probably" && (!/iPhone|iPad|Macintosh/.test(navigator.userAgent) || !avc) ? "av1" : avc ? "avc" : av1 ? "av1" : "";
}
/* ---------- sequenciador: várias animações por estação, uma emendada na outra (pedido do dono, 13/12/2026) ----------
   d.V[id] = loop {av1, avc, bpm, d, n, free, e (energia), g (grupo)}; d.E["A>B"] = ponte {a, b, n, av1, avc}: depois do quadro
   a do loop A toca a ponte (n quadros, interpolada por movimento, sem fusão) e entra no loop B no quadro b.
   d.S[estação] = {b: loops quando ela só curte, d: loops quando ela dança}. A troca acontece no fim de uma frase musical
   (2 a 4 frases de 8 tempos, pelo BPM da estação) ou quando ela começa a falar; sem ordem fixa e sem repetir as últimas. */
const NXSQ = {cur: null, hist: [], plan: null, t0: 0, len: 9e9, route: []};
// caminho de uma animação até outra pelas pontes do pacote (até 3 pontes; ex.: outro trecho do mesmo vídeo e depois a pose
// neutra): a mais curta em número de pontes e, entre essas, em quadros de ponte
function nxfmRoute(from, to) {
  const E = NXFMD.d.E || {}; if (!from || from === to) return null;
  if (!NXSQ.adj) { NXSQ.adj = {}; for (const k in E) { const [a, b] = k.split(">"); (NXSQ.adj[a] = NXSQ.adj[a] || []).push(b) } }
  let best = null, fr = [[from]];
  for (let d = 0; d < 3 && !best; d++) {
    const nx = [];
    for (const p of fr) for (const b of NXSQ.adj[p[p.length - 1]] || []) {
      if (p.includes(b)) continue;
      const q = p.concat(b);
      if (b === to) { const w = q.slice(1).reduce((s, x, i) => s + E[q[i] + ">" + x].n, 0); if (!best || w < best.w) best = {p: q.slice(1), w} }
      else nx.push(q);
    }
    fr = nx;
  }
  return best && best.p;
}
function nxfmGoRoute(r) { NXSQ.route = r.slice(1); return nxfmGo(r[0]) }
function nxfmMandy(k, how) {
  const F = NXFM, d = NXFMD.d, S = nxfmPool(k), pool = performance.now() < (F.danceUntil || 0) ? S.d : S.b;
  const cur = NXSQ.cur, V = NXFMV;
  if (cur && pool.includes(cur)) {                      // a animação de agora serve na estação: continua, só acerta a velocidade
    if (V.cur && !V.cur.paused) { nxfmRates(); return nxfmSeqArm() }
    return nxfmUse(cur, nxfmBpm(k));
  }
  const via = cur && V.cur && !V.next ? pool.filter(t => nxfmRoute(cur, t)) : [];
  if (via.length && nxfmGL()) return nxfmGoRoute(nxfmRoute(cur, nxfmChoose(via)));
  if (how === "cut" && cur && V.cur && nxfmGL()) return nxfmCut(nxfmChoose(pool));   // mesma estação: corte no tempo
  nxfmUse(nxfmChoose(pool), nxfmBpm(k));                // outra estação (ou outro grupo, como a máscara do AKU): glitch de sintonia
}
function nxfmPool(k) {
  const d = NXFMD.d, S = d.S && d.S[nxfmKey(k)], ok = a => (a || []).filter(id => d.V[id]);
  const b = S ? ok(S.b) : [], dd = S ? ok(S.d) : [];
  const any = Object.keys(d.V); return {b: b.length ? b : [any[0]], d: dd.length ? dd : (b.length ? b : [any[0]])};
}
// próxima animação: nunca a mesma de agora e, se der, nenhuma das últimas
function nxfmChoose(arr) {
  const cur = NXSQ.cur, h = NXSQ.hist;
  const m = Math.min(3, arr.length - 2), rec = m > 0 ? h.slice(-m) : [];
  let c = arr.filter(x => x !== cur && !rec.includes(x));
  if (!c.length) c = arr.filter(x => x !== cur);
  if (!c.length) c = arr;
  return c[Math.random() * c.length | 0];
}
function nxfmRate(lp, bpm) {
  if (!lp || lp.free) return 1;
  let r = bpm / lp.bpm; while (r > 1.42) r /= 2; while (r < .71) r *= 2; return r;
}
function nxfmRates() {
  const d = NXFMD.d, bpm = nxfmBpm(NXR.i), V = NXFMV, P = NXSQ.plan, lp = d.V[NXSQ.cur];
  if (V.cur && lp && (!P || P.ph !== "br")) V.cur.playbackRate = nxfmRate(lp, bpm);
}
// quanto tempo esta animação fica: 2 a 4 frases de 8 tempos (as calmas, sem BPM, 9 a 16 s)
function nxfmSeqArm() {
  const lp = NXFMD.d.V[NXSQ.cur], bpm = nxfmBpm(NXR.i);
  NXSQ.t0 = performance.now();
  NXSQ.len = lp && !lp.free ? (2 + (Math.random() * 3 | 0)) * 8 * 60000 / bpm : 9000 + Math.random() * 7000;
  NXSQ.len = Math.max(NXSQ.len, 6500);
}
// ela começou a falar: troca de animação junto (se a de agora já teve pelo menos uns segundos)
function nxfmSeqKick() {
  if (!NXFM.on || NXSQ.plan || !NXSQ.cur) return;
  if (performance.now() - NXSQ.t0 > 3500) NXSQ.len = 0;
}
function nxfmVidEl(url, loop) {
  const V = NXFMV; let v = V.vids[url];
  if (!v) {
    v = V.vids[url] = document.createElement("video");
    v.muted = !0; v.playsInline = !0; v.setAttribute("playsinline", ""); v.preload = "auto"; v.crossOrigin = "anonymous";
    v.addEventListener("error", () => {
      v.nxbad = 1;
      if (NXSQ.plan && (NXSQ.plan.br === v || NXSQ.plan.tv === v)) NXSQ.plan = null, NXSQ.route = [], nxfmSeqArm();
      if (V.cur === v || V.next === v) { V.bad = 1; nxfmVid(); nxfmPoster(nxfmBpm(NXR.i)) }
    });
    v.src = url;
  }
  v.loop = !!loop;
  // no máximo 6 vídeos carregados (o celular tem poucos decodificadores): solta os mais antigos que não estão em uso
  V.lru = (V.lru || []).filter(u => u !== url).concat(url);
  const P = NXSQ.plan, busy = o => o === V.cur || o === V.next || (P && (o === P.br || o === P.tv));
  for (let j = 0; V.lru.length > 6 && j < V.lru.length; j++) {
    const u = V.lru[j], o = V.vids[u];
    if (u === url || (o && busy(o))) continue;
    if (o) { o.pause(); o.removeAttribute("src"); try { o.load() } catch (e) {} }
    delete V.vids[u]; V.lru.splice(j--, 1);
  }
  return v;
}
function nxfmSrc(e) { return e[nxfmCodec()] || e.avc }
// troca dura (abrir a FM, estação de outro grupo, voltar do chiado): glitch de sintonia de 0,32 s
function nxfmUse(id, bpm) {
  const V = NXFMV, d = NXFMD.d, lp = d.V[id]; if (!lp) return;
  NXSQ.plan = null; NXSQ.route = [];
  if (NXSQ.cur !== id) NXSQ.hist = NXSQ.hist.concat(id).slice(-6);
  NXSQ.cur = id; nxfmSeqArm();
  const rate = nxfmRate(lp, bpm);
  if (!nxfmGL()) { nxfmVid(); return nxfmPoster(bpm) }
  const v = nxfmVidEl(nxfmSrc(lp), 1);
  if (V.cur === v && !v.paused) { v.playbackRate = rate; return }
  V.next = null; V.want = id;
  const request = ++V.request;
  v.playbackRate = rate;
  v.play().then(() => {
    if (request !== V.request) return;
    if (V.cur === v) return;
    V.next = v; V.swT = performance.now();
  }).catch(() => {
    if (request !== V.request) return;
    nxfmVid(); nxfmPoster(bpm);
  });
}
// troca suave: prepara a ponte e o próximo loop (parado no quadro de entrada) e espera o loop de agora chegar ao quadro de saída
function nxfmGo(to) {
  const d = NXFMD.d, from = NXSQ.cur, e = d.E[from + ">" + to], V = NXFMV;
  if (!e || !V.cur) return nxfmUse(to, nxfmBpm(NXR.i));
  const P = NXSQ.plan = {from, to, e, ph: "prep", t: performance.now(), ok: e.n ? 0 : 1, lf: -1};
  P.br = e.n ? nxfmVidEl(nxfmSrc(e), 0) : null; P.tv = nxfmVidEl(nxfmSrc(d.V[to]), 1);
  P.br && nxfmPrime(P, P.br, 0); nxfmPrime(P, P.tv, e.b / 30);
  return P;
}
// sem caminho por movimento entre as duas animações (vídeos diferentes, mãos em outro lugar): corte seco NA BATIDA, com um
// "punch" de câmera (aproxima 5% e volta) e um brilho curto, como corte de clipe musical. Nada de fusão.
function nxfmCut(to) {
  const d = NXFMD.d, V = NXFMV, lp = d.V[to]; if (!V.cur || !lp) return nxfmUse(to, nxfmBpm(NXR.i));
  const P = NXSQ.plan = {from: NXSQ.cur, to, e: null, ph: "prep", t: performance.now(), ok: 1, lf: -1, br: null};
  P.tv = nxfmVidEl(nxfmSrc(lp), 1);
  nxfmPrime(P, P.tv, ((Math.random() * (lp.n || 30)) | 0) / 30);
  return P;
}
// deixa o vídeo pronto, parado no quadro certo (o iPhone só mostra o quadro de um vídeo que já tocou uma vez: toca, pausa e posiciona)
function nxfmPrime(P, v, t) {
  let done = 0;
  const fin = () => { if (done || NXSQ.plan !== P) return; done = 1; v.removeEventListener("seeked", fin); P.ok++ };
  const seek = () => { if (NXSQ.plan !== P) return; v.addEventListener("seeked", fin); v.currentTime = t; if (Math.abs(v.currentTime - t) < 1e-3 && v.readyState >= 2) setTimeout(fin, 60) };
  const go = () => v.play().then(() => { v.pause(); seek() }).catch(seek);
  v.readyState >= 2 ? go() : v.addEventListener("loadeddata", go, {once: !0});
}
function nxfmSeqTick(now) {
  const V = NXFMV, d = NXFMD.d, P = NXSQ.plan;
  if (!P) {
    if (!NXSQ.cur || V.next || !V.cur || now - NXSQ.t0 < NXSQ.len) return;
    // fim da frase musical (passo do motor da rádio: 32 semicolcheias = 8 tempos); sem o passo, troca na hora
    const st = xe.step; if (st > 0 && st % 32 > 2 && now - NXSQ.t0 < NXSQ.len + 8000) return;
    const S = nxfmPool(NXR.i), pool = now < (NXFM.danceUntil || 0) ? S.d : S.b;
    // próxima animação da estação (sem repetir as últimas); chega nela pelo próprio vídeo / pela pose neutra quando há
    // caminho, senão corta na batida
    const cand = pool.filter(t => t !== NXSQ.cur);
    if (!cand.length) return nxfmSeqArm();
    const to = nxfmChoose(cand), r = nxfmRoute(NXSQ.cur, to);
    return r ? nxfmGoRoute(r) : nxfmCut(to);
  }
  const bpm = nxfmBpm(NXR.i);
  if (P.ph === "prep") {
    if (P.ok < 2) { if (now - P.t > 6000) { NXSQ.plan = null; NXSQ.route = []; nxfmSeqArm() } return }
    P.ph = P.e ? "wait" : "cut"; P.t = now;
  }
  if (P.ph === "wait") {
    const v = V.cur, lp = d.V[P.from]; if (!v || !lp) return void (NXSQ.plan = null, NXSQ.route = []);
    const n = lp.n || Math.round(lp.d * 30), f = Math.floor(v.currentTime * 30 + .02) % n, x = (P.e.a + 1) % n;
    const crossed = P.lf >= 0 && (P.lf <= f ? P.lf < x && x <= f : x > P.lf || x <= f);   // passou pelo quadro de saída (com a volta do loop)
    P.lf = f;
    if (!(f === x || crossed)) { if (now - P.t > 9000) { NXSQ.plan = null; NXSQ.route = []; nxfmSeqArm() } return }
    const old = V.cur, rA = nxfmRate(lp, bpm), rB = nxfmRate(d.V[P.to], bpm);
    NXSQ.brs = (NXSQ.brs || 0) + 1;
    if (!P.br) { P.ph = "br"; P.br = null; return nxfmSeqLand(P, old, bpm) }      // trechos encostados: entra direto
    P.br.playbackRate = (rA + rB) / 2; P.br.play().catch(() => {});
    V.cur = P.br; V.next = null; old.pause(); P.ph = "br";
    return;
  }
  if (P.ph === "cut") {
    // espera a batida: começo de um tempo no motor da rádio (4 semicolcheias) ou o bumbo medido no som
    const sn = nxfmStepNow(), bt = Math.floor(sn / 4), beat = sn >= 0 ? P.lb !== undefined && bt !== P.lb : NXFM.kick > .9;
    P.lb = bt;
    if (!beat && now - P.t < 2500) return;
    V.punch = now; NXSQ.cuts = (NXSQ.cuts || 0) + 1; return nxfmSeqLand(P, V.cur, bpm);
  }
  if (P.ph === "br") {
    const b = P.br, n = P.e.n;
    if (!(b.ended || b.currentTime >= (n - .6) / 30)) return;
    nxfmSeqLand(P, b, bpm);
  }
}
// semicolcheia que está tocando AGORA (o motor da rádio agenda até 0,3 s adiantado: xe.step é a próxima a agendar)
function nxfmStepNow() {
  const c = we.ctx, S = NXR.st[NXR.i] || {}, T = S.e || (typeof Ee !== "undefined" ? Ee : .13);
  return c && xe.run && xe.step > 0 ? xe.step - Math.max(0, xe.t - c.currentTime) / T : -1;
}
function nxfmSeqLand(P, old, bpm) {
  const V = NXFMV, d = NXFMD.d, tv = P.tv;
  tv.playbackRate = nxfmRate(d.V[P.to], bpm); tv.play().catch(() => {});
  V.cur = tv; V.next = null; V.want = P.to; old && old !== tv && old.pause();
  NXSQ.plan = null; NXSQ.cur = P.to;
  if (NXSQ.route.length) return nxfmGo(NXSQ.route.shift());   // caminho com mais de uma ponte: segue para a próxima
  NXSQ.hist = NXSQ.hist.concat(P.to).slice(-6); nxfmSeqArm();
}
function nxfmPoster(bpm) {
  const el = NXFMD.el, img = el.querySelector(".mp");
  if (!img.getAttribute("src")) img.src = NXFMD.d.P;
  img.hidden = !1;
  el.querySelector(".mc").style.visibility = "hidden";
  img.style.animationDuration = (60 / (bpm || 90) * 2).toFixed(3) + "s";
}
function nxfmVid() {
  const V = NXFMV;
  V.request++; NXSQ.plan = null; NXSQ.route = [];
  V.want = V.cur = V.next = null;
  Object.values(V.vids).forEach(v => v.pause());
}
function nxfmGL() {
  // A dança da rádio vale em qualquer modo do site, também no leve (o celular cai nele sozinho): pedido do dono em 12/12/2026,
  // depois que a troca por imagem parada no modo leve ("Reduz carga de mídia…") tirou a animação. Sem GPU ela já fica menor e a 15 qps.
  const V = NXFMV;
  if (V.gl) return V.gl;
  if (V.nogl || V.bad) return null;
  if (matchMedia("(prefers-reduced-motion: reduce)").matches || !nxfmCodec()) { V.nogl = 1; return null }
  const cv = NXFMD.el.querySelector(".mc"), gl = cv.getContext("webgl", {premultipliedAlpha: !0, alpha: !0, antialias: !1});
  if (!gl) { V.nogl = 1; return null }
  // WebGL por software (sem GPU): Mandy menor e a 15 qps, para não pesar a CPU
  let rn = gl.getParameter(gl.RENDERER) || ""; const di = gl.getExtension("WEBGL_debug_renderer_info"); di && (rn = gl.getParameter(di.UNMASKED_RENDERER_WEBGL) || rn);
  V.sw = /swiftshader|llvmpipe|softpipe|software|basic render/i.test(rn);
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o };
  const p = gl.createProgram();
  gl.attachShader(p, sh(gl.VERTEX_SHADER, "attribute vec2 q;varying vec2 u;void main(){u=q;gl_Position=vec4(q.x*2.-1.,1.-q.y*2.,0.,1.);}"));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, `precision mediump float;varying vec2 u;uniform sampler2D t;uniform float g,tm,k,z;uniform vec3 c;
float h(float n){return fract(sin(n)*43758.5453);}
void main(){vec2 p=vec2(.5,.3)+(u-vec2(.5,.3))/(1.+.07*z);float bd=floor(p.y*28.+floor(tm*24.)*3.1),r=h(bd*12.9898);p.x+=g*(r-.5)*.16*step(.5,r);float d=g*.014;
vec4 s=texture2D(t,vec2(p.x,p.y*.5));vec3 o=vec3(texture2D(t,vec2(p.x+d,p.y*.5)).r,s.g,texture2D(t,vec2(p.x-d,p.y*.5)).b);
float a=texture2D(t,vec2(p.x,.5+p.y*.5)).g;a=clamp((a-.02)*1.03,0.,1.);
float e=clamp(a*(1.-a)*3.2,0.,1.);o=min(o+c*e*(.35+.5*k+z)+c*a*z*.18,vec3(a));
o*=1.-g*.3*step(.5,fract(gl_FragCoord.y*.5));gl_FragColor=vec4(o*step(.0,a),a);}`));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { V.nogl = 1; return null }
  gl.useProgram(p);
  const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
  const lq = gl.getAttribLocation(p, "q"); gl.enableVertexAttribArray(lq); gl.vertexAttribPointer(lq, 2, gl.FLOAT, !1, 0, 0);
  const tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx);
  [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(x => gl.texParameteri(gl.TEXTURE_2D, x, gl.CLAMP_TO_EDGE));
  [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(x => gl.texParameteri(gl.TEXTURE_2D, x, gl.LINEAR));
  V.U = {g: gl.getUniformLocation(p, "g"), tm: gl.getUniformLocation(p, "tm"), k: gl.getUniformLocation(p, "k"), z: gl.getUniformLocation(p, "z"), c: gl.getUniformLocation(p, "c")};
  V.gl = gl; nxfmSize(); return gl;
}
function nxfmSize() {
  const cv = NXFMD.el && NXFMD.el.querySelector(".mc"); if (!cv) return;
  const r = cv.getBoundingClientRect(), s = NXFMV.sw ? 1 : Math.min(devicePixelRatio || 1, 2), w = Math.round(Math.min(r.width * s, NXFMV.sw ? 520 : 1100)), h = Math.round(w * 5 / 4);
  if (w > 0 && (cv.width !== w || cv.height !== h)) { cv.width = w; cv.height = h; NXFMV.gl && NXFMV.gl.viewport(0, 0, w, h) }
  const vz = NXFMD.el.querySelector(".vz canvas"), q = vz.parentNode.getBoundingClientRect();
  vz.width = Math.round(q.width * s); vz.height = Math.round(q.height * s);
}
function nxfmHex(h) { const n = parseInt(h.slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255] }
function nxfmDrawMandy(now) {
  const V = NXFMV, gl = V.gl; if (!gl) return;
  nxfmSeqTick(now);
  const T = (now - V.swT) / 320;                       // troca de loop: glitch de sintonia de 0,32 s (como no vídeo)
  if (V.next && (T >= .5 || !V.cur)) { const o = V.cur; V.cur = V.next; V.next = null; o && o !== V.cur && o.pause() }
  const v = V.cur; if (!v || v.readyState < 2) return;
  let g = T >= 0 && T < 1 ? Math.pow(1 - Math.abs(T - .5) * 2, 1.4) : 0;
  // corte na batida: a câmera "dá um soco" (aproxima 7%) e volta em 0,4 s, com um brilho na cor da estação
  const zt = V.punch ? 1 - (now - V.punch) / 400 : 0, z = zt > 0 ? zt * zt : 0;
  g = Math.max(g, z * .6);                             // e um glitch curto, mais fraco que o da troca de estação
  // só envia a textura quando o vídeo tem quadro novo (≈30 qps), não a cada quadro da tela
  if (v !== V.lastV) {
    V.lastV = v; V.frN = 1; V.fr = 0;
    if (v.requestVideoFrameCallback && !v.nxcb) { v.nxcb = 1; const cb = () => { V.lastV === v && V.frN++; v.requestVideoFrameCallback(cb) }; v.requestVideoFrameCallback(cb) }
  }
  const fresh = v.requestVideoFrameCallback ? V.fr !== V.frN : (V.fc2 = (V.fc2 || 0) + 1) % 2 === 0;
  if (!fresh && !g && !z) return;
  if (V.sw && !g && !z && (V.frN & 1)) return;              // sem GPU: um quadro de vídeo sim, outro não
  V.fr = V.frN;
  try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, v) } catch (e) {
    V.bad = 1;
    nxfmVid();
    return nxfmPoster(nxfmBpm(NXR.i));
  }
  const th = NXFMD.d.TH[nxfmKey(NXR.i)];
  gl.uniform1f(V.U.g, g); gl.uniform1f(V.U.tm, now / 1000); gl.uniform1f(V.U.k, NXFM.kick || 0); gl.uniform1f(V.U.z, z); gl.uniform3fv(V.U.c, nxfmHex(th.a));
  gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  if (gl.canvas.style.visibility === "hidden") {
    gl.canvas.style.visibility = "";
    NXFMD.el.querySelector(".mp").hidden = !0;
  }
}

/* ---------- quadro: visualizador, batida, relógio, medidor do microfone ---------- */
function nxfmFrame(now) {
  const F = NXFM; if (!F.on) return;
  F.raf = requestAnimationFrame(nxfmFrame);
  const el = NXFMD.el, c = we.ctx;
  nxtuTick(now);
  if (!F.an && c && xe.g) { F.an = c.createAnalyser(); F.an.fftSize = 2048; F.an.smoothingTimeConstant = .55; (NXTU.mx || xe.g).connect(F.an); F.an.connect(nxfmZero()); F.fb = new Uint8Array(F.an.frequencyBinCount); F.tb = new Uint8Array(F.an.fftSize); F.hold = new Float32Array(44) }
  // batida: energia dos graves acima da média recente
  let low = 0;
  if (F.an) {
    F.an.getByteFrequencyData(F.fb);
    const hz = c.sampleRate / F.an.fftSize; for (let j = Math.floor(40 / hz); j < Math.ceil(130 / hz); j++) low += F.fb[j]; low /= Math.ceil(130 / hz) - Math.floor(40 / hz);
    F.lavg = (F.lavg || low) * .94 + low * .06;
    if (low > F.lavg * 1.18 + 6 && now - (F.lk || 0) > 180) { F.kick = 1; F.lk = now } else F.kick = (F.kick || 0) * .9;
  }
  const kk = Math.round((F.kick || 0) * 50) / 50; if (kk !== F.kk0) { F.kk0 = kk; el.style.setProperty("--kk", kk) }
  nxfmDrawMandy(now);
  (F.fc & 1) || nxfmViz(now);                          // visualizador a 30 qps (metade do custo, igual a olho nu)
  // fala: palavras aparecem no tempo da gravação, medidor do microfone
  const sp = F.sp;
  if (sp && sp.spans) { const e = (now - sp.t0) / 1000 / sp.dur, n = sp.spans.length; let ch = 0; const tot = sp.text.length;
    sp.spans.forEach((s, j) => { ch += sp.w[j].length + 1; (ch - sp.w[j].length) / tot <= e * 1.04 + .02 && s.classList.add("v") }) }
  if ((F.fc = (F.fc || 0) + 1) % 2 === 0) {
    let lv = 0; if (sp && sp.src && F.va) { F.va.getByteTimeDomainData(F.vb); for (let j = 0; j < F.vb.length; j++) { const x = (F.vb[j] - 128) / 128; lv += x * x } lv = Math.min(1, Math.sqrt(lv / F.vb.length) * 5) }
    else if (sp) lv = .3 + .3 * Math.sin(now / 90);
    if (lv || F.mtOn) { F.mtOn = !!lv; el.querySelectorAll(".mt i").forEach((b, j) => b.style.transform = "scaleY(" + Math.max(.12, lv * (.55 + .45 * Math.sin(now / 70 + j * 1.7))).toFixed(2) + ")") }
  }
  if (F.fc % 15 === 0) {                                // 4×/s: relógio, tempo na estação, compasso
    const d = new Date(), q = s => el.querySelector(s), mm = x => String(Math.floor(x / 60)).padStart(2, "0") + ":" + String(Math.floor(x % 60)).padStart(2, "0");
    q(".ck b").textContent = String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
    q(".ck small").textContent = d.toLocaleDateString(nxfmL() === "pt" ? "pt-BR" : "en-US", {weekday: "short", day: "2-digit", month: "short"}).toUpperCase();
    const on = (now - F.visit) / 1000, ses = (now - F.t0) / 1000, st = Math.max(0, xe.step || 0);
    q(".pg .t0").textContent = mm(on); q(".pg .t1").textContent = nxfmT("bar") + " " + ((st >> 4) % 8 + 1) + "/8";
    q(".pg .bar i").style.transform = "scaleX(" + ((st % 128) / 128).toFixed(3) + ")";
    q(".br").textContent = nxfmT("bar") + " " + ((st >> 4) + 1);
    q(".wt .t").textContent = mm(ses); q(".rg .p").style.strokeDashoffset = (264 * (1 - (ses % 1500) / 1500)).toFixed(1);
    el.querySelector(".air").classList.toggle("on", !!sp); q(".air span").textContent = sp ? nxfmT("air") : nxfmT("auto");
  }
}
function nxfmViz(now) {
  const F = NXFM, cv = NXFMD.el.querySelector(".vz canvas"), x = cv.getContext("2d"), W = cv.width, H = cv.height; if (!W || !F.an) return;
  const th = NXFMD.d.TH[nxfmKey(NXR.i)], N = F.hold.length, hz = we.ctx.sampleRate / F.an.fftSize;
  x.clearRect(0, 0, W, H);
  const g = x.createLinearGradient(0, H, 0, 0); g.addColorStop(0, th.a); g.addColorStop(1, th.b);
  const bw = W / N; x.fillStyle = g;
  for (let j = 0; j < N; j++) {
    const f0 = 40 * Math.pow(7500 / 40, j / N), f1 = 40 * Math.pow(7500 / 40, (j + 1) / N); let s = 0, n = 0;
    for (let b = Math.floor(f0 / hz); b <= Math.ceil(f1 / hz); b++) { s += F.fb[b] || 0; n++ }
    const v = Math.pow(s / n / 255, 1.4); F.hold[j] = Math.max(v, F.hold[j] * .93);
    const h = Math.max(2, v * H * .86); x.globalAlpha = .9; x.fillRect(j * bw + bw * .18, H - h, bw * .64, h);
    x.globalAlpha = .55; x.fillRect(j * bw + bw * .18, H - F.hold[j] * H * .86 - 3, bw * .64, 2);
  }
  x.globalAlpha = .8; x.strokeStyle = th.b; x.lineWidth = Math.max(1, W / 600); x.beginPath();
  F.an.getByteTimeDomainData(F.tb); const st = Math.max(1, Math.floor(F.tb.length / 220));
  for (let j = 0, k = 0; j < F.tb.length; j += st, k++) { const px = j / F.tb.length * W, py = H * .38 + (F.tb[j] - 128) / 128 * H * .3; k ? x.lineTo(px, py) : x.moveTo(px, py) }
  x.stroke(); x.globalAlpha = 1;
}

/* ---------- entradas: botão no menu de estações, link #fm, teclas ---------- */
(function () {
  addEventListener("keydown", e => {
    if (!NXFM.on) return;
    const a = document.activeElement; if (a && /INPUT|TEXTAREA/.test(a.tagName)) return;
    if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); nxfmAskOpen() ? nxfmAskShow(0, 1) : nxfmClose() }
    else if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); e.stopImmediatePropagation(); nxtuStep(e.key === "ArrowRight" ? 1 : -1) || nxRadio(e.key === "ArrowRight" ? 1 : -1) }
  }, !0);
  document.addEventListener("click", e => { if (e.target.closest(".nxrm-fm")) { e.stopPropagation(); nxfmOpen() } }, !0);
  const go = () => /^#fm$/.test(location.hash) && setTimeout(nxfmOpen, 400);
  addEventListener("hashchange", () => { if (/^#fm$/.test(location.hash)) NXFM.on || nxfmOpen(); else NXFM.on && location.hash && nxfmClose() });
  document.readyState === "complete" ? go() : addEventListener("load", go);
  document.addEventListener("visibilitychange", () => { if (!NXFM.on) return; document.hidden ? nxfmVid() : nxfmMandy(NXR.i) });
})();
// estado para os testes automáticos (o script do site não fica no escopo global)
NXFM.dbg = () => ({tu: NXTU.f == null ? null : {f: +NXTU.f.toFixed(2), s: +NXTU.s.toFixed(2), k: NXTU.k, lk: NXTU.lk, i: NXR.i, mv: NXTU.moving, sw: !!NXTU.sw, att: !!NXTU.tg, gm: NXTU.tg && +NXTU.tg.gain.value.toFixed(3), gs: NXTU.sg && +NXTU.sg.gain.value.toFixed(3), lp: NXTU.tf && Math.round(NXTU.tf.frequency.value), rms: NXFM.an ? (() => { const b = new Float32Array(NXFM.an.fftSize); NXFM.an.getFloatTimeDomainData(b); let q = 0; for (const x of b) q += x * x; return +Math.sqrt(q / b.length).toFixed(4) })() : null, fq: NXTU.ui.fq && NXTU.ui.fq.textContent, ts: NXTU.ui.ts && NXTU.ui.ts.textContent, nm: NXFMD.el && NXFMD.el.querySelector(".np .nm").textContent}, mon: Oe.on, spk: Ht.spk, say: (X("#say") || {}).textContent, on: NXFM.on, gl: !!NXFMV.gl, nogl: NXFMV.nogl, bad: NXFMV.bad, codec: NXFMV.codec, cur: NXFMV.cur && NXFMV.cur.src.split("/").pop(),
  rs: NXFMV.cur && NXFMV.cur.readyState, seq: NXSQ.cur, ph: NXSQ.plan && NXSQ.plan.ph + ":" + NXSQ.plan.to, hist: NXSQ.hist.join(","), route: NXSQ.route.join(","), cuts: NXSQ.cuts || 0, brs: NXSQ.brs || 0, left: Math.round((NXSQ.len - (performance.now() - NXSQ.t0)) / 100) / 10, rate: NXFMV.cur && +NXFMV.cur.playbackRate.toFixed(3), sp: NXFM.sp && NXFM.sp.text, src: !!(NXFM.sp && NXFM.sp.src), vfail: NXFM.vfail || 0,
  ctx: we.ctx && we.ctx.state, run: xe.run, g: xe.g && +xe.g.gain.value.toFixed(3), st: NXR.st[NXR.i].n, an: !!NXFM.an, kick: NXFM.kick && +NXFM.kick.toFixed(2), title: document.title, hash: location.hash});
function nxfmMenuBtn(m) {
  let b = m.querySelector(".nxrm-fm");
  if (!b) { b = document.createElement("button"); b.type = "button"; b.className = "nxrm-fm"; b.dataset.noi18n = 1; m.querySelector(".nxrm-t").after(b) }
  b.innerHTML = '<i></i><span><b>▶ ' + nxfmT("menu") + '</b><small>' + nxfmT("menu2") + '</small></span><em>›</em>';
}
