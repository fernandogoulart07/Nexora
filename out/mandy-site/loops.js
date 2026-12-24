// Mandy in the office of MANDY FILES: one figure, one lamp, one camera, so that any loop can follow any other.
import * as X from '/gfx.js'; const {F, PI, mix, sm, col, scene, lamp, lights, render, R} = X; const {mandy, POSES} = await import('/mandy.js'), GE = await import('/gestures.js');
const q = new URLSearchParams(location.search), C = q.get('c'), M = mandy(); scene.add(M.g);
M.coat.traverse(o => { if (o.isMesh && o.geometry.parameters?.radius === .19) o.visible = false; });                                                        // the buttons of the straps: from here only two black dots
const H0 = +(q.get('h') || 16.4), Y0 = +(q.get('y') || -1.0), X0 = +(q.get('x') || 0);
const cam = () => { const fov = 24, z = H0 / 2 / Math.tan(fov * PI / 360); return {p: [X0, Y0, z], to: [X0, Y0, 0], fov, foc: z - .3, ap: .02, vol: 0}; };
// a desk lamp in a dark room: a warm pool on the face, the coat goes under in the shadow; gold on one shoulder, red on the other
const LT = {p: [.34, .10], k: [2.42, 1.63, .82], g: [2.7, 1.62, .46], sd: [-.86, .42, -.95], r: .55, f: .5, b: .18};
const gob = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'), g = (v, a = 1) => `rgba(${v},${v},${v},${a})`, G = x.createLinearGradient(0, 60, 0, 420), V = o => Math.round(o * 255);
  G.addColorStop(0, g(V(LT.p[0]))); G.addColorStop(.30, g(V(LT.p[0]))); G.addColorStop(.62, g(V(LT.p[1]))); G.addColorStop(1, g(0)); x.fillStyle = G; x.fillRect(0, 0, 512, 512);
  x.filter = 'blur(6px)'; x.fillStyle = g(255, LT.b); for (let i = 0; i < 6; i++) x.fillRect(-20, 262 + i * 34, 560, 13);                                    // what is left of the blinds, on the chest only
  x.filter = 'blur(24px)'; x.fillStyle = '#fff'; x.beginPath(); x.ellipse(262, 196, 74, 84, 0, 0, 7); x.fill(); x.filter = 'none'; return new X.T.CanvasTexture(c); })();
const LIT = () => { lamp([-8, 7, 14], [0, -2.0, 0], {c: LT.k, cone: 36, soft: 9, sr: .003, g: gob, gk: 1, y: .02}); lights({rd: [.92, .22, -.62], rc: [LT.r, LT.r * .06, LT.r * .04], sd: LT.sd, sc: LT.g, at: [.020, .014, .008], ab: [.007, .005, .003], ek: .34, hk: .14, pp: [4, -5, 9], pc: [.44 * LT.f, .29 * LT.f, .13 * LT.f]}); };
// the gloved hand: which clip has one, and when it is there
const GEST = {brim: [() => GE.salute(M, {side: 1}), .98], loupe: [() => GE.loupe(M, {side: 1, eye: 1, hold: 2.0}), 1.10], hush: [() => GE.hush(M, {side: 1, hold: 1.05}), .98]}[C], S = GEST && GEST[0](), T0 = GEST && GEST[1];
F.ex.value = +(q.get('ev') || 1.12); F.bl.value = .5; F.sp.value = +(q.get('sp') || .5); F.ab.value = 0; F.gr.value = 0; F.vg.value = 0; F.mt.value = 1;
const PQ = POSES.q[C]; window.__n = Math.floor((PQ.f.length - 1) / 2);
window.__frame = async (i, n) => { const s = PQ.t0 + (i + .5) / 30; await M.load(C, s); M.U.nk.value = .02; M.U.lg.value = .6; M.U.pu.value = .42; M.coat.visible = true; await render(s, u => { M.set(C, u); LIT(); const c = cam(); S && S.set(u, T0, c.p); return c; }, n || 5, .5); R.getContext().finish(); return 1; }; window.__ready = 1;
