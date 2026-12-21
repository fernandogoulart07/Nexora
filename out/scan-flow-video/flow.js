// Cenas animadas do vídeo "copie o CA → no site ou na fila → TOP / REJECTED" (só na gravação, por cima do site de verdade):
//  kin   = abertura com palavras grandes, uma por batida
//  sort  = a fila: cartões entram pela esquerda (a fila se formando), passam um por um pelo scanner (checagens), e voam para
//          TOP 10 / WATCHLIST (verde) ou REJECTED (vermelho), onde viram uma linha com o motivo (os mesmos textos do site)
//  sig   = sinais bons × sinais ruins, um selo por batida
// Tudo calculado a partir do tempo t (determinístico); fx.js chama __flow.init e __flow.frame.
(() => {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
  const eout = k => 1 - Math.pow(1 - k, 3), eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k);
  const back = k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
  const GR = '#3fd08f', RD = '#ff5d6c', GD = '#ffd6a6';
  const css = `
#__fx .kin{background:radial-gradient(70% 60% at 50% 50%,rgba(36,52,160,.5),rgba(2,3,10,0) 70%),#03040c;overflow:hidden}
#__fx .kin .st{position:absolute;left:-10%;right:-10%;height:2px;background:linear-gradient(90deg,transparent,rgba(143,163,255,.55),transparent)}
#__fx .kin .w{position:absolute;left:0;right:0;top:50%;text-align:center;transform-origin:50% 50%;font:700 230px/1 var(--f1,sans-serif);letter-spacing:.04em;color:#f6f8ff;white-space:nowrap}
#__fx .kin .w.g{color:${GD}}
#__fx .kin .lk{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
#__fx .kin .lk .a{font:500 26px/1 var(--f2,monospace);letter-spacing:.5em;margin-right:-.5em;color:${GD}}
#__fx .kin .lk .b{margin-top:26px;font:300 150px/1 var(--f1,sans-serif);letter-spacing:.12em;margin-right:-.12em;color:#fff;text-shadow:0 0 40px rgba(120,150,255,.6),0 0 120px rgba(79,109,255,.45)}
#__fx .kin .lk .b b{font-weight:300;color:${GD};text-shadow:0 0 40px rgba(255,214,166,.5)}
#__fx .kin .lk .c{margin-top:34px;display:flex;gap:18px}
#__fx .kin .lk .c span{padding:12px 22px;border-radius:40px;border:1.5px solid rgba(255,214,166,.5);font:500 24px/1 var(--f2,monospace);letter-spacing:.16em;color:#f2f5ff;background:rgba(3,5,14,.6)}
#__fx .srt{background:rgba(2,3,10,.95);backdrop-filter:blur(12px);overflow:hidden}
#__fx .srt .grid{position:absolute;inset:-60px;background-image:linear-gradient(rgba(143,163,255,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(143,163,255,.07) 1px,transparent 1px);background-size:60px 60px}
#__fx .srt .hd{position:absolute;left:84px;top:58px}
#__fx .srt .hd .a{font:600 20px/1 var(--f2,monospace);letter-spacing:.42em;color:${GD}}
#__fx .srt .hd .b{margin-top:12px;font:300 84px/1 var(--f1,sans-serif);letter-spacing:.12em;color:#fff;text-shadow:0 0 30px rgba(120,150,255,.5)}
#__fx .srt .hd .c{margin-top:12px;font:500 19px/1 var(--f2,monospace);letter-spacing:.26em;color:rgba(214,224,255,.75)}
#__fx .srt .lane{position:absolute;left:0;top:430px;width:700px;height:2px;background:linear-gradient(90deg,transparent,rgba(255,214,166,.35));}
#__fx .srt .lnl{position:absolute;left:84px;top:560px;font:600 18px/1 var(--f2,monospace);letter-spacing:.34em;color:rgba(255,214,166,.8)}
#__fx .srt .lnl b{display:inline-block;min-width:40px;margin-left:12px;padding:5px 9px;border-radius:5px;background:rgba(255,214,166,.15);color:#fff;text-align:center}
#__fx .srt .ring{position:absolute;left:700px;top:230px;width:400px;height:400px}
#__fx .srt .ring svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
#__fx .srt .ring .lb{position:absolute;left:0;right:0;top:-44px;text-align:center;font:600 20px/1 var(--f2,monospace);letter-spacing:.4em;margin-right:-.4em;color:${GD}}
#__fx .srt .ck{position:absolute;left:760px;top:664px;width:300px}
#__fx .srt .ck div{display:flex;align-items:center;gap:14px;height:38px;font:500 21px/1 var(--f2,monospace);letter-spacing:.14em;color:rgba(214,224,255,.45)}
#__fx .srt .ck i{flex:none;width:24px;height:24px;border-radius:50%;border:2px solid rgba(214,224,255,.3);display:flex;align-items:center;justify-content:center;font:700 15px/1 var(--f2,monospace);font-style:normal;color:#07080f}
#__fx .srt .ck div.on{color:#eef2ff}#__fx .srt .ck div.on i{border-color:${GD};border-right-color:transparent}
#__fx .srt .ck div.ok{color:#eef2ff}#__fx .srt .ck div.ok i{background:${GR};border-color:${GR}}
#__fx .srt .ck div.no{color:${RD}}#__fx .srt .ck div.no i{background:${RD};border-color:${RD}}
#__fx .srt .vd{position:absolute;left:900px;top:872px;transform-origin:50% 50%;white-space:nowrap;padding:14px 26px 15px;border-radius:12px;font:600 25px/1 var(--f2,monospace);letter-spacing:.06em;opacity:0}
#__fx .srt .vd.ok{background:rgba(10,40,28,.92);border:2px solid ${GR};color:${GR};box-shadow:0 0 40px rgba(40,220,140,.35)}
#__fx .srt .vd.no{background:rgba(48,8,14,.92);border:2px solid ${RD};color:${RD};box-shadow:0 0 40px rgba(255,60,80,.4)}
#__fx .srt .bin{position:absolute;left:1290px;width:560px;border-radius:16px;background:rgba(5,8,22,.9);overflow:hidden}
#__fx .srt .bin.up{top:96px;height:400px;border:2px solid rgba(63,208,143,.55);box-shadow:0 0 50px rgba(40,220,140,.12)}
#__fx .srt .bin.dn{top:528px;height:400px;border:2px solid rgba(255,93,108,.55);box-shadow:0 0 50px rgba(255,60,80,.12)}
#__fx .srt .bin .t{display:flex;align-items:center;gap:14px;height:64px;padding:0 22px;font:600 30px/1 var(--f1,sans-serif);letter-spacing:.16em}
#__fx .srt .bin.up .t{color:${GR};background:rgba(63,208,143,.1)}#__fx .srt .bin.dn .t{color:${RD};background:rgba(255,93,108,.1)}
#__fx .srt .bin .t small{font:500 14px/1.2 var(--f2,monospace);letter-spacing:.16em;color:rgba(214,224,255,.7);margin-left:auto;text-align:right}
#__fx .srt .bin .t em{font-style:normal;min-width:44px;padding:6px 10px;border-radius:6px;text-align:center;font:600 24px/1 var(--f2,monospace);color:#07080f}
#__fx .srt .bin.up .t em{background:${GR}}#__fx .srt .bin.dn .t em{background:${RD}}
#__fx .srt .rows{position:absolute;left:0;right:0;top:64px;bottom:0}
#__fx .srt .row{position:absolute;left:16px;right:16px;top:0;height:60px;display:flex;align-items:center;gap:14px;padding:0 12px;border-radius:9px;background:rgba(255,255,255,.035)}
#__fx .srt .row i{flex:none;width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 17px/1 var(--f2,monospace);font-style:normal;color:#07080f}
#__fx .srt .bin.up .row i{background:${GR}}#__fx .srt .bin.dn .row i{background:${RD}}
#__fx .srt .row b{flex:none;width:186px;font:600 25px/1 var(--f2,monospace);letter-spacing:.02em;color:#fff;white-space:nowrap;overflow:hidden}
#__fx .srt .row span{font:500 16.5px/1.25 var(--f2,monospace);letter-spacing:.05em;color:rgba(230,236,255,.88)}
#__fx .srt .bin.dn .row span{color:#ffb3bb}
#__fx .srt .cd{position:absolute;left:0;top:0;width:260px;height:112px;margin:-56px 0 0 -130px;border-radius:14px;padding:16px 20px;background:linear-gradient(160deg,rgba(22,28,66,.97),rgba(8,11,30,.97));
  border:2px solid rgba(143,163,255,.45);box-shadow:0 14px 40px rgba(0,0,0,.6);transform-origin:50% 50%;will-change:transform}
#__fx .srt .cd .k{font:600 13px/1 var(--f2,monospace);letter-spacing:.3em;color:${GD}}
#__fx .srt .cd .s{margin-top:10px;font:600 36px/1 var(--f2,monospace);letter-spacing:.01em;color:#fff;white-space:nowrap}
#__fx .srt .cd.w .s{font-size:30px}
#__fx .srt .cd .a{margin-top:9px;font:500 16px/1 var(--f2,monospace);letter-spacing:.06em;color:rgba(214,224,255,.65)}
#__fx .srt .cd .stp{position:absolute;right:-16px;top:-18px;width:52px;height:52px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 30px/1 var(--f2,monospace);color:#07080f;opacity:0}
#__fx .srt .cd.ok{border-color:${GR};box-shadow:0 0 0 3px rgba(63,208,143,.25),0 0 50px rgba(40,220,140,.45)}
#__fx .srt .cd.no{border-color:${RD};box-shadow:0 0 0 3px rgba(255,93,108,.25),0 0 50px rgba(255,60,80,.5)}
#__fx .srt .cd.ok .stp{background:${GR}}#__fx .srt .cd.no .stp{background:${RD}}
#__fx .srt .lsr{position:absolute;left:760px;width:280px;height:3px;margin-top:-1.5px;background:linear-gradient(90deg,transparent,${GD},transparent);box-shadow:0 0 18px ${GD};opacity:0}
#__fx .srt .ft{position:absolute;left:84px;bottom:38px;font:500 15px/1 var(--f2,monospace);letter-spacing:.3em;color:rgba(170,184,225,.6)}
#__fx .sig{background:rgba(2,3,10,.95);backdrop-filter:blur(12px)}
#__fx .sig .h{position:absolute;left:0;right:0;top:70px;text-align:center;font:600 22px/1 var(--f2,monospace);letter-spacing:.46em;margin-right:-.46em;color:${GD}}
#__fx .sig .col{position:absolute;top:150px;width:780px}
#__fx .sig .col.l{left:110px}#__fx .sig .col.r{right:110px}
#__fx .sig .col .t{display:flex;align-items:center;gap:18px;font:300 70px/1 var(--f1,sans-serif);letter-spacing:.1em}
#__fx .sig .col.l .t{color:${GR};text-shadow:0 0 30px rgba(40,220,140,.45)}#__fx .sig .col.r .t{color:${RD};text-shadow:0 0 30px rgba(255,60,80,.45);justify-content:flex-end}
#__fx .sig .col .ln{height:3px;margin:22px 0 30px;transform-origin:0 50%}
#__fx .sig .col.l .ln{background:linear-gradient(90deg,${GR},transparent)}#__fx .sig .col.r .ln{background:linear-gradient(270deg,${RD},transparent);transform-origin:100% 50%}
#__fx .sig .chip{display:flex;align-items:center;gap:20px;height:92px;margin-bottom:22px;padding:0 28px;border-radius:16px;font:600 31px/1.15 var(--f2,monospace);letter-spacing:.04em;opacity:0}
#__fx .sig .col.l .chip{background:rgba(10,40,28,.85);border:2px solid rgba(63,208,143,.7);color:#eafff4}
#__fx .sig .col.r .chip{background:rgba(48,8,14,.85);border:2px solid rgba(255,93,108,.7);color:#ffe9ec;flex-direction:row-reverse;text-align:right}
#__fx .sig .chip i{flex:none;width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:700 26px/1 var(--f2,monospace);font-style:normal;color:#07080f}
#__fx .sig .col.l .chip i{background:${GR}}#__fx .sig .col.r .chip i{background:${RD}}
#__fx .sig .vs{position:absolute;left:50%;top:150px;bottom:120px;width:2px;margin-left:-1px;background:linear-gradient(180deg,transparent,rgba(255,214,166,.5),transparent)}
#__fx .sig .ft{position:absolute;left:0;right:0;bottom:44px;text-align:center;font:500 16px/1 var(--f2,monospace);letter-spacing:.32em;color:rgba(170,184,225,.65)}
`;
  let root, anchor, E = [], L = {}, K = {}, cur = {};
  const mk = (cls, html, parent) => { const d = document.createElement('div'); d.className = cls; if (html != null) d.innerHTML = html; (parent || root).appendChild(d); return d; };
  const lay = cls => { const d = document.createElement('div'); d.className = 'lay ' + cls; root.insertBefore(d, anchor); return d; };
  const ring = '<svg viewBox="0 0 400 400"><circle cx="200" cy="200" r="196" fill="none" stroke="rgba(143,163,255,.18)" stroke-width="2"/>' +
    '<circle cx="200" cy="200" r="176" fill="none" stroke="rgba(143,163,255,.12)" stroke-width="1" stroke-dasharray="2 9"/>' +
    '<g class="a1"><path d="M200 4 A196 196 0 0 1 396 200" fill="none" stroke="#ffd6a6" stroke-width="4" stroke-linecap="round"/></g>' +
    '<g class="a2"><path d="M200 380 A180 180 0 0 1 20 200" fill="none" stroke="#8fa3ff" stroke-width="3" stroke-linecap="round"/></g>' +
    '<circle class="pl" cx="200" cy="200" r="196" fill="none" stroke="#ffd6a6" stroke-width="3" opacity="0"/></svg><div class="lb"></div>';

  // sort scene: positions
  const SC = {x: 900, y: 430}, SLOT0 = 520, LANE_Y = 430;
  const slotPos = s => { let x = SLOT0, w = 280; for (let k = 0; k < Math.floor(s); k++) { x -= w; w *= .8; } x -= w * (s - Math.floor(s)); return {x, y: LANE_Y - 16 * s, sc: Math.pow(.8, s), o: clamp(1 - .16 * s)}; };
  const binRowY = (bin, k) => (bin === 'up' ? 96 : 528) + 64 + 8 + k * 66;

  function buildSort(a) {
    const S = L.sort; S.innerHTML = '';
    mk('grid', '', S);
    mk('hd', `<div class="a">${a.tag}</div><div class="b">${a.title}</div><div class="c">${a.sub}</div>`, S);
    mk('lane', '', S);
    K.lnl = mk('lnl', `${a.wait}<b>0</b>`, S);
    K.ring = mk('ring', ring, S); K.ringLb = K.ring.querySelector('.lb');
    K.ck = mk('ck', a.checks.map(c => `<div><i></i><span>${c}</span></div>`).join(''), S); K.cks = [...K.ck.children];
    K.vd = mk('vd', '', S);
    K.bins = {};
    for (const b of ['up', 'dn']) {
      const B = mk('bin ' + b, `<div class="t">${b === 'up' ? '▲' : '▼'} ${a.bins[b].t}<small>${a.bins[b].s}</small><em>0</em></div><div class="rows"></div>`, S);
      K.bins[b] = {el: B, cnt: B.querySelector('em'), rows: B.querySelector('.rows')};
    }
    K.lsr = mk('lsr', '', S);
    K.cards = a.items.map(it => {
      const c = mk('cd' + (a.mode === 'wallet' ? ' w' : ''), `<div class="k">${it.kind}</div><div class="s">${it.lab}</div><div class="a">${it.ad}</div><div class="stp">${it.ok ? '✓' : '✕'}</div>`, S);
      const r = mk('row', `<i>${it.ok ? '✓' : '✕'}</i><b>${it.lab}</b><span>${it.why}</span>`, K.bins[it.ok ? 'up' : 'dn'].rows);
      return {c, r, stp: c.querySelector('.stp')};
    });
    mk('ft', a.foot, S);
  }

  function frameSort(t, a) {
    const S = L.sort;
    if (S.dataset.id !== String(a.t0)) { S.dataset.id = a.t0; buildSort(a); }
    const ki = expo(seg(t, a.t0, a.t0 + .35)), ko = eio(seg(t, a.t1 - .3, a.t1));
    S.style.opacity = 1;
    S.style.clipPath = `inset(0 ${((1 - ki) * 100).toFixed(2)}% 0 0)`;
    // punch on each verdict (a shake on the rejected ones)
    const lv = a.items.filter(x => t >= x.tV).pop(), pu = lv ? 1 - seg(t, lv.tV, lv.tV + .28) : 0;
    const jx = lv && !lv.ok ? Math.sin((t - lv.tV) * 95) * 7 * pu : 0;
    S.style.transform = `translateX(${jx.toFixed(1)}px) scale(${(1 + .06 * ko + .014 * pu).toFixed(4)})`;
    S.style.filter = ko > 0 ? `blur(${(ko * 14).toFixed(1)}px)` : '';
    if (ko > 0) S.style.opacity = 1 - ko;
    S.querySelector('.grid').style.transform = `translate(${((t * 30) % 60).toFixed(1)}px,${((t * 12) % 60).toFixed(1)}px)`;
    const it = a.items;
    // scanner ring spin + pulse on each verdict
    const sp = t * 120; K.ring.querySelector('.a1').setAttribute('transform', `rotate(${sp.toFixed(1)} 200 200)`); K.ring.querySelector('.a2').setAttribute('transform', `rotate(${(-sp * .7).toFixed(1)} 200 200)`);
    let active = -1, last = -1;
    it.forEach((x, i) => { if (t >= x.tGo) active = i; if (t >= x.tV) last = i; });
    const scanning = active >= 0 && t < it[active].tV;
    K.ringLb.textContent = scanning ? a.lbScan : last >= 0 ? a.lbDone : a.lbWait;
    const pv = last >= 0 ? seg(t, it[last].tV, it[last].tV + .45) : 1, pl = K.ring.querySelector('.pl');
    pl.setAttribute('opacity', (last >= 0 ? (1 - pv) : 0).toFixed(3)); pl.setAttribute('r', (196 + 40 * eout(pv)).toFixed(1));
    pl.setAttribute('stroke', last >= 0 && it[last].ok ? GR : RD);
    // check list of the item in the scanner (or the last one)
    const ci = active >= 0 ? active : -1;
    K.cks.forEach((d, j) => {
      let c = '';
      if (ci >= 0) {
        const x = it[ci], n = K.cks.length, t0 = x.tGo + .25, step = (x.tV - t0) / n;
        if (t >= x.tV) c = x.ok ? 'ok' : (x.fail === j ? 'no' : '');
        else if (x.ok && t >= t0 + step * (j + 1)) c = 'ok';
        else if (t >= t0 + step * j) c = 'on';
      }
      if (d.className !== c) d.className = c;
      d.querySelector('i').textContent = c === 'ok' ? '✓' : c === 'no' ? '✕' : '';
      d.querySelector('i').style.transform = c === 'on' ? `rotate(${((t * 720) % 360).toFixed(0)}deg)` : '';
    });
    // verdict chip under the ring
    if (last >= 0) {
      const x = it[last], kv = seg(t, x.tV, x.tV + .3), end = it[last + 1] ? it[last + 1].tV : a.t1;
      if (K.vd.dataset.id !== String(last)) { K.vd.dataset.id = last; K.vd.className = 'vd ' + (x.ok ? 'ok' : 'no'); K.vd.textContent = (x.ok ? '✓ ' : '✕ ') + x.vd; }
      const fade = t > end - .12 ? 1 - seg(t, end - .12, end) : 1;
      const sh = x.ok ? 0 : Math.sin((t - x.tV) * 70) * 10 * (1 - seg(t, x.tV + .05, x.tV + .45));
      K.vd.style.opacity = (clamp(back(kv)) * fade).toFixed(3);
      K.vd.style.transform = `translate(calc(-50% + ${sh.toFixed(1)}px),0) scale(${(1.35 - .35 * back(kv)).toFixed(3)})`;
    } else K.vd.style.opacity = 0;
    // laser over the card being scanned
    if (scanning) { const x = it[active], k = seg(t, x.tGo + .25, x.tV); K.lsr.style.opacity = (Math.sin(Math.PI * clamp(k * 1.05)) * .95).toFixed(3); K.lsr.style.top = (SC.y - 70 + 140 * (.5 - .5 * Math.cos(k * Math.PI * 2 * Math.max(1, Math.round((x.tV - x.tGo) / .5))))).toFixed(1) + 'px'; }
    else K.lsr.style.opacity = 0;
    // cards
    let waiting = 0;
    it.forEach((x, i) => {
      const {c, r, stp} = K.cards[i];
      let px, py, sc = 1, o = 1, rot = 0, z = 10 + (it.length - i);
      if (t < x.tGo + .3) {
        // in the queue: slot = items before me still waiting (smooth shift as each one leaves)
        let s = 0; for (let j = 0; j < i; j++) s += 1 - eio(seg(t, it[j].tGo, it[j].tGo + .3));
        const p = slotPos(s), ka = expo(seg(t, x.tIn, x.tIn + .4));
        if (t >= x.tGo) { const kg = eio(seg(t, x.tGo, x.tGo + .3)); px = p.x + (SC.x - p.x) * kg; py = p.y + (SC.y - p.y) * kg; sc = p.sc + (1.3 - p.sc) * kg; o = 1; z = 60; }
        else { px = -340 + (p.x + 340) * ka; py = p.y; sc = p.sc; o = p.o * clamp(ka * 3); rot = (1 - ka) * -8; if (t >= x.tIn) waiting++; }
        if (t < x.tIn) o = 0;
      } else if (t < x.tOut) { px = SC.x; py = SC.y; sc = 1.3; z = 60;
        if (t >= x.tV) { const kv = seg(t, x.tV, x.tV + .25); sc = 1.3 + .12 * Math.sin(Math.PI * kv); }
      } else {
        const kf = eio(seg(t, x.tOut, x.tOut + .38)), bin = x.ok ? 'up' : 'dn';
        const tx = 1570, ty = binRowY(bin, 0) + 30;
        const cx = (SC.x + tx) / 2, cy = Math.min(SC.y, ty) - 120 * (x.ok ? 1 : -.2);
        px = (1 - kf) * (1 - kf) * SC.x + 2 * (1 - kf) * kf * cx + kf * kf * tx; py = (1 - kf) * (1 - kf) * SC.y + 2 * (1 - kf) * kf * cy + kf * kf * ty;
        sc = 1.3 + (.45 - 1.3) * kf; o = 1 - seg(t, x.tOut + .26, x.tOut + .38); rot = (x.ok ? -6 : 8) * Math.sin(Math.PI * kf); z = 70;
      }
      c.style.opacity = o.toFixed(3); c.style.zIndex = z;
      c.style.transform = `translate(${px.toFixed(1)}px,${py.toFixed(1)}px) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(4)})`;
      const isV = t >= x.tV; c.classList.toggle(x.ok ? 'ok' : 'no', isV);
      const ks = seg(t, x.tV, x.tV + .22); stp.style.opacity = isV ? 1 : 0; stp.style.transform = `scale(${isV ? (1.8 - .8 * back(ks)).toFixed(3) : 0})`;
      // its row in the bin: appears when the card lands, shifts down as newer rows land on top
      const land = x.tOut + .3;
      if (t < land) { r.style.opacity = 0; }
      else {
        const bin = x.ok ? 'up' : 'dn';
        let k = 0; for (let j = i + 1; j < it.length; j++) if (it[j].ok === x.ok) k += eio(seg(t, it[j].tOut + .3, it[j].tOut + .55));
        const ka = expo(seg(t, land, land + .3));
        r.style.opacity = (ka * clamp(1 - (k - 4.2) * 2)).toFixed(3);
        r.style.transform = `translate(${((1 - ka) * 50).toFixed(1)}px,${(8 + k * 66).toFixed(1)}px)`;
        r.style.background = `rgba(${x.ok ? '63,208,143' : '255,93,108'},${(.035 + .22 * (1 - seg(t, land, land + .7))).toFixed(3)})`;
      }
    });
    K.lnl.querySelector('b').textContent = waiting;
    for (const b of ['up', 'dn']) {
      const n = it.filter(x => (x.ok === (b === 'up')) && t >= x.tOut + .3).length;
      if (K.bins[b].cnt.textContent !== String(n)) K.bins[b].cnt.textContent = n;
      const lastLand = Math.max(-9, ...it.filter(x => (x.ok === (b === 'up')) && t >= x.tOut + .3).map(x => x.tOut + .3));
      const pb = 1 - seg(t, lastLand, lastLand + .4);
      K.bins[b].cnt.style.transform = `scale(${(1 + .35 * pb).toFixed(3)})`;
      K.bins[b].el.style.transform = `scale(${(1 + .012 * pb).toFixed(4)})`;
    }
  }

  function frameKin(t, a) {
    const Kn = L.kin;
    if (Kn.dataset.id !== String(a.t0)) {
      Kn.dataset.id = a.t0; Kn.innerHTML = '';
      for (let i = 0; i < 7; i++) { const s = mk('st', '', Kn); s.style.top = (12 + i * 13) + '%'; }
      a.words.forEach(w => mk('w' + (w.g ? ' g' : ''), w.text, Kn));
      mk('lk', `<div class="a">${a.lk.a}</div><div class="b">${a.lk.b}</div><div class="c">${a.lk.c.map(x => `<span>${x}</span>`).join('')}</div>`, Kn);
    }
    const exit = eio(seg(t, a.t1 - .4, a.t1));
    Kn.style.opacity = t < a.t1 ? 1 : 0;
    Kn.style.clipPath = `inset(0 0 0 ${(exit * 100).toFixed(2)}%)`;
    [...Kn.querySelectorAll('.st')].forEach((s, i) => { const v = 900 + 260 * i; s.style.transform = `translateX(${(((t * v + i * 377) % 2600) - 1300).toFixed(0)}px) scaleX(${(.4 + (i % 3) * .3).toFixed(2)})`; s.style.opacity = .35 + .15 * (i % 2); });
    const ws = [...Kn.querySelectorAll('.w')];
    a.words.forEach((w, i) => {
      const e = ws[i], t0 = w.t, t1 = a.words[i + 1] ? a.words[i + 1].t : a.lk.t;
      if (t < t0 || t >= t1) { e.style.opacity = 0; return; }
      const k = seg(t, t0, t0 + .16), kz = seg(t, t0, t1);
      const rgb = (1 - expo(seg(t, t0, t0 + .3))) * 26;
      e.style.opacity = 1;
      e.style.transform = `translateY(-50%) scale(${(1.5 - .5 * expo(k) + .06 * kz).toFixed(4)}) skewX(${((1 - expo(k)) * -14).toFixed(2)}deg)`;
      e.style.filter = `blur(${((1 - expo(k)) * 14).toFixed(1)}px)`;
      e.style.textShadow = `${rgb.toFixed(1)}px 0 0 rgba(255,60,90,.75),${(-rgb).toFixed(1)}px 0 0 rgba(60,200,255,.75),0 0 60px rgba(120,150,255,.5)`;
    });
    const lk = Kn.querySelector('.lk'), kl = t >= a.lk.t ? 1 : 0;
    lk.style.opacity = kl;
    if (kl) {
      const a1 = lk.querySelector('.a'), b1 = lk.querySelector('.b'), c1 = lk.querySelector('.c');
      const ka = expo(seg(t, a.lk.t, a.lk.t + .35)); b1.style.transform = `scale(${(1.3 - .3 * ka + .04 * seg(t, a.lk.t, a.t1)).toFixed(4)})`; b1.style.filter = `blur(${((1 - ka) * 16).toFixed(1)}px)`; b1.style.opacity = ka;
      const kb = expo(seg(t, a.lk.t + .1, a.lk.t + .5)); a1.style.opacity = kb; a1.style.letterSpacing = (.9 - .4 * kb) + 'em';
      [...c1.children].forEach((s, i) => { const kc = back(seg(t, a.lk.t + .5 * (1 + i), a.lk.t + .5 * (1 + i) + .3)); s.style.opacity = clamp(kc); s.style.transform = `translateY(${((1 - clamp(kc)) * 20).toFixed(1)}px) scale(${(.8 + .2 * kc).toFixed(3)})`; });
    }
  }

  function frameSig(t, a) {
    const G = L.sig;
    if (G.dataset.id !== String(a.t0)) {
      G.dataset.id = a.t0; G.innerHTML = '';
      mk('h', a.head, G); mk('vs', '', G);
      for (const s of ['l', 'r']) {
        const col = mk('col ' + s, `<div class="t">${s === 'l' ? a.good : a.bad}</div><div class="ln"></div>`, G);
        (s === 'l' ? a.gl : a.bl).forEach(x => mk('chip', `<i>${s === 'l' ? '✓' : '✕'}</i><span>${x}</span>`, col));
      }
      mk('ft', a.foot, G);
    }
    const ki = expo(seg(t, a.t0, a.t0 + .35)), ko = eio(seg(t, a.t1 - .3, a.t1));
    G.style.opacity = t < a.t1 ? (1 - ko).toFixed(3) : 0;
    G.style.clipPath = `inset(0 0 ${((1 - ki) * 100).toFixed(2)}% 0)`;
    const cols = [...G.querySelectorAll('.col')];
    cols.forEach((col, ci) => {
      const kt = expo(seg(t, a.t0 + .1 + ci * .15, a.t0 + .5 + ci * .15));
      col.querySelector('.t').style.opacity = kt; col.querySelector('.t').style.transform = `translateX(${((1 - kt) * (ci ? 60 : -60)).toFixed(1)}px)`;
      col.querySelector('.ln').style.transform = `scaleX(${expo(seg(t, a.t0 + .3, a.t0 + .9)).toFixed(3)})`;
      [...col.querySelectorAll('.chip')].forEach((ch, i) => {
        const t0 = a.chipT[i * 2 + ci], k = seg(t, t0, t0 + .28), kb = back(k);
        const sh = ci ? Math.sin((t - t0) * 60) * 9 * (1 - seg(t, t0 + .05, t0 + .4)) : 0;
        ch.style.opacity = clamp(k * 2.5).toFixed(3);
        ch.style.transform = `translateX(${((1 - clamp(kb)) * (ci ? 120 : -120) + sh).toFixed(1)}px) scale(${(1.12 - .12 * kb).toFixed(3)})`;
        const glow = 1 - seg(t, t0 + .1, t0 + .6);
        ch.style.boxShadow = glow > 0 ? `0 0 ${(40 * glow).toFixed(0)}px ${ci ? 'rgba(255,60,80,.6)' : 'rgba(40,220,140,.55)'}` : 'none';
      });
    });
  }

  window.__flow = {
    init(events, texts, rootEl, before) {
      E = events; root = rootEl; anchor = before;
      const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
      L.kin = lay('kin'); L.sort = lay('srt'); L.sig = lay('sig');
    },
    frame(t) {
      const kn = E.find(a => a.k === 'kin');
      if (kn && t < kn.t1) frameKin(t, kn); else L.kin.style.opacity = 0;
      const so = E.filter(a => a.k === 'sort' && t >= a.t0 && t <= a.t1).pop();
      if (so) frameSort(t, so); else { L.sort.style.opacity = 0; }
      const sg = E.find(a => a.k === 'sig' && t >= a.t0 && t <= a.t1);
      if (sg) frameSig(t, sg); else L.sig.style.opacity = 0;
    }
  };
})();
