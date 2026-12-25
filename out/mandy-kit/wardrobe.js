// Her clothes (wardrobe.py): wear(M, 'overcoat' | …) after mandy(). Everything dark: the lamp only finds the edges, the folds and what is red.
import {T, PI, v3, col, cl, mix, sm, mat, M3, surf} from './gfx.js';
import {brass, tube} from './props.js';
import * as H from './hands.js';
const J = await (await fetch('wardrobe.json')).json(), B = await (await fetch('wardrobe.bin')).arrayBuffer();
const geo = n => { const h = J[n], q = new T.BufferGeometry(), f = (o, k) => new T.BufferAttribute(new Float32Array(B, h.at + h.n * o, h.n * k), k); q.setAttribute('position', f(0, 3)); q.setAttribute('normal', f(12, 3)); q.setAttribute('uv', f(24, 2)); q.setIndex(new T.BufferAttribute(new Uint32Array(B, h.at + h.n * 32, h.m * 3), 1)); return q; };
const seam = (d, k = 1) => `{float ax=abs(oP.x),e=ax-${d.toFixed(2)}-.10*(oP.y+6.4)-.055*(oP.z+2.6)*(oP.z+2.6);A*=1.-${(.5 * k).toFixed(2)}*smoothstep(.07,.0,abs(e))*step(-11.5,oP.y);N=normalize(N+vec3(sign(oP.x)*e*3.*exp(-e*e*160.)*step(-11.5,oP.y),0.,0.));}`;
const wool = (c, o = {}) => mat({c: col(...c), ro: .82, sp: .085, fz: .85, wr: .26, k: 'twill', ...o}), knit = (c, o = {}) => mat({c: col(...c), ro: .9, sp: .05, fz: .9, wr: .3, ...o, fs: `{float q=oP.y>-5.3?atan(oP.x,oP.z+2.75)*46.:oP.x*19.,w=fwidth(q),k=smoothstep(2.6,.9,w),r=sin(q);A*=.80+.30*k*r;N=normalize(N+vec3(cos(q)*.30*k,0.,0.)+vn3(oP*9.)*.12);}` + (o.fs || '')});
const horn = () => mat({c: col(.030, .021, .016), ro: .20, sp: 1.1, fz: .1}), gold = () => mat({c: col(.62, .40, .13), ro: .28, sp: 1.1, me: .35, fz: .2, wr: .2});
// hide: polished, its grain only where the light grazes it, a paler rub along every edge
const hide = (c, o = {}) => mat({c: col(...c), ro: .50, sp: .20, fz: .30, wr: .14, ...o, fs: '{float e=fwidth(oP.x)+fwidth(oP.y)+fwidth(oP.z);vec3 g=vn3(oP*12.)*.05+vn3(oP*30.+3.)*.12*smoothstep(.10,.03,e)+vn3(oP*62.+7.)*.12*smoothstep(.045,.014,e);N=normalize(N+g+vn3(oP*1.1)*.05);A*=.80+.4*fbm(oP*1.1);Ro=clamp(Ro+.30*g.x+.12*(fbm(oP*.8)-.45),.2,.9);}' + (o.fs || '')});
const silk = (c, o = {}) => mat({c: col(...c), ro: .42, sp: .34, fz: .16, wr: .12, ...o, fs: 'float rp=sin((oP.x*.9-oP.y)*92.)*smoothstep(1.5,.5,fwidth((oP.x*.9-oP.y)*92.));A*=.92+.10*rp;N=normalize(N+vec3(rp*.04,rp*.04,0.)+(vn3(oP*1.7)*.12));' + (o.fs || '')});
const linen = (c, o = {}) => mat({c: col(...c), ro: .76, sp: .06, fz: .2, wr: .30, ...o, fs: 'A*=.95+.05*fbm(oP*5.);{float e=1.-vU.y;A*=1.-.18*smoothstep(.022,.008,abs(e-.085))*smoothstep(.2,.3,abs(fract(vU.x*70.)-.5))*step(.0001,vU.y);}'});
const stitch = (d, k = .9, w = 'smoothstep(.5,1.1,vU.y)') => `{float q=smoothstep(.024,.010,abs(vU.x-${d}))*smoothstep(.16,.26,abs(fract(vU.y*5.)-.5))*${w};A=mix(A,A*(1.+2.2*${k})+vec3(.010,.007,.004)*${k},q);N=normalize(N+vec3((vU.x-${d})*-9.*smoothstep(.09,.0,abs(vU.x-${d})),0.,0.));A*=1.-.35*smoothstep(.06,.02,abs(vU.x-${d}))*(1.-q);}`;
const BLACK = [.021, .0185, .0165], RED = [.27, .0085, .012];
const LOOK = {
  // 1: everything black. Double breasted, the collar up, a turtleneck
  overcoat(add, c, M) { const f = o => wool(BLACK, {fz: .54, sp: .045, ro: .92, ...o}); add('overcoat', f({c: col(.0225, .0212, .0208), fs: seam(5.15, .7)})); add('overcoat_front', f({c: col(.0265, .0248, .0242), fz: .40, wr: .10, fs: stitch('.16', .30)})); add('roll', knit([.017, .015, .0135])); add('jersey', knit([.015, .013, .012])); for (const s of [-1, 1]) button(c, s * 1.45, -8.95, .30); return {hat: [.026, .022, .019], sleeve: f({many: 1}), wide: 1.30, skin: 4.6}; },
  // 2: black leather, a black shirt, a red tie
  leather(add, c, M) { const K = [.0165, .0135, .0115]; add('leather', hide(K, {fs: seam(5.10, 1.2)})); add('leather_front', hide(K, {ro: .46, fs: stitch('.15', .8)})); const s = linen([.026, .0225, .020]); add('blouse', s); add('blouse_collar', s); add('blouse_tie', silk(RED)); for (const k of [-1, 1]) knob(c, k, J.leather_.strap); return {hat: [.026, .022, .019], sleeve: hide(K, {many: 1}), skin: 4.9}; },
  // 3: a cape
  cape(add, c, M) { const f = o => wool([.020, .0175, .016], {fz: .66, ...o}); add('cape', two(f({}), RED)); add('cape_lining', silk(RED, {ro: .5, sp: .22, fz: .3})); add('cape_front', f({c: col(.0165, .0145, .0130), fz: .44, wr: .12, fs: stitch('.14', .3)})); add('roll', knit([.017, .015, .0135])); add('jersey', knit([.015, .013, .012]));
    const g = gold(), [a, b] = J.cape_.at.map(p => [p[0] * 1.35, p[1], p[2] + .22]); for (const p of [a, b]) { const o = new T.Group(); o.position.set(...p); c.add(o); const d = M3(new T.LatheGeometry([[0, .09], [.10, .10], [.17, .06], [.22, .10], [.27, .08], [.29, 0], [.24, -.04]].map(q => new T.Vector2(...q)), 40), g, o); d.rotation.x = PI / 2; }
    for (let i = 0; i < 13; i++) { const k = (i + .5) / 13, o = M3(new T.TorusGeometry(.085, .022, 10, 24), g, c); o.position.set(mix(a[0], b[0], k), mix(a[1], b[1], k) - .42 * Math.sin(k * PI), mix(a[2], b[2], k) + .16 * Math.sin(k * PI) + .02); o.scale.set(1.35, 1, 1); o.rotation.set(i % 2 ? 1.25 : 0, 0, Math.cos(k * PI) * .85 * (a[0] < b[0] ? -1 : 1)); }
    return {hat: [.026, .022, .019], sleeve: knit([.017, .015, .0135], {many: 1}), skin: 4.6}; },
  // 4: the classic trench, in dark gabardine, a red scarf
  trench(add, c, M) { const K = [.052, .036, .0225], f = o => wool(K, {fz: .34, sp: .12, ro: .70, ...o}); add('trench', f({fs: seam(5.10)})); add('trench_front', f({fs: stitch('.16', .9)})); add('blouse', linen([.020, .0165, .0145])); add('scarf', silk([.24, .0078, .0102], {ro: .56, sp: .16, fz: .5, wr: .2})); for (const k of [-1, 1]) knob(c, k, J.trench_.strap); return {hat: [.052, .038, .026], sleeve: f({many: 1}), skin: 4.6}; },
  // 5: in the office, without a coat: waistcoat, shirt, tie, watch chain
  vest(add, c, M) { const st = '{float q=(oP.x+.28)/.50,w=fwidth(q),e=abs(fract(q)-.5);A=mix(A,vec3(.30,.215,.125),smoothstep(.030+w*.75,.030-w*.35,e)*min(1.,.05/max(w,.001))*.85);}'; add('vest', wool([.040, .033, .028], {fz: .5, fs: st})); const L = [.024, .0205, .018], f = o => linen(L, {ro: .70, sp: .08, fz: .5, ...o}); add('shirt', f({fs: seam(4.95, .8)})); add('vest_collar', f({})); add('vest_tie', silk(RED));
    add('vest_band', silk(RED, {ro: .55, sp: .2})); const g = gold(), p = J.vest_.arm; for (const s of [-1, 1]) { const e = M3(new T.TorusGeometry(.19, .036, 12, 32), g, c); e.scale.y = 1.25; e.position.set(s * p[0], p[1], p[2] + .03); e.rotation.set(0, s * .12, s * -.16); }
    return {hat: [.026, .022, .019], sleeve: f({many: 1}), skin: 4.9}; },
};
// cloth with a lining: the other face is silk
const two = (m, red) => { m.fragmentShader = m.fragmentShader.replace('void main(){', 'void main(){bool in_=!gl_FrontFacing;').replace(' vec3 C=(shade(', ` if(in_){A=vec3(${red.join(',')})*(.85+.3*fbm(oP*2.));Ro=.40;S_=.30;}vec3 C=(shade(`); return m; };
const knob = (c, k, p) => { const o = M3(new T.SphereGeometry(.17, 24, 14), horn(), c); o.scale.set(1, .4, 1); o.position.set(k * p[0], p[1] + .04, p[2]); o.rotation.z = -k * .2; };
const Z = {}, zAt = (n, x, y) => { const h = J[n], p = new Float32Array(B, h.at, h.n * 3); let z = -9, d = .02; for (let i = 0; i < p.length; i += 3) { const e = (p[i] - x) ** 2 + (p[i + 1] - y) ** 2; if (e < d && p[i + 2] > z) z = p[i + 2]; } return z; };
let NOW = '';
const button = (c, x, y, r) => { const o = new T.Group(), m = horn(), pt = [[0, .10], [.55, .10], [.78, .15], [.93, .13], [1, .05], [.96, -.03]].map(p => new T.Vector2(p[0] * r, p[1] * r * 2)); const b = M3(new T.LatheGeometry(pt, 48), m, o); b.rotation.x = PI / 2; for (const [i, j] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const q = M3(new T.SphereGeometry(r * .10, 12, 8), mat({c: col(.004), ro: .9, sp: .02}), o); q.position.set(i * r * .22, j * r * .22, r * .20); } o.position.set(x, y, zAt(NOW, x, y) + .02); o.rotation.y = x * .09; c.add(o); };
// a neck of her own: slender, its two tendons running down to the hollow between the collar bones
export function neck(M) { return M.neck; }
// Her measures (25/12/2026, the owner: "corrigindo as proporcoes"). The clothes were cut on a body a quarter too small for her head: 34 cm from sleeve to sleeve, a neck of 24 cm round. Laid out from the
// hollow at the foot of the neck they are now 44 cm and 31 cm, as on a slim woman whose head is 21 cm high (one unit = 2.9 cm).
export const BODY = {k: 1.26, at: [0, -4.05, -2.72], neck: 1.20};
function body(M) { const b = new T.Group(), {k, at, neck} = BODY; b.scale.setScalar(k); b.position.set(...at.map(x => x * (1 - k))); M.coat.add(b); const n = M.neck, z = -1.60; n.scale.set(neck, 1, neck); n.position.z = -1.02 + z * (1 - neck); return b; }
export function wear(M, n) {
  for (const x of [...M.coat.children]) M.coat.remove(x); const c = body(M); NOW = n; const r = LOOK[n]((k, m) => M3(geo(k), m, c), c, M); { const g = M.neck.geometry, rows = Math.round(90 * (r.skin - .9) / 5.5); g.setDrawRange(0, 150 * 6 * rows); } if (r.sleeve) H.SLEEVE.mat = r.sleeve; H.SLEEVE.cuff = col(.030, .026, .023); H.SLEEVE.k = r.wide || 1.12; H.SIZE.s = .90; if (r.hat) M.hat.traverse(o => { const a = o.isMesh && o.material.uniforms && o.material.uniforms.alb; if (a && a.value.x > a.value.y * .95 && a.value.x < a.value.y * 1.6) a.value = col(...r.hat); }); return M;
}
