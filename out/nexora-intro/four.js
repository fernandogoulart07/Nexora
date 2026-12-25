// 4 · INSIDE THE O.  The O of the name swells into a drop of glass with the site inside; the camera goes into it.
const SW = 1.08, FULL = 2.30, IN = 3.02, OUT_ = 4.42; let X2, DUST = [];
// a drop that swells: slow at first, a little too far, then still
const grow = t => { const e = t - CLICK - .10; if (e <= 0) return 0; const a = ss(0, .62, e); return a + (e > .30 ? .13 * Math.sin((e - .30) * 8.2) * Math.exp(-(e - .30) * 3.6) : 0); };
const LENS = prog(FS, `in vec2 u;uniform sampler2D T;uniform vec2 c,hs,zz;uniform float R,rr,m,a,rim,li,t,rip,br,disp,asp;out vec4 o;
float sd(vec2 p){vec2 d=abs(p)-hs+rr;return length(max(d,0.))+min(max(d.x,d.y),0.)-rr;}
float bx(vec2 p,vec2 s,float e){vec2 d=abs(p)-s;return (1.-smoothstep(-e,e,d.x))*(1.-smoothstep(-e,e,d.y));}
vec3 at(vec2 q,vec2 dx,vec2 dy){vec2 w=(q+vec2(960,540))/zz;vec2 e=smoothstep(vec2(-.02),vec2(.02),w)*smoothstep(vec2(-.02),vec2(.02),1.-w);return textureGrad(T,clamp(w,0.,1.),dx/zz,dy/zz).rgb*e.x*e.y;}
void main(){vec2 p=vec2(u.x*1920.,1080.-u.y*1080.)-c;float s=sd(p);if(s>1.5&&rim<.001){o=vec4(0);return;}float ri=min(hs.x,hs.y),rho=clamp(1.+s/ri,0.,1.);vec2 g=normalize(vec2(sd(p+vec2(.5,0))-sd(p-vec2(.5,0)),sd(p+vec2(0,.5))-sd(p-vec2(0,.5)))+1e-5);
vec3 n=vec3(g*rho,sqrt(max(0.,1.-rho*rho)));float cov=clamp(.5-s,0.,1.);vec3 col=vec3(0);
if(cov>0.&&a>0.){vec2 dir=p/max(length(p/hs),.0001)/hs.x;float l=length(p/hs);vec2 e=p/hs*vec2(1.,hs.y/hs.x*asp);float L=tan(min(l,.995)*1.22)/tan(1.22);vec2 q=mix(p/max(length(p),.001)*L*2150.*vec2(1.,.92),p,m);float rp=sin(length(p)*.021-t*17.)*exp(-length(p)*.0012);q+=p/max(length(p),.001)*rp*rip;
float ds=disp*l*l;vec2 dx=dFdx(q),dy=dFdy(q);dx=clamp(dx,-60.,60.);dy=clamp(dy,-60.,60.);vec3 b=at(q,dx,dy);if(ds>.0015)b=vec3(at(q*(1.-ds),dx,dy).r,b.g,at(q*(1.+ds),dx,dy).b);
float fr=pow(1.-n.z,2.2);vec3 r=2.*n.z*n-vec3(0,0,1);col=b*br*mix(1.,.35+.65*n.z,li)*(1.-.75*fr*li);
col+=li*(vec3(.35,.48,1.)*fr*(.45+.55*(.5-.5*n.y))+vec3(.95,.97,1.)*(bx(vec2(dot(r.xy,vec2(.77,-.64)),dot(r.xy,vec2(.64,.77)))-vec2(-.05+.20*sin(t*1.3),-.80),vec2(.30,.12),.07)*mix(.34,.72,li*li)+.30*bx(vec2(r.x-.82,r.y+.08*sin(t)),vec2(.045,.42),.05))+vec3(.30,.45,1.)*pow(max(0.,dot(n,vec3(-.45,.72,.53))),5.)*.30);
col+=li*vec3(.6,.72,1.)*exp(-pow((rho-.985)/.02,2.))*.55;}
float ln=exp(-pow((s+4.3)/3.2,2.))*rim,gl=exp(-abs(s)/26.)*rim*.30;o=vec4(col*cov*a+vec3(.957,.965,1.)*ln*1.15+vec3(.43,.55,1.)*gl,cov*a);}`);
const lens = o => { use(LENS, {T: X2, zz: [1920, 1080], asp: 1, ...o}); gl.bindVertexArray(null); gl.drawArrays(gl.TRIANGLES, 0, 3); };
const OX = 992.3 + .226 * 170, OY = 564.8 - .35 * 170;
const FILM = {len: 7.3, async load() { X2 = await load('/w/site/x2-full.png'); gl.bindTexture(gl.TEXTURE_2D, X2.t); const r = rnd(9); for (let i = 0; i < 150; i++) DUST.push({x: (r() - .5) * 2600, y: (r() - .5) * 1500, z: -1450 + 2600 * r(), r: .8 + 2.2 * r(), w: r() * 7, l: .2 + r()}); },
  post(t) { const site = ss(IN + .75, OUT_ + .1, t); return {n: t < CLICK + .1 || t > OUT_ + .35 ? 1 : t > IN + .2 ? 7 : 3, sh: .55, bl: mix(.62, 0, site), ca: mix(.0012, 0, site) + .006 * hump(IN + .3, IN + .95, OUT_ + .1, t), vg: mix(.5, 0, site), gr: mix(.045, 0, site), th: .62, tk: 1 - site}; },
  draw(t) {
    // the camera goes in: everything grows around the middle of the glass
    const k = lin(IN - .12, OUT_, t), e = k < .62 ? .5 * (k / .62) ** 3.4 : 1 - .5 * ((1 - k) / .38) ** 2.6, Z = Math.exp(Math.log(17.4) * cl(e)), back_ = .94 + .06 * (1 - hump(IN - .75, IN - .08, IN + .5, t)), sw = ss(CLICK + .12, FULL, t), pop = grow(t);
    const cx = mix(OX, 960, io(CLICK + .3, IN + .45, t)), cy = mix(OY, 540, io(CLICK + .5, IN + .5, t)), R0 = mix(23.5 + 4.5, 152, pop) * back_, hx = R0 * Z, hy = mix(56.9 + 4.5, 152, pop) * back_ * Z, rr = Math.min(hx, hy);
    glow(cx, cy, 1150 * Math.min(2, Z), 640 * Math.min(2, Z), [.16, .23, .85], mix(.15, .34, sw) * (1 - ss(1.5, 5, Z)), 1.7);
    glow(cx, cy + hy + 60 * Z, 330 * Z, 46 * Z, [.30, .46, 1], .30 * sw * (1 - ss(2, 5, Z)), 2.2);
    // dust: what tells the eye that it moves
    setCam({p: [0, 0, -D0 + 1500 * i3(IN, OUT_ - .1, t) + 26 * t], foc: 1500, ap: 16}); spheres(DUST.map(d => ({x: d.x + 14 * Math.sin(t * .6 + d.w), y: d.y - 10 * t, z: d.z, r: d.r, c: [.55, .66, 1], lit: 1.2 * d.l, a: .55 * ss(CLICK, 2, t) * (1 - ss(OUT_ - .45, OUT_ - .1, t))}))); setCam();
    // the letters make room for the glass, then fly past
    const room = 176 * pop, wv = t - 2.45;
    name(i => { if (i === 3) return null; const h = HOME[i], sd = i < 3 ? -1 : 1, x = h.x - OX + sd * (room - 0) * (i < 3 ? 1 : 1) * .72, s = back_ * Z, w = Math.exp(-(((wv - i * .07) * 6) ** 2)); return {x: cx + x * s, y: cy + (h.y - OY) * s, s: 170 * s, a: (1 - ss(6, 11, Z)) * 1, g: (1 + 1.3 * w + 1.2 * hump(CLICK - .02, CLICK + .06, CLICK + .4, t)) * (1 - ss(2, 6, Z)), b: Z > 2.5 ? (Z - 2.5) * 1.1 : 0}; }, {refl: t < IN + .35 ? 1 - ss(IN, IN + .35, t) : 0});
    const o1 = 1 - ss(CLICK + .06, CLICK + .20, t); if (o1 > 0) name(i => i === 3 ? {...HOME[3], a: o1, g: 1 + 1.5 * hump(CLICK - .02, CLICK + .06, CLICK + .4, t)} : null, {refl: o1});
    if (t < CLICK + .5) startText((.72 + .28 * Math.cos(t * 2.4)) * (1 - ss(CLICK, CLICK + .3, t)), 7 * ss(CLICK, CLICK + .3, t));
    const a = ss(CLICK + .22, CLICK + .85, t), li = 1 - ss(5, 14, Z), m = ss(.30, .97, lin(Math.log(1.6), Math.log(17.4), Math.log(Z)));
    if (t > CLICK + .05) lens({c: [cx, cy], hs: [hx, hy], R: hx, rr, m, a, rim: ss(CLICK + .06, CLICK + .16, t) * (1 - ss(CLICK + .75, FULL + .1, t)), li, t, rip: 46 * hump(IN + .55, IN + 1.0, OUT_ + .15, t), br: mix(1.75, 1, ss(2, 12, Z)), disp: .075 * (1 - m) + .012 * hump(IN + .5, IN + 1.05, OUT_ + .2, t)});
    // a mirror of the glass on the floor
    if (t < CLICK + .8) hand(t); },
  under() {}, over() {}};
