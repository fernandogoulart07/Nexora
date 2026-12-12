/* A Mandy reage à rádio na página (Fase D9 do CLAUDE.md). Fonte legível; scripts/radio_fm.py injeta este arquivo
   logo depois do radio_fm.js (mesmo escopo: NXR, Ht, Oe, m() = a Mandy fala na página, X(), nxfmCodec, nxfmRate...).
   A cada troca de estação ela entra dançando no lugar da figura (computador) ou do rosto do painel (celular), com o
   glitch de sintonia, e volta sozinha depois de alguns segundos. Ligada, fala uma frase da estação (anúncio, se gosta,
   chamando a dança) com a voz gravada, pelo m() do site (texto no painel, voz, abaixa a música). Desligada, dança em
   silhueta e não fala. Usa o pacote da NEXORA FM (falas e loops). Tudo com prefixo nxrd. */
const NXRD = {vids: {}, cur: null, next: null, want: null, swT: -9, on: 0, said: {}, s: 1};
function nxrdPack() {
  if (NXFMD.d) return Promise.resolve(NXFMD.d);
  return NXRD.pk || (NXRD.pk = fetch(NXFMD.u).then(r => { if (!r.ok) throw 0; return r.json() })
    .then(j => (NXFMD.d = j)).catch(e => { NXRD.pk = null; throw e }));
}
// chamado pelo nxRSet (toda troca de estação feita pela pessoa)
function nxrdSt(k) {
  if (NXFM.on || NXFM.opening || window.NXC && NXC.on) return;
  const R = NXRD; R.k = k; R.lastCh = performance.now();
  nxrdPack().then(() => { NXR.i === k && nxrdDance(k) }).catch(() => {});
  clearTimeout(R.sT); R.sT = setTimeout(() => nxrdLine(k), 750);   // trocando rápido, ela fala só da última
}
function nxrdLine(k) {
  const R = NXRD;
  if (NXR.i !== k || NXFM.on || window.NXC && NXC.on || !Oe.on) return;
  const d = NXFMD.d; if (!d) return void nxrdPack().then(() => nxrdLine(k)).catch(() => {});
  const key = d.K[k], st = d.L.en.st[key]; if (!st) return;
  // 1ª vez na estação: anúncio; depois varia entre anúncio, "se gosta" e "chamando a dança", sem repetir a última
  const seen = R.said[key] || (R.said[key] = []), all = ["on", "like", "dance"];
  let c = all.filter(x => !seen.includes(x)); if (!c.length) c = all.filter(x => x !== seen[seen.length - 1]);
  const kind = seen.length ? c[Math.random() * c.length | 0] : "on";
  seen.push(kind); seen.length > 6 && seen.shift();
  if (kind === "dance") R.until = Math.max(R.until || 0, performance.now() + 11000);
  m(st[kind][0]);                                     // inglês: o site traduz (nxT) e acha a gravação do idioma
}

/* ---------- dança no lugar da figura ---------- */
function nxrdHost() {
  if (Ht.open) return null;                           // terminal aberto: só a fala
  const fig = X("#mandy"), face = X("#plinth .face");
  if (fig && fig.offsetWidth && fig.querySelector(".m-in")) return {box: fig, mount: fig.querySelector(".m-in"), kind: "fig"};
  // celular: ela sai do quadro do painel e dança por cima da página (o texto do painel fica por cima dela)
  if (face && face.offsetWidth) return {box: face.parentNode, mount: face.parentNode, kind: "face"};
  return null;
}
function nxrdDance(k) {
  const R = NXRD, d = NXFMD.d, h = nxrdHost(); if (!h) return;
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
  const now = performance.now(), pl = X("#plinth");
  if (Ht.spk || pl && pl.classList.contains("talk")) R.until = Math.max(R.until, now + 1800);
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
  R.out = performance.now(); R.box = R.h && R.h.box;
  R.h && R.h.box.classList.remove("rd-on");            // a figura volta (transição de opacidade) enquanto o glitch sai
  setTimeout(() => { R.out && fin() }, 340);
}
// sem WebGL (ou "reduzir movimento" desligado só no CSS): a figura balança no ritmo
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
  // o pacote (27 KB) já vem ao passar o mouse ou tocar na rádio, para a 1ª dança não atrasar
  const pre = e => { if (e.target.closest && e.target.closest("#nxradio,#nxrm")) { document.removeEventListener("pointerover", pre); document.removeEventListener("touchstart", pre); nxrdPack().catch(() => {}) } };
  document.addEventListener("pointerover", pre, {passive: !0}); document.addEventListener("touchstart", pre, {passive: !0});
  document.addEventListener("visibilitychange", () => { document.hidden && NXRD.on && nxrdOff(1) });
})();
