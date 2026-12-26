/* NEXORA FM — visualizações de música atrás da Mandy + tocar/pausar e volume (26/12/2026).
   Pedido do dono: "a rádio tem que permanecer moderna, com design moderno. Só com os efeitos de som, que é do Windows antigo,
   esses efeitos atrás da Mandy. O resto permanece normal. Só tem que ser aprimorado."
   Aqui ficam só: (1) o canvas das visualizações atrás da Mandy (os efeitos que pulsam com a música, no espírito dos players
   de 2002; desenho próprio, nenhum logo ou nome de terceiros), com um seletor pequeno; (2) tocar / pausar no disco do TOCANDO
   AGORA; (3) volume. O layout é o de sempre (radio_fm.py); o acabamento novo está em radio_fm_vis.css.
   Tudo com prefixo nxfv / NXFV. Chave fm_visuais (scripts/features.py). */
const NXFV = {on: 1, viz: "auto", auto: "aur", cur: "", vol: 1, mute: 0, S: {}, t4: 0, fl: .66};
const NXFVT = {
  en: {vis: "VISUALS", auto: "AUTO", prev: "Previous visualization", next: "Next visualization", play: "Play", pause: "Pause", vol: "Volume", mute: "Mute",
    V: {auto: "AUTO", sky: "SKYLINE", wire: "LIVE WIRE", aur: "AURORA", burst: "STARBURST", tun: "TUNNEL", tide: "TIDE", warp: "WARP", off: "OFF"}},
  pt: {vis: "VISUAIS", auto: "AUTO", prev: "Visualização anterior", next: "Próxima visualização", play: "Tocar", pause: "Pausar", vol: "Volume", mute: "Sem som",
    V: {auto: "AUTO", sky: "SKYLINE", wire: "ONDA VIVA", aur: "AURORA", burst: "EXPLOSÃO", tun: "TÚNEL", tide: "MARÉ", warp: "DOBRA", off: "DESLIGADO"}}
};
const NXFVL = ["auto", "sky", "wire", "aur", "burst", "tun", "tide", "warp", "off"];
// AUTO: a visualização que combina com cada estação
const NXFVA = {fm: "aur", lofi: "tide", synth: "sky", ambient: "aur", boombap: "wire", chillhop: "tide", jazz: "wire", house: "burst", techno: "tun",
  dnb: "warp", trap: "burst", citypop: "sky", downtempo: "aur", chip: "sky", space: "warp", metal: "burst", aku: "tide", orch: "aur", ny: "wire"};
function nxfvT(k) { return NXFVT[nxfmL()][k] || NXFVT.en[k] || k }

