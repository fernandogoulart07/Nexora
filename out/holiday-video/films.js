// Loads the film asked for in the address, its data and the pictures of the real site, and draws it one frame at a time.
import {canvas} from './kit.js';
const load = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null), Q = (await load('cues.json'))[window.FILM]; window.BEAT = 60 / Q.bpm;
const [regs, data] = await Promise.all([load('regs.json'), load('data/films.json')]); for (const c in regs || {}) for (const g of regs[c]) (REG[g.n || c] = REG[g.n || c] || []).push(g);
await Promise.all(['300', '500', '600', '650', '700', '740'].map(w => document.fonts.load(w + ' 20px Inter')));
const film = await import(`./${window.FILM}.js`); await film.default({scene, data, canvas});
// the 3D picture moves to the scene that is on (one canvas for all)
window.__frame = async t => { const b = t / window.BEAT; for (const s of scenes) if (vis(s.e, b >= s.b0 - 1e-6 && b < s.b1 - 1e-6)) await s.up(b); const K = Object.keys(IM); if (K.length > 16) for (const k of K.slice(0, K.length - 8)) { const q = await IM[k]; q && q.close && q.close(); delete IM[k]; } return 1; };
await document.fonts.ready; window.__ready = 1;
