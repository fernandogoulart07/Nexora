// The picture engine of EIGHTEEN SECONDS: one lamp with a venetian blind (or words) in front of it, a rim light, smoke that shows the beams,
// and every object lit by the same shader. Everything is offline: a frame is the sum of N moments of the shutter and N points of the lens.
import * as T from '/three/three.module.js';
export {T};
export const W = 1920, H = 1080, PI = Math.PI;
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
export const sm = (t, a, b) => { const k = sg(t, a, b); return k * k * k * (k * (6 * k - 15) + 10); }, out = (t, a, b, p = 4) => 1 - Math.pow(1 - sg(t, a, b), p), inn = (t, a, b, p = 3) => Math.pow(sg(t, a, b), p);
export const back = (t, a, b, s = 1.7) => { const k = sg(t, a, b) - 1; return 1 + (s + 1) * k * k * k + s * k * k; }, hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const v3 = (x, y, z) => new T.Vector3(x, y, z), col = (r, g, b) => new T.Vector3(r, g === undefined ? r : g, b === undefined ? r : b);
export const R = new T.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'});
R.setSize(W, H, false); R.autoClear = false; R.outputColorSpace = T.LinearSRGBColorSpace; T.ColorManagement.enabled = false;
export const NOISE = `
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);} float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+1.),f.x),f.y),f.z);}
float fbm(vec3 p){return .5*vn(p)+.25*vn(p*2.03+7.)+.125*vn(p*4.1+3.)+.0625*vn(p*8.3);}`;
// ---- the light, shared by every material
const tex1 = v => { const t = new T.DataTexture(new Uint8Array([v, v, v, 255]), 1, 1); t.needsUpdate = true; return t; };
export const L = {cP: {value: v3(0, 0, 20)}, kP: {value: v3(-12, 14, 16)}, kD: {value: v3(0, -1, 0)}, kC: {value: col(3, 2.7, 2.2)}, c0: {value: .8}, c1: {value: .95}, gob: {value: tex1(255)}, gM: {value: new T.Matrix4()}, gK: {value: 0}, gS: {value: new T.Vector4(1, 1, 0, 0)},
  rD: {value: v3(.8, .4, -.5)}, rC: {value: col(.9, .8, .7)}, sD: {value: v3(-1, .1, -.3)}, sC: {value: col(0)}, aT: {value: col(.05, .045, .04)}, aB: {value: col(.02, .017, .015)}, pP: {value: v3(0, 0, 0)}, pC: {value: col(0)},
  hM: {value: new T.Matrix4()}, hK: {value: 0}, eK: {value: 1}, eR: {value: 0}, eC: {value: col(1, .9, .74)}, tm: {value: 0}};
