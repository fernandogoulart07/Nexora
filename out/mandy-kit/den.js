// The office at night: the window with its blinds, the rain and the lightning, the chair of the Boss, and who sits in it
import {T, L, NOISE, PI, v3, col, cl, sg, mix, sm, hash, mat, M3, cvs, ctex} from './gfx.js';
import {chair} from './boss_props.js';
import * as H from './hands.js';
import {wolf, paw} from './wolf.js';
import {brass} from './props.js';
const G = () => new T.Group(), TAU = 2 * PI;
// ---- the window: op = how open the slats are, sky = the light of the street, fl = lightning
export function pane(w = 64, h = 52) {
  const g = G(), u = {op: {value: .55}, sky: {value: 1}, fl: {value: 0}, tm: L.tm, k: {value: 1}, him: {value: new T.Vector4(0, 0, 0, 0)}}, m = new T.ShaderMaterial({uniforms: u, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: NOISE + `uniform float op,sky,fl,tm,k;uniform vec4 him;varying vec2 v;float hh(float n){return fract(sin(n*127.1)*43758.5453);}
    void main(){vec2 p=v*vec2(${(w / h).toFixed(3)},1.);float n=26.,y=v.y*n,s=fract(y),id=floor(y);
    // drops that run down the glass bend what is behind
    vec2 q=p;float wet=0.;for(int i=0;i<3;i++){float c=22.+13.*float(i),x=floor(p.x*c),r=hh(x+float(i)*31.),yy=fract(p.y*(.7+.5*r)+tm*(.10+.22*r)+r*7.),a=abs(fract(p.x*c)-.5-.22*sin(p.y*23.+r*9.));float d=smoothstep(.20,.02,a)*smoothstep(.0,.03,yy)*smoothstep(.5,.03,yy)*step(.45,r);wet+=d;q.x+=d*.012;}
    vec3 c=mix(vec3(.60,.40,.20),vec3(.12,.075,.045),smoothstep(.0,.85,v.y+.12*fbm(vec3(q*3.,tm*.05))));
    for(int i=0;i<22;i++){float f=float(i);vec2 o=vec2(hh(f)*${(w / h).toFixed(3)},.04+.50*hh(f+40.)*hh(f+9.));float r=.012+.026*hh(f+70.),d=length(q-o);vec3 t=hh(f+3.)>.74?vec3(1.5,.10,.06):vec3(1.35,.95,.50);c+=t*smoothstep(r,r*.82,d)*(.35+.65*hh(f+20.))*(.85+.15*sin(tm*(1.+3.*hh(f+5.))+f));}
    c*=sky*(1.+.8*wet);c+=fl*vec3(3.6,3.3,2.8)*(.45+.55*v.y)*(1.+.5*wet);
    if(him.w>0.){vec2 z=(p-him.xy)/him.z;float X=abs(z.x),b=.05/him.z*.12+.02,hd=smoothstep(b,-b,length(vec2(X,(z.y-.30)*.86))-.25),er=smoothstep(b,-b,max(abs(X-.17-.05*(z.y-.45))-.12*(1.-(z.y-.45)/.42),.40-z.y)),rf=smoothstep(b,-b,max(X-.33+.30*(z.y-.05),abs(z.y-.02)-.16)),sh=smoothstep(b,-b,max(X-.60-.10*z.y,z.y+.06+.26*X*X));c*=1.-him.w*min(1.,hd+er+rf+sh);}
    float gap=mix(.02,.62,op),e=fwidth(y)*.8,o=smoothstep(.5-gap*.5-e,.5-gap*.5+e,s)*(1.-smoothstep(.5+gap*.5-e,.5+gap*.5+e,s));float edge=smoothstep(.0,.03,v.x)*smoothstep(1.,.97,v.x)*smoothstep(.0,.03,v.y)*smoothstep(1.,.97,v.y),bar=smoothstep(.006,.008,abs(v.x-.335))*smoothstep(.006,.008,abs(v.x-.665)),str=1.-.7*smoothstep(.0028,.0015,min(abs(v.x-.17),min(abs(v.x-.5),abs(v.x-.83))));
    vec3 slat=vec3(.020,.014,.010)*(1.+3.*s)*(1.+6.*fl)*sky+vec3(.10,.07,.04)*sky*smoothstep(.5+gap*.5+.10,.5+gap*.5,s)*step(.5,s);
    gl_FragColor=vec4(k*edge*mix(slat,c*bar*str,o),1.);}`}), o = M3(new T.PlaneGeometry(w, h), m, g); o.layers.disable(1); g.userData = {u}; return g;
}
// ---- what stands in front of the lamp behind the window: slats, and the rain that runs between them
export const slats = (() => { const c = cvs(512, 512), x = c.getContext('2d'), t = ctex(c); return {t, draw(tm, op = .55, sx) { x.globalCompositeOperation = 'source-over'; x.filter = 'none'; x.fillStyle = '#000'; x.fillRect(0, 0, 512, 512); x.filter = 'blur(1.6px)'; x.fillStyle = '#fff'; for (let i = 0; i < 15; i++) x.fillRect(0, i * 34.2 + 8, 512, 34.2 * mix(.05, .60, op)); x.filter = 'blur(2px)'; for (let i = 0; i < 30; i++) { const X = hash(i) * 512, sp = 60 + 150 * hash(i + 60), y = (hash(i + 90) * 700 + tm * sp) % 700 - 90; x.strokeStyle = `rgba(0,0,0,${.35 + .4 * hash(i + 11)})`; x.lineWidth = 3 + 6 * hash(i + 30); x.beginPath(); for (let k = 0; k <= 14; k++) { const Y = y - k * 14, q = X + 9 * Math.sin(Y * .035 + i * 2); k ? x.lineTo(q, Y) : x.moveTo(q, Y); } x.stroke(); } if (sx !== undefined) { x.filter = 'blur(5px)'; x.fillStyle = '#000'; x.save(); x.translate(256 + sx * 256, 250); x.beginPath(); x.moveTo(-210, 300); x.quadraticCurveTo(-190, 130, -84, 104); x.lineTo(-104, 40); x.quadraticCurveTo(-92, -30, -72, -52); x.lineTo(-66, -158); x.lineTo(-20, -84); x.lineTo(20, -84); x.lineTo(66, -158); x.lineTo(72, -52); x.quadraticCurveTo(92, -30, 104, 40); x.lineTo(84, 104); x.quadraticCurveTo(190, 130, 210, 300); x.closePath(); x.fill(); x.restore(); } x.filter = 'none'; t.needsUpdate = true; return t; }}; })();
// ---- lightning: a strike is two or three flashes, never the same
export const strike = (t, t0, a = 1) => { const u = t - t0; if (u < 0 || u > 1.1) return 0; const f = (b, h, d) => u < b ? 0 : h * Math.exp(-(u - b) * d); return a * Math.min(1.25, f(0, 1, 16) + f(.085, .62, 12) + f(.21, .85, 6.5)); };
// ---- the chair, and in it the partner: both arms on the table in front of him
export function den() {
  const g = G(), ch = chair(), S = 2.5; ch.scale.setScalar(S); ch.position.set(0, -11.75, .6); g.add(ch);
  const him = G(), w = wolf({si: 1}), cl_ = [.030, .027, .028], m = H.suit(cl_, '', 1), P = []; him.add(w); g.add(him);
  for (const q of [-1, 1]) { const p = G(), h = paw(q < 0 ? 'rest' : 'tense'), c = H.cuff(); p.add(h, c); p.rotation.order = 'YXZ'; p.rotation.set(PI / 2, -q * .42, 0); p.position.set(q * 4.3, .95, 13.2); if (q < 0) h.scale.x = -1; h.scale.multiplyScalar(1.18); him.add(p); const d = [-q * Math.sin(.42), Math.cos(.42)]; him.add(H.arm([q * 6.3, 10.4, .2], [q * 9.0, 3.1, 5.4], [q * 4.3 - d[0] * 2.2, 1.0, 13.2 - d[1] * 2.2], m, undefined, .30)); P.push(p); }
  g.userData = {ch, him, w, P, set: w.userData.set}; return g;
}