function nxfvMount(el) {
  const V = NXFV, mz = el.querySelector(".mz");
  el.classList.add("v2");
  // as visualizações: um canvas atrás da Mandy (metade da resolução; a máscara do CSS some com as bordas)
  const cv = V.cv = document.createElement("canvas"); cv.className = "vc"; cv.setAttribute("aria-hidden", "true"); mz.insertBefore(cv, mz.firstChild);
  V.x = cv.getContext("2d");
  // seletor discreto no canto do palco
  const s = document.createElement("div"); s.className = "vsel";
  s.innerHTML = '<button type="button" data-a="vprev">‹</button><button type="button" class="vn" data-a="vnext"><small></small><b></b></button><button type="button" data-a="vnext">›</button>';
  mz.appendChild(s);
  // o disco vira o botão de tocar / pausar
  const d = el.querySelector(".disc"), b = document.createElement("button");
  b.type = "button"; b.className = "disc pp"; b.dataset.a = "play"; b.innerHTML = "<i></i><u></u>"; d.replaceWith(b);
  // volume, ao lado do compasso
  const v = document.createElement("div"); v.className = "vol";
  v.innerHTML = '<button type="button" data-a="mute" aria-pressed="false"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 6h2.6L8 3.2v9.6L4.6 10H2z" fill="currentColor"/><path class="w" d="M10.4 5.6a3.4 3.4 0 010 4.8M12.3 3.8a6 6 0 010 8.4" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/><path class="x" d="M10.6 6l3.6 4M14.2 6l-3.6 4" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg></button><input type="range" class="vr" min="0" max="100" value="100">';
  el.querySelector(".np").appendChild(v);
  const st = nxfmLS("nx_fmz"); if (st && NXFVL.includes(st)) V.viz = st;
  const vl = parseFloat(nxfmLS("nx_fmvol")); if (vl >= 0 && vl <= 1) V.vol = vl;
  const r = v.querySelector(".vr");
  r.addEventListener("input", () => { V.vol = r.value / 100; V.mute = 0; nxfmLS("nx_fmvol", V.vol.toFixed(2)); nxfvVol() });
  r.addEventListener("keydown", e => e.stopPropagation());
}
function nxfvLabels() {
  const el = NXFMD.el; if (!el) return;
  const s = el.querySelector(".vsel"); if (!s) return;
  s.querySelector("small").textContent = nxfvT("vis");
  s.querySelector('[data-a="vprev"]').setAttribute("aria-label", nxfvT("prev"));
  s.querySelectorAll('[data-a="vnext"]')[1].setAttribute("aria-label", nxfvT("next"));
  s.querySelector(".vn").title = nxfvT("next") + " (V)";
  const r = el.querySelector(".vr"); r.setAttribute("aria-label", nxfvT("vol"));
  el.querySelector('[data-a="mute"]').setAttribute("aria-label", nxfvT("mute"));
  NXFV.p = undefined; nxfvPlay(1); nxfvName();
}
function nxfvName() {
  const el = NXFMD.el, V = NXFV; if (!el) return;
  const T = NXFVT[nxfmL()].V, b = el.querySelector(".vsel b"); if (!b) return;
  b.innerHTML = V.viz === "auto" ? T[V.auto] + " <em>" + nxfvT("auto") + "</em>" : T[V.viz];
  el.classList.toggle("vz-off", (V.viz === "auto" ? V.auto : V.viz) === "off");
}
function nxfvRender() {}
function nxfvTheme(k) {
  const V = NXFV, key = nxfmKey(k), th = NXFMD.d.TH[key]; if (!th) return;
  const rgb = h => { const c = nxfmHex(h); return Math.round(c[0] * 255) + "," + Math.round(c[1] * 255) + "," + Math.round(c[2] * 255) };
  V.ca = rgb(th.a); V.cb = rgb(th.b); V.cg = rgb(th.g); V.px = th.m === "pixel"; V.auto = NXFVA[key] || "aur"; V.grOk = "";
  nxfvName();
}
function nxfvSet(v) { NXFV.viz = v; nxfmLS("nx_fmz", v); nxfvName() }
function nxfvAct(a, b) {
  const V = NXFV;
  if (a === "play") nxfvToggle();
  else if (a === "mute") { V.mute = V.mute ? 0 : 1; nxfvVol() }
  else if (a === "vprev" || a === "vnext") { const n = NXFVL.length; nxfvSet(NXFVL[(NXFVL.indexOf(V.viz) + (a === "vnext" ? 1 : n - 1)) % n]) }
}
function nxfvEsc() { return !1 }
// espaço toca/pausa, V troca a visualização, M tira o som (com o foco fora dos botões)
function nxfvKey(e) {
  if (e.ctrlKey || e.metaKey || e.altKey) return !1;
  const a = document.activeElement, onBtn = a && (a.tagName === "BUTTON" || a.tagName === "INPUT" || a.getAttribute("role") === "slider");
  if (e.key === " " && !onBtn) { nxfvToggle(); return !0 }
  if (e.key === "v" || e.key === "V") { nxfvAct("vnext"); return !0 }
  if (e.key === "m" || e.key === "M") { nxfvAct("mute"); return !0 }
  return !1;
}

