// Vídeo "Base na NEXORA" (out/base-video): animação no estilo After Effects, sem o site, sem a Mandy e sem voz; só música
// (SYNTHWAVE do rádio do site a 120 BPM) e legendas piscando na batida. Tudo é calculado a partir do tempo t (função pura):
// __init(dados, idioma) monta a página, __frame(t) desenha o quadro. A batida k cai em 0,5·k s (a mesma grade do mix.py).
// Cenas: A 0–2 s abertura · B 2–6 s volume da Base · C 6–11 s tokens novos · D 11–17 s carteiras novas · E 17–22 s cartão final.
(() => {
  const W = 1920, H = 1080, B = .5;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
  const eout = k => 1 - Math.pow(1 - k, 3), ein = k => k * k * k, eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k);
  const back = k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
  const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const xsvg = '<svg viewBox="0 0 24 24"><path d="M18.9 2H22l-7.6 8.7L23 22h-6.6l-5.2-6.8L5.2 22H2l8.1-9.3L1.5 2h6.8l4.7 6.2zm-1.2 18h1.8L7.4 3.9H5.5z"/></svg>';
  const MON = {en: ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'], pt: ['JAN', 'FEV', 'MAR', 'ABR', 'MAI', 'JUN', 'JUL', 'AGO', 'SET', 'OUT', 'NOV', 'DEZ']};

  const TXT = {
    en: {
      newOn: 'NEW ON', kB: [['VOLUME', ''], ['IS', ''], ['ON FIRE', 'fire']],
      statLbl: 'TRADED ON BASE DEXs · LAST 7 DAYS', stat: v => `$${v.toFixed(2)}B`,
      chip1: p => `<b>+${p}%</b> VS THE WEEK BEFORE`, chip2: m => `$${m}M IN THE LAST 24H`,
      week: (a, b, m) => `${m} ${a}–${b}`, src: (d, m, y) => `SOURCE: DEFILLAMA · DEX VOLUME · LAST FULL DAY ${m} ${d}, ${y}`,
      kC: [['NEW', ''], ['BASE', 'bl'], ['TOKENS', '']], headC: 'NEW <span class="bl">BASE</span> TOKENS',
      scanLbl: 'BASE TOKENS<br>SCANNED', checks: ['LIQUIDITY', 'CONTRACT', 'REAL SELLERS', 'DEV NEVER SOLD'],
      passed: '✓ PASSED THE FILTER', onMap: n => `${n} WALLETS ON THE MAP`, tagC: 'ONLY CLEAN TOKENS MAKE THE MAP',
      kD: [['NEW', ''], ['BASE', 'bl'], ['WALLETS', '']], headD: 'NEW <span class="bl">BASE</span> WALLETS',
      dLbl: 'NEW BASE WALLETS<br>ON THE MAP', runTitle: "IN EARLY ON BASE'S BIGGEST RUNNERS", runNote: 'TOKEN RISE FROM LAUNCH TO PEAK',
      dFoot: d => `SCORED ON ${d} DAYS OF ON-CHAIN TRADES · CABALS AND BOTS FILTERED OUT`,
      liveOn: 'NOW LIVE ON', eL: ['NEW <span class="bl">BASE</span> TOKENS', 'NEW <span class="bl">BASE</span> WALLETS'],
      foot: 'NOT FINANCIAL ADVICE · NOTHING HERE IS A BUY SIGNAL',
    },
    pt: {
      newOn: 'NOVIDADE NA', kB: [['VOLUME', ''], ['NAS', ''], ['ALTURAS', 'fire']],
      statLbl: 'NEGOCIADOS NAS DEX DA BASE · ÚLTIMOS 7 DIAS', stat: v => `US$ ${v.toFixed(2).replace('.', ',')} BI`,
      chip1: p => `<b>+${p}%</b> SOBRE A SEMANA ANTERIOR`, chip2: m => `US$ ${m} MI NAS ÚLTIMAS 24 H`,
      week: (a, b, m) => `${a}–${b} ${m}`, src: (d, m, y) => `FONTE: DEFILLAMA · VOLUME DAS DEX · ÚLTIMO DIA COMPLETO ${d}/12/${y}`,
      kC: [['NOVOS', ''], ['TOKENS', ''], ['DA BASE', 'bl']], headC: 'NOVOS TOKENS <span class="bl">DA BASE</span>',
      scanLbl: 'TOKENS DA BASE<br>ANALISADOS', checks: ['LIQUIDEZ', 'CONTRATO', 'VENDEDORES REAIS', 'O DEV NUNCA VENDEU'],
      passed: '✓ PASSOU NO FILTRO', onMap: n => `${n} CARTEIRAS NO MAPA`, tagC: 'SÓ TOKEN LIMPO ENTRA NO MAPA',
      kD: [['NOVAS', ''], ['CARTEIRAS', ''], ['DA BASE', 'bl']], headD: 'NOVAS CARTEIRAS <span class="bl">DA BASE</span>',
      dLbl: 'CARTEIRAS NOVAS<br>DA BASE NO MAPA', runTitle: 'ENTRARAM CEDO NOS TOKENS QUE MAIS SUBIRAM NA BASE', runNote: 'ALTA DO TOKEN DO LANÇAMENTO AO TOPO',
      dFoot: d => `NOTA COM ${d} DIAS DE OPERAÇÕES NA BLOCKCHAIN · SEM CABALAS E SEM ROBÔS`,
      liveOn: 'AGORA NA', eL: ['NOVOS TOKENS <span class="bl">DA BASE</span>', 'NOVAS CARTEIRAS <span class="bl">DA BASE</span>'],
      foot: 'NÃO É RECOMENDAÇÃO DE INVESTIMENTO · NADA AQUI É SINAL DE COMPRA',
    },
  };

  // ---------------------------------------------------------------- tempos (s)
  const T = {
    kB: [2.5, 3.0, 3.5], kBend: 4.0, kC: [6.0, 6.5, 7.0], kCend: 7.5, kD: [11.0, 11.5, 12.0], kDend: 12.5,
    checks: [7.75, 8.0, 8.25, 8.5], cards: [9.0, 9.25, 9.5, 9.75], tagC: 10.0,
    runs: [15.0, 15.5, 16.0], end: 22,
  };
  const FLASH = [[2.0, .62], [6.0, .45], [11.0, .45], [17.0, .55], ...T.kB.map(t => [t, .13]), ...T.kC.slice(1).map(t => [t, .13]),
    ...T.kD.slice(1).map(t => [t, .13]), ...T.cards.map(t => [t, .08]), [17.5, .1], [18.0, .1]];
  const SHAKE = [[2.0, 16], [6.0, 8], [11.0, 9], [17.0, 10], ...T.cards.map(t => [t, 3.5]), [12.5, 4]];
  const RINGS = [[2.0, 960, 540, '61,123,255', 1250, .8], [2.08, 960, 540, '255,214,166', 900, .7], [6.0, 960, 560, '61,123,255', 900, .55],
    [11.0, 960, 560, '61,123,255', 900, .55], [17.0, 960, 450, '255,214,166', 1150, .8], [17.08, 960, 450, '61,123,255', 900, .7],
    ...T.cards.map((t, i) => [t, 960 + (i - 1.5) * 410, 470, '255,214,166', 260, .45])];

  let D, X, LANG, dom, cb, cf, CON;
  const $ = {};
  const el = (cls, html, parent) => { const d = document.createElement('div'); d.className = 'e ' + cls; d.innerHTML = html; (parent || dom).appendChild(d); return d; };
  const scene = () => { const d = document.createElement('div'); d.className = 'sc'; dom.appendChild(d); return d; };

  // posiciona pelo centro; o = {s, o, blur, f (filtro extra), r}
  function P(e, x, y, o = {}) {
    const op = o.o === undefined ? 1 : o.o;
    if (op <= .002) { if (e.__v !== 0) { e.style.opacity = 0; e.__v = 0; } return; }
    e.__v = 1; e.style.opacity = op.toFixed(3);
    e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-50%) scale(${(o.s === undefined ? 1 : o.s).toFixed(4)})${o.r ? ` rotate(${o.r.toFixed(2)}deg)` : ''}`;
    const f = (o.blur > .05 ? `blur(${o.blur.toFixed(1)}px) ` : '') + (o.f || '');
    e.style.filter = f || 'none';
  }
  // palavra grande que entra na batida: pisca branco, encolhe com rastro, uma piscada de 1 quadro e sai cortando no próximo tempo
  function kin(e, t, t0, t1, x, y, size = 1) {
    if (t < t0 || t >= t1) return P(e, 0, 0, {o: 0});
    const a = t - t0, k = expo(seg(a, 0, .3)), fl = Math.max(0, 1 - a / .14), ex = seg(t, t1 - .06, t1);
    const dip = a >= .07 && a < .09 ? .22 : 1;
    const ch = (16 * fl).toFixed(1), clip = e.classList.contains('fire');
    let f = fl > .01 ? `brightness(${(1 + 2.2 * fl).toFixed(2)})` : '';
    if (clip) {  // texto com gradiente (background-clip): sombra de texto cobriria o gradiente, então vai como drop-shadow
      e.style.textShadow = 'none';
      f += fl > .01 ? ` drop-shadow(-${ch}px 0 rgba(255,40,100,${(.8 * fl).toFixed(2)})) drop-shadow(${ch}px 0 rgba(40,210,255,${(.8 * fl).toFixed(2)}))` : '';
      f += ' drop-shadow(0 0 40px rgba(255,120,40,.55))';
    } else e.style.textShadow = fl > .01 ? `-${ch}px 0 rgba(255,40,100,${(.85 * fl).toFixed(2)}),${ch}px 0 rgba(40,210,255,${(.85 * fl).toFixed(2)}),0 0 60px rgba(61,123,255,.55)` : '0 0 60px rgba(61,123,255,.45)';
    P(e, x, y, {s: size * (1.38 - .38 * k) * (1 + .035 * a) * (1 + .3 * ex), o: dip * (1 - ex), blur: (1 - k) * 9 + ex * 12, f});
  }
  // texto que se decodifica letra a letra (letras trocando) entre t0 e t1
  function decode(e, txt, t, t0, t1) {
    const p = seg(t, t0, t1), n = Math.floor(p * txt.length), fi = Math.round(t * 60), G = '01$#%&*<>/=+XZ7';
    let s = txt.slice(0, n);
    for (let i = n; i < Math.min(txt.length, n + 4) && p < 1; i++) s += txt[i] === ' ' ? ' ' : G[Math.floor(hash(fi * 13 + i) * G.length)];
    if (e.__t !== s) { e.textContent = s; e.__t = s; }
  }
  // pop com mola (cartões, selos): sobe, cresce com "back" e brilha no começo
  function pop(e, t, t0, x, y, o = {}) {
    if (t < t0) return P(e, x, y, {o: 0});
    const a = t - t0, k = back(seg(a, 0, o.d || .38)), fl = Math.max(0, 1 - a / .16);
    P(e, x, y + (o.dy === undefined ? 40 : o.dy) * (1 - clamp(k)), {s: (o.s0 === undefined ? .7 : o.s0) + (1 - (o.s0 === undefined ? .7 : o.s0)) * k, o: clamp(a / .08) * (o.o === undefined ? 1 : o.o), f: fl > .01 ? `brightness(${(1 + 1.6 * fl).toFixed(2)})` : ''});
  }

  window.__init = (data, lang) => {
    D = data; LANG = lang; X = TXT[lang];
    document.documentElement.lang = lang;
    dom = document.getElementById('dom'); cb = document.getElementById('bg').getContext('2d'); cf = document.getElementById('fg').getContext('2d');
    // A
    $.sA = scene(); $.newOn = el('mono', '', $.sA); $.logoA = el('logo', 'NEXORA', $.sA);
    // B
    $.sB = scene(); $.baseH = el('baseH', 'BASE', $.sB);
    $.kB = X.kB.map(([w, c]) => el('kw ' + c, w, $.sB));
    $.statLbl = el('mono', '', $.sB); $.stat = el('stat', '', $.sB);
    const v = D.vol; $.chip1 = el('chip up', X.chip1(Math.round(v.wow)), $.sB); $.chip2 = el('chip', `<i style="background:#3d7bff"></i>${X.chip2(Math.round(v.d24 / 1e6))}`, $.sB);
    const last = new Date(v.day + 'T00:00:00Z'), day = n => { const d = new Date(last.getTime() - n * 864e5); return [d.getUTCDate(), MON[lang][d.getUTCMonth()]]; };
    const [a0, m0] = day(13), [b0] = day(7), [a1] = day(6), [b1, m1] = day(0);
    $.wk0 = el('blbl', X.week(a0, b0, m0), $.sB); $.wk1 = el('blbl', X.week(a1, b1, m1), $.sB);
    $.src = el('src', X.src(last.getUTCDate(), MON[lang][last.getUTCMonth()], last.getUTCFullYear()), $.sB);
    // C
    $.sC = scene(); $.kC = X.kC.map(([w, c]) => el('kw ' + c, w, $.sC)); $.headC = el('head', X.headC, $.sC);
    $.scanN = el('big', '0', $.sC); $.scanLbl = el('lbl', X.scanLbl, $.sC);
    $.checks = X.checks.map(c => el('ck', `<i></i>${c}`, $.sC));
    $.cards = D.tokens.map(tk => el('card', `<div class="sp"></div><div class="sy">${tk.sym}</div><div class="nt">BASE</div><div class="ok">${X.passed}</div><div class="wn">${X.onMap(tk.n)}</div>`, $.sC));
    $.tagC = el('tag', X.tagC, $.sC);
    // D
    $.sD = scene(); $.kD = X.kD.map(([w, c]) => el('kw ' + c, w, $.sD)); $.headD = el('head', X.headD, $.sD);
    $.dN = el('big bl', '0', $.sD); $.dLbl = el('lbl', X.dLbl, $.sD); $.runTitle = el('mono', X.runTitle, $.sD);
    $.runs = D.runners.slice(0, 3).map(r => el('run', `<b>${r.sym}</b><em>↑${Math.round(r.x)}×</em>`, $.sD));
    $.runNote = el('src', X.runNote, $.sD); $.dFoot = el('src', X.dFoot(D.days), $.sD);
    // E
    $.sE = scene(); $.liveOn = el('mono', '', $.sE); $.logoE = el('logo', 'NEXORA', $.sE);
    $.eL = X.eL.map(h => el('eline', h, $.sE));
    $.eC = [el('chip', '<i style="background:#3fd08f"></i>ROBINHOOD CHAIN', $.sE), el('chip', '<i style="background:#0052ff"></i>BASE', $.sE)];
    $.eX = el('xh', `${xsvg}@nexora_Pons`, $.sE); $.foot = el('src', X.foot, $.sE);
    $.fl = document.getElementById('fl'); $.bk = document.getElementById('bk'); $.st = document.getElementById('st');
    $.runTitle.style.fontSize = lang === 'pt' ? '24px' : '27px';
    if (lang === 'pt') $.stat.style.fontSize = '250px';
    CON = constellation();
    return document.fonts.ready.then(() => { $.eCw = $.eC.map(c => c.offsetWidth); $.runW = $.runs.map(r => r.offsetWidth); $.ckW = $.checks.map(c => { c.classList.add('on'); const w = c.offsetWidth; c.classList.remove('on'); return w; }); return true; });
  };

  // ---------------------------------------------------------------- constelação das carteiras da Base (posições fixas, relaxadas uma vez)
  function constellation() {
    const C0 = [1340, 480], TP = [[1160, 395], [1475, 350], [1235, 615], [1545, 585]];
    const toks = D.tokens.map((tk, i) => ({id: tk.id, sym: tk.sym, x: TP[i][0], y: TP[i][1], r: 34}));
    const tix = Object.fromEntries(toks.map((t, i) => [t.id, i]));
    const ws = [...D.wallets].sort((a, b) => b.score - a.score).map((w, i) => ({id: w.id, s: w.score, r: 21 + (w.score - 55) * 1.25, i}));
    const links = D.links.filter(([a, b]) => b in tix);
    let u = 0; const unl = ws.filter(w => !links.some(([a]) => a === w.id)).length;
    for (const w of ws) {
      const my = links.filter(([a]) => a === w.id).map(([, b]) => toks[tix[b]]);
      if (my.length) {
        const cx = my.reduce((s, t) => s + t.x, 0) / my.length, cy = my.reduce((s, t) => s + t.y, 0) / my.length, ang = w.i * 2.399;
        w.tx = cx + Math.cos(ang) * 105; w.ty = cy + Math.sin(ang) * 95;
      } else {
        const ang = -Math.PI * .5 + (u + .5) / unl * Math.PI * 2; u++;
        w.tx = C0[0] + Math.cos(ang) * 440; w.ty = C0[1] + Math.sin(ang) * 262;
      }
      w.x = w.tx; w.y = w.ty;
    }
    const all = [...ws, ...toks.map(t => ({...t, fixed: 1}))];
    for (let it = 0; it < 400; it++) {
      for (const w of ws) { w.x += (w.tx - w.x) * .02; w.y += (w.ty - w.y) * .02; }
      for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
        const a = all[i], b = all[j], dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 1, m = a.r + b.r + 26;
        if (d < m) { const p = (m - d) / d * .5; if (!a.fixed) { a.x -= dx * p; a.y -= dy * p; } if (!b.fixed) { b.x += dx * p; b.y += dy * p; } }
      }
      for (const w of ws) { w.x = clamp(w.x, 840, 1850); w.y = clamp(w.y, 232, 752); }
    }
    ws.forEach((w, k) => { w.t0 = 12.5 + k * .11; });
    return {ws, toks, links: links.map(([a, b]) => [ws.find(w => w.id === a), toks[tix[b]]])};
  }

  // ---------------------------------------------------------------- canvas
  function sphere(c, x, y, r, kind, al) {
    if (r <= .5 || al <= .01) return;
    c.save(); c.globalAlpha = al;
    const blue = kind === 'w';
    let g = c.createRadialGradient(x, y, r * .7, x, y, r * 2.3);
    g.addColorStop(0, blue ? 'rgba(0,82,255,.42)' : 'rgba(255,214,166,.38)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r * 2.3, 0, 7); c.fill();
    g = c.createRadialGradient(x - r * .35, y - r * .42, r * .05, x, y, r);
    if (blue) { g.addColorStop(0, '#d8e5ff'); g.addColorStop(.25, '#6b9bff'); g.addColorStop(.7, '#1146e0'); g.addColorStop(1, '#071d78'); }
    else { g.addColorStop(0, '#5d6aa8'); g.addColorStop(.3, '#1d2550'); g.addColorStop(1, '#060914'); }
    c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
    c.lineWidth = blue ? 1.6 : 3.4; c.strokeStyle = blue ? 'rgba(190,215,255,.85)' : '#ffd6a6'; c.stroke();
    c.globalAlpha = al * .55; c.fillStyle = '#fff'; c.beginPath(); c.ellipse(x - r * .32, y - r * .45, r * .32, r * .18, -.5, 0, 7); c.fill();
    c.restore();
  }

  function drawBG(t, sh) {
    const c = cb; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H); c.fillStyle = '#02030a'; c.fillRect(0, 0, W, H);
    const kick = Math.exp(-((t + 1e-6) % B) / .1) * seg(t, 1.9, 2.1) * (1 - seg(t, 21, 21.6));
    const baseAmt = eio(seg(t, 1.8, 2.2)) * (1 - eio(seg(t, 16.8, 17.3)));
    // brilho central
    let g = c.createRadialGradient(960, 520, 0, 960, 520, 1150);
    const ia = (.3 + .13 * kick) * seg(t, 0, 1.2);
    g.addColorStop(0, `rgba(${Math.round(40 - 40 * baseAmt)},${Math.round(60 + 22 * baseAmt)},${Math.round(170 + 85 * baseAmt)},${ia.toFixed(3)})`);
    g.addColorStop(.55, `rgba(10,20,80,${(ia * .35).toFixed(3)})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = g; c.fillRect(0, 0, W, H);
    // chão em grade (anda um quadrado por batida)
    const ga = (.45 + .25 * baseAmt) * seg(t, .2, 1.4) * (1 - seg(t, 21.2, 22));
    if (ga > .01) {
      const hy = 660, vx = 960; c.lineWidth = 1.4;
      for (let i = -26; i <= 26; i++) {
        const xb = vx + i * 150, xh = vx + i * 7;
        const lg = c.createLinearGradient(xh, hy, xb, H); lg.addColorStop(0, 'rgba(61,123,255,0)'); lg.addColorStop(1, `rgba(61,123,255,${(.32 * ga).toFixed(3)})`);
        c.strokeStyle = lg; c.beginPath(); c.moveTo(xh, hy); c.lineTo(xb, H); c.stroke();
      }
      const sp = (t / B) % 1;
      for (let k = 0; k < 16; k++) {
        const z = (k + sp) / 16, y = hy + (H - hy) * Math.pow(z, 2.3);
        c.strokeStyle = `rgba(61,123,255,${(.38 * z * ga * (1 + .6 * kick)).toFixed(3)})`; c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke();
      }
      const hg = c.createLinearGradient(0, 0, W, 0); hg.addColorStop(0, 'rgba(61,123,255,0)'); hg.addColorStop(.5, `rgba(120,160,255,${(.55 * ga).toFixed(3)})`); hg.addColorStop(1, 'rgba(61,123,255,0)');
      c.fillStyle = hg; c.fillRect(0, hy - 1, W, 2);
    }
    // partículas
    const pa = seg(t, 0, 1) * (1 - seg(t, 21, 22));
    for (let i = 0; i < 170; i++) {
      const sp = 18 + hash(i + 900) * 70, x = hash(i) * W + Math.sin(t * .5 + i) * 22, y = ((hash(i + 500) * H - t * sp) % H + H) % H;
      const tw = .25 + .75 * Math.pow(Math.sin(t * 2.6 + i * 1.7), 2), r = .7 + hash(i + 1300) * 2.1, gold = hash(i + 2000) < .22;
      c.fillStyle = gold ? `rgba(255,214,166,${(.6 * tw * pa).toFixed(3)})` : `rgba(170,200,255,${(.55 * tw * pa).toFixed(3)})`;
      c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
    }
    // A: linha de luz que abre a logo
    if (t < 2.05) {
      const w = 960 * expo(seg(t, 0, .5)), sp = 118 * eout(seg(t, 1.0, 1.35)), la = 1 - seg(t, 1.55, 1.95);
      for (const dy of sp > .5 ? [-sp, sp] : [0]) {
        const lg = c.createLinearGradient(960 - w, 0, 960 + w, 0); lg.addColorStop(0, 'rgba(120,160,255,0)'); lg.addColorStop(.5, `rgba(235,242,255,${la})`); lg.addColorStop(1, 'rgba(120,160,255,0)');
        c.fillStyle = lg; c.fillRect(960 - w, 540 + dy - 1.5, 2 * w, 3);
        c.fillStyle = `rgba(120,160,255,${(.25 * la).toFixed(3)})`; c.fillRect(960 - w * .7, 540 + dy - 10, 1.4 * w, 20);
      }
    }
    // B: barras do volume diário (dados da DefiLlama), a semana atual acesa
    const wB = whipB(t);
    if (t >= 4 && t < 6.05) {
      const vals = D.vol.bars, mx = Math.max(...vals), n = vals.length, slot = 86;
      for (let i = 0; i < n; i++) {
        const x = 960 - (n - 1) / 2 * slot + i * slot + wB, k = eout(seg(t, 4.0 + i * .035, 4.5 + i * .035)), h = 200 * vals[i] / mx * k;
        if (h < 1) continue;
        const cur = i >= n - 7, y0 = 965;
        const lg = c.createLinearGradient(0, y0 - h, 0, y0);
        if (cur) { lg.addColorStop(0, `rgba(140,180,255,${.95})`); lg.addColorStop(1, 'rgba(0,82,255,.85)'); }
        else { lg.addColorStop(0, 'rgba(61,123,255,.38)'); lg.addColorStop(1, 'rgba(61,123,255,.12)'); }
        c.fillStyle = lg; c.fillRect(x - 28, y0 - h, 56, h);
        if (cur) { c.fillStyle = `rgba(200,220,255,${(.6 + .4 * kick).toFixed(3)})`; c.fillRect(x - 28, y0 - h, 56, 3); }
      }
    }
    // C: grade de 260 tokens sendo analisados; a linha passa, quase todos ficam vermelhos, os que passaram ficam verdes
    if (t >= 7.4 && t < 9.1) {
      const al = seg(t, 7.4, 7.6) * (1 - seg(t, 8.8, 9.05)), xs = 960 + 760 * eio(seg(t, 7.6, 8.55)), cols = 20, rows = Math.ceil(D.scanned / cols);
      const ok = new Set(); for (let k = 0; ok.size < D.passed; k++) ok.add(Math.floor(hash(k * 7.3 + 1) * D.scanned));
      for (let i = 0; i < D.scanned; i++) {
        const cx = 1000 + (i % cols) * 34.5, cy = 340 + Math.floor(i / cols) * (370 / (rows - 1)), dt = (xs - cx) / 760;
        let col = 'rgba(120,140,200,.35)', r = 6;
        if (dt > 0) { const f = Math.max(0, 1 - dt / .05); col = ok.has(i) ? `rgba(63,208,143,1)` : `rgba(255,${Math.round(93 + 160 * f)},${Math.round(108 + 140 * f)},${(.55 + .45 * f).toFixed(2)})`; r = ok.has(i) ? 8.5 : 6 + 3 * f; }
        c.globalAlpha = al; c.fillStyle = col; c.beginPath(); c.arc(cx, cy, r, 0, 7); c.fill();
        if (dt > 0 && ok.has(i)) { c.globalAlpha = al * .35; c.beginPath(); c.arc(cx, cy, 16, 0, 7); c.fill(); }
      }
      c.globalAlpha = al * (xs < 1720 ? 1 : 1 - seg(xs, 1720, 1760));
      const lg = c.createLinearGradient(xs - 60, 0, xs + 4, 0); lg.addColorStop(0, 'rgba(61,123,255,0)'); lg.addColorStop(1, 'rgba(160,200,255,.9)');
      c.fillStyle = lg; c.fillRect(xs - 60, 315, 64, 420); c.globalAlpha = 1;
    }
    // D: constelação
    if (t >= 12.4 && t < 17.1) {
      const al = 1 - seg(t, 16.75, 17.0), zs = 1 - .35 * ein(seg(t, 16.75, 17.0));
      c.save(); c.translate(960, 540); c.scale(zs, zs); c.translate(-960, -540);
      const fy = (w, k) => w.y + Math.sin(t * 1.4 + k * 1.3) * 4;
      for (const [w, tk] of CON.links) {
        const p = eout(seg(t, Math.max(w.t0, 13.0), Math.max(w.t0, 13.0) + .4)); if (p <= 0) continue;
        const wy = fy(w, w.i), x1 = w.x + (tk.x - w.x) * p, y1 = wy + (tk.y - wy) * p;
        const lg = c.createLinearGradient(w.x, wy, tk.x, tk.y); lg.addColorStop(0, 'rgba(110,160,255,.75)'); lg.addColorStop(1, 'rgba(255,214,166,.8)');
        c.globalAlpha = al; c.strokeStyle = lg; c.lineWidth = 2.2; c.beginPath(); c.moveTo(w.x, wy); c.lineTo(x1, y1); c.stroke();
        if (p >= 1) { const q = ((t * .9 + w.i * .37) % 1); c.fillStyle = 'rgba(230,240,255,.95)'; c.beginPath(); c.arc(w.x + (tk.x - w.x) * q, wy + (tk.y - wy) * q, 3, 0, 7); c.fill(); }
      }
      for (const tk of CON.toks) {
        const k = back(seg(t, 12.55, 12.95)); sphere(c, tk.x, tk.y, tk.r * Math.max(0, k), 't', al * clamp(k * 3));
        c.globalAlpha = al * seg(t, 12.8, 13.1); c.fillStyle = '#ffd6a6'; c.font = '700 30px BC'; c.textAlign = 'center'; c.fillText(tk.sym, tk.x, tk.y + tk.r + 38); c.globalAlpha = 1;
      }
      for (const w of CON.ws) {
        const k = back(seg(t, w.t0, w.t0 + .32)); if (k <= 0) continue;
        sphere(c, w.x, fy(w, w.i), w.r * k * (1 + .05 * kick), 'w', al * clamp(k * 3));
      }
      c.restore();
    }
    // E: anel girando atrás da logo
    if (t >= 17) {
      const al = seg(t, 17, 17.4) * (1 - seg(t, 21, 22));
      c.save(); c.translate(960, 455); c.rotate(t * .35);
      c.strokeStyle = `rgba(255,214,166,${(.35 * al).toFixed(3)})`; c.lineWidth = 2; c.setLineDash([2, 14]); c.beginPath(); c.arc(0, 0, 420, 0, 7); c.stroke();
      c.rotate(-t * .7); c.strokeStyle = `rgba(61,123,255,${(.5 * al).toFixed(3)})`; c.setLineDash([120, 40, 10, 40]); c.lineWidth = 3; c.beginPath(); c.arc(0, 0, 470, 0, 7); c.stroke();
      c.restore(); c.setLineDash([]);
    }
  }

  function drawFG(t) {
    const c = cf; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, W, H);
    for (const [t0, x, y, col, R, a] of RINGS) {
      const p = seg(t, t0, t0 + .7); if (p <= 0 || p >= 1) continue;
      c.strokeStyle = `rgba(${col},${((1 - p) * a).toFixed(3)})`; c.lineWidth = 2 + 16 * (1 - p); c.beginPath(); c.arc(x, y, R * expo(p), 0, 7); c.stroke();
    }
    // riscos de luz no chicote de câmera (B → C)
    if (t >= 5.72 && t < 6.1) for (let j = 0; j < 14; j++) {
      const p = seg(t, 5.72 + j * .012, 6.02 + j * .012); if (p <= 0 || p >= 1) continue;
      const y = 120 + hash(j + 40) * 840, len = 400 + hash(j + 80) * 900, x = W + 200 - (W + len + 400) * eio(p);
      const lg = c.createLinearGradient(x, 0, x + len, 0); lg.addColorStop(0, 'rgba(200,220,255,.9)'); lg.addColorStop(1, 'rgba(61,123,255,0)');
      c.fillStyle = lg; c.fillRect(x, y, len, 2 + hash(j) * 3);
    }
  }

  const whipB = t => -2300 * ein(seg(t, 5.75, 6.0));

  window.__frame = t => {
    // câmera: deriva lenta, soco no bumbo nas cenas da Base, tremida nos impactos
    const kick = Math.exp(-((t + 1e-6) % B) / .1) * seg(t, 2, 2.2) * (1 - seg(t, 16.8, 17));
    let sx = 0, sy = 0;
    for (const [t0, A] of SHAKE) if (t >= t0 && t < t0 + .5) { const a = t - t0, d = A * Math.exp(-a / .09); sx += d * Math.sin(a * 97); sy += d * Math.cos(a * 83); }
    const zc = 1 + .012 * Math.sin(t * .55) + .006 * kick;
    $.st.style.transform = `translate(${sx.toFixed(2)}px,${sy.toFixed(2)}px) scale(${zc.toFixed(4)})`;
    let fl = 0; for (const [t0, a] of FLASH) if (t >= t0) fl += a * Math.exp(-(t - t0) / .07);
    $.fl.style.opacity = clamp(fl).toFixed(3);
    $.bk.style.opacity = eio(seg(t, 21.0, 22.0)).toFixed(3);
    drawBG(t); drawFG(t);

    // ---------------- A: abertura
    decode($.newOn, X.newOn, t, .5, .9);
    P($.newOn, 960, 372, {o: seg(t, .45, .55) * (1 - seg(t, 1.7, 1.9))});
    if (t < 2.02) {
      const r = eout(seg(t, 1.0, 1.35)), g = 1 - seg(t, 1.0, 1.28), fi = Math.round(t * 60), z = ein(seg(t, 1.72, 2.0));
      $.logoA.style.clipPath = `inset(${(50 - 50 * r).toFixed(1)}% -20% ${(50 - 50 * r).toFixed(1)}% -20%)`;
      $.logoA.style.letterSpacing = (.75 - .33 * eout(seg(t, 1.0, 2.0))).toFixed(3) + 'em';
      $.logoA.style.textShadow = g > .02 ? `${(-14 * g).toFixed(1)}px 0 rgba(255,40,100,.8),${(14 * g).toFixed(1)}px 0 rgba(40,210,255,.8),0 0 34px rgba(120,150,255,.6)` : '0 0 34px rgba(120,150,255,.6),0 0 100px rgba(79,109,255,.4)';
      P($.logoA, 960 + (hash(fi) * 2 - 1) * 26 * g, 545, {o: t >= 1.0 ? 1 - z : 0, s: 1 + 1.8 * z, blur: 26 * z});
    } else P($.logoA, 0, 0, {o: 0});

    // ---------------- B: volume da Base
    const wB = whipB(t), bOn = t >= 2.0 && t < 6.02;
    $.sB.style.transform = `translateX(${wB.toFixed(1)}px)`; $.sB.style.filter = wB < -2 ? `blur(${Math.min(30, -wB / 50).toFixed(1)}px)` : 'none';
    if (bOn) {
      const a = t - 2.0, k = expo(seg(a, 0, .32)), fl = Math.max(0, 1 - a / .16), m = eio(seg(t, 2.5, 2.85));
      const s = (1.9 - .9 * k) * (1 - .58 * m), y = 545 - 335 * m;
      P($.baseH, 960, y, {s: s * (1 + .02 * Math.sin(t * 2)), blur: (1 - k) * 14, f: `brightness(${(1 + 2.6 * fl).toFixed(2)}) drop-shadow(0 0 ${(40 + 30 * kick).toFixed(0)}px rgba(0,82,255,.75))`});
    } else P($.baseH, 0, 0, {o: 0});
    $.kB.forEach((e, i) => kin(e, t, T.kB[i], T.kB[i + 1] || T.kBend, 960, 650, .92));
    decode($.statLbl, X.statLbl, t, 3.95, 4.35);
    P($.statLbl, 960, 370, {o: bOn ? seg(t, 3.92, 4.0) : 0});
    if (bOn && t >= 4.0) {
      const k = expo(seg(t, 4.0, 4.8)); $.stat.textContent = X.stat(D.vol.d7 / 1e9 * k);
      const fl = Math.max(0, 1 - (t - 4.0) / .15);
      P($.stat, 960, 528, {s: 1.25 - .25 * expo(seg(t, 4.0, 4.3)) + .03 * Math.exp(-((t + 1e-6) % B) / .12) * seg(t, 4.8, 5), blur: (1 - expo(seg(t, 4.0, 4.25))) * 10, f: fl > .01 ? `brightness(${(1 + 2 * fl).toFixed(2)})` : ''});
    } else P($.stat, 0, 0, {o: 0});
    if (bOn) { pop($.chip1, t, 4.75, 960 - 330, 700); pop($.chip2, t, 5.0, 960 + 350, 700); }
    else { P($.chip1, 0, 0, {o: 0}); P($.chip2, 0, 0, {o: 0}); }
    const n = D.vol.bars.length, x0 = 960 - (n - 1) / 2 * 86;
    P($.wk0, x0 + 3 * 86, 1003, {o: bOn ? seg(t, 4.4, 4.6) : 0}); P($.wk1, x0 + 10 * 86, 1003, {o: bOn ? seg(t, 4.5, 4.7) : 0});
    P($.src, 960, 1050, {o: bOn ? .9 * seg(t, 4.6, 4.9) : 0});

    // ---------------- C: tokens novos da Base
    const cZ = ein(seg(t, 10.8, 11.0)), cOn = t >= 6.0 && t < 11.02;
    $.sC.style.transform = `scale(${(1 + 1.6 * cZ).toFixed(4)})`; $.sC.style.opacity = (1 - cZ).toFixed(3); $.sC.style.filter = cZ > .01 ? `blur(${(20 * cZ).toFixed(1)}px)` : 'none';
    $.kC.forEach((e, i) => kin(e, t, T.kC[i], T.kC[i + 1] || T.kCend, 960, 560, 1));
    if (cOn && t >= 7.5) { const k = expo(seg(t, 7.5, 7.85)); P($.headC, 960, 150 - 90 * (1 - k), {o: clamp((t - 7.5) / .1), f: `brightness(${(1 + 1.5 * Math.max(0, 1 - (t - 7.5) / .15)).toFixed(2)})`}); }
    else P($.headC, 0, 0, {o: 0});
    const scOut = seg(t, 8.75, 9.0), scOn = cOn && t >= 7.5 && t < 9.02;
    if (scOn) {
      const k = expo(seg(t, 7.6, 8.55)); $.scanN.textContent = Math.round(D.scanned * k);
      P($.scanN, 560, 470, {o: seg(t, 7.5, 7.6) * (1 - scOut), s: 1 - .1 * scOut});
      P($.scanLbl, 560, 640, {o: seg(t, 7.6, 7.75) * (1 - scOut)});
    } else { P($.scanN, 0, 0, {o: 0}); P($.scanLbl, 0, 0, {o: 0}); }
    $.checks.forEach((e, i) => {
      if (!scOn) return P(e, 0, 0, {o: 0});
      const on = t >= T.checks[i]; e.classList.toggle('on', on); e.querySelector('i').textContent = on ? '✓' : '';
      const cw = $.ckW || [300, 300, 300, 300], cg = 34, ct = cw.reduce((a, b) => a + b, 0) + cg * 3, x = 960 - ct / 2 + cw.slice(0, i).reduce((a, b) => a + b + cg, 0) + cw[i] / 2;
      if (t < 7.6) return P(e, x, 830, {o: 0});
      const a = on ? t - T.checks[i] : 0, fl = on ? Math.max(0, 1 - a / .14) : 0;
      P(e, x, 830 + 30 * (1 - eout(seg(t, 7.6, 7.9))), {o: seg(t, 7.6, 7.8) * (1 - scOut), s: 1 + .12 * fl, f: fl > .01 ? `brightness(${(1 + 1.4 * fl).toFixed(2)})` : ''});
    });
    $.cards.forEach((e, i) => {
      if (!cOn || t < T.cards[i]) return P(e, 0, 0, {o: 0});
      const a = t - T.cards[i], k = expo(seg(a, 0, .3)), fl = Math.max(0, 1 - a / .16), bob = Math.sin(t * 2.2 + i * 1.4) * 5;
      P(e, 960 + (i - 1.5) * 410, 560 + 110 * (1 - k) + bob * seg(a, .3, .8), {s: 1.3 - .3 * k, o: clamp(a / .06), blur: (1 - k) * 10, f: fl > .01 ? `brightness(${(1 + 1.8 * fl).toFixed(2)})` : ''});
    });
    if (cOn && t >= T.tagC) { const a = t - T.tagC, dip = (a >= .07 && a < .09) || (a >= .3 && a < .32) ? .25 : 1; P($.tagC, 960, 868, {o: dip * clamp(a / .05), s: 1.15 - .15 * expo(seg(a, 0, .3)), f: `brightness(${(1 + 1.6 * Math.max(0, 1 - a / .15)).toFixed(2)})`}); }
    else P($.tagC, 0, 0, {o: 0});

    // ---------------- D: carteiras novas da Base
    const dOut = ein(seg(t, 16.75, 17.0)), dOn = t >= 11.0 && t < 17.02;
    $.sD.style.transform = `scale(${(1 - .35 * dOut).toFixed(4)})`; $.sD.style.opacity = (1 - dOut).toFixed(3);
    $.kD.forEach((e, i) => kin(e, t, T.kD[i], T.kD[i + 1] || T.kDend, 960, 560, 1));
    if (dOn && t >= 12.5) {
      const k = expo(seg(t, 12.5, 12.85)); P($.headD, 960, 128 - 90 * (1 - k), {o: clamp((t - 12.5) / .1), s: .9, f: `brightness(${(1 + 1.5 * Math.max(0, 1 - (t - 12.5) / .15)).toFixed(2)})`});
      const cnt = CON.ws.filter(w => t >= w.t0).length; if ($.dN.__n !== cnt) { $.dN.textContent = cnt; $.dN.__n = cnt; }
      const lastPop = CON.ws.filter(w => t >= w.t0).pop(), pf = lastPop ? Math.max(0, 1 - (t - lastPop.t0) / .12) : 0;
      $.dN.style.textShadow = `0 0 50px rgba(0,82,255,.8),0 0 140px rgba(0,82,255,.5)`;
      P($.dN, 450, 440, {o: seg(t, 12.5, 12.6), s: 1 + .08 * pf, f: pf > .01 ? `brightness(${(1 + 1.2 * pf).toFixed(2)})` : ''});
      P($.dLbl, 450, 625, {o: seg(t, 12.7, 12.9)});
    } else { P($.headD, 0, 0, {o: 0}); P($.dN, 0, 0, {o: 0}); P($.dLbl, 0, 0, {o: 0}); }
    if (dOn && t >= 14.5) { decode($.runTitle, X.runTitle, t, 14.5, 14.95); P($.runTitle, 960, 832, {o: seg(t, 14.5, 14.55)}); }
    else P($.runTitle, 0, 0, {o: 0});
    const rw = $.runW || [300, 300, 300], rg = 30, rt = rw.reduce((a, b) => a + b, 0) + rg * (rw.length - 1);
    $.runs.forEach((e, i) => dOn ? pop(e, t, T.runs[i], 960 - rt / 2 + rw.slice(0, i).reduce((a, b) => a + b + rg, 0) + rw[i] / 2, 905, {dy: 30, s0: .6}) : P(e, 0, 0, {o: 0}));
    P($.runNote, 960, 975, {o: dOn ? .9 * seg(t, 15.2, 15.5) : 0});
    P($.dFoot, 960, 1040, {o: dOn ? .9 * seg(t, 16.1, 16.4) : 0});

    // ---------------- E: cartão final
    const eOn = t >= 17.0;
    decode($.liveOn, X.liveOn, t, 17.05, 17.4);
    P($.liveOn, 960, 322, {o: eOn ? seg(t, 17.0, 17.08) : 0});
    if (eOn) {
      const a = t - 17.0, k = expo(seg(a, 0, .35)), fl = Math.max(0, 1 - a / .18);
      $.logoE.style.textShadow = fl > .02 ? `${(-16 * fl).toFixed(1)}px 0 rgba(255,40,100,.8),${(16 * fl).toFixed(1)}px 0 rgba(40,210,255,.8),0 0 34px rgba(120,150,255,.6)` : `0 0 ${(34 + 20 * Math.exp(-((t + 1e-6) % B) / .14)).toFixed(0)}px rgba(120,150,255,.65),0 0 100px rgba(79,109,255,.4)`;
      P($.logoE, 960, 450, {s: 1.4 - .4 * k, blur: (1 - k) * 16, o: clamp(a / .05), f: fl > .01 ? `brightness(${(1 + 1.8 * fl).toFixed(2)})` : ''});
    } else P($.logoE, 0, 0, {o: 0});
    $.eL.forEach((e, i) => {
      const t0 = 17.5 + .5 * i; if (t < t0) return P(e, 0, 0, {o: 0});
      const a = t - t0, k = expo(seg(a, 0, .3)), fl = Math.max(0, 1 - a / .14);
      // depois de entrar, as duas linhas piscam alternadas na batida até 20,5 s
      const bi = Math.floor((t - 18.5) / B), alt = t >= 18.5 && t < 20.5 ? (bi % 2 === i ? 1 : .4) : 1;
      const dip = a >= .07 && a < .09 ? .25 : 1;
      P(e, 960, 590 + 102 * i, {o: dip * alt * clamp(a / .05), s: 1.3 - .3 * k, blur: (1 - k) * 8, f: fl > .01 ? `brightness(${(1 + 2 * fl).toFixed(2)})` : ''});
    });
    const cw = $.eCw || [300, 160], gap = 26, tot = cw[0] + cw[1] + gap;
    $.eC.forEach((e, i) => eOn ? pop(e, t, 18.5 + .25 * i, 960 - tot / 2 + (i ? cw[0] + gap + cw[1] / 2 : cw[0] / 2), 808) : P(e, 0, 0, {o: 0}));
    eOn ? pop($.eX, t, 19.0, 960, 902, {dy: 20}) : P($.eX, 0, 0, {o: 0});
    P($.foot, 960, 1040, {o: eOn ? .85 * seg(t, 19.3, 19.6) : 0});
  };
})();
