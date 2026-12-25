// The noises of the film: only the ones the kit already has (mandy-kit/fx.js; the keys and the bell are the page's own), each at the second of the picture (v.js).
//   KIT=… NXV_WORK=… node noises.js → $NXV_WORK/fx.f32 (stereo, 48 kHz)
const fs = require('fs'), path = require('path'), K = process.env.KIT || path.resolve(__dirname, '../mandy-kit'), LEN = 40.4, E = [], T = {fall: 3.2, warn: 8.0, a1: 12.0, a2: 14.8, a3: 18.0, hit: 21.2, fud: 23.6, pulse: 27.2, alive: 28.8, close: 32.4, sign: 36.0};
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .2) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * rnd())); }, slam = (t, g = 1) => { add(t, 'slap', .55 * g, 0); add(t, 'thud', .65 * g); }, stamp = (t, g = 1) => { add(t, 'slap', 1.6 * g, 0); add(t, 'thud', 1.7 * g); add(t + .02, 'steel', .35 * g, 0); add(t + .10, 'settle', .6 * g, .6); }, fly = (t, g = 1) => { add(t - .17, 'swish', .75 * g, .32); add(t + .06, 'thud', .5 * g); };
// the hook
stamp(.004, 1); slam(.4, .9); stamp(.8, 1); add(1.52, 'tear', .45, .2); stamp(1.6, .8); add(1.56, 'glove', .5, .2); add(1.9, 'silk', .4, .3); keys(.30, 34, 30, .10);
// the camera falls
{ const t = T.fall; add(t - .17, 'swish', .8, .34); slam(t, .8); add(t + .45, 'slide', 1.2, 1.2); add(t + 1.5, 'slide', .9, 1.4); for (let i = 0; i < 24; i++) add(t + .5 + i * .105, 'stick', .16 + .006 * i); [1.0, 1.35, 2.3].forEach(q => slam(t + q, .4)); add(t + 2.95, 'swish', .6, .3); stamp(t + 3.2, 1.3); slam(t + 3.6, .9); }
// paper torn, four photographs, three words
{ const t = T.warn; add(t - .16, 'tear', 1.0, .34); [0, .4, .8, 1.2].forEach(q => { add(t + q, 'slap', 1.0, 0); add(t + q, 'thud', .8); add(t + q + .10, 'paper', .5); }); stamp(t + 1.6, 1.2); keys(t + 2.0, 50, 110, .18); keys(t + 2.3, 30, 110, .16); }
// thirty cards
{ const t = T.a1; fly(t); slam(t + .4, .9); for (let i = 0; i < 30; i++) { add(t + .42 + .04 * i, 'flip', .26 + .008 * i); i % 2 === 0 && add(t + .46 + .04 * i, 'coin', .16 + .006 * i); } stamp(t + 1.6, 1.1); keys(t + 1.9, 30, 110, .16); }
// the coin breaks
{ const t = T.a2; fly(t); add(t + .02, 'coin', .8); slam(t + .4, .9); keys(t + .7, 11, 90, .16); for (let i = 0; i < 7; i++) add(t + .8 + i * .107, 'snap', .22 + .03 * i); stamp(t + 1.6, 1.5); for (let i = 0; i < 16; i++) add(t + 1.62 + i * .035, 'coin', .34 - .012 * i); add(t + 1.62, 'steel', .5, 0); slam(t + 2.0, 1.1); keys(t + 2.1, 27, 110, .18); }
// two hundred cards; four shots
{ const t = T.a3; add(t - .17, 'swish', .9, .4); slam(t, .8); for (let i = 0; i < 22; i++) add(t + .40 + i * .034, 'flip', .20 + .006 * i); add(t + 1.06, 'slide', .9, .28); slam(t + 1.2, 1); keys(t + 1.3, 17, 90, .14); [0, 1, 2, 3].forEach(i => { add(t + 1.6 + i * .2, 'snap', 1.0); add(t + 1.6 + i * .2, 'thud', 1.2); add(t + 1.63 + i * .2, 'coin', .35); }); slam(t + 2.4, 1); slam(t + 2.6, 1); keys(t + 1.45, 32, 110, .12); }
// the front page
{ const t = T.hit; fly(t); add(t + .02, 'paper', .7); [.4, .8, 1.2].forEach(q => { add(t + q, 'snap', .35); slam(t + q, .7); }); stamp(t + .8, .9); add(t + .05, 'pencil', .5, 1); add(t + .45, 'pencil', .5, 2); add(t + .9, 'pencil', .4, 0); }
// she speaks: little else
{ const t = T.fud; add(t - .17, 'swish', .8, .34); slam(t, 1); stamp(t + .4, .8); add(t + .16, 'glove', .35, .2); add(t + 1.54, 'tear', .4, .2); slam(t + 1.6, .9); stamp(t + 2.0, .9); keys(t + 2.4, 28, 110, .18); }
// flat, and then the heart
{ const t = T.pulse; add(t, 'switch', 1.0); [.44, .62].forEach((q, i) => add(t + q, 'thud', 1.5 - .4 * i)); stamp(t + .8, 1.4); [1.24, 1.42].forEach((q, i) => add(t + q, 'thud', 1.0 - .3 * i)); }
// four strips of paper, and the heart goes on
{ const t = T.alive; add(t - .16, 'tear', 1.0, .34); [.4, .8, 1.2, 1.6].forEach((q, i) => { add(t + q - .06, 'swish', .4, .2); slam(t + q, .9); add(t + q + .12, 'pencil', .6, i); }); for (let i = 0; i < 4; i++) { add(t + .1 + i * .8, 'thud', .5); add(t + .28 + i * .8, 'thud', .3); } keys(t + 2.1, 48, 110, .16); }
// tiles; the wink
{ const t = T.close; for (let i = 0; i < 14; i++) add(t - .16 + i * .024, 'flip', .36); slam(t + .05, 1); stamp(t + .4, .8); add(t + .86, 'bell', .30); keys(t + .9, 23, 110, .2); keys(t + 1.4, 26, 110, .2); keys(t + 2.0, 17, 110, .2); }
// the sign
{ const t = T.sign; [0, .06, .13].forEach(q => add(t + q, 'switch', .45)); for (let i = 0; i < 6; i++) add(t + i * .06, 'spark', .6 + .3 * rnd()); for (let i = 0; i < 4; i++) add(t + .5 + i * .05, 'spark', .5 + .3 * rnd()); for (let i = 0; i * .5 < LEN - t - .4; i++) add(t + .2 + i * .5, 'neon', .7); for (let i = 0; i < 6; i++) add(t + .6 + i * .45 + .2 * rnd(), 'drop', .14, i); keys(t + .86, 26, 46, .20); add(t + .55, 'swish', .34, .24); add(t + .62, 'slap', .30, 0); keys(t + 1.45, 11, 40, .16); }
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", "[['fx', out]]").replace(/\b77\b(?= \* 96000|; s0)/g, String(LEN + 1)).replace('s < 72', 's < ' + LEN);
const m = require('module'), M = new m(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = m._nodeModulePaths(K); global.__E = E.sort((a, b) => a[0] - b[0]); M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
