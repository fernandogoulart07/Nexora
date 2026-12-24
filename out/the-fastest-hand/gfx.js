// The picture engine, fifth generation (before: ../eighteen-seconds, ../the-boss, ../the-music-box, ../the-suspect). One lamp with something in front of
// it and real shadows, a rim light, smoke, black lacquer that mirrors, small flames, drops of rain. New: crowds (one figure drawn hundreds of
// times, each with its own light and its own fire), porcelain, wet asphalt, and figures that pass in front of the lamp and cross her face.
import * as T from '/three/three.module.js';
export {T};
export const W = 1920, H = 1080, PI = Math.PI;
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
export const sm = (t, a, b) => { const k = sg(t, a, b); return k * k * k * (k * (6 * k - 15) + 10); }, out = (t, a, b, p = 4) => 1 - Math.pow(1 - sg(t, a, b), p), inn = (t, a, b, p = 3) => Math.pow(sg(t, a, b), p);
export const back = (t, a, b, s = 1.7) => { const k = sg(t, a, b) - 1; return 1 + (s + 1) * k * k * k + s * k * k; }, hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const v3 = (x, y, z) => new T.Vector3(x, y, z), col = (r, g, b) => new T.Vector3(r, g === undefined ? r : g, b === undefined ? r : b);
export const R = new T.WebGLRenderer({canvas: document.getElementById('gl'), antialias: false, preserveDrawingBuffer: true, alpha: true, premultipliedAlpha: true, powerPreference: 'high-performance'});
R.setSize(W, H, false); R.autoClear = false; R.outputColorSpace = T.LinearSRGBColorSpace; T.ColorManagement.enabled = false;
export const NOISE = `
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);} float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=p-i,a=fract(i*.1031),b=fract((i+1.)*.1031),u=a*(a+31.32),w=b*(b+31.32);f=f*f*(3.-2.*f);vec4 X=vec4(a.x,b.x,a.x,b.x),Z=vec4(a.z,a.z,b.z,b.z),q=2.*X*Z+31.32*(X+Z),r=q+u.y,s=q+w.y,h=fract((X+a.y+2.*r)*(Z+r)),k=fract((X+b.y+2.*s)*(Z+s)),m=mix(h,k,f.y);vec2 n=mix(m.xz,m.yw,f.x);return mix(n.x,n.y,f.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
vec3 vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h33(i),h33(i+vec3(1,0,0)),f.x),mix(h33(i+vec3(0,1,0)),h33(i+vec3(1,1,0)),f.x),f.y),mix(mix(h33(i+vec3(0,0,1)),h33(i+vec3(1,0,1)),f.x),mix(h33(i+vec3(0,1,1)),h33(i+1.),f.x),f.y),f.z)-.5;}
float n1(float x){float i=floor(x),f=fract(x);return mix(h1(i),h1(i+1.),f*f*(3.-2.*f));}
float fbm(vec3 p){return .5*vn(p)+.25*vn(p*2.03+7.)+.125*vn(p*4.1+3.)+.0625*vn(p*8.3);}`;
// ---- the light, shared by every material
const tex1 = v => { const t = new T.DataTexture(new Uint8Array([v, v, v, 255]), 1, 1); t.needsUpdate = true; return t; };
export const L = {cP: {value: v3(0, 0, 20)}, kP: {value: v3(-12, 14, 16)}, kD: {value: v3(0, -1, 0)}, kC: {value: col(3, 2.7, 2.2)}, c0: {value: .8}, c1: {value: .95}, gob: {value: tex1(255)}, gM: {value: new T.Matrix4()}, gK: {value: 0}, gS: {value: new T.Vector4(1, 1, 0, 0)},
  rD: {value: v3(.8, .4, -.5)}, rC: {value: col(.9, .8, .7)}, sD: {value: v3(-1, .1, -.3)}, sC: {value: col(0)}, aT: {value: col(.05, .045, .04)}, aB: {value: col(.02, .017, .015)}, pP: {value: v3(0, 0, 0)}, pC: {value: col(0)},
  hM: {value: new T.Matrix4()}, hK: {value: 0}, eK: {value: 1}, eR: {value: 0}, eC: {value: col(1, .9, .74)}, tm: {value: 0},
  sT: {value: null}, sM: {value: new T.Matrix4()}, sK: {value: 0}, sR: {value: .002}, si: {value: 0}, mT: {value: null}, mM: {value: new T.Matrix4()}, lP: {value: [...Array(6)].map(() => v3(0, 0, 0))}, lC: {value: [...Array(6)].map(() => col(0))}};
