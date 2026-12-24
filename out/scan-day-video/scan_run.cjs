// Real run of the FILA DO SCAN for the video, five analyses at once (one per side TV), with the same code as /api/scan and the
// Redis stand-in of the tests. Every second it keeps what the page would receive: ?tv=1, the queue and each live job.
// Uso: node out/scan-day-video/scan_run.cjs   → data/run.json
const path = require('path'), fs = require('fs'), ROOT = path.resolve(__dirname, '../..');
const { createMockRedis } = require(ROOT + '/risk-intelligence/scan-mock-redis.cjs');
const L = require(ROOT + '/api/_scan_lib.cjs'), Q = require(ROOT + '/api/_scan_queue.cjs');
const JOBS = [                                                  // three tokens and two wallets of the TVs of 24/12/2026
  { address: '0x6dbe95076584f869dd09a44131e9a3c13f34d7d6', kind: 'token', ip: 'v1' },   // $MORPH
  { address: '0x67d5296280bf448e6bb8cb8fe0707f491fd995a4', kind: 'wallet', ip: 'v2' },
  { address: '0x302dacc52492095fb054937112a5aac4617ecfb3', kind: 'token', ip: 'v3' },   // $WALV
  { address: '0x8966f4867ce1244b3eea88338f7055d17edfe576', kind: 'token', ip: 'v4' },   // $CSM
  { address: '0x881cca80596915be6c952c0af3f392fbe14b7c55', kind: 'wallet', ip: 'v5' },
];
(async () => {
  const redis = createMockRedis(), url = await redis.listen();
  const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' });
  const ids = []; for (const j of JOBS) ids.push((await q.submit(j)).job.id);
  const t0 = Date.now(), out = { startedAt: t0, ids, snaps: [], jobs: {} }; let done = false;
  const save = () => fs.writeFileSync(__dirname + '/data/run.json', JSON.stringify(out));
  const chain = async k => { await L.sleep(k * 900);
    for (let n = 0; n < 300 && !done; n++) { const r = await q.tick(new L.Deadline(50000)).catch(e => ({ err: e.message }));
      if (r.err) console.log('tick', k, r.err); if (!r.more) { const s = await q.snapshot(); if (!s.waiting.length && !(s.runs || []).length) return; await L.sleep(1500); } } };
  const watch = (async () => { let last = ''; while (!done) {
    const { tv } = await q.tv(), snap = await q.snapshot(), live = {}; for (const id of ids) live[id] = await q.peek(id);
    out.snaps.push({ t: Date.now() - t0, tv, snap, live });
    const line = ids.map(i => live[i] ? (live[i].symbol || live[i].address.slice(0, 6)) + ':' + live[i].status[0] + ':' + (live[i].stage || '') + ':' + Math.round((live[i].progress || 0) * 100) : '-').join(' ');
    if (line !== last) { console.log(Math.round((Date.now() - t0) / 1000) + 's', line); last = line; } save(); await L.sleep(1000); } })();
  await Promise.all([0, 1, 2, 3, 4].map(chain)); await L.sleep(1200); done = true; await watch;
  for (const id of ids) out.jobs[id] = await q.status(id);
  save(); for (const id of ids) { const j = out.jobs[id]; console.log(j.symbol || j.address, j.status, j.result && j.result.verdict, j.result && (j.result.reasons || []).join(','), Math.round((j.doneAt - j.startedAt) / 1000) + 's'); }
  await redis.close();
})().catch(e => { console.error(e); process.exit(1); });
