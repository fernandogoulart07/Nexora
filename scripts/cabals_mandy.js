/* NEXORA CABALS: a Mandy apresenta a página (é um teste e está sendo melhorada) com PULAR e TUTORIAL COMPLETO, uma vez a cada
   abertura do site (entrar de novo na NEXORA CABALS com o site aberto não repete; recarregar conta como abrir de novo).
   O tutorial ilumina cada parte da tela (spotlight) e a Mandy explica num balão com o retrato dela, com voz gravada.
   Fonte legível; scripts/cabals_mandy.py injeta no site (dados em NXCMD: falas, vozes, passos e imagens das poses).
   Prefixo nxcm / NXCM. Usa do site: we/xe (áudio), i() (efeitos), Oe.voice (voz da Mandy), Ht; da NEXORA CABALS: NXCB,
   NXC, nxcbLg, nxcbE, nxcbS, nxcbEv, nxcbSel. */
const NXCM = {el: null, mode: "", k: 0, li: -1, sp: null, raf: 0, prev: null, mute: 0, pose: -1, pf: 0, shown: 0};
const NXCMB = new Map();
function nxcmD() { return NXCMD.L[nxcbLg()] || NXCMD.L.en }
function nxcmU(k) { return nxcmD().ui[k] }
function nxcmOn() { return !!(NXCM.el && NXCM.mode) }
function nxcmRM() { try { return matchMedia("(prefers-reduced-motion: reduce)").matches } catch (e) { return false } }
function nxcmSheet() { return innerWidth <= 640 }
function nxcmPic(p) {
  const B = NXCMD.B;
  return `<picture><source type="image/avif" srcset="${B.avif[p] || ""}"><img alt="" src="${B.webp[p] || ""}" decoding="async" draggable="false"></picture>`;
}
// sorteio "de saquinho" (como na NEXORA FM): passa por todas as falas antes de repetir; a rodada nova não começa pela última
function nxcmBag(n) {
  let b = null; try { b = JSON.parse(localStorage.getItem("nx_cmb") || "null") } catch (e) {}
  if (!b || !Array.isArray(b.o) || b.o.length !== n || b.p >= n) {
    const last = b && Array.isArray(b.o) && b.o.length === n ? b.o[n - 1] : -1, o = [...Array(n).keys()];
    for (let j = n - 1; j > 0; j--) { const r = Math.random() * (j + 1) | 0; [o[j], o[r]] = [o[r], o[j]] }
    if (n > 1 && o[0] === last) [o[0], o[1]] = [o[1], o[0]];
    b = {o, p: 0};
  }
  const k = b.o[b.p++];
  try { localStorage.setItem("nx_cmb", JSON.stringify(b)) } catch (e) {}
  return k;
}