export const LIGHT = `
#define ON(c) for(int g_=0;g_<1&&(c);g_++)
uniform vec3 cP,kP,kD,kC,rD,rC,sD,sC,aT,aB,pP,pC,eC; uniform float c0,c1,gK,hK,eK,eR,tm; uniform sampler2D gob,sT,mT; uniform mat4 gM,hM,sM,mM; uniform vec4 gS; uniform float sK,sR,si; uniform vec3 lP[6],lC[6];
float hS=1.;                                                                          // what the hair takes from the lamp (mandy.js)
float shadow(vec3 P){if(sK<=0.)return 1.;vec4 q=sM*vec4(P,1.);vec2 u=q.xy/q.w*.5+.5;if(q.w<0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.)return 1.;float d=distance(P,kP),s=0.,a=6.283*h2(gl_FragCoord.xy+si*19.7);for(int i=0;i<6;i++){float r=sqrt((float(i)+.5)/6.);a+=2.39996;s+=step(d-.07,texture2D(sT,u+vec2(cos(a),sin(a))*r*sR).r);}return mix(1.,s/6.,sK);}
float gobo(vec3 P){vec4 q=gM*vec4(P,1.);vec2 u=(q.xy/q.w)*gS.xy+gS.zw+.5;return q.w<0.?0.:mix(1.,texture2D(gob,u).r,gK);}
float brim(vec3 P,vec3 l){vec3 p=(hM*vec4(P,1.)).xyz,d=mat3(hM)*l;if(d.y<.02)return 0.;float y=-.5;vec3 q=p;for(int i=0;i<3;i++){q=p+d*max(0.,(y-p.y)/d.y);float f=clamp(q.z/6.6,0.,1.);y=-1.15*f*f;}
 float e=length(q.xz/vec2(6.1,6.6));return p.y>y+.1?0.:smoothstep(1.07,.95,e);}
float sb(vec3 r,vec3 d,vec2 s,float b){vec3 u=normalize(cross(vec3(0,1,0),d)),v=cross(d,u);float z=dot(r,d);vec2 q=vec2(dot(r,u),dot(r,v))/max(z,.02);vec2 k=smoothstep(s+b,s-b,abs(q));return z>0.?k.x*k.y:0.;}
vec3 env(vec3 r,float ro){float a=eR,b=.02+ro*.7;r.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*r.xz;vec3 d=normalize(vec3(-.75,.45,.6));float w=sb(r,d,vec2(.45,.6),b);float ln=mix(smoothstep(-.2,.35,sin(r.y*42.)),.55,clamp(ro*3.,0.,1.));
 float s2=sb(r,normalize(vec3(.95,.1,.2)),vec2(.10,1.1),b),s3=sb(r,normalize(vec3(.1,.95,-.2)),vec2(.7,.25),b);return eC*(w*ln*1.7+s2*1.1+s3*.7+.012+.045*smoothstep(-.3,1.,r.y))*eK;}
float lit(vec3 c){return max(c.x,max(c.y,c.z));}
vec3 spot(vec3 l,vec3 N,vec3 V,vec3 A,float Ro,float M,float S,float wr){float nl=max((dot(N,l)+wr)/(1.+wr),0.);vec3 h=normalize(l+V);float e=exp2(10.*(1.-Ro)+1.);return A*(1.-M)*nl+S*pow(max(dot(N,h),0.),e)*(e+8.)/26.*mix(vec3(1),A,M)*step(0.,dot(N,l));}
vec3 dif_,glo_;float e_;vec3 spt(vec3 l,vec3 N,vec3 V,float wr){float d=dot(N,l),nl=max((d+wr)/(1.+wr),0.);return dif_*nl+glo_*exp2(e_*log2(max(dot(N,normalize(l+V)),1e-6)))*step(0.,d);}
vec3 shade(vec3 P,vec3 N,vec3 V,vec3 A,float Ro,float M,float S,float F,float wr){
 vec3 c=A*(1.-M)*mix(aB,aT,N.y*.5+.5),l=kP-P;e_=exp2(10.*(1.-Ro)+1.);dif_=A*(1.-M);glo_=S*(e_+8.)/26.*mix(vec3(1),A,M);l=normalize(l);float w=smoothstep(c0,c1,dot(-l,kD))*hS;ON(w>0.){w*=gobo(P);ON(hK>0.)w*=1.-hK*brim(P,l);ON(w>.0004){w*=shadow(P+N*.05);c+=kC*w*spt(l,N,V,wr);}}
 ON(lit(rC)>0.)c+=rC*spt(rD,N,V,wr*.3);ON(lit(sC)>0.)c+=sC*spt(sD,N,V,wr*.3);
 ON(lit(pC)>0.){vec3 q=pP-P;float d2=dot(q,q);c+=pC/(1.+d2*.05)*spt(q/sqrt(d2),N,V,wr);}
 
#ifdef MANY
 for(int i=0;i<MANY;i++)ON(lit(lC[i])>0.){vec3 g=lP[i]-P;float e=dot(g,g);c+=lC[i]/(1.+e*.16)*spt(g/sqrt(e),N,V,wr);}
#endif
 float f=pow(1.-max(dot(N,V),0.),4.);c+=F*f*A*8.*(kC*w*.35+rC*max(dot(N,rD),0.)+aT);
 vec3 fr=mix(vec3(.04+.5*f)*S,A+(1.-A)*f*.5,M);return c+env(reflect(-V,N),Ro)*fr;}`;
// drops of rain that stayed on a cloth: round, wet, and each with its own small light
const WET = `{vec3 p=oP*WD,ip=floor(p);for(int i=0;i<8;i++){vec3 o=vec3(i&1,(i>>1)&1,(i>>2)&1)+floor(fract(p)-.5);float k=h3(ip+o+3.);if(k>.46)continue;vec3 g=fract(p)-o-vec3(h3(ip+o),h3(ip+o+31.),h3(ip+o+57.))*.7-.15;float R=.10+.26*k,d=length(g);if(d<R){float e=smoothstep(R,R*.75,d);N=normalize(mix(N,normalize(N+g/R*1.15),e));Ro=mix(Ro,.07,e);S_=mix(S_,1.7,e);A*=mix(1.,.55,e);}}}`;
// vI: what each figure of a crowd carries: its own light, how burnt it is (0…1), a seed, how much of the lamp it gets
const INST = `mat4 mm=modelMatrix;
#ifdef USE_INSTANCING
 mm=modelMatrix*instanceMatrix;
#endif
`, VS = `varying vec3 wP,wN,oP;varying vec2 vU;varying vec4 vI;
#ifdef USE_INSTANCING
attribute vec4 ip;
#endif
void main(){vU=uv;oP=position;${INST}vI=vec4(0,0,0,1);
#ifdef USE_INSTANCING
 vI=ip;
#endif
 vec3 pos=position,nor=normal;/*MOVE*/vec4 w=mm*vec4(pos,1.);wP=w.xyz;wN=mat3(mm)*nor;gl_Position=projectionMatrix*viewMatrix*w;}`;
