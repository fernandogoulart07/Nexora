// NEXORA · "o site não para": vídeo curto da atualização (cenas; o motor está no engine_head.js).
const BLUE = '#5b8cff';
function phone(name, cx, cy, h, crop, o = {}) {        // celular com o print real do site
  const s = PL.shots[name]; const [sx, sy, sw, sh] = crop || [0, 0, s.w, s.h];
  const w = h * sw / sh, x = cx - w / 2, y = cy - h / 2, i = img('shots/' + s.src);
  X.save(); X.globalAlpha = o.a ?? 1;
  X.shadowColor = 'rgba(0,0,0,.75)'; X.shadowBlur = 60; X.shadowOffsetY = 30;
  rrect(x - 18, y - 18, w + 36, h + 36, 54); X.fillStyle = '#0b0a14'; X.fill(); X.shadowColor = 'transparent';
  X.lineWidth = 3; X.strokeStyle = 'rgba(200,190,255,.35)'; X.stroke();
  if (i) { X.save(); rrect(x, y, w, h, 40); X.clip(); X.drawImage(i, sx, sy, sw, sh, x, y, w, h); X.restore(); }
  X.restore();
  return (bx, by) => [x + (bx - sx) * w / sw, y + (by - sy) * h / sh];
}
function counter(n, label, cx, cy, k, o = {}) {
  if (k <= 0) return;
  const z = back(clamp(k / .5));
  X.save(); X.translate(cx, cy); X.scale(z, z); X.globalAlpha = clamp(k * 3);
  panel(-300, -120, 600, 240, { fill: 'rgba(10,8,30,.92)', stroke: o.c || 'rgba(240,200,112,.6)' });
  T((o.plus ? '+' : '') + fmt(n * eOut(clamp(k / .8))), 0, 30, { s: 130, c: o.c || GOLD, glow: o.c || GOLD, gb: 26 });
  T(label, 0, 90, { s: 26, f: 'PM', ls: 6, c: LAV });
  X.restore();
}
const S = {};
S.up = (t, sc) => {
  bg(t, { gy: 600 }); dust(t, 1); const k = t - sc.a;
  mandy('wave', t, sc.a, 540, H + lerp(420, 0, eOut(ramp(k, 0, .6))), 1.85);
  const g = ramp(k, 0, .5), j = (1 - g) * 18;
  ['rgba(255,80,120,.6)', 'rgba(80,200,255,.6)'].forEach((c, n) => T('ATUALIZAÇÃO', 540 + (n ? j : -j), 470, { s: 150, ls: 8, c, a: g }));
  T('ATUALIZAÇÃO', 540, 470, { s: 150, ls: 8, c: LAV, a: g, glow: 'rgba(143,107,255,.8)', gb: 30 });
  T('NEXORA · ' + D.date, 540, 330, { s: 34, f: 'PM', ls: 12, c: GOLD, a: ease(ramp(k, .2, .4)) });
};
S.scan = (t, sc) => {
  bg(t, { gy: 700 }); const k = t - sc.a, tw = T1('scan');
  const sweep = clamp(k / (tw - sc.a));
  for (let n = 0; n < 1300; n++) {
    const cx = 50 + (n % 31) * 32 + (Math.floor(n / 31) % 2) * 16, cy = 200 + Math.floor(n / 31) * 32;
    if (cy > 1560) break;
    const lit = cy < 200 + sweep * 1360;
    X.globalAlpha = (lit ? .3 + .5 * hsh(n) : .08) * ease(ramp(k, 0, .4)); X.fillStyle = lit && hsh(n * 3) > .97 ? GOLD : VIOLET; X.fillRect(cx, cy, 4, 4);
  }
  X.globalAlpha = 1; dust(t, .6);
  counter(D.scanned, 'CARTEIRAS ESCANEADAS', 540, 880, ramp(t, wt('scan', /escaneei/) - .1, 1.6));
  T('ROBINHOOD CHAIN · 30 DIAS', 540, 1080, { s: 28, f: 'PM', ls: 6, c: 'rgba(230,222,252,.8)', a: ease(ramp(k, .4, .4)) });
  portrait('listening', t, sc.a, 540, 1500, 120);
};
S.map = (t, sc) => {
  bg(t, { gy: 800 }); dust(t, .5); const k = t - sc.a;
  const z = lerp(1.04, 1, eOut(k / 1.5));
  phone('map', 540, 1090, 1280 * z, PL.shots.map.crop, { a: ease(ramp(k, 0, .25)) });
  counter(D.newWallets, 'CARTEIRAS NOVAS NO MAPA', 540, 285, ramp(t, wt('map', /carteiras/) - .1, 1.2), { plus: true, c: MINT });
};
S.tok = (t, sc) => {
  bg(t, { gy: 800 }); dust(t, .5); const k = t - sc.a, s = PL.shots.radar;
  const dw = 980, dh = 1300, ch = s.w * dh / dw, sy = lerp(0, Math.max(0, s.h - ch) * .45, ease(k / (sc.b - sc.a)));
  shot('radar', 540 - dw / 2, 470, dw, dh, [0, sy, s.w, ch], { a: ease(ramp(k, 0, .25)) });
  goldCorners(540 - dw / 2 - 14, 456, dw + 28, dh + 28, ease(ramp(k, .1, .3)));
  counter(D.tokens, 'TOKENS PASSARAM NO FILTRO', 540, 285, ramp(t, wt('tok', /tokens/) - .1, 1.2));
};
S.cab = (t, sc) => {
  bg(t, { gy: 800 }); dust(t, .5); const k = t - sc.a;
  phone('cabals', 540, 1090, 1280, PL.shots.cabals.crop, { a: ease(ramp(k, 0, .25)) });
  counter(D.newCases, 'CASOS NOVOS NA CABALS', 540, 285, ramp(t, wt('cab', /casos/) - .1, 1.2), { plus: true, c: '#b9a6ff' });
};
S.end = (t, sc) => {
  bg(t, { gy: 520 }); dust(t, 1); const k = t - sc.a;
  mandy('invite', t, sc.a, 560, H + 10, 1.75);
  const a = ease(ramp(k, 0, .4));
  T('NEXORA', 540, 380, { s: 180, ls: 26, c: LAV, a, glow: 'rgba(143,107,255,.6)', gb: 40 });
  T('SEMPRE ATUALIZANDO', 540, 470, { s: 40, f: 'PM', ls: 10, c: GOLD, a: ease(ramp(t, wt('end', /para/), .4)) });
};
function draw(t) {
  const s = scene(t), into = t - s.a, idx = SC.indexOf(s);
  const punch = idx > 0 ? 1 + .06 * Math.exp(-into * 9) : 1;
  X.save(); X.translate(540, 960); X.scale(punch, punch); X.translate(-540, -960); S[s.id](t, s); X.restore();
  if (!['up', 'end'].includes(s.id)) { T('NEXORA', 60, 96, { s: 26, f: 'PM', ls: 8, al: 'left', c: GOLD }); T('ATUALIZAÇÃO · ' + D.date, W - 60, 96, { s: 22, f: 'PM', ls: 4, al: 'right', c: 'rgba(230,222,252,.75)' }); X.fillStyle = 'rgba(240,200,112,.35)'; X.fillRect(60, 116, W - 120, 1.5); }
  const flash = idx > 0 ? .2 * Math.exp(-into * 14) : 0;
  post(t, { flash, fade: clamp((t - (PL.dur - .45)) / .45), vig: .58 });
}
window.renderFrame = async f => { const t = f / FPS; for (let k = 0; k < 6; k++) { pending = []; draw(t); if (!pending.length) break; await Promise.all(pending); } evict(); return true; };
window.EVENTS = () => {
  const E = [], e = (n, t, g = 1) => E.push({ n, t: Math.max(0, t), g });
  e('swell', 0, .8); e('blip', .25, 1);
  e('rise', T0('scan') - .2, .3);
  e('swoosh', T0('map') - .12, .6); e('wallet', wt('map', /carteiras/) - .05, .45);
  e('swoosh', T0('tok') - .12, .6); e('token', wt('tok', /tokens/) - .05, .45);
  e('swoosh', T0('cab') - .12, .6); e('chime', wt('cab', /casos/) - .05, .35);
  e('rev', PL.dur - .9, .5);
  return E;
};
window.ready = document.fonts.ready.then(() => Promise.all(['BC', 'PM'].map(f => document.fonts.load(`400 40px ${f}`)))).then(() => true);
