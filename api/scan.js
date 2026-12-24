'use strict';
// NEXORA scan queue (Fase AG).
//   POST /api/scan  {address, kind?: 'token' | 'wallet', holder}  -> puts the address in the queue (or returns the job already there);
//                                                              PREMIUM: holder = the connected wallet, with the $NEXORA minimum
//   GET  /api/scan?id=<job>                                -> where the job stands, and the full result when done
//   GET  /api/scan                                         -> the queue: analysing now, waiting, latest results
//   GET  /api/scan?tv=1                                    -> a small copy of the queue for the side TVs (cheap: cached)
//   GET  /api/scan?live=<job>                              -> a running job as the live screen follows it: phases and what was
//                                                              read so far (one command; CDN copy of a few seconds)
//   GET  /api/scan?name=<name or contract>                  -> the analysis behind an address of the site, /$name (api/_scan_names.cjs)
//   GET  /api/scan?map=<token>                             -> the dev's bubble map of a token that did not pass
//   GET  /api/scan?passed=1                                -> FASE 2: the tokens that passed, with the wallets of the site in them
//   GET  /api/scan?wallets=1                               -> the wallets read again and the approved ones, for the rotation of the map
//   GET  /api/scan?kick=1                                  -> runs one tick of the worker (the page, the worker itself and the
//                                                              GitHub watchdog call it)
// Robinhood Chain only. Needs Upstash Redis (KV_REST_API_URL / KV_REST_API_TOKEN from Vercel's Upstash integration); without
// it the endpoint answers {enabled:false} and the page keeps the old lookup.
const L = require('./_scan_lib.cjs');
const { Queue } = require('./_scan_queue.cjs');
const Premium = require('./_premium.cjs');
const Names = require('./_scan_names.cjs');

const TICK_MS = Number(process.env.SCAN_TICK_MS || 50000);
const ADDRESS = /^0x[0-9a-fA-F]{40}$/;
const ERC20_SUPPLY = '0x18160ddd', ERC20_SYMBOL = '0x95d89b41';
const started = Symbol.for('nx.scan.started');
const TVMEM = { tv: null, at: 0 };
const PASSMEM = { v: null, at: 0 };
const WALLMEM = { v: null, at: 0 };
const LIVEMEM = new Map();                     // job id -> {job, at}: the live screen of several visitors, one read per 3 s

// The test site (a Vercel preview) has no queue of its own: it shows the one of the site, read only (the TVs, the live screens, the
// results, the maps). It never sends, never kicks. SCAN_MIRROR=0 turns it off.
const MIRROR = 'https://nexorapons.app/api/scan';
async function mirror(q) {
  if (process.env.VERCEL_ENV !== 'preview' || process.env.SCAN_MIRROR === '0' || q.kick) return null;
  const p = new URLSearchParams();
  for (const k of ['id', 'map', 'passed', 'live', 'tv', 'wallets']) if (typeof q[k] === 'string' && /^[0-9a-zA-Z]{1,64}$/.test(q[k])) p.set(k, q[k]);
  if (typeof q.name === 'string' && q.name.length <= 80) p.set('name', q.name);
  const r = await fetch(MIRROR + (p.size ? '?' + p : ''), { headers: { accept: 'application/json', 'user-agent': 'nexora-preview' }, signal: AbortSignal.timeout(9000) }).catch(() => null);
  const body = r && await r.json().catch(() => null);
  if (q.name && body && Array.isArray(body.recent)) {          // the site does not know the names yet: it answered with its whole queue
    const job = Names.among([...(body.runs || []), ...(body.waiting || []), ...body.recent], q.name);
    return job ? { code: 200, body: { ok: true, job } } : { code: 404, body: { error: 'not_found' } };
  }
  return body ? { code: r.status, body } : null;
}
// Sending there: an address the site already analysed (or is analysing) opens; a new one goes in by the site itself.
async function mirrorSend(req) {
  if (process.env.VERCEL_ENV !== 'preview' || process.env.SCAN_MIRROR === '0') return null;
  let b = req.body;
  if (typeof b === 'string') { try { b = JSON.parse(b); } catch { b = {}; } }
  const a = String((b && b.address) || '').trim();
  if (!ADDRESS.test(a)) return { code: 400, body: { error: 'bad_address' } };
  const m = await mirror({ name: a.toLowerCase() });
  return { code: 200, body: m && m.body && m.body.job ? { ok: true, reused: true, asked: null, job: m.body.job } : { error: 'read_only' } };
}

function send(res, code, body, cache = 'no-store') {
  res.setHeader('Cache-Control', cache);
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.status(code).json(body);
}

function clientIp(req) {
  const f = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim();
  return f || String(req.headers['x-real-ip'] || '') || (req.socket && req.socket.remoteAddress) || '';
}