/* ---------- montagem ---------- */
function nxcmMount() {
  if (NXCM.el) return;
  try { NXCM.mute = +localStorage.getItem("nx_cmv") === 1 ? 1 : 0 } catch (e) {}
  const el = document.createElement("div");
  el.id = "nxcm"; el.hidden = true; el.dataset.noi18n = 1;
  const vo = '<button class="cm-vo" type="button" data-c="vo"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path class="w" d="M16 8.5a5 5 0 0 1 0 7M18.6 6a8.5 8.5 0 0 1 0 12"/><path class="x" d="M16.5 9.5l5 5M21.5 9.5l-5 5"/></svg></button>';
  el.innerHTML = '<div class="cm-dim"></div><div class="cm-spot" aria-hidden="true"></div>' +
    '<section class="cm-in" role="dialog" aria-modal="true"><div class="cm-fig" aria-hidden="true"><i class="cm-floor"></i></div>' +
    '<div class="cm-bub"><span class="cm-stamp" aria-hidden="true"></span><header class="cm-hd"><b class="who"></b><small class="role"></small>' + vo + '</header>' +
    '<span class="cm-beta"></span><p class="cm-tx" aria-live="polite"></p><div class="cm-eq" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>' +
    '<div class="cm-act"><button class="cm-skip" type="button" data-c="skip"></button><button class="cm-go" type="button" data-c="tour"></button></div></div></section>' +
    '<section class="cm-co" role="dialog" aria-modal="true"><i class="cm-arw" aria-hidden="true"></i><header class="cm-ch"><div class="cm-av" aria-hidden="true"><div class="cm-avi"></div><i class="ring"></i></div>' +
    '<div class="cm-cht"><small class="cm-n"></small><b class="cm-h"></b></div>' + vo + '</header><p class="cm-tx" aria-live="polite"></p>' +
    '<div class="cm-dots"></div><div class="cm-nav"><button class="cm-quit" type="button" data-c="quit"></button><span></span>' +
    '<button class="cm-prev" type="button" data-c="prev"></button><button class="cm-next" type="button" data-c="next"></button></div></section>';
  document.body.appendChild(el); NXCM.el = el;
  el.addEventListener("click", nxcmClick);
  // reposiciona o destaque quando a tela muda de tamanho ou a página da NEXORA CABALS rola
  let q = 0; const re = () => { if (NXCM.mode !== "tour" || q) return; q = requestAnimationFrame(() => { q = 0; nxcmPlace(0) }) };
  addEventListener("resize", re, {passive: true});
  document.addEventListener("scroll", re, {capture: true, passive: true});
  // teclas: Esc pula / sai do tutorial; ← → andam nos passos. Antes dos atalhos da página (captura na janela)
  addEventListener("keydown", e => {
    if (!nxcmOn()) return;
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); return void (NXCM.mode === "tour" ? nxcmQuit() : nxcmSkip()) }
    if (NXCM.mode === "tour" && (e.key === "ArrowRight" || e.key === "ArrowLeft")) {
      e.preventDefault(); e.stopPropagation(); nxcmGo(NXCM.k + (e.key === "ArrowRight" ? 1 : -1));
    }
  }, true);
  // troca de idioma com a Mandy aberta: redesenha e fala de novo no idioma novo
  new MutationObserver(() => { if (!nxcmOn()) return; NXCM.mode === "intro" ? nxcmIntroDraw(1) : nxcmStep(1) })
    .observe(document.documentElement, {attributes: true, attributeFilter: ["lang"]});
}
// botão "? TUTORIAL" ao lado do "‹ NEXORA" (texto no idioma atual)
function nxcmHelp(root) {
  const b = root && root.querySelector(".cb-help"); if (!b) return;
  b.textContent = nxcmU("help"); b.title = nxcmU("helpT"); b.setAttribute("aria-label", nxcmU("helpT"));
}
function nxcmVoBtn() {
  NXCM.el.querySelectorAll(".cm-vo").forEach(b => {
    const on = !NXCM.mute; b.classList.toggle("off", !on); b.setAttribute("aria-pressed", on ? "true" : "false");
    b.title = nxcmU(on ? "von" : "voff"); b.setAttribute("aria-label", b.title);
  });
}

