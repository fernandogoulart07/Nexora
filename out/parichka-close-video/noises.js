// The noises of the film: only the ones the kit already has (mandy-kit/fx.js: the page's own keys and bell, and the ones of the films), each at the second of the picture (v.js).
//   KIT=… NXV_WORK=… node noises.js → $NXV_WORK/fx.f32 (stereo, 48 kHz). The folder that shuts is the sound of the site itself (assets/noir/o-shut, in mix.py).
const fs = require('fs'), path = require('path'), K = process.env.KIT || path.resolve(__dirname, '../mandy-kit'), B = 60 / 76, BAR = 4 * B, LEN = 7.25 * BAR, E = [], T = {open: 0, warn: BAR, fall: 2 * BAR, pct: 3 * BAR, not: 4 * BAR, shut: 5 * BAR, sign: 6 * BAR};
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .24) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * rnd())); }, slam = (t, g = 1) => { add(t, 'slap', .55 * g, 0); add(t, 'thud', .65 * g); }, stamp = (t, g = 1) => { add(t, 'slap', 1.6 * g, 0); add(t, 'thud', 1.7 * g); add(t + .02, 'steel', .35 * g, 0); add(t + .10, 'settle', .6 * g, .6); };
// the name, the glass, the address typed
slam(.004, 1.1); add(.2, 'glove', .5, .2); slam(B, 1); keys(.42, 38, 22, .10); add(1.42, 'swish', .4, .26); keys(1.55, 42, 60, .16);
// three slips of paper
{ const t = T.warn; add(t - .02, 'slats', .65, .4); slam(t + .02, 1); slam(t + B, 1.1); [.30, B + .25, 2 * B + .2].forEach((q, i) => { add(t + q - .04, 'swish', .42, .22); add(t + q + .2, 'slap', .5 + .1 * i, 0); }); keys(t + 2.75 * B, 30, 110, .18); }
// the price goes down: a tick for every step, lower and lower
{ const t = T.fall; add(t - .02, 'swish', .6, .36); slam(t + .02, .9); for (let i = 0; i < 22; i++) add(t + .35 + (BAR - .6) * (i / 22) ** .8, 'stick', .14 + .012 * i); add(t + .55, 'coin', .4); slam(T.pct, 1.6); add(T.pct, 'steel', .3, 0); add(T.pct + .05, 'coin', .5); slam(T.pct + B, .8); keys(T.pct + B, 13, 110, .18); keys(T.pct + 2 * B, 54, 110, .16); }
// the page: nothing, a lock, nothing
{ const t = T.not; add(t - .02, 'slats', .65, .4); slam(t, 1); slam(t + .5 * B, .8); slam(t + B, .7); add(t + B + .17, 'steel', .5, 0); add(t + B + .19, 'switch', .8); slam(t + 1.5 * B, .8); keys(t + 2.4 * B, 46, 110, .18); }
// the folder, the stamp, her hat
{ const t = T.shut; add(t - .03, 'slide', .8, .30); stamp(t + B, 1.25); add(t + 1.0, 'glove', .5, .3); add(t + 1.25, 'silk', .5, .3); keys(t + 2 * B, 35, 110, .18); }
// the sign
{ const t = T.sign; [0, .06, .13].forEach(q => add(t + q, 'switch', .45)); for (let i = 0; i < 6; i++) add(t + i * .06, 'spark', .6 + .3 * rnd()); for (let i = 0; i < 4; i++) add(t + .5 + i * .05, 'spark', .5 + .3 * rnd()); for (let i = 0; i * .5 < LEN - t - .4; i++) add(t + .2 + i * .5, 'neon', .7); for (let i = 0; i < 6; i++) add(t + .6 + i * .45 + .2 * rnd(), 'drop', .14, i); keys(t + .86, 39, 46, .18); add(t + .55, 'swish', .34, .24); add(t + .62, 'slap', .30, 0); keys(t + 1.45, 11, 40, .16); }
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", "[['fx', out]]").replace(/\b77\b(?= \* 96000|; s0)/g, String(Math.ceil(LEN) + 1)).replace('s < 72', 's < ' + Math.ceil(LEN));
const m = require('module'), M = new m(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = m._nodeModulePaths(K); global.__E = E.sort((a, b) => a[0] - b[0]); M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