function origin(req) {
  const host = req.headers['x-forwarded-host'] || req.headers.host;
  const proto = String(req.headers['x-forwarded-proto'] || 'https').split(',')[0];
  return host ? proto + '://' + host : null;
}

// After the answer is sent, the function keeps running for the tick (Vercel waitUntil); elsewhere (tests) it just runs.
function later(task) {
  const ctx = globalThis[Symbol.for('@vercel/request-context')];
  const wait = ctx && ctx.get && ctx.get() && ctx.get().waitUntil;
  if (typeof wait === 'function') wait(task.catch(() => {}));
  else task.catch(() => {});
}

// One tick, then hand the next one to a fresh invocation (each one has its own time limit).
async function work(queue, req, t0) {
  const left = TICK_MS - (Date.now() - t0);
  if (left < 15000) return;
  const r = await queue.tick(new L.Deadline(left), msg => console.log('[scan]', msg)).catch(e => { console.log('[scan] tick', e && e.message); return {}; });
  TVMEM.tv = null;                             // a job may have started or finished: this instance's TV copy is old
  // Up to 5 analyses at a time (one per side TV, 22/12/2026): a tick that started a job while others wait and another slot
  // is free starts one more chain of ticks; each chain hands its next tick to a fresh invocation.
  if (r && r.fanout) await kick(req);
  if (r && r.more) await kick(req);
  // The last of the five ended: during the 12-hour round the next five go in at once, with or without somebody looking.
  else if (r && (r.done || r.idle) && await queue.refill().catch(() => 0)) await kick(req);
}

async function kick(req) {
  const o = origin(req);
  if (!o) return;
  const headers = { 'user-agent': 'nexora-scan-worker' };
  if (process.env.VERCEL_AUTOMATION_BYPASS_SECRET) headers['x-vercel-protection-bypass'] = process.env.VERCEL_AUTOMATION_BYPASS_SECRET;
  // The request only has to leave: the next invocation runs on its own.
  await Promise.race([fetch(o + '/api/scan?kick=' + Date.now(), { headers, cache: 'no-store' }).catch(() => null), L.sleep(2500)]);
}

// Token (ERC-20 contract), wallet (no code or an EIP-7702 delegation) or neither, on Robinhood Chain.
async function classify(address) {
  const [code, supply, nonce, balance, symbol] = await L.batch([
    ['eth_getCode', [address, 'latest']], ['eth_call', [{ to: address, data: ERC20_SUPPLY }, 'latest']],
    ['eth_getTransactionCount', [address, 'latest']], ['eth_getBalance', [address, 'latest']],
    ['eth_call', [{ to: address, data: ERC20_SYMBOL }, 'latest']],          // its address on the site is its name, from the first second
  ], { workers: 1, tries: 4 });
  if (code == null) return { error: 'unavailable' };
  const isWallet = code === '0x' || code === '0x0' || code.startsWith('0xef0100');
  if (isWallet) {
    const active = L.int(nonce) > 0 || L.big(balance) > 0n;
    return active ? { kind: 'wallet' } : { kind: 'wallet', empty: true };
  }
  if (supply && supply.length >= 66) return { kind: 'token', symbol: L.cleanSymbol(L.decodeString(symbol)) };
  return { kind: 'contract' };
}

