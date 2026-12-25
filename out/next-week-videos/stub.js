// Recording only: the requests of the page answered with REAL answers of nexorapons.app, kept on 25 December 2026 (NXV_WORK/api): activity, market, scan, wallets, passed, the dev map of a Base token,
// and the five TVs as they were asked every eight seconds for twelve minutes (tvlog), played back faster. Their times are moved to the clock of the recorder.
(() => {
  const S = window.__ST = {hold: 0, tvs: null, tv0: 0, tvk: 1}, of = window.fetch.bind(window), clone = o => JSON.parse(JSON.stringify(o));
  const J = (o, s = 200) => Promise.resolve(new Response(JSON.stringify(o), {status: s, headers: {'content-type': 'application/json'}}));
  const sh = (o, d) => { if (Array.isArray(o)) o.forEach((x, i) => typeof x === 'number' && x > 1.7e9 && x < 1.9e9 ? o[i] = x + d : sh(x, d)); else if (o && typeof o === 'object') for (const k of Object.keys(o)) { const v = o[k]; if (typeof v === 'number' && v > 1.7e9 && v < 1.9e9) o[k] = v + d; else if (typeof v === 'number' && v > 1.7e12 && v < 1.9e12) o[k] = v + d * 1000; else sh(v, d); } return o; };
  const sec = at => at > 1e11 ? at / 1000 : at, now = (o, at) => sh(clone(o), Math.round(Date.now() / 1000 - 20 - at));
  window.fetch = (u, opt = {}) => {
    const s = String(u && u.url || u), body = String(opt.body || '');
    if (/0x70a08231/.test(body)) return J({jsonrpc: '2.0', id: 1, result: '0x' + (BigInt(S.hold || 0) * 10n ** 18n).toString(16).padStart(64, '0')});
    if (s.includes('/api/activity')) { const m = s.match(/dv=(0x[0-9a-f]+)/i); if (m) return S.dv && S.dv[m[1].toLowerCase()] ? J(S.dv[m[1].toLowerCase()]) : J({}, 404); const a = now(S.act, S.act.top.at); if (S.hide) { const h = S.hide.map(q => '$' + q); for (const k of ['phase2', 'list']) if (Array.isArray(a.top[k])) a.top[k] = a.top[k].filter(t => !h.includes(t.sym)); } return J(a); }
    if (s.includes('/api/market')) { const m = clone(S.market); m.queriedAt = Date.now(); for (const k of Object.keys(m.quotes)) m.quotes[k].queriedAt = Date.now(); return J(m); }
    if (/scan\?passed=1/.test(s)) { const a = now(S.passed, sec(S.passed.at)); if (S.hide) a.tokens = a.tokens.filter(t => !S.hide.includes(t.sym)); a.at = Date.now(); return J(a); }
    if (/scan\?wallets=1/.test(s)) return J(now(S.wallets, sec(S.wallets.at)));
    if (s.includes('/api/scan') && S.runx) {                                           // a real run of the queue (out/scan-day-video/data/run.json.gz), from the moment an address is sent
      const R = S.runx, W = Date.now(), t = S.t0 ? (W - S.t0) * (S.k || 1) : 0; let k = 0; while (k + 1 < R.snaps.length && R.snaps[k + 1].t <= t) k++; const x = R.snaps[k], mv = (o, d) => { if (Array.isArray(o)) o.forEach(q => mv(q, d)); else if (o && typeof o === 'object') for (const q of Object.keys(o)) { if (typeof o[q] === 'number' && o[q] > 1.6e12 && o[q] < 2e12) o[q] += d; else mv(o[q], d); } return o; }, run = o => mv(clone(o), W - R.startedAt - t);
      if (opt.method === 'POST') { const a = JSON.parse(body).address.toLowerCase(), id = R.ids.find(i => R.snaps[0].live[i].address === a) || R.ids[0]; return J({ok: true, reused: false, job: run({...x.live[id], position: 0, startsInSec: 0, etaSec: 540})}); }
      const q = new URL(s, location.href).searchParams, id = q.get('live') || q.get('id'); if (id) { const j = x.live[id], d = R.jobs[id]; return j ? J({ok: true, job: run(j.status === 'done' && d ? d : j)}) : J({}, 404); } return J(run(q.get('tv') ? x.tv : x.snap)); }
    if (/scan\?tv=1/.test(s)) { if (!S.tvs) return J(now(S.tv, sec(S.tv.at))); const t = (Date.now() - S.tv0) * S.tvk + S.tvs[0].at; let k = 0; while (k + 1 < S.tvs.length && S.tvs[k + 1].at <= t) k++; return J(sh(clone(S.tvs[k]), Math.round((Date.now() - S.tvs[k].at) / 1000))); }
    if (/\/api\/scan/.test(s)) return J(now(S.scan, sec(S.scan.at)));
    if (/\/api\//.test(s) || /robinhood|publicnode/.test(s)) return J({}, 503);
    return of(u, opt);
  };
})();
