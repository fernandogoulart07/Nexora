// Three ways out of MANDY FILES, each one single gesture that takes the office away and leaves the site. Drawn as f(u), u = 0…1, on the two real pictures.
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sg = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k, io = k => k * k * (3 - 2 * k), inn = (k, p = 2) => k ** p, out = (k, p = 3) => 1 - (1 - k) ** p;
const D = {pc: {W: 1440, H: 810, face: [240, 292], r: 118}, tel: {W: 390, H: 664, face: [99, 128], r: 56}}, HATS = [];
const E = {
  hat: {n: 1, name: 'The Hat', d: .5, say: 'She throws the hat. It sweeps the office away.',
    make: s => { s.h2 = s.add('div', 'hat'); s.h1 = s.add('canvas', 'hat'); s.h1.width = s.h1.height = 1000; },
    f: (s, u) => { const {W, H} = s, S = Math.max(H * 2.35, W * 1.0), k = mix(u, io(u), .25), x0 = -S * .50, x1 = W + S * .52, x = mix(x0, x1, k), y = mix(H * .60, H * .43, k), z = mix(.94, 1.08, u), c = s.h1.getContext('2d'), im = HATS[Math.round(u * (HATS.length - 1))], a = -.13;
      c.clearRect(0, 0, 1000, 1000); c.drawImage(im, 0, 0, 1000, 1000);
      s.h1.style.cssText = `width:${S}px;height:${S}px;transform:translate(${x - S / 2}px,${y - S / 2}px) scale(${z})`;
      s.h2.style.cssText = `width:${S}px;height:${S}px;transform:translate(${x - S / 2 + S * .03}px,${y - S / 2 + S * .07}px) scale(${z * 1.02},${z * .82}) rotate(-9deg);background:radial-gradient(closest-side,rgba(0,0,0,.85) 62%,transparent 88%)`;
      const cut = yy => x + (yy - y) * a; s.off.style.clipPath = `polygon(${cut(0)}px 0,${Math.max(W, cut(0)) + 9}px 0,${Math.max(W, cut(H)) + 9}px ${H}px,${cut(H)}px ${H}px)`; }},
  photo: {n: 2, name: 'The Photograph', d: .6, say: 'A flash. The office becomes a photograph and is tossed aside.',
    make: s => { s.bd = s.add('div', 'bd', s.off); s.fl = s.add('div', 'fl'); s.dk = s.add('div', 'dk', null, s.off); },
    f: (s, u) => { const {W, H} = s, t = u * .6, a = out(sg(t, .035, .24), 3), b = inn(sg(t, .25, .6), 2.1), m = Math.min(W, H), z = mix(1, W > H ? .60 : .66, a) * mix(1, .86, b), fl = t < .035 ? t / .035 : Math.exp(-(t - .035) / .055);
      s.dk.style.cssText = `background:#000;opacity:${.62 * (1 - io(sg(t, .22, .5)))}`;
      s.off.style.transform = `perspective(${1.6 * Math.max(W, H)}px) translate(${-b * W * (W > H ? .82 : 1.25)}px,${-a * H * .012 - b * H * (W > H ? .62 : .5)}px) rotateY(${-b * 34}deg) rotateX(${b * 22}deg) rotate(${-4.5 * a - 27 * b}deg) scale(${z})`;
      const w = m * .042 * a; s.bd.style.cssText = `position:absolute;inset:${-w}px ${-w}px ${-w * 3.1}px;width:auto;height:auto;box-sizing:border-box;border:solid #f1e7d2;border-width:${w + 1}px ${w + 1}px ${w * 3.1 + 1}px;box-shadow:0 ${26 * a}px ${70 * a}px rgba(0,0,0,.75)`;
      s.bg.style.filter = `sepia(${.35 * a}) contrast(${1 + .1 * a}) brightness(${1 + .9 * fl * (t > .035)})`;
      s.fl.style.cssText = `background:radial-gradient(80% 90% at 50% 45%,#fffaf0,#ffe9c4 60%,#f6cf94);opacity:${.94 * fl}`; }},
  folder: {n: 3, name: 'The Folder', d: .6, say: 'The folder shuts on the office and drops off the screen.',
    make: s => { s.all = s.add('div', 'all'); s.all.style.transformStyle = 'preserve-3d'; s.all.append(s.off); s.sh = s.add('div', 'sh', s.all); s.cv = s.add('div', 'cv', s.all); s.cv.style.background = `url(/x/${s.n}-cover.jpg) 0 0/100% 100%`; s.dk = s.add('div', 'dk', null, s.all); },
    f: (s, u) => { const {W, H} = s, t = u * .6, a = inn(sg(t, 0, .2), 1.5), hit = sg(t, .2, .30), b = inn(sg(t, .28, .6), 2), P = 1.9 * Math.max(W, H);
      s.el.style.perspective = P + 'px'; const z = mix(1, .90, out(sg(t, .19, .30), 3)) - .018 * Math.sin(hit * Math.PI);
      s.dk.style.cssText = `background:#000;opacity:${.7 * (1 - io(sg(t, .27, .55)))}`;
      s.all.style.transform = `translate(${b * W * .10}px,${b * H * 1.35}px) rotate(${1.1 * sg(t, .19, .3) + 9 * b}deg) scale(${z})`; s.all.style.boxShadow = `0 24px 80px rgba(0,0,0,${.8 * sg(t, .19, .26)})`;
      s.cv.style.transformOrigin = '0 50%'; s.cv.style.transform = `rotateY(${-90 * (1 - a)}deg)`; s.cv.style.filter = `brightness(${mix(.42, 1, a)})`; s.cv.style.backfaceVisibility = 'visible';
      s.sh.style.cssText = `background:linear-gradient(90deg,rgba(0,0,0,.92),rgba(0,0,0,.75) ${a * 100}%,transparent ${a * 100 + 28}%)`; }},
  iris: {n: 4, name: 'The Last Frame', d: .62,
    make: s => { s.k = s.add('div', 'k'); },
    f: (s, u) => { const {W, H, face: [x, y], r} = s, t = u * .62, R = Math.hypot(Math.max(x, W - x), Math.max(y, H - y)) * 1.06; let q, on = t < .385;
      if (on) q = t < .25 ? mix(R, r, io(sg(t, 0, .25)) ** .72) : t < .315 ? r * (1 + .05 * sg(t, .25, .315)) : mix(r * 1.05, 0, inn(sg(t, .315, .375), 2)); else q = mix(0, R, inn(sg(t, .395, .62), 1.9));
      s.off.style.visibility = on ? 'visible' : 'hidden'; s.k.style.cssText = `background:radial-gradient(circle at ${x}px ${y}px,transparent ${Math.max(0, q - 3)}px,#000 ${q + 1.5}px)`; }},
};
window.__make = async (id, nh) => { const e = E[id]; document.getElementById('h').innerHTML = `<b>${window.__n || e.n}</b>${e.name}`; document.getElementById('cap').textContent = e.say; const load = u => new Promise(r => { const i = new Image(); i.onload = () => i.decode().then(() => r(i), () => r(i)); i.src = u; });
  if (id === 'hat') for (let i = 0; i < nh; i++) HATS.push(await load(`/hat/${String(i).padStart(3, '0')}.webp`));
  window.__S = []; for (const n of ['pc', 'tel']) { const el = document.querySelector(`#${n} .st`), d = D[n], s = {n, el, ...d}; el.style.width = d.W + 'px'; el.style.height = d.H + 'px'; el.style.transform = `scale(${document.getElementById(n).clientWidth / d.W})`;
    s.add = (t, c, to, before) => { const x = document.createElement(t); x.className = c; before ? before.before(x) : (to || el).append(x); if (to) x.style.position = 'absolute', x.style.inset = 0; return x; };
    s.site = s.add('div', 'site'); s.off = s.add('div', 'off'); s.bg = s.add('div', 'bg', s.off); s.site.style.background = `url(/x/${n}-site.jpg) 0 0/100% 100%`; s.bg.style.background = `url(/x/${n}-office.jpg) 0 0/100% 100%`; await Promise.all([load(`/x/${n}-site.jpg`), load(`/x/${n}-office.jpg`), load(`/x/${n}-cover.jpg`)]); e.make(s); __S.push(s); } return e.d; };
// u < 0: the office, untouched; u > 1: the site
window.__at = (id, u, sp, slow) => { const q = document.getElementById('sp'); q.textContent = sp || ''; q.className = slow ? 'slow' : ''; for (const s of __S) { s.el.classList.toggle('done', u >= 1); E[id].f(s, cl(u)); } };