/* ---------- tocar / pausar e volume ---------- */
function nxfvPlaying() { return !!(xe.run && xe.on && we.on) }
function nxfvToggle() {
  const F = NXFM;
  try { n() } catch (e) {}
  if (nxfvPlaying()) { F.paused = 1; const m = X("#mus"); m && m.click() }
  else { F.paused = 0; F.mute = 1; try { nxRSet(NXR.i) } finally { F.mute = 0 } }
  nxfvPlay(1);
}
// estado do disco e da Mandy (ela para de dançar quando a música para)
function nxfvPlay(force) {
  const el = NXFMD.el, V = NXFV; if (!el) return;
  const p = nxfvPlaying();
  if (!force && p === V.p) return;
  const ch = V.p !== undefined && V.p !== p; V.p = p;
  el.classList.toggle("paused", !p);
  const b = el.querySelector(".pp"); if (b) { b.setAttribute("aria-pressed", p); b.setAttribute("aria-label", nxfvT(p ? "pause" : "play")); b.title = nxfvT(p ? "pause" : "play") }
  if (ch && NXFM.on) { try { nxfmMandy(NXR.i, "cut") } catch (e) {} }
}
function nxfvVol() {
  const V = NXFV, F = NXFM, el = NXFMD.el, c = we.ctx, v = V.mute ? 0 : V.vol;
  if (el) { const r = el.querySelector(".vr"); if (r) { r.style.setProperty("--v", Math.round(V.vol * 100) + "%"); r.value = Math.round(V.vol * 100); el.querySelector('[data-a="mute"]').setAttribute("aria-pressed", !!(V.mute || V.vol <= 0)) } }
  if (!c) return;
  const set = g => { try { g.gain.setTargetAtTime(v, c.currentTime, .03) } catch (e) {} };
  if (NXTU.mx) { V.mxSeen = NXTU.mx; set(NXTU.mx) }
  else if (xe.g && F.on && !NXTU.ui.kn) {                        // sem o sintonizador: um ganho próprio entre a música e a saída do site
    if (!V.gn) { V.gn = c.createGain(); V.gn.gain.value = v; try { xe.g.disconnect(we.m) } catch (e) {} xe.g.connect(V.gn); V.gn.connect(we.m) }
    set(V.gn);
  }
  if (F.vg) { V.vgSeen = F.vg; set(F.vg) }
}
function nxfvOpen() { NXFV.p = undefined; NXFV.mxSeen = NXFV.vgSeen = null; NXFM.paused = 0; nxfvVol(); nxfvPlay(1) }
function nxfvClose() {
  const V = NXFV, c = we.ctx;
  if (V.gn) { try { xe.g.disconnect(V.gn); V.gn.disconnect(); xe.g.connect(we.m) } catch (e) {} V.gn = null }
  if (NXFM.vg && c) { try { NXFM.vg.gain.setTargetAtTime(1, c.currentTime, .03) } catch (e) {} }
}