export const LIGHT = `
uniform vec3 cP,kP,kD,kC,rD,rC,sD,sC,aT,aB,pP,pC,eC; uniform float c0,c1,gK,hK,eK,eR,tm; uniform sampler2D gob; uniform mat4 gM,hM; uniform vec4 gS;
float gobo(vec3 P){vec4 q=gM*vec4(P,1.);vec2 u=(q.xy/q.w)*gS.xy+gS.zw+.5;return q.w<0.?0.:mix(1.,texture2D(gob,u).r,gK);}
float brim(vec3 P,vec3 l){vec3 p=(hM*vec4(P,1.)).xyz,d=mat3(hM)*l;if(d.y<.02)return 0.;float y=-.5;vec3 q=p;for(int i=0;i<3;i++){q=p+d*max(0.,(y-p.y)/d.y);float f=clamp(q.z/6.6,0.,1.);y=-1.15*f*f;}
 float e=length(q.xz/vec2(6.1,6.6));return p.y>y+.1?0.:smoothstep(1.07,.95,e);}
float sb(vec3 r,vec3 d,vec2 s,float b){vec3 u=normalize(cross(vec3(0,1,0),d)),v=cross(d,u);float z=dot(r,d);vec2 q=vec2(dot(r,u),dot(r,v))/max(z,.02);vec2 k=smoothstep(s+b,s-b,abs(q));return z>0.?k.x*k.y:0.;}
vec3 env(vec3 r,float ro){float a=eR,b=.02+ro*.7;r.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*r.xz;vec3 d=normalize(vec3(-.75,.45,.6));float w=sb(r,d,vec2(.45,.6),b);float ln=mix(smoothstep(-.2,.35,sin(r.y*42.)),.55,clamp(ro*3.,0.,1.));
 float s2=sb(r,normalize(vec3(.95,.1,.2)),vec2(.10,1.1),b),s3=sb(r,normalize(vec3(.1,.95,-.2)),vec2(.7,.25),b);return eC*(w*ln*1.7+s2*1.1+s3*.7+.012+.045*smoothstep(-.3,1.,r.y))*eK;}
vec3 spot(vec3 l,vec3 N,vec3 V,vec3 A,float Ro,float M,float S,float wr){float nl=max((dot(N,l)+wr)/(1.+wr),0.);vec3 h=normalize(l+V);float e=exp2(10.*(1.-Ro)+1.);return A*(1.-M)*nl+S*pow(max(dot(N,h),0.),e)*(e+8.)/26.*mix(vec3(1),A,M)*step(0.,dot(N,l));}
vec3 shade(vec3 P,vec3 N,vec3 V,vec3 A,float Ro,float M,float S,float F,float wr){
 vec3 c=A*(1.-M)*mix(aB,aT,N.y*.5+.5),l=kP-P;l=normalize(l);float w=smoothstep(c0,c1,dot(-l,kD))*gobo(P)*(1.-hK*brim(P,l));
 c+=kC*w*spot(l,N,V,A,Ro,M,S,wr)+rC*spot(rD,N,V,A,Ro,M,S,wr*.3)+sC*spot(sD,N,V,A,Ro,M,S,wr*.3);
 vec3 q=pP-P;float d2=dot(q,q);c+=pC/(1.+d2*.05)*spot(q/sqrt(d2),N,V,A,Ro,M,S,wr);
 float f=pow(1.-max(dot(N,V),0.),4.);c+=F*f*A*8.*(kC*w*.35+rC*max(dot(N,rD),0.)+aT);
 vec3 fr=mix(vec3(.04+.5*f)*S,A+(1.-A)*f*.5,M);return c+env(reflect(-V,N),Ro)*fr;}`;
const VS = `varying vec3 wP,wN,oP;varying vec2 vU;void main(){vU=uv;oP=position;vec4 w=modelMatrix*vec4(position,1.);wP=w.xyz;wN=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`;
const KIND = {plain: '', felt: `float n=fbm(oP*3.),g=vn(oP*38.);A*=.62+.8*n+.28*(g-.5);N=normalize(N+(vec3(vn(oP*26.),vn(oP*26.+9.),vn(oP*26.+17.))-.5)*.30);`,
  rib: `float r=sin(vU.x*2600.);N=normalize(N+vec3(r*.22,0,0));A*=.85+.15*r;`, twill: `float r=sin((oP.x*1.0+oP.y*1.6+oP.z*.6)*46.);A*=.94+.05*r+.5*(fbm(oP*1.4)-.45);N=normalize(N+(vec3(fbm(oP*.9),fbm(oP*.9+5.),fbm(oP*.9+11.))-.47)*.55);`,
  wood: `float g=fbm(vec3(oP.x*.22,oP.y*2.6,1.)),k=vn(vec3(oP.x*.5,oP.y*16.,3.));A*=.35+1.1*g*g*2.2+.22*k;N=normalize(N+vec3(0,(k-.5)*.10,0));Ro=clamp(Ro+.35*(g-.4),.12,1.);`,
  brush: `float r=vn(vec3(atan(oP.y,oP.x)*160.,length(oP.xy)*3.,1.));Ro=clamp(Ro+.16*(r-.5),.05,1.);A*=.92+.16*r;`,
  brick: `vec2 b=oP.xy*vec2(.62,1.7);float ro=floor(b.y);b.x+=.5*mod(ro,2.);vec2 f=fract(b),i=vec2(floor(b.x),ro);float e=smoothstep(.0,.06,f.x)*smoothstep(1.,.94,f.x)*smoothstep(.0,.13,f.y)*smoothstep(1.,.87,f.y);A*=mix(.25,.55+.75*h2(i),e)*(.7+.7*fbm(oP*3.));N=normalize(N+vec3((smoothstep(.12,.0,f.x)-smoothstep(.88,1.,f.x))*-.7,(smoothstep(.2,.0,f.y)-smoothstep(.8,1.,f.y))*-.9,0)+(vec3(fbm(oP*7.),fbm(oP*7.+4.),.5)-.47)*.5);`};
