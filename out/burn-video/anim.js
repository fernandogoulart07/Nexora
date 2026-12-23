// Vídeo da queima de $NEXORA (22/12/2026). Função pura do tempo: __frame(t). 120 BPM: batida = 0,5 s, compasso = 2 s.
// A tela inteira passa por uma máscara (canvas 2D: R = letra acesa, G = combustível do fogo, B = tom de brasa) e um shader que faz o fogo,
// a letra que se desfaz em brasa, o brilho e o reflexo no chão. Os números são os do data.json, lidos na blockchain.
(() => {
const LANG = new URLSearchParams(location.search).get('lang') || 'en', W = 1920, H = 1080, HZ = 868, DUR = 26;
const L = {
 en: {when: 'DEC 22, 2026 · 23:23:12 UTC', held: 'THE DEV WALLET HELD', sold: 'SOLD?', no: 'NO.', burn: 'BURNED.', all: 'EVERY SINGLE TOKEN', gone: 'BURNING IN ONE TRANSACTION', now: 'DEV WALLET NOW', zero: '0', sub0: 'SOLD: 0   ·   BURNED: 100%',
  grid: '1 BLOCK = 1 MILLION $NEXORA', sup: 'OF THE TOTAL SUPPLY', from: 'DEV WALLET', to: 'BURN ADDRESS', nokey: 'NOTHING LEAVES THIS ADDRESS', hash: 'TRANSACTION HASH', chain: 'ROBINHOOD CHAIN · BLOCK 144,467,992', verify: 'VERIFY IT ON-CHAIN', fin: 'BURNED FOREVER', amt: '41,546,707 $NEXORA', n: '41,546,707', pct: '.'},
 pt: {when: '22 DEZ 2026 · 23:23:12 UTC', held: 'A CARTEIRA DO DEV TINHA', sold: 'VENDEU?', no: 'NÃO.', burn: 'QUEIMOU.', all: 'ATÉ O ÚLTIMO TOKEN', gone: 'QUEIMANDO EM UMA ÚNICA TRANSAÇÃO', now: 'CARTEIRA DO DEV AGORA', zero: '0', sub0: 'VENDIDO: 0   ·   QUEIMADO: 100%',
  grid: '1 BLOCO = 1 MILHÃO DE $NEXORA', sup: 'DE TODA A OFERTA', from: 'CARTEIRA DO DEV', to: 'ENDEREÇO DE QUEIMA', nokey: 'NADA SAI DESTE ENDEREÇO', hash: 'HASH DA TRANSAÇÃO', chain: 'ROBINHOOD CHAIN · BLOCO 144.467.992', verify: 'CONFIRA NA BLOCKCHAIN', fin: 'QUEIMADO PARA SEMPRE', amt: '41.546.707 $NEXORA', n: '41.546.707', pct: ','}}[LANG];
const TX = '0xa30cd860dd8746a37bfcba85e3e956badde5cbd7118edb3823c6a5c3accb6ccb', BURN = 41546707, PCT = 4.1547;
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
const expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k), io = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, ein = k => k * k * k;
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const fmt = n => String(Math.floor(n)).replace(/\B(?=(\d{3})+$)/g, LANG == 'pt' ? '.' : ',');
const mk = document.createElement('canvas'); mk.width = W; mk.height = H; const m = mk.getContext('2d', {willReadFrequently: true}), f = document.getElementById('fg').getContext('2d');

// ---------- shader
const gl = document.getElementById('gl').getContext('webgl2', {preserveDrawingBuffer: true, antialias: false});
const FS = `#version 300 es
precision highp float;uniform sampler2D M,FT;uniform float pass;uniform float t,burn,heat,fh,cold,flash,floorK,zoom;uniform vec2 shake;out vec4 o;
const vec2 R=vec2(1920.,1080.);const float HZ=${HZ}.;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
vec3 tex(vec2 p,float l){return textureLod(M,p/R,l).rgb;}
vec3 bb(float x){x=clamp(x,0.,1.35);return vec3(1.25,.36,.045)*smoothstep(0.,.55,x)*x*1.25+vec3(.75,.62,.12)*smoothstep(.38,1.,x)+vec3(.35,.5,.75)*smoothstep(.85,1.35,x);}
vec3 scene(vec2 p,float ref){
 // fumaça ao fundo, fria antes do fogo e quente depois
 float s=fb(p/430.+vec2(t*.05,t*.11)+n(p/170.-t*.09)*.55);float v=smoothstep(1250.,150.,length((p-vec2(960.,HZ-250.))*vec2(.8,1.15)));
 vec3 c=mix(vec3(.012,.022,.06),vec3(.10,.028,.008),heat)*(.25+1.5*s*s)*v;
 c+=mix(vec3(.02,.05,.17),vec3(.34,.085,.012),heat)*exp(-abs(p.y-HZ)/160.)*exp(-pow((p.x-960.)/820.,2.))*(.35+.65*s)*(.45+heat);
 vec3 a=tex(p,0.);
 // a letra se desfaz de baixo para cima, com borda em brasa
 float nn=0.;if(burn>0.&&a.r>0.)nn=fb(p/62.)*.62+fb(p/17.+9.)*.22;float th=burn*1.75-.42-(HZ-p.y)/900.;float k=smoothstep(th-.012,th+.012,nn);if(burn<=0.)k=1.;
 float ed=burn>0.?(smoothstep(th+.13,th,nn)*k):0.;
 vec3 ink=mix(vec3(.93,.95,1.),vec3(1.,.66,.26),a.b);ink=mix(ink,ink*vec3(.86,.93,1.12),cold);
 float sh=.80+.28*smoothstep(-1.,1.,sin((p.x*.8+p.y)/210.-t*1.4));
 c=mix(c,ink*sh,a.r*k)+a.r*bb(ed*1.3)*1.5*step(.01,burn);
 // brilho
 vec3 g1=tex(p,4.),g2=tex(p,6.);vec3 gc=mix(vec3(.22,.38,1.),vec3(1.1,.36,.05),max(heat,g1.b));
 c+=gc*(g1.r*.20+g2.r*.30)*(1.-.75*burn)+vec3(1.,.27,.03)*(g1.g*.20+g2.g*.42);
 // fogo: procura combustível abaixo do ponto, com o caminho torcido pelo vento
 if(fh>0.){float F=textureLod(FT,vec2(p.x/R.x,1.-p.y/R.y),0.).r*1.2;
 if(F>.01){float tb=fb(vec2(p.x/58.,(p.y+t*640.)/120.))*.75+fb(vec2(p.x/21.,(p.y+t*900.)/46.)+4.)*.42;
 float fl=clamp(F*1.75-(1.-tb)*1.12+F*F*.35,0.,1.3);c=mix(c,vec3(0.),smoothstep(.0,.3,fl)*.35)+bb(fl)*1.15;}}
 return c;}
void main(){vec2 p=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y);if(pass<.5){p=vec2(gl_FragCoord.x*2.,R.y-gl_FragCoord.y*2.);float F=0.;
  if(tex(p+vec2(0.,fh*.5),8.).g+tex(p+vec2(0.,fh),8.).g+tex(p,8.).g>.0){float w1=(n(vec2(p.x/75.,(p.y+t*520.)/150.))-.5)*1.5,w2=(n(vec2(p.x/27.+3.,(p.y+t*760.)/62.))-.5)*.75,jt=h(p+fract(t*7.));
   F=tex(p,1.).g;for(int i=0;i<22;i++){float q=min(1.,(float(i)+.6*jt)/22.);float d=q*fh;F=max(F,textureLod(M,(p+vec2((w1+w2)*d*.55,d))/R,floor(1.5+3.2*q)).g*pow(1.-q,.85));}}
  o=vec4(F/1.2,0.,0.,1.);return;}
 p=(p-vec2(960.,540.)-shake)/zoom+vec2(960.,540.);vec3 c;
 if(p.y<HZ)c=scene(p,0.);
 else{float d=p.y-HZ;float r=(n(vec2(p.x/90.,d/7.-t*1.6))-.5)*(5.+d*.13);vec2 q=vec2(p.x+r*1.7,HZ-d*1.55-r);c=scene(q,1.)*floorK*exp(-d/125.)*(.75+.5*n(vec2(p.x/300.,d/3.)));c+=vec3(.25,.4,1.)*.05*exp(-d/2.)*(1.-heat)+vec3(1.,.4,.1)*.13*exp(-d/2.)*heat;}
 c+=flash*mix(vec3(.6,.75,1.),vec3(1.,.42,.10),heat);
 vec2 u=gl_FragCoord.xy/R-.5;c*=1.-dot(u,u)*.95;c=1.-exp(-c*1.38);c=pow(c,vec3(.94));c+=(h(gl_FragCoord.xy+fract(t)*91.)-.5)*.026;o=vec4(c,1.);}`;
const sh = (k, s) => { const x = gl.createShader(k); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x)); return x; };
const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, '#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0.,1.);}')); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
const fT = gl.createTexture(), fB = gl.createFramebuffer(); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, fT); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, W / 2, H / 2, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
gl.bindFramebuffer(gl.FRAMEBUFFER, fB); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, fT, 0); gl.uniform1i(gl.getUniformLocation(pr, 'M'), 0); gl.uniform1i(gl.getUniformLocation(pr, 'FT'), 1); gl.activeTexture(gl.TEXTURE0);
const U = {}; for (const u of ['pass', 't', 'burn', 'heat', 'fh', 'cold', 'flash', 'floorK', 'zoom', 'shake']) U[u] = gl.getUniformLocation(pr, u);