/* ---------- voz: a gravação toca pela Web Audio, com limitador, e abaixa a música como no site ---------- */
function nxcmDuck(on) {
  try { Ht.spk = !!on } catch (e) {}
  try { xe.run && xe.g && xe.g.gain.setTargetAtTime(on ? .2 : .55, we.ctx.currentTime, .25) } catch (e) {}
}
function nxcmStop() {
  const sp = NXCM.sp; NXCM.sp = null; cancelAnimationFrame(NXCM.raf);
  if (sp) { clearTimeout(sp.to); try { sp.src && (sp.src.onended = null, sp.src.stop()) } catch (e) {} sp.fin(1) }
  NXCM.el && NXCM.el.classList.remove("talk");
}
function nxcmVoice() { return !NXCM.mute && !(typeof Oe !== "undefined" && Oe.voice === false) }
// fala [texto, voz] na caixa tx; cue(f) recebe o andamento da fala (0 a 1): troca de pose no meio da fala
function nxcmSay(tx, item, cue) {
  nxcmStop();
  const [text, url] = item, W = text.split(/\s+/);
  tx.innerHTML = W.map(w => "<span>" + nxcbE(w) + "</span>").join(" ");
  const S = [...tx.children], at = []; let c = 0; W.forEach(w => { at.push(c); c += w.length + 1 });
  const sp = NXCM.sp = {dur: Math.max(2.2, text.length / 15), t0: performance.now(), done: 0};
  const talk = url && nxcmVoice() && typeof we !== "undefined";
  tx.classList.toggle("all", !talk);
  const show = f => { const lim = f * c + 1; S.forEach((s, j) => s.classList.toggle("v", at[j] <= lim)); cue && cue(f) };
  sp.fin = cut => {
    if (sp.done) return; sp.done = 1; if (NXCM.sp === sp) NXCM.sp = null; cancelAnimationFrame(NXCM.raf);
    if (talk) nxcmDuck(0); NXCM.el && NXCM.el.classList.remove("talk"); S.forEach(s => s.classList.add("v")); !cut && cue && cue(1);
    NXCM.el && NXCM.el.querySelectorAll(".cm-go,.cm-next").forEach(b => b.classList.add("pulse"));
  };
  const loop = () => { if (NXCM.sp !== sp) return; const f = Math.min(1, (performance.now() - sp.t0) / 1000 / sp.dur); show(f); f < 1 ? NXCM.raf = requestAnimationFrame(loop) : sp.fin(0) };
  NXCM.el.querySelectorAll(".cm-go,.cm-next").forEach(b => b.classList.remove("pulse"));
  if (!talk) { show(0); NXCM.raf = requestAnimationFrame(loop); return }
  show(0);
  try { if (!we.ctx) n() } catch (e) {}
  const ctx = we.ctx;
  if (!ctx) { NXCM.raf = requestAnimationFrame(loop); return }
  const play = buf => {
    if (NXCM.sp !== sp) return;
    if (!NXCM.vg) {
      // voz → limitador → saída (como na NEXORA FM): somada à música, a voz nunca estoura
      NXCM.vg = ctx.createGain(); const L = ctx.createDynamicsCompressor(), pre = ctx.createGain(); pre.gain.value = .565;
      L.threshold.value = -9; L.knee.value = 3; L.ratio.value = 12; L.attack.value = .003; L.release.value = .15;
      NXCM.vg.connect(pre); pre.connect(L); L.connect(ctx.destination);
    }
    const s = ctx.createBufferSource(); s.buffer = buf; s.connect(NXCM.vg); sp.src = s;
    sp.t0 = performance.now(); sp.dur = buf.duration; s.onended = () => sp.fin(0);
    nxcmDuck(1); NXCM.el.classList.add("talk");
    try { i("blip") } catch (e) {}
    s.start(); cancelAnimationFrame(NXCM.raf); NXCM.raf = requestAnimationFrame(loop);
  };
  const get = () => {
    const b = NXCMB.get(url); if (b) return void play(b);
    fetch(url).then(r => { if (!r.ok) throw 0; return r.arrayBuffer() })
      .then(ab => new Promise((res, rej) => ctx.decodeAudioData(ab, res, rej)))
      .then(buf => { NXCMB.size > 24 && NXCMB.delete(NXCMB.keys().next().value); NXCMB.set(url, buf); play(buf) })
      .catch(() => { if (NXCM.sp === sp) { tx.classList.add("all"); sp.t0 = performance.now(); NXCM.raf = requestAnimationFrame(loop) } });
  };
  // o iPhone pausa o áudio do site: religa antes de falar, em vez de ficar muda
  if (ctx.state !== "running") {
    let tries = 0; try { ctx.resume() } catch (e) {}
    const wait = () => {
      if (NXCM.sp !== sp) return;
      if (ctx.state === "running") return get();
      if (++tries < 8) return void (sp.to = setTimeout(wait, 150));
      tx.classList.add("all"); sp.t0 = performance.now(); NXCM.raf = requestAnimationFrame(loop);
    };
    return void (sp.to = setTimeout(wait, 120));
  }
  get();
}

