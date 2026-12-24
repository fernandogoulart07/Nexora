// Recording only: the page's own requests answered inside the page with REAL answers kept before: /api/activity and /api/market (production, 24/12/2026),
// /api/scan (data/run.json, a real run of the queue: the snapshot of the page's clock) and the $NEXORA balance of the recording wallet (premium).
(() => {
  const S = window.__ST = {act: null, market: null, run: null, t0: 0}, of = window.fetch.bind(window), clone = o => JSON.parse(JSON.stringify(o));
  const J = (o, s = 200) => Promise.resolve(new Response(JSON.stringify(o), {status: s, headers: {'content-type': 'application/json'}}));
  const IDLE = () => ({enabled: true, at: Date.now(), now: Date.now(), idle: true, slots: 5, running: null, runs: [], waiting: 0, next: [], recent: []});
  const snapAt = () => { const R = S.run, t = Date.now() - S.t0; let k = 0; while (k + 1 < R.snaps.length && R.snaps[k + 1].t <= t) k++; return R.snaps[k]; };
  // the times of the run moved to the page's clock
  const mv = (o, d) => { if (Array.isArray(o)) o.forEach(x => mv(x, d)); else if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (typeof o[k] === 'number' && o[k] > 1.6e12 && o[k] < 2e12) o[k] += d; else mv(o[k], d); } return o; };
  const run = o => mv(clone(o), S.t0 - S.run.startedAt);
  const sh = (o, d) => { if (Array.isArray(o)) o.forEach(x => sh(x, d)); else if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (typeof o[k] === 'number' && o[k] > 1.7e9 && o[k] < 1.9e9) o[k] += d; else sh(o[k], d); } return o; };
  window.fetch = (u, opt = {}) => {
    const s = String(u && u.url || u), body = String(opt.body || '');
    if (/balanceOf|0x70a08231/.test(body)) return J({jsonrpc: '2.0', id: 1, result: '0x' + (BigInt(S.hold || 0) * 10n ** 18n).toString(16).padStart(64, '0')});
    if (s.includes('/api/activity')) { if (s.includes('dv=') || !S.act) return J({}, 404); const a = clone(S.act), n = Date.now() / 1000; return J(sh(a, Math.round(n - 60 - a.top.at))); }
    if (s.includes('/api/market')) { if (!S.market) return J({}, 503); const m = clone(S.market); m.queriedAt = Date.now(); for (const k of Object.keys(m.quotes)) m.quotes[k].queriedAt = Date.now(); return J(m); }
    if (/api\/scan\?(wallets|passed)=1/.test(s)) return J(S[/wallets/.test(s) ? 'wal' : 'acc'] || {enabled: true, tokens: [], cand: [], rev: []});
    if (s.includes('/api/scan?id=') && S.card && s.includes(S.card.job.id)) return J(S.card);
    if (s.includes('/api/scan?live=') && S.card && s.includes(S.card.job.id)) return J(S.card);
    if (s.includes('/api/scan') && S.run) {
      if (opt.method === 'POST') { const a = JSON.parse(body).address.toLowerCase(), id = S.run.ids.find(i => S.run.snaps[0].live[i].address === a); const x = snapAt(), w = x.snap.waiting.find(w => w.id === id) || {}; return J({ok: true, reused: false, job: run({...x.live[id], position: w.position ?? 0, startsInSec: w.startsInSec ?? 0, etaSec: w.etaSec ?? (((x.snap.runs || []).find(r => r.id === id) || S.run.snaps.map(q => (q.snap.runs || []).find(r => r.id === id)).find(Boolean) || {}).etaSec ?? null)})}); }
      if (Date.now() < S.t0) { const o = IDLE(); if (!/tv=1/.test(s)) { o.waiting = []; } return J(o); }
      const x = snapAt(), q = new URL(s, location.href).searchParams;
      if (q.get('live') || q.get('id')) { const id = q.get('live') || q.get('id'), j = x.live[id]; const d = S.run.jobs[id]; return j ? J({ok: true, job: run(j.status === 'done' && d ? d : j.status === 'queued' ? {...j, startsInSec: 0, etaSec: 540} : j)}) : J({}, 404); }
      return J(run(q.get('tv') ? x.tv : x.snap));
    }
    if (/\/api\//.test(s)) return J({}, 503);
    return of(u, opt);
  };
})();