// ---------- desenho
const col = (r, g, b) => `rgb(${r * 255 | 0},${g * 255 | 0},${b * 255 | 0})`;
function txt(c, s, x, y, size, o = {}) { // letra com espaço entre caracteres e escala em volta do centro
  c.save(); c.translate(x, y); c.scale(o.s || 1, o.s || 1); c.font = `${o.w || 800} ${size}px ${o.f || 'BC'}`; c.letterSpacing = (o.ls || 0) + 'px'; c.textAlign = o.al || 'center'; c.textBaseline = 'middle'; c.globalAlpha = o.a === undefined ? 1 : o.a; c.fillStyle = o.c || '#fff'; if (o.bl) c.filter = `blur(${o.bl}px)`; c.fillText(s, (o.ls || 0) / 2, 0); c.restore(); }
// palavra que bate na hora a e corta em z
function hitW(s, t, a, z, y, size, g = 0, hot = 0) { if (t < a || t >= z) return; const k = expo(sg(t, a, a + .32)), ex = ein(sg(t, z - .11, z)); txt(m, s, 960, y, size, {s: mix(1.8, 1, k) * (1 + .035 * (t - a)) * (1 + .5 * ex), a: 1 - ex, bl: (1 - k) * 14 + ex * 12, c: col(1, g, hot)}); }
const mono = (s, y, t, a, z, o = {}) => { const n = Math.floor(sg(t, a, a + (o.d || .7)) * s.length + .001), al = sg(t, a, a + .1) * (1 - sg(t, z - .2, z)); if (al > 0) txt(f, s.slice(0, n) + (n < s.length ? '▌' : ''), o.x || 960, y, o.size || 30, {f: 'PM', w: 400, ls: o.ls === undefined ? 7 : o.ls, a: al, c: o.c || '#b9c6ea', al: o.al}); };
const big = (s, y, t, a, z, size = 64, c = '#fff') => { const k = expo(sg(t, a, a + .5)), e = sg(t, z - .2, z); if (t >= a && t < z) txt(f, s, 960, y + 26 * (1 - k) - 10 * e, size, {w: 700, ls: 5, a: k * (1 - e), c}); };

