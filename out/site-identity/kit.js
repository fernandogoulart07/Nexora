// KIT DA IDENTIDADE DO SITE (23/12/2026): o palco azul da NEXORA em 3D, para qualquer vídeo do site. Ver IDENTIDADE.md.
// Tudo é função do tempo (nada guarda estado entre quadros), então os pedaços podem ser gravados em paralelo.
// Luz em HDR → reflexo no chão → brilho → risco anamórfico → aberração → grão. Precisa de lib/three.js.
(() => {
const T = THREE, W = 1920, H = 1080, K = window.KIT = {W, H};
const cl = K.cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = K.sg = (t, a, b) => cl((t - a) / (b - a)), mix = K.mix = (a, b, k) => a + (b - a) * k;
K.out = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k); K.io = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; K.in = k => k * k * k;
K.back = k => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2); K.hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// cores do site
const C = K.C = {bg: '#03050d', cob: '#2445ff', cob2: '#4f6dff', ice: '#a8b9ff', silver: '#c8d0e0', ink: '#eef2ff', gold: '#ffd8ac', green: '#3ddc97', red: '#ff4a60'};
const V3 = (x, y, z) => new T.Vector3(x, y, z);
const NOISE = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}`;
K.NOISE = NOISE;
const R = K.R = new T.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true});
R.setPixelRatio(1); R.setSize(W, H, false); R.autoClear = false; R.outputColorSpace = T.LinearSRGBColorSpace; 
const rt = (w, h, s = 0) => new T.WebGLRenderTarget(w, h, {type: T.HalfFloatType, samples: s, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: !!s});
const main = rt(W, H, 4), refl = rt(W / 2, H / 2, 1), acc = rt(W, H), LV = [1, 2, 3, 4, 5, 6].map(i => [rt(W >> i, H >> i), rt(W >> i, H >> i)]);
const scene = K.scene = new T.Scene(), cam = K.cam = new T.PerspectiveCamera(38, W / H, .1, 400);
const shader = K.shader = (vs, fs, u = {}, o = {}) => new T.ShaderMaterial({vertexShader: vs, fragmentShader: NOISE + fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, {value: v}])), transparent: true, depthWrite: false, ...o});
const VS = 'varying vec2 vU;varying vec3 vW;void main(){vU=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}'; K.VS = VS;
const ADD = K.ADD = {blending: T.AdditiveBlending};

// ---------- texto: máscara em canvas → placa em 3D com corpo (várias fatias) e metal na frente
const texs = {};
K.text = (s, o = {}) => { const key = s + JSON.stringify(o); if (texs[key]) return texs[key];
  const px = o.px || 300, c = document.createElement('canvas'), x = c.getContext('2d'), f = `${o.w || 800} ${px}px ${o.font || 'BC'}`, ls = (o.ls || 0) * px; x.font = f; x.letterSpacing = ls + 'px';
  const lines = s.split('\n'), w = Math.max(...lines.map(l => x.measureText(l).width - ls)), pad = px * .14, lh = px * (o.lh || .92); c.width = Math.ceil(w + pad * 2); c.height = Math.ceil(px * .8 + lh * (lines.length - 1) + pad * 2);
  x.font = f; x.letterSpacing = ls + 'px'; x.fillStyle = '#fff'; x.textBaseline = 'alphabetic';
  lines.forEach((l, i) => { const lw = x.measureText(l).width - ls; x.fillText(l, o.al === 'l' ? pad : (c.width - lw) / 2, pad + px * .75 + i * lh); });
  const t = new T.CanvasTexture(c); t.anisotropy = 8; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; return texs[key] = {t, a: c.width / c.height, h: c.height / px}; };
const TFS = `varying vec2 vU;varying vec3 vW;uniform sampler2D m;uniform vec3 col;uniform float op,side,shine,burn,t,glow;
void main(){float a=texture2D(m,vU).a;if(a<.004)discard;float ed=0.;
 if(burn>0.){float n=fbm(vW.xy*1.1)*.62+fbm(vW.xy*4.3+9.)*.24+vU.y*.42,th=burn*1.5-.12;float k=smoothstep(th-.01,th+.01,n);ed=smoothstep(th+.13,th,n)*k;a*=k;if(a<.004)discard;}
 vec3 c;if(side>.5)c=col*(.05+.13*side*0.+.10*vU.y);else{
  float b=smoothstep(.0,1.,vU.y),ban=.5+.5*sin(vW.x*.55+vW.y*.35-shine*6.283);c=col*mix(vec3(.10,.17,.62),vec3(1.02),smoothstep(.10,.78,b+.12*ban-.06))*(.84+.26*ban);
  float s=vU.x+vU.y*.22-shine*1.7+.25;c+=vec3(.75,.85,1.25)*exp(-s*s*190.)*1.5;
  float up=texture2D(m,vU+vec2(0.,.012)).a;c+=vec3(.6,.72,1.2)*(1.-up)*.7;}
 c=c*(1.+glow)+vec3(.22,.42,1.6)*ed*4.5+vec3(.9,1.,1.3)*pow(ed,4.)*3.;gl_FragColor=vec4(c,a*op);}`;
K.title = (s, o = {}) => { // o.h = altura da letra em metros
  const g = new T.Group(), tx = K.text(s, o), h = (o.h || 1) * tx.h, geo = new T.PlaneGeometry(h * tx.a, h), N = o.deep === 0 ? 0 : 12, D = (o.deep || .16) * (o.h || 1), mats = [];
  for (let i = N; i >= 0; i--) { const f = i === 0, m = shader(VS, TFS, {m: tx.t, col: new T.Color(f ? o.col || C.ink : o.body || C.cob), op: 1, side: f ? 0 : 1, shine: 0, burn: 0, t: 0, glow: 0}); if (o.on) m.depthTest = false; const q = new T.Mesh(geo, m); q.position.z = f ? 0 : -D * i / N; q.renderOrder = (o.ord || 20) + (N - i) * .01; g.add(q); mats.push(m); }
  g.set = u => { for (const m of mats) for (const k in u) if (m.uniforms[k]) m.uniforms[k].value = u[k]; g.visible = !('op' in u) || u.op > .003; return g; }; g.w = h * tx.a; g.front = mats[mats.length - 1]; scene.add(g); g.visible = false; return g; };

// ---------- o palco: céu, horizonte, grade, anéis, feixe
const sky = new T.Mesh(new T.SphereGeometry(180, 32, 24), shader(VS, `varying vec3 vW;uniform float t,lit;uniform vec3 cp;uniform vec3 tint;void main(){vec3 d=normalize(vW-cp);float e=d.y;vec3 c=vec3(.0022,.0034,.0105)+tint*(.055*exp(-abs(e)*5.5)+.20*exp(-abs(e)*26.))*(.4+.6*exp(-pow(atan(d.x,-d.z)*1.15,2.)))*lit;
 float s=fbm(vec2(atan(d.x,-d.z)*3.+t*.02,e*5.-t*.012));c+=tint*.045*s*s*lit*exp(-abs(e)*2.);
 vec2 g=vec2(atan(d.x,-d.z),e)*90.;vec2 i=floor(g);float h=h21(i);vec2 f=fract(g)-.5-(vec2(h21(i+3.),h21(i+7.))-.5)*.7;if(e>.0)c+=vec3(.6,.72,1.)*step(.962,h)*exp(-dot(f,f)*90.)*(.5+.5*sin(t*1.5+h*400.))*smoothstep(.0,.2,e)*.7;gl_FragColor=vec4(c,1.);}`, {t: 0, lit: 1, cp: V3(0, 0, 0), tint: new T.Color(.16, .30, 1.25)}, {side: T.BackSide, transparent: false, depthTest: false}));
sky.renderOrder = -10; scene.add(sky);
const floor = K.floor = new T.Mesh(new T.PlaneGeometry(260, 260), shader(VS, `varying vec3 vW;uniform sampler2D rf;uniform float t,lit,ring,grid,wave,mir;uniform vec3 cp,rc,tint;
float ln(float x,float w){float f=abs(fract(x-.5)-.5)/fwidth(x);return 1.-min(f/w,1.);}
void main(){vec2 p=vW.xz;float d=length(vW-cp),fog=exp(-d*.030);vec2 q=gl_FragCoord.xy/vec2(1920.,1080.);
 float n=fbm(p*1.7)-.47,n2=vn(p*9.)-.5;vec2 o=vec2(n*.006+n2*.0016,n*.012);vec3 r=vec3(0.);for(int i=-3;i<=3;i++)r+=texture2D(rf,vec2(q.x+o.x+float(i)*.0011,q.y+o.y+float(i)*.0042)).rgb;r/=7.;
 float fr=pow(1.-clamp(normalize(cp-vW).y,0.,1.),3.);vec3 c=vec3(.0016,.0026,.0085)+r*(.20+.62*fr)*mir;
 float g=max(ln(p.x*.5,1.3),ln(p.y*.5,1.3))*.55+max(ln(p.x*.1,1.6),ln(p.y*.1,1.6))*.5;c+=tint*g*grid*fog*.13*(.35+.9*exp(-length(p-rc.xz)*.07));
 float R=length(p-rc.xz);for(int i=0;i<3;i++){float a=2.1+float(i)*1.15;float w=fwidth(R)*1.3+.012;c+=vec3(.42,.56,1.5)*smoothstep(w,0.,abs(R-a))*ring*(i==0?1.3:.55);}
 c+=vec3(.20,.32,1.2)*exp(-R*R*.16)*ring*.22;if(wave>0.){float a=abs(R-wave);c+=vec3(.20,.36,1.9)*exp(-a*a*1.6)*1.3*smoothstep(0.,2.5,wave)*exp(-wave*.07)+vec3(.35,.5,1.5)*g*exp(-a*a*.12)*exp(-wave*.05)*1.6;}
 c=mix(vec3(.0022,.0034,.0105)+tint*.20*lit*exp(-0.),c,clamp(fog*1.9,0.,1.));gl_FragColor=vec4(c*mix(.15,1.,lit),1.);}`, {rf: refl.texture, t: 0, lit: 1, ring: 0, grid: 1, wave: 0, mir: 1, cp: V3(0, 0, 0), rc: V3(0, 0, 0), tint: new T.Color(.16, .30, 1.25)}, {transparent: false, depthWrite: true, extensions: {derivatives: true}}));
floor.rotation.x = -Math.PI / 2; floor.renderOrder = -9; scene.add(floor);
const cone = new T.CylinderGeometry(.35, 3.1, 11, 48, 1, true); cone.translate(0, 5.5, 0);
const beam = new T.Mesh(cone, shader('varying vec2 vU;varying vec3 vN,vP;void main(){vU=uv;vN=normalMatrix*normal;vec4 w=modelViewMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*w;}', 'varying vec2 vU;varying vec3 vN,vP;uniform float k,t;void main(){float f=abs(dot(normalize(vN),normalize(-vP)));float n=.65+.6*fbm(vec2(vU.x*9.+t*.06,vU.y*2.-t*.16));gl_FragColor=vec4(vec3(.20,.31,1.)*pow(f,2.4)*(.10+.9*vU.y*vU.y)*n*k,1.);}', {k: 0, t: 0}, {...ADD, side: T.DoubleSide})); beam.renderOrder = 3; scene.add(beam);
K.stage = (t, o = {}) => { const f = floor.material.uniforms, p = o.at || [0, 0]; f.ring.value = o.ring || 0; f.grid.value = o.grid === undefined ? 1 : o.grid; f.wave.value = o.wave || 0; f.lit.value = sky.material.uniforms.lit.value = o.lit === undefined ? 1 : o.lit; f.rc.value.set(p[0], 0, p[1]); f.mir.value = o.mir === undefined ? 1 : o.mir; beam.material.uniforms.k.value = o.beam || 0; beam.visible = !!o.beam; beam.position.set(p[0], 0, p[1]); for (const m of [sky, floor, beam]) m.material.uniforms.t.value = t; };

// ---------- esferas de vidro do mapa de bolhas, com ligações
K.bubbles = (list, links = []) => { // [x,y,z,r,cor]
  const m = new T.InstancedMesh(new T.SphereGeometry(1, 28, 20), shader(`attribute vec3 ic;attribute float is;varying vec3 vN,vP,vC;varying float vF;uniform float t,zm;void main(){vec4 w=instanceMatrix*vec4(position*step(instanceMatrix[3][2],zm),1.);w.y+=sin(t*.8+is*40.)*.09;vC=ic;vN=normalize(normalMatrix*normal);vec4 v=modelViewMatrix*w;vP=v.xyz;vF=exp(v.z*.028);gl_Position=projectionMatrix*v;}`, `varying vec3 vN,vP,vC;varying float vF;uniform float op;void main(){vec3 N=normalize(vN),V=normalize(-vP),L=normalize(vec3(-.5,.75,.6));float f=1.-max(dot(N,V),0.),d=max(dot(N,L),0.),s=pow(max(dot(reflect(-L,N),V),0.),60.);vec3 c=vC*(.05+.62*d*d)+vC*pow(f,3.)*1.5+vec3(.8,.9,1.2)*s*1.3+vC*.35*pow(max(dot(N,normalize(vec3(.4,-.8,.4))),0.),3.);gl_FragColor=vec4(c*vF*op,1.);}`, {t: 0, op: 1, zm: 99}, {transparent: false, depthWrite: true}), list.length);
  const M = new T.Matrix4(), ic = [], is = []; list.forEach((b, i) => { M.makeScale(b[3], b[3], b[3]).setPosition(b[0], b[1], b[2]); m.setMatrixAt(i, M); const c = new T.Color(b[4]); ic.push(c.r, c.g, c.b); is.push(K.hash(i + 5)); });
  m.geometry.setAttribute('ic', new T.InstancedBufferAttribute(new Float32Array(ic), 3)); m.geometry.setAttribute('is', new T.InstancedBufferAttribute(new Float32Array(is), 1)); m.frustumCulled = false;
  const g = new T.Group(); g.add(m); const pt = links.flatMap(([a, b]) => [...list[a].slice(0, 3), ...list[b].slice(0, 3)]), lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(pt, 3)); const lm = shader(VS, 'varying vec3 vW;uniform float op,zm;void main(){if(vW.z>zm)discard;gl_FragColor=vec4(vec3(.03,.07,.42)*op,1.);}', {op: 1, zm: 99}, ADD); g.add(new T.LineSegments(lg, lm));
  g.set = (t, op = 1, zm = 99) => { lm.uniforms.zm.value = m.material.uniforms.zm.value = zm; m.material.uniforms.t.value = t; m.material.uniforms.op.value = op; lm.uniforms.op.value = op; g.visible = op > .003; }; g.visible = false; scene.add(g); return g; };

// ---------- placa com imagem (painel de HUD, Mandy)
K.panel = (w, h, draw, o = {}) => { const c = document.createElement('canvas'), q = o.q || 220; c.width = w * q; c.height = h * q; const x = c.getContext('2d'), tx = new T.CanvasTexture(c); tx.anisotropy = 8; tx.minFilter = T.LinearMipmapLinearFilter; tx.premultiplyAlpha = true;
  const m = new T.Mesh(new T.PlaneGeometry(w, h), shader(VS, 'varying vec2 vU;uniform sampler2D m;uniform float op,gain,sh;void main(){vec4 c=texture2D(m,vU);c.rgb=pow(c.rgb,vec3(1.8));float s=vU.x+vU.y*.35-sh*2.2+.4;c.rgb+=vec3(.35,.5,1.2)*exp(-s*s*60.)*.35*c.a;gl_FragColor=vec4(c.rgb*gain*op,c.a*op);}', {m: tx, op: 1, gain: 1, sh: 0}, {blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor})); m.renderOrder = o.ord || 12; m.visible = false; scene.add(m);
  m.set = (op, arg, gain = 1, sh = 0) => { m.visible = op > .003; if (!m.visible) return m; const u = m.material.uniforms; u.op.value = op; u.gain.value = gain; u.sh.value = sh; const key = JSON.stringify(arg); if (key !== m._k) { m._k = key; x.setTransform(q, 0, 0, q, 0, 0); x.clearRect(0, 0, w, h); draw(x, arg, w, h); tx.needsUpdate = true; } return m; }; return m; };
// A Mandy pré-renderizada do site (quadros em webp com transparência): cor original, recorte de luz azul de um lado e prata do outro
K.mandy = (dir, n, w, h, H0) => { const tx = new T.Texture(); tx.minFilter = T.LinearMipmapLinearFilter; tx.anisotropy = 8; tx.generateMipmaps = true; tx.premultiplyAlpha = true;
  const g = new T.PlaneGeometry(H0 * w / h, H0); g.translate(0, H0 / 2, 0); const m = new T.Mesh(g, shader(VS, `varying vec2 vU;uniform sampler2D m;uniform vec2 px;uniform float op,key;void main(){vec4 c=texture2D(m,vU);if(c.a<.01)discard;vec3 k=c.rgb/max(c.a,.01);k=pow(k,vec3(2.0))*1.65;float l=texture2D(m,vU+vec2(-9.,5.)*px).a,r=texture2D(m,vU+vec2(9.,6.)*px).a,l2=texture2D(m,vU+vec2(-3.5,2.)*px).a,r2=texture2D(m,vU+vec2(3.5,2.5)*px).a;
   float lum=dot(k,vec3(.3,.6,.1));k*=key*mix(.72,1.08,vU.y);k+=vec3(.16,.32,1.7)*((1.-l)*.8+(1.-l2)*.9)*(.35+lum*3.)+vec3(.75,.85,1.15)*((1.-r)*.35+(1.-r2)*.5)*(.25+lum*3.);gl_FragColor=vec4(k*c.a*op,c.a*op);}`, {m: tx, px: new T.Vector2(1 / w, 1 / h), op: 1, key: 1}, {blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor})); m.renderOrder = 14; m.visible = false; scene.add(m);
  m.set = async (op, f, key = 1) => { m.visible = op > .003; if (!m.visible) return; m.material.uniforms.op.value = op; m.material.uniforms.key.value = key; const i = Math.max(1, Math.min(n, Math.round(f) + 1)); if (m._i !== i) { const im = new Image(); im.src = `/mandy/${dir}/${String(i).padStart(3, '0')}.webp`; await im.decode(); tx.dispose(); tx.image = im; tx.needsUpdate = true; m._i = i; } }; return m; };
// faíscas: função pura do tempo
K.sparks = (n, seed, o) => { const g = new T.BufferGeometry(), a = new Float32Array(n * 4), b = new Float32Array(n * 3); for (let i = 0; i < n; i++) { for (let k = 0; k < 4; k++) a[i * 4 + k] = K.hash(i * 7.13 + k * 31.7 + seed); } g.setAttribute('position', new T.BufferAttribute(b, 3)); g.setAttribute('s', new T.BufferAttribute(a, 4));
  const m = new T.Points(g, shader(`attribute vec4 s;uniform float t,op,sz;varying float vA;${o.vs} void main(){float a;vec3 p=path(s,t,a);vec4 v=viewMatrix*vec4(p,1.);vA=a*op;gl_PointSize=clamp(sz*(.4+s.w)*900./-v.z,1.,46.);gl_Position=projectionMatrix*v;}`, 'varying float vA;uniform vec3 col;void main(){vec2 d=gl_PointCoord-.5;float k=exp(-dot(d,d)*26.);gl_FragColor=vec4((col+vec3(.6,.7,.8)*k*k)*k*vA,1.);}', {t: 0, op: 1, sz: o.sz || .02, col: new T.Color(o.r || .22, o.g || .42, o.b || 1.7)}, ADD)); m.frustumCulled = false; m.renderOrder = 30; m.visible = false; scene.add(m); m.set = (t, op) => { m.visible = op > .003; m.material.uniforms.t.value = t; m.material.uniforms.op.value = op; }; return m; };

// ---------- lente
const quad = new T.Mesh(new T.PlaneGeometry(2, 2)), qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); qs.add(quad); quad.frustumCulled = false; const QV = 'varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}', qm = (f, u, o = {}) => shader(QV, f, u, {depthTest: false, transparent: false, ...o});
const pass = (m, to) => { quad.material = m; R.setRenderTarget(to); R.render(qs, qc); };
const mAdd = qm('varying vec2 vU;uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(min(texture2D(a,vU).rgb,vec3(30.))*k,1.);}', {a: null, k: 1}, {blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, transparent: true});
const mDown = qm('varying vec2 vU;uniform sampler2D a;uniform vec2 p;uniform float th;void main(){vec3 c=texture2D(a,vU).rgb*4.;c+=texture2D(a,vU+p*vec2(1,1)).rgb+texture2D(a,vU+p*vec2(-1,1)).rgb+texture2D(a,vU+p*vec2(1,-1)).rgb+texture2D(a,vU+p*vec2(-1,-1)).rgb;c/=8.;float l=max(c.r,max(c.g,c.b));if(th>0.)c*=smoothstep(th*.5,th*1.8,l);gl_FragColor=vec4(c,1.);}', {a: null, p: new T.Vector2(), th: 0});
const mUp = qm('varying vec2 vU;uniform sampler2D a,b;uniform vec2 p;void main(){vec3 c=vec3(0.);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)c+=texture2D(a,vU+p*vec2(x,y)).rgb*(x==0?2.:1.)*(y==0?2.:1.);gl_FragColor=vec4(texture2D(b,vU).rgb+c/16.*1.02,1.);}', {a: null, b: null, p: new T.Vector2()});
const mFin = qm(`varying vec2 vU;uniform sampler2D a,b,s;uniform float t,fl,ca,bl,vg,dk,an;uniform vec3 fc;void main(){vec2 d=vU-.5;float r=dot(d,d);vec2 o=d*r*ca;vec3 c=vec3(texture2D(a,vU-o).r,texture2D(a,vU).g,texture2D(a,vU+o).b);c+=texture2D(b,vU).rgb*bl;
 vec3 q=vec3(0.);for(int i=-12;i<=12;i++){float f=float(i);q+=texture2D(s,vU+vec2(f*.017,0.)).rgb*exp(-f*f*.018);}c+=q*vec3(.10,.19,.75)*.034*an;
 c*=1.-r*1.25*vg;c+=fc*fl;c*=dk;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./1.75));c+=(h21(gl_FragCoord.xy+fract(t*7.13)*517.)-.5)*.022;gl_FragColor=vec4(c,1.);}`, {a: acc.texture, b: LV[0][1].texture, s: LV[2][0].texture, t: 0, fl: 0, ca: .02, bl: .16, vg: 1, dk: 1, an: 1, fc: new T.Color(.5, .65, 1.5)});
const mc = new T.PerspectiveCamera();
function draw(target) { cam.updateMatrixWorld(); // reflexo: a câmera espelhada pelo chão
  for (const m of [sky, floor]) m.material.uniforms.cp.value.copy(cam.position); floor.visible = false; mc.copy(cam); const e = cam.matrixWorld.clone(), F = new T.Matrix4().makeScale(1, -1, 1); mc.matrixAutoUpdate = false; mc.matrixWorldAutoUpdate = false; mc.matrixWorld.copy(F).multiply(e); mc.matrixWorldInverse.copy(mc.matrixWorld).invert(); mc.projectionMatrix.copy(cam.projectionMatrix);
  // a imagem sai de cabeça para baixo em relação ao chão do mesmo jeito que o espelho pede; as faces invertem
  sky.visible = false; const gl = R.getContext(); R.setRenderTarget(refl); R.setClearColor(0, 1); R.clear(); scene.traverse(o => { if (o.material && o.material.side === T.FrontSide) { o.material.side = T.DoubleSide; o._ds = 1; } }); R.render(scene, mc); scene.traverse(o => { if (o._ds) { o.material.side = T.FrontSide; o._ds = 0; } });
  floor.visible = sky.visible = true; R.setRenderTarget(target); R.clear(); R.render(scene, cam); }
// step(t) monta a cena; n = subquadros do borrão de movimento (180°)
K.render = async (t, step, n, o = {}) => { R.setRenderTarget(acc); R.setClearColor(0, 1); R.clear(); for (let i = 0; i < n; i++) { await step(t + (n > 1 ? (i / n - .5) / 60 * .9 : 0)); draw(main); mAdd.uniforms.a.value = main.texture; mAdd.uniforms.k.value = 1 / n; pass(mAdd, acc); }
  let src = acc; LV.forEach(([d], i) => { mDown.uniforms.a.value = src.texture; mDown.uniforms.p.value.set(1 / src.width, 1 / src.height); mDown.uniforms.th.value = i ? 0 : .42; pass(mDown, d); src = d; });
  for (let i = LV.length - 1; i >= 0; i--) { const up = i === LV.length - 1 ? LV[i][0] : LV[i + 1][1]; mUp.uniforms.a.value = up.texture; mUp.uniforms.b.value = LV[i][0].texture; mUp.uniforms.p.value.set(1 / up.width, 1 / up.height); pass(mUp, LV[i][1]); }
  const u = mFin.uniforms; u.t.value = t; u.fl.value = o.flash || 0; u.ca.value = o.ca === undefined ? .02 : o.ca; u.bl.value = o.bloom || .16; u.dk.value = o.dark === undefined ? 1 : o.dark; u.an.value = o.ana === undefined ? 1 : o.ana; pass(mFin, null); };
// ---------- HUD (2D, por cima da lente): cantos, letras finas espaçadas
const hc = document.getElementById('hud').getContext('2d'); K.hud = hc;
K.lab = (s, x, y, o = {}) => { const c = hc; c.save(); c.globalAlpha = o.o === undefined ? 1 : o.o; c.font = `${o.w || 400} ${o.px || 26}px ${o.f || 'PM'}`; c.letterSpacing = (o.ls === undefined ? .16 : o.ls) * (o.px || 26) + 'px'; c.textAlign = o.al || 'left'; c.fillStyle = o.c || C.ink; if (o.g) { c.shadowColor = o.gc || 'rgba(79,109,255,.95)'; c.shadowBlur = o.g; } c.fillText(s, x + (o.al === 'center' ? (o.ls === undefined ? .16 : o.ls) * (o.px || 26) / 2 : 0), y); c.restore(); };
K.brk = (c, x, y, w, h, s, col, lw = 2) => { c.strokeStyle = col; c.lineWidth = lw; c.beginPath(); for (const [a, b, p, q] of [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]]) { c.moveTo(a + s * p, b); c.lineTo(a, b); c.lineTo(a, b + s * q); } c.stroke(); };
// texto que se decodifica
K.dec = (s, k, seed = 0) => k >= 1 ? s : [...s].map((ch, i) => i < k * s.length - 3 ? ch : i < k * s.length ? '0123456789abcdef'[Math.floor(K.hash(i * 3 + seed) * 16)] : ' ').join('');
K.fonts = () => Promise.all(['300 40px BC', '400 40px BC', '600 40px BC', '700 40px BC', '800 40px BC', '400 20px PM', '300 20px PM'].map(f => document.fonts.load(f)));
})();
