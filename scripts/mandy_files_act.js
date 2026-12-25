// ---- Mandy at her desk (24/12/2026, the owner: "agora voce vai aprimorar as animacoes da mandy de dentro do mandy files no site, otimize melhore e etc"):
// the Mandy of the films, in short clips made in out/mandy-site. Every clip leaves from one and the same pose and comes back to it without speed, so one follows the
// other with no cut and nothing between them. When the visitor does something she does not finish what she was doing: the answer comes in over .2 s, inside the shader.
//   one canvas, two small videos (colour on top, transparency below), drawn only when there is a new picture; stopped when she is not on the screen, the tab is
//   hidden or a film is on. Without a graphics card (WebGL drawn by the processor): the same clips as plain transparent video, smaller, 15 a second.
//   "Reduce motion", saving data, or a browser that can do neither: the still picture, as always.
// What she does: a line of hers is said with the mouth moving (with a recording that has its own clip, exactly those words); before it, sometimes, a gesture: two fingers
// to the hat, the magnifying glass, a finger on the lips, no, yes, a thought. Between lines she waits, looks at what the visitor is doing, or at the board.
const nxMn = {box: null, L: [], f: 0, mix: 1, name: "", q: [], pre: null, on: false, seen: true, bad: null, blob: new Map(), last: {loupe: -3e4}, bag: [], ptr: null, io: null, talk: 0};
const nxMnKey = {hello: "brim", won: "brim", badge: "brim", closed: "brim", peek: "hush", boss_open: "loupe", spr_open: "loupe", twin_open: "loupe", hint: "think", still: "think", arc: "", seen: "no",
  clk_late: "no", ser_mid: "no", ser_all: "no", spr_miss: "no", sec_wrong: "no", sus_no: "no", cup_miss: "no", duel_lose: "no", twin_miss: "no", bread_miss: "no", bread_none: "no",
  clk_early: "yes", spr_found: "yes", sec_match: "yes", whl_ok: "yes", cleared: "yes", cup_ok: "yes", duel_win: "yes", twin_found: "yes", bread_left: "yes"};
