// Busto da Mandy em vídeo dentro do terminal do site real (gravação): quadros dos loops (out/nexora-cinco/mandy),
// boca falando (common/talk.js + lips.json) e a mesma luz do scripts/mandy_video.py ("bust": brilho .97, contraste 1.08,
// recorte frio à esquerda e quente à direita). O canvas fica dentro do bloco que "respira" do busto, por cima das imagens.
(() => {
let LIPS = null, MM = null;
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

const IMG = new Map();
const path = (p, i) => `/out/nexora-cinco/mandy/${p}/${String(i).padStart(3, '0')}.png`;
async function load(p, i) {
  const k = p + i; if (IMG.has(k)) return IMG.get(k);
  const im = await createImageBitmap(await (await fetch(path(p, i))).blob()); IMG.set(k, im);
  if (IMG.size > 120) { const f = IMG.keys().next().value; IMG.get(f).close && IMG.get(f).close(); IMG.delete(f); }
  return im;
}
let CV = null, CX = null; const BODY = document.createElement('canvas'), BX = BODY.getContext('2d'), RIM = document.createElement('canvas'), RX = RIM.getContext('2d');
function setup() {
  if (CV && CV.isConnected) return true;
  const host = document.querySelector('#mtb .mt-bin > div'); if (!host) return false;
  CV = document.createElement('canvas'); CV.width = 1152; CV.height = 804; CV.className = 'vbc';
  Object.assign(CV.style, {position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', zIndex: 5, pointerEvents: 'none'});
  host.appendChild(CV); CX = CV.getContext('2d');
  const st = document.createElement('style'); st.textContent = '#mtb .mt-bin img{opacity:0!important}'; document.head.appendChild(st);
  for (const c of [BODY, RIM]) { c.width = 1152; c.height = 804; }
  return true;
}
// uma pose com a boca: corpo no tamanho do quadro do vídeo (1152×804), com a luz do mandy_video
function body(pose, fi, open, narrow) {
  const im = IMG.get(pose + fi); if (!im) return null;
  const src = LIPS[pose] && open > .02 ? talkFrame(im, pose, fi, open, narrow) : im, c = MM[pose].crop;
  BX.setTransform(1, 0, 0, 1, 0, 0); BX.clearRect(0, 0, 1152, 804); BX.globalCompositeOperation = 'source-over';
  BX.filter = 'brightness(0.97) contrast(1.08)'; BX.drawImage(src, c[0], c[1]); BX.filter = 'none';
  const rim = (dx, dy, col, a) => {
    RX.setTransform(1, 0, 0, 1, 0, 0); RX.globalCompositeOperation = 'source-over'; RX.clearRect(0, 0, 1152, 804);
    RX.drawImage(src, c[0], c[1]); RX.globalCompositeOperation = 'source-in'; RX.fillStyle = col; RX.fillRect(0, 0, 1152, 804);
    RX.globalCompositeOperation = 'destination-out'; RX.drawImage(src, c[0] + dx, c[1] + dy);
    BX.save(); BX.globalCompositeOperation = 'lighter'; BX.globalAlpha = a; BX.filter = 'blur(0.8px)'; BX.drawImage(RIM, 0, 0); BX.restore();
  };
  rim(2.5, 0, 'rgb(200,220,255)', .2);       // frio na borda esquerda
  rim(-2.5, 1.5, 'rgb(255,214,170)', .12);  // quente na borda direita/de cima
  return BODY;
}
window.__vb = {
  async init() { LIPS = await (await fetch('/out/nexora-cinco/common/lips.json')).json(); MM = await (await fetch('/out/nexora-cinco/mandy/meta.json')).json(); return Object.keys(MM); },
  async need(list) { await Promise.all(list.map(([p, i]) => load(p, i))); },
  // s = {A:[pose, fi], B:[pose, fi] | null, m (0..1 de A para B), open, narrow}
  draw(s) {
    if (!setup()) return false;
    CX.clearRect(0, 0, 1152, 804);
    const a = body(s.A[0], s.A[1], s.open, s.narrow); if (a) { CX.globalAlpha = s.B ? 1 - s.m : 1; CX.drawImage(a, 0, 0); }
    if (s.B && s.m > 0) { const b = body(s.B[0], s.B[1], s.open, s.narrow); if (b) { CX.globalAlpha = s.m; CX.drawImage(b, 0, 0); } }
    CX.globalAlpha = 1; return true;
  }
};
})();
