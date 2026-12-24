// The noises of the film: only the ones the kit already has (mandy-kit/fx.js; the keys and the bell are the page's own), each at the second of the picture (v.js).
//   KIT=… NXV_WORK=… node noises.js → $NXV_WORK/fx.f32 (stereo, 48 kHz)
const fs = require('fs'), path = require('path'), K = process.env.KIT || path.resolve(__dirname, '../mandy-kit'), D = require('./data.json'), LEN = 25, E = [], T = {p1: 2.5, p2: 5.5, p3: 8.5, up: 12, site: 15, open: 18.5, sign: 21};
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .24) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * rnd())); }, slam = (t, g = 1) => { add(t, 'slap', .55 * g, 0); add(t, 'thud', .65 * g); }, stamp = (t, g = 1) => { add(t, 'slap', 1.6 * g, 0); add(t, 'thud', 1.7 * g); add(t + .02, 'steel', .35 * g, 0); add(t + .10, 'settle', .6 * g, .6); };
// $PARICHKA IS A SCAM. The stamp is the first thing one hears
stamp(.004, 1.15); add(.16, 'drop', .14, 1); add(1.20, 'glove', .5, .2); keys(1.36, 22, 26, .13);
// proof 1: the page turns, the glass comes and stops on the coin
{ const t = T.p1; add(t - .02, 'slats', .65, .4); slam(t, .9); add(t + .10, 'swish', .38, .4); add(t + .40, 'silk', .42, .3); add(t + .74, 'silk', .42, .26); add(t + 1.0, 'ding', .36); add(t + 1.0, 'coin', .55); add(t + 1.01, 'glove', .4, .1); keys(t + 1.24, 30, 110, .20); }
// proof 2: a tick for every fifth of a second, a coin for every sale, and the stamp
{ const t = T.p2; add(t - .02, 'swish', .6, .36); slam(t, 1); slam(t + .5, 1); for (let i = 0; i < 8; i++) add(t + .34 + i * .145, 'stick', .34); D.sales.forEach(([s], i) => add(t + .34 + 1.16 * s / 20, 'coin', .24 + .012 * i)); stamp(t + 1.5, .9); keys(t + 1.74, 20, 110, .20); }
// proof 3: every card turns over
{ const t = T.p3; add(t - .02, 'slats', .7, .4); for (let i = 0; i < 34; i++) add(t + .10 + .62 * (i / 34) ** .8, 'flip', .22 + .26 * (i / 34)); add(t + .62, 'glove', .4, .1); add(t + 1.12, 'swish', .45, .4); slam(t + 1.5, 1.5); add(t + 1.5, 'steel', .28, 0); slam(t + 1.75, 1); slam(t + 2.0, 1); slam(t + 2.25, 1.2); add(t + 2.2, 'tear', .5, .3); }
// meanwhile: the pen on the paper, the glass
{ const t = T.up; add(t - .02, 'swish', .6, .36); slam(t, .9); add(t + .12, 'silk', .55, .8); add(t + .60, 'switch', .5); add(t + .90, 'swish', .38, .4); add(t + 1.25, 'ding', .34); add(t + 1.26, 'glove', .4, .1); keys(t + 1.46, 29, 110, .20); }
// the site: a finger, a slice
{ const t = T.site; add(t - .04, 'slide', .9, .34); slam(t + .02, .7); slam(t + .5, .7); add(t + .30, 'glove', .5, .1); add(t + .46, 'switch', .8); add(t + .47, 'slap', .45, 1); [.62, .77, .91].forEach(q => add(t + q, 'slap', .28, 1)); keys(t + .55, 15, 110, .18); keys(t + 1.46, 23, 110, .20); keys(t + 2.46, 24, 110, .20); }
// four words, and she winks
{ const t = T.open; add(t - .02, 'slats', .65, .4); slam(t + .02, 1.1); slam(t + .5, 1.1); keys(t + .8, 15, 80, .16); add(t + .94, 'tear', .4, .26); slam(t + 1.0, 1.1); slam(t + 1.12, .8); add(t + 1.2, 'bell', .24); keys(t + 1.34, 29, 110, .20); }
// the sign
{ const t = T.sign; [0, .06, .13].forEach(q => add(t + q, 'switch', .45)); for (let i = 0; i < 6; i++) add(t + i * .06, 'spark', .6 + .3 * rnd()); for (let i = 0; i < 4; i++) add(t + .5 + i * .05, 'spark', .5 + .3 * rnd()); for (let i = 0; i * .5 < LEN - t - .4; i++) add(t + .2 + i * .5, 'neon', .7); for (let i = 0; i < 6; i++) add(t + .6 + i * .45 + .2 * rnd(), 'drop', .14, i); keys(t + .86, 26, 46, .20); add(t + .55, 'swish', .34, .24); add(t + .62, 'slap', .30, 0); keys(t + 1.45, 11, 40, .16); }
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", "[['fx', out]]").replace(/\b77\b(?= \* 96000|; s0)/g, String(LEN + 1)).replace('s < 72', 's < ' + LEN);
const m = require('module'), M = new m(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = m._nodeModulePaths(K); global.__E = E.sort((a, b) => a[0] - b[0]); M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
