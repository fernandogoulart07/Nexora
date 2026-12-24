// The real site in the films: the dev map of $HRGL (a case kept on the site) and the TOP TOKENS map with the live list of 24/12/2026. The five TVs of film 1 come from out/scan-day-video (clip "tvs").
const js = (f, a) => X => X.p.evaluate(f, a);
const tokens = js(() => { const e = [...document.querySelectorAll('nav a,nav button,[data-v],[data-view]')].find(x => /^\W*(02)?\s*TOP TOKENS/i.test(x.textContent)); e && e.click(); });
module.exports = {
  dev: {dur: 5.4, hold: 412500, css: '.nxdv-toast{display:none!important}', steps: [{t: 0, w: 400, f: js(() => { self.nxPrGate = () => false; self.__case('0x4e25fc4ca42f79d59c5076d5c944ef69a111f086'); })}], info: js(() => ['#nxdv', '.nxdv-box', '.nxdv-map', '.nxdv-chips'].map(q => { const e = document.querySelector(q), r = e && e.getBoundingClientRect(); return q + ' ' + (r ? [r.x, r.y, r.width, r.height].map(Math.round) : '-'); }))},
  top: {dur: 4.7, hold: 412500, setup: async X => { await tokens(X); await X.adv(2500); }, info: js(() => ['.frame', '#fig', '.fig', '#g'].map(q => { const e = document.querySelector(q), r = e && e.getBoundingClientRect(); return q + ' ' + (r ? [r.x, r.y, r.width, r.height].map(Math.round) : '-'); }))},
};