export function mat(o = {}) {
  const u = {...L, alb: {value: o.c || col(.5)}, ro: {value: o.ro ?? .6}, me: {value: o.me || 0}, sp: {value: o.sp ?? .3}, fz: {value: o.fz || 0}, wr: {value: o.wr || 0}, map: {value: o.map || tex1(255)}, em: {value: o.em || col(0)}, al: {value: o.al ?? 1}, uM: {value: o.map ? 1 : 0}};
  return new T.ShaderMaterial({uniforms: u, side: o.side ?? T.DoubleSide, transparent: !!o.tr, depthWrite: o.dw ?? !o.tr, blending: o.add ? T.AdditiveBlending : T.NormalBlending, vertexShader: VS, fragmentShader: NOISE + LIGHT + `
varying vec3 wP,wN,oP;varying vec2 vU;uniform vec3 alb,em;uniform float ro,me,sp,fz,wr,al,uM;uniform sampler2D map;
void main(){vec3 N=normalize(wN)*(gl_FrontFacing?1.:-1.),V=normalize(cP-wP),A=alb;float Ro=ro,a=al;if(uM>.5){vec4 m=texture2D(map,vU);A*=pow(m.rgb,vec3(2.2));a*=m.a;}${KIND[o.k || 'plain']}${o.fs || ''}
 gl_FragColor=vec4(shade(wP,N,V,A,Ro,me,sp,fz,wr)+em*${o.map ? 'pow(texture2D(map,vU).rgb,vec3(2.2))' : 'vec3(1)'},a);}`});
}
export const cvs = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f && f(c.getContext('2d'), w, h); return c; };
export const ctex = (c, an = 8) => { const t = new T.CanvasTexture(c); t.anisotropy = an; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; return t; };
export function surf(f, nu, nv, closed) {                                     // f(u, v) → [x, y, z]
  const p = [], uv = [], ix = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { p.push(...f(i / nu, j / nv)); uv.push(i / nu, j / nv); }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; ix.push(a, b, c, b, d, c); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  if (closed) { const n = g.attributes.normal; for (let j = 0; j <= nv; j++) { const a = j * (nu + 1), b = a + nu, q = v3(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize(); n.setXYZ(a, q.x, q.y, q.z); n.setXYZ(b, q.x, q.y, q.z); } }
  return g;
}
export const M3 = (g, m, p) => { const o = new T.Mesh(g, m); p && p.add(o); return o; };
// ---- the lamp: where it is, where it looks, what is in front of it
const lampCam = new T.PerspectiveCamera(40, 1, 1, 200);
export function lamp(p, to, o = {}) { L.kP.value.set(...p); lampCam.position.set(...p); lampCam.up.set(0, 1, .001); lampCam.lookAt(...to); lampCam.updateMatrixWorld(); lampCam.matrixWorldInverse.copy(lampCam.matrixWorld).invert(); L.gM.value.multiplyMatrices(lampCam.projectionMatrix, lampCam.matrixWorldInverse);
  L.kD.value.set(...to).sub(L.kP.value).normalize(); const c = o.cone || 20; L.c0.value = Math.cos((c + (o.soft ?? 6)) * PI / 180); L.c1.value = Math.cos(c * PI / 180); L.kC.value.set(1.25, 1.10, .86).multiplyScalar(o.k ?? 1); if (o.c) L.kC.value.set(...o.c); L.gob.value = o.g || white; L.gK.value = o.g ? (o.gk ?? 1) : 0; L.gS.value.set(o.sx || 1, o.sy || 1, o.x || 0, o.y || 0); }
export const white = tex1(255);
export function lights(o) { L.rD.value.set(...(o.rd || [.8, .4, -.5])).normalize(); L.rC.value.set(...(o.rc || [0, 0, 0])); L.sD.value.set(...(o.sd || [-1, .1, -.3])).normalize(); L.sC.value.set(...(o.sc || [0, 0, 0])); L.aT.value.set(...(o.at || [.03, .027, .024])); L.aB.value.set(...(o.ab || [.012, .01, .009]));
  L.pP.value.set(...(o.pp || [0, 0, 0])); L.pC.value.set(...(o.pc || [0, 0, 0])); L.eK.value = o.ek ?? 1; L.eR.value = o.er || 0; L.hK.value = o.hk || 0; }
export const blinds = ctex(cvs(1024, 1024, (c, w, h) => { c.fillStyle = '#000'; c.fillRect(0, 0, w, h); c.filter = 'blur(5px)'; c.fillStyle = '#fff'; for (let i = 0; i < 13; i++) c.fillRect(130, 90 + i * 66, w - 260, 34); c.fillStyle = '#000'; c.fillRect(w * .36, 0, 10, h); c.fillRect(w * .66, 0, 10, h); }));
// ---- passes
const hf = {type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false};
const rt = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, {...hf, ...o}), SC = .8334, rS = rt(Math.round(W * SC), Math.round(H * SC), {depthBuffer: true}), rA = rt(Math.round(W * SC), Math.round(H * SC), {type: T.FloatType}), rV = rt(W >> 2, H >> 2), rG = [1, 2, 3, 4, 5].map(k => [rt(W >> k, H >> k), rt(W >> k, H >> k)]);
const qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), qm = new T.Mesh(new T.PlaneGeometry(2, 2)); qm.frustumCulled = false; qs.add(qm);
const pass = (fs, u, o = {}) => new T.ShaderMaterial({uniforms: u, depthTest: false, depthWrite: false, blending: o.add ? T.CustomBlending : T.NoBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendEquation: T.AddEquation, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0,1);}', fragmentShader: 'varying vec2 v;' + fs});
const run = (m, to) => { qm.material = m; R.setRenderTarget(to); R.render(qs, qc); };
const pAdd = pass('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(texture2D(a,v).rgb*k,1.);}', {a: {value: null}, k: {value: 1}}, {add: 1});
const pBlur = pass('uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 c=vec3(0);float w=0.;for(int i=-6;i<=6;i++){float g=exp(-float(i*i)/14.);vec3 s=texture2D(a,v+d*float(i)).rgb;s=th>0.?max(s-th,0.)*min(1.,1.):s;c+=s*g;w+=g;}gl_FragColor=vec4(c/w,1.);}', {a: {value: null}, d: {value: new T.Vector2()}, th: {value: 0}});
const pVol = pass(NOISE + LIGHT + `uniform mat4 iV;uniform float dn,z0,z1,sd;void main(){vec4 f=iV*vec4(v*2.-1.,1.,1.);vec3 d=normalize(f.xyz/f.w-cP);float j=h2(gl_FragCoord.xy+sd);vec3 c=vec3(0);for(int i=0;i<22;i++){float z=mix(z0,z1,(float(i)+j)/22.);vec3 P=cP+d*z;vec3 l=normalize(kP-P);float w=smoothstep(c0,c1,dot(-l,kD));if(w>.0){w*=gobo(P);float s=fbm(P*.34+vec3(tm*.10,-tm*.16,tm*.05));c+=kC*w*smoothstep(.22,.75,s);}
 vec3 q=pP-P;c+=pC*.12/(1.+dot(q,q)*.10);}gl_FragColor=vec4(c/22.*dn*.42,1.);}`, {...L, iV: {value: new T.Matrix4()}, dn: {value: 0}, z0: {value: 6}, z1: {value: 40}, sd: {value: 0}});
