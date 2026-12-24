// The cursor of the page: her hand in the red glove, drawn once by the engine of the film, with its transparency → cursor0.png (pointing) and cursor1.png (pressing)
// NXV_WORK=… node cursor.js
const {execFileSync} = require('child_process'), fs = require('fs'), W = process.env.NXV_WORK, D = __dirname;
const js = `(async () => { const g = await import('./gfx.js'), H = await import('./hands.js'), {T, R, cam, scene} = g; scene.children.forEach(o => o.visible = false);
 const h = H.hand('red', 'fine', {seed: 3}), s = H.sleeve({c: g.col(.052, .041, .032), len: 3.2}), w = new T.Group(); w.add(h, s); scene.add(w); w.rotation.set(-.32, Math.PI - .25, 0); const out = [];
 const P0 = {index: [6, 9, 7, 1], middle: [66, 92, 54, 0], ring: [74, 92, 56, -2], pinky: [78, 88, 54, -4], thumb: [24, 44, 30, 40, -34], w: [-4, 0]}, P1 = {...P0, index: [30, 34, 22, 1], w: [6, 0]};
 for (const P of [P0, P1]) { h.userData.set(P); g.lamp([-7, 9, 13], [0, 0, 0], {c: [2.0, 1.56, 1.0], cone: 30, soft: 12}); g.lights({rd: [.9, .3, -.2], rc: [1.1, .8, .5], sd: [-.9, .3, .2], sc: [.8, .6, .4], at: [.10, .085, .07], ek: .6});
  const V = {p: [0, .9, 17], to: [0, .9, 0], fov: 30, foc: 17, ap: 0, roll: -.50}; g.ov.clearRect(0, 0, 1920, 1080); Object.assign(g.F.bl, {value: 0}); g.F.vg.value = 0; g.F.gr.value = 0; g.render(1, () => V, 8, 0); R.getContext().finish(); const a = document.getElementById('gl').toDataURL('image/png');
  cam.fov = V.fov; cam.up.set(0, 1, 0); cam.position.set(...V.p); cam.lookAt(...V.to); cam.rotateZ(V.roll); cam.clearViewOffset(); cam.updateMatrixWorld(); cam.updateProjectionMatrix(); const M = new T.MeshBasicMaterial({color: 0xffffff, side: T.DoubleSide}); scene.overrideMaterial = M; const bg = scene.background; scene.background = null; R.setRenderTarget(null); R.setClearColor(0, 1); R.clear(); R.render(scene, cam); R.getContext().finish(); scene.overrideMaterial = null; const b = document.getElementById('gl').toDataURL('image/png');
  const tip = new T.Vector3(...h.userData.tip.index).multiplyScalar(.345).applyMatrix4(w.matrixWorld).project(cam); out.push([a, b, [(tip.x * .5 + .5) * 1920, (.5 - tip.y * .5) * 1080]]); }
 return out; })()`;
const o = JSON.parse(execFileSync('node', [D + '/rec.js', 'eval', js], {maxBuffer: 1 << 28}).toString().replace(/^page:.*\n/gm, '').split(/\n\]\n/)[0] + '\n]');
o.forEach(([a, b, t], i) => { fs.writeFileSync(`${W}/c${i}.png`, Buffer.from(a.split(',')[1], 'base64')); fs.writeFileSync(`${W}/m${i}.png`, Buffer.from(b.split(',')[1], 'base64')); console.log(i, t); });
fs.writeFileSync(W + '/tips.json', JSON.stringify(o.map(x => x[2])));
