// __frame(second) draws the film of v.js (four instants averaged: the blur of a camera that is open half of the time). ?f=a | b: which film (v.js). From ../parichka-close-video/film.js
import {WIPE, sg, expo, hash, cvs, finish, W, H} from '/p/lib.js'; import * as V from '/p/v.js';
const Q = new URLSearchParams(location.search), S = V.scenes, N = +(Q.get('sub') || 4), cv = document.getElementById('c'), c = cv.getContext('2d'), A = cvs(W, H), a = A.getContext('2d');
await Promise.all([document.fonts.load('80px Lime'), document.fonts.load('80px Elite')]);
async function draw(t) {
  let i = S.length - 1; while (i > 0 && t < S[i].a) i--; const s = S[i], p = S[i - 1], u = t - s.a, d = s.dur || .34; let x = 0, y = 0, z = 0; for (const [q, k] of V.hits || []) if (t >= q && t < q + .5) { const e = Math.exp(-(t - q) * 11) * k; x += e * Math.sin(t * 131 + q * 7); y += e * Math.cos(t * 113 + q * 3); z += e * .0011; }
  a.setTransform(1, 0, 0, 1, 0, 0); a.globalAlpha = 1; a.globalCompositeOperation = 'source-over'; a.fillStyle = '#000'; a.fillRect(0, 0, W, H); const G = 1.012 + z; a.setTransform(G, 0, 0, G, 960 - 960 * G + x, 540 - 540 * G + y);
  if (p && s.wipe !== 'cut' && u < d) { a.save(); await p.draw(a, t - p.a, t); a.restore(); a.save(); a.beginPath(); WIPE[s.wipe || 'slats'](a, u / d); a.clip(); await s.draw(a, u, t); a.restore(); } else { a.save(); await s.draw(a, u, t); a.restore(); }
  a.setTransform(1, 0, 0, 1, 0, 0); for (const [q, k, col] of V.flash || []) if (t >= q && t < q + .4) { a.globalAlpha = k * Math.exp(-(t - q) * 13); a.fillStyle = col || '#fff6e2'; a.fillRect(0, 0, W, H); a.globalAlpha = 1; } }
window.__len = V.LEN; window.__frame = async t => { for (let i = 0; i < N; i++) { await draw(Math.max(0, t + ((i + .5) / N - .5) * .5 / 60)); c.globalAlpha = 1 / (i + 1); c.drawImage(A, 0, 0); } c.globalAlpha = 1; finish(c, t); const e = sg(t, V.LEN - .30, V.LEN - .02); if (e > 0) { c.globalAlpha = e; c.fillStyle = '#000'; c.fillRect(0, 0, W, H); c.globalAlpha = 1; } return 1; };
window.__ready = 1;
