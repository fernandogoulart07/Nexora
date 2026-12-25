// The model sheet: Mandy alone, always under the same eight lights, so that a change can be judged against the picture of before.
// PAGE=model.html node rec.js preview 0,1,2,3,4,5,6,7 6 (it needs the frames of one face: SHOT below, made by acting.py)
import * as X from './gfx.js'; const {L, F, PI, mix, scene, lamp, lights, blinds, render, R} = X; const {mandy} = await import('./mandy.js');
const q = new URLSearchParams(location.search), SHOT = {W: ['r1', 9.2], T: ['r3', 63.4], N: ['r2', 29.5]}, M = mandy(); scene.add(M.g); window.__M = M; window.__L = L;
F.ex.value = 1.1; F.bl.value = .5; F.sp.value = .92; F.ab.value = .002; F.gr.value = .8;
const near = (h, x, y, dx = 0, dy = 0) => { const fov = 24, z = h / 2 / Math.tan(fov * PI / 360); return {p: [x + dx * z, y + dy * z, z], to: [x, y, 0], fov, foc: z - .3, ap: .04}; };
const lit = (k, p, o = {}) => lamp(p, o.to || [0, -.2, 0], {c: [1.70 * k, 1.34 * k, .88 * k], cone: 20, soft: 9, sr: .003, ...o}), rim = (r, s, o = {}) => lights({rd: [.92, .16, -.10], rc: [r, r * .055, r * .035], sd: [-.92, .28, -.4], sc: [s, s * .8, s * .52], at: [.024, .019, .015], ek: .3, hk: .3, pp: [3, -6, 9], pc: [.34, .25, .15], ...o});
const H = await import('./hands.js'), Hs = [['white', 'rest'], ['white', 'open'], ['black', 'tense'], ['red', 'grip']].map(([k, p], i) => { const h = H.hand(k, 'fine'); h.userData.set(H.POSE[p]); h.visible = false; if (i === 1) h.scale.x = -1; h.position.set(0, -.3, 0); scene.add(h); return h; });
const hands = (a, b, o = {}) => () => { M.g.visible = false; Hs.forEach((h, i) => { h.visible = i === a || i === b; h.position.x = i === a ? -2.3 : 2.3; h.rotation.set(o.rx ?? -.25, i === a ? (o.ra ?? 0) : (o.rb ?? 0), 0); }); lit(o.k ?? 1.1, [-7, 9, 12], {cone: 30}); rim(1.0, .7, {hk: 0}); return near(o.h ?? 7.6, o.x ?? 0, o.y ?? .75); };
const V = [
  ['T', () => { lit(1.0, [-8, 6, 13]); rim(.8, .35); return near(6.4, 0, -.2); }],                                            // the desk lamp
  ['N', () => { lit(.95, [-7, 3.5, 13]); rim(.6, .3); return {...near(2.5, 0, .42), ap: .02}; }],                                // the eyes
  ['T', () => { lit(1.0, [-10, 5, 10]); rim(1.1, .6); return near(7.0, .3, 0, .34, .02); }],                                 // turned
  ['T', () => { lit(.16, [-9, 7, 9]); rim(1.6, 1.3, {at: [.010, .008, .006], pc: [.10, .07, .04]}); return near(6.4, 0, -.2); }],  // two rims, the dark
  ['W', () => { lit(1.0, [-9, 8, 14], {cone: 34}); rim(1.0, .5); return near(13.5, 0, -1.0, .06, .03); }],                    // the coat
  ['T', () => { lit(1.0, [-8, 6, 13]); rim(.9, .5); return {...near(3.0, 1.2, 2.3, .05, -.03), ap: .03}; }],                    // hat and fringe
  ['T', () => { lit(1.0, [-9, 5, 12]); rim(1.2, .7); return {...near(3.0, -1.9, -.1), ap: .03}; }],                            // the hair at the side
  ['T', () => { lit(1.0, [-1.5, -8.6, 11.5], {soft: 13}); rim(.25, .15, {hk: 0, pc: [0, 0, 0]}); return near(5.2, 0, .1); }],
  ['T', hands(0, 1, {rb: PI})], ['T', hands(2, 3, {ra: .5, rb: -.6})], ['T', hands(1, 2, {ra: PI, rb: PI, rx: -.35, h: 3.4, y: 2.0, x: 1.6})],
  ['N', () => { lit(.95, [-7, 3.5, 13]); rim(.6, .3); return {...near(1.15, -1.22, .33), ap: .015}; }]];                  // one eye                       // the gloves: white, black, red; back and palm      // the light under her chin
let v, cur = -1; window.__frame = async (t, n) => { const i = Math.floor(t); if (cur !== i) { const [s, f] = V[i], [name, at] = SHOT[s]; await M.load(name, at); M.set(name, at); M.U.lg.value = .6; M.U.pu.value = .42; M.U.eg.value = 0; L.tm.value = t; M.g.visible = true; Hs.forEach(h => h.visible = false); v = f(); cur = i; } await render(SHOT[V[i][0]][1], () => v, n || 6, .5); R.getContext().finish(); return 1; }; window.__ready = 1;
