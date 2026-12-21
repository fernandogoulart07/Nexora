// Camada de efeitos (copiada do vídeo da FILA DO SCAN, out/scan-video/fx.js; as cenas novas ficam no flow.js) (só na gravação, por cima do site de verdade): cartões, títulos, legendas, o cursor
// da Mandy, clarões na batida, o selo TIME-LAPSE e a câmera (transform na tela aberta por cima: a fila #nxsc ou o terminal #mt).
// Tudo calculado a partir do tempo t do vídeo (determinístico). Ações no site (cliques, digitar, mandar, o relógio da fila,
// rolagem) também rodam daqui, no quadro certo.
(() => {
  const BEAT = .5;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
  const eout = k => 1 - Math.pow(1 - k, 3), eio = k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
  const expo = k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k), expio = k => k <= 0 ? 0 : k >= 1 ? 1 : k < .5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2;
  const back = k => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
  const EASE = {io: eio, expo: expio, back, out: eout};
  const W = 1920, H = 1080;
  // the camera moves the screen open on top (the queue, else the terminal) or, with el, a block of the page (a layer push-in)
  const camEl = () => { const q = document.getElementById('nxsc'); if (q && !q.hidden && window.NXSC && NXSC.open) return q; const m = document.getElementById('mt'); return m && m.classList.contains('on') ? m : null; };
  const isOv = n => n && (n.id === 'nxsc' || n.id === 'mt');
  let camNode = null;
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
#__fx .lt.r{left:auto;right:96px;text-align:right}#__fx .lt.r .ln{background:linear-gradient(270deg,var(--tc),transparent);transform-origin:100% 50%}
#__fx .cap{position:absolute;left:0;right:0;bottom:150px;text-align:center;opacity:0}
#__fx .cap .b{display:inline-block;padding:18px 40px 20px;border-radius:14px;background:rgba(3,5,14,.78);border:2px solid var(--tc);box-shadow:0 0 60px var(--tg),0 10px 40px rgba(0,0,0,.6);
  font:500 74px/1 var(--f1,sans-serif);letter-spacing:.08em;color:var(--tc);text-shadow:0 0 26px var(--tg)}
