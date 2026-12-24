// The noises of the three short films: only the ones the kit already has (../mandy-kit/fx.js; the keys and the bell are the page's own), each at the second of the picture.
//   NXV_WORK=… node noises.js 1|2|3 → $NXV_WORK/fx1.f32 (stereo, 48 kHz)
const fs = require('fs'), path = require('path'), K = path.resolve(__dirname, '../mandy-kit'), WHO = +process.argv[2], LEN = {1: 15, 2: 16.8, 3: 15.6}[WHO], E = [];
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .24) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * rnd())); }, slam = (t, g = 1) => { add(t, 'slap', .55 * g, 0); add(t, 'thud', .65 * g); }, flash = t => { add(t, 'switch', .8); add(t + .01, 'puff', 1.5); add(t + .02, 'slap', .8, 1); }, count = (t, n = 12, g = .20) => { for (let i = 0; i < n; i++) add(t + .5 * (i / n) ** 1.6, 'stick', g * (.7 + .5 * rnd())); };
const sign = (t, n1, n2 = 11) => { [0, .06, .13].forEach(q => add(t + q, 'switch', .45)); for (let i = 0; i < 6; i++) add(t + i * .06, 'spark', .6 + .3 * rnd()); for (let i = 0; i < 4; i++) add(t + .5 + i * .05, 'spark', .5 + .3 * rnd()); for (let i = 0; i * .5 < LEN - t - .4; i++) add(t + .2 + i * .5, 'neon', .7); for (let i = 0; i < 4; i++) add(t + .6 + i * .45 + .2 * rnd(), 'drop', .14, i); keys(t + .62, n1, 40, .20); add(t + 1.05, 'swish', .30, .22); add(t + 1.12, 'slap', .30, 0); keys(t + 1.45, n2, 40, .16); };
if (WHO === 1) {
  add(0, 'thud', .5); add(1.0, 'thud', .5); add(.35, 'growl', .55, 1.1); add(2.0, 'thunder', 1.1, 0); add(2.34, 'thunder', .6, 1); slam(2.0, .9);
  add(2.98, 'slats', .7, .5); add(3.02, 'swish', .45, .4); slam(3.38, .7); slam(3.5, 1.2); add(3.92, 'puff', .30); add(4.0, 'swish', .30, .2); count(4.05); keys(4.22, 22, 44); keys(4.5, 11, 34, .16); flash(5.0);
  add(5.48, 'swish', .6, .4); slam(5.88, .7); slam(6.0, 1.2); count(6.55, 9); add(6.72, 'growl', 1.7, 1.1); add(6.74, 'claw', .6); keys(6.72, 23, 44, .18); flash(7.5);
  add(7.98, 'swish', .6, .35); slam(8.38, .7); slam(8.5, 1.2); flash(9.0); count(9.05, 10); [9.46, 9.58, 9.70, 9.81, 9.92].forEach((t, i) => add(t, 'claw', .55 - .07 * i)); add(9.48, 'swish', .8, .55); slam(10.0, .9); keys(10.02, 24, 70, .24);
  add(10.48, 'tear', .7, .34); [10.52, 10.70, 10.88].forEach((t, i) => { add(t, 'slap', .8, i); add(t + .01, 'stick', .5); }); add(11.02, 'swish', .4, .24); slam(11.25, .8); slam(11.5, 1.1); add(11.52, 'bell', .30); sign(12.5, 26); }