const nxMnV = () => nxMf.d && nxMf.d.V;
// how she can be shown here: "gl", "plain" or "" (still)
function nxMnHow() {
  if (nxMn.how !== undefined) return nxMn.how;
  const v = document.createElement("video"), ok = c => v.canPlayType(c), force = /[?&]mvforce\b/.test(location.search), plain = /[?&]mvplain\b/.test(location.search);
  try { if (nxMfStill() || navigator.connection && navigator.connection.saveData) return nxMn.how = ""; } catch (e) {}
  const a = 'video/mp4; codecs="av01.0.08M.08"', h = 'video/mp4; codecs="avc1.640028"', web = !/^((?!chrom|android).)*safari/i.test(navigator.userAgent) && ok('video/webm; codecs="vp9"') ? "plain" : "";
  nxMn.codec = ok(a) ? "av1" : ok(h) ? "avc" : "";
  if (nxMn.codec === "av1" && ok(h) && navigator.mediaCapabilities) Promise.all([a, h].map(c => navigator.mediaCapabilities.decodingInfo({type: "file", video: {contentType: c, width: 720, height: 1380, bitrate: 4e5, framerate: 30}})))
    .then(([x, y]) => { if (!x.supported || !x.powerEfficient && y.powerEfficient) nxMn.codec = "avc"; }).catch(() => {});
  if (plain || !nxMn.codec) return nxMn.how = web;
  const cv = document.createElement("canvas"), g = nxMnGl(cv, force);
  if (!g) return nxMn.how = web;
  nxMn.cv = cv; nxMn.g = g;
  cv.className = "nxmn-cv";
  cv.addEventListener("webglcontextlost", e => { e.preventDefault(); nxMnOut(); });
  return nxMn.how = "gl";
}
function nxMnGl(cv, force) {
  const gl = cv.getContext("webgl", {alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, powerPreference: "low-power"});
  if (!gl) return null;
  let n = gl.getParameter(gl.RENDERER) || "";
  const x = gl.getExtension("WEBGL_debug_renderer_info");
  if (x) n = gl.getParameter(x.UNMASKED_RENDERER_WEBGL) || n;
  if (!force && /swiftshader|llvmpipe|softpipe|software|basic render/i.test(n)) return null;
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }, p = gl.createProgram();
  gl.attachShader(p, sh(gl.VERTEX_SHADER, "attribute vec2 p;varying vec2 u;void main(){u=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}"));
  gl.attachShader(p, sh(gl.FRAGMENT_SHADER, "precision mediump float;varying vec2 u;uniform sampler2D a,b;uniform float k;vec4 one(sampler2D t){float al=clamp((texture2D(t,vec2(u.x,.5+u.y*.5)).r-.012)/.976,0.,1.);" +
    "return vec4(min(texture2D(t,vec2(u.x,min(u.y*.5,.4993))).rgb,vec3(al)),al);}void main(){gl_FragColor=k<=0.?one(a):k>=1.?one(b):mix(one(a),one(b),k);}"));
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return null;
  gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  const l = gl.getAttribLocation(p, "p");
  gl.enableVertexAttribArray(l);
  gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
  const T = [0, 1].map(i => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t);
    [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(([a, b]) => gl.texParameteri(gl.TEXTURE_2D, a, b)); return t; });
  gl.uniform1i(gl.getUniformLocation(p, "a"), 0);
  gl.uniform1i(gl.getUniformLocation(p, "b"), 1);
  return {gl, T, k: gl.getUniformLocation(p, "k")};
}
// it cannot be shown after all (the browser refused to play, the card was lost): the still picture comes back
function nxMnOut() {
  nxMn.how = "";
  nxMn.L.forEach(l => l.v.pause());
  nxMn.box && nxMn.box.remove();
  const a = document.querySelector("#nxmf .nxdv-mav.live");
  a && a.classList.remove("live");
}
function nxMnMake() {
  if (nxMn.box) return;
  const b = nxMn.box = document.createElement("span");
  b.className = "nxmn " + nxMn.how;
  b.setAttribute("aria-hidden", "true");
  nxMn.how === "gl" && b.appendChild(nxMn.cv);
  for (let i = 0; i < 2; i++) {
    const v = document.createElement("video"), l = {v, i, name: "", ready: 0, want: 0};
    v.muted = v.defaultMuted = true; v.playsInline = true; v.preload = "auto"; v.disablePictureInPicture = true;
    v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); v.setAttribute("tabindex", "-1");
    v.addEventListener("ended", () => l === nxMn.L[nxMn.f] && nxMnNext());
    v.addEventListener("error", () => { if (l.src && nxMn.how === "gl" && nxMn.codec === "av1") { nxMn.codec = "avc"; nxMn.blob.clear(); nxMnNext(); } else if (l.src) nxMnOut(); });
    if (nxMn.how === "gl") {
      if (v.requestVideoFrameCallback) { const f = () => { nxMnUp(l); v.requestVideoFrameCallback(f); }; v.requestVideoFrameCallback(f); }
      else { let t = -1; const f = () => { if (!v.paused && v.currentTime !== t) { t = v.currentTime; nxMnUp(l); } nxMf.on && requestAnimationFrame(f); }; l.loop = () => requestAnimationFrame(f); }
    } else v.addEventListener("playing", () => l.want && nxMnIn(l));
    nxMn.L.push(l);
    b.appendChild(v);
  }
  nxMn.io = new IntersectionObserver(e => { nxMn.seen = e[e.length - 1].isIntersecting; nxMnSet(); }, {root: null});
  nxMn.io.observe(b);
  self.ResizeObserver && new ResizeObserver(() => nxMf.on && nxMn.on && nxMnAt()).observe(b);
  document.addEventListener("visibilitychange", nxMnSet);
  document.getElementById("nxmf").addEventListener("pointermove", e => { nxMn.ptr = e.pointerType === "touch" ? null : {x: e.clientX, t: performance.now()}; }, {passive: true});
}
// a new picture of one of the two videos
function nxMnUp(l) {
  const {gl, T, k} = nxMn.g, m = nxMn;
  if (m.how !== "gl" || !l.name) return;
  if (l.want) { l.want = 0; m.f = l.i; m.mix = m.name ? l.cut ? 1 : 0 : 1; m.t = performance.now(); nxMnShow(l); }
  gl.activeTexture(gl.TEXTURE0 + l.i);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, l.v);
  if (m.mix < 1) {
    m.mix = Math.min(1, (performance.now() - m.t) / 200);
    if (m.mix >= 1) m.L[1 - m.f].v.pause();
  } else if (l.i !== m.f) return;
  const x = m.mix * m.mix * (3 - 2 * m.mix);
  gl.viewport(0, 0, m.cv.width, m.cv.height);
  gl.uniform1f(k, m.f ? x : 1 - x);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}
