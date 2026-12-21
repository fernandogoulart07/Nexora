// Real runs of the FILA DO SCAN for the video (the same code as /api/scan, with the Redis stand-in of the tests):
// three addresses in the queue, ticked one after the other until all are done. Saves every queue snapshot (for the
// time-lapse of the video) and each final job with its result: data/run.json.
// Uso: node out/scan-video/scan_run.cjs
const path = require('path'), fs = require('fs');
const ROOT = path.resolve(__dirname, '../..');
const { createMockRedis } = require(ROOT + '/risk-intelligence/scan-mock-redis.cjs');
const L = require(ROOT + '/api/_scan_lib.cjs');
const Q = require(ROOT + '/api/_scan_queue.cjs');
const JOBS = [
  { address: '0x4e25fc4ca42f79d59c5076d5c944ef69a111f086', kind: 'token', symbol: 'HRGL', ip: 'video-1' },
  { address: '0x5da02dc452ec690b6f96e14acc84f754c25fd97f', kind: 'token', symbol: 'GRNT', ip: 'video-2' },
  { address: '0xda6a1db985aa3b570bf0f9598027a81b3e3426de', kind: 'wallet', ip: 'video-3' },
];
(async () => {
  const redis = createMockRedis();
  const url = await redis.listen();
  const q = new Q.Queue(new L.RestStore(url, 'test-token'), { VERCEL_ENV: 'preview' });
  const ids = [];
  for (const j of JOBS) ids.push((await q.submit(j)).job.id);
  const out = { startedAt: Date.now(), snaps: [], jobs: {} };
  const t0 = Date.now();
  for (let n = 0; n < 400; n++) {
    out.snaps.push({ t: Date.now() - t0, snap: await q.snapshot() });
    const r = await q.tick(new L.Deadline(50000), m => console.log('  ', m));
    const s = await q.snapshot();
    const run = s.running;
    console.log(Math.round((Date.now() - t0) / 1000) + 's', run ? `${run.symbol || run.address.slice(0, 10)} ${run.stage} ${run.progress}` : 'idle', 'waiting', s.waiting.length);
    fs.writeFileSync(__dirname + '/data/run.json', JSON.stringify(out));
    if (!s.running && !s.waiting.length) break;
  }
  for (const id of ids) out.jobs[id] = await q.status(id);
  out.snaps.push({ t: Date.now() - t0, snap: await q.snapshot() });
  fs.writeFileSync(__dirname + '/data/run.json', JSON.stringify(out));
  for (const id of ids) { const j = out.jobs[id]; console.log(j.symbol || j.address, j.status, j.result && j.result.verdict, j.result && (j.result.reasons || []).join(','), Math.round((j.doneAt - j.startedAt) / 1000) + 's'); }
  await redis.close();
})().catch(e => { console.error(e); process.exit(1); });
