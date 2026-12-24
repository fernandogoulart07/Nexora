// The noises of TWENTY-FOUR DOORS, each at the second of the picture: the ones of the film (../the-naughty-list/fx.js: the keys and the bell are the page's own, the rest is made there).
//   NXV_WORK=… node noises.js → $NXV_WORK/fx.f32 (stereo, 48 kHz)
const fs = require('fs'), K = require('path').resolve(__dirname, '../the-naughty-list'), LEN = 40, Q = 1 / 3, E = [];
let seed = 24; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const add = (t, n, g = 1, v) => E.push([t, n, g, v]), keys = (a, n, cps, g = .16) => { for (let k = 0; k < n; k += 2) add(a + k / cps, 'key', g * (.8 + .4 * rnd())); }, slam = (t, g = 1) => { add(t, 'slap', .50 * g, 0); add(t, 'thud', .60 * g); }, jin = (t, g = .3, k = 0) => add(t, 'jingle', g, k);
const door = (t, k, shut) => { add(t - .02, 'creak', .42, .34); add(t + .02, 'swish', .55, .40); add(t + .30, 'spring', .35); jin(t + .34, .30, k); if (shut) { add(shut - .34, 'swish', .40, .24); add(shut - .12, 'thud', 1.1); add(shut - .12, 'slap', .6, 1); } };
// they got coal, you get updates
slam(.05, .9); add(.32, 'growl', .55, .6); [.70, .73, .76].forEach((t, i) => add(t, 'swish', .22, .22)); [.94, .97, 1.0].forEach((t, i) => add(t, 'coal', [.9, .9, 1.4][i])); slam(1.0, 1.1); add(1.16, 'growl', .30, .5);
add(1.96, 'swish', .55, .34); slam(2.02, .7); jin(2.5, .4, 1); add(2.98, 'tear', .35, .14); slam(3.02, 1.0); jin(3.5, .3, 2);
// the calendar
add(3.98, 'swish', .6, .42); add(4.42, 'thud', 1.3); add(4.42, 'slap', .9, 1); add(4.44, 'rattle', .35, .22); jin(4.45, .5, 3); keys(4.78, 12, 60, .15); add(5.20, 'swish', .55, .75);
door(6, 0, 9); [0, 1, 2, 3, 4].forEach(i => { add(6.30 + i * .11, 'switch', .55); add(6.32 + i * .11, 'tube', .30); }); slam(6.45, .55); slam(7.0, .6); slam(7.33, .6); keys(7.7, 30, 74, .13);
door(9, 1, 12); slam(9.45, .6); add(10.0, 'ding', .55); jin(10.02, .5, 4); slam(10.0, .6); slam(10.33, .6); add(10.1, 'swish', .35, .6); keys(10.7, 30, 74, .13); keys(11.05, 16, 74, .10);
door(12, 2, 15); for (let i = 0; i < 5; i++) add(12.24 + i * .09, 'rattle', .16, .07); slam(12.45, .5); slam(12.72, .5); slam(13.0, .6); slam(13.33, .6); keys(13.7, 29, 74, .13);
door(15, 3, 0); slam(15.45, .5); slam(15.72, .5); slam(16.0, .6); slam(16.33, .6); [0, 1, 2].forEach(i => { add(16.33 + i * .22, 'cup', .35, i); add(16.33 + i * .22 + .70, 'fall', .16, i); add(15.45 + i * .16 + 1.42 + .16 * i, 'ding', .30); }); keys(16.7, 20, 74, .12); add(17.72, 'switch', .5);
// one is left
[18, 18 + Q, 18 + 2 * Q].forEach((t, i) => { add(t, 'thud', 1.2 + .3 * i); add(t, 'stick', 1.4 + .3 * i); add(t + .02, 'rattle', .20 + .08 * i, .09); jin(t + .04, .12 + .08 * i, i); });
add(18.98, 'spring', .9); add(19.0, 'creak', .5, .40); add(19.0, 'swish', .8, .5); slam(19.02, 1.2); slam(19.33, 1.1); jin(19.1, .8, 1); jin(19.36, .5, 5); keys(20.03, 31, 74, .13); add(20.08, 'bell', .30);
add(20.98, 'slats', .5, .28); slam(21.04, .7); keys(21.22, 11, 17.7, .34); slam(22.0, .7); [22, 22 + Q, 22 + 2 * Q].forEach((t, i) => { add(t, 'print', .5, i); add(t, 'chip', .4, i); });
add(22.98, 'swish', .55, .34); add(23.0, 'silk', .4, .4); jin(23.2, .3, 2); keys(23.38, 22, 60, .15); add(23.5, 'paper', .25);
// something to play
[25, 27, 29].forEach((t, i) => { add(t - .02, 'swish', .55, .30); keys(t + .13, 24, 80, .10); slam(t + .30, .9); add(t + .62, 'spring', .25); add(t + .64, 'slap', .5, 0); });
[25.4, 25.95, 26.35].forEach(t => add(t, 'slide', .45, .22)); add(27.55, 'bell', .22); [27.5, 27.9, 28.3].forEach(t => add(t, 'mouse', .8)); add(28.55, 'stop', .5); [29.45, 29.85, 30.2].forEach((t, i) => add(t, 'flip', .8)); add(30.55, 'ding', .35);
add(30.98, 'tear', .5, .32); slam(31.1, .5); slam(31.43, .5); slam(31.76, .8); add(31.3, 'paper', .4); add(31.9, 'paper', .3); keys(32.03, 24, 74, .12);
add(32.98, 'slats', .5, .26); slam(33.02, .6); slam(33.33, .7); jin(33.35, .45, 0); add(33.84, 'swish', .4, .18); add(34.0, 'thud', 1.4); add(34.0, 'lock', 1.0, 0); slam(34.04, .7); keys(34.2, 14, 90, .12);
// the sign
[0, .06, .13].forEach(q => add(35 + q, 'switch', .45)); for (let i = 0; i < 6; i++) add(35 + i * .06, 'spark', .6 + .3 * rnd()); for (let i = 0; i < 4; i++) add(35.5 + i * .05, 'spark', .5 + .3 * rnd()); for (let i = 0; i * .5 < 4.3; i++) add(35.2 + i * .5, 'neon', .6); add(35.60, 'swish', .30, .3); add(35.9, 'cloth', .7); add(35.9, 'thud', .6); jin(35.92, .5, 3); slam(35.7, .8); add(36.02, 'tear', .3, .18); keys(36.8, 47, 60, .10); keys(37.6, 12, 40, .12); [36.7, 38.0, 38.67].forEach((t, i) => jin(t, .30, i));
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", "[['fx', out]]").replace(/\b77\b(?= \* 96000|; s0)/g, String(LEN + 1)).replace('s < 54', 's < ' + LEN).replace('let seed=18', 'let seed=24');
const m = require('module'), M = new m(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = m._nodeModulePaths(K); global.__E = E; M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
