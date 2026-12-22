// Vídeo "a Mandy na Base" (out/base-mandy-video). Tudo é função pura do tempo: __init(dados, falas, idioma) e await __frame(t).
// 120 BPM, batida k em 0,5·k s. A Mandy (loops de vídeo do site, frames/) fica à esquerda e os dados à direita (centro CX).
// 0–4 abertura · 4–11 volume · 11–16,5 filtro · 16,5–23 tokens · 23–31 carteiras no mapa · 31–36 fichas · 36–44,5 dados reais · 44,5–52 fim
(() => {
  const W = 1920, H = 1080, B = .5, CX = 1240, END = 52;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
  const eout = k => 1 - Math.pow(1 - k, 3), ein = k => k * k * k, eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k);
  const back = k => 1 + 2.7016 * Math.pow(k - 1, 3) + 1.70158 * Math.pow(k - 1, 2);
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const X_ = '<svg viewBox="0 0 24 24"><path d="M18.9 2H22l-7.6 8.7L23 22h-6.6l-5.2-6.8L5.2 22H2l8.1-9.3L1.5 2h6.8l4.7 6.2zm-1.2 18h1.8L7.4 3.9H5.5z"/></svg>';
  const FIRE = '<svg viewBox="0 0 96 112"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4d2e"/><stop offset="1" stop-color="#ffb347"/></linearGradient></defs><path fill="url(#f)" d="M50 2c6 22 34 34 34 66 0 24-16 42-36 42S12 92 12 70c0-16 8-26 16-34 1 10 5 16 11 18C36 34 38 16 50 2z"/><path fill="#ffe7a8" d="M50 58c3 10 14 16 14 30 0 12-7 20-16 20s-16-8-16-18c0-9 6-13 9-19 2 5 4 7 6 7 1-7 0-13 3-20z"/></svg>';
  const nf = (n, d, l) => n.toLocaleString(l === 'pt' ? 'pt-BR' : 'en-US', {minimumFractionDigits: d, maximumFractionDigits: d});
  const TX = {
    en: {rep: 'BASE REPORT · DEC 22, 2026', stat: v => `$${nf(v, 2, 'en')}B`, statL: 'TRADED ON BASE DEXs · LAST 7 DAYS', c1: p => `<b>+${p}%</b> VS THE WEEK BEFORE`, c2: m => `$${m}M IN THE LAST FULL DAY`,
      wk: ['DEC 8–14', 'DEC 15–21'], src: 'SOURCE: DEFILLAMA · DEX VOLUME PER DAY · UP TO DEC 21, 2026', hC: '<span class="bl">BASE</span> TOKENS', scan: 'BASE TOKENS<br>SCANNED', onl: 'ON THE LIST<br>RIGHT NOW',
      ck: ['LIQUIDITY', 'CONTRACT', 'REAL SELLERS', 'DEV NEVER SOLD'], hd: ['TOKEN', 'VALUE (FDV)', 'LIQUIDITY', 'VOLUME 24H', 'WALLETS'], k: v => `$${nf(v / 1e3, v < 1e5 ? 1 : 0, 'en')}K`,
      srcT: 'DEX SCREENER · DEC 22, 18:03 UTC · WALLETS = ON THE NEXORA MAP THAT TRADED IT', burn: (a, p) => [`$YB: THE DEV BURNED ${a}M TOKENS`, `Everything he got at launch · ${p}% of the supply · on-chain`],
      hD: '<span class="bl">BASE</span> WALLETS', dl: 'BASE WALLETS<br>ON THE MAP', foot: d => `SCORED ON ${d} DAYS OF ON-CHAIN TRADES · SIZE = NEXORA SCORE`, hW: 'TOP <span class="bl">BASE</span> WALLETS', sc: 'NEXORA SCORE',
      win: (a, b) => `${a} OF ${b}`, wl: 'closed trades in profit', pl: 'realized result', pv: v => `+$${nf(v, 0, 'en')}`, fW: 'PAST RESULTS · UNDER OBSERVATION · NOT A SIGNAL TO COPY', kin: [['THE DATA:', 36.5], ['REAL.', 37.5], ['PUBLIC.', 38], ['SCORES = ESTIMATES', 39.5], ['A MAP,', 42.5], ['NOT A PROMISE.', 43]],
      e1: (a, b) => `${a} TOKENS · ${b} WALLETS`, e2: 'ON THE <span class="bl">BASE</span> MAP NOW', nfa: 'NOT FINANCIAL ADVICE · NOTHING HERE IS A BUY SIGNAL'},
    pt: {rep: 'BOLETIM DA BASE · 22/12/2026', stat: v => `US$ ${nf(v, 2, 'pt')} BI`, statL: 'NEGOCIADOS NAS DEX DA BASE · ÚLTIMOS 7 DIAS', c1: p => `<b>+${p}%</b> SOBRE A SEMANA ANTERIOR`, c2: m => `US$ ${m} MI NO ÚLTIMO DIA`,
      wk: ['8–14 DEZ', '15–21 DEZ'], src: 'FONTE: DEFILLAMA · VOLUME DAS DEX POR DIA · ATÉ 21/12/2026', hC: 'TOKENS DA <span class="bl">BASE</span>', scan: 'TOKENS DA BASE<br>ANALISADOS', onl: 'NA LISTA<br>AGORA',
      ck: ['LIQUIDEZ', 'CONTRATO', 'VENDEDORES REAIS', 'DEV NUNCA VENDEU'], hd: ['TOKEN', 'VALOR (FDV)', 'LIQUIDEZ', 'VOLUME 24H', 'CARTEIRAS'], k: v => `US$ ${nf(v / 1e3, v < 1e5 ? 1 : 0, 'pt')} mil`,
      srcT: 'DEX SCREENER · 22/12, 18:03 UTC · CARTEIRAS = DO MAPA DA NEXORA QUE NEGOCIARAM', burn: (a, p) => [`$YB: O DEV QUEIMOU ${a} MI DE TOKENS`, `Tudo o que recebeu no lançamento · ${p}% da oferta · na blockchain`],
      hD: 'CARTEIRAS DA <span class="bl">BASE</span>', dl: 'CARTEIRAS DA<br>BASE NO MAPA', foot: d => `NOTA COM ${d} DIAS DE OPERAÇÕES NA BLOCKCHAIN · TAMANHO = NEXORA SCORE`, hW: 'MELHORES DA <span class="bl">BASE</span>', sc: 'NEXORA SCORE',
      win: (a, b) => `${a} DE ${b}`, wl: 'operações fechadas no lucro', pl: 'resultado realizado', pv: v => `+US$ ${nf(v, 0, 'pt')}`, fW: 'RESULTADO PASSADO · EM OBSERVAÇÃO · NÃO É SINAL PARA COPIAR', kin: [['OS DADOS:', 36.5], ['REAIS.', 38], ['PÚBLICOS.', 38.5], ['NOTA = ESTIMATIVA', 39.5], ['UM MAPA,', 42.5], ['NÃO UMA PROMESSA.', 43]],
      e1: (a, b) => `${a} TOKENS · ${b} CARTEIRAS`, e2: 'DA <span class="bl">BASE</span> NO MAPA AGORA', nfa: 'NÃO É RECOMENDAÇÃO DE INVESTIMENTO · NADA AQUI É SINAL DE COMPRA'},
  };
  // pose da Mandy por cena: [início, pose, nº de quadros]
  const POSES = [[0, 'wave', 166], [4, 'present', 180], [11, 'count', 179], [13.5, 'finger_up', 180], [16.5, 'point', 166], [23, 'invite', 180], [31, 'point', 166], [36, 'finger_up', 180], [41, 'idle', 166], [44.5, 'present', 180], [48.5, 'wave', 166]];
  const CUTS = [4, 11, 16.5, 23, 31, 36, 44.5];
  const FL = [[4, .6], ...CUTS.slice(1).map(t => [t, .4]), [19.5, .25]], SH = [[4, 16], [11, 8], [16.5, 8], [19.5, 10], [23, 8], [31, 8], [36, 6], [44.5, 10]];
  const CARD = [14, 14.25, 14.5, 14.75], ROWT = [16.75, 17, 17.25, 17.5], WCT = [31.25, 31.5, 31.75], YBI = 1;
  let D, V, L, X, dom, cb, cm, cf, cc, CON; const $ = {}, $$ = id => document.getElementById(id);
  const scene = () => { const d = document.createElement('div'); d.className = 'sc'; dom.appendChild(d); return d; };
  const el = (c, h, p) => { const d = document.createElement('div'); d.className = 'e ' + c; d.innerHTML = h; p.appendChild(d); return d; };
  function P(e, x, y, o = {}) {
    const op = o.o === undefined ? 1 : o.o; if (op <= .002) { e.style.opacity = 0; return; }
    e.style.opacity = op.toFixed(3); e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%) scale(${(o.s === undefined ? 1 : o.s).toFixed(4)})`;
    e.style.filter = ((o.blur > .05 ? `blur(${o.blur.toFixed(1)}px) ` : '') + (o.f || '')) || 'none';
  }
  const glow = (a, k = 1.6) => a < .16 ? `brightness(${(1 + k * (1 - a / .16)).toFixed(2)})` : '';
  function pop(e, t, t0, x, y, o = {}) {
    if (t < t0) return P(e, x, y, {o: 0}); const a = t - t0, k = back(seg(a, 0, .38));
    P(e, x, y + 36 * (1 - clamp(k)), {s: (.7 + .3 * k) * (o.s || 1), o: clamp(a / .08) * (o.o === undefined ? 1 : o.o), f: glow(a) + (o.f || '')});
  }
  function decode(e, txt, t, t0, t1) {
    const p = seg(t, t0, t1), n = Math.floor(p * txt.length), fi = Math.round(t * 60), G = '01$#%&*<>/=+XZ7'; let s = txt.slice(0, n);
    for (let i = n; i < Math.min(txt.length, n + 4) && p < 1; i++) s += txt[i] === ' ' ? ' ' : G[Math.floor(hash(fi * 13 + i) * G.length)];
    e.textContent = s;
  }
  function kin(e, t, t0, t1, y) {
    if (t < t0 || t >= t1) return P(e, 0, 0, {o: 0}); const a = t - t0, k = expo(seg(a, 0, .3)), ex = seg(t, t1 - .06, t1), w = e.offsetWidth, s = Math.min(1, 1200 / w);
    P(e, CX, y, {s: s * (1.35 - .35 * k) * (1 + .02 * a), o: (a >= .07 && a < .09 ? .25 : 1) * (1 - ex), blur: (1 - k) * 8 + ex * 10, f: glow(a, 2)});
  }

  window.__init = async (data, voice, lang) => {
    D = data; V = voice; L = lang; X = TX[lang]; document.documentElement.lang = lang; dom = $$('dom');
    cb = $$('bg').getContext('2d'); cm = $$('md').getContext('2d'); cf = $$('fg').getContext('2d'); cc = $$('mic').getContext('2d');
    $.sA = scene(); $.rep = el('mono', '', $.sA); $.logo = el('logo', 'NEXORA', $.sA);
    $.sB = scene(); $.base = el('baseH', 'BASE', $.sB); $.statL = el('mono', '', $.sB); $.stat = el('stat', '', $.sB);
    $.c1 = el('chip up', X.c1(Math.round(D.vol.wow)), $.sB); $.c2 = el('chip', `<i style="background:#3d7bff"></i>${X.c2(Math.round(D.vol.d24 / 1e6))}`, $.sB);
    $.wk = X.wk.map(w => el('src', w, $.sB)); $.src = el('src', X.src, $.sB);
    $.sC = scene(); $.hC = el('head', X.hC, $.sC); $.scN = el('big', '', $.sC); $.scL = el('lbl', X.scan, $.sC); $.okN = el('big', String(D.tokens.length), $.sC); $.okN.style.color = '#3fd08f'; $.okL = el('lbl', X.onl, $.sC);
    $.ck = X.ck.map(c => el('ck', `<i></i>${c}`, $.sC));
    $.tb = scene(); $.hT = el('head', X.hC, $.tb); $.rh = el('row h', X.hd.map((h, i) => `<div${i ? '' : ' class="s"'}>${h}</div>`).join(''), $.tb);
    $.row = D.tokens.map(k => el('row', `<div class="s"><u></u>${k.sym}</div><div>${X.k(k.fdv)}</div><div>${X.k(k.liq)}</div><div class="g">${X.k(k.vol)}</div><div>${k.n || '—'}</div>`, $.tb));
    const b = X.burn(nf(D.burn.amount / 1e6, 1, L), nf(D.burn.amount / D.burn.supply * 100, 2, L)); $.burn = el('burn', `${FIRE}<div><b>${b[0]}</b><span>${b[1]}</span></div>`, $.tb); $.srcT = el('src', X.srcT, $.tb);
    $.sD = scene(); $.hD = el('head', X.hD, $.sD); $.dN = el('big bl', '', $.sD); $.dN.style.fontSize = '170px'; $.dL = el('lbl', X.dl, $.sD); $.foot = el('src', X.foot(D.days), $.sD);
    $.sW = scene(); $.hW = el('head', X.hW, $.sW); $.fW = el('src', X.fW, $.sW);
    $.wc = D.top.map((w, i) => el('wc' + (i ? '' : ' top'), `<p>${w.a}</p><div class="n">${nf(w.s, 1, L)}</div><div class="k">${X.sc}</div><div class="v">${X.win(w.wins, w.closed)}</div><div class="d">${X.wl}</div><div class="v g">${X.pv(w.pnl)}</div><div class="d">${X.pl}</div>`, $.sW));
    $.sK = scene(); $.kin = X.kin.map(([w]) => el('kin', w, $.sK));
    $.sE = scene(); $.lE = el('logo', 'NEXORA', $.sE); $.e1 = el('head', X.e1(D.tokens.length, D.wallets.length), $.sE); $.e2 = el('head', X.e2, $.sE); $.e2.style.fontSize = '74px';
    $.eC = [el('chip', '<i style="background:#3fd08f"></i>ROBINHOOD CHAIN', $.sE), el('chip', '<i style="background:#0052ff"></i>BASE', $.sE)]; $.eX = el('xh', X_ + '@nexora_Pons', $.sE); $.nfa = el('src', X.nfa, $.sE);
    $.cap = $$('cap'); $.t = $.cap.querySelector('.t'); CON = constel();
    await Promise.all(['300', '400', '600', '700', '800'].map(w => document.fonts.load(w + ' 40px BC')).concat([document.fonts.load('400 20px PM')])); await document.fonts.ready;
    $.ckW = $.ck.map(c => c.offsetWidth); if (D.tokens.some((k, i) => $.row[i].scrollWidth > 1232)) throw new Error('linha estourou');
    for (const e of dom.querySelectorAll('.src,.head,.chip,.burn')) if (e.offsetWidth > 1300) console.error('largo demais', e.offsetWidth, e.textContent);
    return true;
  };

  function constel() {
    const TP = [[1080, 420], [1420, 370], [1590, 640], [1220, 660]], toks = D.tokens.map((k, i) => ({...k, x: TP[i][0], y: TP[i][1], r: 38})), by = Object.fromEntries(toks.map(k => [k.id, k]));
    const ws = [...D.wallets].sort((a, b) => b.score - a.score).map((w, i) => ({...w, i, r: 20 + (w.score - 55) * 1.3})), un = ws.filter(w => !D.links.some(l => l[0] === w.id)); let u = 0;
    for (const w of ws) {
      const my = D.links.filter(l => l[0] === w.id).map(l => by[l[1]]);
      if (my.length) { w.tx = my.reduce((s, k) => s + k.x, 0) / my.length + Math.cos(w.i * 2.4) * 120; w.ty = my.reduce((s, k) => s + k.y, 0) / my.length + Math.sin(w.i * 2.4) * 105; }
      else { const a = -1.2 + (u++ + .5) / un.length * Math.PI * 2; w.tx = 1330 + Math.cos(a) * 470; w.ty = 535 + Math.sin(a) * 280; }
      w.x = w.tx; w.y = w.ty;
    }
    const all = [...ws, ...toks.map(k => Object.assign(k, {fx: 1})), ...toks.flatMap(k => [-60, 0, 60].map(d => ({x: k.x + d, y: k.y + k.r + 24, r: -4, fx: 1})))];
    for (let n = 0; n < 500; n++) {
      for (const w of ws) { w.x += (w.tx - w.x) * .02; w.y += (w.ty - w.y) * .02; }
      for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) { const a = all[i], b = all[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, m = a.r + b.r + (a.fx || b.fx ? 48 : 24); if (d < m) { const p = (m - d) / d * .5; if (!a.fx) { a.x -= dx * p; a.y -= dy * p; } if (!b.fx) { b.x += dx * p; b.y += dy * p; } } }
      for (const w of ws) { w.x = clamp(w.x, 930, 1840); w.y = clamp(w.y, 235, 830); }
    }
    ws.forEach((w, k) => { w.t0 = 23.75 + k * .125; }); return {ws, toks, links: D.links.map(l => [ws.find(w => w.id === l[0]), by[l[1]]])};
  }
  function ball(c, x, y, r, blue, al) {
    if (r <= .5 || al <= .01) return; c.save(); c.globalAlpha = al; let g = c.createRadialGradient(x, y, r * .7, x, y, r * 2.2); g.addColorStop(0, blue ? 'rgba(0,82,255,.45)' : 'rgba(255,214,166,.38)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r * 2.2, 0, 7); c.fill(); g = c.createRadialGradient(x - r * .35, y - r * .42, r * .05, x, y, r);
    (blue ? [[0, '#d8e5ff'], [.25, '#6b9bff'], [.7, '#1146e0'], [1, '#071d78']] : [[0, '#5d6aa8'], [.3, '#1d2550'], [1, '#060914']]).forEach(s => g.addColorStop(...s));
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.lineWidth = blue ? 1.6 : 3.4; c.strokeStyle = blue ? 'rgba(190,215,255,.85)' : '#ffd6a6'; c.stroke();
    c.globalAlpha = al * .5; c.fillStyle = '#fff'; c.beginPath(); c.ellipse(x - r * .32, y - r * .45, r * .32, r * .18, -.5, 0, 7); c.fill(); c.restore();
  }
  const kick = t => Math.exp(-((t + 1e-6) % B) / .1) * seg(t, 4, 4.1) * (1 - seg(t, 50, 51));

  function bg(t) {
    const c = cb, kk = kick(t); c.globalAlpha = 1; c.fillStyle = '#02030a'; c.fillRect(0, 0, W, H);
    let g = c.createRadialGradient(CX, 480, 0, CX, 480, 1150), a = (.34 + .12 * kk) * seg(t, 0, 1); g.addColorStop(0, `rgba(0,72,235,${a})`); g.addColorStop(.55, `rgba(8,20,90,${a * .4})`); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
    // palco: holofote na Mandy e grade no chão
    g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(140,175,255,.30)'); g.addColorStop(1, 'rgba(60,100,255,.03)'); c.fillStyle = g; c.beginPath(); c.moveTo(250, -20); c.lineTo(400, -20); c.lineTo(640, 1040); c.lineTo(10, 1040); c.fill();
    const hy = 760; c.lineWidth = 1.4;
    for (let i = -26; i <= 26; i++) { g = c.createLinearGradient(0, hy, 0, H); g.addColorStop(0, 'rgba(61,123,255,0)'); g.addColorStop(1, 'rgba(61,123,255,.26)'); c.strokeStyle = g; c.beginPath(); c.moveTo(960 + i * 8, hy); c.lineTo(960 + i * 160, H); c.stroke(); }
    for (let k = 0; k < 12; k++) { const z = (k + (t / B) % 1) / 12, y = hy + (H - hy) * Math.pow(z, 2.2); c.strokeStyle = `rgba(61,123,255,${.3 * z * (1 + .6 * kk)})`; c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
    for (let i = 0; i < 130; i++) { const x = hash(i) * W + Math.sin(t * .5 + i) * 22, y = ((hash(i + 500) * H - t * (18 + hash(i + 900) * 60)) % H + H) % H, w = .25 + .75 * Math.pow(Math.sin(t * 2.6 + i * 1.7), 2); c.fillStyle = hash(i + 2000) < .22 ? `rgba(255,214,166,${.55 * w})` : `rgba(170,200,255,${.5 * w})`; c.beginPath(); c.arc(x, y, .7 + hash(i + 1300) * 2, 0, 7); c.fill(); }
    // volume: 14 dias de verdade
    if (t >= 5.9 && t < 11) { const v = D.vol.bars, mx = Math.max(...v);
      v.forEach((q, i) => { const x = CX - 6.5 * 84 + i * 84, h = 250 * q / mx * eout(seg(t, 6 + i * .05, 6.5 + i * .05)), cur = i > 6, y = 852; if (h < 1) return; const l = c.createLinearGradient(0, y - h, 0, y); l.addColorStop(0, cur ? '#8cb4ff' : 'rgba(91,141,255,.5)'); l.addColorStop(1, cur ? 'rgba(0,82,255,.85)' : 'rgba(61,123,255,.15)'); c.fillStyle = l; c.fillRect(x - 29, y - h, 58, h); if (cur) { c.fillStyle = `rgba(220,232,255,${.6 + .4 * kk})`; c.fillRect(x - 29, y - h, 58, 3); } }); }
    // filtro: um ponto por token analisado; os da lista viram os tokens
    if (t >= 11.2 && t < 16.5) { const n = D.scanned, cols = 20, rows = Math.ceil(n / cols), xs = 1000 + 820 * eio(seg(t, 11.7, 13.4)), pick = [47, 108, 171, 214], dim = 1 - .75 * seg(t, 13.6, 14);
      for (let i = 0; i < n; i++) { const x = 1100 + (i % cols) * 38, y = 250 + Math.floor(i / cols) * (400 / (rows - 1)), ok = pick.indexOf(i), d = (xs - x) / 760, f = d > 0 ? Math.max(0, 1 - d / .06) : 0; c.globalAlpha = seg(t, 11.2 + i * .001, 11.4 + i * .001) * (ok < 0 ? dim : t > CARD[ok] ? 0 : 1);
        c.fillStyle = d <= 0 ? 'rgba(130,150,215,.45)' : ok >= 0 ? '#3fd08f' : `rgba(255,${93 + 150 * f},${108 + 130 * f},${.55 + .45 * f})`; c.beginPath(); c.arc(x, y, d > 0 && ok >= 0 ? 10 : 6 + 3 * f, 0, 7); c.fill();
        if (ok >= 0 && t >= CARD[ok] - .25) { const k = eio(seg(t, CARD[ok] - .25, CARD[ok] + .2)), tx = 1090 + ok * 226, r = 10 + 58 * back(k); c.globalAlpha = 1; ball(c, x + (tx - x) * k, y + (450 - y) * k, r, false, 1); c.globalAlpha = seg(t, CARD[ok] + .1, CARD[ok] + .3); c.fillStyle = '#fff'; c.font = '800 39px BC'; c.textAlign = 'center'; c.fillText(D.tokens[ok].sym, tx, 580); } }
      c.globalAlpha = xs < 1815 && t > 11.7 ? 1 : 0; const l = c.createLinearGradient(xs - 60, 0, xs + 4, 0); l.addColorStop(0, 'rgba(61,123,255,0)'); l.addColorStop(1, 'rgba(180,210,255,.95)'); c.fillStyle = l; c.fillRect(xs - 60, 220, 64, 460); c.globalAlpha = 1; }
    // carteiras da Base ligadas aos tokens que negociaram
    if (t >= 23 && t < 31) { const fy = w => w.y + Math.sin(t * 1.4 + w.i * 1.3) * 4;
      for (const [w, k] of CON.links) { const p = eout(seg(t, w.t0 + .3, w.t0 + .8)); if (p <= 0) continue; const y = fy(w), l = c.createLinearGradient(w.x, y, k.x, k.y); l.addColorStop(0, 'rgba(110,160,255,.8)'); l.addColorStop(1, 'rgba(255,214,166,.85)'); c.strokeStyle = l; c.lineWidth = 2.4; c.beginPath(); c.moveTo(w.x, y); c.lineTo(w.x + (k.x - w.x) * p, y + (k.y - y) * p); c.stroke(); if (p >= 1) { const q = (t * .8 + w.i * .37) % 1; c.fillStyle = '#e6f0ff'; c.beginPath(); c.arc(w.x + (k.x - w.x) * q, y + (k.y - y) * q, 3.5, 0, 7); c.fill(); } }
      for (const k of CON.toks) { ball(c, k.x, k.y, k.r * Math.max(0, back(seg(t, 23.2, 23.6))), false, 1); }
      for (const w of CON.ws) { const k = back(seg(t, w.t0, w.t0 + .32)); if (k <= 0) continue; const big = t > 28.2 ? 1 + .12 * Math.max(0, Math.sin((t - 28.2) * 3 - w.i * .4)) : 1; ball(c, w.x, fy(w), w.r * k * big, true, clamp(k * 3)); if (t > 28.4) { c.globalAlpha = seg(t, 28.4 + w.i * .06, 28.6 + w.i * .06); c.fillStyle = '#fff'; c.font = `800 ${Math.round(w.r * .78)}px BC`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(Math.round(w.score), w.x, fy(w) + 1); c.textBaseline = 'alphabetic'; c.globalAlpha = 1; } }
      c.globalAlpha = seg(t, 23.5, 23.8); c.textAlign = 'center'; c.font = '700 32px BC'; c.lineWidth = 7; c.strokeStyle = 'rgba(2,3,10,.85)'; c.fillStyle = '#ffd6a6'; for (const k of CON.toks) { c.strokeText(k.sym, k.x, k.y + k.r + 34); c.fillText(k.sym, k.x, k.y + k.r + 34); } c.globalAlpha = 1; }
    if (t >= 44.5) { c.save(); c.translate(CX, 330); c.strokeStyle = 'rgba(255,214,166,.3)'; c.lineWidth = 2; c.rotate(t * .3); c.setLineDash([2, 14]); c.beginPath(); c.arc(0, 0, 420, 0, 7); c.stroke(); c.rotate(-t * .6); c.strokeStyle = 'rgba(61,123,255,.45)'; c.lineWidth = 3; c.setLineDash([120, 40, 10, 40]); c.beginPath(); c.arc(0, 0, 470, 0, 7); c.stroke(); c.restore(); }
  }

  const cache = new Map();
  const img = (p, i) => { const u = `frames/${p}/${String(i + 1).padStart(3, '0')}.webp`; if (!cache.has(u)) { if (cache.size > 24) cache.delete(cache.keys().next().value); const im = new Image(); im.src = u; cache.set(u, im.decode().then(() => im)); } return cache.get(u); };
  async function mandy(t, env) {
    const c = cm; c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, W, H); let i = POSES.length - 1; while (POSES[i][0] > t) i--;
    const f = (q, tt) => img(q[1], Math.floor(tt * 30 + 1e-4) % q[2]), cur = await f(POSES[i], t - POSES[i][0]), a = t - POSES[i][0];
    const enter = eout(seg(t, .15, .7)), z = 1.22 - .29 * eio(seg(t, 3.7, 4.25)), fx = 340, top = 28 + 16 * Math.sin(t * .8) * .2, w = 732 * z, h = 1100 * z, x = fx - 361 * z - 260 * (1 - enter), y = top;
    // aro de luz no chão que responde à voz
    const gy = 1052; c.save(); c.translate(fx, gy); c.scale(1, .17); for (const [r, al] of [[210, .5], [270 + 70 * env, .25 + .5 * env], [340 + 130 * env, .4 * env]]) { c.strokeStyle = `rgba(91,141,255,${al * enter})`; c.lineWidth = 7; c.beginPath(); c.arc(0, 0, r, 0, 7); c.stroke(); } c.fillStyle = `rgba(0,3,14,${.6 * enter})`; c.beginPath(); c.arc(0, 0, 200, 0, 7); c.fill(); c.restore();
    c.shadowColor = `rgba(61,123,255,${.55 + .35 * env})`; c.shadowBlur = 34 + 26 * env; c.globalAlpha = enter;
    if (i && a < .2) { const o = await f(POSES[i - 1], t - POSES[i - 1][0]); c.globalAlpha = 1 - seg(a, .1, .2); c.drawImage(o, x, y, w, h); c.globalAlpha = seg(a, 0, .1); }
    c.drawImage(cur, x, y, w, h); c.shadowBlur = 0; c.globalAlpha = 1;
    // falha digital na troca de pose
    if (i && a < .15) for (let k = 0; k < 9; k++) { const s = Math.floor(t * 60) * 17 + k, yy = hash(s) * 1000, hh = 8 + hash(s + 5) * 34, dx = (hash(s + 9) - .5) * 80 * (1 - a / .15); c.drawImage($$('md'), 0, yy, 760, hh, dx, yy, 760, hh); }
    g = c.createLinearGradient(0, 990, 0, H); if (z > .95) { g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,1)'); c.globalCompositeOperation = 'destination-out'; c.fillStyle = g; c.fillRect(0, 990, W, 90); }
  }
  let g;
  function caption(t, env) {
    let q = V.cues.findIndex((x, i) => t >= x.t0 - .05 && t < Math.min(x.t1 + .9, i + 1 < V.cues.length ? V.cues[i + 1].t0 - .05 : 99)); const o = q < 0 ? 0 : seg(t, V.cues[q].t0 - .05, V.cues[q].t0 + .08);
    $.cap.style.opacity = o; if (q < 0) return; const w = V.cues[q].words;
    if ($.t.__q !== q) { $.t.innerHTML = w.map(x => `<s>${x[0]}</s>`).join(' '); $.t.__q = q; $.t.style.fontSize = '45px'; const n = $.t.scrollWidth, m = 1240 - 60 - 22 - $.cap.querySelector('.m').offsetWidth; if (n > m) $.t.style.fontSize = Math.floor(45 * m / n) + 'px'; }
    [...$.t.children].forEach((s, i) => { s.className = t >= w[i][1] ? (i + 1 < w.length ? t < w[i + 1][1] : t < V.cues[q].t1) ? 'now' : 'on' : ''; });
    cc.clearRect(0, 0, 74, 44); for (let i = 0; i < 7; i++) { const h = 5 + 37 * env * (.45 + .55 * Math.abs(Math.sin(t * 19 + i * 1.9))); cc.fillStyle = '#8fb4ff'; cc.fillRect(i * 10.5, 22 - h / 2, 6, h); }
  }

  window.__frame = async t => {
    const env = V.env[Math.min(V.env.length - 1, Math.round(t * 60))] || 0, kk = kick(t); let sx = 0, sy = 0, fl = 0;
    for (const [q, A] of SH) if (t >= q && t < q + .5) { const a = t - q, d = A * Math.exp(-a / .09); sx += d * Math.sin(a * 97); sy += d * Math.cos(a * 83); }
    for (const [q, a] of FL) if (t >= q) fl += a * Math.exp(-(t - q) / .07);
    $$('st').style.transform = `translate(${sx.toFixed(2)}px,${sy.toFixed(2)}px) scale(${(1.004 + .004 * kk).toFixed(4)})`; $$('fl').style.opacity = clamp(fl).toFixed(3); $$('bk').style.opacity = Math.max(1 - seg(t, 0, .25), eio(seg(t, 50.8, END))).toFixed(3);
    bg(t); await mandy(t, env); caption(t, env);
    const on = (s, a, b) => { const v = t >= a && t < b; s.style.display = v ? '' : 'none'; return v; };
    const c = cf; c.clearRect(0, 0, W, H); for (const q of CUTS) { const p = seg(t, q, q + .7); if (p > 0 && p < 1) { c.strokeStyle = `rgba(120,165,255,${(1 - p) * .6})`; c.lineWidth = 2 + 16 * (1 - p); c.beginPath(); c.arc(CX, 480, 1100 * expo(p), 0, 7); c.stroke(); } }
    const head = (e, t0, y = 118) => P(e, CX, y - 60 * (1 - expo(seg(t, t0, t0 + .35))), {o: seg(t, t0, t0 + .1), f: glow(t - t0)});
    if (on($.sA, 0, 4)) {
      decode($.rep, X.rep, t, .9, 1.5); P($.rep, CX, 330, {o: seg(t, .85, .95)}); const z = ein(seg(t, 3.7, 4)), q = 1 - seg(t, .5, .8), r = eout(seg(t, .5, .85));
      $.logo.style.clipPath = `inset(${50 - 50 * r}% -20%)`; P($.logo, CX + (hash(Math.round(t * 60)) * 2 - 1) * 24 * q, 480, {o: t >= .5 ? 1 - z : 0, s: 1 + 1.2 * z, blur: 20 * z});
    }
    if (on($.sB, 4, 11)) {
      const a = t - 4, k = expo(seg(a, 0, .32)), m = eio(seg(t, 5.2, 5.6)); P($.base, CX, 440 - 330 * m, {s: (1.8 - .8 * k) * (1 - .64 * m), blur: (1 - k) * 14, f: `brightness(${(1 + 2.4 * Math.max(0, 1 - a / .16)).toFixed(2)}) drop-shadow(0 0 ${40 + 30 * kk}px rgba(0,82,255,.75))`});
      decode($.statL, X.statL, t, 5.5, 6); P($.statL, CX, 222, {o: seg(t, 5.45, 5.55)}); $.stat.textContent = X.stat(D.vol.d7 / 1e9 * expo(seg(t, 5.5, 6.6))); P($.stat, CX, 362, {o: seg(t, 5.5, 5.6), s: 1.2 - .2 * expo(seg(t, 5.5, 5.9)) + .02 * kk, f: glow(t - 5.5, 2)});
      const g2 = 26, w1 = $.c1.offsetWidth, w2 = $.c2.offsetWidth, s = Math.min(1, 1240 / (w1 + w2 + g2)), x0 = CX - (w1 + w2 + g2) * s / 2; pop($.c1, t, 7, x0 + w1 * s / 2, 528, {s}); pop($.c2, t, 7.5, x0 + (w1 + g2 + w2 / 2) * s, 528, {s});
      $.wk.forEach((e, i) => P(e, CX - 6.5 * 84 + (3 + 7 * i) * 84, 878, {o: seg(t, 6.6, 6.9)})); P($.src, CX, 916, {o: seg(t, 6.8, 7.1)});
    }
    if (on($.sC, 11, 16.5)) {
      head($.hC, 11); $.scN.textContent = Math.round(D.scanned * expo(seg(t, 11.7, 13.2))); const o = 1 - seg(t, 13.7, 13.9); P($.scN, 850, 390, {o: o * seg(t, 11.2, 11.3)}); P($.scL, 850, 560, {o: o * seg(t, 11.3, 11.5)});
      P($.okN, 850, 390, {o: seg(t, 13.9, 14), s: 1.3 - .3 * expo(seg(t, 13.9, 14.3)), f: glow(t - 13.9)}); P($.okL, 850, 560, {o: seg(t, 14, 14.2)});
      const G = 20, tot = $.ckW.reduce((a, b) => a + b, 0) + G * 3, s = Math.min(1, 1250 / tot); let x = CX - tot * s / 2;
      $.ck.forEach((e, i) => { const q = 12 + i * .5, v = t >= q; e.classList.toggle('on', v); e.firstChild.textContent = v ? '✓' : ''; P(e, x + $.ckW[i] * s / 2, 790, {o: seg(t, 11.5, 11.7), s: s * (1 + .12 * (v ? Math.max(0, 1 - (t - q) / .16) : 0)), f: v ? glow(t - q) : ''}); x += ($.ckW[i] + G) * s; });
    }
    if (on($.tb, 16.5, 23)) {
      head($.hT, 16.5, 100); const bn = eio(seg(t, 19.4, 19.75)); P($.rh, CX, 205, {o: seg(t, 16.7, 16.9)});
      $.row.forEach((e, i) => { const k = expo(seg(t, ROWT[i], ROWT[i] + .35)), me = i === YBI, y = 290 + i * 117; P(e, CX + 260 * (1 - k), y, {o: seg(t, ROWT[i], ROWT[i] + .1) * (me ? 1 : 1 - .62 * bn), s: me ? 1 + .025 * bn : 1, f: glow(t - ROWT[i])}); e.style.borderColor = me && bn > .5 ? '#ff9a3d' : ''; });
      pop($.burn, t, 19.5, CX, 800); P($.srcT, CX, 912, {o: seg(t, 17.9, 18.2)});
      if (t < 19.5) P($.burn, 0, 0, {o: 0});
    }
    if (on($.sD, 23, 31)) { head($.hD, 23, 110); P($.dN, 745, 450, {o: seg(t, 23.7, 23.8), s: 1 + .05 * kk}); $.dN.textContent = CON.ws.filter(w => t >= w.t0).length; P($.dL, 745, 590, {o: seg(t, 23.8, 24)}); P($.foot, CX, 912, {o: seg(t, 26.4, 26.7)}); }
    if (on($.sW, 31, 36)) { head($.hW, 31, 110); $.wc.forEach((e, i) => pop(e, t, WCT[i], CX + (i - 1) * 416, 520 + Math.sin(t * 2 + i) * 4)); P($.fW, CX, 896, {o: seg(t, 32.2, 32.5)}); }
    if (on($.sK, 36, 44.5)) $.kin.forEach((e, i) => kin(e, t, X.kin[i][1], i + 1 < X.kin.length ? X.kin[i + 1][1] : 44.5, 480));
    if (on($.sE, 44.5, 99)) {
      P($.lE, CX, 300, {o: seg(t, 44.5, 44.6), s: 1.3 - .3 * expo(seg(t, 44.5, 44.9)), f: glow(t - 44.5, 2)}); P($.e1, CX, 480, {o: seg(t, 45, 45.1), s: 1.15 - .15 * expo(seg(t, 45, 45.3)), f: glow(t - 45)}); P($.e2, CX, 580, {o: seg(t, 45.5, 45.6), f: glow(t - 45.5)});
      const w = $.eC.map(e => e.offsetWidth); pop($.eC[0], t, 46, CX - (w[1] + 26) / 2, 700); pop($.eC[1], t, 46.25, CX + (w[0] + 26) / 2, 700); pop($.eX, t, 47, CX, 806); P($.nfa, CX, 900, {o: seg(t, 47.4, 47.7)});
    }
  };
})();