const KIND = {plain: '', felt: `mat3 RT=mat3(.80,.36,.48,-.60,.48,.64,.0,-.80,.60);vec3 q=RT*oP;float e=fwidth(q.x)+fwidth(q.y)+fwidth(q.z);vec3 a=vn3(q*17.)*smoothstep(.10,.03,e),b=vn3(q*43.+9.)*smoothstep(.045,.014,e),c=vn3(vec3(q.x*30.,q.y*130.,q.z*70.))*smoothstep(.022,.006,e);
   A*=.80+.34*fbm(oP*1.4)+.22*a.x+.20*b.x+.22*c.x;N=normalize(N+a*.13+b*.17+c*.16+(vec3(vn(oP*1.1),vn(oP*1.1+5.),vn(oP*1.1+8.))-.5)*.14);`,          // wool pressed: a nap, not grains
  rib: `float q=vU.x*RIB,e=fwidth(q),k=smoothstep(2.4,.8,e),r=sin(q)*k;N=normalize(N+vec3(r*.07,0,0));A*=.94+.05*r;{float y=abs(vU.y-.5)*2.;A*=mix(1.,.62,smoothstep(.93,.97,y)*smoothstep(1.,.985,y));A*=.90+.16*vn(vec3(vU.x*60.,vU.y*2.5,3.));N=normalize(N+vec3(0,(vn(vec3(vU.x*46.,vU.y*3.,1.))-.5)*.16,0));}`,
  twill: `vec2 q=vec2(oP.x-oP.z*.7*(oP.x<0.?-1.:1.),oP.y);float d=(q.x*.8+q.y)*150.,e=fwidth(d),k=smoothstep(1.5,.55,e),r=sin(d);vec3 w=vn3(vec3(oP.x,oP.y,oP.z)*.85),y=vn3(oP*58.)*smoothstep(.05,.014,fwidth(oP.x)+fwidth(oP.y)+fwidth(oP.z));A*=.98+.07*k*r+.30*w.x+.13*y.x;N=normalize(N+k*r*vec3(.045,-.035,0.)+w*.34+y*.10);`,
  leather: `float c=0.,m=9.;vec3 p=oP*LS,ip=floor(p),v=vec3(0);for(int i=0;i<8;i++){vec3 o=vec3(i&1,(i>>1)&1,(i>>2)&1)+floor(fract(p)-.5),g=o+vec3(h3(ip+o),h3(ip+o+31.),h3(ip+o+57.))*.8+.1-fract(p);float d=dot(g,g);if(d<m){c=m;m=d;v=g;}else c=min(c,d);}float cr=smoothstep(.0,.16,sqrt(c)-sqrt(m));A*=mix(.72,1.,cr)*(.8+.5*fbm(oP*.9));N=normalize(N+v*(1.-cr)*.08*step(m,9.)+(vec3(fbm(oP*1.6),fbm(oP*1.6+5.),fbm(oP*1.6+11.))-.47)*.26);Ro=clamp(Ro+.10*(1.-cr)+.25*(fbm(oP*1.2)-.45),.08,1.);`,
  wood: `float g=fbm(vec3(oP.x*.22,oP.y*2.6,1.)),k=vn(vec3(oP.x*.5,oP.y*16.,3.));A*=.35+1.1*g*g*2.2+.22*k;N=normalize(N+vec3(0,(k-.5)*.10,0));Ro=clamp(Ro+.35*(g-.4),.12,1.);`,
  brush: `float r=vn(vec3(atan(oP.y,oP.x)*160.,length(oP.xy)*3.,1.));Ro=clamp(Ro+.16*(r-.5),.05,1.);A*=.92+.16*r;`,
  brick: `vec2 b=oP.xy*vec2(.62,1.7);float ro=floor(b.y);b.x+=.5*mod(ro,2.);vec2 f=fract(b),i=vec2(floor(b.x),ro);float e=smoothstep(.0,.06,f.x)*smoothstep(1.,.94,f.x)*smoothstep(.0,.13,f.y)*smoothstep(1.,.87,f.y);A*=mix(.25,.55+.75*h2(i),e)*(.7+.7*fbm(oP*3.));N=normalize(N+vec3((smoothstep(.12,.0,f.x)-smoothstep(.88,1.,f.x))*-.7,(smoothstep(.2,.0,f.y)-smoothstep(.8,1.,f.y))*-.9,0)+(vec3(fbm(oP*7.),fbm(oP*7.+4.),.5)-.47)*.5);`};
