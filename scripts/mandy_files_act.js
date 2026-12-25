// ---- Mandy at her desk (24/12/2026, the owner: "agora voce vai aprimorar as animacoes da mandy de dentro do mandy files no site, otimize melhore e etc"):
// the Mandy of the films, in short clips made in out/mandy-site. Every clip leaves from one and the same pose and comes back to it without speed, so one follows the
// other with no cut and nothing between them. When the visitor does something she does not finish what she was doing: the answer comes in over .2 s, inside the shader.
//   one canvas, two small videos (colour on top, transparency below), drawn only when there is a new picture; stopped when she is not on the screen, the tab is
//   hidden or a film is on. Without a graphics card (WebGL drawn by the processor): the same clips as plain transparent video, smaller, 15 a second.
//   "Reduce motion", saving data, or a browser that can do neither: the still picture, as always.
// What she does: a line of hers is said with the mouth moving (with a recording that has its own clip, exactly those words); before it, or with it, a gesture. Between
// lines she waits, looks at what the visitor is doing, and has a life of her own: coffee, a coin, the time, her tie, a photograph (25/12/2026, the owner: "ela tem poucas
// animacoes, precisamos deixar ela mais completa"). Nobody there for a while: she nods off, and wakes when the visitor comes back.
const nxMn = {box: null, L: [], f: 0, mix: 1, name: "", q: [], pre: null, on: false, seen: true, bad: null, blob: new Map(), last: {loupe: -3e4}, bag: [], ptr: null, io: null, talk: 0, act: 0, biz: 0};
// what goes with each line: one of these, the one she has not done for longest ("point" = to the side of the board; "groove" only with the music on)
const nxMnNo = "no wag sigh", nxMnYes = "yes snap thumb";
const nxMnKey = {hello: "brim hat groove", won: "clap laugh", badge: "clap brim", closed: "hat brim", peek: "hush whisper", hint: "point think chin", poke: "wow laugh wag", taste: "thumb",  still: "chin think", arc: "read", seen: "sigh", cleared: "thumb yes",
  boss_open: "loupe photo", spr_open: "loupe", twin_open: "photo loupe", ser_open: "read", sec_open: "read", cup_open: "chin", sus_open: "tie", whl_open: "groove", ser_all: "sigh no", bread_none: "sigh no",
  clk_early: nxMnYes, spr_found: nxMnYes, sec_match: nxMnYes, whl_ok: nxMnYes, cup_ok: nxMnYes, duel_win: nxMnYes, twin_found: nxMnYes, bread_left: nxMnYes};
for (const k of ["clk_late", "ser_mid", "spr_miss", "sec_wrong", "sus_no", "cup_miss", "duel_lose", "twin_miss", "bread_miss"]) nxMnKey[k] = nxMnNo;
const nxMnAfter = {clk_open: "watch", clk_run: "watch", bread_open: "coffee"};            // once the line is over
// the small noises of her hands: [second of the clip, noise, how loud]
const nxMnFx = {snap: [[.97, "snap", 1]], clap: [[1, "clap", .8], [1.5, "clap", .9], [2, "clap", 1]], coin: [[1, "coin", 1], [1.93, "catch", 1]], coffee: [[3.25, "cup", 1]], watch: [[1.1, "tick", 1], [1.6, "tick", .8], [2.1, "tick", 1]], photo: [[2.02, "flap", 1]]};
const nxMnSide = () => { const a = nxMn.box.getBoundingClientRect(), g = document.querySelector("#nxmf .nxmf-board,#nxmf .nxmf-desk"), r = g && g.getBoundingClientRect(), p = nxMn.ptr && performance.now() - nxMn.ptr.t < 5000 && nxMn.ptr, c = a.left + a.width / 2;
  return (p ? p.x : r ? r.left + r.width / 2 : c + 1) < c ? "l" : "r"; };
