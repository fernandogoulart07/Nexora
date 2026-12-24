/* Cartão MANDY NO FOMO (menu 04, #fomo): fonte legível. Fase D8b (13/12/2026).
   O scripts/fomo.py injeta este código (sem este cabeçalho) com NXFO = {u, h, sym, wm, qr, B, L} antes do "function P(" do site.
   Cada vez que o cartão abre, a Mandy fala na bolinha (retrato redondo) uma fala diferente (scripts/fomo_lines.py),
   com voz gravada, as palavras acendendo no tempo da voz e a pose mudando; embaixo, o botão grande do FOMO com a logo.
   Usa do site: we/xe (áudio e música), n() (cria o AudioContext), i() (efeitos), Oe.voice (VOZ da Mandy), Ht.spk, NXI.lang.
   Tudo com prefixo nxFo/NXFOS. nxFoDbg() mostra o estado para testes. */
const NXFOS = {sp: null, raf: 0, vg: null, pose: -1, el: null, k: -1, buf: new Map(),
  mute: (() => { try { return localStorage.getItem("nx_fov") === "1" } catch (e) { return false } })()};
let NXfoB = null;
function nxFoLg() { try { return typeof NXI !== "undefined" && NXI.lang === "pt" ? "pt" : "en" } catch (e) { return "en" } }
function nxFoE(s) { return String(s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]) }
function nxFoD() { return NXFO.L[nxFoLg()] || NXFO.L.en }
function nxFoPic(p) {
  const B = NXFO.B;
  return `<picture><source type="image/avif" srcset="${B.avif[p] || ""}"><img alt="" src="${B.webp[p] || ""}" decoding="async" draggable="false"></picture>`;
}
// sorteio "de saquinho" (como na NEXORA FM): passa por todas as falas antes de repetir; a rodada nova não começa pela última
function nxFoBag(n) {
  let b = null; try { b = JSON.parse(localStorage.getItem("nx_fob") || "null") } catch (e) {}
  if (!b || !Array.isArray(b.o) || b.o.length !== n || b.p >= n) {
    const last = b && Array.isArray(b.o) && b.o.length === n ? b.o[n - 1] : -1, o = [...Array(n).keys()];
    for (let j = n - 1; j > 0; j--) { const r = Math.random() * (j + 1) | 0; [o[j], o[r]] = [o[r], o[j]] }
    if (n > 1 && o[0] === last) [o[0], o[1]] = [o[1], o[0]];
    b = {o, p: 0};
  }
  const k = b.o[b.p++];
  try { localStorage.setItem("nx_fob", JSON.stringify(b)) } catch (e) {}
  return k;
}
// troca de pose com fusão rápida (a nova entra por cima e a velha sai quando a nova carregou)
function nxFoFig(p) {
  const el = NXFOS.el; if (!el || NXFOS.pose === p) return; NXFOS.pose = p;
  const f = el.querySelector(".fo-avi"), w = document.createElement("div");
  w.innerHTML = nxFoPic(p); const pic = w.firstChild, img = pic.querySelector("img");
  f.appendChild(pic);
  const on = () => {
    if (!pic.isConnected) return; pic.classList.add("on");
    setTimeout(() => { if (pic.isConnected && f.lastElementChild === pic) f.querySelectorAll("picture").forEach(x => x !== pic && x.remove()) }, 320);
  };
  img.complete && img.naturalWidth ? requestAnimationFrame(on) : (img.onload = on, img.onerror = on);
}
function nxFoDuck(on) {
  try { Ht.spk = !!on } catch (e) {}
  try { xe.run && xe.g && xe.g.gain.setTargetAtTime(on ? .2 : .55, we.ctx.currentTime, .25) } catch (e) {}
}
function nxFoVoice() { return !NXFOS.mute && !(typeof Oe !== "undefined" && Oe.voice === false) }
function nxFoStop() {
  const sp = NXFOS.sp; NXFOS.sp = null; cancelAnimationFrame(NXFOS.raf);
  if (sp) { clearTimeout(sp.to); try { sp.src && (sp.src.onended = null, sp.src.stop()) } catch (e) {} sp.fin(1) }
  NXFOS.el && NXFOS.el.classList.remove("talk");
}
// fala [texto, voz] na caixa tx; cue(f) recebe o andamento da fala (0 a 1) e troca a pose no meio da fala
function nxFoSay(tx, item, cue) {
  nxFoStop();
  const [text, url] = item, W = text.split(/\s+/);
  tx.innerHTML = W.map(w => "<span>" + nxFoE(w) + "</span>").join(" ");
  const S = [...tx.children], at = []; let c = 0; W.forEach(w => { at.push(c); c += w.length + 1 });
  const sp = NXFOS.sp = {dur: Math.max(2.2, text.length / 15), t0: performance.now(), done: 0};
  const talk = url && nxFoVoice() && typeof we !== "undefined";
  tx.classList.toggle("all", !talk);
  const big = () => NXFOS.el && NXFOS.el.querySelector(".fo-big");
  const show = f => { const lim = f * c + 1; S.forEach((s, j) => s.classList.toggle("v", at[j] <= lim)); cue && cue(f) };
  sp.fin = cut => {
    if (sp.done) return; sp.done = 1; if (NXFOS.sp === sp) NXFOS.sp = null; cancelAnimationFrame(NXFOS.raf);
    if (talk) nxFoDuck(0); NXFOS.el && NXFOS.el.classList.remove("talk"); S.forEach(s => s.classList.add("v")); !cut && cue && cue(1);
    !cut && big() && big().classList.add("pulse");   // no fim da fala, o botão do FOMO brilha
  };
  const loop = () => { if (NXFOS.sp !== sp) return; const f = Math.min(1, (performance.now() - sp.t0) / 1000 / sp.dur); show(f); f < 1 ? NXFOS.raf = requestAnimationFrame(loop) : sp.fin(0) };
  big() && big().classList.remove("pulse");
  show(0);
  if (!talk) { NXFOS.raf = requestAnimationFrame(loop); return }
  try { if (!we.ctx) n() } catch (e) {}
  const ctx = we.ctx;
  if (!ctx) { NXFOS.raf = requestAnimationFrame(loop); return }
  const play = buf => {
    if (NXFOS.sp !== sp) return;
    if (!NXFOS.vg) {
      // voz → limitador → saída (como na NEXORA FM): somada à música, a voz nunca estoura
      NXFOS.vg = ctx.createGain(); const L = ctx.createDynamicsCompressor(), pre = ctx.createGain(); pre.gain.value = .565;
      L.threshold.value = -9; L.knee.value = 3; L.ratio.value = 12; L.attack.value = .003; L.release.value = .15;
      NXFOS.vg.connect(pre); pre.connect(L); L.connect(ctx.destination);
    }
    const s = ctx.createBufferSource(); s.buffer = buf; s.connect(NXFOS.vg); sp.src = s;
    sp.t0 = performance.now(); sp.dur = buf.duration; s.onended = () => sp.fin(0);
    nxFoDuck(1); NXFOS.el.classList.add("talk");
    try { i("blip") } catch (e) {}
    s.start(); cancelAnimationFrame(NXFOS.raf); NXFOS.raf = requestAnimationFrame(loop);
  };
  const fail = () => { if (NXFOS.sp === sp) { tx.classList.add("all"); sp.t0 = performance.now(); NXFOS.raf = requestAnimationFrame(loop) } };
  const get = () => {
    const b = NXFOS.buf.get(url); if (b) return void play(b);
    fetch(url).then(r => { if (!r.ok) throw 0; return r.arrayBuffer() })
      .then(ab => new Promise((res, rej) => ctx.decodeAudioData(ab, res, rej)))
      .then(buf => { NXFOS.buf.size > 12 && NXFOS.buf.delete(NXFOS.buf.keys().next().value); NXFOS.buf.set(url, buf); play(buf) })
      .catch(fail);
  };
  // o iPhone pausa o áudio do site: religa antes de falar, em vez de ficar muda
  if (ctx.state !== "running") {
    let tries = 0; try { ctx.resume() } catch (e) {}
    const wait = () => {
      if (NXFOS.sp !== sp) return;
      if (ctx.state === "running") return get();
      if (++tries < 8) return void (sp.to = setTimeout(wait, 150));
      fail();
    };
    return void (sp.to = setTimeout(wait, 120));
  }
  get();
}
function nxFoVo() {
  const el = NXFOS.el, d = nxFoD(); if (!el) return;
  el.querySelectorAll(".fo-vo").forEach(b => { b.classList.toggle("off", NXFOS.mute); b.setAttribute("aria-label", NXFOS.mute ? d.ui.voff : d.ui.von); b.setAttribute("aria-pressed", String(NXFOS.mute)) });
}
// fala da vez: a pose segue o andamento da fala ([[andamento, pose], ...] de scripts/fomo_lines.py)
function nxFoTalk() {
  const el = NXFOS.el, d = nxFoD(), ln = d.lines[NXFOS.k]; if (!el || !ln) return;
  const P = ln[2] || [[0, 0]]; nxFoFig(P[0][1]);
  nxFoSay(el.querySelector(".fo-tx"), ln, f => { let p = P[0][1]; P.forEach(([t, q]) => { if (f >= t) p = q }); nxFoFig(p) });
}
function nxFoX() {
  const p = document.getElementById("nxfo"); if (!p || !p.classList.contains("on")) return !1;
  nxFoStop(); clearTimeout(NXFOS.st);
  p.classList.remove("on"); p.setAttribute("aria-hidden", "true");
  location.hash === "#fomo" && history.replaceState(null, "", location.pathname + location.search);
  self.nxAdScan && nxAdScan();
  NXfoB && NXfoB.focus && NXfoB.focus({preventScroll: !0});
  return !0;
}
function nxFomo() {
  const d = nxFoD(), U = d.ui, L = !!NXFO.u;
  let p = document.getElementById("nxfo");
  if (p && p.classList.contains("on")) return;
  NXfoB = document.activeElement;
  if (!p) {
    p = document.createElement("div"); p.id = "nxfo"; p.setAttribute("role", "dialog"); p.setAttribute("aria-modal", "true");
    p.setAttribute("data-noi18n", ""); document.body.appendChild(p);
    p.addEventListener("click", e => {
      if (e.target === p || e.target.closest(".x")) return void nxFoX();
      if (e.target.closest(".fo-vo")) {
        NXFOS.mute = !NXFOS.mute; try { localStorage.setItem("nx_fov", NXFOS.mute ? "1" : "0") } catch (x) {}
        nxFoVo(); try { i("tick") } catch (x) {}
        NXFOS.mute ? nxFoStop() : nxFoTalk();   // ligou a voz: ela fala de novo
        return;
      }
      if (e.target.closest(".fo-big")) { try { i("tick") } catch (x) {} }
    });
    addEventListener("keydown", e => {
      if (e.key !== "Escape") return;
      const tr = document.getElementById("nxtr");
      tr && tr.classList.contains("on") || nxFoX() && (e.preventDefault(), e.stopImmediatePropagation());
    }, !0);
  }
  NXFOS.el = p; NXFOS.pose = -1;
  p.setAttribute("aria-label", U.dlg);
  const href = L ? NXFO.u : "https://fomo.family";
  const vo = `<button class="fo-vo" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path class="w" d="M16 8.5a5 5 0 0 1 0 7M18.6 6a8.5 8.5 0 0 1 0 12"/><path class="xx" d="M16.5 9.5l5 5M21.5 9.5l-5 5"/></svg></button>`;
  p.innerHTML = `<div class="card fo2"><button class="x" type="button" aria-label="${nxFoE(U.close)}">✕</button>
<div class="fo-say"><div class="fo-av"><div class="fo-avi"></div><i class="ring"></i><i class="ring r2"></i></div>
<div class="fo-bub"><div class="fo-hd"><b class="who">${U.who}</b><span class="role">${nxFoE(U.role)}</span><span class="fo-eq" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>${vo}</div><p class="fo-tx" aria-live="polite"></p></div></div>
<a class="fo-big" href="${nxFoE(href)}" target="_blank" rel="noopener noreferrer" aria-label="${nxFoE(U.btn)}"><span class="sym"><img src="${NXFO.sym}" alt="" width="64" height="64" draggable="false"></span><span class="wm">${NXFO.wm}<small>${nxFoE(L && NXFO.h ? NXFO.h : U.sub)}</small></span><span class="go">${nxFoE(L ? U.goP : U.go)}<b aria-hidden="true">↗</b></span><i class="sh" aria-hidden="true"></i></a>
<div class="fo-ft"><p>${nxFoE(U.ft)} (<a href="${nxFoE(href)}" target="_blank" rel="noopener noreferrer">${nxFoE(L && NXFO.h ? NXFO.h : U.sub)}</a>).</p>${L && NXFO.qr ? `<figure class="qr">${NXFO.qr}<figcaption>${nxFoE(U.qr)}</figcaption></figure>` : ""}</div></div>`;
  nxFoVo();
  NXFOS.k = nxFoBag(d.lines.length);
  const ln = d.lines[NXFOS.k];
  nxFoFig((ln[2] || [[0, 0]])[0][1]);
  // antes da voz, o texto aparece apagado (as palavras acendem no tempo da fala)
  p.querySelector(".fo-tx").innerHTML = ln[0].split(/\s+/).map(w => "<span>" + nxFoE(w) + "</span>").join(" ");
  p.removeAttribute("aria-hidden"); p.classList.add("on");
  self.nxAdScan && nxAdScan();                         // o endereço: /fomo (scripts/addresses.js)
  const f = p.querySelector(".fo-big"); f && f.focus({preventScroll: !0});
  clearTimeout(NXFOS.st); NXFOS.st = setTimeout(() => { p.classList.contains("on") && nxFoTalk() }, 380);
}
function nxFoDbg() {
  const s = NXFOS.sp;
  let g = null; try { g = xe.g ? +xe.g.gain.value.toFixed(3) : null } catch (e) {}
  return {on: !!(NXFOS.el && NXFOS.el.classList.contains("on")), k: NXFOS.k, pose: NXFOS.pose, mute: NXFOS.mute, talk: !!(NXFOS.el && NXFOS.el.classList.contains("talk")),
    say: s ? +((performance.now() - s.t0) / 1000 / s.dur).toFixed(2) : null, n: nxFoD().lines.length, ctx: (() => { try { return we.ctx ? we.ctx.state : null } catch (e) { return null } })(), g};
}
(function nxFoH() { const h = () => { location.hash === "#fomo" && setTimeout(nxFomo, document.readyState === "complete" ? 0 : 900) }; h(); addEventListener("hashchange", h) })();