/* ---------- a cada quadro: estado (4×/s) e visualização (30 qps; 20 sem placa de vídeo ou no modo leve) ---------- */
function nxfvFrame(now) {
  const el = NXFMD.el, V = NXFV, F = NXFM; if (!el) return;
  if (now - V.t4 > 240) {
    V.t4 = now; nxfvPlay();
    if ((NXTU.mx && V.mxSeen !== NXTU.mx) || (F.vg && V.vgSeen !== F.vg) || (!NXTU.mx && xe.g && !V.gn && !NXTU.ui.kn)) nxfvVol();
  }
  const gap = NXFMV.sw || (typeof Ie !== "undefined" && Ie.tier === "lite") ? 48 : 31;
  if (now - (V.tv || 0) >= gap) { V.tv = now; nxfvViz(now) }
}
function nxfvSize() {
  const V = NXFV, cv = V.cv; if (!cv) return;
  const r = cv.getBoundingClientRect(); if (!r.width) return;
  const w = Math.round(Math.min(NXFMV.sw ? 380 : 640, r.width * (NXFMV.sw ? .4 : .5))), h = Math.max(2, Math.round(w * r.height / r.width));
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; V.S = {}; V.grOk = ""; V.cur = "" }
}
// espectro em faixas iguais ao ouvido (40 Hz a 9 kHz), 0 a 1
function nxfvBins(N) {
  const F = NXFM, V = NXFV, hz = we.ctx.sampleRate / F.an.fftSize, o = V.bn && V.bn.length === N ? V.bn : (V.bn = new Float32Array(N));
  for (let j = 0; j < N; j++) {
    const f0 = 40 * Math.pow(225, j / N), f1 = 40 * Math.pow(225, (j + 1) / N); let s = 0, n = 0;
    for (let b = Math.floor(f0 / hz); b <= Math.ceil(f1 / hz); b++) { s += F.fb[b] || 0; n++ }
    o[j] = Math.pow(s / n / 255, 1.5);
  }
  return o;
}
function nxfvViz(now) {
  const F = NXFM, V = NXFV, cv = V.cv, x = V.x; if (!cv || !x) return;
  const W = cv.width, H = cv.height; if (!W || H < 8) return;
  const id = V.viz === "auto" ? V.auto : V.viz;
  if (id !== V.cur) { V.cur = id; V.S = {}; x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = "source-over"; x.clearRect(0, 0, W, H) }
  if (id === "off" || !F.an || !V.ca) return;
  F.an.getByteTimeDomainData(F.tb);
  // graves, médios e agudos (0 a 1), suavizados
  const fb = F.fb, hz = we.ctx.sampleRate / F.an.fftSize, avg = (a, b) => { let s = 0, n = 0; for (let j = Math.floor(a / hz); j <= Math.ceil(b / hz); j++) { s += fb[j] || 0; n++ } return s / n / 255 };
  const B = V.B || (V.B = {b: 0, m: 0, t: 0});
  B.b += (avg(40, 140) - B.b) * .5; B.m += (avg(300, 2000) - B.m) * .4; B.t += (avg(4000, 9000) - B.t) * .4; B.k = F.kick || 0;
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1;
  NXFVD[id](x, W, H, now / 1000, B, V.S, V);
  x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = "source-over";
}
// cópia do quadro anterior (as visualizações com rastro desenham o quadro de antes deslocado ou ampliado)
function nxfvSnap(V, W, H) {
  const b = V.buf || (V.buf = document.createElement("canvas")); if (b.width !== W || b.height !== H) { b.width = W; b.height = H }
  const bx = V.bx || (V.bx = b.getContext("2d")); bx.globalCompositeOperation = "copy"; bx.drawImage(V.cv, 0, 0); return b;
}
// apaga um pouco o que já está desenhado (deixa rastro) e passa a somar luz
function nxfvFade(x, W, H, a) { x.globalCompositeOperation = "destination-out"; x.fillStyle = "rgba(0,0,0," + a + ")"; x.fillRect(0, 0, W, H); x.globalCompositeOperation = "lighter" }
const NXFVD = {
  // barras do espectro com tampas que caem devagar e o reflexo no "chão"
  sky(x, W, H, t, B, S, V) {
    const N = 52, bn = nxfvBins(N), y0 = Math.round(H * V.fl), bw = W / N, hm = H * .44, hold = S.h || (S.h = new Float32Array(N));
    x.globalCompositeOperation = "source-over"; x.clearRect(0, 0, W, H);
    if (V.grOk !== V.ca + H) { V.grOk = V.ca + H; V.gr = x.createLinearGradient(0, y0, 0, y0 - hm); V.gr.addColorStop(0, "rgba(" + V.ca + ",.95)"); V.gr.addColorStop(1, "rgba(" + V.cb + ",.95)") }
    for (let j = 0; j < N; j++) {
      // do meio para as pontas: graves no centro (atrás da Mandy), agudos nas laterais
      const k = j < N / 2 ? N / 2 - 1 - j : j - N / 2, v = bn[Math.min(N - 1, k * 2)], px = j * bw + bw * .16, w = bw * .68;
      hold[j] = Math.max(v, hold[j] - .012);
      let h = Math.max(1, v * hm); if (V.px) h = Math.max(3, Math.round(h / 4) * 4);
      x.globalAlpha = .9; x.fillStyle = V.gr; x.fillRect(px, y0 - h, w, h);
      if (V.px) { x.globalCompositeOperation = "destination-out"; x.globalAlpha = 1; for (let yy = y0 - 4; yy > y0 - h; yy -= 4) x.fillRect(px, yy, w, 1); x.globalCompositeOperation = "source-over" }
      x.globalAlpha = .8; x.fillStyle = "rgba(" + V.cb + ",1)"; x.fillRect(px, y0 - hold[j] * hm - 2, w, 1.2);
      x.globalAlpha = .2; x.fillStyle = "rgba(" + V.ca + ",1)"; x.fillRect(px, y0 + 2, w, h * .34);
    }
    x.globalAlpha = .5; x.fillStyle = "rgba(" + V.cb + ",1)"; x.fillRect(0, y0, W, 1);
    // a onda, fininha, lá em cima
    x.globalAlpha = .55; x.strokeStyle = "rgba(" + V.cb + ",1)"; x.lineWidth = 1.2; x.beginPath();
    const tb = NXFM.tb, st = Math.max(1, Math.floor(tb.length / 160));
    for (let j = 0, k = 0; j < tb.length; j += st, k++) { const px = j / tb.length * W, py = H * .13 + (tb[j] - 128) / 128 * H * .1; k ? x.lineTo(px, py) : x.moveTo(px, py) }
    x.stroke();
  },
  // a onda do som desenhada ao vivo; as linhas antigas sobem e somem (uma paisagem de montanhas)
  wire(x, W, H, t, B, S, V) {
    const b = nxfvSnap(V, W, H); x.globalCompositeOperation = "copy"; x.globalAlpha = .93; x.drawImage(b, 0, -1.4);
    x.globalCompositeOperation = "lighter"; x.globalAlpha = 1;
    const tb = NXFM.tb, n = 150, st = Math.floor(tb.length / n), y0 = H * (V.fl - .04), amp = H * (.34 + B.b * .42);
    S.c = (S.c || 0) + 1; x.lineJoin = "round"; x.lineWidth = 1.6;
    const g = x.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "rgba(" + V.ca + ",.0)"); g.addColorStop(.18, "rgba(" + V.ca + ",.85)"); g.addColorStop(.5, "rgba(" + V.cb + ",.95)"); g.addColorStop(.82, "rgba(" + V.ca + ",.85)"); g.addColorStop(1, "rgba(" + V.ca + ",0)");
    x.strokeStyle = g; x.beginPath();
    for (let j = 0; j <= n; j++) { const e = Math.sin(Math.PI * j / n), px = j / n * W, py = y0 + (tb[j * st] - 128) / 128 * amp * e; j ? x.lineTo(px, py) : x.moveTo(px, py) }
    x.stroke();
  },
  // fitas lentas de luz que engrossam com o grave
  aur(x, W, H, t, B, S, V) {
    nxfvFade(x, W, H, .075);
    const N = 26, bn = nxfvBins(N), seg = 26;
    for (let r = 0; r < 4; r++) {
      const ph = t * (.16 + .05 * r) + r * 1.9, th = H * (.018 + .05 * B.b + .012 * r), col = r % 2 ? V.cb : V.ca;
      x.beginPath();
      const ys = [];
      for (let i = 0; i <= seg; i++) {
        const u = i / seg, y = H * (.16 + .14 * r) + Math.sin(u * 5.2 + ph * 1.7) * H * .07 * (1 + B.m * 1.6) + Math.sin(u * 2.1 - ph) * H * .08 + (bn[(i + r * 5) % N] - .2) * H * .1;
        ys.push(y); i ? x.lineTo(u * W, y - th) : x.moveTo(0, y - th);
      }
      for (let i = seg; i >= 0; i--) x.lineTo(i / seg * W, ys[i] + th);
      x.closePath();
      const g = x.createLinearGradient(0, 0, W, 0), a = .05 + .05 * B.b + (r === 1 ? .03 : 0);
      g.addColorStop(0, "rgba(" + col + ",0)"); g.addColorStop(.3 + .2 * Math.sin(ph), "rgba(" + col + "," + a.toFixed(3) + ")"); g.addColorStop(1, "rgba(" + col + ",0)");
      x.fillStyle = g; x.fill();
    }
  },
  // raios do espectro em volta da Mandy; a batida solta um anel
  burst(x, W, H, t, B, S, V) {
    nxfvFade(x, W, H, .3);
    const N = 64, bn = nxfvBins(N / 2), cx = W / 2, cy = H * .4, m = Math.min(W, H), r0 = m * (.25 + .03 * B.k), rot = t * .1;
    x.lineCap = "round"; x.lineWidth = Math.max(1.3, m / 150);
    for (let j = 0; j < N; j++) {
      const v = bn[j < N / 2 ? j : N - 1 - j], a = rot + j / N * Math.PI * 2 - Math.PI / 2, len = 3 + v * m * .34, c = Math.cos(a), s = Math.sin(a);
      x.strokeStyle = "rgba(" + (j % 2 ? V.cb : V.ca) + "," + (.35 + v * .6).toFixed(2) + ")";
      x.beginPath(); x.moveTo(cx + c * r0, cy + s * r0); x.lineTo(cx + c * (r0 + len), cy + s * (r0 + len)); x.stroke();
    }
    const R = S.r || (S.r = []);
    if (B.k > .97 && (!R.length || R[R.length - 1] > .12)) R.push(0);
    for (let j = R.length - 1; j >= 0; j--) {
      R[j] += .035; if (R[j] > 1) { R.splice(j, 1); continue }
      x.strokeStyle = "rgba(" + V.cb + "," + ((1 - R[j]) * .5).toFixed(2) + ")"; x.lineWidth = 1.4; x.beginPath(); x.arc(cx, cy, r0 + R[j] * m * .6, 0, 6.2832); x.stroke();
    }
  },
  // o desenho anterior é ampliado a cada quadro: os anéis da onda voam para fora, como um túnel
  tun(x, W, H, t, B, S, V) {
    const cx = W / 2, cy = H * .42, z = 1.026 + B.b * .03;
    const b = nxfvSnap(V, W, H); x.globalCompositeOperation = "copy"; x.globalAlpha = .945;
    x.translate(cx, cy); x.rotate(.012 * Math.sin(t * .3)); x.scale(z, z); x.translate(-cx, -cy); x.drawImage(b, 0, 0);
    x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = "lighter"; x.globalAlpha = 1;
    const tb = NXFM.tb, n = 90, st = Math.floor(tb.length / n), m = Math.min(W, H), r0 = m * (.2 + .03 * B.k);     // nasce em volta dela, não atrás
    S.c = (S.c || 0) + 1;
    x.strokeStyle = "rgba(" + (S.c % 8 < 4 ? V.ca : V.cb) + "," + (.55 + B.k * .4).toFixed(2) + ")"; x.lineWidth = 1.5; x.lineJoin = "round"; x.beginPath();
    for (let j = 0; j <= n; j++) { const a = j / n * 6.2832 + t * .4, r = r0 + (tb[(j % n) * st] - 128) / 128 * m * .13, px = cx + Math.cos(a) * r, py = cy + Math.sin(a) * r; j ? x.lineTo(px, py) : x.moveTo(px, py) }
    x.closePath(); x.stroke();
  },
  // ondas no pé do palco e faíscas que sobem na batida
  tide(x, W, H, t, B, S, V) {
    x.globalCompositeOperation = "source-over"; x.clearRect(0, 0, W, H);
    const N = 20, bn = nxfvBins(N), P = S.p || (S.p = []), f0 = V.fl - .1;
    x.globalCompositeOperation = "lighter";
    for (let l = 0; l < 3; l++) {
      const y0 = H * (f0 + .07 * l), A = H * (.025 + .05 * B.b) * (1 - l * .22), sp = (.5 + l * .35) * (l % 2 ? -1 : 1);
      x.beginPath(); x.moveTo(0, H);
      for (let i = 0; i <= 40; i++) { const u = i / 40; x.lineTo(u * W, y0 + Math.sin(u * (7 + l * 3) + t * sp * 2) * A + Math.sin(u * 17 - t * sp) * A * .4 - bn[(i + l * 3) % N] * H * .07) }
      x.lineTo(W, H); x.closePath();
      x.fillStyle = "rgba(" + (l === 1 ? V.cb : V.ca) + "," + (.13 + l * .05).toFixed(2) + ")"; x.fill();
    }
    if (B.k > .97 && P.length < 80) for (let j = 0; j < 7; j++) P.push({x: Math.random() * W, y: H * (f0 - .02 + Math.random() * .1), vx: (Math.random() - .5) * .5, vy: -(.5 + Math.random() * 1.3) * H / 260, l: 1, c: j % 2});
    else if (Math.random() < B.t * .9 && P.length < 80) P.push({x: Math.random() * W, y: H * (f0 + .04), vx: (Math.random() - .5) * .3, vy: -(.3 + Math.random() * .6) * H / 260, l: .7, c: 1});
    for (let j = P.length - 1; j >= 0; j--) {
      const p = P[j]; p.x += p.vx; p.y += p.vy; p.l -= .011; if (p.l <= 0 || p.y < 0) { P.splice(j, 1); continue }
      x.fillStyle = "rgba(" + (p.c ? V.cb : V.ca) + "," + (p.l * .8).toFixed(2) + ")"; x.fillRect(p.x, p.y, 1.6, 1.6);
    }
  },
  // estrelas vindo do fundo: o grave acelera
  warp(x, W, H, t, B, S, V) {
    nxfvFade(x, W, H, .28);
    const cx = W / 2, cy = H * .41, L = Math.hypot(W, H) * .55, P = S.p || (S.p = Array.from({length: 120}, () => ({a: Math.random() * 6.2832, r: Math.random(), s: .5 + Math.random()})));
    const sp = .0025 + B.b * .024 + B.k * .01; x.lineCap = "round";
    for (const p of P) {
      const r1 = p.r; p.r += sp * p.s * (.25 + p.r * 1.6); const c = Math.cos(p.a), s = Math.sin(p.a);
      if (p.r > 1.05) { p.r = .02 + Math.random() * .05; p.a = Math.random() * 6.2832; continue }
      x.strokeStyle = "rgba(" + (p.s > 1.2 ? V.cb : p.s > .9 ? "255,255,255" : V.ca) + "," + Math.min(1, p.r * 1.3).toFixed(2) + ")"; x.lineWidth = .6 + p.r * 1.3;
      x.beginPath(); x.moveTo(cx + c * r1 * L, cy + s * r1 * L); x.lineTo(cx + c * p.r * L, cy + s * p.r * L); x.stroke();
    }
  }
};