// black lacquer: what stands on it, seen in it, softer the further it is from the table and broken by the unevenness of the varnish
const MIR = `{vec4 q=mM*vec4(wP,1.);vec2 u=q.xy/q.w,w=(vec2(fbm(wP*1.9),fbm(wP*1.9+7.))-.47)*.012+N.xz*MW;vec3 r=vec3(0);float a=6.283*h2(gl_FragCoord.xy+si*7.3);for(int i=0;i<5;i++){a+=2.39996;r+=min(texture2D(mT,u+w+vec2(cos(a),sin(a))*sqrt((float(i)+.5)/5.)*.0045*(1.+3.*Ro)).rgb,vec3(6.));}float f=pow(1.-max(dot(normalize(cP-wP),vec3(0,1,0)),0.),3.);C+=r/5.*MK*(.32+.68*f)*mix(.72,1.12,fbm(wP*.55+3.));}`;
// a figure made of flash paper: the edge of the fire runs over it and nothing is left behind
const BURN = `vec3 burn=vec3(0);if(vI.y>0.){float n=fbm(oP*1.7+vI.z*31.)*.75+.25*fbm(oP*6.+vI.z*7.)+.16*(oP.y/5.),b=vI.y*1.12-.02;if(n<b-.02)discard;float e=smoothstep(b+.16,b-.01,n);burn=vec3(7.,4.3,1.9)*e*e*e*e+vec3(1.9,.62,.16)*e;A*=1.-.95*smoothstep(b+.26,b+.05,n);}`;
export const MANY_ = {n: 0};                                                  // small flames that every new material is lit by
export function mat(o = {}) {
  const u = {...L, alb: {value: o.c || col(.5)}, ro: {value: o.ro ?? .6}, me: {value: o.me || 0}, sp: {value: o.sp ?? .3}, fz: {value: o.fz || 0}, wr: {value: o.wr || 0}, map: {value: o.map || tex1(255)}, em: {value: o.em || col(0)}, al: {value: o.al ?? 1}, uM: {value: o.map ? 1 : 0}, ...(o.u || {})};
  return new T.ShaderMaterial({userData: {kit: 1, vs: o.vs}, uniforms: u, defines: o.many || MANY_.n ? {MANY: o.many === 1 ? 6 : o.many || MANY_.n} : {}, side: o.side ?? T.DoubleSide, transparent: !!o.tr, depthWrite: o.dw ?? !o.tr, blending: o.add ? T.AdditiveBlending : T.NormalBlending, vertexShader: (o.vs ? NOISE : '') + (o.at || '') + VS.replace('/*MOVE*/', o.vs || ''), fragmentShader: NOISE + LIGHT + `
varying vec3 wP,wN,oP;varying vec2 vU;varying vec4 vI;uniform vec3 alb,em;uniform float ro,me,sp,fz,wr,al,uM;uniform sampler2D map;${o.fu || ''}
void main(){vec3 N=normalize(wN)*(gl_FrontFacing?1.:-1.),V=normalize(cP-wP),A=alb;float Ro=ro,a=al,S_=sp,Me=me;vec3 Em=vec3(0);if(uM>.5){vec4 m=texture2D(map,vU);A*=pow(m.rgb,vec3(2.2));a*=m.a;}{${KIND[o.k || 'plain'].replace(/LS/g, (o.ls || 7).toFixed(2)).replace(/RIB/g, (o.rib || 1500).toFixed(1))}}${o.wet ? WET.replace('WD', o.wet.toFixed(2)) : ''}${o.fs || ''}
 ${o.inst ? BURN : ''}vec3 C=(shade(wP,N,V,A,Ro,Me,S_,fz,wr)+Em)${o.inst ? '*vI.w+(A+.035+.25*pow(1.-max(dot(N,V),0.),2.))*(vI.x>0.?vI.x*vec3(1.35,.98,.52):-vI.x*vec3(1.7,.05,.045))+burn' : ''}+em*${o.map ? 'pow(texture2D(map,vU).rgb,vec3(2.2))' : 'vec3(1)'};${o.mir ? MIR.replace('MK', o.mir.toFixed(3)).replace('MW', (o.mw ?? .02).toFixed(3)) : ''}${o.post || ''}
 gl_FragColor=vec4(C,a);}`});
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
export const M3 = (g, m, p) => { const o = new T.Mesh(g, m); if (!m.transparent) o.layers.enable(1); p && p.add(o); return o; };      // layer 1: what throws a shadow
// ---- the lamp: where it is, where it looks, what is in front of it
const lampCam = new T.PerspectiveCamera(40, 1, 1, 200);
const shCam = new T.PerspectiveCamera(60, 1, 1, 200); shCam.layers.set(1);
export function lamp(p, to, o = {}) { const cn = (o.cone || 20) + (o.soft ?? 6); shCam.fov = Math.min(110, 2 * cn + 2); shCam.position.set(...p); shCam.up.set(0, 1, .001); shCam.lookAt(...to); shCam.updateProjectionMatrix(); shCam.updateMatrixWorld(); shCam.matrixWorldInverse.copy(shCam.matrixWorld).invert(); L.sM.value.multiplyMatrices(shCam.projectionMatrix, shCam.matrixWorldInverse); L.sK.value = o.sh ?? 1; L.sR.value = o.sr ?? .0035; L.kP.value.set(...p); lampCam.position.set(...p); lampCam.up.set(0, 1, .001); lampCam.lookAt(...to); lampCam.updateMatrixWorld(); lampCam.matrixWorldInverse.copy(lampCam.matrixWorld).invert(); L.gM.value.multiplyMatrices(lampCam.projectionMatrix, lampCam.matrixWorldInverse);
  L.kD.value.set(...to).sub(L.kP.value).normalize(); const c = o.cone || 20; L.c0.value = Math.cos((c + (o.soft ?? 6)) * PI / 180); L.c1.value = Math.cos(c * PI / 180); L.kC.value.set(1.25, 1.10, .86).multiplyScalar(o.k ?? 1); if (o.c) L.kC.value.set(...o.c); L.gob.value = o.g || white; L.gK.value = o.g ? (o.gk ?? 1) : 0; L.gS.value.set(o.sx || 1, o.sy || 1, o.x || 0, o.y || 0); }
export const white = tex1(255);
export function lights(o) { L.rD.value.set(...(o.rd || [.8, .4, -.5])).normalize(); L.rC.value.set(...(o.rc || [0, 0, 0])); L.sD.value.set(...(o.sd || [-1, .1, -.3])).normalize(); L.sC.value.set(...(o.sc || [0, 0, 0])); L.aT.value.set(...(o.at || [.03, .027, .024])); L.aB.value.set(...(o.ab || [.012, .01, .009]));
  L.pP.value.set(...(o.pp || [0, 0, 0])); L.pC.value.set(...(o.pc || [0, 0, 0])); L.eK.value = o.ek ?? 1; L.eR.value = o.er || 0; L.hK.value = o.hk || 0; L.lC.value.forEach((c, i) => { const q = (o.fl || [])[i]; if (q) { L.lP.value[i].set(q[0], q[1], q[2]); c.set(q[3], q[4], q[5]); } else c.set(0, 0, 0); }); }
export const blinds = ctex(cvs(1024, 1024, (c, w, h) => { c.fillStyle = '#000'; c.fillRect(0, 0, w, h); c.filter = 'blur(5px)'; c.fillStyle = '#fff'; for (let i = 0; i < 13; i++) c.fillRect(130, 90 + i * 66, w - 260, 34); c.fillStyle = '#000'; c.fillRect(w * .36, 0, 10, h); c.fillRect(w * .66, 0, 10, h); }));
// ---- passes
const hf = {type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false};
const rt = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, {...hf, ...o}), SC = .8334, rS = rt(Math.round(W * SC), Math.round(H * SC), {depthBuffer: true, depthTexture: new T.DepthTexture(Math.round(W * SC), Math.round(H * SC), T.UnsignedIntType)}), rA = rt(Math.round(W * SC), Math.round(H * SC), {type: T.FloatType}), rV = rt(W >> 2, H >> 2), rG = [1, 2, 3, 4, 5].map(k => [rt(W >> k, H >> k), rt(W >> k, H >> k)]);
const rH = rt(1536, 1536, {type: T.FloatType, depthBuffer: true, minFilter: T.NearestFilter, magFilter: T.NearestFilter}), rM = rt(W >> 1, H >> 1, {depthBuffer: true}); L.sT.value = rH.texture; L.mT.value = rM.texture;
const dM = new T.ShaderMaterial({uniforms: {kP: L.kP}, side: T.DoubleSide, vertexShader: `varying vec3 w;void main(){${INST}vec4 p=mm*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`, fragmentShader: 'uniform vec3 kP;varying vec3 w;void main(){gl_FragColor=vec4(distance(w,kP),0,0,1);}'}), mCam = new T.PerspectiveCamera();
const dZ = new T.ShaderMaterial({side: T.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4, vertexShader: `void main(){${INST}vec4 p=mm*vec4(position,1.);gl_Position=projectionMatrix*viewMatrix*p;}`, fragmentShader: 'void main(){gl_FragColor=vec4(1.);}'}), seen_ = new WeakMap();
const front = () => scene.traverseVisible(o => { if (!o.isMesh || seen_.get(o) === o.material) return; seen_.set(o, o.material); const m = o.material, ok = o.layers.isEnabled(0) && m.isShaderMaterial && !m.transparent && m.depthWrite && !m.fragmentShader.includes('discard') && !/\b(pos|wP|gl_Position)\s*[+*-]?=/.test(m.userData.vs || '') && m.userData.kit; if (ok) o.layers.enable(3); else o.layers.disable(3); });
const FAR = new T.Color(1e4, 1e4, 1e4); const qs = new T.Scene(), qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), qm = new T.Mesh(new T.PlaneGeometry(2, 2)); qm.frustumCulled = false; qs.add(qm);
const pass = (fs, u, o = {}) => new T.ShaderMaterial({uniforms: u, depthTest: false, depthWrite: false, blending: o.add ? T.CustomBlending : T.NoBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendEquation: T.AddEquation, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0,1);}', fragmentShader: 'varying vec2 v;' + fs});
const run = (m, to) => { qm.material = m; R.setRenderTarget(to); R.render(qs, qc); };
const pAdd = pass('uniform sampler2D a;uniform float k;void main(){gl_FragColor=vec4(texture2D(a,v).rgb*k,1.);}', {a: {value: null}, k: {value: 1}}, {add: 1});
// what touches what: the light that cannot get into a corner (two sizes of corner) and the thin shadow a thing throws on what it lies on, read from the depth of the picture itself. A few
// tries for every sample of the lens; together they are clean
// a lens in front of the picture (gestures.js, loupe): where it is, its two half axes, how much it enlarges. The glass bends what is behind it: larger in the middle, squeezed at the edge
export const GLASS = {on: 0, c: v3(0, 0, 0), x: v3(1, 0, 0), y: v3(0, 1, 0), m: 2, hl: 1};
const pAO = pass(NOISE + `
#define ON(c) for(int g_=0;g_<1&&(c);g_++)
uniform sampler2D a,dz;uniform mat4 iP,Pm;uniform vec3 lv;uniform vec2 px;uniform float k,ao,cs,sd;uniform int kt,ks;uniform vec4 g1,g2;uniform vec3 g3,gc;
 float zt(vec2 u){return Pm[3][2]/(texture2D(dz,u).r*2.-1.+Pm[2][2]);}
vec3 at(vec2 u){float z=zt(u);return vec3(z*(u.x*2.-1.+Pm[2][0])/Pm[0][0],z*(u.y*2.-1.+Pm[2][1])/Pm[1][1],-z);}
 void main(){vec2 v=v;vec3 c=texture2D(a,v).rgb,hl=vec3(0);float d=texture2D(dz,v).r,sh_=1.;
  ON(g3.x>0.){vec2 o=v-g1.xy,q=vec2(o.x*g2.w-o.y*g2.z,g2.x*o.y-g2.y*o.x)/(g2.x*g2.w-g2.y*g2.z);float r=length(q);if(r<1.&&-at(v).z>g1.z-.12){float f=(1.+.62*r*r*r*r)/g3.x;vec2 w=(g2.xy*q.x+g2.zw*q.y)*f;v=g1.xy+w;c=vec3(texture2D(a,g1.xy+w*(1.+.010*r)).r,texture2D(a,v).g,texture2D(a,g1.xy+w*(1.-.010*r)).b);d=texture2D(dz,v).r;
   vec2 n=q/max(r,.001);float a1=dot(n,normalize(vec2(-.72,.70)));sh_=mix(1.03,.30,smoothstep(.80,1.,r));vec2 b=vec2(dot(q,vec2(.71,.70)),dot(q,vec2(-.70,.71)));float win=smoothstep(.30,.24,abs(b.x+.06))*smoothstep(.10,.15,b.y-.50+.35*b.x*b.x)*smoothstep(.80,.72,b.y+.30*b.x*b.x)*(1.-.75*smoothstep(.03,.012,abs(b.x+.06)));
   hl=gc*(1.35*smoothstep(.055,.0,abs(r-.90))*smoothstep(.45,1.,a1)+.62*win+.40*smoothstep(.045,.0,abs(r-.88))*smoothstep(.72,1.,-a1)+.030*smoothstep(-.4,1.,a1)*r);}}
  float A_=k*step(d,.99999);if(ao<=0.||d>.99999){gl_FragColor=vec4((c*sh_+hl)*k,A_);return;}
  vec3 p=at(v),e=at(v+vec2(px.x,0.)),w=at(v-vec2(px.x,0.)),n=at(v+vec2(0.,px.y)),s=at(v-vec2(0.,px.y));vec3 X=abs(e.z-p.z)<abs(p.z-w.z)?e-p:p-w,Y=abs(n.z-p.z)<abs(p.z-s.z)?n-p:p-s,N=normalize(cross(X,Y));
  float j=h2(gl_FragCoord.xy+sd),j2=h2(gl_FragCoord.yx+sd*1.7+9.),A=0.,B=0.,z=-p.z;
  for(int i=0;i<2*kt;i++){float m=float(i<kt?i:i-kt),R=i<kt?1.55:.36,g=6.2832*(j+m*.6180),r=R*sqrt((m+.35+.6*j2)/float(kt));vec2 u=v+vec2(cos(g)*.5625,sin(g))*r*Pm[1][1]*.5/z;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)continue;vec3 q=at(u)-p;float d2=dot(q,q),f=max(0.,dot(q,N)-.012*R-.0008*z)/(sqrt(d2)+.02)*max(0.,1.-d2/(R*R*2.6));if(i<kt)A+=f;else B+=f;}A*=5./float(kt);B*=5./float(kt);
  float o=clamp(1.-ao*.44*A,0.,1.)*clamp(1.-ao*.34*B,0.,1.);
  vec3 l=normalize(lv-p);float nl=dot(N,l),sh=0.;ON(cs>0.&&nl>0.){for(int i=0;i<ks;i++){float t=.05+.85*pow((float(i)+j)/float(ks),1.6);vec3 q=p+N*.03+l*t;vec4 h=Pm*vec4(q,1.);vec2 u=h.xy/h.w*.5+.5;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)break;float g=-zt(u)-q.z;if(g>.015+.03*t&&g<.55){sh=1.-t/.95;break;}}sh*=smoothstep(0.,.25,nl)*cs;}
  float L_=dot(c,vec3(.3,.5,.2));o=mix(o,1.,.35*smoothstep(1.2,4.,L_));gl_FragColor=vec4((c*sh_*o*(1.-.62*sh)+hl)*k,A_);}`, {a: {value: null}, dz: {value: null}, iP: {value: new T.Matrix4()}, Pm: {value: new T.Matrix4()}, lv: {value: v3(0, 0, 0)}, px: {value: new T.Vector2(1 / Math.round(W * SC), 1 / Math.round(H * SC))}, k: {value: 1}, ao: {value: 1}, cs: {value: 1}, sd: {value: 0}, kt: {value: 5}, ks: {value: 8}, g1: {value: new T.Vector4()}, g2: {value: new T.Vector4()}, g3: {value: v3(0, 0, 0)}, gc: {value: v3(0, 0, 0)}}, {add: 1});
