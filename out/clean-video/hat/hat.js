// Mandy's hat alone (the fedora of out/mandy-kit/mandy.js), on nothing: PNG with alpha. window.__hat(rx, ry, rz, lightAngle)
import {MANY_, T, L, PI, v3, col, mix, sm, mat, surf, M3, lamp, lights, R} from './gfx.js';
const TM = 'C=C*.50;C=C/(1.+C*.40);C=pow(max(C,vec3(0)),vec3(1./2.2));', mt = o => mat({...o, post: TM}), hat = new T.Group(), sc = new T.Scene(), cam = new T.PerspectiveCamera(16.5, 1.5, 1, 200);
R.setClearColor(0x000000, 0); R.setSize(2100, 1400, false);
  // the fedora
  const felt = mt({c: col(.105, .088, .073), ro: .84, sp: .13, fz: .60, k: 'felt', wr: .15}), H = 3.75, AX = 3.62, AZ = 4.15;
  const dro = z => z > 0 ? -1.15 * (z / 6.6) ** 2 : 0;
  M3(surf((u, v) => { const a = u * 2 * PI, f = v * PI / 2, r = Math.pow(Math.max(0, Math.cos(f)), .30) * (1 - .17 * sm(v, 0, .55)), y0 = Math.pow(Math.sin(f), .62) * H; let x = Math.cos(a) * AX * r, z = Math.sin(a) * AZ * r, y = y0;
    const top = sm(y0 / H, .55, 1); x *= 1 - .34 * Math.exp(-(((z - 2.7) / 1.5) ** 2)) * sm(y0 / H, .35, .8) * (z > 0 ? 1 : 0); y -= top * (1.15 * Math.exp(-((x / 1.05) ** 2)) * sm(z, -4.6, -1) * (1 - .55 * sm(z, 1.8, 3.6)) + .10 * z * .5); return [x, y - .1 + dro(z) * .72 * (1 - v), z]; }, 220, 90, 1), felt, hat);
  const edge = (a, r) => [Math.cos(a) * mix(AX * .99, 6.1, r), Math.sin(a) * mix(AZ * .99, 6.6, r)], brimY = (x, z, a, r) => dro(z) + .95 * r ** 1.7 * Math.abs(Math.cos(a)) ** 2.2 + (z < 0 ? .8 * r ** 1.5 * Math.sin(-a) ** 2 : 0) - .15 * (z > 0 ? 1 : 0) * 0;
  const rim_ = ST_ => mt({c: col(.105, .088, .073), ro: .84, sp: .13, fz: .60, k: 'felt', wr: .15, fs: ST_});
  for (const s of [0, 1]) M3(surf((u, r) => { const a = u * 2 * PI, [x, z] = edge(a, r); return [x, brimY(x, z, a, r) - .10 * s, z]; }, 260, 30, 1), rim_(`{float e=abs(vU.y-.958),u=vU.x*430.,f=abs(fract(u)-.5),w=fwidth(u);float q=smoothstep(.0052,.0026,e)*smoothstep(.36,.30,f)*smoothstep(1.2,.5,w);A*=1.-.32*smoothstep(.016,.004,e)*(1.-q);A*=1.+.9*q;N=normalize(N+vec3(0,(vU.y-.958)*22.*smoothstep(.014,.0,e),0));}`), hat);
  M3(surf((u, w) => { const a = u * 2 * PI, [x, z] = edge(a, 1), q = w * 2 * PI; return [x * (1 + .010 * Math.cos(q)), brimY(x, z, a, 1) - .05 + .074 * Math.sin(q), z * (1 + .010 * Math.cos(q))]; }, 260, 12, 1), mt({c: col(.060, .049, .041), ro: .58, sp: .20, fz: .3, k: 'rib', rib: 7200}), hat);          // the edge bound in ribbon
  M3(surf((u, r) => { const a = u * 2 * PI, x = Math.cos(a) * AX * r, z = Math.sin(a) * AZ * r; return [x, dro(z) - .06, z]; }, 90, 10, 1), new T.MeshBasicMaterial({color: 0x0a0808, side: T.DoubleSide}), hat);
  const silk = rib => mt({c: col(.46, .0095, .017), ro: .66, sp: .15, fz: .25, k: 'rib', rib, wr: .12}), red = silk(4600), bandR = (a, y) => { const f = Math.asin(Math.min(1, Math.pow(Math.max(0, y) / H, 1 / .62))), k = Math.pow(Math.cos(f), .30) * (1 - .17 * sm(f * 2 / PI, 0, .55)) + .016; return [Math.cos(a) * AX * k, Math.sin(a) * AZ * k]; };
  const onBand = (a, y, o) => { const [x, z] = bandR(a, y), l = Math.hypot(x / AX ** 2, z / AZ ** 2); return [x + x / AX ** 2 / l * o, y + .02 + dro(z) * .72 * (1 - y / 1.18 * .35), z + z / AZ ** 2 / l * o]; };
  M3(surf((u, v) => onBand(u * 2 * PI, v * .90, .02 * Math.sin(v * PI) + .012 * Math.sin(u * 37 + v * 3) * Math.sin(v * PI)), 260, 14, 1), red, hat);
  // the bow: flat, tailored, laid on the band: two folds on each side and the knot that holds them
  { const A0 = 2.12, fold = (s, len, hw, o) => surf((u, v) => { const w = 2 * v - 1, L_ = u * len - (u > .8 ? (u - .8) / .2 * .055 * (1 - Math.abs(w)) : 0), h = hw * (.80 + .20 * u); return onBand(A0 + s * L_, .45 + h * w, o + .10 * Math.sin(Math.min(1, u * 1.25) * PI) * (1 - .35 * w * w) + .02 * Math.sin(w * 5 + u * 4) * u); }, 34, 16), sr = silk(330);
    for (const s of [-1, 1]) { M3(fold(s, .315, .38, .050), sr, hat); M3(fold(s, .225, .45, .135), sr, hat); }
    M3(surf((u, v) => { const w = 2 * u - 1, y = .45 + .48 * (2 * v - 1); return onBand(A0 + .058 * w * (1 + .12 * (2 * v - 1) ** 2), y, .10 + .19 * Math.sqrt(Math.max(0, 1 - w * w)) + .012 * Math.sin(w * 9)); }, 18, 20), silk(60), hat); }
  const HP = v3(-.12, 2.52, -3.35), PV = v3(-.137, .005, -1.2);
sc.add(hat);
window.__hat = (rx, ry, rz, la = 0) => { hat.rotation.set(rx, ry, rz); hat.position.set(0, -1.4, 0); hat.updateMatrixWorld(true); cam.position.set(0, 5.2, 48); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(); L.cP.value.copy(cam.position); L.hM.value.copy(hat.matrixWorld).invert();
  lamp([-14 + la, 18, 20], [0, 0, 0], {cone: 40, soft: 10, sh: 0, c: [2.0, 1.75, 1.5]}); L.sK.value = 0; lights({rd: [.95, .35, -.35], rc: [2.6, 2.5, 2.8], sd: [-.95, .3, -.45], sc: [1.6, 1.7, 2.3], at: [.10, .095, .10], ab: [.03, .028, .032], ek: .5});
  R.setRenderTarget(null); R.clear(); R.render(sc, cam); return document.getElementById('gl').toDataURL('image/png'); };
window.__ready = 1;