if (WHO === 2) { const b = n => n * .3, s = i => b(8 + 4 * i);
  slam(.02, 1); slam(.32, 1); slam(b(3), .9); slam(b(4), .9); slam(b(6), 1.4); add(.86, 'swish', .45, .4); add(1.58, 'silk', .5, .4); add(1.60, 'glove', .5, .2);
  for (let i = 0; i < 7; i++) { add(s(i) - .02, ['slats', 'swish', 'slats', 'slats', 'slats', 'swish', 'slats'][i], .55, .26); slam(s(i), .7); slam(s(i) + .3, .6); keys(s(i) + .06, 15, 60, .13); }
  [.02, .30, .52, .80].forEach((q, i) => add(s(0) + .16 + q * .8, 'coin', .30 + .10 * i)); add(s(0) + .82, 'growl', .5, .5);
  for (let i = 0; i < 9; i++) add(s(1) + .10 + i * .07, 'stick', .42); add(s(1) + .74, 'glove', .7, .1); add(s(1) + .74, 'switch', .9); add(s(1) + .80, 'slap', .9, 0); add(s(1) + .80, 'bell', .22);
  for (let i = 0; i < 9; i++) add(s(2) + .26 + i * .055, 'flip', .50 - .02 * i); add(s(2) + .26, 'glove', .5, .1);
  add(s(3) + .02, 'switch', .8); add(s(3) + .10, 'silk', .4, .7); add(s(3) + .88, 'slap', 1, 0); add(s(3) + .88, 'thud', .8);
  add(s(4) + .20, 'slide', 1.2, .32); add(s(4) + .50, 'slap', .6, 1); add(s(4) + .66, 'slap', 1.1, 0); add(s(4) + .66, 'thud', .8);
  for (let i = 0; i < 12; i++) add(s(5) + .05 + .57 * (i / 12) ** 1.7, 'stick', .30 + .01 * i); add(s(5) + .76, 'glove', .6, .1); add(s(5) + .76, 'switch', .5); add(s(5) + .84, 'slap', 1, 0); add(s(5) + .84, 'bell', .28);
  add(s(6) + .46, 'glove', .6, .1); add(s(6) + .48, 'lock', .9, 0); add(s(6) + .52, 'creak', .7, .45);
  add(b(36) - .02, 'slide', 1.0, .14); add(b(36.5), 'slap', 1.8, 0); add(b(36.5), 'thud', 1.8); add(b(36.5) + .02, 'steel', .35, 0); add(b(36.5) + .10, 'settle', .6, .6);
  add(b(40) - .05, 'tear', .6, .34); add(b(40) + .5, 'silk', .5, .4); slam(b(40) + .06, .6); slam(b(41.5), 1); keys(b(44), 20, 60, .16); add(b(44) + .22, 'swish', .35, .25); slam(b(44) + .26, .9); slam(b(44) + .38, .6); [0, .05, .11, .18].forEach((q, i) => add(b(44) + .30 + q, 'coin', .42 - .06 * i)); keys(b(45.6), 30, 60, .13); sign(b(48), 26); }
if (WHO === 3) { const b = n => n * .6;
  add(.10, 'silk', .6, .6); add(.72, 'glove', .7, .2); slam(b(1.5), 1.1); slam(b(2.5), 1.2);
  [[4, 'slats'], [8, 'swish'], [12, 'slats']].forEach(([x, w], i) => { const t = b(x); add(t - .02, w, .6, .36); slam(t, .9); add(t + .06, 'swish', .40, .4); add(t + .52, 'silk', .40, .3); add(t + .88, 'silk', .40, .28); add(t + 1.20, 'ding', .34); add(t + 1.21, 'glove', .4, .1); add(t + 1.50, 'swish', .28, .2); keys(t + 1.52, [22, 18, 24][i], 48, .22); });
  add(b(16), 'swish', .4, .4); keys(b(16) + .2, 22, 30, .12); slam(b(16) + 1.54, .8); slam(b(16) + 1.73, .8); slam(b(16) + 1.90, 1.3); add(b(16) + 1.58, 'bell', .24); sign(b(21), 26); }
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", `[['fx${WHO}', out]]`).replace(/\b77\b(?= \* 96000|; s0)/g, String(LEN + 1)).replace('s < 72', 's < ' + Math.floor(LEN));
const m = require('module'), M = new m(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = m._nodeModulePaths(K); global.__E = E; M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
