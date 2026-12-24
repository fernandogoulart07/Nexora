// The noises of the film: only the ones the kit already has (mandy-kit/fx.js; the keys and the bell are the page's own), each at the second of the picture (v.js).
//   KIT=… NXV_WORK=… node noises.js → $NXV_WORK/fx.f32 (stereo, 48 kHz)
const fs = require('fs'), path = require('path'), K = process.env.KIT || path.resolve(__dirname, '../mandy-kit'), D = require('./data.json'), LEN = 39, E = [], T = {team: 3, out: 6.5, good: 9, eyes: 12.5, a1: 14, a2: 17.5, a3: 20, sum: 22.5, plus: 26, verdict: 29.5, site: 33, sign: 35};
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .24) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * rnd())); }, slam = (t, g = 1) => { add(t, 'slap', .55 * g, 0); add(t, 'thud', .65 * g); }, stamp = (t, g = 1) => { add(t, 'slap', 1.6 * g, 0); add(t, 'thud', 1.7 * g); add(t + .02, 'steel', .35 * g, 0); add(t + .10, 'settle', .6 * g, .6); };
// the first look, and the strip that says the case is open
stamp(.004, 1.1); add(.16, 'drop', .14, 1); add(1.20, 'glove', .5, .2); add(1.38, 'tear', .45, .26); slam(1.5, 1.2); keys(1.42, 22, 26, .11);
// thirty wallets, one after the other
{ const t = T.team; add(t - .02, 'slats', .65, .4); slam(t + .02, 1); slam(t + .5, 1); for (let i = 0; i < 24; i++) add(t + (.34 + .046 * i) * .8 + .1, 'flip', .20 + .008 * i); stamp(t + 1.5, .8); add(t + 1.5, 'coin', .5); keys(t + 2.0, 33, 110, .20); }
// the coins go
{ const t = T.out; add(t - .02, 'swish', .6, .36); slam(t + .02, 1); slam(t + .5, 1.2); for (let i = 0; i < 20; i++) add(t + .55 + i * .04, 'coin', .20 + .01 * i); add(t + 1.35, 'steel', .25, 0); slam(t + 1.4, .9); keys(t + 1.3, 22, 110, .16); }
// good news: a page turns, the lock shuts
{ const t = T.good; add(t - .02, 'slats', .65, .4); slam(t, 1); add(t + .10, 'swish', .38, .4); slam(t + .5, .8); slam(t + 1.25, .7); add(t + 1.42, 'steel', .5, 0); add(t + 1.44, 'switch', .8); slam(t + 2, .8); keys(t + 2.4, 46, 110, .20); }
// the eye
{ const t = T.eyes; add(t - .04, 'swish', .6, .4); slam(t + .02, 1); add(t + .1, 'glove', .4, .2); slam(t + .5, 1); add(t + .5, 'ding', .28); slam(t + 1, 1.1); }
// a thousand cards, the glass, the number
{ const t = T.a1; add(t - .02, 'slats', .7, .4); for (let i = 0; i < 30; i++) add(t + .04 + .55 * (i / 30) ** .8, 'flip', .18 + .22 * (i / 30)); add(t + .5, 'glove', .4, .1); add(t + .78, 'swish', .45, .4); slam(t + 1, 1.5); add(t + 1, 'steel', .25, 0); slam(t + 1.25, .9); slam(t + 1.5, .9); keys(t + 1.6, 37, 110, .18); slam(t + 2, 1.2); keys(t + 2.4, 28, 110, .18); }
// the watch: a tick for every five seconds, a coin for every buyer
{ const t = T.a2; add(t - .02, 'swish', .6, .36); slam(t + .02, 1); slam(t + .5, 1); for (let i = 0; i < 12; i++) add(t + .20 + 1.05 * i / 12, 'stick', .30); D.first.forEach(s => add(t + .20 + 1.05 * s / 60, 'coin', .34)); slam(t + 1.25, 1.2); keys(t + 1.5, 21, 110, .20); }
// the big one gives to the small one
{ const t = T.a3; add(t - .02, 'swish', .6, .36); slam(t + .02, 1); add(t + .02, 'coin', .7); slam(t + .5, 1); add(t + .55, 'silk', .5, .3); add(t + .82, 'coin', .55); slam(t + 1.25, 1.2); keys(t + 1.5, 34, 110, .20); }
// all of it: a slice comes out
{ const t = T.sum; add(t - .02, 'slats', .65, .4); slam(t + .02, .9); for (let i = 0; i < 16; i++) add(t + .3 + i * .072, 'stick', .16 + .01 * i); add(t + 1.42, 'tear', .6, .3); stamp(t + 1.5, .9); add(t + 1.55, 'coin', .5); keys(t + 2, 50, 110, .20); }
// four checks
{ const t = T.plus; add(t - .04, 'slide', .8, .34); [.25, .75, 1.25, 1.75].forEach(q => { add(t + q - .02, 'swish', .3, .2); slam(t + q, .8); add(t + q + .12, 'silk', .5, .2); }); keys(t + 2.3, 36, 110, .16); }
// the verdict, and she winks
{ const t = T.verdict; add(t - .02, 'slats', .65, .4); slam(t + .02, 1.2); slam(t + .5, 1.2); keys(t + 1, 23, 110, .20); keys(t + 1.5, 41, 110, .20); add(t + 1.68, 'bell', .24); keys(t + 2.25, 21, 110, .20); }
// the site
{ const t = T.site; add(t - .04, 'slide', .9, .34); slam(t + .02, .7); slam(t + .5, .7); keys(t + .6, 45, 110, .18); }
// the sign
{ const t = T.sign; [0, .06, .13].forEach(q => add(t + q, 'switch', .45)); for (let i = 0; i < 6; i++) add(t + i * .06, 'spark', .6 + .3 * rnd()); for (let i = 0; i < 4; i++) add(t + .5 + i * .05, 'spark', .5 + .3 * rnd()); for (let i = 0; i * .5 < LEN - t - .4; i++) add(t + .2 + i * .5, 'neon', .7); for (let i = 0; i < 6; i++) add(t + .6 + i * .45 + .2 * rnd(), 'drop', .14, i); keys(t + .86, 26, 46, .20); add(t + .55, 'swish', .34, .24); add(t + .62, 'slap', .30, 0); keys(t + 1.45, 11, 40, .16); }
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", "[['fx', out]]").replace(/\b77\b(?= \* 96000|; s0)/g, String(LEN + 1)).replace('s < 72', 's < ' + LEN);
const m = require('module'), M = new m(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = m._nodeModulePaths(K); global.__E = E.sort((a, b) => a[0] - b[0]); M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
