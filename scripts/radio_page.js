/* A Mandy reage à rádio na página inicial (Fase D9 do CLAUDE.md, refeito em 12/12/2026 a pedido do dono).
   Regra do dono: "sempre que trocar, ela faz uma dança; comentário só de vez em quando (a cada ~10 trocas, ou se ficou
   10 minutos calada), curto, sem descrever a música; a animação tem que ficar dentro do enquadramento".
   - Dança: no lugar da figura (computador) ou DENTRO do quadro do rosto do painel (celular; o quadro corta o que passa).
     Volta sozinha uns segundos depois. Mandy desligada: dança em silhueta e não fala.
   - Comentário: frases curtas de scripts/radio_fm_lines.py (PAGE / PAGE_BACK), faladas pelo m() do site (texto no painel,
     voz gravada, música abaixa). Nunca interrompe uma fala em andamento.
   Fonte legível; scripts/radio_fm.py injeta este arquivo depois do radio_fm.js (mesmo escopo: NXR, Ht, Oe, m(), X(),
   nxfmPack, nxfmCodec, nxfmRate, nxfmBpm). Chave: danca_pagina em scripts/features.py. Tudo com prefixo nxrd. */
const NXRD = {vids: {}, cur: null, next: null, want: null, swT: -9, on: 0, s: 1, n: 0, need: 8 + (Math.random() * 5 | 0), last: [],
  L: __PAGE__, B: __BACK__};
self.nxrdLs = self.nxrdLs || performance.now();       // hora da última fala da Mandy na página (o h(1) do site atualiza)

// chamado pelo nxRSet a cada troca de estação feita pela pessoa
function nxrdSt(k) {
  if (NXFM.on || NXFM.opening || window.NXC && NXC.on) return;
  const R = NXRD; R.k = k; R.lastCh = performance.now(); R.n++;
  nxfmPack().then(() => { NXR.i === k && nxrdDance(k) }).catch(() => {});
  clearTimeout(R.sT); R.sT = setTimeout(() => nxrdLine(k), 900);   // trocando rápido, conta só a última parada
}
function nxrdLine(k) {
  const R = NXRD, now = performance.now();
  if (NXR.i !== k || NXFM.on || window.NXC && NXC.on || !Oe.on || Ht.open || Ht.spk) return;   // não atropela outra fala
  const quiet = now - self.nxrdLs >= 6e5;            // 10 minutos sem falar nada
  if (!quiet && R.n < R.need) return;
  const pool = quiet ? R.B : R.L, key = quiet ? "b" : "l";
  let c = pool.map((x, j) => j).filter(j => !R.last.includes(key + j)); if (!c.length) c = pool.map((x, j) => j);
  const j = c[Math.random() * c.length | 0];
  R.last.push(key + j); R.last.length > Math.min(6, R.L.length - 2) && R.last.shift();
  R.n = 0; R.need = 8 + (Math.random() * 5 | 0); self.nxrdLs = now;
  R.until = Math.max(R.until || 0, now + 5000);
  m(pool[j]);                                         // inglês: o site traduz (nxT) e acha a gravação do idioma
}