// faíscas: cada uma nasce, sobe com o vento e apaga; o rastro vem da posição um pouco antes
function embers(t, rate, y0, spread, seed = 0, from = 0) { f.save(); f.globalCompositeOperation = 'lighter'; const N = 230; for (let i = 0; i < N; i++) { const life = 1.3 + 2.2 * hash(i + seed), ph = hash(i * 3.1 + seed) * life, c = Math.floor((t - ph) / life), b = c * life + ph, u = (t - b) / life, id = i + c * 311 + seed; if (b < from || hash(id * 1.7) > rate(b)) continue;
  const pos = q => { const T = q * life; return [960 + (hash(id * 2.3) - .5) * spread + 95 * Math.sin(T * 1.7 + id) * q + (hash(id * 5.1) - .5) * 300 * q + 22 * Math.sin(T * 7 + id * 3), y0 - (hash(id * 7.7) * 90) - (330 + 520 * hash(id * 9.1)) * (q + .35 * q * q)]; };
  const [x, y] = pos(u), [x2, y2] = pos(Math.max(0, u - .035)), r = (1 + 3.1 * Math.pow(hash(id * 4.4), 3)) * (1 - u * .5), a = Math.sin(Math.PI * Math.min(1, u * 1.02)) * (.6 + .4 * Math.sin(t * 31 + id)); if (a <= 0) continue;
  f.lineCap = 'round'; f.strokeStyle = `rgba(255,${150 - 70 * u | 0},${50 - 30 * u | 0},${(a * .95).toFixed(3)})`; f.lineWidth = r * 1.6; f.beginPath(); f.moveTo(x2, y2); f.lineTo(x, y); f.stroke(); f.fillStyle = `rgba(255,90,20,${(a * .10).toFixed(3)})`; f.beginPath(); f.arc(x, y, r * 7, 0, 7); f.fill(); } f.restore(); }

