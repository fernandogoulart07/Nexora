// Mandy in the office of MANDY FILES: one figure, one lamp, one camera, so that any loop can follow any other.
import * as X from '/gfx.js'; const {T, F, PI, mix, sm, col, scene, lamp, lights, render, R} = X; const {mandy, POSES} = await import('/mandy.js'), GE = await import('/gestures.js'), {OFFICE: O_} = await import('/office.js');
const q = new URLSearchParams(location.search), C = q.get('c'), M = mandy(); scene.add(M.g);
(await import('/tailor.js')).dress(M);                                                                                                                                 // in the office she has taken the coat off: her own suit
const H0 = +(q.get('h') || 16.4), Y0 = +(q.get('y') || -1.3), X0 = +(q.get('x') || 0);
const cam = () => { const fov = 24, z = H0 / 2 / Math.tan(fov * PI / 360); return {p: [X0, Y0, z], to: [X0, Y0, 0], fov, foc: z - .3, ap: .02, vol: 0}; };
// a desk lamp in a dark room: a warm pool on the face, the coat goes under in the shadow; gold on one shoulder, red on the other
const LIT_ = q.get('lit');
const LT = {p: [.34, .36, .27], k: [2.42, 1.63, .82], g: [2.7, 1.62, .46], sd: [-.86, .42, -.95], r: .60, f: 2.2, pp: [-4, -5, 9.5], a: 2, e: .18, ...JSON.parse(q.get('lt') || '{}')};
const gob = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'), g = (v, a = 1) => `rgba(${v},${v},${v},${a})`, G = x.createLinearGradient(0, 60, 0, 512), V = o => Math.round(o * 255);
  G.addColorStop(0, g(V(LT.p[0]))); G.addColorStop(.30, g(V(LT.p[0]))); G.addColorStop(.56, g(V(LT.p[1]))); G.addColorStop(.80, g(V(LT.p[2]))); G.addColorStop(1, g(V(LT.e))); x.fillStyle = G; x.fillRect(0, 0, 512, 512);
  x.filter = 'blur(24px)'; x.fillStyle = '#fff'; x.beginPath(); x.ellipse(262, 196, 74, 84, 0, 0, 7); x.fill(); x.filter = 'none'; return new X.T.CanvasTexture(c); })();
const LIT = () => { if (LIT_) { lamp([-8, 9, 16], [0, -2, 0], {c: [2.2, 2.0, 1.7], cone: 40, soft: 6, sr: .003}); lights({rd: [.92, .3, -.4], rc: [.9, .5, .4], sd: [-.86, .42, -.6], sc: [1.2, .9, .6], at: [.12, .11, .10], ab: [.05, .045, .04], ek: .5, hk: .2, pp: [4, -3, 12], pc: [1.2, 1.1, .9]}); return; } lamp([-8, 7, 14], [0, -2.0, 0], {c: LT.k, cone: 36, soft: 9, sr: .003, g: gob, gk: 1, y: .02}); lights({rd: [.92, .22, -.62], rc: [LT.r, LT.r * .06, LT.r * .04], sd: LT.sd, sc: LT.g, at: [.020 * LT.a, .014 * LT.a, .008 * LT.a], ab: [.007 * LT.a, .005 * LT.a, .003 * LT.a], ek: .34, hk: .14, pp: LT.pp, pc: [.44 * LT.f, .29 * LT.f, .13 * LT.f]}); };
// the gloved hand: which clip has one, and when it is there
// when her head goes down the brim must not hide her eyes: the hat sits a little further back, as far as she bows (not when she pulls it down herself)
const EU = new T.Euler(), BR = () => { if (C === 'hat' || q.get('of') === 'hat') return; EU.setFromQuaternion(M.head.quaternion, 'YXZ'); const k = Math.max(0, EU.x - .055); M.hat.rotation.x -= .80 * k; M.hat.position.y += 1.1 * k; };
const GEST = {brim: [() => GE.salute(M, {side: 1, kind: 'tan'}), .98], loupe: [() => GE.loupe(M, {side: 1, kind: 'tan', eye: 1, hold: 2.0}), 1.10], hush: [() => GE.hush(M, {side: 1, kind: 'tan', hold: 1.05}), .98]}[C], S = GEST && GEST[0](), T0 = GEST && GEST[1], OF = q.get('of') || C, HN = O_[OF.replace(/_[lr]$/, '')] && O_[OF.replace(/_[lr]$/, '')](M, /_l$/.test(OF) ? -1 : 1), UU = +q.get('u') || 0;
F.ex.value = +(q.get('ev') || 1.12); F.bl.value = .5; F.sp.value = +(q.get('sp') || .5); F.ab.value = 0; F.gr.value = 0; F.vg.value = 0; F.mt.value = 1;
const PQ = POSES.q[C]; window.__n = Math.floor((PQ.f.length - 1) / 2);
window.__frame = async (i, n) => { const s = PQ.t0 + (i + .5) / 30; await M.load(C, s); M.U.nk.value = .02; M.U.lg.value = .6; M.U.pu.value = .42; M.coat.visible = true; await render(s, u => { M.set(C, u); BR(); LIT(); const c = cam(); S && S.set(u, T0, c.p); HN && HN(u, UU ? UU + u - s : u - PQ.t0, c.p); return c; }, n || 5, .5); R.getContext().finish(); return 1; }; window.__ready = 1;
