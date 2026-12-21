// Recording only: /api/scan answered inside the page from a REAL run of the queue (data/run.json, written by scan_run.cjs with
// the same code as /api/scan: the same three jobs, their stages, progress, timings and results).
// The video drives the queue clock: window.__SCAN.tau = real milliseconds since the jobs entered the queue (the time-lapse moves
// tau faster than the video clock, with the TIME-LAPSE badge on screen). Times stay in the real clock; the recording patches the
// queue's "x min ago" to read this clock too (rec.js).
// A job is waiting / running / done by its real startedAt and doneAt. While it runs, stage, block or day counter and ETA come from
// the recorded snapshot before tau; the bar and the counters move linearly to the next recorded point (counters on their own grid:
// 2,000-block chunks, tenths of a day). Before its first snapshot a job shows "starting".
// Answers resolve in microtasks only (no network, no timers): every recorded chunk sees the same page in the same frame.
(() => {
  const S = window.__SCAN = window.__SCAN || {tau: 0};
  const clone = o => JSON.parse(JSON.stringify(o));
  const lerp = (a, b, k) => a + (b - a) * k;
  const KEEP = ['id', 'kind', 'address', 'symbol', 'status', 'stage', 'progress', 'detail', 'createdAt', 'startedAt', 'doneAt'];
  const pick = j => { const o = {}; for (const k of KEEP) o[k] = j[k] == null ? null : clone(j[k]); return o; };
  let cache = null;
  function prep() {
    const R = S.run;
    const jobs = Object.values(R.jobs).sort((a, b) => a.createdAt - b.createdAt);
    const last = R.snaps[R.snaps.length - 1].snap;
    const sum = {}; for (const j of last.recent) sum[j.id] = j.result;
    const pts = {};
    for (const j of jobs) {
      const P = [{at: j.startedAt, progress: 0, stage: null, detail: null, etaSec: null}];
      for (const s of R.snaps) {
        const r = s.snap.running;
        if (r && r.id === j.id && r.startedAt) P.push({at: s.snap.now, progress: r.progress || 0, stage: r.stage, detail: r.detail, etaSec: r.etaSec});
      }
      P.push({at: j.doneAt, progress: 1, stage: 'finish', detail: null, etaSec: 0});
      P.sort((a, b) => a.at - b.at);
      pts[j.id] = P;
    }
    cache = {jobs, sum, pts};
  }
  function avgAt(T) {
    let a = S.run.snaps[0].snap.avgSec;
    for (const s of S.run.snaps) if (s.snap.now <= T) a = s.snap.avgSec;
    return a;
  }
  function runningAt(j, T) {
    const P = cache.pts[j.id];
    let i = 0; while (i + 1 < P.length && P[i + 1].at <= T) i++;
    const A = P[i], B = P[i + 1] || A, k = B.at > A.at ? Math.max(0, Math.min(1, (T - A.at) / (B.at - A.at))) : 0;
    const o = pick(j);
    o.status = 'running'; o.doneAt = null; o.position = 0; o.startsInSec = 0;
    o.stage = A.stage; o.progress = +lerp(A.progress, B.progress, k).toFixed(3);
    o.detail = A.detail ? clone(A.detail) : null;
    const d = o.detail, db = B.detail;
    if (d && db && d.blocks != null && db.blocks != null && d.phase === db.phase) d.blocks = d.blocks + 2000 * Math.floor((db.blocks - d.blocks) * k / 2000);
    if (d && db && d.days != null && db.days != null) d.days = +lerp(d.days, db.days, k).toFixed(1);
    const eA = A.etaSec != null ? A.etaSec : B.etaSec != null ? B.etaSec + (B.at - A.at) / 1000 : avgAt(T)[j.kind];
    o.etaSec = Math.max(1, Math.round(eA - (T - A.at) / 1000));
    return o;
  }
  function snapAt(tau) {
    if (!cache) prep();
    const T = S.run.startedAt + tau, avg = avgAt(T);
    let running = null; const waiting = [], recent = [];
    for (const j of cache.jobs) {
      if (j.doneAt <= T) { const o = pick(j); o.status = 'done'; o.stage = 'finish'; o.progress = 1; o.result = clone(cache.sum[j.id] || null); recent.push(o); }
      else if (j.startedAt <= T) running = runningAt(j, T);
      else { const o = pick(j); o.status = 'queued'; o.stage = null; o.progress = 0; o.startedAt = null; o.doneAt = null; waiting.push(o); }
    }
    let ahead = running ? running.etaSec : 0;
    waiting.forEach((o, n) => { o.position = n + 1; o.startsInSec = ahead; o.etaSec = ahead + avg[o.kind]; ahead = o.etaSec; });
    recent.sort((a, b) => b.doneAt - a.doneAt);
    return {enabled: true, now: T, avgSec: clone(avg), running, waiting, recent};
  }
  function jobAt(id, tau) {
    if (!cache) prep();
    const f = S.run.jobs[id];
    if (f && f.doneAt <= S.run.startedAt + tau) return clone(f);
    const s = snapAt(tau);
    return [s.running].concat(s.waiting, s.recent).filter(Boolean).find(j => j.id === id) || null;
  }
  S.snapAt = snapAt; S.jobAt = jobAt; S.nowReal = () => S.run.startedAt + S.tau;
  const answer = obj => Promise.resolve({ok: true, status: 200, json: () => Promise.resolve(obj)});
  const F = window.fetch;
  window.fetch = function (u, o) {
    const url = typeof u === 'string' ? u : (u && u.url) || '';
    if (!/\/api\/scan/.test(url) || !S.run) return F.apply(this, arguments);
    const m = (o && o.method || 'GET').toUpperCase();
    if (m === 'POST') {
      let b = {}; try { b = JSON.parse(o.body); } catch (e) {}
      const s = snapAt(S.tau), j = [s.running].concat(s.waiting).filter(Boolean).find(x => x.address === String(b.address).toLowerCase());
      return answer(j ? {ok: true, job: j} : {error: 'unavailable'});
    }
    const q = url.match(/[?&]id=([^&]+)/);
    if (q) { const j = jobAt(decodeURIComponent(q[1]), S.tau); return answer(j ? {job: j} : {error: 'not_found'}); }
    return answer(snapAt(S.tau));
  };
})();
