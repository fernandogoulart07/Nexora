// Her suit (tailor.py) in place of the trench coat: dress(M) after mandy(). Chalk stripes that follow the cut: down the body, along the free edge of the lapels, round the neck on the collar.
import {T, PI, v3, col, cl, mix, sm, mat, M3} from './gfx.js';
import {brass, tube} from './props.js';
import * as H from './hands.js';
const J = await (await fetch('tailor.json')).json(), B = await (await fetch('tailor.bin')).arrayBuffer();
const geo = n => { const h = J[n], q = new T.BufferGeometry(), f = (o, k) => new T.BufferAttribute(new Float32Array(B, h.at + h.n * o, h.n * k), k); q.setAttribute('position', f(0, 3)); q.setAttribute('normal', f(12, 3)); q.setAttribute('uv', f(24, 2)); q.setIndex(new T.BufferAttribute(new Uint32Array(B, h.at + h.n * 32, h.m * 3), 1)); return q; };
export const WOOL = [.036, .031, .029], CHALK = [.36, .30, .225], GAP = .56;
// a stripe is a thread of chalk, not a line of paint: broken by the weave, and it goes when it is thinner than a point
export const stripe = (e, k = 1) => `{float q=(${e})/${GAP.toFixed(3)},w=fwidth(q),s=abs(fract(q)-.5),b=.72+.28*sin(oP.y*41.)*smoothstep(1.6,.5,fwidth(oP.y*41.));float g=smoothstep(.030+w*.75,.030-w*.35,s)*min(1.,.060/max(w,.001))*step(w,.5);A=mix(A,vec3(${CHALK.join(',')})*b,g*${k.toFixed(2)});}`;
export const wool = (e, o = {}) => mat({c: col(...WOOL), ro: .80, sp: .10, fz: .55, wr: .24, k: 'twill', ...o, fs: stripe(e, o.chalk ?? 1) + (o.fs || '')});
const silk = (c, o = {}) => mat({c: col(...c), ro: .40, sp: .40, fz: .10, wr: .10, ...o, fs: 'float rp=sin((oP.x*.9-oP.y)*92.)*smoothstep(1.5,.5,fwidth((oP.x*.9-oP.y)*92.));A*=.92+.12*rp;N=normalize(N+vec3(rp*.05,rp*.05,0.)+(vn3(oP*1.7)*.10));' + (o.fs || '')});
export function dress(M, o = {}) {
  const c = M.coat; for (const x of [...c.children]) c.remove(x); const add = (n, m) => M3(geo(n), m, c);
  const seam = `{float ax=abs(oP.x),e=ax-5.62-.10*(oP.y+6.4)-.055*(oP.z+2.6)*(oP.z+2.6);A*=1.-.55*smoothstep(.075,.0,abs(e))*step(-10.5,oP.y);}`;
  // on the sleeve the stripes hang with the arm, on the body they stand straight
  const jac = wool('abs(oP.x)>5.62+.10*(oP.y+6.4)+.055*(oP.z+2.6)*(oP.z+2.6)?atan(oP.z+2.5,(abs(oP.x)-(5.78+.153*(-6.66-oP.y))))*1.24+.28:oP.x+.28', {fs: seam}); add('jacket', jac);
  add('lapel', wool('vU.x-.20', {fz: .7, fs: '{float d=abs(vU.x)-.085;A*=1.-.5*smoothstep(.022,.008,abs(d))*step(.004,abs(vU.x))*smoothstep(.2,.3,abs(fract(vU.y*7.)-.5));}'})); add('collar', wool('vU.x+.1', {fz: .7}));
  const lin = o => mat({c: col(.50, .455, .385), ro: .74, sp: .07, wr: .30, ...o}); add('shirt', lin({fs: '{float a=abs(oP.x);A*=1.-.30*smoothstep(.035,.0,abs(a-.33));A*=.96+.04*fbm(oP*4.);}'})); add('points', lin({fs: '{float e=1.-vU.y;A*=1.-.16*smoothstep(.020,.008,abs(e-.075))*smoothstep(.2,.3,abs(fract(vU.x*60.)-.5));}'})); add('band', lin({}));
  const red = [.30, .009, .013]; add('tie', silk(red)); const knot = add('knot', silk(red)); M.suit = {knot, jac};
  // the gold bar that lifts the knot, its two ends on the points of the collar
  const g = mat({c: col(.62, .40, .13), ro: .30, sp: 1.1, me: .35, fz: .2, wr: .2}), y = -5.50, z = J.knot_z + .12; const bar = tube([[-.98, y + .02, z - .20], [-.5, y, z + .02], [0, y - .01, z + .07], [.5, y, z + .02], [.98, y + .02, z - .20]], .034, g, c, 40); for (const s of [-1, 1]) { const e = M3(new T.SphereGeometry(.068, 20, 14), g, c); e.position.set(s * .98, y + .02, z - .19); }
  H.SLEEVE.mat = wool(`vU.x*${(16 * GAP).toFixed(3)}`, {many: 1}); return M;                                                    // the sleeve of the arm she lifts is of the same cloth
}
