// Real run of the FILA DO SCAN for the video, five analyses at once (one per side TV), with the same code as /api/scan and the
// Redis stand-in of the tests. Every second it keeps what the page would receive: ?tv=1, the queue and each live job.
// Uso: node out/clean-video/scan_run.cjs   → data/run.json
const path = require('path'), fs = require('fs'), ROOT = path.resolve(__dirname, '../..');
const { createMockRedis } = require(ROOT + '/risk-intelligence/scan-mock-redis.cjs');
const L = require(ROOT + '/api/_scan_lib.cjs'), Q = require(ROOT + '/api/_scan_queue.cjs');
const JOBS = [
  { address: '0x4471866fee3309c542386ff2a2ffa755e8298497', kind: 'token', ip: 'v1' },
  { address: '0x35f6de72731a8362064f01e29c7e596776845142', kind: 'wallet', ip: 'v2' },
  { address: '0x5f1637c4ad068f4ac79c20935f882f63bab9f85a', kind: 'token', ip: 'v3' },
  { address: '0x46cee840dbb767b9787e7edf746bc264e42c7777', kind: 'token', ip: 'v4' },
  { address: '0x2b61e8aaa555f415a2831392ed2dfacab0011888', kind: 'wallet', ip: 'v5' },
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