const pBlur = pass('uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 c=vec3(0);float w=0.;for(int i=-6;i<=6;i++){float g=exp(-float(i*i)/14.);vec3 s=texture2D(a,v+d*float(i)).rgb;s=th>0.?max(s-th,0.)*min(1.,1.):s;c+=s*g;w+=g;}gl_FragColor=vec4(c/w,1.);}', {a: {value: null}, d: {value: new T.Vector2()}, th: {value: 0}});
const pVol = pass(NOISE + LIGHT + `uniform mat4 iV;uniform float dn,z0,z1,sd;void main(){vec4 f=iV*vec4(v*2.-1.,1.,1.);vec3 d=normalize(f.xyz/f.w-cP);float j=h2(gl_FragCoord.xy+sd);vec3 c=vec3(0);for(int i=0;i<22;i++){float z=mix(z0,z1,(float(i)+j)/22.);vec3 P=cP+d*z;vec3 l=normalize(kP-P);float w=smoothstep(c0,c1,dot(-l,kD));if(w>.0){w*=gobo(P);float s=fbm(P*.34+vec3(tm*.10,-tm*.16,tm*.05));c+=kC*w*smoothstep(.22,.75,s);}
 vec3 q=pP-P;c+=pC*.12/(1.+dot(q,q)*.10);}gl_FragColor=vec4(c/22.*dn*.42,1.);}`, {...L, iV: {value: new T.Matrix4()}, dn: {value: 0}, z0: {value: 6}, z1: {value: 40}, sd: {value: 0}});