module.exports = async function handler(req, res) {
  const t0 = Date.now();
  const store = L.storeFromEnv();
  if (!store) {
    const get = req.method === 'GET', m = get ? await mirror(req.query || {}) : req.method === 'POST' ? await mirrorSend(req) : null;
    return m ? send(res, m.code, m.body, get ? 'public, s-maxage=10' : 'no-store') : send(res, 200, { enabled: false, reason: 'storage_not_configured' });
  }
  const queue = new Queue(store);
  const q = req.query || {};
  try {
    if (req.method === 'POST') {
      let body = req.body;
      if (typeof body === 'string') { try { body = JSON.parse(body); } catch { body = {}; } }
      const address = String((body && body.address) || '').trim();
      if (!ADDRESS.test(address)) return send(res, 400, { error: 'bad_address' });
      const a = address.toLowerCase();
      const want = body.kind === 'token' || body.kind === 'wallet' ? body.kind : null;
      // PREMIUM (21/12/2026): only a wallet with the $NEXORA minimum puts addresses in the queue (api/_premium.cjs)
      const p = await Premium.check(body.holder);
      if (!p.ok) {
        if (p.reason === 'unavailable') return send(res, 503, { error: 'unavailable' });
        return send(res, 403, { error: 'premium_required', reason: p.reason, min: Premium.CFG.min, have: p.tokens == null ? null : p.tokens });
      }
      const c = await classify(a);
      if (c.error) return send(res, 503, { error: 'unavailable' });
      if (c.kind === 'contract') return send(res, 200, { error: 'not_a_token', kind: 'contract' });
      if (c.empty) return send(res, 200, { error: 'no_activity', kind: 'wallet' });
      if (want && want !== c.kind) {
        // Asked for a token but it is a wallet (or the other way round): the chain decides, the page says so.
      }
      const r = await queue.submit({ address: a, kind: c.kind, symbol: c.symbol || null, ip: clientIp(req) });
      if (r.error) return send(res, 429, { error: r.error });
      if (!r.reused) TVMEM.tv = null;          // this instance's copy of the TV data is old now
      const status = await queue.status(r.job.id);
      later(work(queue, req, t0));
      return send(res, 200, { ok: true, reused: r.reused, asked: want, job: status });
    }
    if (q.id) {
      const status = await queue.status(String(q.id).replace(/[^0-9a-f]/g, '').slice(0, 24));
      if (!status) return send(res, 404, { error: 'not_found' });
      const w = await queue.hasWork();
      if (w.work && !w.locked) later(work(queue, req, t0));
      return send(res, 200, { ok: true, job: status });
    }
    if (q.name) {
      const r = await queue.byName(String(q.name).slice(0, 80));
      if (!r) return send(res, 404, { error: 'not_found' }, 'public, s-maxage=20');
      return send(res, 200, { ok: true, ...r }, 'public, s-maxage=5, stale-while-revalidate=10');
    }
    if (q.map) {
      // The bubble map of the dev's wallet of a token the queue analysed and did not pass (api/_scan_map.cjs).
      const token = String(q.map).toLowerCase();
      if (!ADDRESS.test(token)) return send(res, 400, { error: 'bad_address' });
      const raw = await store.cmd('GET', queue.k('map:' + token));
      return raw ? send(res, 200, JSON.parse(raw), 'public, s-maxage=600') : send(res, 404, { error: 'no_map' });
    }
    if (q.passed) {
      const now = Date.now();
      if (!PASSMEM.v || now - PASSMEM.at > 30000) { PASSMEM.v = await queue.passed(); PASSMEM.at = now; }
      return send(res, 200, PASSMEM.v, 'public, s-maxage=60, stale-while-revalidate=120');
    }
    if (q.wallets) {
      const now = Date.now();
      if (!WALLMEM.v || now - WALLMEM.at > 120000) { WALLMEM.v = await queue.wallets(); WALLMEM.at = now; }
      return send(res, 200, WALLMEM.v, 'public, s-maxage=300, stale-while-revalidate=600');
    }
    if (q.live) {
      const id = String(q.live).replace(/[^0-9a-f]/g, '').slice(0, 24);
      const now = Date.now();
      const m = LIVEMEM.get(id);
      let job = m && now - m.at < 3000 ? m.job : null;
      if (!job) {
        job = await queue.peek(id);
        if (!job) return send(res, 404, { error: 'not_found' });
        LIVEMEM.set(id, { job, at: now });
        if (LIVEMEM.size > 50) LIVEMEM.delete(LIVEMEM.keys().next().value);
      }
      return send(res, 200, { ok: true, job }, job.status === 'done' ? 'public, s-maxage=60' : 'public, s-maxage=3, stale-while-revalidate=3');
    }
    if (q.tv) {
      // Side TVs: one shared copy (memory of this instance → one Redis key → the whole queue), cached by the CDN too.
      const now = Date.now();
      let tv = TVMEM.tv && now - TVMEM.at < 10000 ? TVMEM.tv : null;
      if (!tv) {
        let r = await queue.tv();
        // Nobody sent anything: once an hour the server fills the queue by itself, so the TVs always have something on.
        if (r.empty && await queue.auto().catch(e => { console.log('[scan] auto', e && e.message); return 0; })) r = await queue.tv();
        tv = r.tv;
        TVMEM.tv = tv; TVMEM.at = now;
        if (r.busy && r.busy.work && !r.busy.locked) later(work(queue, req, t0));   // someone is watching: keep the queue moving
      }
      return send(res, 200, tv, tv.idle ? 'public, s-maxage=60, stale-while-revalidate=120' : 'public, s-maxage=10, stale-while-revalidate=20');
    }
    if (q.kick) {
      // Answers at once; the tick runs after the answer (or in this invocation where waitUntil does not exist).
      later(work(queue, req, t0));
      return send(res, 202, { ok: true });
    }
    const snap = await queue.snapshot();
    const w = snap.busy;
    if (w.work && !w.locked) later(work(queue, req, t0));
    return send(res, 200, snap, 'public, s-maxage=3, stale-while-revalidate=3');
  } catch (e) {
    console.log('[scan] error', e && e.stack || e);
    return send(res, 503, { error: 'unavailable', why: L.storeWhy(e) });
  }
};

module.exports.classify = classify;
module.exports[started] = true;