export const F = {ex: {value: 1}, bl: {value: .5}, vg: {value: 1}, gr: {value: 1}, fl: {value: 0}, rd: {value: 0}, ir: {value: new T.Vector3(.5, .5, 3)}, bk: {value: 0}, sh: {value: new T.Vector2()}, ab: {value: .0}, sp: {value: 1}, ry: {value: new T.Vector4(.5, .5, 0, 0)}};
const pEnd = pass(NOISE + `uniform sampler2D a,vl,ov,b1,b2,b3,b4,b5;uniform float ex,bl,vg,gr,fl,rd,bk,t,ab,sp;uniform vec3 ir;uniform vec2 sh;uniform vec4 ry;
vec3 tone(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 ramp(float x){vec3 c=mix(vec3(7,5,4),vec3(38,27,20),smoothstep(0.,.18,x));c=mix(c,vec3(118,90,64),smoothstep(.12,.45,x));c=mix(c,vec3(205,174,130),smoothstep(.40,.72,x));return mix(c,vec3(253,241,214),smoothstep(.66,1.,x))/255.;}
vec3 rramp(float x){vec3 c=mix(vec3(.05,.01,.01),vec3(.42,.02,.03),smoothstep(0.,.25,x));c=mix(c,vec3(.80,.045,.055),smoothstep(.2,.60,x));return mix(c,vec3(1.,.42,.30),smoothstep(.72,1.05,x));}
vec3 get(vec2 u){return texture2D(a,u).rgb;}
void main(){vec2 q=v-.5,u=(v+sh-.5)*.985+.5;float r2=dot(q*vec2(1.78,1.),q*vec2(1.78,1.));vec2 d=q*ab*(.3+r2);vec3 c=vec3(get(u-d).r,get(u).g,get(u+d).b);
 if(ry.z>0.){vec2 dd=(ry.xy-u)/34.;vec2 p=u+dd*h2(gl_FragCoord.xy+t);vec3 s=vec3(0);float w=1.;for(int i=0;i<34;i++){s+=max(texture2D(b2,p).rgb-ry.w,0.)*w;w*=.955;p+=dd;}c+=s/16.*ry.z;}
 c+=texture2D(vl,u).rgb;vec3 g=texture2D(b1,u).rgb*.5+texture2D(b2,u).rgb*.6+texture2D(b3,u).rgb*.7+texture2D(b4,u).rgb*.8+texture2D(b5,u).rgb*.8;c+=g*bl*.34;c*=ex;
 float m=max(c.g,c.b),red=clamp((c.r-m)/max(c.r,.002)*1.7-.42,0.,1.);c=tone(c*.9);c=pow(c,vec3(1./2.05));float x=dot(c,vec3(.36,.5,.14));x=mix(x,x*x*(3.-2.*x),.55);vec3 o=mix(ramp(x),rramp(clamp(max(x*1.15,c.r*.92),0.,1.)),red);o=mix(c*c*(3.-2.*c),o,sp);
 o*=mix(1.,smoothstep(1.25,.12,r2*.92),vg*.85);
 float ii=length((v-ir.xy)*vec2(1.7778,1.)),im=smoothstep(ir.z,ir.z-.012,ii);o*=im;vec4 k=texture2D(ov,v+sh*1.4);o=mix(o,k.rgb/max(k.a,.001),k.a);
 float n=h2(gl_FragCoord.xy*.71+fract(t*7.13)*913.)-.5,n2=vn(vec3(gl_FragCoord.xy*.42,floor(t*24.)*3.7))-.5;o+=(n*.040+n2*.05)*gr*(1.-.55*x)*max(im,k.a);
 o=mix(o,vec3(.99,.93,.80),fl);o=mix(o,vec3(.72,.03,.04),rd);
 o*=1.-bk;gl_FragColor=vec4(o,1.);}`,
  {a: {value: rA.texture}, vl: {value: rV.texture}, ov: {value: null}, b1: {value: rG[0][0].texture}, b2: {value: rG[1][0].texture}, b3: {value: rG[2][0].texture}, b4: {value: rG[3][0].texture}, b5: {value: rG[4][0].texture}, t: {value: 0}, ...F});