/* ---------- dança no lugar da figura (computador) ou dentro do quadro do rosto (celular) ---------- */
function nxrdHost() {
  if (Ht.open) return null;                           // terminal aberto: nada na página
  const fig = X("#mandy"), face = X("#plinth .face");
  if (fig && fig.offsetWidth && fig.querySelector(".m-in")) return {box: fig, mount: fig.querySelector(".m-in"), kind: "fig"};
  if (face && face.offsetWidth) return {box: face, mount: face, kind: "face"};
  return null;
}
function nxrdDance(k) {
  const R = NXRD, d = NXFMD.d, h = nxrdHost(); if (!h || !d) return;
  const key = d.K[k], id = (d.M[key] || ["chill", "groove"])[1], lp = d.V[id]; if (!lp) return;
  const now = performance.now(), bpm = nxfmBpm(k);
  R.until = Math.max(R.until || 0, now + 8500);
  if (R.h && R.h.box !== h.box) nxrdOff(1);
  R.h = h;
  if (!nxrdGL(h)) return nxrdBob(h, bpm);
  nxrdUse(id, nxfmRate(lp, bpm));
  if (!R.on) {
    R.on = 1; R.inT = now; R.out = 0; R.s = Oe.on ? 0 : 1;
    h.box.classList.add("rd-on"); cancelAnimationFrame(R.raf); R.raf = requestAnimationFrame(nxrdFrame);
  } else { R.out = 0; h.box.classList.add("rd-on") }
  clearTimeout(R.endT); R.endT = setTimeout(nxrdCheck, 900);
}
// fica dançando enquanto ela fala; volta para a figura uns segundos depois
function nxrdCheck() {
  const R = NXRD; if (!R.on) return;
  const now = performance.now();
  if (Ht.spk) R.until = Math.max(R.until, now + 1500);
  const stop = NXFM.on || window.NXC && NXC.on || Ht.open || document.hidden || !nxrdHost();
  if (!stop && now < Math.min(R.until, (R.lastCh || now) + 25000)) return void (R.endT = setTimeout(nxrdCheck, 400));
  nxrdOff(stop);
}
function nxrdOff(now) {
  const R = NXRD; clearTimeout(R.endT); clearTimeout(R.bT);
  if (R.h && R.h.box.classList.contains("rd-bob")) R.h.box.classList.remove("rd-bob");
  if (!R.on) return;
  const fin = () => {
    R.on = 0; R.out = 0; cancelAnimationFrame(R.raf);
    R.h && R.h.box.classList.remove("rd-on");
    Object.values(R.vids).forEach(v => { try { v.pause() } catch (e) {} });
    R.want = R.cur = R.next = null;
  };
  if (now) return fin();
  R.out = performance.now();
  R.h && R.h.box.classList.remove("rd-on");            // a figura volta (transição de opacidade) enquanto o glitch sai
  setTimeout(() => { R.out && fin() }, 340);
}
// sem WebGL, "reduzir movimento", modo leve ou economia de dados: a figura balança no ritmo, no próprio lugar
function nxrdBob(h, bpm) {
  const R = NXRD; h.box.style.setProperty("--rdb", (60 / (bpm || 90) * 2).toFixed(3) + "s"); h.box.classList.add("rd-bob");
  clearTimeout(R.bT); R.bT = setTimeout(function back() {
    if (performance.now() < R.until || Ht.spk) return void (R.bT = setTimeout(back, 500));
    h.box.classList.remove("rd-bob");
  }, 1500);
}
function nxrdUse(id, rate) {
  const R = NXRD, lp = NXFMD.d.V[id];
  if (R.want === id) { const v = R.vids[id]; v && (v.playbackRate = rate); return }
  R.want = id;
  let v = R.vids[id];
  if (!v) {
    v = R.vids[id] = document.createElement("video");
    v.muted = !0; v.loop = !0; v.playsInline = !0; v.setAttribute("playsinline", ""); v.preload = "auto"; v.crossOrigin = "anonymous";
    v.src = lp[nxfmCodec()] || lp.avc;
    v.addEventListener("error", () => { R.nogl = 1; nxrdOff(1); R.h && nxrdBob(R.h, nxfmBpm(NXR.i)) });
  }
  v.playbackRate = rate;
  const go = () => { if (R.want !== id) return; R.next = v; R.swT = performance.now() };
  v.play().then(() => v.readyState >= 2 ? go() : v.addEventListener("loadeddata", go, {once: !0})).catch(() => { nxrdOff(1); R.h && nxrdBob(R.h, nxfmBpm(NXR.i)) });
}
function nxrdGL(h) {
  const R = NXRD; if (R.nogl) return null;
  if (Ie.tier === "lite" || navigator.connection && navigator.connection.saveData) return null;
  if (!R.gl) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches || !nxfmCodec()) { R.nogl = 1; return null }
    const cv = document.createElement("canvas"); cv.className = "rdc"; cv.setAttribute("aria-hidden", "true"); cv.width = 4; cv.height = 5;
    const gl = cv.getContext("webgl", {premultipliedAlpha: !0, alpha: !0, antialias: !1, depth: !1, stencil: !1, powerPreference: "low-power"});
    if (!gl) { R.nogl = 1; return null }
    let rn = gl.getParameter(gl.RENDERER) || ""; const di = gl.getExtension("WEBGL_debug_renderer_info"); di && (rn = gl.getParameter(di.UNMASKED_RENDERER_WEBGL) || rn);
    R.sw = /swiftshader|llvmpipe|softpipe|software|basic render/i.test(rn);   // sem GPU: menor e a 15 qps
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o };
    const p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, "attribute vec2 q;varying vec2 u;void main(){u=q;gl_Position=vec4(q.x*2.-1.,1.-q.y*2.,0.,1.);}"));
    // cor pré-multiplicada em cima, transparência embaixo; s = silhueta (Mandy desligada); g = glitch de sintonia
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, `precision mediump float;varying vec2 u;uniform sampler2D t;uniform float g,tm,s;uniform vec2 px;
float h(float n){return fract(sin(n)*43758.5453);}
float A(vec2 q){return clamp((texture2D(t,vec2(q.x,.5+q.y*.5)).g-.02)*1.03,0.,1.);}
void main(){vec2 p=u;float bd=floor(p.y*24.+floor(tm*24.)*3.1),r=h(bd*12.9898);p.x+=g*(r-.5)*.14*step(.5,r);float d=g*.012;
vec4 c0=texture2D(t,vec2(p.x,p.y*.5));vec3 o=vec3(texture2D(t,vec2(p.x+d,p.y*.5)).r,c0.g,texture2D(t,vec2(p.x-d,p.y*.5)).b);
float a=A(p),rl=clamp(a-A(p-vec2(px.x*2.,0.)),0.,1.),rr=clamp(a-A(p+vec2(px.x*2.,0.)),0.,1.),rt=clamp(a-A(p-vec2(0.,px.y*2.)),0.,1.);
vec3 lit=o+vec3(.55,.65,1.)*rl*.3+vec3(1.,.82,.62)*rr*.2;
vec3 sil=vec3(.018,.022,.045)*a+o*.045+vec3(.78,.84,1.)*(rl*.85+rt*.45)+vec3(.45,.5,.75)*rr*.22;
o=min(mix(lit,sil,s),vec3(a));o*=1.-g*.3*step(.5,fract(gl_FragCoord.y*.5));gl_FragColor=vec4(o,a);}`));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) { R.nogl = 1; return null }
    gl.useProgram(p);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    const lq = gl.getAttribLocation(p, "q"); gl.enableVertexAttribArray(lq); gl.vertexAttribPointer(lq, 2, gl.FLOAT, !1, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(x => gl.texParameteri(gl.TEXTURE_2D, x, gl.CLAMP_TO_EDGE));
    [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(x => gl.texParameteri(gl.TEXTURE_2D, x, gl.LINEAR));
    R.U = {g: gl.getUniformLocation(p, "g"), tm: gl.getUniformLocation(p, "tm"), s: gl.getUniformLocation(p, "s"), px: gl.getUniformLocation(p, "px")};
    gl.uniform2f(R.U.px, 1 / 576, 1 / 720);
    R.gl = gl; R.cv = cv;
    addEventListener("resize", () => R.on && nxrdSize(), {passive: !0});
  }
  if (R.cv.parentNode !== h.mount) h.mount.appendChild(R.cv);
  nxrdSize(); return R.gl;
}
function nxrdSize() {
  const R = NXRD, cv = R.cv; if (!cv) return;
  const r = cv.getBoundingClientRect(), s = R.sw ? 1 : Math.min(devicePixelRatio || 1, 2);
  const hh = Math.round(Math.min((r.height || 400) * s, R.sw ? 440 : 900)), ww = Math.round(hh * 4 / 5);
  if (hh > 0 && cv.height !== hh) { cv.width = ww; cv.height = hh; R.gl.viewport(0, 0, ww, hh) }
}
function nxrdFrame(now) {
  const R = NXRD; if (!R.on) return;
  R.raf = requestAnimationFrame(nxrdFrame);
  const gl = R.gl, T = (now - R.swT) / 320;
  if (R.next && (T >= .5 || !R.cur)) { const o = R.cur; R.cur = R.next; R.next = null; o && o !== R.cur && o.pause() }
  const v = R.cur; if (!v || v.readyState < 2) return;
  // glitch: ao entrar, ao trocar de loop e ao sair
  const pk = x => x >= 0 && x < 1 ? Math.pow(1 - Math.abs(x - .5) * 2, 1.4) : 0;
  const gi = Math.max(0, 1 - (now - R.inT) / 360), go = R.out ? Math.min(1, (now - R.out) / 300) : 0;
  const g = Math.max(pk(T), gi * .9, go);
  const st = Oe.on ? 0 : 1, s0 = R.s; R.s += (st - R.s) * .12; if (Math.abs(st - R.s) < .01) R.s = st;
  if (v !== R.lastV) {
    R.lastV = v; R.frN = 1; R.fr = 0;
    if (v.requestVideoFrameCallback && !v.nxrd) { v.nxrd = 1; const cb = () => { R.lastV === v && R.frN++; v.requestVideoFrameCallback(cb) }; v.requestVideoFrameCallback(cb) }
  }
  const fresh = v.requestVideoFrameCallback ? R.fr !== R.frN : (R.fc = (R.fc || 0) + 1) % 2 === 0;
  if (!fresh && !g && R.s === s0) return;              // só desenha com quadro novo, glitch ou troca de silhueta
  if (R.sw && !g && fresh && (R.frN & 1)) return;
  R.fr = R.frN;
  try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, v) } catch (e) { R.nogl = 1; return nxrdOff(1) }
  gl.uniform1f(R.U.g, g); gl.uniform1f(R.U.tm, now / 1000); gl.uniform1f(R.U.s, R.s);
  gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
(function () {
  // o pacote da FM (falas, temas, danças) já vem ao passar o mouse ou tocar na rádio, para a 1ª dança não atrasar
  const pre = e => { if (e.target.closest && e.target.closest("#nxradio,#nxrm")) { document.removeEventListener("pointerover", pre); document.removeEventListener("touchstart", pre); nxfmPack().catch(() => {}) } };
  document.addEventListener("pointerover", pre, {passive: !0}); document.addEventListener("touchstart", pre, {passive: !0});
  document.addEventListener("visibilitychange", () => { document.hidden && NXRD.on && nxrdOff(1) });
})();
// estado para os testes automáticos
self.nxrdDbg = NXRD.dbg = () => ({on: NXRD.on, n: NXRD.n, need: NXRD.need, quiet: Math.round((performance.now() - self.nxrdLs) / 1000), host: NXRD.h && NXRD.h.kind,
  cv: NXRD.cv && (r => ({x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)}))(NXRD.cv.getBoundingClientRect()),
  box: NXRD.h && (r => ({x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)}))(NXRD.h.box.getBoundingClientRect()),
  cur: NXRD.cur && NXRD.cur.src.split("/").pop(), gl: !!NXRD.gl, nogl: NXRD.nogl});
