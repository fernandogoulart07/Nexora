// ---- Mandy at her desk (24/12/2026, the owner: "agora voce vai aprimorar as animacoes da mandy de dentro do mandy files no site, otimize melhore e etc"):
// the Mandy of the films, in short clips made in out/mandy-site. Every clip leaves from one and the same pose and comes back to it without speed, so one follows the
// other with no cut and nothing between them. When the visitor does something she does not finish what she was doing: the answer comes in over .2 s, inside the shader.
//   one canvas, two small videos (colour on top, transparency below), drawn only when there is a new picture; stopped when she is not on the screen, the tab is
//   hidden or a film is on. Without a graphics card (WebGL drawn by the processor): the same clips as plain transparent video, smaller, 15 a second.
//   "Reduce motion", saving data, or a browser that can do neither: the still picture, as always.
// What she does: a line of hers is said with the mouth moving, by the sound of the recording (mandy_files_lips.js), over a gesture or over one of the ways she has of talking. Between
// lines she waits, looks at what the visitor is doing, and has a life of her own: coffee, a coin, the time, the collar of her coat, a photograph (25/12/2026, the owner: "ela tem poucas
// animacoes, precisamos deixar ela mais completa"). Nobody there for a while: she nods off, and wakes when the visitor comes back.
const nxMn = {box: null, L: [], f: 0, mix: 1, name: "", q: [], pre: null, on: false, seen: true, bad: null, blob: new Map(), last: {loupe: -3e4}, bag: [], ptr: null, io: null, talk: 0, act: 0, biz: 0, gap: 6e3};
// what goes with each line: one of these, the one she has not done for longest ("point" = to the side of the board; "groove" only with the music on)
const nxMnNo = "no wag sigh", nxMnYes = "yes snap wink";
const nxMnKey = {hello: "brim hat groove", again: "brim hat", sus_look: "loupe", show: "point", mus: "groove", won: "clap laugh", badge: "clap brim", closed: "hat brim", peek: "hush whisper", hint: "point think", poke: "wow laugh wag", taste: "wink",  still: "think", arc: "read", seen: "sigh", cleared: "wink yes",
  boss_open: "loupe photo", spr_open: "loupe", twin_open: "photo loupe", ser_open: "read", sec_open: "read", cup_open: "think", sus_open: "tie", whl_open: "groove", ser_all: "sigh no", bread_none: "sigh no",
  clk_early: nxMnYes, spr_found: nxMnYes, sec_match: nxMnYes, whl_ok: nxMnYes, cup_ok: nxMnYes, duel_win: nxMnYes, twin_found: nxMnYes, bread_left: nxMnYes};
for (const k of ["clk_late", "ser_mid", "spr_miss", "sec_wrong", "sus_no", "cup_miss", "duel_lose", "twin_miss", "bread_miss"]) nxMnKey[k] = nxMnNo;
const nxMnAfter = {clk_open: "watch", clk_run: "watch", bread_open: "coffee"};            // once the line is over
// (chin: the hand is before her mouth for almost three seconds, so it is only for when she says nothing)
// the small noises of her hands: [second of the clip, noise, how loud]
const nxMnFx = {snap: [[.97, "snap", 1]], clap: [[1, "clap", .8], [1.5, "clap", .9], [2, "clap", 1]], coin: [[1, "coin", 1], [1.93, "catch", 1]], coffee: [[3.25, "cup", 1]], watch: [[1.1, "tick", 1], [1.6, "tick", .8], [2.1, "tick", 1]], photo: [[2.02, "flap", 1]], tie: [[1.34, "flap", .5], [1.90, "flap", .35]]};
const nxMnSide = () => { const a = nxMn.box.getBoundingClientRect(), g = document.querySelector("#nxmf .nxmf-board,#nxmf .nxmf-desk"), r = g && g.getBoundingClientRect(), p = nxMn.ptr && performance.now() - nxMn.ptr.t < 5000 && nxMn.ptr, c = a.left + a.width / 2;
  return (p ? p.x : r ? r.left + r.width / 2 : c + 1) < c ? "l" : "r"; };
