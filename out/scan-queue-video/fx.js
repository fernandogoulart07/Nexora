// Camada de efeitos do vídeo da FILA DO SCAN (cópia adaptada da do vídeo da CARTEIRA DO DEV) (só na gravação, por cima do site de verdade): cartões, títulos, legendas, o cursor da Mandy,
// clarões na batida e a câmera (transform no #mt e no #nxsc). Tudo calculado a partir do tempo t do vídeo (determinístico).
// Ações no site (cliques, falas da Mandy, rolagem) também rodam daqui, no quadro certo.
(() => {
  const BEAT = .5;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
  const eout = k => 1 - Math.pow(1 - k, 3), eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k), expio = k => k <= 0 ? 0 : k >= 1 ? 1 : k < .5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2;
  const back = k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
  const EASE = {io: eio, expo: expio, back, out: eout};
  const W = 1920, H = 1080;
  let E = [], C = {}, root, cam = {s: 1, x: 0, y: 0}, cur = {x: 1750, y: 1180, on: 0, press: 0};
  const css = `
#__fx{position:fixed;inset:0;z-index:2147483000;pointer-events:none;font-family:var(--f2,monospace);color:#eef2ff}
#__fx *{box-sizing:border-box}
#__fx .lay{position:absolute;inset:0;opacity:0}
#__fx .intro{background:radial-gradient(60% 55% at 50% 46%,rgba(40,60,170,.35),rgba(3,5,14,.0) 70%),rgba(2,3,10,.80);backdrop-filter:blur(9px);display:flex;flex-direction:column;align-items:center;justify-content:center}
#__fx .intro .gl{width:92px;height:92px;margin-bottom:34px}
#__fx .intro .gl circle{fill:#ffd6a6}#__fx .intro .gl path{stroke:#ffd6a6;stroke-width:3;fill:none}
#__fx .intro .sm{display:flex;align-items:center;gap:22px;font:500 22px/1 var(--f2,monospace);letter-spacing:.5em;color:#ffd6a6}
#__fx .intro .sm i{display:block;height:1.5px;width:120px;background:linear-gradient(90deg,transparent,#ffd6a6)}#__fx .intro .sm i:last-child{transform:scaleX(-1)}
#__fx .intro .big{margin-top:30px;display:flex;gap:.34em;font:300 158px/1 var(--f1,sans-serif);letter-spacing:.1em;color:#f6f8ff;text-shadow:0 0 34px rgba(120,150,255,.6),0 0 110px rgba(79,109,255,.45)}
#__fx .intro .big span{display:inline-block}
#__fx .intro .big span.g{color:#ffd6a6;text-shadow:0 0 34px rgba(255,214,166,.55),0 0 110px rgba(255,170,90,.35)}
#__fx .intro .sub{margin-top:40px;font:400 23px/1.4 var(--f2,monospace);letter-spacing:.14em;color:rgba(214,224,255,.86)}
#__fx .sec{display:flex;align-items:center;justify-content:center;background:rgba(2,3,10,.35)}
#__fx .sec .band{position:absolute;left:-40px;right:-40px;top:50%;height:250px;margin-top:-125px;transform:skewY(-3.5deg);background:linear-gradient(90deg,rgba(5,7,22,.95),rgba(9,12,34,.92));
  border-top:2px solid var(--tc);border-bottom:2px solid var(--tc);box-shadow:0 0 80px rgba(0,0,0,.6),0 0 40px var(--tg) inset}
#__fx .sec .tx{position:relative;text-align:center;transform:skewY(-3.5deg)}
#__fx .sec .b{font:300 124px/1 var(--f1,sans-serif);letter-spacing:.14em;margin-right:-.14em;color:#fff;text-shadow:0 0 40px var(--tg)}
#__fx .sec .s{margin-top:22px;font:500 24px/1 var(--f2,monospace);letter-spacing:.42em;margin-right:-.42em;color:var(--tc)}
#__fx .lt{position:absolute;left:96px;bottom:150px;opacity:0}
#__fx .lt .tag{display:inline-block;padding:9px 16px;background:var(--tc);color:#07080f;font:600 22px/1 var(--f2,monospace);letter-spacing:.24em}
#__fx .lt .sym{margin-top:14px;font:400 96px/1 var(--f1,sans-serif);letter-spacing:.06em;color:#fff;text-shadow:0 0 30px rgba(0,0,0,.9),0 0 50px var(--tg)}
#__fx .lt .s{margin-top:12px;font:500 26px/1 var(--f2,monospace);letter-spacing:.3em;color:var(--tc);text-shadow:0 0 18px rgba(0,0,0,.9)}
#__fx .lt .ln{height:3px;margin-top:18px;background:linear-gradient(90deg,var(--tc),transparent);transform-origin:0 50%}
#__fx .cap{position:absolute;left:0;right:0;bottom:150px;text-align:center;opacity:0}
#__fx .cap .b{display:inline-block;padding:18px 40px 20px;border-radius:14px;background:rgba(3,5,14,.78);border:2px solid var(--tc);box-shadow:0 0 60px var(--tg),0 10px 40px rgba(0,0,0,.6);
  font:500 74px/1 var(--f1,sans-serif);letter-spacing:.08em;color:var(--tc);text-shadow:0 0 26px var(--tg)}
#__fx .cap .s{margin-top:16px;font:500 27px/1.2 var(--f2,monospace);letter-spacing:.2em;color:#f2f5ff;text-shadow:0 2px 12px rgba(0,0,0,.95),0 0 4px rgba(0,0,0,.9)}
#__fx .subt{position:absolute;left:0;right:0;bottom:56px;text-align:center;opacity:0}
#__fx .subt span{display:inline-flex;align-items:center;gap:14px;padding:11px 24px 12px;border-radius:40px;background:rgba(2,3,10,.74);border:1px solid rgba(255,214,166,.35);font:400 29px/1.2 var(--f2,monospace);color:#fff;letter-spacing:.02em}
#__fx .subt em{display:block;min-width:0;text-align:inherit}
#__fx .subt b{flex:none;font:600 17px/1 var(--f2,monospace);letter-spacing:.24em;color:#ffd6a6}
#__fx .cur{position:absolute;left:0;top:0;width:0;height:0;opacity:0}
#__fx .cur svg{position:absolute;left:-3px;top:-2px;width:34px;height:42px;filter:drop-shadow(0 0 8px rgba(255,214,166,.7)) drop-shadow(0 3px 6px rgba(0,0,0,.6));transform-origin:3px 2px}
#__fx .cur .av{position:absolute;left:22px;top:30px;width:58px;height:58px;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 32%,#3550d8,#0b1040 72%);
  box-shadow:0 0 0 2.5px #ffd6a6,0 0 0 7px rgba(79,109,255,.22),0 0 22px rgba(79,109,255,.55)}
#__fx .cur .av img{position:absolute;width:421.5%;max-width:none;height:auto;left:-160.75%;top:17.7%}
#__fx .cur .nm{position:absolute;left:88px;top:47px;padding:4px 9px;border-radius:4px;background:rgba(3,5,14,.82);border:1px solid rgba(255,214,166,.55);font:600 14px/1 var(--f2,monospace);letter-spacing:.22em;color:#ffd6a6;white-space:nowrap}
#__fx .rip{position:absolute;width:0;height:0;opacity:0}
#__fx .rip i{position:absolute;left:-40px;top:-40px;width:80px;height:80px;border-radius:50%;border:3px solid #ffd6a6;box-shadow:0 0 20px rgba(255,214,166,.8)}
#__fx .flash{background:#cfe0ff;mix-blend-mode:screen}
#__fx .redv{background:radial-gradient(ellipse at 50% 50%,transparent 45%,rgba(255,40,60,.55))}
#__fx .grnv{background:radial-gradient(ellipse at 50% 50%,transparent 50%,rgba(40,220,140,.35))}
#__fx .vig{background:radial-gradient(ellipse at 50% 50%,transparent 62%,rgba(0,0,0,.42));opacity:1}
#__fx .bug{position:absolute;right:44px;top:34px;display:flex;align-items:center;gap:14px;opacity:0;font:500 15px/1 var(--f2,monospace);letter-spacing:.3em;color:#ffd6a6;
  padding:10px 14px;border-radius:6px;background:rgba(3,5,14,.72);border:1px solid rgba(255,214,166,.3)}
#__fx .bug .d{display:flex;gap:6px}#__fx .bug .d i{width:8px;height:8px;border-radius:50%;background:rgba(255,214,166,.25)}#__fx .bug .d i.on{background:#ffd6a6;box-shadow:0 0 10px #ffd6a6}
#__fx .prog{position:absolute;left:0;bottom:0;height:4px;background:linear-gradient(90deg,#4f6dff,#ffd6a6);box-shadow:0 0 12px rgba(255,214,166,.6);opacity:.9}
#__fx .fin{background:radial-gradient(60% 60% at 50% 45%,rgba(40,60,170,.42),rgba(3,5,14,0) 70%),#02030a;display:flex;flex-direction:column;align-items:center;justify-content:center}
#__fx .fin .pf{position:relative;width:230px;height:230px;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 32%,#3550d8,#0b1040 72%);box-shadow:0 0 0 4px #ffd6a6,0 0 0 14px rgba(79,109,255,.18),0 0 60px rgba(79,109,255,.6)}
#__fx .fin .pf img{position:absolute;width:421.5%;max-width:none;height:auto;left:-160.75%;top:17.7%}
#__fx .fin .lg{margin-top:44px;font:300 120px/1 var(--f1,sans-serif);letter-spacing:.42em;margin-right:-.42em;color:#f4f6ff;text-shadow:0 0 34px rgba(120,150,255,.55),0 0 90px rgba(79,109,255,.35)}
#__fx .fin .t1{margin-top:28px;font:500 40px/1 var(--f1,sans-serif);letter-spacing:.3em;margin-right:-.3em;color:#ffd6a6}
#__fx .fin .t2{margin-top:26px;font:400 26px/1.3 var(--f2,monospace);letter-spacing:.06em;color:rgba(230,236,255,.92)}
#__fx .fin .x{margin-top:34px;display:flex;align-items:center;gap:12px;padding:10px 20px;border:1px solid rgba(255,214,166,.45);border-radius:40px;font:500 26px/1 var(--f2,monospace);letter-spacing:.08em;color:#fff}
#__fx .fin .x svg{width:24px;height:24px;fill:#fff}
#__fx .fin .ft{position:absolute;bottom:46px;font:400 16px/1 var(--f2,monospace);letter-spacing:.34em;color:rgba(170,184,225,.65)}
#__fx .blk{background:#000}
#cur{display:none!important}

#__fx .lap{position:absolute;left:50%;top:30px;display:flex;align-items:center;gap:14px;padding:11px 20px 12px;border-radius:40px;background:rgba(3,5,14,.82);border:1px solid rgba(143,163,255,.55);
  box-shadow:0 0 30px rgba(79,109,255,.35);font:500 18px/1 var(--f2,monospace);letter-spacing:.2em;color:#cfd8ff;opacity:0;white-space:nowrap}
#__fx .lap .ff{font-style:normal;color:#8fa3ff}#__fx .lap b{font-weight:600;color:#fff;letter-spacing:.08em}#__fx .lap .c{color:#ffd6a6;font-variant-numeric:tabular-nums}
#__fx .lap.ok{border-color:rgba(255,214,166,.7)}
`;
  function el(cls, html, parent) { const d = document.createElement('div'); d.className = cls; if (html) d.innerHTML = html; (parent || root).appendChild(d); return d; }
  const glyph = '<svg class="gl" viewBox="0 0 92 92"><path d="M46 54L18 22M46 54L74 22M46 54V80" class="p"/><circle cx="18" cy="20" r="10"/><circle cx="74" cy="20" r="10"/><circle cx="46" cy="54" r="15"/><circle cx="46" cy="82" r="8"/></svg>';
  const xg = '<svg viewBox="0 0 24 24"><path d="M18.9 2H22l-7.6 8.7L23 22h-6.6l-5.2-6.8L5.2 22H2l8.1-9.3L1.5 2h6.8l4.7 6.2zm-1.2 18h1.8L7.4 3.9H5.5z"/></svg>';
  const mmss = s => { s = Math.max(0, Math.round(s)); return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); };
  const isOpen = () => !!(document.querySelector('#nxsc.on') || document.documentElement.classList.contains('mt-on') || document.body.classList.contains('mt-on'));
  const q1 = (sel) => { if (sel.startsWith('last:')) { const a = document.querySelectorAll(sel.slice(5)); return a[a.length - 1] || null; } return document.querySelector(sel); };

  window.__fx = {
    init(events, texts) {
      E = events; C = texts;
      const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
      root = document.createElement('div'); root.id = '__fx'; document.body.appendChild(root);
      const pic = p => `<img src="${texts.pics[p]}" alt="">`;
      el('lay vig');
      C.intro = el('lay intro', `${glyph}<div class="sm"><i></i>${texts.introSm}<i></i></div><div class="big">${texts.introBig.map((w, i) => `<span class="${i === texts.introBig.length - 1 ? 'g' : ''}">${w}</span>`).join('')}</div><div class="sub">${texts.introSub}</div>`);
      C.sec = el('lay sec', '<div class="band"></div><div class="tx"><div class="b"></div><div class="s"></div></div>');
      C.cap = el('cap', '<div class="b"></div><div class="s"></div>');
      C.subt = el('subt', '<span><b>MANDY</b><em></em></span>');
      C.lap = el('lap', '<i class="ff">⏩</i><span class="a"></span><b></b><span class="c"></span>');
      C.redv = el('lay redv'); C.grnv = el('lay grnv'); C.flash = el('lay flash');
      C.bug = el('bug', `<span>${texts.bug}</span><span class="d"><i></i><i></i><i></i><i></i></span>`);
      C.prog = el('prog');
      C.rip = el('rip', '<i></i>');
      C.cur = el('cur', `<svg viewBox="0 0 34 42"><path d="M3 2l26 22-12.4 1.6 7.6 13.6-5 2.6-7.4-13.8L3 36z" fill="#fff" stroke="#0a0d1c" stroke-width="2.2" stroke-linejoin="round"/></svg><div class="av">${pic('cur')}</div><div class="nm">MANDY</div>`);
      C.fin = el('lay fin', `<div class="pf">${pic('fin')}</div><div class="lg">NEXORA</div><div class="t1">${texts.finT1}</div><div class="t2">${texts.finT2}</div><div class="x">${xg}@nexora_Pons</div><div class="ft">${texts.finFt}</div>`);
      C.blk = el('lay blk');
      C.dur = texts.dur;
      const sync = n => { if (n.nodeType !== 1) return; (n.tagName === 'IMG' ? [n] : n.querySelectorAll('img')).forEach(i => { i.decoding = 'sync'; }); };
      sync(document.body); new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(sync))).observe(document.body, {childList: true, subtree: true});
      return 'fx ok';
    },
    rect(spec) {
      if (spec.startsWith('pt:')) { const [x, y] = spec.slice(3).split(',').map(Number); return {l: x, t: y, r: x, b: y, w: 0, h: 0, cx: x, cy: y}; }
      const els = spec.split(' + ').map(q1).filter(Boolean);
      const rs = els.map(e => e.getBoundingClientRect()).filter(r => r.width); if (!rs.length) return null;
      const l = Math.min(...rs.map(r => r.left)), t = Math.min(...rs.map(r => r.top)), r = Math.max(...rs.map(r => r.right)), b = Math.max(...rs.map(r => r.bottom));
      return {l, t, r, b, w: r - l, h: b - t, cx: (l + r) / 2, cy: (t + b) / 2};
    },
    camFor(spec, s) {
      if (spec === 'whole' || !isOpen()) return {s: 1, x: 0, y: 0};
      const r = this.rect(spec); if (!r) return null;
      const ux = (r.cx - cam.x) / cam.s, uy = (r.cy - cam.y) / cam.s;
      let x = W / 2 - s * ux, y = H / 2 - s * uy;
      x = clamp(x, W - s * W, 0); y = clamp(y, H - s * H, 0);
      return {s, x, y};
    },
    // ações no site (rodam antes do desenho do quadro; o gravador espera as microtarefas entre act e frame)
    act(t) {
      window.__VT = t; const out = {};
      for (const a of E) {
        if (a.done) continue;
        const at = a.t ?? a.t0;
        if (t + 1e-6 < at) continue;
        if (a.k === 'click') { const r = this.rect(a.tgt), e = q1(a.tgt.split(' + ')[0]); a.done = 1; a.pos = r ? [r.cx, r.cy] : [cur.x, cur.y]; if (e) { e.focus && e.focus({preventScroll: true}); e.click(); } out.click = a.tgt + (e ? '' : ' (não achei)'); }
        else if (a.k === 'paste') { a.done = 1; const e = q1(a.sel); if (e) { e.focus({preventScroll: true}); e.value = a.text; e.dispatchEvent(new Event('input', {bubbles: true})); } out.paste = !!e; }
        else if (a.k === 'call') { a.done = 1; out.call = a.fn;
          if (a.fn === 'refresh') NXSC.refresh();
          else if (a.fn.startsWith('done:')) { const r = __MOCK('?id=' + a.fn.slice(5), {}); r.job && NXSC.__done(r.job); }
          else if (a.fn === 'closeq') NXSC.closeQ();
        }
        else if (a.k === 'cam') { if (!isOpen() && a.tgt !== 'whole') continue; const to = this.camFor(a.tgt, a.s); if (!to) continue; a.done = 1; a.from = {...cam}; a.to = to; a.start = t; }
      }
      return out;
    },
    frame(t) {
      const out = {};
      // ---- camera (last started move wins), on the terminal and on the queue together
      const mv = E.filter(a => a.k === 'cam' && a.done && a.start <= t + 1e-6).pop();
      if (mv) { const k = (EASE[mv.ease] || expio)(seg(t, mv.start, mv.start + mv.dur)); cam = {s: mv.from.s + (mv.to.s - mv.from.s) * k, x: mv.from.x + (mv.to.x - mv.from.x) * k, y: mv.from.y + (mv.to.y - mv.from.y) * k}; }
      if (!isOpen()) cam = {s: 1, x: 0, y: 0};
      const tr = cam.s === 1 && !cam.x && !cam.y ? '' : `translate(${cam.x.toFixed(2)}px,${cam.y.toFixed(2)}px) scale(${cam.s.toFixed(4)})`;
      for (const id of ['mt', 'nxsc']) { const n = document.getElementById(id); if (n) { n.style.transformOrigin = '0 0'; n.style.transform = tr; } }
      // the live panel is a fixed box in the corner: same camera, with the origin moved to the top-left of the screen
      const lv = document.getElementById('nxlv');
      if (lv && !lv.hidden) { if (tr && lv.classList.contains('on')) { lv.style.transformOrigin = `${-lv.offsetLeft}px ${-lv.offsetTop}px`; lv.style.transform = tr; } else { lv.style.transform = ''; lv.style.transformOrigin = ''; } }
      // ---- the queue: running card and waiting times follow the video clock (smooth; the list itself only changes on refresh)
      const snap = window.__Q && __Q.snap(t);
      const curEl = document.querySelector('#nxsc .nxsc-cur');
      if (snap && snap.running && curEl && curEl.getAttribute('data-id') === snap.running.id) {
        const r = snap.running, bar = curEl.querySelector('.nxsc-bar i'), stt = curEl.querySelector('.nxsc-st'), eta = curEl.querySelector('.nxsc-eta');
        if (bar) bar.style.width = Math.round(Math.max(3, Math.min(100, 100 * r.progress))) + '%';
        if (stt && stt.lastChild) stt.lastChild.textContent = __Q.stageText(r);
        if (eta) eta.textContent = __Q.mins(r.etaSec) + ' left';
      }
      // the live panel: bar, stage and time left follow the video clock too (its facts come from its own ?id= polls)
      const lvj = window.NXSC && NXSC.lv && NXSC.lv.open && NXSC.lv.job;
      if (snap && snap.running && lvj && lvj.status === 'running' && lvj.id === snap.running.id && NXSC.lv.el) {
        const r = snap.running, P = NXSC.lv.el, bar = P.querySelector('.lv-pg .nxsc-bar i'), stt = P.querySelector('.lv-st span'), eta = P.querySelector('.lv-st em');
        const dp = r.live && r.live.deep;
        if (bar) bar.style.width = Math.round(Math.max(3, Math.min(100, 100 * r.progress))) + '%';
        if (stt) stt.textContent = __Q.stageText(r) + (dp && dp.found != null && !dp.status ? ' · linked wallets found: ' + dp.found : '');
        if (eta) eta.textContent = __Q.mins(r.etaSec) + ' left';
      }
      if (snap) for (const w of snap.waiting) { const b = document.querySelector(`#nxsc .nxsc-wait [data-id="${w.id}"] .nxsc-eta`); if (b) b.textContent = 'starts in ' + __Q.mins(w.startsInSec); }
      // ---- a new row slides in
      for (const a of E) if (a.k === 'slide' && t >= a.t && t < a.t + 1.2) { const e = q1(a.sel); if (e) { const k = expo(seg(t, a.t, a.t + .55)); e.style.transform = `translateX(${((1 - k) * 120).toFixed(1)}px)`; e.style.opacity = k.toFixed(3);
        e.style.boxShadow = `0 0 0 ${(2 * (1 - seg(t, a.t + .4, a.t + 1.2))).toFixed(2)}px rgba(255,214,166,.8), 0 0 ${(30 * (1 - seg(t, a.t + .4, a.t + 1.2))).toFixed(1)}px rgba(255,214,166,.45)`; } }
      // ---- scroll inside an element
      for (const a of E) if (a.k === 'escroll' && t >= a.t0 && !a.end) { const e = q1(a.sel); if (!e) continue; if (a.y0 == null) a.y0 = e.scrollTop; const k = eio(seg(t, a.t0, a.t1)); e.scrollTop = a.y0 + (a.y - a.y0) * k; if (t >= a.t1) a.end = 1; }
      // ---- cursor
      const ce = E.filter(a => a.k === 'cur' && a.t <= t).pop(); cur.on = ce ? ce.on : 0;
      if (ce && ce.from && !ce.placed) { ce.placed = 1; cur.x = ce.from[0]; cur.y = ce.from[1]; }
      for (const a of E) if (a.k === 'move' && t >= a.t0 && t <= a.t1 + .02) {
        if (!a.fr) a.fr = [cur.x, cur.y];
        const r = this.rect(a.tgt); const to = r ? [r.cx + (a.dx || 0), r.cy + (a.dy || 0)] : (a.last || [cur.x, cur.y]); a.last = to;
        const k = expio(seg(t, a.t0, a.t1)), dx = to[0] - a.fr[0], dy = to[1] - a.fr[1], L = Math.hypot(dx, dy) || 1, bow = Math.sin(Math.PI * k) * (a.arc ?? .14) * L;
        cur.x = a.fr[0] + dx * k - dy / L * bow; cur.y = a.fr[1] + dy * k + dx / L * bow;
      }
      const hold = E.filter(a => a.k === 'move' && t > a.t1 + .02 && a.stick && t < a.stick).pop();
      if (hold) { const r = this.rect(hold.tgt); if (r) { cur.x = r.cx + (hold.dx || 0); cur.y = r.cy + (hold.dy || 0); } }
      const lc = E.filter(a => a.k === 'click' && a.done && t >= a.t).pop();
      const press = lc ? Math.max(0, 1 - Math.abs((t - lc.t) / .09)) : 0;
      C.cur.style.opacity = cur.on;
      C.cur.style.transform = `translate(${cur.x.toFixed(1)}px,${cur.y.toFixed(1)}px)`;
      C.cur.querySelector('svg').style.transform = `scale(${1 - .22 * press})`;
      if (lc && t - lc.t < .5) { const k = seg(t, lc.t, lc.t + .5); C.rip.style.opacity = 1 - k; C.rip.style.transform = `translate(${lc.pos[0]}px,${lc.pos[1]}px)`; C.rip.firstChild.style.transform = `scale(${.2 + 1.3 * eout(k)})`; }
      else C.rip.style.opacity = 0;
      // ---- intro card
      const ic = E.find(a => a.k === 'card');
      if (ic) {
        const exit = expio(seg(t, ic.t1 - .5, ic.t1));
        C.intro.style.opacity = t < ic.t1 ? 1 : 0;
        C.intro.style.clipPath = `inset(0 0 ${(exit * 100).toFixed(2)}% 0)`;
        C.intro.style.transform = `translateY(${(-exit * 60).toFixed(1)}px)`;
        const gl = C.intro.querySelector('.gl'), sm = C.intro.querySelector('.sm'), big = [...C.intro.querySelectorAll('.big span')], sub = C.intro.querySelector('.sub');
        const kg = expo(seg(t, ic.t0, ic.t0 + .45)); gl.style.opacity = kg; gl.style.transform = `scale(${.6 + .4 * kg}) rotate(${(1 - kg) * -40}deg)`;
        const ks = expo(seg(t, ic.t0 + .1, ic.t0 + .6)); sm.style.opacity = ks; sm.style.letterSpacing = (.9 - .4 * ks) + 'em';
        big.forEach((s, i) => { const t0 = ic.t0 + BEAT * (2 + i); const k = expo(seg(t, t0, t0 + .28)); s.style.opacity = k; s.style.transform = `scale(${1.45 - .45 * k})`; s.style.filter = `blur(${(1 - k) * 18}px)`; });
        const kb = eout(seg(t, ic.t0 + BEAT * 5, ic.t0 + BEAT * 5 + .5)); sub.style.opacity = kb; sub.style.transform = `translateY(${(1 - kb) * 18}px)`;
        C.intro.querySelector('.big').style.transform = `scale(${1 + .035 * seg(t, ic.t0 + 1.5, ic.t1)})`;
      }
      // ---- section card
      const sc = E.filter(a => a.k === 'section' && t >= a.t0 - .01 && t <= a.t1).pop();
      if (sc) {
        if (C.sec.dataset.id !== String(sc.t0)) { C.sec.dataset.id = sc.t0; C.sec.querySelector('.b').textContent = sc.big; C.sec.querySelector('.s').textContent = sc.sub;
          const col = {ok: ['#3fd08f', 'rgba(40,220,140,.4)'], bad: ['#ff5d6c', 'rgba(255,60,80,.45)'], info: ['#ffd6a6', 'rgba(255,214,166,.4)']}[sc.tone] || ['#ffd6a6', 'rgba(255,214,166,.4)'];
          C.sec.style.setProperty('--tc', col[0]); C.sec.style.setProperty('--tg', col[1]); }
        const ki = expio(seg(t, sc.t0, sc.t0 + .3)), ko = expio(seg(t, sc.t1 - .3, sc.t1));
        C.sec.style.opacity = 1; const band = C.sec.querySelector('.band'), tx = C.sec.querySelector('.tx');
        band.style.transformOrigin = ko > 0 ? '100% 50%' : '0 50%';
        band.style.transform = `skewY(-3.5deg) scaleX(${ko > 0 ? 1 - ko : ki})`;
        tx.style.opacity = ki * (1 - ko); tx.style.transform = `skewY(-3.5deg) translateX(${((1 - ki) * -160 + ko * 160).toFixed(1)}px)`; tx.style.filter = `blur(${((1 - ki) + ko) * 10}px)`;
        C.sec.style.background = `rgba(2,3,10,${(.4 * ki * (1 - ko)).toFixed(3)})`;
      } else C.sec.style.opacity = 0;
      // ---- big caption
      const cp = E.filter(a => a.k === 'cap' && t >= a.t0 && t <= a.t1).pop();
      if (cp) {
        if (C.cap.dataset.id !== String(cp.t0)) {
          C.cap.dataset.id = cp.t0;
          C.cap.querySelector('.b').textContent = cp.text || ''; C.cap.querySelector('.s').textContent = cp.sub || '';
          const col = {ok: ['#3fd08f', 'rgba(40,220,140,.45)'], bad: ['#ff5d6c', 'rgba(255,60,80,.5)'], warn: ['#ffbe6e', 'rgba(255,170,80,.45)'], info: ['#ffd6a6', 'rgba(255,214,166,.4)']}[cp.tone] || ['#fff', 'rgba(255,255,255,.3)'];
          C.cap.style.setProperty('--tc', col[0]); C.cap.style.setProperty('--tg', col[1]);
        }
        const ki = (cp.tone === 'ok' || cp.tone === 'bad' ? back : expo)(seg(t, cp.t0, cp.t0 + .3)), ko = eio(seg(t, cp.t1 - .25, cp.t1));
        const sh = cp.tone === 'bad' ? Math.sin((t - cp.t0) * 70) * 14 * (1 - seg(t, cp.t0 + .05, cp.t0 + .5)) : 0;
        C.cap.style.opacity = clamp(ki) * (1 - ko);
        C.cap.querySelector('.b').style.transform = `translateX(${sh.toFixed(1)}px) scale(${(1.5 - .5 * ki).toFixed(3)})`;
        C.cap.querySelector('.b').style.filter = `blur(${(clamp(1 - ki) * 10).toFixed(1)}px)`;
        const k2 = eout(seg(t, cp.t0 + .2, cp.t0 + .55)); C.cap.querySelector('.s').style.opacity = k2; C.cap.querySelector('.s').style.transform = `translateY(${(1 - k2) * 14}px)`;
        C.redv.style.opacity = cp.tone === 'bad' ? .9 * (1 - seg(t, cp.t0, cp.t0 + .7)) : 0;
        C.grnv.style.opacity = cp.tone === 'ok' ? .8 * (1 - seg(t, cp.t0, cp.t0 + .8)) : 0;
      } else { C.cap.style.opacity = 0; C.redv.style.opacity = 0; C.grnv.style.opacity = 0; }
      // ---- Mandy subtitle (higher while the toast is on screen)
      const sy = E.filter(a => a.k === 'say' && t >= a.t && t <= a.t + a.d + .25).pop();
      if (sy) {
        if (C.subt.dataset.id !== String(sy.t)) { C.subt.dataset.id = sy.t; C.subt.querySelector('em').textContent = sy.text; C.subt.querySelector('em').style.fontStyle = 'normal';
          // side 'l': bottom-left, narrower (the live panel takes the right side of the screen)
          const L = sy.side === 'l', sp = C.subt.querySelector('span'); C.subt.style.textAlign = L ? 'left' : 'center'; C.subt.style.left = L ? '64px' : '0'; C.subt.style.right = L ? 'auto' : '0';
          sp.style.maxWidth = L ? '1120px' : '1640px'; sp.style.borderRadius = sy.text.length > (L ? 60 : 95) ? '18px' : '40px'; }
        const k = eout(seg(t, sy.t, sy.t + .2)) * (1 - seg(t, sy.t + sy.d + .05, sy.t + sy.d + .25));
        const up = document.querySelector('#nxsc-toast.on') ? 70 : 0;
        C.subt.style.opacity = k; C.subt.style.transform = `translateY(${((1 - k) * 10 - up).toFixed(1)}px)`;
      } else C.subt.style.opacity = 0;
      // ---- timelapse pill: real analysis time of the running job
      const lp = E.filter(a => a.k === 'lapse' && t >= a.t0 && t <= a.t1).pop();
      if (lp && window.__Q) {
        const r = __QCFG.runs[lp.run], el = __Q.elapsed(r, t), fin = t >= r.lap1;
        C.lap.querySelector('.a').textContent = fin ? C.lapDone : C.lapOn;
        C.lap.querySelector('b').textContent = lp.sym;
        C.lap.querySelector('.c').textContent = (fin ? C.lapIn + ' ' : C.lapTime + ' ') + mmss(el);
        C.lap.classList.toggle('ok', fin);
        const k = expo(seg(t, lp.t0, lp.t0 + .35)) * (1 - eio(seg(t, lp.t1 - .3, lp.t1)));
        C.lap.style.opacity = k; C.lap.style.transform = `translate(-50%, ${((1 - k) * -20).toFixed(1)}px)`;
        C.lap.querySelector('.ff').style.opacity = fin ? 0 : .55 + .45 * Math.abs(Math.sin(t * 6));
      } else C.lap.style.opacity = 0;
      // ---- flashes on the beat
      let fl = 0; for (const a of E) if (a.k === 'flash' && t >= a.t && t < a.t + .25) fl = Math.max(fl, (a.a ?? .5) * (1 - seg(t, a.t, a.t + .25)));
      C.flash.style.opacity = fl;
      // ---- bug and progress
      const bugOn = E.find(a => a.k === 'bug'); const kb = bugOn ? seg(t, bugOn.t0, bugOn.t0 + .4) * (1 - seg(t, bugOn.t1 - .3, bugOn.t1)) : 0;
      C.bug.style.opacity = kb; const bi = Math.floor(t / BEAT + 1e-6) % 4; C.bug.querySelectorAll('.d i').forEach((d, i) => d.classList.toggle('on', i === bi));
      C.prog.style.width = (100 * t / C.dur).toFixed(3) + '%'; C.prog.style.opacity = kb * .9;
      // ---- final card
      const fn = E.find(a => a.k === 'final');
      if (fn && t >= fn.t0) {
        C.fin.style.opacity = expo(seg(t, fn.t0, fn.t0 + .35));
        const parts = [...C.fin.children];
        parts.forEach((p, i) => { if (p.classList.contains('ft')) { p.style.opacity = seg(t, fn.t0 + BEAT * 6, fn.t0 + BEAT * 7); return; }
          const t0 = fn.t0 + BEAT * (i === 0 ? 0 : 1 + i * .5), k = (i === 0 ? back : expo)(seg(t, t0, t0 + .35)); p.style.opacity = clamp(k); p.style.transform = `translateY(${((1 - clamp(k)) * 26).toFixed(1)}px) scale(${(i === 0 ? .7 + .3 * k : 1).toFixed(3)})`; });
        const pf = C.fin.querySelector('.pf'); const pb = Math.max(0, 1 - ((t - fn.t0) % BEAT) / .2) * (t > fn.t0 + .5 ? 1 : 0);
        pf.style.boxShadow = `0 0 0 4px #ffd6a6,0 0 0 ${14 + 10 * pb}px rgba(79,109,255,${.18 + .2 * pb}),0 0 ${60 + 40 * pb}px rgba(79,109,255,.6)`;
      } else C.fin.style.opacity = 0;
      const blk = E.filter(a => a.k === 'black' && t >= a.t0).pop();
      C.blk.style.opacity = blk ? (blk.from + (blk.to - blk.from) * seg(t, blk.t0, blk.t1)) : 0;
      out.cam = cam; out.cur = [Math.round(cur.x), Math.round(cur.y)];
      return out;
    }
  };
})();