#__fx .cap .s{margin-top:16px;font:500 27px/1.2 var(--f2,monospace);letter-spacing:.2em;color:#f2f5ff;text-shadow:0 2px 12px rgba(0,0,0,.95),0 0 4px rgba(0,0,0,.9)}
#__fx .subt{position:absolute;left:0;right:0;bottom:56px;text-align:center;opacity:0}
#__fx .subt span{display:inline-flex;align-items:center;gap:14px;padding:11px 24px 12px;border-radius:40px;background:rgba(2,3,10,.74);border:1px solid rgba(255,214,166,.35);font:400 29px/1.2 var(--f2,monospace);color:#fff;letter-spacing:.02em}
#__fx .subt b{font:600 17px/1 var(--f2,monospace);letter-spacing:.24em;color:#ffd6a6}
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
#__fx .tl{position:absolute;left:56px;top:44px;display:flex;align-items:center;gap:18px;opacity:0;padding:14px 22px 14px 18px;border-radius:10px;background:rgba(3,5,14,.82);border:1.5px solid rgba(255,214,166,.6);box-shadow:0 0 40px rgba(255,170,90,.25)}
#__fx .tl .rec{width:16px;height:16px;border-radius:50%;background:#ff5d6c;box-shadow:0 0 14px #ff5d6c}
#__fx .tl .w{font:600 24px/1 var(--f2,monospace);letter-spacing:.3em;color:#ffd6a6}
#__fx .tl .x{font:500 24px/1 var(--f2,monospace);letter-spacing:.08em;color:#fff;padding:5px 10px;border-radius:5px;background:rgba(255,214,166,.14)}
#__fx .tl .c{font:400 40px/1 var(--f1,sans-serif);letter-spacing:.06em;color:#fff;min-width:150px;text-align:right;font-variant-numeric:tabular-nums}
#__fx .tl .c small{display:block;margin-top:5px;font:500 12px/1 var(--f2,monospace);letter-spacing:.26em;color:rgba(214,224,255,.75);text-align:right}
#cur{display:none!important}
`;
  function el(cls, html, parent) { const d = document.createElement('div'); d.className = cls; if (html) d.innerHTML = html; (parent || root).appendChild(d); return d; }
  const pic = (p) => { const B = window.__dv && __dv.v3.dvm && __dv.v3.dvm.B; return `<img src="${B ? B.webp[p] : ''}" alt="">`; };
  const glyph = '<svg class="gl" viewBox="0 0 92 92"><path d="M46 54L18 22M46 54L74 22M46 54V80" class="p"/><circle cx="18" cy="20" r="10"/><circle cx="74" cy="20" r="10"/><circle cx="46" cy="54" r="15"/><circle cx="46" cy="82" r="8"/></svg>';
  const xg = '<svg viewBox="0 0 24 24"><path d="M18.9 2H22l-7.6 8.7L23 22h-6.6l-5.2-6.8L5.2 22H2l8.1-9.3L1.5 2h6.8l4.7 6.2zm-1.2 18h1.8L7.4 3.9H5.5z"/></svg>';

  window.__fx = {
    init(events, texts) {
      E = events; C = texts;
      const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
      root = document.createElement('div'); root.id = '__fx'; document.body.appendChild(root);
      el('lay vig');
      C.intro = el('lay intro', `${glyph}<div class="sm"><i></i>${texts.introSm}<i></i></div><div class="big">${texts.introBig.map((w, i) => `<span class="${i === texts.introBig.length - 1 ? 'g' : ''}">${w}</span>`).join('')}</div><div class="sub">${texts.introSub}</div>`);
      C.sec = el('lay sec', '<div class="band"></div><div class="tx"><div class="b"></div><div class="s"></div></div>');
      window.__flow && __flow.init(events, texts, root, C.sec);
      C.lt = el('lt', '<div class="tag"></div><div class="sym"></div><div class="s"></div><div class="ln"></div>');
      C.cap = el('cap', '<div class="b"></div><div class="s"></div>');
      C.subt = el('subt', '<span><b>MANDY</b><em></em></span>');
      C.redv = el('lay redv'); C.grnv = el('lay grnv'); C.flash = el('lay flash');
      C.bug = el('bug', `<span>${texts.bug}</span><span class="d"><i></i><i></i><i></i><i></i></span>`);
      C.prog = el('prog');
      C.rip = el('rip', '<i></i>');
      C.cur = el('cur', `<svg viewBox="0 0 34 42"><path d="M3 2l26 22-12.4 1.6 7.6 13.6-5 2.6-7.4-13.8L3 36z" fill="#fff" stroke="#0a0d1c" stroke-width="2.2" stroke-linejoin="round"/></svg><div class="av">${pic(5)}</div><div class="nm">MANDY</div>`);
      C.fin = el('lay fin', `<div class="pf">${pic(17)}</div><div class="lg">NEXORA</div><div class="t1">${texts.finT1}</div><div class="t2">${texts.finT2}</div><div class="x">${xg}@nexora_Pons</div><div class="ft">${texts.finFt}</div>`);
      C.blk = el('lay blk');
      C.tl = el('tl', `<i class="rec"></i><span class="w">TIME-LAPSE</span><span class="x"></span><span class="c"><b></b><small>${texts.tlClock}</small></span>`);
      C.dur = texts.dur;
      // recording only: images decoded in sync (with decoding="async" a picture can be painted blank in a frame while it decodes)
      const sync = n => { if (n.nodeType !== 1) return; (n.tagName === 'IMG' ? [n] : n.querySelectorAll('img')).forEach(i => { i.decoding = 'sync'; }); };
      sync(document.body); new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(sync))).observe(document.body, {childList: true, subtree: true});
      return 'fx ok';
    },
    // the target point/rect of a spec, in screen coordinates (after the camera)
    rect(spec) {
      const R = els => { const rs = els.filter(Boolean).map(e => e.getBoundingClientRect()).filter(r => r.width); if (!rs.length) return null;
        const l = Math.min(...rs.map(r => r.left)), t = Math.min(...rs.map(r => r.top)), r = Math.max(...rs.map(r => r.right)), b = Math.max(...rs.map(r => r.bottom));
        return {l, t, r, b, w: r - l, h: b - t, cx: (l + r) / 2, cy: (t + b) / 2}; };
      const q = s => [...document.querySelectorAll(s)];
      if (spec.startsWith('sel:')) return R([document.querySelector(spec.slice(4))]);
      if (spec.startsWith('item:')) return R([document.querySelector(`#nxsc [data-a="open"][data-id="${spec.slice(5)}"]`)]);
      if (spec.startsWith('pt:')) { const [x, y] = spec.slice(3).split(',').map(Number); return {l: x, t: y, r: x, b: y, w: 0, h: 0, cx: x, cy: y}; }
      if (spec.startsWith('radar:')) { const sym = spec.slice(6), t = nxV3RadarList(100).find(t => t.sym === sym); return t ? R([document.querySelector(`[data-nx-v3-radar] [data-dv="${t.id}"]`)]) : null; }
      return null;
    },
    // camera that frames a target at scale s (unscaled overlay coords → translate), clamped so the overlay always covers the screen
    camFor(spec, s, node, hx) {
      if (spec === 'whole' || !node) return {s: 1, x: 0, y: 0};
      const r = this.rect(spec); if (!r) return null;
      const c = node === camNode ? cam : {s: 1, x: 0, y: 0};
      const nr = node.getBoundingClientRect(), ox = isOv(node) ? 0 : nr.left - c.x, oy = isOv(node) ? 0 : nr.top - c.y;
      const vx = hx ? nr.left + nr.width / 2 : r.cx;         // hx: centred on the block across, on the target down
      const ux = ox + (vx - ox - c.x) / c.s, uy = oy + (r.cy - oy - c.y) / c.s;
      let x = W / 2 - ox - s * (ux - ox), y = H / 2 - oy - s * (uy - oy);
      if (isOv(node)) { x = clamp(x, W - s * W, 0); y = clamp(y, H - s * H, 0); }
      return {s, x, y};
    },
    frame(t) {
      const out = {};
      // ---- actions
      for (const a of E) {
        if (a.done) continue;
        const at = a.t ?? a.t0;
        if (t + 1e-6 < at) continue;
        if (a.k === 'click') { const r = this.rect(a.tgt);
          const e = a.tgt.startsWith('sel:') ? document.querySelector(a.tgt.slice(4)) : a.tgt.startsWith('item:') ? document.querySelector(`#nxsc [data-a="open"][data-id="${a.tgt.slice(5)}"]`) : null;
          a.done = 1; a.pos = r ? [r.cx, r.cy] : [cur.x, cur.y]; e && e.click(); out.click = a.tgt; }
        else if (a.k === 'say') { a.done = 1; out.say = a.key; }
        else if (a.k === 'submit') { a.done = 1; const f = document.querySelector(a.form); f && f.requestSubmit(); out.click = 'submit'; }
        else if (a.k === 'esc') { a.done = 1; document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); }
        else if (a.k === 'cam') { const node = a.el ? document.querySelector(a.el) : camEl(); if (!node && a.tgt !== 'whole') continue;
          const nn = a.tgt === 'whole' ? camNode : node, to = this.camFor(a.tgt, a.s, nn, a.hx); if (!to) continue;
          a.done = 1; a.from = nn === camNode ? {...cam} : {s: 1, x: 0, y: 0}; a.to = to; a.start = t; a.node = nn; }
      }
      // ---- typing into an input (the address appears a few characters per frame, as fast typing)
      for (const a of E) if (a.k === 'type' && t >= a.t0 && !a.end) {
        const i = document.querySelector(a.sel); if (!i) continue;
        const n = Math.round(a.text.length * seg(t, a.t0, a.t1)); if (i.value !== a.text.slice(0, n)) { i.focus({preventScroll: true}); i.value = a.text.slice(0, n); i.dispatchEvent(new Event('input', {bubbles: true})); }
        if (t >= a.t1) a.end = 1;
      }
      // ---- queue clock: tau (real ms since the jobs entered the queue), piecewise linear; the queue is redrawn when it changes
      const tz = E.filter(a => a.k === 'tau' && t >= a.t0).pop();
      if (tz && window.__SCAN) {
        __SCAN.tau = Math.round(tz.from + (tz.to - tz.from) * seg(t, tz.t0, tz.t1));
        if (window.NXSC && NXSC.open && NXSC.render && NXSC.enabled !== false) {
          const sn = __SCAN.snapAt(__SCAN.tau), r = sn.running;
          const sig = [r && r.id, r && Math.round(r.progress * 300), r && r.stage, r && JSON.stringify(r.detail), r && r.etaSec, sn.waiting.map(j => j.id + j.startsInSec).join(), sn.recent.map(j => j.id).join(), NXSC.sel, Math.floor(__SCAN.tau / 60000)].join('|');
          if (sig !== this.sig) { this.sig = sig; NXSC.snap = sn; NXSC.enabled = true; NXSC.render(); }
        }
      }
      // ---- camera (last started move wins)
      const mv = E.filter(a => a.k === 'cam' && a.done && a.start <= t + 1e-6).pop();
      if (mv) { const k = (EASE[mv.ease] || expio)(seg(t, mv.start, mv.start + mv.dur)); cam = {s: mv.from.s + (mv.to.s - mv.from.s) * k, x: mv.from.x + (mv.to.x - mv.from.x) * k, y: mv.from.y + (mv.to.y - mv.from.y) * k}; }
      let ce = mv ? mv.node : null;
      if (isOv(ce) && ce !== camEl()) ce = camEl();               // the overlay under the camera closed: the next one up (or none)
      if (!ce || (mv && mv.node !== ce)) cam = {s: 1, x: 0, y: 0};
      const unz = n => { n.style.position = ''; n.style.zIndex = ''; n.style.backgroundColor = ''; n.style.boxShadow = ''; delete n.dataset.fxz; document.querySelectorAll('[data-fxcv]').forEach(a => { a.style.contentVisibility = ''; a.style.clipPath = ''; a.style.zIndex = ''; delete a.dataset.fxcv; }); };
      if (camNode && camNode !== ce) { camNode.style.transform = ''; if (camNode.dataset.fxz) unz(camNode); }
      camNode = ce;
      if (ce) {
        const id = cam.s === 1 && !cam.x && !cam.y;
        ce.style.transformOrigin = '0 0'; ce.style.transform = id ? '' : `translate(${cam.x.toFixed(2)}px,${cam.y.toFixed(2)}px) scale(${cam.s.toFixed(4)})`;
        // a block of the page: on top of its neighbours; while the push-in lasts its ancestors lose what clips it (content-visibility:auto
        // = paint containment, clip-path) and the stacking context it lives in goes above the fixed side columns
        if (!isOv(ce)) { if (!id && !ce.dataset.fxz) { ce.dataset.fxz = 1; if (getComputedStyle(ce).position === 'static') ce.style.position = 'relative'; ce.style.zIndex = '60'; ce.style.backgroundColor = 'rgb(5,8,22)'; ce.style.boxShadow = '0 0 0 1px rgba(143,163,255,.25),0 30px 120px rgba(0,0,0,.85)';
            for (let n = ce.parentElement; n && n !== document.body; n = n.parentElement) { const c = getComputedStyle(n);
              if (c.contentVisibility === 'auto' || c.clipPath !== 'none' || c.zIndex !== 'auto') { n.dataset.fxcv = 1; n.style.contentVisibility = 'visible'; n.style.clipPath = 'none'; if (c.zIndex !== 'auto') n.style.zIndex = '2000'; } } }
          if (id && ce.dataset.fxz) { unz(ce); } }
      }
      // ---- page scroll
      for (const a of E) if (a.k === 'scroll' && t >= a.t0 && !a.end) {
        if (a.y0 == null) a.y0 = scrollY;
        const k = eio(seg(t, a.t0, a.t1)); window.scrollTo({top: a.y0 + (a.y - a.y0) * k, behavior: 'instant'}); if (t >= a.t1) a.end = 1;
      }
      // ---- cursor
      const cu = E.filter(a => a.k === 'cur' && a.t <= t).pop(); cur.on = cu ? cu.on : 0;
      if (cu && cu.from && !cu.placed) { cu.placed = 1; cur.x = cu.from[0]; cur.y = cu.from[1]; }
      for (const a of E) if (a.k === 'move' && t >= a.t0 && t <= a.t1 + .02) {
        if (!a.fr) a.fr = [cur.x, cur.y];
        const r = this.rect(a.tgt); const to = r ? [r.cx + (a.dx || 0), r.cy + (a.dy || 0)] : (a.last || [cur.x, cur.y]); a.last = to;
        const k = expio(seg(t, a.t0, a.t1)), dx = to[0] - a.fr[0], dy = to[1] - a.fr[1], L = Math.hypot(dx, dy) || 1, bow = Math.sin(Math.PI * k) * (a.arc ?? .14) * L;
        cur.x = a.fr[0] + dx * k - dy / L * bow; cur.y = a.fr[1] + dy * k + dx / L * bow;
      }
      // follow a target while parked on it (the camera moves the page under the cursor)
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
        const kb = eout(seg(t, ic.t0 + BEAT * 6, ic.t0 + BEAT * 6 + .5)); sub.style.opacity = kb; sub.style.transform = `translateY(${(1 - kb) * 18}px)`;
        C.intro.querySelector('.big').style.transform = `scale(${1 + .035 * seg(t, ic.t0 + 1.5, ic.t1)})`;
      }
      // ---- section card
      const sc = E.filter(a => a.k === 'section' && t >= a.t0 - .01 && t <= a.t1).pop();
      if (sc) {
        if (C.sec.dataset.id !== String(sc.t0)) { C.sec.dataset.id = sc.t0; C.sec.querySelector('.b').textContent = sc.big; C.sec.querySelector('.s').textContent = sc.sub; C.sec.style.setProperty('--tc', sc.tone === 'bad' ? '#ff5d6c' : '#3fd08f'); C.sec.style.setProperty('--tg', sc.tone === 'bad' ? 'rgba(255,60,80,.45)' : 'rgba(40,220,140,.4)'); }
        const ki = expio(seg(t, sc.t0, sc.t0 + .3)), ko = expio(seg(t, sc.t1 - .3, sc.t1));
        C.sec.style.opacity = 1; const band = C.sec.querySelector('.band'), tx = C.sec.querySelector('.tx');
        band.style.transformOrigin = ko > 0 ? '100% 50%' : '0 50%';
        band.style.transform = `skewY(-3.5deg) scaleX(${ko > 0 ? 1 - ko : ki})`;
        tx.style.opacity = ki * (1 - ko); tx.style.transform = `skewY(-3.5deg) translateX(${((1 - ki) * -160 + ko * 160).toFixed(1)}px)`; tx.style.filter = `blur(${((1 - ki) + ko) * 10}px)`;
        C.sec.style.background = `rgba(2,3,10,${(.4 * ki * (1 - ko)).toFixed(3)})`;
      } else C.sec.style.opacity = 0;
      // ---- lower third (case / token label)
      const lt = E.filter(a => a.k === 'band' && t >= a.t0 && t <= a.t1).pop();
      if (lt) {
        if (C.lt.dataset.id !== String(lt.t0)) { C.lt.dataset.id = lt.t0; C.lt.querySelector('.tag').textContent = lt.tag; C.lt.querySelector('.sym').textContent = lt.sym; C.lt.querySelector('.s').textContent = lt.sub;
          C.lt.classList.toggle('r', lt.pos === 'r'); C.lt.style.setProperty('--tc', lt.tone === 'bad' ? '#ff5d6c' : '#3fd08f'); C.lt.style.setProperty('--tg', lt.tone === 'bad' ? 'rgba(255,60,80,.5)' : 'rgba(40,220,140,.45)'); }
        const ki = expo(seg(t, lt.t0 + .05, lt.t0 + .45)), ko = eio(seg(t, lt.t1 - .3, lt.t1));
        C.lt.style.opacity = ki * (1 - ko); const sd = lt.pos === 'r' ? -1 : 1; C.lt.style.transform = `translateX(${(sd * ((1 - ki) * -80 - ko * 40)).toFixed(1)}px)`;
        C.lt.querySelector('.tag').style.clipPath = lt.pos === 'r' ? `inset(0 0 0 ${((1 - ki) * 100).toFixed(1)}%)` : `inset(0 ${((1 - ki) * 100).toFixed(1)}% 0 0)`;
        C.lt.querySelector('.ln').style.transform = `scaleX(${expo(seg(t, lt.t0 + .2, lt.t0 + .8))})`;
      } else C.lt.style.opacity = 0;
      // ---- big caption (verdict / fact)
      const cp = E.filter(a => a.k === 'cap' && t >= a.t0 && t <= a.t1).pop();
      if (cp) {
        if (C.cap.dataset.id !== String(cp.t0)) {
          C.cap.dataset.id = cp.t0;
          let txt = cp.text || ''; if (cp.sel) { const e = document.querySelector(cp.sel); txt = e ? e.textContent.trim() : txt; }
          C.cap.querySelector('.b').textContent = txt; C.cap.querySelector('.s').textContent = cp.sub || '';
          const col = {ok: ['#3fd08f', 'rgba(40,220,140,.45)'], bad: ['#ff5d6c', 'rgba(255,60,80,.5)'], warn: ['#ff9a4a', 'rgba(255,140,60,.45)'], info: ['#ffd6a6', 'rgba(255,214,166,.4)']}[cp.tone] || ['#fff', 'rgba(255,255,255,.3)'];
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
      // ---- Mandy subtitle (hidden when her own bubble is big on screen)
      const sy = E.filter(a => a.k === 'say' && t >= a.t && t <= a.t + a.d + .25).pop();
      if (sy) {
        if (C.subt.dataset.id !== String(sy.t)) { C.subt.dataset.id = sy.t; C.subt.querySelector('em').textContent = sy.text; C.subt.querySelector('em').style.fontStyle = 'normal'; }
        const k = eout(seg(t, sy.t, sy.t + .2)) * (1 - seg(t, sy.t + sy.d + .05, sy.t + sy.d + .25));
        C.subt.style.opacity = k; C.subt.style.transform = `translateY(${(1 - k) * 10}px)`;
      } else C.subt.style.opacity = 0;
      // ---- flashes on the beat
      let fl = 0; for (const a of E) if (a.k === 'flash' && t >= a.t && t < a.t + .25) fl = Math.max(fl, (a.a ?? .5) * (1 - seg(t, a.t, a.t + .25)));
      C.flash.style.opacity = fl;
      // ---- bug (beat counter) and progress
      const bugOn = E.find(a => a.k === 'bug'); const kb = bugOn ? seg(t, bugOn.t0, bugOn.t0 + .4) * (1 - seg(t, bugOn.t1 - .3, bugOn.t1)) : 0;
      C.bug.style.opacity = kb; const bi = Math.floor(t / BEAT + 1e-6) % 4; C.bug.querySelectorAll('.d i').forEach((d, i) => d.classList.toggle('on', i === bi));
      C.prog.style.width = (100 * t / C.dur).toFixed(3) + '%'; C.prog.style.opacity = kb * .9;
      // ---- TIME-LAPSE badge: speed and the real time of the queue (since the address was sent)
      const tl = E.filter(a => a.k === 'lapse' && t >= a.t0 - .01 && t <= a.t1).pop();
      if (tl && window.__SCAN) {
        const k = expo(seg(t, tl.t0, tl.t0 + .3)) * (1 - eio(seg(t, tl.t1 - .25, tl.t1)));
        C.tl.style.opacity = k; C.tl.style.transform = `translateY(${((1 - k) * -24).toFixed(1)}px)`;
        C.tl.querySelector('.x').textContent = '×' + tl.x;
        const sec = Math.max(0, Math.round((__SCAN.tau - (tl.zero || 0)) / 1000));
        C.tl.querySelector('.c b').textContent = `${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}`;
        C.tl.querySelector('.rec').style.opacity = (t * 2) % 1 < .6 ? 1 : .25;
      } else C.tl.style.opacity = 0;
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
      const bk = E.filter(a => a.k === 'black').map(a => a.from + (a.to - a.from) * seg(t, a.t0, a.t1)).filter(v => v > 0);
      const blk = E.filter(a => a.k === 'black' && t >= a.t0).pop();
      C.blk.style.opacity = blk ? (blk.from + (blk.to - blk.from) * seg(t, blk.t0, blk.t1)) : 0;
      window.__flow && __flow.frame(t);
      out.cam = cam; out.cur = [Math.round(cur.x), Math.round(cur.y)];
      return out;
    }
  };
})();