// ---- money: brass, the mark of ETH on both faces
export function money(n, R = 1) {
  const geo = new T.LatheGeometry([[0, -.085], [.84, -.085], [.88, -.12], [.97, -.12], [1, -.09], [1, .09], [.97, .12], [.88, .12], [.84, .085], [0, .085]].map(p => new T.Vector2(p[0] * R, p[1] * R)), 72), ip = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); for (let i = 0; i < n; i++) ip.setW(i, 1); geo.setAttribute('ip', ip);
  const o = new T.InstancedMesh(geo, brass({ro: .17, inst: 1, fs: `{vec3 o1=oP/${R.toFixed(3)};float r=length(o1.xz),a1=atan(o1.z,o1.x);if(abs(o1.y)<.09&&r>.97){float s=sin(a1*96.)*smoothstep(2.6,.8,fwidth(a1*96.));N=normalize(N+vec3(-o1.z,0,o1.x)*s*.35);A*=.75+.25*s;}else if(r<.84){vec2 q=o1.xz*vec2(sign(o1.y),1.);float w=fwidth(r)*1.5,ax=abs(q.x);
   float up=max(ax*.80+(q.y-.10)*.50-.24,-(q.y+.04+ax*-.34)),lo=max(ax*.80-(q.y+.14)*.55-.155,(q.y+.135-ax*.34)),g=max(smoothstep(w,-w,up),smoothstep(w,-w,lo)),rg=smoothstep(w,-w,abs(r-.70)-.012);float f=q.x>0.?1.:-1.;N=normalize(N+vec3(f*.34*g,0,.12*g)+vec3(q.x,0,q.y)*rg*.5);A*=1.-.30*rg;A=mix(A,A*vec3(1.05,.98,.84),g);Ro=mix(.30,.12,g);}}`}), n); o.frustumCulled = false; o.layers.enable(1); const Q = new T.Object3D();
  o.userData = {put(i, p, r = [0, 0, 0], s = 1) { Q.position.set(...p); Q.rotation.set(...r); Q.scale.setScalar(s); Q.updateMatrix(); o.setMatrixAt(i, Q.matrix); }, done(k) { o.instanceMatrix.needsUpdate = true; if (k !== undefined) o.count = k; }}; return o;
}
// ---- a card for every bag that came to him: thick paper, the name, how much, how long he kept it
export function card(sym, pct, sec) {
  const g = G(), w = 4.6, h = 6.4, tx = ctex(cvs(920, 1280, (c, W, H_) => { c.fillStyle = '#e6d6b2'; c.fillRect(0, 0, W, H_); for (let i = 0; i < 3600; i++) { c.strokeStyle = `rgba(${hash(i) > .5 ? '90,62,28' : '255,248,226'},${.05 + .07 * hash(i + 5)})`; c.lineWidth = 1 + hash(i + 2); const a = hash(i + 7) * W, b = hash(i + 11) * H_, d = hash(i + 13) * 7; c.beginPath(); c.moveTo(a, b); c.lineTo(a + Math.cos(d) * 14, b + Math.sin(d) * 14); c.stroke(); }
    c.strokeStyle = '#23160c'; c.lineWidth = 8; c.strokeRect(46, 46, W - 92, H_ - 92); c.lineWidth = 3; c.strokeRect(66, 66, W - 132, H_ - 132); c.fillStyle = '#23160c'; c.textAlign = 'center'; c.textBaseline = 'middle'; const s0 = sym.length > 3 ? 210 : 260; c.font = `${s0}px Lime`; c.fillText('$' + sym, W / 2, 300); c.font = '58px Elite'; for (let k = 0; k < 2; k++) { c.fillText('THE WHOLE BAG', W / 2, 500); c.fillText(pct, W / 2, 580); } c.fillRect(150, 660, W - 300, 5); c.fillStyle = '#b20f18'; for (let k = 0; k < 2; k++) c.fillText('SOLD IN', W / 2, 760); c.font = '330px Lime'; c.fillText(sec, W / 2, 940); c.font = '64px Elite'; for (let k = 0; k < 2; k++) c.fillText('SECONDS', W / 2, 1130); }), 16);
  const m = mat({map: tx, c: col(.40), ro: .74, sp: .10, wr: .05}), top = M3(new T.PlaneGeometry(w, h, 24, 24), m, g); { const p = top.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, .10 * (p.getX(i) / w * 2) ** 2 + .05 * Math.sin(p.getY(i) * .8)); top.geometry.computeVertexNormals(); } top.rotation.x = -PI / 2; top.position.y = .17; const b = M3(new T.BoxGeometry(w, .07, h), mat({c: col(.34, .28, .19), ro: .8, sp: .05}), g); b.position.y = .05; return g;
}

// the same one, on his feet: arms down, long legs. Only ever seen against the light
export function standing() {
  const g = G(), c = [.013, .012, .0125], w = wolf({st: 2, si: 1, cloth: c}), m = H.suit(c, '', 1); g.add(w); for (const q of [-1, 1]) { g.add(H.arm([q * 6.3, 10.6, 0], [q * 7.9, 3.6, .6], [q * 7.4, -3.4, 1.4], m, [2.1, 1.7, 1.25], .30)); const l = M3(new T.CylinderGeometry(2.5, 1.7, 11, 24), m, g); l.position.set(q * 2.5, -6.6, -.2); const h = M3(new T.SphereGeometry(1.5, 20, 14), m, g); h.scale.set(.8, 1.5, .8); h.position.set(q * 7.3, -5.0, 1.5); }
  g.userData = {w, set: w.userData.set}; return g;
}