export const F = {ex: {value: 1}, bl: {value: .5}, vg: {value: 1}, gr: {value: 1}, fl: {value: 0}, rd: {value: 0}, ir: {value: new T.Vector3(.5, .5, 3)}, bk: {value: 0}, sh: {value: new T.Vector2()}, ab: {value: .0}, sp: {value: 1}, ry: {value: new T.Vector4(.5, .5, 0, 0)}, rn: {value: 0}, fg: {value: 0}, mt: {value: 0}};
const pEnd = pass(NOISE + `uniform sampler2D a,vl,ov,b1,b2,b3,b4,b5;uniform float ex,bl,vg,gr,fl,rd,bk,t,ab,sp;uniform vec3 ir;uniform vec2 sh;uniform vec4 ry;uniform float rn,fg,mt;
vec3 tone(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 ramp(float x){vec3 c=mix(vec3(7,5,4),vec3(38,27,20),smoothstep(0.,.18,x));c=mix(c,vec3(118,90,64),smoothstep(.12,.45,x));c=mix(c,vec3(205,174,130),smoothstep(.40,.72,x));return mix(c,vec3(253,241,214),smoothstep(.66,1.,x))/255.;}
vec3 rramp(float x){vec3 c=mix(vec3(.030,.008,.008),vec3(.27,.012,.018),smoothstep(0.,.30,x));c=mix(c,vec3(.60,.026,.034),smoothstep(.22,.62,x));c=mix(c,vec3(.86,.058,.060),smoothstep(.55,.88,x));return mix(c,vec3(1.,.42,.30),smoothstep(.86,1.10,x));}      // red with a dark side: a fold in it can be read
vec3 get(vec2 u){return texture2D(a,u).rgb;}
// water on the window: still drops, and drops that run down, stop, and run again, leaving a clean track behind them
vec3 still(vec2 p,float s,float sd){p*=s;vec2 i=floor(p),f=fract(p)-.5;float k=h2(i+sd),R=.10+.26*k*k,life=fract(k*7.+t*.045);vec2 c=(vec2(h2(i+sd+3.),h2(i+sd+7.))-.5)*.55;f-=c;f.y*=.86;float d=length(f)/R,m=smoothstep(1.,.72,d)*step(.42,k)*smoothstep(0.,.08,life)*smoothstep(1.,.93,life);return vec3(-f/R*m*(.4+.6*d),m);}
vec3 runs(vec2 p,float s,float sd){p.x*=s;float c=floor(p.x),k=h2(vec2(c,sd)),T=t*(.16+.20*k)+k*9.,n=floor(T),f=fract(T);float y=1.12-1.30*(f+.10*sin(f*18.+k*20.)*(1.-f));float x=fract(p.x)-.5-(h2(vec2(c,n+sd))-.5)*.5-.10*sin(p.y*17.+k*30.)*.8;vec2 q=vec2(x,(p.y-y)*s);float R=.17+.07*k,d=length(q*vec2(1.,q.y>0.?.55:1.))/R,m=smoothstep(1.,.70,d)*step(.30,k);
 float tr=smoothstep(.13,.02,abs(x))*step(y,p.y)*smoothstep(.62,.0,p.y-y)*step(.30,k);vec2 g=vec2(x,(fract(p.y*s*1.6)-.5)/1.6);float R2=.085*h2(vec2(c,floor(p.y*s*1.6)+n)),d2=length(g)/max(R2,.001),m2=smoothstep(1.,.6,d2)*step(y,p.y)*smoothstep(.75,.05,p.y-y)*step(.30,k);return vec3(-q/R*m*.9-g/max(R2,.01)*m2*.8,max(max(m,m2),tr*.55));}
void main(){vec2 q=v-.5,u=(v+sh-.5)*.985+.5;float wet_=0.;if(rn>0.){vec2 p=v*vec2(1.7778,1.);vec3 a1=still(p,15.,1.),a2=still(p+.37,34.,9.),a3=runs(p,7.,3.),a4=runs(p+.21,12.,17.);wet_=clamp(max(max(a1.z,a2.z*.8),max(a3.z,a4.z)),0.,1.);u+=(a1.xy*.050+a2.xy*.022+a3.xy*.058+a4.xy*.034)*rn*vec2(.5625,1.);}float r2=dot(q*vec2(1.78,1.),q*vec2(1.78,1.));vec2 d=q*ab*(.3+r2);vec3 c=vec3(get(u-d).r,get(u).g,get(u+d).b);if(fg>0.){vec3 s=vec3(0);float a=6.283*h2(gl_FragCoord.xy+t);for(int i=0;i<12;i++){a+=2.39996;s+=get(u+vec2(cos(a)*.5625,sin(a))*sqrt((float(i)+.5)/12.)*fg);}c=mix(s/12.*1.02+.004,c*1.10,clamp(wet_*1.2,0.,1.));}
 if(ry.z>0.){vec2 dd=(ry.xy-u)/34.;vec2 p=u+dd*h2(gl_FragCoord.xy+t);vec3 s=vec3(0);float w=1.;for(int i=0;i<34;i++){s+=max(texture2D(b2,p).rgb-ry.w,0.)*w;w*=.955;p+=dd;}c+=s/16.*ry.z;}
 float al=1.;if(mt>0.){al=clamp(texture2D(a,u).a,0.,1.);c/=max(al,.03);}
 c+=texture2D(vl,u).rgb;vec3 g=texture2D(b1,u).rgb*.5+texture2D(b2,u).rgb*.6+texture2D(b3,u).rgb*.7+texture2D(b4,u).rgb*.8+texture2D(b5,u).rgb*.8;c+=g*bl*.34;c*=ex;
 float m=max(c.g,c.b),red=smoothstep(.20,.90,(c.r-m)/max(c.r,.002));c=tone(c*.9);c=pow(c,vec3(1./2.05));float x=dot(c,vec3(.36,.5,.14));x=mix(x,x*x*(3.-2.*x),.55);red*=1.-.42*smoothstep(.70,1.05,x);vec3 o=mix(ramp(x),rramp(clamp(max(x*1.15,pow(c.r,1.45)*.96),0.,1.08)),red);o=mix(c*c*(3.-2.*c),o,sp);
 o*=mix(1.,smoothstep(1.25,.12,r2*.92),vg*.85);
 float ii=length((v-ir.xy)*vec2(1.7778,1.)),im=smoothstep(ir.z,ir.z-.012,ii);o*=im;vec4 k=texture2D(ov,v+sh*1.4);o=mix(o,k.rgb/max(k.a,.001),k.a);
 float n=h2(gl_FragCoord.xy*.71+fract(t*7.13)*913.)-.5,n2=vn(vec3(gl_FragCoord.xy*.42,floor(t*24.)*3.7))-.5;o+=(n*.040+n2*.05)*gr*(1.-.55*x)*max(im,k.a);
 o=mix(o,vec3(.99,.93,.80),fl);o=mix(o,vec3(.72,.03,.04),rd);
 o*=1.-bk;gl_FragColor=vec4(o*al,al);}`,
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
    L.si.value = i + (t * 60 % 61); if (L.sK.value > 0 && (i === 0 || V.shAll)) { scene.overrideMaterial = dM; R.setRenderTarget(rH); R.setClearColor(FAR, 1); R.clear(); shCam.layers.set(1); R.render(scene, shCam); scene.overrideMaterial = null; shCam.layers.set(2); R.render(scene, shCam); shCam.layers.set(1); }
    if (V.mir !== undefined && i === 0) { const y = 2 * V.mir, p0 = L.cP.value.clone(), hid = []; mCam.copy(cam); mCam.position.y = y - mCam.position.y; const fw = v3(0, 0, -1).applyQuaternion(cam.quaternion), upv = v3(0, 1, 0).applyQuaternion(cam.quaternion); fw.y *= -1; upv.y *= -1; mCam.up.copy(upv); mCam.lookAt(mCam.position.clone().add(fw)); mCam.updateMatrixWorld(); mCam.matrixWorldInverse.copy(mCam.matrixWorld).invert(); mCam.projectionMatrix.copy(cam.projectionMatrix); mCam.projectionMatrix.elements[8] *= -1; mCam.projectionMatrixInverse.copy(mCam.projectionMatrix).invert();
      L.mM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(mCam.projectionMatrix).multiply(mCam.matrixWorldInverse); scene.traverseVisible(o => { if (o.userData.floor) hid.push(o); }); hid.forEach(o => o.visible = false); L.cP.value.copy(mCam.position); R.setRenderTarget(rM); R.setClearColor(0, 1); R.clear(); R.render(scene, mCam); hid.forEach(o => o.visible = true); L.cP.value.copy(p0); }
    R.setRenderTarget(rS); R.setClearColor(0, 1); R.clear(); if (V.pre !== 0) { front(); scene.overrideMaterial = dZ; cam.layers.set(3); R.render(scene, cam); cam.layers.set(0); scene.overrideMaterial = null; } R.render(scene, cam); { const u = pAO.uniforms; u.a.value = rS.texture; u.dz.value = rS.depthTexture; u.Pm.value.copy(cam.projectionMatrix); u.iP.value.copy(cam.projectionMatrixInverse); u.lv.value.copy(L.kP.value).applyMatrix4(cam.matrixWorldInverse); u.k.value = 1 / N; u.ao.value = V.ao ?? 1; u.cs.value = V.cs ?? .8; u.sd.value = i * 13.7 + (t * 60 % 61); u.kt.value = N > 3 ? 2 : 5; u.ks.value = N > 3 ? 4 : 8;
      u.g3.value.x = GLASS.on ? GLASS.m : 0; if (GLASS.on) { const pj = q => { const p = q.clone().project(cam); return [p.x * .5 + .5, p.y * .5 + .5]; }, c = pj(GLASS.c), a = pj(GLASS.c.clone().add(GLASS.x)), b = pj(GLASS.c.clone().add(GLASS.y)); u.g1.value.set(c[0], c[1], -GLASS.c.clone().applyMatrix4(cam.matrixWorldInverse).z, 0); u.g2.value.set(a[0] - c[0], a[1] - c[1], b[0] - c[0], b[1] - c[1]); u.gc.value.copy(L.kC.value).multiplyScalar(.42 * GLASS.hl); }
      run(pAO, rA); }
  }
  cam.updateProjectionMatrix(); if (V.vol) { const u = pVol.uniforms; u.iV.value.copy(cam.matrixWorld).multiply(cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()); u.dn.value = V.vol; u.z0.value = V.v0 || 6; u.z1.value = V.v1 || 40; u.sd.value = Math.floor(t * 60) % 97; run(pVol, rV); } else { R.setRenderTarget(rV); R.setClearColor(0, 1); R.clear(); }
  let src = rA.texture; rG.forEach(([a, b], k) => { const u = pBlur.uniforms; u.a.value = src; u.th.value = k ? 0 : (V.th ?? .75); u.d.value.set(1.1 / a.width, 0); run(pBlur, b); u.a.value = b.texture; u.th.value = 0; u.d.value.set(0, 1.1 / a.height); run(pBlur, a); src = a.texture; });
  ovT.needsUpdate = true; pEnd.uniforms.t.value = t; run(pEnd, null); R.setRenderTarget(null);
}
// ---- a plate: another set, drawn once, thrown out of focus by a wide lens and hung behind her (every light of it goes soft and round)
const rP = [rt(W >> 1, H >> 1, {depthBuffer: true}), rt(W >> 1, H >> 1), rt(W >> 1, H >> 1)], pBok = pass(NOISE + 'uniform sampler2D a;uniform float r,k,j;void main(){vec3 s=vec3(0);float w=0.,b=j+6.283*h2(gl_FragCoord.xy)*k;for(int i=0;i<72;i++){b+=2.39996;vec3 c=texture2D(a,v+vec2(cos(b)*.5625,sin(b))*sqrt((float(i)+.5)/72.)*r).rgb;c=min(c,vec3(9.));float g=1.+2.5*dot(c,vec3(.33));s+=c*g;w+=g;}gl_FragColor=vec4(s/w,1.);}', {a: {value: null}, r: {value: .03}, k: {value: 0}, j: {value: 0}});
export function plate(V, r) {                                                 // V: a view; r: how soft, in heights of the frame → the texture
  L.sK.value = 0; cam.fov = V.fov || 40; cam.up.set(0, 1, 0); cam.position.set(...V.p); cam.lookAt(...V.to); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); L.cP.value.copy(cam.position); R.setRenderTarget(rP[0]); R.setClearColor(0, 1); R.clear(); R.render(scene, cam);
  pBok.uniforms.a.value = rP[0].texture; pBok.uniforms.r.value = r; pBok.uniforms.k.value = 0; run(pBok, rP[1]); pBok.uniforms.a.value = rP[1].texture; pBok.uniforms.r.value = r * .16; run(pBok, rP[2]); return rP[2].texture;
}