function nxMnGes(key) {
  const V = nxMnV().c, L = (nxMnKey[key] || "").split(" ").map(n => n === "point" ? "point_" + nxMnSide() : n).filter(n => V[n] && (n !== "groove" || nxMfPlays()) && !(n === "loupe" && nxMn.last.loupe > performance.now() - 2e4));
  const old = n => nxMn.last[n] ??= -1e9 - Math.random() * 1e6;      // never done yet: in an order of its own at each visit
  return L.length ? L.reduce((a, b) => old(b) < old(a) ? b : a) : "";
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
// The room round her (25/12/2026, the owner: "coloque efeitos visuais para ficar menos artificial"): the canvas is wider than she is, and what makes her belong to the room is drawn in the
// same pass, with no layer more on the page: the light of the blinds hanging in the air, smoke behind and in front of her, dust in the beam, her shadow on the wall, a haze behind the hat
// that eats into her outline, the soft glow of the bright parts, and the lamp that is never quite still.
// The light has a body of its own (the last line: never more colour than alpha). Some graphics cards throw away what is wholly transparent, light and all: the beam was left only where
// her shadow gave it a little alpha, and the visitor saw a pale, jagged cut-out behind her (25/12/2026, the owner: "ela esta com a sombra bugada e pixelada").
const nxMnPad = [.36, .22, .34, .30];                         // room at her left, top, right, below (parts of her own box): the same numbers are in mandy_files.css
const nxMnFig = "uniform sampler2D a,b;uniform float k;vec4 one(sampler2D x,vec2 p){float al=clamp((texture2D(x,vec2(p.x,.5+clamp(p.y,.002,.998)*.5)).r-.012)/.976,0.,1.);" +
  "return vec4(min(texture2D(x,vec2(p.x,clamp(p.y,.002,.998)*.5)).rgb,vec3(al)),al);}vec4 fig(vec2 p){return k<=0.?one(a,p):k>=1.?one(b,p):mix(one(a,p),one(b,p),k);}";
const nxMnAir = nxMlGl + `uniform sampler2D s,n;uniform float t,fl;uniform vec4 pd;
float hs(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*4375.85);}
vec4 sf(vec2 p){return texture2D(s,vec2(p.x,1.-p.y));}
float fog(vec2 p){float q=texture2D(n,p*vec2(.23,.31)+vec2(t*.0045,t*.0085)).r,r=texture2D(n,p*vec2(.41,.56)+vec2(q*.16-t*.007,t*.014)).r;return smoothstep(.62,1.42,q+r);}
float mote(vec2 p,float z,float v){vec2 g=p*z+vec2(sin(t*.13*v)*.5+t*.03*v,-t*.055*v),i=floor(g);float h=hs(i);vec2 f=fract(g)-.5-(vec2(hs(i+3.7),hs(i+9.1))-.5)*.7;return step(.66,h)*smoothstep(.075,0.,length(f))*(.45+.55*sin(t*(.5+h)+h*44.));}
void main(){
  vec2 p=u*(1.+pd.xy+pd.zw)-pd.xy,q=vec2(p.x*1.043,p.y);
  vec4 f=p.x<0.||p.x>1.||p.y<0.||p.y>1.?vec4(0.):her(p),g=sf(p);
  float w=smoothstep(0.,.20,u.x)*smoothstep(0.,.24,1.-u.x)*smoothstep(0.,.16,u.y)*smoothstep(0.,.22,1.-u.y),m=fog(q),m2=fog(q*1.35+vec2(3.1,1.7));
  vec2 d=q-vec2(-.95,-.62);float an=atan(d.y,d.x),r=length(d),st=smoothstep(-.55,.95,sin(an*74.+sin(an*19.)*.7)),be=st*smoothstep(.26,.56,an)*smoothstep(1.14,.80,an)*exp(-r*.70);
  vec3 warm=vec3(1.,.63,.28),sm=vec3(.86,.62,.38);
  float ha=exp(-dot(q-vec2(.50,.36),(q-vec2(.50,.36))*vec2(5.2,4.6)));
  vec3 bk=warm*(ha*(.085+.10*m)+be*(.035+.33*m*m))+sm*m*.075;
  float sh=.62*sf(p-vec2(.075,.035)).a;
  vec3 c=bk*(1.-.55*sh)*w;float al=sh*w*.8;
  float ed=f.a*(1.-smoothstep(.30,.92,g.a));
  vec3 fc=f.rgb*fl+ed*(bk*.9+warm*.05);
  c=c*(1.-f.a)+fc;al=al*(1.-f.a)+f.a;
  float lo=smoothstep(.56,1.04,p.y),fr=(m2*.75+.30)*lo;
  c=c*(1.-.50*fr*w)+(sm*(.17*fr)+warm*be*(.03+.10*m2)*(.35+.65*lo))*w;al=al*(1.-.12*fr*w);
  c+=max(g.rgb-.05,0.)*vec3(.17,.12,.08)*w;
  float du=mote(q,7.,1.)*.50+mote(q+5.3,13.,1.6)*.30;c+=warm*du*(.10+2.2*be+.30*ha)*w;
  c+=(hs(u*917.+fract(t*7.3))-.5)*.020*al;
  c=max(c,0.);al=clamp(max(al,max(c.r,max(c.g,c.b))),0.,1.);gl_FragColor=vec4(c,al);}`;
function nxMnGl(cv, force) {
  const gl = cv.getContext("webgl", {alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, powerPreference: "low-power"});
  if (!gl) return null;
  let n = gl.getParameter(gl.RENDERER) || "";
  const x = gl.getExtension("WEBGL_debug_renderer_info");
  if (x) n = gl.getParameter(x.UNMASKED_RENDERER_WEBGL) || n;
  if (!force && /swiftshader|llvmpipe|softpipe|software|basic render/i.test(n)) return null;
  const hi = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT), pre = `precision ${hi && hi.precision ? "highp" : "mediump"} float;varying vec2 u;`;
  const make = f => { const p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, "attribute vec2 p;varying vec2 u;void main(){u=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}"], [gl.FRAGMENT_SHADER, pre + f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); gl.attachShader(p, o); }
    gl.bindAttribLocation(p, 0, "p"); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return null;
    gl.useProgram(p); for (const [n, i] of Object.entries({a: 0, b: 1, s: 2, n: 3, l: 4})) { const l = gl.getUniformLocation(p, n); l && gl.uniform1i(l, i); }
    return {p, u: n => gl.getUniformLocation(p, n)}; };
  // her in small, twice softened: for the shadow, the glow and the light that comes round her outline
  const P1 = make(nxMnFig + "void main(){vec4 c=vec4(0.);for(int i=0;i<4;i++)c+=fig(u+(vec2(mod(float(i),2.),floor(float(i)*.5))-.5)*vec2(.004,.0042));gl_FragColor=c*.25;}"),
    P2 = make("uniform sampler2D s;uniform vec2 d;void main(){vec2 q=vec2(u.x,1.-u.y);vec4 c=texture2D(s,q)*.16;c+=(texture2D(s,q+d)+texture2D(s,q-d))*.15;c+=(texture2D(s,q+d*2.)+texture2D(s,q-d*2.))*.12;c+=(texture2D(s,q+d*3.)+texture2D(s,q-d*3.))*.085;c+=(texture2D(s,q+d*4.)+texture2D(s,q-d*4.))*.065;gl_FragColor=c;}"),
    LM = (nxMlD() || {m: [.5, .5, .4, .4]}).m, P3 = make(nxMnFig + nxMnAir.replace(/L(MX|MY|RX|RY)\b/g, q => LM[["LMX", "LMY", "LRX", "LRY"].indexOf(q)].toFixed(4)));
  if (!P1 || !P2 || !P3) return null;
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const tex = (i, w) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t);
    [[gl.TEXTURE_WRAP_S, w], [gl.TEXTURE_WRAP_T, w], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(([a, b]) => gl.texParameteri(gl.TEXTURE_2D, a, b)); return t; }, E = gl.CLAMP_TO_EDGE;
  const T = [tex(0, E), tex(1, E)], SW = 120, SH = 116, S = [0, 1].map(() => { const t = tex(2, E), f = gl.createFramebuffer(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, SW, SH, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return {t, f}; });
  T.forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3)); });
  // the smoke: one small cloud whose sides meet, made here
  const N = 256, C = new Uint8Array(N * N), G = [4, 8, 16, 32, 64].map(q => { let z = q * 7919; const g = new Float32Array(q * q); for (let i = 0; i < g.length; i++) { z = z * 16807 % 2147483647; g[i] = z / 2147483647; } return [q, g]; });
  for (let y = 0, o = 0; y < N; y++) for (let x = 0; x < N; x++, o++) { let v = 0, a = .5; for (const [q, g] of G) { const X = x * q / N, Y = y * q / N, i = X | 0, j = Y | 0, e = X - i, f = Y - j, h = e * e * (3 - 2 * e), l = f * f * (3 - 2 * f), i1 = (i + 1) % q, j1 = (j + 1) % q * q, j0 = j * q; v += a * ((g[j0 + i] * (1 - h) + g[j0 + i1] * h) * (1 - l) + (g[j1 + i] * (1 - h) + g[j1 + i1] * h) * l); a *= .52; } C[o] = Math.max(0, Math.min(255, (v - .22) / .56 * 255)); }
  tex(3, gl.REPEAT); gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, N, N, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, C);
  const k1 = P1.u("k"), d2 = P2.u("d"), U = {k: P3.u("k"), t: P3.u("t"), fl: P3.u("fl")}, pass = (P, F, w, h) => { gl.useProgram(P.p); gl.bindFramebuffer(gl.FRAMEBUFFER, F); gl.viewport(0, 0, w, h); };
  gl.useProgram(P3.p); gl.uniform4f(P3.u("pd"), ...nxMnPad);
  const put = () => gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4), of = (i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); };
  // the sheet with the shapes of her mouth: brought to the card once, when it is there
  const UL = {}, ul = (n, v) => { const l = UL[n] ??= P3.u(n); l && gl["uniform" + v.length + "f"](l, ...v); };
  let sheet = 0;
  const lips = (now) => {
    const L = nxMlD(), s = nxMlNow(now), z = [0, 0, 0, 0], q = i => [i % L.c, Math.floor(i / L.c)];
    if (s && !sheet) { tex(4, E); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, nxMl.im); sheet = 1; ul("ls", [1 / L.c, 1 / Math.ceil(L.n / L.c)]); }
    [["ra0", "ra1", "ga", "ha"], ["rb0", "rb1", "gb", "hb"]].forEach((n, i) => { const l = nxMn.L[i], u = s && l && l.name && nxMlUni(l.name, l.at || 0, s.k); u && (ul(n[0], u.r0), ul(n[1], u.r1), ul(n[3], u.h)); ul(n[2], u ? u.g : z); });
    s && (ul("lc", [...q(s.i), ...q(s.j)]), ul("lf", [s.f]));
  };
  // mix: 0 = the first video, 1 = the second; s: seconds
  const draw = (mix, s) => {
    pass(P1, S[0].f, SW, SH); of(2, null); gl.uniform1f(k1, mix); put();
    pass(P2, S[1].f, SW, SH); of(2, S[0].t); gl.uniform2f(d2, 1.25 / SW, 0); put();
    pass(P2, S[0].f, SW, SH); of(2, S[1].t); gl.uniform2f(d2, 0, 1.25 / SH); put();
    pass(P3, null, cv.width, cv.height); of(2, S[0].t);
    lips(s * 1000);
    gl.uniform1f(U.k, mix); gl.uniform1f(U.t, s % 3600); gl.uniform1f(U.fl, 1 + .012 * Math.sin(s * 7.1) + .010 * Math.sin(s * 2.3 + 1.7 * Math.sin(s * .9)));
    put();
  };
  draw(0, 0);                                               // the first drawing is the slow one (the card builds its programs): here, before anything moves
  return {gl, T, draw};
}
// it cannot be shown after all (the browser refused to play, the card was lost): the still picture comes back
function nxMnOut() {
  nxMn.how = "";
  document.getElementById("nxmf").classList.add("flat");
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
      if (v.requestVideoFrameCallback) { const f = (_, d) => { l.at = d.mediaTime; nxMnUp(l); v.requestVideoFrameCallback(f); }; v.requestVideoFrameCallback(f); }
      else { let t = -1; const f = () => { if (!v.paused && v.currentTime !== t) { t = l.at = v.currentTime; nxMnUp(l); } nxMf.on && requestAnimationFrame(f); }; l.loop = () => requestAnimationFrame(f); }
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
  const m = nxMn, {gl, T} = m.g;
  if (m.how !== "gl" || !l.name) return;
  l.i === m.f && !l.want && nxMnBeat(l);
  if (l.want) { l.want = 0; m.f = l.i; m.mix = m.name ? l.cut ? 1 : 0 : 1; m.t = performance.now(); nxMnShow(l); }
  gl.activeTexture(gl.TEXTURE0 + l.i);
  gl.bindTexture(gl.TEXTURE_2D, T[l.i]);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, l.v);
  if (m.mix < 1) {
    m.mix = Math.min(1, (performance.now() - m.t) / 200);
    if (m.mix >= 1) m.L[1 - m.f].v.pause();
  } else if (l.i !== m.f) return;
  const x = m.mix * m.mix * (3 - 2 * m.mix);
  m.g.draw(m.f ? x : 1 - x, performance.now() / 1000);
}
// where the clip on the screen is: the noises of her hands, and the moment she is fast asleep (the clip waits there)
function nxMnBeat(l) {
  const m = nxMn, t = l.v.currentTime;
  for (const [i, [at, k, v]] of (nxMnFx[l.name.replace(/_v$/, "")] || []).entries()) if (t >= at && l.fx <= i) { l.fx = i + 1; t < at + .3 && nxMnV().c[l.name] && nxMfFx(k, v); }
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
  nxMn.last[l.name] = nxMn.last[l.name.replace(/_v$/, "")] = performance.now();
  if (!/^(idle|look)/.test(l.name)) { nxMn.biz = performance.now() + nxMnV().c[l.name].d * 1000; nxMn.gap = 3500 + Math.random() * 5500; }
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
// she talks: one of the general clips, each in its turn
function nxMnTalk() {
  const m = nxMn;
  if (!m.bag.length) m.bag = nxMnV().t.filter(n => n !== m.talkLast).sort(() => Math.random() - .5);
  return m.talkLast = m.bag.pop();
}
// what comes after this clip: what was asked for, her line, or the wait
function nxMnPick() {
  const m = nxMn, V = nxMnV().c, now = performance.now(), sp = NXDVM.sp, ago = n => now - (m.last[n] ?? -1e9), l = m.L[m.f], left = V[l.name] ? Math.max(0, V[l.name].d - l.v.currentTime) * 1000 : 0;      // left: until what is chosen here begins
  if (m.q.length) return m.q.shift();
  if (sp && !sp.done && sp.go && sp.dur - (now - sp.t0) / 1000 > 1.1) return nxMnTalk();
  // the wait: she looks at what the visitor is touching, or at the board; every ten seconds or so, something of her own
  const side = "look_" + nxMnSide(), p = m.ptr && now - m.ptr.t < 5000, a = m.after;
  if (a) { m.after = 0; return V[a] ? a : side; }
  if (V.doze && !sp && now - m.act > 8e4 && ago("doze") > 24e4) return "doze";
  const c = nxMf.id, slow = /2g|3g/.test((navigator.connection || {}).effectiveType || ""), W = {idle1: 3, idle2: 2, idle3: 2, [side]: p ? 5 : c ? 3 : 1.6};
  if (now + left - m.biz > m.gap && !slow && !sp) {
    const own = {coin: 1, coffee: 1, watch: 1, tie: .8, chin: c ? 1.4 : .8, think: c ? 1 : .5, read: c ? 1.4 : .8, hat: .7, loupe: c ? 1.2 : .6, photo: c ? 1 : .6, groove: nxMfPlays() ? .8 : 0};      // only clips in which her mouth is shut (nxMnTalks)
    for (const n in own) W[n] = own[n] * 4 * Math.max(0, Math.min(1, (ago(n) - 5e4) / 5e4));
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
  nxMlLoad();
  if (m.how === "gl") {
    const h0 = Math.min(V.h, document.querySelector(".lite") ? 380 : 1e4, Math.max(120, Math.ceil((m.box.clientHeight || V.h) * Math.min(devicePixelRatio || 1, 2)))), [l, t, r, b] = nxMnPad, h = Math.round(h0 * (1 + t + b)), w = Math.round(h0 * V.w / V.h * (1 + l + r));
    if (m.cv.height !== h) { m.cv.height = h; m.cv.width = w; m.name && nxMnUp(m.L[m.f]); }
  }
  m.on = true;
  m.name ? (a.classList.add("live"), nxMnSet()) : m.run || nxMnPlay("idle1", 1);
  clearTimeout(m.pf);                                       // the answers of a scene have to be there at once
  if (nxMf.id && !/2g|3g/.test((navigator.connection || {}).effectiveType || "")) m.pf = setTimeout(() => nxMf.on && [...new Set([nxMnGes("clk_late"), nxMnGes("clk_early"), ...V.t.slice(0, 2)])].filter(Boolean).reduce((p, n) => p.then(() => nxMnGet(n)).catch(() => {}), Promise.resolve()), 3000);
}
function nxMnOff() { nxMn.on = false; nxMn.q = []; nxMnSet(); }
// she is about to say something (key of the line, its recording, what says it): with a gesture when the line has one. If her hand, or a cup, is before her mouth at first, the voice waits for it:
// true = go() will be called then
function nxMnSay(key, url, go) {
  const m = nxMn, V = nxMnV();
  m.q = []; clearInterval(m.cue); m.after = nxMnAfter[key] || /_open$/.test(key);          // after the rules of a scene, her eyes go to it
  if (!m.on || !m.how || !V) return;
  const L = nxMlD(), h = url && nxDvMVoiceOn() && (url.match(/([0-9a-f]{8})\./) || [])[1], up = key === "back" && m.name === "doze", g = up ? "doze" : nxMnGes(key);
  m.words = h && L && L.s[h] || "";
  m.ges = g ? performance.now() : 0;
  if (!g) return;
  up || nxMnPlay(g, 0);
  nxMf.id && setTimeout(() => { const n = nxMf.on && nxMnGes(key); n && nxMnGet(n).catch(() => {}); }, 2500);          // the next answer of this kind
  const o = Math.max(0, ...(V.c[g].b || []).map(x => x[1]));
  if (!o) return;
  url && fetch(url).catch(() => {});                              // (kept by the browser: the voice will be there in time)
  const t0 = performance.now();
  m.cue = setInterval(() => { const l = m.L[m.f], on = l.name === g && !l.want, t = performance.now() - t0; if (on ? l.v.currentTime >= o - .08 : t > 1800) { clearInterval(m.cue); go(); } else if (t > 2500 + o * 1000) { clearInterval(m.cue); go(); } }, 25);
  return true;
}
// something she does without a word (the music goes on, a link was copied)
function nxMnDo(n) {
  const m = nxMn, V = nxMnV();
  if (!m.on || !m.how || !V || !V.c[n]) return;
  NXDVM.sp || nxMf.due ? m.q.push(n) : nxMnPlay(n, 0);
}
// her voice (or the words on the paper) begins and ends: NXDVM.act, called by nxDvMSay. The mouth: mandy_files_lips.js
function nxMnVoice(on) {
  const m = nxMn, sp = NXDVM.sp, V = nxMnV();
  if (!m.on || !m.how || !V || !m.name && !m.run) return;
  if (!on) { nxMlEnd(); return void (V.t.includes(m.name) && m.L[m.f].v.duration - m.L[m.f].v.currentTime > 1.2 && nxMnPlay(nxMnPick(), 0)); }
  sp.go = 1;
  nxMlSay(sp.talking ? m.words : "");
  if (!m.ges || performance.now() - m.ges > 6000) nxMnPlay(nxMnTalk(), 0);
  m.ges = 0;
  m.how === "plain" && nxMlPlain();
}
const nxMnDbg = self.nxMnDbg = f => f ? f(nxMn) : ({how: nxMn.how, codec: nxMn.codec, name: nxMn.name, asleep: nxMn.asleep, on: nxMn.on, seen: nxMn.seen, mix: nxMn.mix, q: nxMn.q, lips: (s => s && [s.i, +s.k.toFixed(2)])(nxMlNow(performance.now())), pre: nxMn.pre, got: [...nxMn.blob.keys()], t: nxMn.L.map(l => [l.name, +l.v.currentTime.toFixed(2), l.v.paused])});