export const cam = new T.PerspectiveCamera(24, W / H, .1, 400), scene = new T.Scene();
export const OV = cvs(W, H), ov = OV.getContext('2d'); const ovT = new T.CanvasTexture(OV); ovT.premultiplyAlpha = true; ovT.minFilter = T.LinearFilter; ovT.generateMipmaps = false; pEnd.uniforms.ov.value = ovT;
const hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
// view: {p, to, up, fov, foc (distance in focus), ap (size of the lens)}, vol: smoke
export function render(t, moment, N, shutter = .5) {
  R.setRenderTarget(rA); R.setClearColor(0, 0); R.clear(); let V;
  for (let i = 0; i < N; i++) {
    V = moment(t + (N > 1 ? (i + .5) / N - .5 : 0) * shutter / 60); L.tm.value = t;
    cam.fov = V.fov || 24; cam.up.set(...(V.up || [0, 1, 0])); cam.position.set(...V.p); cam.lookAt(...V.to); if (V.roll) cam.rotateZ(V.roll); cam.updateMatrixWorld();
    const a = hal(i + 1, 2) * 2 * PI, r = Math.sqrt(hal(i + 1, 3)), ap = V.ap || 0, dx = Math.cos(a) * r * ap, dy = Math.sin(a) * r * ap, f = V.foc || 20;
    L.cP.value.copy(cam.position); cam.translateX(dx); cam.translateY(dy); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    const e = cam.projectionMatrix.elements, hh = Math.tan(cam.fov * PI / 360), jx = (hal(i + 1, 5) - .5) * 2 / W, jy = (hal(i + 1, 7) - .5) * 2 / H; e[8] += -dx / (f * hh * W / H) + jx; e[9] += -dy / (f * hh) + jy; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    R.setRenderTarget(rS); R.setClearColor(0, 1); R.clear(); R.render(scene, cam); pAdd.uniforms.a.value = rS.texture; pAdd.uniforms.k.value = 1 / N; run(pAdd, rA);
  }
  cam.updateProjectionMatrix(); if (V.vol) { const u = pVol.uniforms; u.iV.value.copy(cam.matrixWorld).multiply(cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()); u.dn.value = V.vol; u.z0.value = V.v0 || 6; u.z1.value = V.v1 || 40; u.sd.value = Math.floor(t * 60) % 97; run(pVol, rV); } else { R.setRenderTarget(rV); R.setClearColor(0, 1); R.clear(); }
  let src = rA.texture; rG.forEach(([a, b], k) => { const u = pBlur.uniforms; u.a.value = src; u.th.value = k ? 0 : (V.th ?? .75); u.d.value.set(1.1 / a.width, 0); run(pBlur, b); u.a.value = b.texture; u.th.value = 0; u.d.value.set(0, 1.1 / a.height); run(pBlur, a); src = a.texture; });
  ovT.needsUpdate = true; pEnd.uniforms.t.value = t; run(pEnd, null); R.setRenderTarget(null);
}