function nxMnGes(key) {
  const V = nxMnV().c, L = (nxMnKey[key] || "").split(" ").map(n => n === "point" ? "point_" + nxMnSide() : n).filter(n => V[n] && (n !== "groove" || nxMfPlays()) && !(n === "loupe" && nxMn.last.loupe > performance.now() - 2e4));
  return L.length ? L.reduce((a, b) => (nxMn.last[b] ?? -1e9) < (nxMn.last[a] ?? -1e9) ? b : a) : "";
}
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
    } else { v.addEventListener("playing", () => l.want && nxMnIn(l)); v.addEventListener("timeupdate", () => l.i === nxMn.f && !l.want && nxMnBeat(l)); }
    nxMn.L.push(l);
    b.appendChild(v);
  }
  nxMn.io = new IntersectionObserver(e => { nxMn.seen = e[e.length - 1].isIntersecting; nxMnSet(); }, {root: null});
  nxMn.io.observe(b);
  self.ResizeObserver && new ResizeObserver(() => nxMf.on && nxMn.on && nxMnAt()).observe(b);
  document.addEventListener("visibilitychange", nxMnSet);
  const el = document.getElementById("nxmf");
  nxMn.act = performance.now();
  el.addEventListener("pointermove", e => { nxMn.ptr = e.pointerType === "touch" ? null : {x: e.clientX, t: performance.now()}; nxMnTouch(); }, {passive: true});
  for (const n of ["pointerdown", "wheel", "touchstart"]) el.addEventListener(n, nxMnTouch, {passive: true});
  el.addEventListener("scroll", nxMnTouch, {passive: true, capture: true});
  addEventListener("keydown", () => nxMf.on && nxMnTouch(), true);
}
// a new picture of one of the two videos
function nxMnUp(l) {
  const {gl, T, k} = nxMn.g, m = nxMn;
  if (m.how !== "gl" || !l.name) return;
  l.i === m.f && !l.want && nxMnBeat(l);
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
// where the clip on the screen is: the noises of her hands, and the moment she is fast asleep (the clip waits there)
function nxMnBeat(l) {
  const m = nxMn, t = l.v.currentTime;
  for (const [i, [at, k, v]] of (nxMnFx[l.name] || []).entries()) if (t >= at && l.fx <= i) { l.fx = i + 1; t < at + .3 && nxMnV().c[l.name] && nxMfFx(k, v); }
  if (l.name === "doze" && !m.awake && t >= 3.45 && t < 4) { m.asleep = 1; l.v.pause(); m.box.classList.add("zz"); }
}
// the visitor did something: if she was asleep she wakes with a start, and says she never left
function nxMnTouch() {
  const m = nxMn;
  m.act = performance.now();
  if (m.name !== "doze" || m.awake) return;
  m.awake = 1;
  nxMnUpNow();
  !NXDVM.sp && nxMfSay("back");
}
function nxMnUpNow() { const m = nxMn; if (!m.asleep) return; m.asleep = 0; m.box.classList.remove("zz"); const l = m.L[m.f]; l.name === "doze" && !l.want && nxMnWake(l); }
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
  if (!/^(idle|look)/.test(l.name)) nxMn.biz = performance.now() + nxMnV().c[l.name].d * 1000;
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
    l.name = n; l.cut = cut; l.want = 1; l.fx = 0;
    if (n === "doze") m.awake = 0;
    if (m.asleep) { m.asleep = 0; m.box.classList.remove("zz"); }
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
  if (!l.name || m.asleep) return;
  l.v.ended ? nxMnNext() : nxMnWake(l);
}
// what comes after this clip: what was asked for, her line, or the wait
function nxMnPick() {
  const m = nxMn, V = nxMnV().c, now = performance.now(), sp = NXDVM.sp, ago = n => now - (m.last[n] ?? -1e9);
  if (m.q.length) return m.q.shift();
  if (sp && !sp.done && sp.go && sp.dur - (now - sp.t0) / 1000 > 1.1) {
    if (!m.bag.length) m.bag = nxMnV().t.filter(n => n !== m.talkLast).sort(() => Math.random() - .5);
    return m.talkLast = m.bag.pop();
  }
  // the wait: she looks at what the visitor is touching, or at the board; every quarter of a minute or so, something of her own
  const side = "look_" + nxMnSide(), p = m.ptr && now - m.ptr.t < 5000, a = m.after;
  if (a) { m.after = 0; return V[a] ? a : side; }
  if (V.doze && !sp && now - m.act > 8e4 && ago("doze") > 24e4) return "doze";
  const c = nxMf.id, slow = /2g|3g/.test((navigator.connection || {}).effectiveType || ""), W = {idle1: 3, idle2: 2, idle3: 2, [side]: p ? 5 : c ? 3 : 1.6};
  if (now - m.biz > 13e3 && !slow && !sp) {
    const own = {coin: 1, coffee: 1, watch: 1, tie: .8, chin: c ? 1.4 : .8, think: c ? 1 : .5, loupe: 1, photo: .8, read: c ? 1.4 : .8, hat: .7, groove: nxMfPlays() ? 1.8 : 0};
    for (const n in own) W[n] = own[n] * 2.4 * Math.max(0, Math.min(1, (ago(n) - 5e4) / 5e4));
  }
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
  if (nxMf.id && !/2g|3g/.test((navigator.connection || {}).effectiveType || "")) m.pf = setTimeout(() => nxMf.on && [...new Set([nxMnGes("clk_late"), nxMnGes("clk_early"), ...V.t.slice(0, 2)])].filter(Boolean).reduce((p, n) => p.then(() => nxMnGet(n)).catch(() => {}), Promise.resolve()), 3000);
}
function nxMnOff() { nxMn.on = false; nxMn.q = []; nxMnSet(); }
// she is about to say something (key of the line, its recording, what says it). A recording that has its clip: only the clip of those words. When she does something with her hands
// first, the clip starts now and the voice comes in at its instant: true = go() will be called then. Any other line: its gesture, and the words at once
function nxMnSay(key, url, go) {
  const m = nxMn, V = nxMnV();
  m.q = []; m.exact = ""; clearInterval(m.cue); m.after = nxMnAfter[key] || /_open$/.test(key);          // after the rules of a scene, her eyes go to it
  if (!m.on || !m.how || !V) return;
  const h = url && nxDvMVoiceOn() && (url.match(/([0-9a-f]{8})\./) || [])[1], x = h && V.s[h] || (key === "back" ? "doze" : ""), e = x === "point" ? "point_" + nxMnSide() : x;
  if (e && V.c[e]) {
    m.exact = e;
    const o = V.c[e].o, awake = e === "doze" && m.name === "doze";
    if (o < .3) return void nxMnGet(e).catch(() => {});
    url && fetch(url).catch(() => {});                              // (kept by the browser: the voice will be there in time)
    const t0 = performance.now(), end = () => { clearInterval(m.cue); go(); };
    if (e === "doze" && !awake) { m.exact = ""; return; }
    awake || nxMnPlay(e, 0);
    m.cue = setInterval(() => { const l = m.L[m.f], on = l.name === e && !l.want; if (on ? l.v.currentTime >= o - .05 : performance.now() - t0 > 1800) { if (!on) m.exact = ""; end(); } else if (performance.now() - t0 > 1800 + o * 1000) end(); }, 25);
    return true;
  }
  const g = nxMnGes(key);
  g && nxMnPlay(g, 0);
  g && nxMf.id && setTimeout(() => { const n = nxMf.on && nxMnGes(key); n && nxMnGet(n).catch(() => {}); }, 2500);          // the next answer of this kind
  m.ges = g ? performance.now() : 0;
}
// something she does without a word (the music goes on, a link was copied)
function nxMnDo(n) {
  const m = nxMn, V = nxMnV();
  if (!m.on || !m.how || !V || !V.c[n]) return;
  NXDVM.sp || nxMf.due ? m.q.push(n) : nxMnPlay(n, 0);
}
// her voice (or the words on the paper) begins and ends: NXDVM.on, called by nxDvMSay
function nxMnVoice(on) {
  const m = nxMn, sp = NXDVM.sp, V = nxMnV();
  if (!m.on || !m.how || !V || !m.name && !m.run) return;
  if (on) {
    sp.go = 1;
    if (m.exact) return V.c[m.exact].o >= .3 ? void 0 : nxMnPlay(m.exact, 0, V.c[m.exact].o + .06);
    if (!m.ges || performance.now() - m.ges > 4000) nxMnPlay(nxMnPick(), 0);
    m.ges = 0;
  } else if (V.t.includes(m.name) || m.L.some(l => l.want && V.t.includes(l.name))) {
    const c = m.L[m.f].v;
    if (m.exact && c.duration - c.currentTime < .9) return;          // her own words: the clip ends by itself
    nxMnPlay(nxMnPick(), 0);
  }
}
const nxMnDbg = self.nxMnDbg = f => f ? f(nxMn) : ({how: nxMn.how, codec: nxMn.codec, name: nxMn.name, asleep: nxMn.asleep, exact: nxMn.exact, on: nxMn.on, seen: nxMn.seen, mix: nxMn.mix, q: nxMn.q, pre: nxMn.pre, got: [...nxMn.blob.keys()], t: nxMn.L.map(l => [l.name, +l.v.currentTime.toFixed(2), l.v.paused])});