// plain video: the one that comes in is laid over the other
function nxMnIn(l) {
  l.want = 0;
  const m = nxMn, o = m.L[1 - l.i], first = !m.name;
  m.f = l.i; m.mix = 1;
  l.v.style.transitionDuration = first || l.cut ? "0s" : ".2s";
  l.v.style.zIndex = 2; o.v.style.zIndex = 1;
  l.v.classList.add("on");
  clearTimeout(m.to);
  m.to = setTimeout(() => { if (m.f !== l.i) return; o.v.pause(); o.v.style.transitionDuration = "0s"; o.v.classList.remove("on"); }, l.cut ? 60 : 240);
  nxMnShow(l);
}
function nxMnShow(l) {
  const a = nxMn.box.parentNode;
  nxMn.name = l.name;
  nxMn.last[l.name] = performance.now();
  a && a.classList.add("live");
  nxMnPlan();
}
// a clip is small: it is downloaded once, whole, and kept
function nxMnGet(n) {
  const V = nxMnV(), e = V && V.c[n];
  if (!e) return Promise.reject();
  let p = nxMn.blob.get(n);
  if (!p) {
    p = fetch(nxMn.how === "plain" ? e.webm : e[nxMn.codec]).then(r => { if (!r.ok) throw 0; return r.blob(); }).then(b => URL.createObjectURL(b));
    nxMn.blob.set(n, p);
    p.catch(() => nxMn.blob.delete(n));
  }
  return p;
}
// n on the screen: at the end of a clip (cut: the pose is the same) or in the middle of one (over .2 s). at: from which second
function nxMnPlay(n, cut, at = 0) {
  const m = nxMn, run = m.run = (m.run || 0) + 1, l = m.L[m.name ? 1 - m.f : 0];
  if (!l) return;
  m.pre = null;
  nxMnGet(n).then(u => {
    if (run !== m.run || !nxMf.on) return;
    l.name = n; l.cut = cut; l.want = 1;
    if (l.src !== u) { l.src = u; l.v.src = u; }
    if (at || l.v.currentTime) l.v.currentTime = at;
    l.go = 1;
    nxMnWake(l);
  }).catch(() => { if (run === m.run && nxMf.on && m.name) setTimeout(() => run === m.run && nxMnPlay("idle1", cut), 1500); });
}
function nxMnWake(l) {
  if (!nxMn.on || !nxMn.seen || document.hidden || !nxMf.on || nxMn.how === "") return;
  l.loop && l.loop();
  const p = l.v.play();
  p && p.catch(e => { if (e && e.name === "NotAllowedError") nxMnOut(); });
}
// play or stop, as she is or is not on the screen
function nxMnSet() {
  const m = nxMn, go = m.on && m.seen && !document.hidden && nxMf.on;
  if (!m.L.length || !m.how) return;
  if (!go) return m.L.forEach(l => l.v.pause());
  const w = m.L.find(l => l.want), l = w || m.L[m.f];
  if (!l.name) return;
  l.v.ended ? nxMnNext() : nxMnWake(l);
}
// what comes after this clip: what was asked for, her line, or the wait
function nxMnPick() {
  const m = nxMn, V = nxMnV().c, now = performance.now(), sp = NXDVM.sp, ago = n => now - (m.last[n] ?? -1e9);
  if (m.q.length) return m.q.shift();
  if (sp && !sp.done && sp.go && sp.dur - (now - sp.t0) / 1000 > 1.1) {
    if (!m.bag.length) m.bag = Object.values(nxMnV().s).filter(n => n !== m.talkLast).sort(() => Math.random() - .5);
    return m.talkLast = m.bag.pop();
  }
  // the wait: she looks at what the visitor is touching, or at the board, and now and then takes the glass
  const a = m.box.getBoundingClientRect(), cx = a.left + a.width / 2, game = document.querySelector("#nxmf .nxmf-board,#nxmf .nxmf-desk"), g = game && game.getBoundingClientRect(), p = m.ptr && now - m.ptr.t < 5000 && m.ptr;
  const side = (p ? p.x : g ? g.left + g.width / 2 : cx + 1) < cx ? "look_l" : "look_r";
  if (m.after) { m.after = 0; return side; }
  const W = {idle1: 3, idle2: 2, idle3: 2, [side]: p ? 5 : nxMf.id ? 3 : 1.6, think: nxMf.id && ago("think") > 45e3 ? .8 : 0, loupe: ago("loupe") > 70e3 ? .7 : 0, brim: 0};
  const k = Object.keys(W).filter(n => V[n] && n !== m.name && W[n]).map(n => [n, W[n] * Math.min(1, ago(n) / 9000)]);
  let r = Math.random() * k.reduce((s, x) => s + x[1], 0);
  for (const [n, w] of k) if ((r -= w) <= 0) return n;
  return "idle1";
}
// the next clip of the wait is brought before this one ends
function nxMnPlan() {
  const m = nxMn, sp = NXDVM.sp;
  m.pre = m.q.length || sp && !sp.done ? null : nxMnPick();
  m.pre && nxMnGet(m.pre).catch(() => {});
}
function nxMnNext() {
  const m = nxMn, sp = NXDVM.sp;
  if (!m.on || !m.seen || document.hidden || !nxMf.on) return;
  nxMnPlay(m.q.length || sp && !sp.done || !m.pre ? nxMnPick() : m.pre, 1);
}
// the screen changed: she goes to the desk of this one, and goes on with what she was doing
function nxMnAt() {
  const a = document.querySelector("#nxmf .nxdv-mav"), m = nxMn, V = nxMnV();
  if (!a || !V || !nxMnHow()) return;
  nxMnMake();
  if (m.box.parentNode !== a) a.appendChild(m.box);
  if (m.how === "gl") {
    const h = Math.min(V.h, Math.max(120, Math.ceil((a.clientHeight || V.h) * Math.min(devicePixelRatio || 1, 2.5)))), w = Math.round(h * V.w / V.h);
    if (m.cv.height !== h) { m.cv.height = h; m.cv.width = w; m.name && nxMnUp(m.L[m.f]); }
  }
  m.on = true;
  m.name ? (a.classList.add("live"), nxMnSet()) : m.run || nxMnPlay("idle1", 1);
  clearTimeout(m.pf);                                       // the answers of a scene have to be there at once
  if (nxMf.id && !/2g|3g/.test((navigator.connection || {}).effectiveType || "")) m.pf = setTimeout(() => nxMf.on && ["no", "yes", ...Object.values(V.s).slice(0, 2)].reduce((p, n) => p.then(() => nxMnGet(n)).catch(() => {}), Promise.resolve()), 3000);
}
function nxMnOff() { nxMn.on = false; nxMn.q = []; nxMnSet(); }
// she is about to say something (key of the line, its recording): the gesture that goes with it comes first; with a recording made for this mouth, only the clip of those words
function nxMnSay(key, url) {
  const m = nxMn, V = nxMnV();
  m.q = []; m.exact = ""; m.after = /_open$/.test(key);          // after the rules of a scene, her eyes go to it
  if (!m.on || !m.how || !V) return;
  const h = url && nxDvMVoiceOn() && (url.match(/([0-9a-f]{8})\./) || [])[1], e = h && /\/en\//.test(url) && V.s[h];
  if (e) { m.exact = e; nxMnGet(e).catch(() => {}); return; }
  const g = nxMnKey[key], go = g && V.c[g] && !(g === "loupe" && m.last.loupe > performance.now() - 2e4);
  go && nxMnPlay(g, 0);
  m.ges = go ? performance.now() : 0;
}
// her voice (or the words on the paper) begins and ends: NXDVM.on, called by nxDvMSay
function nxMnVoice(on) {
  const m = nxMn, sp = NXDVM.sp, V = nxMnV();
  if (!m.on || !m.how || !V || !m.name && !m.run) return;
  if (on) {
    sp.go = 1;
    if (m.exact) return nxMnPlay(m.exact, 0, V.c[m.exact].o + .06);
    if (!m.ges || performance.now() - m.ges > 4000) nxMnPlay(nxMnPick(), 0);
    m.ges = 0;
  } else if (Object.values(V.s).includes(m.name) || m.L.some(l => l.want && Object.values(V.s).includes(l.name))) {
    const c = m.L[m.f].v;
    if (m.exact && c.duration - c.currentTime < .9) return;          // her own words: the clip ends by itself
    nxMnPlay(nxMnPick(), 0);
  }
}
const nxMnDbg = self.nxMnDbg = () => ({how: nxMn.how, codec: nxMn.codec, name: nxMn.name, on: nxMn.on, seen: nxMn.seen, mix: nxMn.mix, q: nxMn.q, pre: nxMn.pre, got: [...nxMn.blob.keys()], t: nxMn.L.map(l => [l.name, +l.v.currentTime.toFixed(2), l.v.paused])});