/* ---------- apresentação: uma vez a cada abertura do site (pedido do dono, 13/12/2026) ---------- */
function nxcmIntro() {
  if (!NXC.on || !NXCB.el || NXCM.shown) return;
  NXCM.shown = 1;   // só na memória da página: abrir ou recarregar o site mostra de novo; o "? TUTORIAL" reabre quando quiser
  nxcmMount();
  const st = NXCB.st, first = !st.cm, d = nxcmD();
  NXCM.li = first ? -1 : nxcmBag(d.back.length);
  st.cm = (st.cm | 0) + 1; nxcbS();
  const el = NXCM.el; NXCM.mode = "intro"; el.hidden = false; el.className = "intro";
  el.querySelector(".cm-fig").querySelectorAll("picture").forEach(p => p.remove()); NXCM.pose = -1;
  nxcmFig(0);
  requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add("in")));
  nxcmIntroDraw(0);
  setTimeout(() => { const b = el.querySelector(".cm-go"); b && NXCM.mode === "intro" && b.focus({preventScroll: true}) }, 80);
}
function nxcmIntroDraw(again) {
  const el = NXCM.el, d = nxcmD(), u = d.ui, b = el.querySelector(".cm-bub");
  b.querySelector(".who").textContent = u.who; b.querySelector(".role").textContent = u.role;
  b.querySelector(".cm-beta").textContent = u.beta; b.querySelector(".cm-stamp").textContent = u.stamp;
  b.querySelector(".cm-skip").textContent = u.skip + " ›"; b.querySelector(".cm-go").innerHTML = "<i>▶</i>" + nxcbE(u.tour);
  el.querySelector(".cm-in").setAttribute("aria-label", u.dlg); nxcmVoBtn();
  const item = NXCM.li < 0 ? d.first : d.back[NXCM.li];
  // poses durante a fala: aceno → cuidado (o aviso do teste) → explicando → apresentando os botões
  const P = [[0, 0], [.2, 16], [.46, 10], [.76, 1]];
  setTimeout(() => NXCM.mode === "intro" && nxcmSay(b.querySelector(".cm-tx"), item, f => {
    let p = 0; P.forEach(([t, q]) => { if (f >= t) p = q }); nxcmFig(p);
  }), again ? 0 : 380);
}
// troca de pose da figura grande: a nova imagem entra por cima da antiga quando já carregou (sem piscar)
function nxcmFig(p) {
  if (NXCM.pose === p) return; NXCM.pose = p;
  const f = NXCM.el.querySelector(".cm-fig"), w = document.createElement("div");
  w.innerHTML = nxcmPic(p); const pic = w.firstChild, img = pic.querySelector("img");
  f.appendChild(pic);
  const on = () => {
    if (!pic.isConnected) return; pic.classList.add("on");
    setTimeout(() => { if (pic.isConnected && f.lastElementChild === pic) f.querySelectorAll("picture").forEach(x => x !== pic && x.remove()) }, 340);
  };
  img.complete ? requestAnimationFrame(on) : (img.onload = on, img.onerror = on);
}
function nxcmSkip() {
  try { i("tick") } catch (e) {}
  nxcmEnd(0);
}
// fecha tudo (cut = na hora, sem animação: ao sair da NEXORA CABALS)
function nxcmEnd(cut) {
  if (!NXCM.el || !NXCM.mode) return;
  nxcmStop(); nxcmRestore();
  const el = NXCM.el; NXCM.mode = ""; el.classList.remove("in");
  const spot = el.querySelector(".cm-spot"); spot.classList.remove("on"); delete spot.dataset.p; delete el.querySelector(".cm-co").dataset.p;
  clearTimeout(NXCM.ht); NXCM.ht = setTimeout(() => { if (!NXCM.mode) { el.hidden = true; el.className = "" } }, cut || nxcmRM() ? 0 : 380);
  const f = NXCB.el && NXCB.el.querySelector(".cb-help"); !cut && f && f.focus({preventScroll: true});
}

