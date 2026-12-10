// Mandy de corpo inteiro em vídeo na página principal (gravação): quadros dos loops `*-full` do site (prep_full.py → full/),
// desenhados num canvas `.mvc` dentro de `#mandy .m-in`, no lugar onde o scripts/mandy_video.py desenha com WebGL quando há GPU.
// Mesma luz do shader do site: brilho, contraste e saturação do "look" (base / lit / tok / hov, com transição de 250 ms),
// recorte frio na borda esquerda e quente na direita/de cima. O CSS do site (.mvc, #mandy.mv-on) cuida do brilho azul atrás.
(() => {
let MF = null;
const IMG = new Map();
const path = (p, i) => `/out/nexora-cinco/w80-radio/full/${p}/${String(i).padStart(3, '0')}.webp`;
async function load(p, i) {
  const k = p + i; if (IMG.has(k)) return IMG.get(k);
  const im = await createImageBitmap(await (await fetch(path(p, i))).blob()); IMG.set(k, im);
  if (IMG.size > 160) { const f = IMG.keys().next().value; IMG.get(f).close && IMG.get(f).close(); IMG.delete(f); }
  return im;
}
// [brilho, contraste, saturação, frio r,g,b,a, quente r,g,b,a] (LOOK do scripts/mandy_video.py)
const LOOK = {base: [.86, 1.1, .9, 190, 210, 255, .35, 255, 214, 170, .25], lit: [.98, 1.1, .95, 200, 220, 255, .55, 255, 214, 170, .35],
  tok: [.95, 1.1, 1, 200, 220, 255, .55, 255, 214, 170, .3], hov: [1.04, 1.1, 1, 210, 225, 255, .6, 255, 214, 170, .4]};
const now = LOOK.base.slice();
let CV = null, CX = null, W = 407, H = 612;
const BODY = document.createElement('canvas'), BX = BODY.getContext('2d'), RIM = document.createElement('canvas'), RX = RIM.getContext('2d');
function setup() {
  if (CV && CV.isConnected) return true;
  const host = document.querySelector('#mandy .m-in'); if (!host) return false;
  CV = document.createElement('canvas'); CV.className = 'mvc on vfc'; CV.width = W; CV.height = H;
  host.appendChild(CV); CX = CV.getContext('2d');
  for (const c of [BODY, RIM]) { c.width = W; c.height = H; }
  return true;
}
function body(pose, fi, L) {
  const im = IMG.get(pose + fi); if (!im) return null;
  BX.setTransform(1, 0, 0, 1, 0, 0); BX.globalCompositeOperation = 'source-over'; BX.globalAlpha = 1; BX.clearRect(0, 0, W, H);
  BX.filter = `brightness(${L[0]}) contrast(${L[1]}) saturate(${L[2]})`; BX.drawImage(im, 0, 0, W, H); BX.filter = 'none';
  const k = W / 732;   // 2,5 px da textura no tamanho da tela
  const rim = (dx, dy, r, g, b, a) => {
    RX.setTransform(1, 0, 0, 1, 0, 0); RX.globalCompositeOperation = 'source-over'; RX.clearRect(0, 0, W, H);
    RX.drawImage(im, 0, 0, W, H); RX.globalCompositeOperation = 'source-in'; RX.fillStyle = `rgb(${r},${g},${b})`; RX.fillRect(0, 0, W, H);
    RX.globalCompositeOperation = 'destination-out'; RX.drawImage(im, dx, dy, W, H);
    BX.save(); BX.globalCompositeOperation = 'lighter'; BX.globalAlpha = a; BX.drawImage(RIM, 0, 0); BX.restore();
  };
  rim(2.5 * k, 0, L[3], L[4], L[5], L[6] * .45);            // frio: borda esquerda
  rim(-2.5 * k, 1.5 * k, L[7], L[8], L[9], L[10] * .4);     // quente: borda direita e de cima
  return BODY;
}
function look() {
  const m = document.querySelector('#mandy'); if (!m) return 'base';
  return m.classList.contains('tok') ? 'tok' : m.classList.contains('lit') ? 'lit' : 'base';
}
window.__vf = {
  async init() { MF = await (await fetch('/out/nexora-cinco/w80-radio/full/meta.json')).json(); return MF; },
  async need(list) { await Promise.all(list.map(([p, i]) => load(p, i))); },
  // s = {A:[pose, fi], B:[pose, fi] | null, m (0..1 de A para B)}; dt = ms desde o quadro anterior
  draw(s, dt) {
    if (!setup()) return false;
    const m = document.querySelector('#mandy'); m && m.classList.add('mv-on');
    const T = LOOK[look()], k = 1 - Math.exp(-dt / 250); for (let i = 0; i < T.length; i++) now[i] += (T[i] - now[i]) * k;
    CX.clearRect(0, 0, W, H);
    const a = body(s.A[0], s.A[1], now); if (a) { CX.globalAlpha = s.B ? 1 - s.m : 1; CX.drawImage(a, 0, 0); }
    if (s.B && s.m > 0) { const b = body(s.B[0], s.B[1], now); if (b) { CX.globalAlpha = s.m; CX.drawImage(b, 0, 0); } }
    CX.globalAlpha = 1; return true;
  }
};
})();
