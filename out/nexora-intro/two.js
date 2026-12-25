// 2 · THE SPOTLIGHT.  The lights go out; one lamp finds her back to the light, very large; the name strikes behind her, two letters at a time; she is lit, and hands us the page.
const ON = 1.50, HIT = [2.24, 2.62, 3.00], FACE = 3.44, CUT = 5.02, BACK = 5.18, GO = 5.24, LAND = 6.46; let IDLE = {}, STILL, DUST = [], cur = null;
const PAIR = [2, 1, 0, 0, 1, 2], SZ = 344, Z2 = 1100;
const LADY = prog(HEAD + `uniform vec4 d;out vec2 t;void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1);t=c;vec2 p=d.xy+c*d.zw;gl_Position=vec4(p.x/960.-1.,1.-p.y/540.,0,1);}`, `in vec2 t;uniform sampler2D T;uniform float st,key,rim,top,a,px,kx;uniform vec3 rc,tc;out vec4 o;
float al(vec2 u){u=clamp(u,vec2(.002),vec2(.998));return st>.5?smoothstep(.22,.78,texture(T,vec2(u.x,.5+u.y*.5)).r):texture(T,u).a;}
vec3 cc(vec2 u){return st>.5?texture(T,vec2(u.x,u.y*.5)).rgb:texture(T,u).rgb;}
void main(){float A=al(t);if(A<.004){o=vec4(0);return;}vec2 e=vec2(1./732.,1./1100.);float w=0.,u=0.,n=0.;for(int i=0;i<12;i++){float g=float(i)*.5236;vec2 q=vec2(cos(g),sin(g));float s=al(t+q*e*6.);w+=(1.-s)*(.55+.45*abs(q.x));u+=(1.-s)*max(0.,-q.y);n+=1.;}w/=n;u/=n*.32;
float edge=0.;for(int i=0;i<8;i++){float g=float(i)*.7854;edge+=1.-al(t+vec2(cos(g),sin(g))*e*17.);}edge/=8.;
vec3 c=cc(t);float lum=dot(c,vec3(.3,.6,.1));float fall=smoothstep(.98,.06,t.y);float side=mix(.42,1.,smoothstep(.72,.26,t.x+(t.y-.2)*.12));
vec3 lit=pow(c,vec3(1.18))*vec3(1.08,1.0,.95)*(.10+1.0*fall*fall)*side;
vec3 col=c*.018+lit*key*smoothstep(kx-.28,kx+.02,1.-t.y);
float rd=mix(1.,.30,smoothstep(.30,.95,t.y));col+=rc*rim*rd*(pow(w,1.7)*2.5+edge*edge*.55*(.4+1.6*lum));col+=tc*top*pow(u,1.2)*1.35*(1.-smoothstep(.0,.75,t.y));o=vec4(col*A*a,A*a);}`);
const AIR = prog(FS, `in vec2 u;uniform vec4 cn;uniform vec4 wd;uniform float t,k,b,hz;out vec4 o;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*ns(p);p=p*2.03+vec2(17.3,9.1);a*=.5;}return s;}
void main(){vec2 p=vec2(u.x*1920.,1080.-u.y*1080.);float y=(p.y-cn.y)/(cn.z-cn.y),w=mix(wd.x,wd.y,y),x=(p.x-cn.x)/w;float sm=fb(p*vec2(.0030,.0042)/hz+vec2(t*.10,-t*.16)),s2=fb(p*vec2(.0072,.0105)/hz+vec2(-t*.13,-t*.09)+sm*1.6);float bm=exp(-pow(abs(x),2.6)*2.1)*step(0.,y+.02),core=exp(-x*x*9.);
vec3 c=mix(vec3(1.,.90,.62),vec3(.62,.72,1.),smoothstep(.05,.85,y));float f=mix(1.,.34,smoothstep(0.,1.,y))*(1.-smoothstep(.96,1.05,y));vec3 r=c*k*(bm*.62+core*.30)*f*(.42+1.05*s2*sm*2.);
float hh=exp(-pow((p.y-wd.z)/(380.*hz),2.));r+=vec3(.15,.25,.92)*b*hh*(.10+.85*sm*s2*1.7);o=vec4(r,0);}`);
const FILM = {len: 8.7, async load() { STILL = await load('/w/still.png'); const r = rnd(77); for (let i = 0; i < 210; i++) DUST.push({x: (r() - .5) * 1.0, y: r(), z: -900 + 1500 * r(), r: .7 + 1.9 * r() ** 2, w: r() * 7, s: .4 + r()}); },
  // the picture of her for this moment (60 to the second)
  async prep(t) { const i = Math.round(cl((t - ON) * 60 + 1, 1, 268)), n = String(i).padStart(3, '0'); if (cur !== n) { if (IDLE.t) gl.deleteTexture(IDLE.t); IDLE = await load(`/w/idle/${n}.jpg`, {mip: false}); cur = n; } },
  post(t) { const site = ss(GO + .1, LAND, t); return {n: t < CLICK ? 1 : t > LAND + .3 ? 1 : t > GO ? 14 : 4, sh: .6, bl: mix(.70, 0, site), ca: mix(.0014, 0, site) + .003 * HIT.reduce((a, h) => a + (t > h ? Math.exp(-(t - h) * 9) : 0), 0) * (1 - site), vg: mix(.6, 0, site), gr: mix(.05, 0, site), th: .62, tk: 1 - site}; },
  draw(t) {
    const pull = io(1.75, 3.62, t), slow = lin(ON, CUT, t), dz = mix(790, 0, pull) + 55 * ss(3.5, CUT, t), hit = HIT.concat([FACE]).reduce((a, h) => a + (t > h ? Math.exp(-(t - h) * 8) * Math.sin((t - h) * 40) : 0), 0), hy = mix(1235, 705, pull) + 5 * hit, S0 = z => D0 / (D0 + z - dz), PP = (x, y, z) => { const s = S0(z); return [960 + x * s, hy + y * s, s]; };
    const fl = (h, x) => { const e = x - h; return e < 0 ? 0 : e < .045 ? 1.25 : e < .085 ? .12 : e < .13 ? .9 : e < .16 ? .35 : 1 + .75 * Math.exp(-(e - .16) * 5); };
    // the start screen goes out
    const off = t - CLICK; if (off < .5) { const a = off < 0 ? 1 : .55 * Math.exp(-off * 9); name(i => ({...HOME[i], a, ink: off < 0 ? INK : [.55, .62, 1], g: off < 0 ? 1 : .6}), {refl: off < 0 ? 1 : 0}); startText((.72 + .28 * Math.cos(t * 2.4)) * (off < 0 ? 1 : .35 * Math.exp(-off * 16))); if (off < 0) glow(960, 505, 1150, 640, [.16, .23, .85], .15, 1.7); }
    const dark = t > CUT && t < BACK ? 0 : 1, on = t < ON ? 0 : (t - ON < .05 ? .7 : t - ON < .10 ? .05 : t - ON < .15 ? .55 : t - ON < .19 ? .2 : 1 + .8 * Math.exp(-(t - ON - .19) * 5)), gone = ss(GO + .15, GO + .85, t);
    if (t > ON) {
      const m = PP(0, 330, 0), sc = m[2], lt = [0, 1, 2].map(j => fl(HIT[j], t)), sum = (lt[0] + lt[1] + lt[2]) / 3, sg = t > CUT ? mix(.12, 1, ss(BACK, BACK + .25, t)) : 1, amp = 1 + .8 * (t > FACE ? Math.exp(-(t - FACE) * 3.4) : 0);
      use(AIR, {cn: [960, -160, m[1] + 6 * sc, 0], wd: [95 * sc, 470 * sc, PP(0, -330, Z2)[1], 0], t, k: .74 * on * dark * mix(1, .72, ss(FACE, FACE + .5, t)) * (1 - gone), b: sum * amp * sg * (1 - gone) * .80, hz: mix(1, 1.6, 1 - pull)}); gl.bindVertexArray(null); gl.drawArrays(gl.TRIANGLES, 0, 3);
      // the floor: the lines run away from her feet
      const R = t > FACE ? 5200 * o3(0, 1.15, t - FACE) : 0, l = [], fk = (1 - gone) * dark; if (R > 0 && fk > 0) { const g = (x0, z0, x1, z1) => { const d = Math.hypot((x0 + x1) / 2, (z0 + z1) / 2 + 100), k = ss(R, R - 500, d) * (.10 + 1.1 * Math.exp(-(R - d) / 420)) * (1 - ss(3200, 5200, d)); if (k < .01) return; const a = PP(x0, 330, z0), b = PP(x1, 330, z1); if (a[2] < 0 || a[2] > 6 || b[2] < 0 || b[2] > 6) return; l.push([a[0], a[1], b[0], b[1], .30, .44, 1, k * fk, Math.max(.6, 1.1 * a[2]), Math.max(.6, 1.1 * b[2]), 4, .2]); }; for (let i = -26; i <= 26; i++) for (let j = -4; j < 24; j++) { g(i * 210, j * 210, i * 210, (j + 1) * 210); g(i * 210, j * 210, (i + 1) * 210, j * 210); } lines(l); }
      const hz = PP(0, 0, 60000); glow(960, hz[1], 1500, 26, [.25, .38, 1], .55 * ss(FACE, FACE + .5, t) * fk, 1.6);
      // the name behind her
      const L = place(SZ, 0, 0); name(i => { const p = PAIR[i], v = lt[p]; if (v <= 0) return null; const sd = i < 3 ? -1 : 1, q = PP((L[i].x + sd * 118) / S1, -235 / S1 + 0, Z2), a = {x: q[0], y: q[1], s: SZ / S1 * q[2]}, k = io5(GO + .08 + i * .035, GO + 1.10 + i * .035, t), b = HUD[i]; return {x: mix(a.x, b.x, k), y: mix(a.y, b.y, k), s: mix(a.s, b.s, k), a: Math.min(1, v) * sg * (1 - ss(LAND + .42, LAND + .66, t)), g: mix(1.15 * Math.min(1.8, v) * amp, .5, k)}; });
      // dust in the beam, behind and before her
      const du = DUST.map(d => { const y = (d.y + t * .018 * d.s) % 1, w = mix(.25, 1, y) * 760, k = Math.exp(-((d.x * 2.1) ** 4)); return {x: d.x * w + 20 * Math.sin(t * .5 * d.s + d.w), y: -640 + 1200 * y, z: d.z, r: d.r, c: [1, .95, .85], lit: 1.6, a: .75 * k * on * dark * (1 - gone)}; }); setCam({p: [0, 0, -D0 + dz * .35], foc: D0, ap: 20}); spheres(du.filter(d => d.z > 0));
      // the light on the floor and the rings of the stage
      const rx = 380 * sc, ry = 66 * sc, pk = on * dark * (1 - gone); glow(m[0], m[1] - 4, rx * 1.15, ry * 1.25, [.95, .86, .60], .42 * pk, 1.5); glow(m[0], m[1], rx, ry, [.95, .85, .12], .55 * pk * ss(ON + .3, ON + .9, t), 2, .012); glow(m[0], m[1], rx * .70, ry * .70, [.45, .56, 1], .50 * pk * ss(ON + .3, ON + .9, t), 2, .014); glow(m[0], m[1], rx * 1.19, ry * 1.17, [.45, .56, 1], .30 * pk * ss(ON + .3, ON + .9, t), 2, .008);
      // herself
      const h = 905 * sc, w = h * 731 / 1100, A = [m[0] - w * (t < CUT + .06 ? .45 : .43), m[1] - h * .985, w, h], B = [140.63, 350.06, 377.15, 567.94], g = io(GO, GO + 1.12, t), D = A.map((v, i) => mix(v, B[i], g)), rimk = (.10 * on * dark + 1.0 * sum * sg * amp) * (1 - gone), kf = t > CUT ? 0 : ss(FACE, FACE + .42, t) * (1 + .25 * Math.exp(-(t - FACE) * 4) * (t > FACE));
      glow(m[0] - 0, m[1] + 2, w * .42, 20 * sc, [0, 0, 0], 0); use(LADY, {T: t < CUT + .06 ? IDLE : STILL, d: D, st: t < CUT + .06 ? 1 : 0, key: kf * 1.12, kx: mix(-.05, 1.35, ss(FACE - .02, FACE + .5, t)) * -1 + 1.0, rim: rimk * mix(.95, .42, ss(FACE, FACE + .6, t)), top: on * dark * (1 - gone) * .85, a: 1, rc: [.50, .64, 1], tc: [1, .92, .74]}); gl.bindVertexArray(null); if (dark || t < CUT || sg > .11) gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      setCam({p: [0, 0, -D0 + dz * .35], foc: D0, ap: 20}); spheres(du.filter(d => d.z <= 0)); setCam(); }
    // the bubbles come up on the map, from the middle
    if (t > GO + .5) spheres(MAP.map((m, i) => { const w = GO + .52 + .42 * Math.hypot((m.x - 908) / 900, (m.y - 435) / 500) + .05 * (i % 5), k = back(w, w + .5, t, 1.7), v = ss(w, w + .15, t); return {x: m.x - 960, y: m.y - 540, z: 0, r: m.r * Math.max(0, k), c: m.base ? BLUE : GREEN, lit: .5 * (1 - ss(w + .2, w + .6, t)), site: ss(w + .1, w + .45, t), a: (m.in ? v : 0) * (1 - ss(LAND + .34, LAND + .5, t)), base: m.base, fl: .9 * (1 - ss(w, w + .35, t)), fc: [.8, .92, 1]}; }));
    if (t < CLICK + .8) hand(t); },
  under(t) { if (t > GO) siteUnder(t, GO + .30, {stage: ss(GO + .05, GO + .85, t), lady: ss(LAND - .12, LAND + .1, t)}); },
  over(t) { if (t > LAND) siteOver(t, LAND + .30, LAND + .62); }};
const S1 = D0 / (D0 + Z2);
