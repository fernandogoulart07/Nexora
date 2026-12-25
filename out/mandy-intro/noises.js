// The noises of an opening: only the ones the kit and the page already have (mandy-kit/fx.js), each at its second of the film. KIT=… NXV_WORK=… node noises.js one → $NXV_WORK/one.f32 (stereo, 48 kHz)
//   … node noises.js one site → s-one.f32: only the opening, from .35 s before the first beat, for the page (there the band plays live) · go site: the site goes dark · land site: she sits down
const fs = require('fs'), K = process.env.KIT, N = process.argv[2], SITE = process.argv[3] === 'site', B = 60 / 76, S0 = SITE ? N === 'go' ? B : .35 : 2.6, E = [], m = t => t + S0, b = k => k * B + S0; let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const add = (t, n, g = 1, v) => E.push([t, n, g, v]);
// the site goes dark: the finger, then seven breakers
const site = f => { if (SITE && !f) return; add(b(-1), 'mouse', .9); add(b(-1) + .01, 'finger', .35, 1); for (let i = 0; i < 7; i++) add(b(-1) + .04 + i * .055, i === 6 ? 'switch' : 'lamp', i === 6 ? .75 : 1.0, i); add(b(-1) + .40, 'swish', .42, .5); };
const lamp = t => { add(t, 'switch', .95); [0, .06, .13, .17].forEach(q => add(t + q, 'spark', .32)); add(t + .20, 'hum', .5, 1.5); };
const END = {one: 8 * B, two: 10 * B, four: 9 * B}[N], LEN = SITE ? {go: 2, land: 3}[N] || Math.ceil(END + 2.2) : {one: 12.2, two: 13.6, three: 12.2, four: 12.2}[N], KEY = (SITE ? 's-' : '') + N;
({
  go() { site(1); },
  land() { add(m(.02), 'swish', .55, .75); add(m(.10), 'far', .25, 1); add(m(.90), 'thud', .30); add(m(1.05), 'paper', .35); },
  one() { site(); add(b(1) - .20, 'slats', 1.35, .85); add(b(1) + .5, 'stick', .2);
    for (let i = 0; i < 10; i++) { add(b(1.5 + i * .5), 'lamp', .9, i); add(b(1.5 + i * .5) + .004, 'spark', .20 + .10 * rnd()); }
    add(m(3.45), 'glove', .75, .22); add(m(3.98), 'glove', .55, .5); lamp(m(4.737)); add(m(5.12), 'glove', .4, .3); add(b(8) + .02, 'swish', .55, .75); add(b(8) + .10, 'far', .25, 1); add(b(8) + .90, 'thud', .30); add(b(8) + 1.05, 'paper', .35); },
  // the box, the head of the match, the breath that puts it out, the smoke; and then the lamp
  two() { site(); add(b(1) - .30, 'card', .5); add(b(1) - .10, 'tear', .75, .16); add(b(1), 'puff', 1.7); add(b(1) + .02, 'spark', .8); add(b(1) + .05, 'silk', 1.0, .5); for (let i = 0; i < 26; i++) add(m(1.1 + 2.0 * rnd()), 'tick', .5 + 1.1 * rnd()); add(m(2.78), 'puff', .55); add(m(2.98), 'swish', .60, .30); add(m(3.10), 'puff', 1.1); add(m(3.25), 'silk', .9, 1.3); add(m(4.5), 'silk', .7, 1.4); lamp(m(6.316)); add(b(10) + .02, 'swish', .55, .75); add(b(10) + .10, 'far', .25, 1); add(b(10) + .90, 'thud', .30); add(b(10) + 1.05, 'paper', .35); },
  // the switch in the room, four steps, the brush, the lock, the hinges
  three() { site(); add(b(1), 'switch', .95); [0, .05, .12].forEach(q => add(b(1) + q, 'spark', .3)); add(b(1) + .2, 'hum', .5, 1.2); [1.75, 2.25, 2.75, 3.25, 3.75, 4.25].forEach((q, i) => { add(b(q), 'finger', 1.1, i % 2); add(b(q) + .004, 'stick', .42); });
    for (let i = 0; i < 10; i++) add(b(1.5 + i * .5) + .01, 'silk', .55, .15); for (let i = 0; i < 11; i++) add(b(4.5) + i * .093, 'key', .16); add(m(4.0), 'glove', .5, .25); add(b(6) - .10, 'lock', .9, 0); add(b(6) + .10, 'creak', .9, .85); add(b(6) + .30, 'swish', .45, .8); lamp(b(7)); add(b(9) + .02, 'swish', .55, .75); add(b(9) + .10, 'far', .25, 1); add(b(9) + .90, 'thud', .30); add(b(9) + 1.05, 'paper', .35); },
  // paper thrown on a table, on the snaps of the band
  four() { site(); const slam = (t, g) => { add(t + .03, 'slap', .75 * g, 0); add(t + .03, 'thud', .55 * g); }; add(b(1) - .10, 'swish', .5, .2); slam(b(1), 1.2); add(b(1) + .02, 'snap', .30); add(b(1.5), 'card', .9); slam(b(2), .9); slam(b(3), 1); add(b(3), 'snap', .22); add(b(3) - .08, 'flip', .5); slam(b(4), 1.1); add(b(4) - .10, 'swish', .4, .2); slam(b(5), .8); add(b(5), 'snap', .22); add(b(6), 'swish', .45, .22); add(b(6), 'tear', .35, .2);
    for (let i = 0; i < 10; i++) { add(b(1.5 + i * .5) + .03, 'flip', .5); add(b(1.5 + i * .5) + .05, 'slap', .30, 1); } add(m(6.72 * B), 'slats', 1.2, .55); lamp(b(7)); add(b(9) + .02, 'swish', .55, .75); add(b(9) + .10, 'far', .25, 1); add(b(9) + .90, 'thud', .30); add(b(9) + 1.05, 'paper', .35); },
})[N]();
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", `[['${KEY}', out]]`).replace(/\b77\b(?= \* 96000|; s0)/g, String(Math.ceil(LEN) + 1)).replace('s < 72', 's < ' + Math.floor(LEN));
const mod = require('module'), M = new mod(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = mod._nodeModulePaths(K); global.__E = E.filter(e => e[0] >= 0 && !(SITE && END && e[0] >= END + S0)).sort((a, b) => a[0] - b[0]); M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