/* ---------- tutorial completo ---------- */
function nxcmTour(k) {
  if (!NXC.on || !NXCB.el) return;
  nxcmMount(); nxcmStop();
  const el = NXCM.el, from = NXCM.mode === "intro";
  if (!NXCM.prev) { const tl = NXCB.el.querySelector(".cb-tl"); NXCM.prev = {tab: NXCB.tab, sel: NXCB.sel, x: tl ? tl.scrollLeft : 0, y: tl ? tl.scrollTop : 0} }
  clearTimeout(NXCM.ht); el.hidden = false; NXCM.mode = "tour";
  el.className = from ? "intro in tour" : "tour";
  try { i("swoosh") } catch (e) {}
  // a Mandy grande desce e o balão do tutorial aparece no lugar
  requestAnimationFrame(() => requestAnimationFrame(() => { el.classList.remove("intro"); el.classList.add("in") }));
  el.querySelector(".cm-dots").innerHTML = NXCMD.S.map((s, j) => `<button type="button" data-k="${j}"></button>`).join("");
  NXCM.k = Math.max(0, Math.min(NXCMD.S.length - 1, k | 0)); nxcmStep(0);
}
function nxcmGo(k) {
  if (k < 0 || NXCM.mode !== "tour") return;
  if (k >= NXCMD.S.length) return void nxcmQuit(1);
  if (k === NXCM.k) return;
  try { i("tick") } catch (e) {}
  NXCM.k = k; nxcmStep(0);
}
function nxcmQuit(done) {
  try { i(done ? "swoosh" : "tick") } catch (e) {}
  nxcmEnd(0);
}
// volta a aba e a carteira que estavam abertas antes do tutorial
function nxcmRestore() {
  const p = NXCM.prev; NXCM.prev = null; if (!p || !NXCB.el) return;
  if (p.sel < 0 && NXCB.sel >= 0) {
    NXCB.sel = -1; NXCB.el.querySelectorAll(".cb-tl .row.sel").forEach(r => r.classList.remove("sel"));
    const tl = NXCB.el.querySelector(".cb-tl"); tl && tl.scrollTo({left: p.x, top: p.y, behavior: nxcmRM() ? "auto" : "smooth"});
  }
  if (NXCB.tab !== p.tab) { NXCB.tab = p.tab; try { nxcbEv() } catch (e) {} }
}
function nxcmStep(again) {
  const el = NXCM.el, d = nxcmD(), u = d.ui, s = NXCMD.S[NXCM.k], L = d.steps[NXCM.k], N = NXCMD.S.length;
  // aba das evidências do passo (Pistas / Carteira / Veredito); a de carteira precisa de uma carteira escolhida
  if (s.tab && NXCB.d && NXCB.d.C[NXCB.cur]) {
    if (s.tab === "wallet" && NXCB.sel < 0) { try { nxcbSel(0) } catch (e) {} }
    else if (NXCB.tab !== s.tab) { NXCB.tab = s.tab; try { nxcbEv() } catch (e) {} }
  }
  const co = el.querySelector(".cm-co");
  co.setAttribute("aria-label", u.dlg);
  co.querySelector(".cm-n").textContent = `${u.step} ${NXCM.k + 1} / ${N}`;
  co.querySelector(".cm-h").textContent = L[0];
  co.querySelector(".cm-quit").textContent = u.quit;
  const pv = co.querySelector(".cm-prev"); pv.textContent = u.back; pv.disabled = NXCM.k === 0;
  const nx = co.querySelector(".cm-next"); nx.textContent = NXCM.k === N - 1 ? u.done : u.next; nx.classList.toggle("end", NXCM.k === N - 1);
  co.querySelectorAll(".cm-dots button").forEach((b, j) => { b.classList.toggle("on", j === NXCM.k); b.classList.toggle("seen", j < NXCM.k); b.setAttribute("aria-label", `${u.step} ${j + 1}: ${d.steps[j][0]}`) });
  const av = co.querySelector(".cm-avi");
  if (+av.dataset.p !== s.pose) { av.dataset.p = s.pose; av.innerHTML = nxcmPic(s.pose) }
  nxcmVoBtn();
  co.classList.remove("pop"); void co.offsetWidth; co.classList.add("pop");
  nxcmSay(co.querySelector(".cm-tx"), [L[1], L[2]]);
  nxcmPlace(1);
  !again && setTimeout(() => NXCM.mode === "tour" && nx.focus({preventScroll: true}), 60);
}