// 1.000 blocos de 1 milhão: 25 fileiras de 40; os que queimam são os 41,5 de baixo, a partir do meio
const COL = 50, ROW = 20, CW = 33, GX = 960 - COL * CW / 2, GY = HZ - 14 - ROW * CW, cells = [...Array(COL * ROW).keys()].map(i => { const x = i % COL, y = Math.floor(i / COL); return {i, x, y, d: Math.hypot((x - 24.5) * .52, (ROW - 1 - y) * 1.5) + .8 * hash(i)}; }); [...cells].sort((a, b) => a.d - b.d).forEach((c, k) => c.k = k);

const HIT = [[2, .10, 5], [4, .22, 12], [5, .3, 14], [6, .9, 34], [7, .12, 8], [12, .25, 14], [14, .2, 9], [17.5, .3, 16], [19, .12, 6], [22, .45, 26]];
window.__frame = t => {
  m.globalCompositeOperation = 'source-over'; m.globalAlpha = 1; m.fillStyle = '#000'; m.fillRect(0, 0, W, H); f.clearRect(0, 0, W, H);embers(t, b => b < 6 ? 0 : b < 8 ? .9 : b < 12 ? .75 : b < 14 ? .25 : b < 17.5 ? (b > 15 ? .22 : .06) : b < 22 ? .16 : .8, t > 8.6 && t < 12 ? 720 : HZ, 1750, 0, 6); m.globalCompositeOperation = 'lighter';
  let burn = 0, heat = 0, fh = 0, cold = 1, zoom = 1, flash = 0, sx = 0, sy = 0;
  HIT.forEach(([b, k, s]) => { const d = t - b; if (d >= 0 && d < .7) { flash += k * Math.exp(-d * 13); const e = s * Math.exp(-d * 8); sx += e * Math.sin(d * 88); sy += e * Math.cos(d * 71); } });
  const NX = 960, NY = 560;
  // 0–4 a carteira do dev e o que ela tinha
  if (t < 4) { mono(L.when, 250, t, .25, 3.9, {d: 1.1}); big(L.held, 372, t, 1.0, 3.9, 62, '#dfe7ff');
    if (t >= 1.5) { const k = io(sg(t, 1.5, 3.3)), e = ein(sg(t, 3.82, 4)); txt(m, fmt(BURN * k), NX, NY, 330, {s: mix(1.06, 1, expo(sg(t, 1.5, 2.2))) * (1 + .012 * t), a: sg(t, 1.5, 1.7) * (1 - e), c: col(1, 0, 0)}); } 
    if (t > 3.0) txt(m, '$NEXORA', NX, NY + 205, 82, {w: 600, ls: 26, a: expo(sg(t, 3, 3.5)) * (1 - sg(t, 3.82, 4)), c: col(.75, 0, 0)}); zoom = 1 + .02 * t; }
  // 4–6 vendeu? não.
  hitW(L.sold, t, 4, 5, NY - 10, 430); hitW(L.no, t, 5, 5.86, NY - 10, 560);
  // 6–8 queimou: o fogo toma o chão
  if (t >= 6 && t < 8.2) { heat = expo(sg(t, 6, 6.5)); const e = sg(t, 7.8, 8.15), k = expo(sg(t, 6, 6.5)); cold = 0; fh = mix(80, 560, k) * (1 - .45 * e); m.fillStyle = col(0, 1 - .5 * e, 0); const w = 1100 * k; const g = m.createLinearGradient(960 - w, 0, 960 + w, 0); g.addColorStop(0, '#000'); g.addColorStop(.25, col(0, .85 * (1 - e), 0)); g.addColorStop(.5, col(0, 1 - e, 0)); g.addColorStop(.75, col(0, .85 * (1 - e), 0)); g.addColorStop(1, '#000'); m.fillStyle = g; m.fillRect(0, HZ - 26, W, 212);
    hitW(L.burn, t, 6, 8, NY - 70, 440, .0, .25); big(L.all, 196, t, 7, 7.98, 76, '#fff'); }
  // 8–12 o número pega fogo e vira cinza
  if (t >= 8 && t < 12) { heat = 1; cold = 0; const bk = Math.pow(sg(t, 8.3, 11.5), 1.15); burn = t < 8.3 ? 0 : mix(.46, .86, bk); fh = 190 + 90 * Math.sin(Math.PI * sg(t, 8.3, 11.8)); const k = sg(t, 8, 8.25), lf = 1 - sg(t, 11.2, 11.95);
    const left = BURN * (1 - bk); txt(m, L.n, NX, NY, 380, {s: 1 + .012 * (t - 8), a: k, c: col(1, 0, .25)});
    // combustível: uma faixa em volta da linha em que o número está se desfazendo
    m.save(); const yb = HZ - 900 * (1.75 * burn - .81); const tm = document.createElement('canvas'); tm.width = W; tm.height = H; const q = tm.getContext('2d'); txt(q, L.n, NX, NY, 380, {s: 1 + .012 * (t - 8), c: '#0f0'}); q.globalCompositeOperation = 'destination-in'; const g = q.createLinearGradient(0, yb - 120, 0, yb + 200); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(.4, 'rgba(0,0,0,1)'); g.addColorStop(.7, 'rgba(0,0,0,.6)'); g.addColorStop(1, 'rgba(0,0,0,0)'); q.fillStyle = g; q.fillRect(0, 0, W, H); m.globalAlpha = lf * sg(t, 8.3, 8.7); m.drawImage(tm, 0, 0); m.restore();
    big(L.gone, 128, t, 8.2, 11.9, 58, '#ffd9b0'); mono('▼ ' + fmt(left) + ' $NEXORA', 204, t, 8.4, 11.9, {d: .2, c: '#ff9a4a', size: 34}); zoom = 1 + .02 * (t - 8); }
  // 12–14 sobrou zero
  if (t >= 12 && t < 14) { heat = mix(1, .35, sg(t, 12, 13)); cold = 0; big(L.now, 250, t, 12, 13.95, 62, '#dfe7ff'); hitW(L.zero, t, 12, 14, NY - 5, 560); big(L.sub0, 826, t, 12.75, 13.95, 56, '#ffb066'); }
  // 14–17,5 a oferta toda em blocos: 41,5 de 1.000 queimam
  if (t >= 14 && t < 17.5) { heat = .3 + .45 * sg(t, 15, 16); cold = .5; fh = 105; const ex = sg(t, 17.3, 17.5), p = io(sg(t, 15, 16.9)) * BURN / 1e6;
    for (const c of cells) { const x = GX + c.x * CW, y = GY + c.y * CW, a = expo(sg(t, 14 + c.x / COL * .35 + (ROW - c.y) * .012, 14.5 + c.x / COL * .35 + (ROW - c.y) * .012)); if (a <= 0) continue; const on = cl(p - c.k), w = (CW - 8) * a, o = (CW - w) / 2;
      if (on > 0) { const bt = 15 + (c.k / 41.5) * 1.6, g = Math.exp(-Math.max(0, t - bt - .3) * .3) * (.72 + .45 * hash(c.i * 7.7)); m.fillStyle = col(.95 * on * (1 - ex), Math.min(1, .85 * g) * on * (1 - ex), on); } else m.fillStyle = col((.17 + .07 * hash(c.i) + .1 * Math.max(0, Math.sin(c.x * .16 + c.y * .1 - t * 2.4))) * a * (1 - ex), 0, 0);
      m.fillRect(x + o, y + o, w, w); }
    // faixa escura para o número por cima dos blocos
    if (t > 15) { const pk = expo(sg(t, 15, 15.6)), v = (PCT * io(sg(t, 15, 16.9))).toFixed(2).replace('.', L.pct) + '%'; m.globalCompositeOperation = 'source-over'; const g = m.createRadialGradient(960, 420, 60, 960, 420, 620); g.addColorStop(0, `rgba(0,0,0,${.93 * pk * (1 - ex)})`); g.addColorStop(.55, `rgba(0,0,0,${.8 * pk * (1 - ex)})`); g.addColorStop(1, 'rgba(0,0,0,0)'); m.save(); m.translate(0, 190); m.scale(1, .55); m.fillStyle = g; m.fillRect(300, 0, 1320, 1200); m.restore(); m.globalCompositeOperation = 'lighter';
      txt(m, v, 960, 400, 330, {s: mix(1.3, 1, pk), a: pk * (1 - ex), c: col(1, 0, 1)}); big(L.sup, 585, t, 15.4, 17.45, 66, '#fff'); }
    mono(L.grid, 128, t, 14.3, 17.45, {d: .7}); }
  // 17,5–22 a prova: do dev para o endereço de queima, com o hash inteiro
  if (t >= 17.5 && t < 22) { heat = .45 + .25 * sg(t, 18.6, 19.2); cold = .3; fh = 105; const ex = sg(t, 21.8, 22), v = 1 - ex, Y = 330, x0 = 480, x1 = 1440, k0 = expo(sg(t, 17.5, 18)), k1 = expo(sg(t, 17.75, 18.3)), run = io(sg(t, 18.1, 19));
    const ring = (x, k, c, g) => { m.save(); m.globalAlpha = k * v; m.strokeStyle = c; m.lineWidth = 7; m.beginPath(); m.arc(x, Y, 78 * k, 0, 7); m.stroke(); if (g) { m.fillStyle = col(0, g, 0); m.beginPath(); m.arc(x, Y + 22, 46, 0, 7); m.fill(); } m.restore(); };
    ring(x0, k0, col(.9, 0, 0)); ring(x1, k1, col(1, 0, 1), sg(t, 18.9, 19.15)); txt(m, 'DEV', x0, Y + 3, 64, {a: k0 * v, c: col(.95, 0, 0)}); if (t < 19) txt(m, 'dEaD', x1, Y + 2, 52, {a: k1 * v, c: col(.9, 0, 1), w: 700});
    m.save(); m.globalAlpha = v; m.strokeStyle = col(.8, 0, 1); m.lineWidth = 5; m.setLineDash([20, 15]); m.lineDashOffset = -t * 130; m.beginPath(); m.moveTo(x0 + 98, Y); m.lineTo(mix(x0 + 98, x1 - 98, run), Y); m.stroke(); m.restore();
    if (run > 0 && run < 1) { m.fillStyle = col(1, 1, 1); m.beginPath(); m.arc(mix(x0 + 98, x1 - 98, run), Y, 22, 0, 7); m.fill(); }
    const A = (a, b) => expo(sg(t, a, b)) * v; txt(f, L.from, x0, Y - 128, 40, {w: 700, ls: 4, a: A(17.6, 18.1)}); txt(f, '0xc7cc…20c5', x0, Y + 122, 30, {f: 'PM', w: 400, ls: 2, a: A(17.7, 18.2), c: '#b9c6ea'}); txt(f, L.to, x1, Y - 128, 40, {w: 700, ls: 4, a: A(17.9, 18.4), c: '#ffc58a'}); txt(f, '0x000…dEaD', x1, Y + 122, 30, {f: 'PM', w: 400, ls: 2, a: A(18, 18.5), c: '#ffb066'});
    txt(f, L.amt, 960, Y - 48, 58, {w: 800, ls: 2, a: A(18.4, 18.9), c: '#fff'});
    // o hash em duas linhas, digitado e legível
    const hb = A(18.45, 18.95); if (hb > 0) { f.save(); f.globalAlpha = hb; f.fillStyle = 'rgba(6,5,12,.80)'; f.strokeStyle = 'rgba(255,150,70,.65)'; f.lineWidth = 2.5; f.beginPath(); f.roundRect(300, 538, 1320, 268, 24); f.fill(); f.stroke(); f.restore(); txt(f, L.hash, 960, 583, 36, {w: 700, ls: 7, a: hb, c: '#ffb066'});
      const n = Math.floor(sg(t, 19, 20) * 66), l1 = TX.slice(0, 33), l2 = TX.slice(33), o = {f: 'PM', w: 400, ls: 5, a: v, al: 'left', c: '#fff'}; txt(f, l1.slice(0, n), 330 + 26, 652, 51, {...o, ls: 6}); if (n > 33) txt(f, l2.slice(0, n - 33), 330 + 26, 720, 51, {...o, ls: 6}); txt(f, L.chain, 960, 777, 25, {f: 'PM', w: 400, ls: 4, a: A(20, 20.4), c: '#b9c6ea'}); } }
  // 22–26 fecho
  if (t >= 22) { heat = 1; cold = 0; const k = expo(sg(t, 22, 22.6)); fh = mix(60, 270, k); const g = m.createLinearGradient(0, 0, W, 0); g.addColorStop(.02, '#000'); g.addColorStop(.3, col(0, .8 * k, 0)); g.addColorStop(.7, col(0, .8 * k, 0)); g.addColorStop(.98, '#000'); m.fillStyle = g; m.fillRect(0, HZ - 16, W, 180);
    txt(m, '4' + L.pct + '15%', 960, 296, 370, {s: mix(1.7, 1, k) * (1 + .01 * (t - 22)), bl: (1 - k) * 14, c: col(1, 0, .55)}); big(L.fin, 548, t, 22.5, 99, 104, '#fff'); 
    txt(f, L.amt, 960, 648, 46, {w: 600, ls: 4, a: expo(sg(t, 23, 23.5)), c: '#ffc58a'}); txt(f, 'TX 0xa30cd8…cb6ccb', 960, 976, 30, {f: 'PM', w: 400, ls: 5, a: expo(sg(t, 23.5, 24)), c: '#ffe2c4'}); txt(f, '@nexora_Pons', 960, 1026, 30, {f: 'PM', w: 400, ls: 5, a: expo(sg(t, 23.8, 24.3)), c: '#b9c6ea'}); }
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, mk); gl.generateMipmap(gl.TEXTURE_2D);
  gl.uniform1f(U.t, t); gl.uniform1f(U.burn, burn); gl.uniform1f(U.heat, heat); gl.uniform1f(U.fh, fh); gl.uniform1f(U.cold, cold); gl.uniform1f(U.flash, flash); gl.uniform1f(U.floorK, .62); gl.uniform1f(U.zoom, zoom); gl.uniform2f(U.shake, sx, sy);
  if (fh > 0) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0); gl.uniform1f(U.pass, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, fB); gl.viewport(0, 0, W / 2, H / 2); gl.drawArrays(gl.TRIANGLES, 0, 3); }
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, fT); gl.activeTexture(gl.TEXTURE0); gl.uniform1f(U.pass, 1); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.drawArrays(gl.TRIANGLES, 0, 3);
  document.getElementById('fg').style.transform = `translate(${(sx * .6).toFixed(2)}px,${(sy * .6).toFixed(2)}px)`;
  const bk = Math.max(1 - sg(t, 0, .5), sg(t, 25.3, DUR - .05)); if (bk > 0) { f.fillStyle = `rgba(0,0,0,${bk})`; f.fillRect(-60, -60, W + 120, H + 120); }
};
window.__ready = Promise.all(['300 40px BC', '600 40px BC', '700 40px BC', '800 40px BC', '40px PM'].map(x => document.fonts.load(x, 'Aã0…▌'))).then(() => 1);
})();
