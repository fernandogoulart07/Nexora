// Boca falando: abre os lábios dos loops mudos da Mandy de acordo com a voz (usa common/lips.json).
// A linha entre os lábios de cada quadro vem do lips.py. O lábio de baixo e o queixo descem, o de cima sobe um pouco,
// e o vão vira o interior da boca (escuro, com a borda dos dentes de cima quando abre mais). Só deslocamento vertical,
// com amostragem bilinear e cobertura parcial nas bordas (sem serrilhado).
'use strict';
let LIPS = null;
async function loadLips() { LIPS = await (await fetch('../common/lips.json')).json(); }
// ku = parte da abertura que vai para o lábio de cima; omax = abertura máxima (px do quadro original)
const TALK_CFG = {idle: {ku: .28, teeth: 1, omax: 7}, listening: {ku: .28, teeth: 1, omax: 7}, wave: {ku: 0, teeth: 0, omax: 6}};
const TALK_C = document.createElement('canvas'), TALK_X = TALK_C.getContext('2d', {willReadFrequently: true});
const sst = (a, b, x) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };

function talkFrame(im, pose, fi, open, narrow = 0) {
  const L = LIPS[pose][fi], cfg = TALK_CFG[pose], o = Math.max(0, Math.min(1.2, open)) * cfg.omax;
  if (TALK_C.width !== im.width || TALK_C.height !== im.height) { TALK_C.width = im.width; TALK_C.height = im.height; }
  TALK_X.clearRect(0, 0, TALK_C.width, TALK_C.height); TALK_X.drawImage(im, 0, 0);
  if (o < .05) return TALK_C;
  const xc = (L.x0 + L.x1) / 2, hw = (L.x1 - L.x0) / 2 * (1 - .14 * narrow), jw = hw * 1.6, n = L.yl.length;
  const ylAt = x => { const j = Math.max(0, Math.min(n - 1, x - L.xa)), j0 = Math.floor(j), j1 = Math.min(n - 1, j0 + 1); return L.yl[j0] + (L.yl[j1] - L.yl[j0]) * (j - j0); };
  let ymin = 1e9, ymax = -1e9; for (const v of L.yl) { ymin = Math.min(ymin, v); ymax = Math.max(ymax, v); }
  const bx0 = Math.floor(xc - jw - 2), bx1 = Math.ceil(xc + jw + 2), by0 = Math.floor(ymin - 20), by1 = Math.ceil(ymax + 50);
  const w = bx1 - bx0, h = by1 - by0, S = TALK_X.getImageData(bx0, by0, w, h).data, out = TALK_X.createImageData(w, h), Dd = out.data;
  const ku = cfg.ku;
  const samp = (xi, ys, c) => {   // amostra bilinear vertical na coluna xi (ys em coordenadas contínuas do quadro)
    const p = Math.max(0, Math.min(h - 1.001, ys - .5 - by0)), r0 = Math.floor(p), f = p - r0, i0 = (r0 * w + xi) * 4, i1 = i0 + w * 4;
    return S[i0 + c] + (S[i1 + c] - S[i0 + c]) * f;
  };
  for (let xi = 0; xi < w; xi++) {
    const x = bx0 + xi, s = (x - xc) / hw, sj = (x - xc) / jw;
    const g = Math.abs(s) < 1 ? o * Math.pow(1 - s * s, .7) : 0, u = ku * g, l = (1 - ku) * g;
    const J = Math.abs(sj) < 1 ? (1 - ku) * o * (1 - sj * sj) : 0;
    const Y = ylAt(x) + .5, top = Y - u, bot = Y + l, G = Math.max(1e-3, bot - top);
    for (let yi = 0; yi < h; yi++) {
      const r = by0 + yi, yc = r + .5, d = yc - Y, k = (yi * w + xi) * 4;
      let ys;
      if (d >= 0) ys = Math.max(yc - (l + (J - l) * sst(0, 9, d)) * (1 - sst(28, 46, d)), Y + .3);
      else ys = Math.min(yc + u * (1 - sst(3, 16, -d)), Y - .3);
      const cov = Math.max(0, Math.min(r + 1, bot) - Math.max(r, top));
      let R = samp(xi, ys, 0), Gc = samp(xi, ys, 1), B = samp(xi, ys, 2), A = samp(xi, ys, 3);
      if (cov > 0) {
        const f = Math.max(0, Math.min(1, (yc - top) / G)), edge = 1 - .32 * s * s;
        let ir = 104 + (46 - 104) * f, ig = 42 + (16 - 42) * f, ib = 46 + (20 - 46) * f;
        if (cfg.teeth && G > 1.6) {   // borda dos dentes de cima, na sombra do lábio, só no meio da boca
          const tb = Math.min(3.2, .42 * G), kt = (1 - sst(tb - .8, tb + .5, yc - top)) * (1 - sst(.45, .8, Math.abs(s))) * sst(1.6, 3, G);
          const sh = .66 + .3 * Math.min(1, (yc - top) / Math.max(.5, tb));
          ir += (228 * sh - ir) * kt; ig += (214 * sh - ig) * kt; ib += (202 * sh - ib) * kt;
        }
        R += (ir * edge - R) * cov; Gc += (ig * edge - Gc) * cov; B += (ib * edge - B) * cov; A += (255 - A) * cov;
      }
      Dd[k] = R; Dd[k + 1] = Gc; Dd[k + 2] = B; Dd[k + 3] = A;
    }
  }
  TALK_X.putImageData(out, bx0, by0);
  return TALK_C;
}
// desenha a Mandy com a boca aberta em `open` (0–1): troca o quadro do loop pelo quadro com a boca aberta só nesta chamada
function mandyTalk(pose, t, sh, o, open, narrow = 0) {
  const fi = shotFrame(sh, t), key = framePath(pose, fi), im = IMG.get(key);
  if (!im || !LIPS || !LIPS[pose] || open < .02) return mandy(pose, t, sh, o);
  const c = talkFrame(im, pose, fi, open, narrow), get = IMG.get;
  IMG.get = k => k === key ? c : get.call(IMG, k);
  try { mandy(pose, t, sh, o); } finally { delete IMG.get; }
}