/* ---------- destaque e posição do balão ---------- */
function nxcmTarget() {
  const s = NXCMD.S[NXCM.k]; if (!s || !NXCB.el) return [];
  return s.sel.split(",").map(q => NXCB.el.querySelector(q.trim())).filter(e => e && e.getClientRects().length);
}
function nxcmBox(els) {
  let l = 1e9, t = 1e9, r = -1e9, b = -1e9;
  els.forEach(e => { const q = e.getBoundingClientRect(); l = Math.min(l, q.left); t = Math.min(t, q.top); r = Math.max(r, q.right); b = Math.max(b, q.bottom) });
  return {l, t, r, b};
}
// primeiro ancestral que rola na vertical (no celular, a própria NEXORA CABALS)
function nxcmScroller(e) {
  for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) {
    const o = getComputedStyle(p).overflowY;
    if ((o === "auto" || o === "scroll") && p.scrollHeight > p.clientHeight + 2) return p;
  }
  return null;
}
function nxcmPlace(scroll) {
  if (NXCM.mode !== "tour") return;
  const el = NXCM.el, co = el.querySelector(".cm-co"), spot = el.querySelector(".cm-spot"), els = nxcmTarget();
  const W = innerWidth, H = innerHeight, M = 12, G = 16, sheet = nxcmSheet(), pad = 8;
  co.classList.toggle("sheet", sheet);
  const cw = co.offsetWidth, ch = co.offsetHeight;
  const top0 = sheet ? 10 : M, bot0 = sheet ? H - ch - M - 10 : H - M;
  if (!els.length) { spot.classList.remove("on"); co.style.left = Math.max(M, (W - cw) / 2) + "px"; co.style.top = Math.max(M, (H - ch) / 2) + "px"; co.className = co.className.replace(/\bs-[lrtb]\b/g, ""); return }
  let R = nxcmBox(els);
  // traz a parte para a área visível (acima do balão, no celular)
  if (scroll) {
    const sc = nxcmScroller(els[0]);
    if (sc) {
      const h = R.b - R.t, room = bot0 - top0, want = h <= room ? top0 + (room - h) / 2 : top0 + 4;
      const to = Math.max(0, Math.min(sc.scrollHeight - sc.clientHeight, sc.scrollTop + (R.t - want)));
      if (Math.abs(to - sc.scrollTop) > 2) {
        sc.scrollTo({top: to, behavior: nxcmRM() ? "auto" : "smooth"});
        clearTimeout(NXCM.pt); NXCM.pt = setTimeout(() => nxcmPlace(0), 480);
      }
    }
  }
  R = nxcmBox(els);
  const S = {l: Math.max(4, R.l - pad), t: Math.max(top0 - 4, R.t - pad), r: Math.min(W - 4, R.r + pad), b: Math.min(sheet ? bot0 + 4 : H - 4, R.b + pad)};
  if (S.b - S.t < 24) S.b = S.t + 24;
  const jump = !spot.dataset.p; if (jump) spot.style.transition = "none";
  spot.style.left = S.l + "px"; spot.style.top = S.t + "px"; spot.style.width = (S.r - S.l) + "px"; spot.style.height = (S.b - S.t) + "px";
  if (jump) { spot.dataset.p = 1; void spot.offsetWidth; spot.style.transition = "" }
  spot.classList.add("on");
  co.className = co.className.replace(/\bs-[lrtb]\b/g, "").trim();
  if (sheet) { co.style.left = ""; co.style.top = ""; return }
  // ao lado (direita, esquerda), embaixo ou em cima do destaque; se nada couber, o canto que menos cobre
  const cy = Math.max(M, Math.min(H - ch - M, (S.t + S.b) / 2 - ch / 2)), cx = Math.max(M, Math.min(W - cw - M, (S.l + S.r) / 2 - cw / 2));
  const C = [["r", S.r + G, cy], ["l", S.l - G - cw, cy], ["b", cx, S.b + G], ["t", cx, S.t - G - ch]];
  let pick = C.find(([, x, y]) => x >= M && x + cw <= W - M && y >= M && y + ch <= H - M);
  if (!pick) {
    const ov = (x, y) => Math.max(0, Math.min(x + cw, S.r) - Math.max(x, S.l)) * Math.max(0, Math.min(y + ch, S.b) - Math.max(y, S.t));
    pick = [["", M, M], ["", W - cw - M, M], ["", M, H - ch - M], ["", W - cw - M, H - ch - M]].sort((a, b) => ov(a[1], a[2]) - ov(b[1], b[2]))[0];
  }
  const [side, x, y] = pick, cj = !co.dataset.p;   // 1ª posição do balão: sem deslizar desde o canto
  if (cj) co.style.transition = "none";
  co.style.left = Math.round(x) + "px"; co.style.top = Math.round(y) + "px";
  if (cj) { co.dataset.p = 1; void co.offsetWidth; co.style.transition = "" }
  if (side) {
    co.classList.add("s-" + side);
    // a setinha aponta para o meio do destaque
    const a = side === "r" || side === "l" ? Math.max(22, Math.min(ch - 22, (S.t + S.b) / 2 - y)) : Math.max(22, Math.min(cw - 22, (S.l + S.r) / 2 - x));
    co.style.setProperty("--a", Math.round(a) + "px");
  }
}

