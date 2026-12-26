// The whole film is a pure function of time: __frame(seconds). Everything lands on the grid of cues.json (120 BPM, beat = 0.5 s), the same grid the music is written on.
(async () => {
  const [D, C] = await Promise.all(['data/top.json', 'cues.json'].map(u => fetch(u).then(r => r.json()))), S = C.s, BT = 60 / C.bpm, $ = s => document.querySelector(s), T = D.top;
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), out3 = x => 1 - (1 - cl(x)) ** 3, out5 = x => 1 - (1 - cl(x)) ** 5;
  const usd = v => v >= 1e6 ? '$' + (v / 1e6).toFixed(2) + 'M' : v >= 1e4 ? '$' + (v / 1e3).toFixed(1) + 'K' : v >= 1e3 ? '$' + (v / 1e3).toFixed(2) + 'K' : '$' + Math.round(v);
  const pct = v => v == null ? '—' : (v > 0 ? '+' : v < 0 ? '−' : '') + (Math.abs(v) >= 100 ? Math.round(Math.abs(v)) : Math.abs(v).toFixed(1)) + '%', pc = v => v == null ? '' : v > 0 ? 'up' : v < 0 ? 'dn' : '';
  const pad2 = n => String(n).padStart(2, '0'), order = T.slice().reverse();                                   // #10 … #1
  $('#bar').innerHTML = order.map(() => '<i><b></b></i>').join(''); const bars = [...document.querySelectorAll('#bar b')];
  $('#ls').innerHTML = '<div class="r hd"><span>#</span><span>TOKEN</span><span>VALUATION</span><span>LIQUIDITY</span><span>24H</span></div>' + T.map(t => `<div class="r row"><span>${pad2(t.n)}</span><span>${t.s}</span><span>${usd(t.fdv)}</span><span>${usd(t.liq)}</span><span class="${pc(t.chg)}">${pct(t.chg)}</span></div>`).join('');
  const rows = [...document.querySelectorAll('#ls .row')], hd = $('#ls .hd'), sc = {in: $('#in'), tk: $('#tk'), ls: $('#ls'), cl: $('#cl'), out: $('#out')};
  $('#foot').textContent = `Live list · ${D.day} · ${D.at} · Not financial advice`;
  // pop: an element arrives exactly on beat b: fades in 0.12 s, settles from a small overshoot
  const pop = (e, b, beat, y = 26, s = .06) => { const x = (b - beat) * BT, a = cl(x / .12), k = out5(x / .5); e.style.opacity = a; e.style.transform = `translateY(${(1 - k) * y}px) scale(${1 + (1 - k) * s})`; };
  const show = (k) => { for (const n in sc) sc[n].style.visibility = n === k ? 'visible' : 'hidden'; };
  let cur = -1;
  window.__frame = t => {
    const b = t / BT, kickOn = b >= S.drop && b < S.out && !(b >= S.one - 2 && b < S.one), ph = b - Math.floor(b), orb = $('#orb');
    // the light behind everything breathes with the kick
    const pulse = kickOn ? Math.exp(-ph * BT / .16) : 0, bigHit = Math.max(Math.exp(-(b - S.drop) * BT / .5) * (b >= S.drop), Math.exp(-(b - S.one) * BT / .7) * (b >= S.one));
    orb.style.transform = `scale(${.78 + .1 * pulse + .25 * bigHit + (b < S.drop ? .1 * b / S.drop : 0)})`; orb.style.opacity = cl(.35 + .35 * pulse + .5 * bigHit + (b >= S.out ? -.1 : 0)) * cl(t / .8) * cl((C.end * BT - t) / 1.2);
    $('#foot').style.opacity = b >= S.out + 4 ? cl((b - S.out - 4) * BT / .5) * cl((C.end * BT - t) / 1) : 0;
    if (b < S.drop) { show('in'); pop($('#in1'), b, 0, 30, .03); pop($('#in2'), b, 4, 30, .03); const z = 1 + .04 * b / S.drop; sc.in.style.transform = `scale(${z})`; sc.in.style.opacity = cl((S.drop - b) * BT / .1); }
    else if (b < S.list) {
      show('tk'); const one = b >= S.one, i = one ? order.length - 1 : Math.floor((b - S.drop) / 4), b0 = one ? S.one : S.drop + i * 4, len = one ? S.list - S.one : 4, tk = order[i];
      if (cur !== i) { cur = i; $('#tk .rank').textContent = 'No. ' + pad2(tk.n); $('#tk .net').textContent = tk.net; const sy = $('#tk .sym'); sy.textContent = tk.s; sy.style.fontSize = Math.min(one ? 380 : 300, 1750 / (tk.s.length * .62)) + 'px';
        $('#v0').textContent = usd(tk.fdv); $('#v1').textContent = usd(tk.liq); $('#v2').textContent = usd(tk.vol); const v3 = $('#v3'); v3.textContent = pct(tk.chg); v3.className = 'v ' + pc(tk.chg); }
      pop($('#tk .sym'), b, b0, 0, one ? .22 : .12); pop($('#tk .rank'), b, b0, 0, 0); pop($('#tk .net'), b, b0, 0, 0);
      const st = [...document.querySelectorAll('#tk .st > div')]; st.forEach((e, j) => pop(e, b, b0 + (one ? 1 + j : .5 + j * .5), 34, 0));          // one number per half beat (per beat for number one)
      const leave = cl((b0 + len - b) * BT / .09); sc.tk.style.opacity = one ? 1 : leave; sc.tk.style.transform = `scale(${1 + .025 * (b - b0) / len})`;
      bars.forEach((e, j) => e.style.transform = `scaleX(${j < i ? 1 : j > i ? 0 : cl((b - b0) / len)})`);
      if (one) sc.tk.style.opacity = cl((S.list - b) * BT / .1);
    }
    else if (b < S.close) { show('ls'); pop(hd, b, S.list, 0, 0); rows.forEach((e, j) => pop(e, b, S.list + j * .5, 22, 0)); sc.ls.style.opacity = cl((S.close - b) * BT / .1); sc.ls.style.transform = `scale(${1 + .02 * (b - S.list) / 8})`; }
    else if (b < S.out) { show('cl'); [0, 1, 2].forEach(j => pop($('#c' + j), b, S.close + j * 2, 30, .04)); sc.cl.style.opacity = cl((S.out - b) * BT / .1); sc.cl.style.transform = `scale(${1 + .03 * (b - S.close) / 8})`; }
    else { show('out'); pop($('#o0'), b, S.out, 0, .1); pop($('#o1'), b, S.out + 2, 20, 0); sc.out.style.opacity = cl((C.end * BT - t) / 1.2); sc.out.style.transform = `scale(${1 + .03 * (b - S.out) / 12})`; }
  };
  await document.fonts.load('800 100px Inter'); await document.fonts.ready; window.__frame(0); window.__ready = 1;
})();
