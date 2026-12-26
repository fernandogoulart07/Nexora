// The whole film is a pure function of time: __frame(seconds). Everything lands on the grid of cues.json (120 BPM, beat = 0.5 s), the same grid the music is written on.
// Numbers: data/top.json (the site's list), data/chart.json (the pool's candles), data/site.json (where things are in the pictures of the site, img/).
(async () => {
  const [D, C, CH, SI] = await Promise.all(['data/top.json', 'cues.json', 'data/chart.json', 'data/site.json'].map(u => fetch(u).then(r => r.json()))), S = C.s, BT = 60 / C.bpm, END = C.end * BT, $ = s => document.querySelector(s), T = D.top, HERO = T.find(t => t.s === C.hero);
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), out5 = x => 1 - (1 - cl(x)) ** 5, io = x => { x = cl(x); return x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2; }, mix = (a, b, k) => a + (b - a) * k, seg = (b, a, z) => cl((b - a) / (z - a));
  const usd = v => v >= 1e6 ? '$' + (v / 1e6).toFixed(2) + 'M' : v >= 1e4 ? '$' + (v / 1e3).toFixed(1) + 'K' : v >= 1e3 ? '$' + (v / 1e3).toFixed(2) + 'K' : '$' + Math.round(v);
  const pct = v => v == null ? '—' : (v > 0 ? '+' : v < 0 ? '−' : '') + (Math.abs(v) >= 100 ? Math.round(Math.abs(v)) : Math.abs(v).toFixed(1)) + '%', pc = v => v == null ? '' : v > 0 ? 'up' : v < 0 ? 'dn' : '';
  const pad2 = n => String(n).padStart(2, '0'), order = T.slice().reverse(), HP = pct(HERO.chg);
  const sc = Object.fromEntries(['in', 'rn', 'bk', 'hr', 'st1', 'st2', 'ckst', 'ck', 'cl', 'out'].map(k => [k, $('#' + k)])), show = (...k) => { for (const n in sc) sc[n].style.visibility = k.includes(n) ? 'visible' : 'hidden'; };
  // pop: an element arrives exactly on beat `beat`: in in 0.1 s, settling from a small overshoot
  const pop = (e, b, beat, y = 26, s = .06, d = .5) => { const x = (b - beat) * BT, a = cl(x / .1), k = out5(x / d); e.style.opacity = a; e.style.transform = `translateY(${(1 - k) * y}px) scale(${1 + (1 - k) * s})`; return a; };
  $('#bar').innerHTML = order.map(t => `<i class="${t === HERO ? 'hero' : ''}"><b></b></i>`).join(''); const bars = [...document.querySelectorAll('#bar b')];
  $('#foot').textContent = `Live list · ${D.day} · ${D.at} · Not financial advice`; $('#hr .sym').textContent = HERO.s; $('#hrp').textContent = HP; $('#hr .src').textContent = `Price: pool candles, GeckoTerminal · 24h change: DEX Screener · ${D.at}`; $('#c0').textContent = HERO.s; $('#c1').innerHTML = `<span class="ggrad">${HP}</span> in 24 hours.`;
  // the price line: the last 24 hours of 15-minute closes
  const t1 = CH.t[CH.t.length - 1] + 900, t0 = t1 - 86400, i0 = CH.t.findIndex(x => x >= t0), pts = [[t0, CH.c[Math.max(0, i0 - 1)]]]; for (let i = i0; i < CH.t.length; i++) { pts.push([CH.t[i], pts[pts.length - 1][1]]); pts.push([CH.t[i] + 900, CH.c[i]]); }     // a candle with no trade keeps the last price
  const n = pts.length, lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1])), P = pts.map(p => [(p[0] - t0) / 86400 * 1680, 420 - (p[1] - lo) / (hi - lo) * 400]), dstr = P.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('');
  $('#li').setAttribute('d', dstr); $('#lg').setAttribute('d', dstr); $('#ar').setAttribute('d', dstr + 'L1680 440L0 440Z'); const at = k => { const x = cl(k) * 1680; let i = P.findIndex(p => p[0] >= x); i = Math.max(1, i < 0 ? n - 1 : i); const f = (x - P[i - 1][0]) / Math.max(1e-6, P[i][0] - P[i - 1][0]); return [x, mix(P[i - 1][1], P[i][1], cl(f))]; };
  Object.assign($('#tg0').style, {left: '120px', top: '975px'}); Object.assign($('#tg1').style, {right: '120px', top: '975px'});
  // the checks, said short; each one is a line of the site's own list (data/site.json → checks), and only lines the site ticked are used
  const has = r => SI.checks.some(c => c[1] && r.test(c[0])), CK = [['Real liquidity.', /Liquidity/], ['Real sellers.', /real sellers/], ['Contract clean.', /Contract checked/], ['Dev never sold.', /Dev never sold/]].filter(c => has(c[1]));
  $('#ck').innerHTML = CK.map(c => `<div class="l"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="none" stroke="#30d158" stroke-width="7" pathLength="1" stroke-dasharray="1" class="c"/><path d="M29 52l14 14 28-32" fill="none" stroke="#30d158" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" class="t"/></svg><span>${c[0]}</span></div>`).join(''); const cks = [...document.querySelectorAll('#ck .l')];
  // the camera over a picture of the site: looks at (fx, fy) of the page, zoom z, tilted ry / rx degrees
  const cam = (e, fx, fy, z, ry, rx, bump = 0) => { e.style.transform = `translate(960px,540px) rotateY(${ry}deg) rotateX(${rx}deg) scale(${z * (1 + bump)}) translate(${-fx}px,${-fy}px)`; };
  const spot = (e, x, y, r, a) => { e.querySelector('.spot').style.background = `radial-gradient(circle at ${x}px ${y}px, rgba(0,0,0,0) ${r}px, rgba(2,4,14,${a}) ${r * 2.6}px)`; };
  const ring = (e, x, y, r, a) => { Object.assign(e.style, {left: x - r + 'px', top: y - r + 'px', width: 2 * r + 'px', height: 2 * r + 'px', opacity: a}); };
  const NODE = SI.node, CEN = SI.center, FIG = SI.fig, TF = SI.tfig, PAN = SI.panel, UL0 = 571;
  let cur = -1, capk = '';
  const cap = (id, a, b2, k) => { if (capk !== k) { capk = k; $(id + 'a').innerHTML = a; $(id + 'b').textContent = b2; } };
  window.__frame = t => {
    const b = t / BT, ph = b - Math.floor(b), orb = $('#orb'), kickOn = (b >= S.one && b < S.ten) || (b >= S.run && b < S.out), pulse = kickOn ? Math.exp(-ph * BT / .16) : 0, hit = x => b >= x ? Math.exp(-(b - x) * BT / .6) : 0, big = Math.max(hit(S.run), 1.4 * hit(S.one));
    const green = b >= S.brk + 4 && b < S.ten; orb.className = green ? 'g' : '';
    orb.style.transform = `scale(${.78 + .1 * pulse + .25 * big + (b >= S.brk + 4 && b < S.one ? .5 * seg(b, S.brk + 4, S.one) ** 2 - .3 : 0)})`; orb.style.opacity = cl(.35 + .35 * pulse + .5 * big + (b >= S.brk && b < S.brk + 4 ? -.2 : 0)) * cl(t / .8) * cl((END - t) / 1.2) * (b >= S.site && b < S.close ? (b >= S.chk ? .5 : 0) : 1);
    $('#fl').style.opacity = Math.max(.5 * hit(S.one) ** 4, ...[S.site, S.page, S.chk, S.close, S.run].map(x => .22 * hit(x) ** 5));
    $('#foot').style.opacity = b >= S.out + 4 ? cl((b - S.out - 4) * BT / .5) * cl((END - t) / 1) : 0;
    if (b < S.one) {                                                    // the break: two lines, then the number climbs with the roll
      show('bk'); const cnt = b >= S.brk + 4, n1 = $('#bkn'); $('#bk1').style.display = $('#bk2').style.display = cnt ? 'none' : ''; n1.style.display = cnt ? '' : 'none'; sc.bk.style.opacity = 1; sc.bk.style.transform = '';
      if (!cnt) { pop($('#bk1'), b, S.brk, 30, .03); pop($('#bk2'), b, S.brk + 2, 30, .03); sc.bk.style.transform = `scale(${1 + .03 * (b - S.brk) / 4})`; sc.bk.style.opacity = cl((S.brk + 4 - b) * BT / .08); }
      else { const k = seg(b, S.brk + 4, S.one - .12), v = HERO.chg * k ** 2.2, sh = k ** 3 * 7; n1.textContent = '+' + Math.round(v) + '%'; n1.style.transform = `translate(${Math.sin(t * 91) * sh}px,${Math.cos(t * 77) * sh}px) scale(${.55 + .5 * k ** 1.5})`; n1.style.opacity = cl((b - S.brk - 4) * BT / .1); }
    }
    else if (b < S.site) {                                                   // the hero lands; the 24-hour line draws itself over three bars
      show('hr'); pop($('#hr .sym'), b, S.one, 0, .28, .7); pop($('#hr .p'), b, S.one, 0, .12, .6); const k = io(seg(b, S.one + .5, S.one + 6.5)), [x, y] = at(k); $('#cpr').setAttribute('width', x + 1); const hd = $('#hd'), h2 = $('#hd2'); hd.setAttribute('cx', x); hd.setAttribute('cy', y); h2.setAttribute('cx', x); h2.setAttribute('cy', y); h2.setAttribute('r', 14 + 30 * ph); h2.setAttribute('opacity', (1 - ph) * .9); hd.setAttribute('opacity', cl((b - S.one - .4) * 4));
      pop($('#tg0'), b, S.one + 1, 0, 0); pop($('#tg1'), b, S.one + 6.5, 0, 0); pop($('#hr .src'), b, S.one + 2, 0, 0); sc.hr.style.transform = `scale(${1 + .025 * (b - S.one) / 8 + .012 * pulse})`; sc.hr.style.opacity = cl((S.site - b) * BT / .07);
    }
    else if (b < S.page) {                                                   // the site: the TOP TOKENS map, the camera dives to its bubble, the cursor clicks it on the cut
      show('st1'); const k = io(seg(b, S.site, S.page - 1)), sh = $('#sh1'), fx = mix(FIG[0] + FIG[2] / 2 + 140, NODE[0], k), fy = mix(FIG[1] + FIG[3] / 2 + 40, NODE[1], k), z = mix(1.02, 3.0, k);
      cam(sh, fx, fy, z, mix(-16, 0, k), mix(9, 0, k), .008 * pulse); spot(sh, NODE[0], NODE[1], mix(900, 60, k), .78 * k);
      const rp = b >= S.site + 2 ? ph : 0, ra = b >= S.site + 2 ? 1 : 0; ring($('#r1'), NODE[0], NODE[1], NODE[2] + 5 + 26 * rp, ra * (1 - rp)); ring($('#r2'), NODE[0], NODE[1], NODE[2] + 4, ra);
      const ck = io(seg(b, S.site + 3, S.page - 1.5)), cu = $('#cu'), cx = mix(NODE[0] + 190, NODE[0] + 4, ck), cy = mix(NODE[1] + 150, NODE[1] + 5, ck), press = b > S.page - .5 ? .82 : 1; cu.style.left = cx + 'px'; cu.style.top = cy + 'px'; cu.style.transform = `scale(${press * 1.9 / z})`; cu.style.opacity = cl((b - S.site - 3) * 2);
      b < S.site + 4 ? cap('#s1', 'On the site.', 'TOP TOKENS · the live radar map', 'a') : cap('#s1', `No. ${HERO.n} on the radar.`, `${HERO.s} · ${HERO.net} Chain`, 'b'); const c0 = b < S.site + 4 ? S.site : S.site + 4; pop($('#s1a'), b, c0, 30, .02); pop($('#s1b'), b, c0 + .5, 16, 0); pop($('#s1p'), b, S.site + 1, 0, .1); $('#s1p').textContent = '● LIVE · nexorapons.app';
    }
    else if (b < S.chk) {                                                    // its own page: out from the bubble to the wallets around it, then across to the panel
      show('st2'); const sh = $('#sh2'), k1 = io(seg(b, S.page, S.page + 3.5)), k2 = io(seg(b, S.page + 4, S.page + 7)), cxF = TF[0] + TF[2] / 2, px = PAN[0] + PAN[2] / 2 - 10, py = PAN[1] + 150;
      const fx = mix(mix(CEN[0], cxF, k1), px, k2), fy = mix(mix(CEN[1], CEN[1] + 5, k1), py, k2), z = mix(mix(3.0, 1.5, k1), 2.5, k2); cam(sh, fx, fy, z, mix(mix(0, 10, k1), -9, k2), mix(0, 5, k1), .008 * pulse);
      spot(sh, mix(CEN[0], px, k2), mix(CEN[1], py, k2), mix(mix(70, 330, k1), 190, k2), .7); ring($('#r3'), CEN[0], CEN[1], 46 + 60 * ph, (1 - ph) * (1 - k2) * .9);
      b < S.page + 4 ? cap('#s2', 'Wallets we watch<br>traded it.', `${HERO.wallets} scored wallets linked to ${HERO.s}`, 'c') : cap('#s2', 'Passed the filter.', 'High volume · status: watch', 'd'); const c0 = b < S.page + 4 ? S.page : S.page + 4; pop($('#s2a'), b, c0, 30, .02); pop($('#s2b'), b, c0 + .5, 16, 0); pop($('#s2p'), b, S.page, 0, .1); $('#s2p').textContent = `${HERO.s} · ${HP} · 24h`;
    }
    else if (b < S.close) {                                                  // the checks: the site's own list scrolls by on the right, one tick per two beats on the left
      show('ckst', 'ck'); const k = seg(b, S.chk, S.close), zc = 2.25, card = $('#card'), y0 = UL0 - 30, y1 = Math.min(PAN[3] - 1080 / zc, UL0 + 300); card.style.transform = `translate(0px,${-mix(y0, y1, io(k)) * zc}px) rotateY(-14deg) scale(${zc})`; card.style.transformOrigin = '0 0'; sc.ckst.style.opacity = cl((b - S.chk) * BT / .1) * cl((S.close - b) * BT / .07);
      cks.forEach((e, j) => { const b0 = S.chk + j * (8 / cks.length), a = pop(e, b, b0, 30, .03), x = (b - b0) * BT; e.querySelector('.c').style.strokeDashoffset = 1 - out5(x / .45); e.querySelector('.t').style.strokeDashoffset = 1 - out5((x - .12) / .35); e.style.opacity = a * (b >= b0 + 8 / cks.length && j < cks.length - 1 ? .42 : 1); }); sc.ck.style.opacity = cl((S.close - b) * BT / .07);
    }
    else if (b < S.ten) { show('cl'); pop($('#c0'), b, S.close, 0, .2, .6); pop($('#c1'), b, S.close + 1, 30, .03); pop($('#c2'), b, S.close + 4, 20, 0); sc.cl.style.opacity = cl((S.ten - b) * BT / .1); sc.cl.style.transform = `scale(${1 + .03 * (b - S.close) / 8 + .01 * pulse})`; }
    else if (b < S.run) { show('in'); pop($('#in1'), b, S.ten, 30, .03); pop($('#in2'), b, S.ten + 2, 30, .03); sc.in.style.transform = `scale(${1 + .04 * (b - S.ten) / 4})`; sc.in.style.opacity = cl((S.run - b) * BT / .1); }                                   // the others: a quiet bar, then the ten
    else if (b < S.out) {                                                    // the ten, two beats each, #10 → #1
      show('rn'); const i = Math.min(order.length - 1, Math.floor((b - S.run) / 2)), b0 = S.run + i * 2, tk = order[i], hero = tk === HERO;
      if (cur !== i) { cur = i; $('#rn .big').textContent = pad2(tk.n); const sy = $('#rn .sym'); sy.textContent = tk.s; sy.className = 'sym ' + (hero ? 'ggrad' : 'grad'); sy.style.fontSize = Math.min(hero ? 300 : 240, 960 / (tk.s.length * .62)) + 'px'; $('#rn .ln').innerHTML = `${usd(tk.fdv)}<i>·</i><span class="${pc(tk.chg)}">${pct(tk.chg)}</span><i>·</i><span class="dim" style="font-weight:500">${tk.net}</span>`; $('#rn .big').style.color = hero ? '#0d2a14' : '#131316'; }
      pop($('#rn .sym'), b, b0, 0, hero ? .2 : .1, .4); pop($('#rn .ln'), b, b0 + .5, 30, 0, .4); const bg = $('#rn .big'); bg.style.opacity = cl((b - b0) * BT / .08); bg.style.transform = `translateY(-50%) translateX(${-40 * (b - b0) / 2}px)`;
      sc.rn.style.opacity = cl((b0 + 2 - b) * BT / .07); sc.rn.style.transform = `scale(${1 + .03 * (b - b0) / 2})`; bars.forEach((e, j) => e.style.transform = `scaleX(${j < i ? 1 : j > i ? 0 : cl((b - b0) / 2)})`);
    }
    else { show('out'); pop($('#o0'), b, S.out, 0, .1); pop($('#o1'), b, S.out + 2, 20, 0); sc.out.style.opacity = cl((END - t) / 1.2); sc.out.style.transform = `scale(${1 + .03 * (b - S.out) / 12})`; }
  };
  await Promise.all(['map', 'token', 'panel'].map(n => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = `img/${n}.png`; }))); await document.fonts.load('800 100px Inter'); await document.fonts.ready; window.__frame(0); window.__ready = 1;
})();
