// Camada do filtro, desenhada por cima do mapa do terminal da Mandy no site real (gravação com relógio virtual).
// Tudo sai de t (segundos do vídeo) e dos marcos E do tl.json: nenhum estado guardado entre quadros (prévia = gravação).
// Dados: filtro_data.json (rodada real do radar, 482 tokens → 39). Só categorias que a ficha do token já mostra; nenhum
// número de corte. As posições do mapa de verdade (carteiras e tokens) vêm do nxTMS a cada quadro.
(() => {
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eout = k => 1 - Math.pow(1 - k, 3), eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
const lerp = (a, b, k) => a + (b - a) * k;
const GA = Math.PI * (3 - Math.sqrt(5));
let D = null, L = 'pt', CV = null, X = null, W = 902, H = 836, F1 = 'sans-serif', F2 = 'monospace';
let TOK = [], GH = [], LAB1 = [], LAB2 = [], STAMP3 = [];
const CX = 451, CY = 470, R0 = 330, R1 = 292, R2 = 268, R3 = 250;
const tr = (pt, en) => L === 'pt' ? pt : en;
const WHY = {
  NO_BUYS_LAST_60_MIN: ['SEM COMPRAS NA ÚLTIMA HORA', 'NO BUYS IN THE LAST HOUR'], VOLUME_6H_LOW: ['VOLUME BAIXO', 'LOW VOLUME'],
  VOLUME_24H_LOW: ['VOLUME BAIXO', 'LOW VOLUME'], LOW_ACTIVITY_6H: ['POUCAS NEGOCIAÇÕES', 'FEW TRADES'],
  VALUATION_BELOW_MIN: ['VALOR ABAIXO DO MÍNIMO', 'VALUE TOO LOW'], NO_VALUATION: ['SEM VALOR DE MERCADO', 'NO MARKET VALUE'],
  LIQUIDITY_BELOW_MIN: ['LIQUIDEZ BAIXA', 'LOW LIQUIDITY'], LIQUIDITY_TO_VALUATION_LOW: ['LIQUIDEZ FINA PARA O VALOR', 'THIN LIQUIDITY'],
  PRICE_COLLAPSE: ['PREÇO DESABOU', 'PRICE COLLAPSED'], DRAWDOWN_ABOVE_MAX: ['QUEDA FORTE DESDE O TOPO', 'DEEP FALL FROM THE TOP'],
  TRANSFER_PAUSABLE: ['TRANSFERÊNCIA PAUSÁVEL', 'PAUSABLE TRANSFERS'], UPGRADEABLE_PROXY: ['CONTRATO ALTERÁVEL', 'UPGRADEABLE CONTRACT'],
  CREATOR_MADE_HONEYPOTS: ['CRIADOR DE HONEYPOTS', 'HONEYPOT CREATOR'], BLACKLIST: ['LISTA NEGRA', 'BLACKLIST'],
  MINTABLE_BY_OWNER: ['DONO EMITE TOKENS', 'OWNER CAN MINT'], TAX_MODIFIABLE: ['TAXA AJUSTÁVEL', 'ADJUSTABLE TAX'],
  WASH_TRADING: ['ROBÔ DE VOLUME', 'VOLUME BOT'], FEW_TRADERS: ['POUCAS CARTEIRAS NEGOCIANDO', 'FEW TRADERS'],
  FEW_INDEPENDENT_SELLERS: ['POUCOS VENDEDORES REAIS', 'FEW REAL SELLERS'],
  DEV_SOLD: ['O DEV VENDEU', 'THE DEV SOLD'], DEV_SHARED_DEPLOYER: ['DEV DESCONHECIDO', 'UNKNOWN DEV'],
  DEV_CONTROLS_LIQUIDITY: ['DEV PODE PUXAR A LIQUIDEZ', 'DEV CAN PULL LIQUIDITY'],
};
const GHOST_WHY = [['ROBÔ', 'BOT'], ['GRUPO COORDENADO', 'COORDINATED GROUP'], ['NO PREJUÍZO', 'IN THE RED'], ['CONTRATO', 'CONTRACT']];
const STAGE = [
  null,
  {k: ['ETAPA 1 DE 3', 'STEP 1 OF 3'], h: ['MERCADO', 'MARKET'], s: ['liquidez · volume · compras na última hora', 'liquidity · volume · buys in the last hour']},
  {k: ['ETAPA 2 DE 3', 'STEP 2 OF 3'], h: ['CONTRATO E ROBÔS', 'CONTRACT & BOTS'], s: ['honeypot · taxas · travas do dono · robô de volume', 'honeypot · taxes · owner traps · volume bots']},
  {k: ['ETAPA 3 DE 3', 'STEP 3 OF 3'], h: ['DEV', 'DEV'], s: ['nunca pode ter vendido', 'can never have sold']},
];
let seed = 19122026;
const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const phyl = (n, R) => Array.from({length: n}, (_, i) => { const r = R * Math.sqrt((i + .5) / n), a = i * GA - Math.PI / 2; return [CX + r * Math.cos(a), CY + r * Math.sin(a)]; });

function nodes(kind) {
  const S = window.nxTMS; if (!S || !S.on) return [];
  const out = [];
  for (const [k, nd] of S.nodes) if (k[0] === kind && !nd.dead) out.push({k, x: nd.x, y: nd.y, r: nd.r || 10});
  return out;
}
function hub() { const S = window.nxTMS, h = S && S.on && [...S.nodes.entries()].find(([k]) => k[0] === 'h'); return h ? [h[1].x, h[1].y] : [CX, CY]; }
function tokNode(sym) {
  const S = window.nxTMS; if (!S || !S.on || typeof nxTMdata !== 'function') return null;
  const T = Object.values(nxTMdata().T || {}).find(t => (t.sym || '').replace(/^\$/, '').replace(/·.*/, '') === sym);
  const nd = T && S.nodes.get('t:' + T.id); return nd && !nd.dead ? {x: nd.x, y: nd.y, r: nd.r || 12} : null;
}

// rótulos sem amontoar: cada um ocupa uma caixa por um intervalo de tempo; aceita só se não colidir com um ativo
function pickLabels(cands, w, h, keepEvery, drift, maxOn) {
  const act = [], out = [];
  cands.sort((a, b) => a.t - b.t).forEach((c, i) => {
    if (keepEvery > 1 && i % keepEvery) return;
    // a caixa cobre o caminho inteiro do rótulo (ele sobe enquanto some), com folga dos lados
    const bw = w(c) + 10, yc = c.y - c.dy, box = [c.x - bw / 2, yc - drift * c.d - h / 2 - 3, c.x + bw / 2, yc + h / 2 + 3];
    if (box[1] < 236 || box[0] < 70 || box[2] > W - 20) return;
    const on = act.filter(a => a.t1 > c.t);
    if (on.length >= maxOn) return;
    for (const a of on) if (!(box[2] < a.b[0] || box[0] > a.b[2] || box[3] < a.b[1] || box[1] > a.b[3])) return;
    act.push({b: box, t1: c.t + c.d}); out.push(c);
  });
  return out;
}

// carimbos do dev: ficam na tela até a próxima arrumação, então cada um procura um lugar que não cubra outro carimbo
function placeStamps(list, font) {
  const placed = [];
  X.font = font;
  for (const tk of list.sort((a, b) => a.th - b.th)) {
    const txt = tr(...WHY[tk.why]), w = X.measureText(txt).width + 16, h = 22, [x, y] = tk.p2;
    const opts = [[0, -26], [0, 28], [-w / 2 - 8, -22], [w / 2 + 8, -22], [-w / 2 - 8, 24], [w / 2 + 8, 24], [0, -52], [0, 54], [-w / 2 - 10, 0], [w / 2 + 10, 0]];
    let best = opts[0];
    for (const o of opts) {
      const b = [x + o[0] - w / 2 - 5, y + o[1] - h / 2 - 5, x + o[0] + w / 2 + 5, y + o[1] + h / 2 + 5];
      if (b[1] < 236 || b[0] < 70 || b[2] > W - 20) continue;
      if (placed.some(p => !(b[2] < p[0] || b[0] > p[2] || b[3] < p[1] || b[1] > p[3]))) continue;
      best = o; placed.push(b); break;
    }
    tk.sp = best; tk.stxt = txt;
  }
}

function setup() {
  const host = document.querySelector('#nxtm'), cv = host && host.querySelector('.tm-cv');
  if (!host || !cv) return false;
  if (CV && CV.isConnected) return true;
  CV = document.createElement('canvas'); CV.width = W; CV.height = H; CV.id = '__flt';
  Object.assign(CV.style, {position: 'absolute', left: 0, top: 0, width: W + 'px', height: H + 'px', pointerEvents: 'none'});
  cv.after(CV); X = CV.getContext('2d');
  return true;
}

function initDom() {
  const st = document.createElement('style');
  st.textContent = `#__hk{position:fixed;left:0;right:0;top:118px;z-index:2147482000;pointer-events:none;display:flex;justify-content:center;gap:34px;align-items:flex-end;opacity:0}
#__hk .c{display:flex;flex-direction:column;align-items:center}
#__hk .n{font:300 112px/1 var(--f1,sans-serif);letter-spacing:.04em;color:#f4f6ff;text-shadow:0 0 30px rgba(120,150,255,.55),0 0 80px rgba(79,109,255,.35)}
#__hk .g .n{color:#ffd8ac;text-shadow:0 0 30px rgba(255,200,140,.45),0 0 80px rgba(255,170,90,.25)}
#__hk .l{margin-top:12px;font:400 14px/1 var(--f2,monospace);letter-spacing:.36em;margin-right:-.36em;color:rgba(201,212,255,.8)}
#__hk .g .l{color:rgba(255,216,172,.85)}
#__hk .ar{font:200 70px/1 var(--f1,sans-serif);color:rgba(200,212,255,.55);margin-bottom:46px}
#__cd{position:fixed;inset:0;z-index:2147483000;pointer-events:none;opacity:0;display:flex;flex-direction:column;align-items:center;justify-content:center;
background:radial-gradient(60% 55% at 50% 46%,rgba(40,60,170,.30),rgba(3,5,14,0) 70%),radial-gradient(120% 90% at 50% 50%,#070b22 0%,#02030a 75%)}
#__cd .lg{font:300 120px/1 var(--f1,sans-serif);letter-spacing:.42em;margin-right:-.42em;color:#f4f6ff;text-shadow:0 0 34px rgba(120,150,255,.55),0 0 90px rgba(79,109,255,.35)}
#__cd .tg{margin-top:24px;font:400 16px/1 var(--f2,monospace);letter-spacing:.62em;margin-right:-.62em;color:rgba(201,212,255,.82)}
#__cd .ln{width:0;height:1.5px;margin:42px 0 30px;background:#ffd8ac;box-shadow:0 0 12px rgba(255,216,172,.6)}
#__cd .big{font:300 64px/1 var(--f1,sans-serif);letter-spacing:.1em;color:#f4f6ff}#__cd .big b{font-weight:400;color:#ffd8ac}
#__cd .path{margin-top:26px;font:400 15px/1 var(--f2,monospace);letter-spacing:.22em;color:rgba(220,228,250,.8);display:flex;gap:16px;align-items:center}
#__cd .path i{font-style:normal;color:rgba(160,175,215,.5)}
#__cd .x{margin-top:34px;font:400 15px/1 var(--f2,monospace);letter-spacing:.3em;color:rgba(255,216,172,.85)}
#__cd .ft{position:absolute;bottom:40px;font:400 13px/1 var(--f2,monospace);letter-spacing:.3em;color:rgba(160,175,215,.6)}
#__k{position:fixed;inset:0;background:#000;z-index:2147483600;pointer-events:none;opacity:0}`;
  document.head.appendChild(st);
  const hk = document.createElement('div'); hk.id = '__hk';
  hk.innerHTML = `<div class="c"><div class="n" id="__hk1">482</div><div class="l">${tr('TOKENS NO RADAR', 'TOKENS ON RADAR')}</div></div>`
    + `<div class="ar">→</div><div class="c g"><div class="n" id="__hk2">39</div><div class="l">${tr('PASSARAM', 'MADE IT')}</div></div>`;
  document.body.appendChild(hk);
  const cd = document.createElement('div'); cd.id = '__cd';
  const at = new Date(D.at), dd = String(at.getUTCDate()).padStart(2, '0') + '/' + String(at.getUTCMonth() + 1).padStart(2, '0') + '/' + at.getUTCFullYear();
  cd.innerHTML = `<div class="lg">NEXORA</div><div class="tg">AI WALLET INTELLIGENCE</div><div class="ln"></div>`
    + `<div class="big">482 ${tr('TOKENS', 'TOKENS')} <span style="opacity:.5">→</span> <b>39</b></div>`
    + `<div class="path">${[tr('1.122 CARTEIRAS', '1,122 WALLETS'), tr('139 NO MAPA', '139 ON THE MAP'), tr('MERCADO', 'MARKET'), tr('CONTRATO', 'CONTRACT'), 'DEV'].map((s, i) => `<span style="--i:${i}">${s}</span>`).join('<i>→</i>')}</div>`
    + `<div class="x">𝕏 @nexora_Pons</div>`
    + `<div class="ft">${tr('RODADA DE ' + dd + ' · ROBINHOOD CHAIN · NÃO É SINAL DE COMPRA', 'RUN OF ' + dd + ' · ROBINHOOD CHAIN · NOT A BUY SIGNAL')}</div>`;
  document.body.appendChild(cd);
  const k = document.createElement('div'); k.id = '__k'; document.body.appendChild(k);
}

// ------------------------------------------------------------------ preparação (posições, tempos de corte, rótulos)
function prep(E) {
  const n = D.toks.length, P0 = phyl(n, R0);
  TOK = D.toks.map((t, i) => ({...t, i, p0: P0[i]}));
  const s1 = TOK.filter(t => t.st !== 1), s2 = s1.filter(t => t.st !== 2), s3 = s2.filter(t => t.st !== 3);
  phyl(s1.length, R1).forEach((p, j) => s1[j].p1 = p);
  phyl(s2.length, R2).forEach((p, j) => s2[j].p2 = p);
  phyl(s3.length, R3).forEach((p, j) => s3[j].p3 = p);
  // a varredura de cada etapa: linha de cima para baixo; o token cai quando ela passa por ele
  const hit = (y, R, g) => g[0] + (y - (CY - R - 14)) / (2 * R + 28) * (g[1] - g[0]);
  for (const t of TOK) {
    t.ts = E.cand[0] + .35 + (t.i / n) * 2.3;
    if (t.st === 1) t.th = hit(t.p0[1], R0, E.g1);
    if (t.st === 2) t.th = hit(t.p1[1], R1, E.g2);
    if (t.st === 3) t.th = hit(t.p2[1], R2, E.g3);
    t.o = rnd() < .72 ? 'w' : 'e'; t.oi = Math.floor(rnd() * 25); t.oa = rnd() * Math.PI * 2;
  }
  X.font = `500 10px ${F2}`;
  const wl = c => X.measureText(c.txt).width + 14;
  LAB1 = pickLabels(TOK.filter(t => t.st === 1).map(t => ({x: t.p0[0], y: t.p0[1], dy: 16, t: t.th, d: 1.0, txt: tr(...WHY[t.why])})), wl, 18, 2, 12, 5);
  LAB2 = pickLabels(TOK.filter(t => t.st === 2).map(t => ({x: t.p1[0], y: t.p1[1], dy: 20, t: t.th, d: 1.4, txt: tr(...WHY[t.why])})), wl, 19, 1, 10, 6);
  STAMP3 = TOK.filter(t => t.st === 3);
  placeStamps(STAMP3, `500 12px ${F2}`);
  // carteiras analisadas (fantasmas): pontos espalhados no mapa, longe das bolhas de verdade
  GH = []; const N = 168;
  for (let i = 0, guard = 0; GH.length < N && guard < 20000; guard++) {
    const x = 40 + rnd() * (W - 80), y = 128 + rnd() * (H - 128 - 60);
    if (Math.hypot(x - 66, y - 64) < 150 || Math.hypot(x - CX, y - CY) > 430) continue;
    if (GH.some(g => Math.hypot(g.x - x, g.y - y) < 22)) continue;
    GH.push({x, y, a: E.scan[0] + .3 + (GH.length / N) * 4.2, w: GHOST_WHY[GH.length % 4]});
  }
  const order = GH.map((g, i) => [rnd(), i]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
  order.forEach((gi, j) => { GH[gi].d = E.scan[1] + .25 + (j / N) * (E.scan[2] - E.scan[1] - .35); GH[gi].lab = j % 9 === 0 && GH[gi].x > 120 && GH[gi].x < W - 120; });   // rótulo só longe das bordas (senão sai cortado)
}

// ------------------------------------------------------------------ desenho
function dot(x, y, r, col, a = 1, ring = null, glow = 0) {
  if (a <= .005 || r <= .2) return;
  X.globalAlpha = a;
  if (glow > 0) { const g = X.createRadialGradient(x, y, r * .5, x, y, r * 3.2); g.addColorStop(0, `rgba(255,200,130,${.35 * glow})`); g.addColorStop(1, 'rgba(255,200,130,0)'); X.fillStyle = g; X.beginPath(); X.arc(x, y, r * 3.2, 0, 7); X.fill(); }
  const g = X.createRadialGradient(x - r * .35, y - r * .4, r * .1, x, y, r);
  g.addColorStop(0, col[0]); g.addColorStop(1, col[1]); X.fillStyle = g;
  X.beginPath(); X.arc(x, y, r, 0, 7); X.fill();
  if (ring) { X.strokeStyle = ring; X.lineWidth = r > 8 ? 1.4 : 1; X.stroke(); }
  X.globalAlpha = 1;
}
const COL = {tok: ['#3a4470', '#0b1030'], red: ['#ff8a8a', '#6a0d1c'], gold: ['#fff1d6', '#8a5a22'], wal: ['#a9b8ff', '#2a3aa8']};
function label(txt, x, y, a, col = '#ff8f8f', bg = 'rgba(40,6,14,.82)', size = 10) {
  if (a <= .01) return;
  X.globalAlpha = a; X.font = `500 ${size}px ${F2}`; const w = X.measureText(txt).width + 12, h = size + 8;
  X.fillStyle = bg; X.beginPath(); X.roundRect(x - w / 2, y - h / 2, w, h, 3); X.fill();
  X.strokeStyle = col; X.globalAlpha = a * .55; X.lineWidth = 1; X.stroke(); X.globalAlpha = a;
  X.fillStyle = col; X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(txt, x, y + .5); X.globalAlpha = 1;
}
function hudCount(v, lab, sub, a, gold = false, extra = null) {
  if (a <= .01) return;
  X.globalAlpha = a; X.textAlign = 'right'; X.textBaseline = 'alphabetic';
  X.font = `300 60px ${F1}`; X.fillStyle = gold ? '#ffd8ac' : '#f4f6ff';
  X.shadowColor = gold ? 'rgba(255,190,120,.5)' : 'rgba(120,150,255,.55)'; X.shadowBlur = 22;
  X.fillText(v, W - 26, 112); X.shadowBlur = 0;
  X.font = `500 11px ${F2}`; X.fillStyle = gold ? 'rgba(255,216,172,.9)' : 'rgba(201,212,255,.85)'; spaced(lab, W - 26, 134, .3);
  if (sub) { X.fillStyle = 'rgba(160,175,215,.6)'; X.font = `400 10px ${F2}`; spaced(sub, W - 26, 152, .22); }
  if (extra) { X.fillStyle = 'rgba(255,128,128,.9)'; X.font = `500 12px ${F2}`; spaced(extra, W - 26, 174, .28); }
  X.globalAlpha = 1;
}
function spaced(s, x, y, em) {   // texto com espaçamento entre letras, alinhado à direita (x) ou à esquerda (X.textAlign)
  const px = parseFloat(X.font.match(/(\d+(?:\.\d+)?)px/)[1]) * em; let w = 0; for (const c of s) w += X.measureText(c).width + px; w -= px;
  let cx = X.textAlign === 'right' ? x - w : X.textAlign === 'center' ? x - w / 2 : x; const al = X.textAlign; X.textAlign = 'left';
  for (const c of s) { X.fillText(c, cx, y); cx += X.measureText(c).width + px; }
  X.textAlign = al;
}
function hudStage(k, h, s, a) {
  if (a <= .01) return;
  X.globalAlpha = a; X.textAlign = 'left'; X.textBaseline = 'alphabetic';
  X.font = `500 10px ${F2}`; X.fillStyle = 'rgba(255,216,172,.85)'; spaced(k, 172, 82, .32);
  X.font = `300 34px ${F1}`; X.fillStyle = '#f4f6ff'; X.shadowColor = 'rgba(120,150,255,.5)'; X.shadowBlur = 16; spaced(h, 170, 118, .08); X.shadowBlur = 0;
  X.font = `400 11px ${F2}`; X.fillStyle = 'rgba(201,212,255,.72)'; spaced(s, 172, 140, .12);
  X.globalAlpha = 1;
}

function drawScan(t, E) {
  const a = seg(t, E.scan[0] - .2, E.scan[0] + .4) * (1 - seg(t, E.cand[0], E.cand[0] + .6));
  if (a <= 0) return;
  const [hx, hy] = hub(), W8 = nodes('w'), om = Math.PI * 2 / 3.1, ang = (t - E.scan[0]) * om - Math.PI / 2;
  // feixe do radar girando a partir do centro do mapa
  if (X.createConicGradient) {
    const g = X.createConicGradient(ang - .9, hx, hy);
    g.addColorStop(0, 'rgba(140,170,255,0)'); g.addColorStop(.143, `rgba(150,185,255,${.15 * a})`); g.addColorStop(.144, 'rgba(150,185,255,0)'); g.addColorStop(1, 'rgba(140,170,255,0)');
    X.fillStyle = g; X.beginPath(); X.moveTo(hx, hy); X.arc(hx, hy, 470, ang - .9, ang); X.closePath(); X.fill();
  }
  X.globalAlpha = .55 * a; X.strokeStyle = 'rgba(200,215,255,.9)'; X.lineWidth = 1.2;
  X.beginPath(); X.moveTo(hx, hy); X.lineTo(hx + Math.cos(ang) * 470, hy + Math.sin(ang) * 470); X.stroke(); X.globalAlpha = 1;
  // carteiras analisadas: aparecem na fala 2, as reprovadas caem na fala 3
  for (const g of GH) {
    const ka = seg(t, g.a, g.a + .3); if (ka <= 0) continue;
    if (t < g.d) { dot(g.x, g.y, 3.2, ['#d7def5', '#56607e'], .55 * ka * a); continue; }
    const k = t - g.d;
    if (k < .28) { X.globalAlpha = a * (1 - k / .28 * .3); X.strokeStyle = '#ff6b7a'; X.lineWidth = 1.6; X.beginPath(); X.moveTo(g.x - 4, g.y - 4); X.lineTo(g.x + 4, g.y + 4); X.moveTo(g.x + 4, g.y - 4); X.lineTo(g.x - 4, g.y + 4); X.stroke(); X.globalAlpha = 1; }
    else dot(g.x, g.y + (k - .28) * 30, 3.2 * (1 - seg(k, .28, .7)), COL.red, .7 * a * (1 - seg(k, .28, .7)));
    if (g.lab && k < 1.1) label(tr(...g.w), g.x, g.y - 14 - k * 14, a * Math.min(1, k / .12) * (1 - seg(k, .8, 1.1)));
  }
  // as carteiras do mapa: pulso quando o feixe passa; depois de "ficam no mapa", anel dourado
  const kept = seg(t, E.scan[2], E.scan[2] + .5);
  for (const n of W8) {
    let d = (ang - Math.atan2(n.y - hy, n.x - hx)) % (Math.PI * 2); if (d < 0) d += Math.PI * 2;
    const k = d / om;
    if (t > E.scan[0] && k < .7) { X.globalAlpha = a * (1 - k / .7) * .9; X.strokeStyle = 'rgba(150,200,255,1)'; X.lineWidth = 1.5; X.beginPath(); X.arc(n.x, n.y, n.r + 3 + 16 * eout(k / .7), 0, 7); X.stroke(); X.globalAlpha = 1; }
    if (kept > 0) { X.globalAlpha = a * kept * (.55 + .25 * Math.sin(t * 5 + n.x)); X.strokeStyle = '#ffd8ac'; X.lineWidth = 1.6; X.beginPath(); X.arc(n.x, n.y, n.r + 5, 0, 7); X.stroke(); X.globalAlpha = 1; }
  }
  // contador: analisadas → ficam no mapa
  const up = Math.round(D.wallets * eout(seg(t, E.scan[0] + .3, E.scan[0] + 4.4)));
  const gone = GH.filter(g => t >= g.d).length / GH.length;
  const v = t < E.scan[1] ? up : Math.round(D.wallets - (D.wallets - D.kept) * gone);
  const fmt = x => L === 'pt' ? x.toLocaleString('pt-BR') : x.toLocaleString('en-US');
  const lab = t < E.scan[2] ? tr('CARTEIRAS ANALISADAS', 'WALLETS ANALYZED') : tr('CARTEIRAS NO MAPA', 'WALLETS ON THE MAP');
  hudCount(fmt(v), lab, tr('30 DIAS · ROBINHOOD CHAIN', '30 DAYS · ROBINHOOD CHAIN'), a, t >= E.scan[2]);
}

function drawTokens(t, E) {
  const bgA = eout(seg(t, E.cand[0], E.cand[0] + .7)) * (1 - seg(t, E.fin[2] - .55, E.fin[2]));
  if (t < E.cand[0]) return 0;
  if (bgA > 0) {
    X.globalAlpha = bgA;
    const g = X.createRadialGradient(CX, CY, 20, CX, CY, 620); g.addColorStop(0, '#111a44'); g.addColorStop(.55, '#070b22'); g.addColorStop(1, '#03040d');
    X.fillStyle = g; X.fillRect(0, 0, W, H);
    X.strokeStyle = 'rgba(150,170,255,.07)'; X.lineWidth = 1;
    for (const r of [120, 220, 320, 400]) { X.beginPath(); X.ellipse(CX, CY, r, r, 0, 0, 7); X.stroke(); }
    X.globalAlpha = 1;
  }
  const W8 = nodes('w'), hb = hub();
  const morph = eio(seg(t, E.fin[1], E.fin[2])), fadeAll = seg(t, E.fin[2] - .2, E.fin[2] + .25);
  // carteiras que "compram": somem enquanto os tokens nascem delas
  if (t < E.cand[1] + .6) for (const n of W8) dot(n.x, n.y, n.r * (1 - .4 * seg(t, E.cand[0], E.cand[1])), COL.wal, bgA * (1 - seg(t, E.cand[1], E.cand[1] + .6)), 'rgba(200,215,255,.6)');
  let cnt = 0, gone = [0, 0, 0, 0];
  const lay1 = eio(seg(t, E.lay1[0], E.lay1[1])), lay2 = eio(seg(t, E.lay2[0], E.lay2[1])), lay3 = eio(seg(t, E.lay3[0], E.lay3[1]));
  const showSym = seg(t, E.lay1[0], E.lay1[1]);
  for (const tk of TOK) {
    const ks = seg(t, tk.ts, tk.ts + .75); if (ks <= 0) continue;
    cnt++;
    // posição: origem → camada 0 → 1 → 2 → 3 → bolha de verdade (só as 12 do topo)
    let o;
    if (tk.o === 'w' && W8.length) { const n = W8[tk.oi % W8.length]; o = [n.x, n.y]; } else o = [CX + Math.cos(tk.oa) * 560, CY + Math.sin(tk.oa) * 560];
    let x = lerp(o[0], tk.p0[0], eout(ks)), y = lerp(o[1], tk.p0[1], eout(ks)), r = lerp(2.5, 6.5, ks);
    if (tk.p1) { x = lerp(x, tk.p1[0], lay1); y = lerp(y, tk.p1[1], lay1); r = lerp(r, 10, lay1); }
    if (tk.p2) { x = lerp(x, tk.p2[0], lay2); y = lerp(y, tk.p2[1], lay2); r = lerp(r, 12, lay2); }
    if (tk.p3) { x = lerp(x, tk.p3[0], lay3); y = lerp(y, tk.p3[1], lay3); r = lerp(r, 13, lay3); }
    let a = bgA > 0 ? Math.min(1, ks * 2) : 0, col = COL.tok, ring = 'rgba(255,216,172,.55)', glow = 0;
    if (tk.st === 0) {
      const gk = seg(t, E.fin[0], E.fin[0] + .5); if (gk > 0) { col = COL.gold; ring = '#ffd8ac'; glow = gk * (.7 + .3 * Math.sin(t * 4 + tk.i)); }
      if (morph > 0) {
        const nd = tk.rk && tk.rk <= 12 ? tokNode(tk.s) : null;
        if (nd) { x = lerp(x, nd.x, morph); y = lerp(y, nd.y, morph); r = lerp(r, nd.r, morph); } else { r *= 1 - morph; a *= 1 - morph; }
      }
      a *= 1 - fadeAll;
    } else if (t >= tk.th) {
      gone[tk.st]++;
      const k = t - tk.th;
      if (k < .32) { col = COL.red; ring = '#ff6b7a'; X.globalAlpha = (1 - k / .32) * a; X.strokeStyle = '#ff6b7a'; X.lineWidth = 1.5; X.beginPath(); X.arc(x, y, r + 2 + 12 * (k / .32), 0, 7); X.stroke(); X.globalAlpha = 1; }
      else if (tk.st !== 3) { const f = k - .32; col = COL.red; ring = null; y += 520 * f * f; a *= 1 - seg(f, 0, .75); r *= 1 - .5 * seg(f, 0, .75); }
      else { col = COL.red; ring = '#ff6b7a'; a *= 1 - seg(t, E.lay3[0], E.lay3[0] + .5); }
    }
    dot(x, y, r, col, a, ring, glow);
    if (tk.st === 0 || t < tk.th || !tk.th) {   // símbolo embaixo da bolha, a partir da 2ª etapa
      const sa = showSym * a * (tk.st === 0 || t < (tk.th || 1e9) ? 1 : 0) * (1 - morph);
      if (sa > .02) { X.globalAlpha = sa * (tk.st === 0 && t >= E.fin[0] ? .95 : .7); X.font = `500 ${r > 11 ? 10.5 : 9.5}px ${F2}`; X.fillStyle = tk.st === 0 && t >= E.fin[0] ? '#ffd8ac' : '#cfd8f5'; X.textAlign = 'center'; X.textBaseline = 'top'; X.fillText('$' + tk.s, x, y + r + 4); X.globalAlpha = 1; }
    }
  }
  // carimbos: motivos do site, sem números
  for (const c of LAB1) { const k = t - c.t; if (k >= 0 && k < c.d) label(c.txt, c.x, c.y - 16 - k * 12, Math.min(1, k / .1) * (1 - seg(k, c.d - .3, c.d))); }
  for (const c of LAB2) { const k = t - c.t; if (k >= 0 && k < c.d) label(c.txt, c.x, c.y - 20 - k * 10, Math.min(1, k / .1) * (1 - seg(k, c.d - .3, c.d)), '#ff9a9a', 'rgba(40,6,14,.86)', 10.5); }
  for (const tk of STAMP3) {
    const k = t - tk.th; if (k < 0) continue;
    const a = Math.min(1, k / .08) * (1 - seg(t, E.lay3[0], E.lay3[0] + .5)), s = 1 + .5 * (1 - eout(Math.min(1, k / .18)));
    const p = tk.p2, o = tk.sp;
    if (Math.abs(o[0]) > 1 || Math.abs(o[1]) > 30) {   // carimbo longe do token: um fio liga os dois
      X.globalAlpha = a * .6; X.strokeStyle = '#ff7d8a'; X.lineWidth = 1; X.beginPath(); X.moveTo(p[0], p[1]); X.lineTo(p[0] + o[0] * .8, p[1] + o[1] * .8); X.stroke(); X.globalAlpha = 1;
    }
    X.save(); X.translate(p[0] + o[0], p[1] + o[1]); X.rotate(-.1); X.scale(s, s);
    label(tk.stxt, 0, 0, a, '#ff7d8a', 'rgba(60,4,16,.94)', 12); X.restore();
  }
  // varredura das etapas
  for (const [g, R, s] of [[E.g1, R0, 1], [E.g2, R1, 2], [E.g3, R2, 3]]) {
    const k = seg(t, g[0], g[1]); if (k <= 0 || k >= 1) continue;
    const y = CY - R - 14 + k * (2 * R + 28), x0 = CX - R - 60, x1 = CX + R + 60, fa = Math.min(1, Math.min(k, 1 - k) * 12);
    const gr = X.createLinearGradient(0, y - 46, 0, y + 1); gr.addColorStop(0, 'rgba(255,200,140,0)'); gr.addColorStop(1, `rgba(255,205,150,${.16 * fa})`);
    X.fillStyle = gr; X.fillRect(x0, y - 46, x1 - x0, 47);
    X.globalAlpha = fa; X.fillStyle = s === 3 ? '#ff8f8f' : '#ffd8ac'; X.shadowColor = X.fillStyle; X.shadowBlur = 12; X.fillRect(x0, y - .75, x1 - x0, 1.5); X.shadowBlur = 0;
    X.font = `500 10px ${F2}`; X.textAlign = 'right'; X.textBaseline = 'alphabetic'; spaced(tr(...STAGE[s].h), x1, y - 8, .25); X.globalAlpha = 1;
  }
  // contador e etapa
  const left = D.n - gone[1] - gone[2] - gone[3];
  const hA = bgA * (1 - seg(t, E.fin[1], E.fin[1] + .4));
  const fin = t >= E.fin[0];
  const v = t < E.cand[1] ? cnt : left;
  const lab = fin ? tr('PASSARAM NO FILTRO', 'PASSED THE FILTER') : t < E.g1[0] ? tr('CANDIDATOS', 'CANDIDATES') : tr('AINDA NO FILTRO', 'STILL IN');
  hudCount(String(v), lab, tr('RODADA DE 19/12/2026', 'RUN OF 19/12/2026'), hA, fin, fin ? (tr(`${D.n - D.pass_} FICARAM DE FORA`, `${D.n - D.pass_} LEFT OUT`)) : null);
  const stg = t < E.g1[0] - .3 ? 0 : t < E.g2[0] - .3 ? 1 : t < E.g3[0] - .3 ? 2 : t < E.fin[0] ? 3 : 4;
  const sa = hA * (stg ? 1 : seg(t, E.cand[0] + .3, E.cand[0] + .8));
  if (stg === 0) hudStage(tr('CANDIDATOS', 'CANDIDATES'), tr('O QUE ELAS COMPRAM', 'WHAT THEY BUY'), tr('compras das carteiras · tokens novos da rede', 'wallet buys · new tokens on the chain'), sa);
  else if (stg < 4) hudStage(tr(...STAGE[stg].k), tr(...STAGE[stg].h), tr(...STAGE[stg].s), sa);
  else hudStage(tr('RESULTADO', 'RESULT'), tr('NO RADAR', 'ON THE RADAR'), tr('não é sinal de compra', 'not a buy signal'), sa);
  return bgA;
}

window.__flt = {
  init(data, lang) {
    D = data; L = lang;
    const cs = getComputedStyle(document.documentElement); F1 = (cs.getPropertyValue('--f1') || '').trim() || 'sans-serif'; F2 = (cs.getPropertyValue('--f2') || '').trim() || 'monospace';
    initDom(); return {F1, F2};
  },
  draw(t, E) {
    // gancho do começo: 482 → 39
    const hk = document.getElementById('__hk');
    const k1 = eout(seg(t, E.hook[0], E.hook[0] + .5)), k2 = eout(seg(t, E.hook[1], E.hook[1] + .45)), out = 1 - seg(t, E.hook[2], E.hook[2] + .35);
    hk.style.opacity = Math.max(0, k1 * out);
    document.getElementById('__hk1').textContent = String(Math.round(482 * eout(seg(t, E.hook[0], E.hook[0] + 1.1))));
    const c2 = hk.querySelector('.g'), ar = hk.querySelector('.ar');
    c2.style.opacity = k2; c2.style.transform = `translateY(${(1 - k2) * 14}px)`; ar.style.opacity = k2;
    // cartão final e preto
    const cd = document.getElementById('__cd'), kc = seg(t, E.card[0], E.card[0] + .8);
    cd.style.opacity = kc; const ln = cd.querySelector('.ln'); ln.style.width = eout(seg(t, E.card[0] + .5, E.card[0] + 1.3)) * 120 + 'px';
    cd.querySelectorAll('.path span,.path i').forEach((e, i) => { e.style.opacity = clamp((seg(t, E.card[0] + .9, E.card[0] + 2.4) * 9) - i * .5); });
    document.getElementById('__k').style.opacity = Math.max(1 - seg(t, ...E.fadein), seg(t, ...E.fadeout));
    if (!setup()) return;
    if (!TOK.length) prep(E);
    X.clearRect(0, 0, W, H);
    drawScan(t, E);
    const bgA = drawTokens(t, E) || 0;
    const leg = document.querySelector('#nxtm .tm-leg'); if (leg) leg.style.opacity = String(1 - bgA);
    const tip = document.querySelector('#nxtm .tm-tip'); if (tip) tip.style.visibility = bgA > .05 ? 'hidden' : '';
  },
};
})();
