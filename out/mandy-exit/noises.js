// The noises of the three exits: only the ones the kit already has (mandy-kit/fx.js). KIT=… NXV_WORK=… node noises.js hat → $NXV_WORK/x-hat.f32 (stereo, 48 kHz, 2 s; the click at 0, the exit from .10 s)
const fs = require('fs'), K = process.env.KIT, N = process.argv[2], SITE = process.argv[3] === 'site', E = [], X = SITE ? 0 : .10, LEN = SITE ? 3 : 2, KEY = (SITE ? 's-' : 'x-') + N, add = (t, n, g = 1, v) => E.push([t + X, n, g, v]);
SITE || add(-X, 'mouse', .9);
// for the page the folder is two noises in one file: it shuts (0 s), it falls (1.2 s), because the site is made ready between them
({
  hat() { add(-.02, 'cloth', .6); add(0, 'swish', 1.9, .30); add(.13, 'swish', 2.4, .34); add(.16, 'silk', .9, .35); },
  photo() { add(.01, 'flash', 1.0); add(.20, 'flip', .9); add(.27, 'swish', 1.7, .32); },
  folder() { const d = SITE ? 1.2 - .20 : 0; add(0, 'swish', 1.5, .20); add(.195, 'slap', 1.25, 0); add(.195, 'thud', 1.2); add(.31 + d - (SITE ? .03 : 0), 'swish', 1.6, .30); add(.30 + d - (SITE ? .03 : 0), 'paper', .5); },
})[N]();
const src = fs.readFileSync(K + '/fx.js', 'utf8'), head = src.slice(0, src.indexOf('const E = []')), tail = src.slice(src.indexOf('(async () => {')).replace("[['fx', out], ['air', await get([], 1)]]", `[['${KEY}', out]]`).replace(/\b77\b(?= \* 96000|; s0)/g, String(LEN + 1)).replace('s < 72', 's < ' + LEN);
const mod = require('module'), M = new mod(K + '/fx.js', module); M.filename = K + '/fx.js'; M.paths = mod._nodeModulePaths(K); global.__E = E.sort((a, b) => a[0] - b[0]); M._compile(head + 'const E = global.__E;' + tail, K + '/fx.js');