/* ---------- cliques ---------- */
function nxcmClick(e) {
  const b = e.target.closest("button"); if (!b) return;
  const c = b.dataset.c;
  if (b.dataset.k != null) return void nxcmGo(+b.dataset.k);
  if (c === "skip") return nxcmSkip();
  if (c === "tour") return nxcmTour(0);
  if (c === "next") return nxcmGo(NXCM.k + 1);
  if (c === "prev") return nxcmGo(NXCM.k - 1);
  if (c === "quit") return nxcmQuit(0);
  if (c === "vo") {
    NXCM.mute = NXCM.mute ? 0 : 1; try { localStorage.setItem("nx_cmv", NXCM.mute) } catch (e) {}
    try { i("tick") } catch (x) {}
    nxcmVoBtn();
    if (NXCM.mute) return void nxcmStop();
    NXCM.mode === "intro" ? nxcmIntroDraw(1) : nxcmStep(1);
  }
}
// para testes: estado da Mandy na NEXORA CABALS
function nxcmDbg() { return {shown: NXCM.shown, mode: NXCM.mode, k: NXCM.k, li: NXCM.li, pose: NXCM.pose, mute: NXCM.mute, talk: !!(NXCM.el && NXCM.el.classList.contains("talk")), say: NXCM.sp ? 1 : 0, n: NXCMD.S.length, ctx: typeof we !== "undefined" && we.ctx ? we.ctx.state : "", g: typeof xe !== "undefined" && xe.g ? +xe.g.gain.value.toFixed(2) : -1} }
