// 1 · THE LAMP. The blinds open behind her, the title lights up letter by letter, she lifts the brim, the lamp finds her.
DEMO.one = {a: SITE0, b: 9.6, on: 6 * B, draw(g, t) {
  if (t < .16 && !CUT) return site(g, t); const on = this.on, k = t < on ? 0 : t < on + .055 ? .85 : t < on + .13 ? .10 : t < on + .17 ? .75 : t < on + .22 ? .35 : 1, A = 8 * B, Z = A + .92, op = out(sg(t, .55, 1.55)), z = 1 + .035 * sg(t, .5, 8 * B), i = her('open', t, 222), S = {her: i, size: SIZE, cx: 960, y: BASE};
  if (t < Z + .2) { g.globalAlpha = 1 - sm(t, A + .1, Z); const r = room(t, {open: op, win: op * mix(1, .42, k), lamp: k * 1.1, fog: 1}); g.drawImage(r, 0, 0, W, H); g.globalAlpha = 1; }
  if (LAYER === 'room') return;
  if (t < A) { g.save(); g.translate(MX, MY); g.scale(z, z); g.translate(-MX, -MY); put(g, i, BIG); nose(g, .9 * sm(t, 3.9, 4.05) * (1 - sm(t, on, on + .06))); g.restore(); shade(g, .80);
    for (let n = 0; n < 10; n++) lit(g, n, big(n), t - (1.5 + n * .5) * B); }
  else { const q = box(BIG, DESK, 0), w = BIG.w * z, h = BIG.h * z, sv = {...BIG}; BIG.x = 960 + (sv.x - 960) * z; BIG.y = 560 + (sv.y - 560) * z; BIG.w = w; BIG.h = h; office(g, t, A, Z, S); Object.assign(BIG, sv); }
}};
