'use strict';
// Shared pieces of the NEXORA scan (api/scan.js): Robinhood RPC client, Upstash Redis REST store, small helpers.
// Public endpoints only (no keys): the official Robinhood RPC, DEX Screener, GeckoTerminal and GoPlus.
const zlib = require('node:zlib');
const { AsyncLocalStorage } = require('node:async_hooks');

const CHAIN = 'robinhood';
const CHAIN_ID = 4663;
const UA = 'nexora-scan/1.0';

const T = {
  TRANSFER: '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef',
  SWAP_V4: '0x40e9cecb9f5f1f1c5b9c97dec2917b7ee92e57ba5563708daca94dd84ad7112f',
  SWAP_V3: '0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67',
  SWAP_PCS: '0x19b47279256b2a23a1665c810c8d55a1758940ee09377d4f8d26497a3577dc83',
  SWAP_V2: '0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822',
  INIT_V4: '0xdd466e674ea557f56295e2d0218a125ea4b4f0f6f3307b95f85e6110838d6438',
};
const SWAPS = new Set([T.SWAP_V4, T.SWAP_V3, T.SWAP_PCS, T.SWAP_V2]);
const A = {
  WETH: '0x0bd7d308f8e1639fab988df18a8011f41eacad73',
  USDG: '0x5fc5360d0400a0fd4f2af552add042d716f1d168',
  POOL_MANAGER: '0x8366a39cc670b4001a1121b8f6a443a643e40951',
  ETH_POOL: '0x52e65b17fb6e5ba00ed806f37afcd2daa50271ca',
  NATIVE: '0x0000000000000000000000000000000000000000',
};
const BURN = new Set(['0x' + '0'.repeat(40), '0x000000000000000000000000000000000000dead', '0xdead000000000000000042069420694206942069']);
const ADDRESS = /^0x[0-9a-f]{40}$/;

const sleep = ms => new Promise(r => setTimeout(r, ms));
const pad = a => '0x' + '0'.repeat(24) + a.slice(2).toLowerCase();
const unpad = t => '0x' + String(t).slice(26).toLowerCase();
const hex = n => '0x' + Math.trunc(n).toString(16);
const int = h => (h && h !== '0x' ? parseInt(h, 16) : 0);
const big = h => (h && h !== '0x' ? BigInt(h.length > 66 ? '0x' + h.slice(2, 66) : h) : 0n);
const num = v => { const n = typeof v === 'string' && !v.trim() ? NaN : Number(v); return Number.isFinite(n) ? n : null; };
const now = () => Date.now();

class Deadline {
  constructor(ms) { this.end = Date.now() + ms; }
  left() { return this.end - Date.now(); }
  over(margin = 0) { return this.left() <= margin; }
}

class Incomplete extends Error {}

// Every RPC call made inside within(deadline, fn) stops when the deadline is over (22/12/2026). Before, a call waiting for a
// busy node ran past the end of the tick, the whole tick was dropped and the next one read the same blocks again, so an
// analysis could stand still until its time limit. `soft` = out of time, not a failure: the work goes on in the next tick.
const CLOCK = new AsyncLocalStorage();
const within = (deadline, fn) => CLOCK.run(deadline, fn);
function outOfTime(what) { const e = new Incomplete(what + ': out of time'); e.soft = true; return e; }
function checkTime(what, wait = 0) { const d = CLOCK.getStore(); if (d && d.over(wait)) throw outOfTime(what); }
const capped = ms => { const d = CLOCK.getStore(); return d ? Math.max(500, Math.min(ms, d.left() + 500)) : ms; };
async function pause(ms) { checkTime('rpc', ms); await sleep(ms); }

async function fetchJson(url, { method = 'GET', body, headers = {}, timeout = 15000, tries = 3, raw = false } = {}) {
  let last;
  for (let i = 0; i < tries; i++) {
    try {
      const r = await fetch(url, {
        method, body, headers: { 'user-agent': UA, accept: 'application/json', ...headers },
        signal: AbortSignal.timeout(timeout), cache: 'no-store', redirect: 'follow',
      });
      if (r.status === 404 && !raw) return null;
      if (r.status === 429 || r.status >= 500) throw new Error('http ' + r.status);
      if (!r.ok) { const e = new Error('http ' + r.status); e.fatal = true; throw e; }
      return await r.json();
    } catch (e) {
      last = e;
      if (e.fatal || i === tries - 1) break;
      await sleep(800 + 1500 * i);
    }
  }
  throw last;
}

// ---------------------------------------------------------------- RPC
// Two public endpoints with different strengths (measured 21/12/2026):
//  - the official Robinhood RPC serves history (eth_getLogs back to genesis) but allows only ~2 requests per second per IP;
//  - publicnode serves blocks, receipts, code and calls fast, but refuses eth_getLogs on old ranges ("archive").
// eth_getLogs goes to the official RPC, everything else to publicnode first. Each endpoint has its own pace: a 429 pauses it
// and widens the gap between requests; successes narrow it again.
const LOGS_URLS = (process.env.SCAN_RPC_LOGS || 'https://rpc.mainnet.chain.robinhood.com').split(',').map(s => s.trim()).filter(Boolean);
const MAIN_URLS = (process.env.SCAN_RPC_MAIN || 'https://robinhood-rpc.publicnode.com,https://rpc.mainnet.chain.robinhood.com')
  .split(',').map(s => s.trim()).filter(Boolean);
const RANGE_WORDS = ['range', 'results', 'too many', 'limit exceeded', 'exceeds limit', 'narrow', 'response size', 'query spans', 'beyond current head'];
const PACE = {};
const stats = { requests: 0, limited: 0, byUrl: {} };

// publicnode answers a burst with a soft 429 and serves again a second later (806 blocks/s sustained with 6 workers,
// measured 21/12/2026): short fixed pause, no widening. The official RPC needs real spacing.
function pace(url) {
  if (PACE[url]) return PACE[url];
  const soft = !url.includes('chain.robinhood.com');
  return (PACE[url] = soft
    ? { gap: 0, min: 0, max: 150, grow: 1, pause: () => 1000, next: 0, pausedUntil: 0, strikes: 0 }
    // The official RPC allows about 2 requests a second: stay just under it, and after a 429 wait a few seconds (not more).
    : { gap: 520, min: 480, max: 2500, grow: 1.35, pause: s => Math.min(8000, 1500 * s), next: 0, pausedUntil: 0, strikes: 0 });
}

async function turn(url) {
  const p = pace(url);
  for (;;) {
    const t = Date.now(), at = Math.max(p.next, p.pausedUntil);
    checkTime('rpc', Math.max(0, at - t));
    if (at <= t) { p.next = t + p.gap; return; }
    await sleep(Math.min(at - t, 5000));
  }
}

class Limited extends Error {}

async function post(url, payload, timeout = 30000, weight = 1) {
  await turn(url);
  const p = pace(url);
  if (weight > 1) p.next += p.gap * Math.min(weight - 1, 10) * 0.15;
  stats.requests++;
  const r = await fetch(url, {
    method: 'POST', headers: { 'content-type': 'application/json', 'user-agent': UA },
    body: JSON.stringify(payload), signal: AbortSignal.timeout(capped(timeout)), cache: 'no-store',
  });
  const host = url.replace(/^https?:\/\//, '').split('/')[0];
  const u = stats.byUrl[host] || (stats.byUrl[host] = { requests: 0, limited: 0 });
  u.requests++;
  if (r.status === 429) {
    stats.limited++;
    u.limited++;
    p.strikes = Math.min(p.strikes + 1, 6);
    p.gap = Math.min(Math.max(p.gap, 20) * p.grow, p.max);
    const e = new Limited('rpc 429');
    if (p.grow > 1) p.pausedUntil = Date.now() + p.pause(p.strikes);
    else e.wait = p.pause(p.strikes);      // soft limit: only this request waits, the others go on
    throw e;
  }
  if (!r.ok) throw new Error('rpc http ' + r.status);
  const j = await r.json();
  p.strikes = 0;
  p.gap = Math.max(p.min, p.gap * 0.93);
  return j;
}

const urlsFor = method => (method === 'eth_getLogs' ? LOGS_URLS : MAIN_URLS);

async function call(method, params, { tries = 6, timeout = 30000 } = {}) {
  const urls = urlsFor(method);
  let last;
  for (let i = 0; i < tries; i++) {
    const url = urls[i % urls.length];
    try {
      const out = await post(url, { jsonrpc: '2.0', id: 1, method, params }, timeout);
      if (out.error) {
        const e = new Error(String(out.error.message || 'rpc error'));
        if (method === 'eth_getLogs' && RANGE_WORDS.some(w => e.message.toLowerCase().includes(w))) { e.range = true; throw e; }
        if (/archive|historical state|not available|missing trie/i.test(e.message) && urls.length > 1) { last = e; continue; }
        throw e;
      }
      return out.result;
    } catch (e) {
      last = e;
      if (e.range || e.soft) throw e;
      checkTime(method);
      if (i === tries - 1) throw e;
      if (!(e instanceof Limited)) await pause(500 + 1000 * i);
      else if (e.wait) await pause(e.wait);
    }
  }
  throw last;
}

// calls = [[method, params]] (never eth_getLogs); results in order, null where every endpoint failed.
async function batch(calls, { size = 50, workers = 4, tries = 6, timeout = 30000, urls = MAIN_URLS } = {}) {
  const out = new Array(calls.length).fill(null);
  const starts = [];
  for (let i = 0; i < calls.length; i += size) starts.push(i);
  let next = 0;
  async function worker() {
    while (next < starts.length) {
      const start = starts[next++];
      let todo = calls.map((c, k) => k).slice(start, start + size);
      let fails = 0;
      for (let i = 0, limitedTries = 0; todo.length && fails < tries && (limitedTries < 40 || CLOCK.getStore()); i++) {
        // After a few refusals in a row every other try goes to the second endpoint.
        const url = urls[Math.min(Math.max(fails >> 1, limitedTries > 3 ? limitedTries % 2 : 0), urls.length - 1)];
        try {
          const res = await post(url, todo.map(k => ({ jsonrpc: '2.0', id: k, method: calls[k][0], params: calls[k][1] })), timeout, todo.length);
          if (!Array.isArray(res)) throw new Error('batch: ' + JSON.stringify(res).slice(0, 120));
          const byId = new Map(res.map(o => [o.id, o]));
          for (const k of todo) { const o = byId.get(k); if (o && !o.error && o.result != null) out[k] = o.result; }
          const before = todo.length;
          todo = todo.filter(k => out[k] == null);
          if (todo.length) { if (todo.length === before) fails++; await pause(300 + 300 * fails); }
        } catch (e) {
          if (e.soft) throw e;
          checkTime('batch');
          if (e instanceof Limited) { limitedTries++; if (e.wait) await pause(e.wait); continue; }
          fails++;
          await pause(500 + 700 * fails);
        }
      }
    }
  }
  await Promise.all(Array.from({ length: Math.min(workers, starts.length) }, worker));
  return out;
}

// Head as the official RPC sees it (its getLogs refuses blocks past its own head; publicnode runs a little ahead).
async function logsHead() {
  let last;
  for (let i = 0; i < 6; i++) {
    try { return int((await post(LOGS_URLS[0], { jsonrpc: '2.0', id: 1, method: 'eth_blockNumber', params: [] })).result); }
    catch (e) { if (e.soft) throw e; last = e; if (!(e instanceof Limited)) await pause(500 + 800 * i); }
  }
  throw last;
}
const head = logsHead;

// eth_getLogs over [from, to] in windows the node accepts (30 000 blocks without a contract address, 10 million with one
// address and one value per topic, 100 000 with a list). One request at a time on the official RPC, newest windows
// first; a window with too many results is split. Throws Incomplete when out of time or a window cannot be read.
// `memo` (saved with the analysis) keeps the windows already read, so a read cut by the end of a tick goes on where it was.
async function logs(from, to, topics, { address, span = 30000, deadline, workers = 2, onProgress, memo } = {}) {
  const wins = [];
  for (let hi = to; hi >= from; hi -= span) wins.push([Math.max(from, hi - span + 1), hi]);
  const out = [];
  let next = 0, done = 0, failure = null;
  async function one([lo, hi], depth = 0) {
    const key = memo && [address, topics.join(), lo, hi].join('|');
    if (key && memo[key]) { out.push(...memo[key]); return; }
    if (deadline && deadline.over(1200)) throw outOfTime('logs');
    try {
      const res = await call('eth_getLogs', [{ fromBlock: hex(lo), toBlock: hex(hi), topics, ...(address ? { address } : {}) }], { tries: 8 });
      out.push(...res);
      if (key && res.length <= 2000) {
        memo[key] = res.map(r => ({ address: r.address, topics: r.topics, data: r.data, blockNumber: r.blockNumber, logIndex: r.logIndex, transactionHash: r.transactionHash }));
      }
    } catch (e) {
      if (e.soft) throw e;
      // A node that is only busy refuses smaller windows too: splitting would double the requests.
      if (e instanceof Limited) { const b = new Incomplete('logs: the node is busy'); b.soft = true; throw b; }
      if (hi - lo < 50 || depth > 12) throw new Incomplete('logs: ' + String(e.message).slice(0, 80));
      const mid = Math.floor((lo + hi) / 2);
      await one([mid + 1, hi], depth + 1);
      await one([lo, mid], depth + 1);
    }
  }
  async function worker() {
    while (next < wins.length && !failure) {
      const w = wins[next++];
      try { await one(w); } catch (e) { failure = e; return; }
      done++;
      if (onProgress) onProgress(done, wins.length);
    }
  }
  await Promise.all(Array.from({ length: Math.min(workers, wins.length) }, worker));
  if (failure) throw failure;
  return out;
}

// 'eoa' (no code or an EIP-7702 delegation) or 'contract' for each address; null where the node failed.
async function codeKinds(addresses) {
  const list = [...new Set(addresses)].filter(a => ADDRESS.test(a));
  const res = await batch(list.map(a => ['eth_getCode', [a, 'latest']]), { workers: 4 });
  const out = {};
  list.forEach((a, k) => {
    const c = res[k];
    out[a] = c == null ? null : (c === '0x' || c === '0x0' || c.startsWith('0xef0100') ? 'eoa' : 'contract');
  });
  return out;
}

async function blockTimes(numbers) {
  const list = [...new Set(numbers)].sort((a, b) => a - b);
  const res = await batch(list.map(n => ['eth_getBlockByNumber', [hex(n), false]]), { workers: 6 });
  const out = {};
  list.forEach((n, k) => { if (res[k]) out[n] = int(res[k].timestamp); });
  return out;
}

function decodeString(r) {
  if (!r || r.length < 4) return null;
  try {
    const b = Buffer.from(r.slice(2), 'hex');
    if (b.length >= 64) {
      const n = Number(BigInt('0x' + b.subarray(32, 64).toString('hex')));
      if (n > 0 && n <= 64 && b.length >= 64 + n) return b.subarray(64, 64 + n).toString('utf8').trim() || null;
    }
    return b.toString('utf8').replace(/\0+$/, '').trim() || null;
  } catch { return null; }
}

const cleanSymbol = s => (typeof s === 'string' ? s.replace(/[^\p{L}\p{N} .$#_-]/gu, '').trim().slice(0, 20) : '') || null;

// ---------------------------------------------------------------- store (Upstash Redis REST, as Vercel's Upstash integration sets it)
class RestStore {
  constructor(url, token) { this.url = url.replace(/\/$/, ''); this.token = token; }
  async cmd(...args) {
    const r = await fetch(this.url, {
      method: 'POST', headers: { authorization: 'Bearer ' + this.token, 'content-type': 'application/json' },
      body: JSON.stringify(args.map(String)), signal: AbortSignal.timeout(8000), cache: 'no-store',
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || j.error) throw new Error('store: ' + (j.error || r.status));
    return j.result;
  }
  async pipe(cmds) {
    if (!cmds.length) return [];
    const r = await fetch(this.url + '/pipeline', {
      method: 'POST', headers: { authorization: 'Bearer ' + this.token, 'content-type': 'application/json' },
      body: JSON.stringify(cmds.map(c => c.map(String))), signal: AbortSignal.timeout(10000), cache: 'no-store',
    });
    const j = await r.json().catch(() => null);
    if (!r.ok || !Array.isArray(j)) throw new Error('store pipeline: ' + r.status);
    return j.map(x => (x && !x.error ? x.result : null));
  }
}

// Values pasted from Upstash's .env tab often keep the name, the quotes or a space (NAME="value"): keep only the value.
function envValue(v) {
  let s = String(v == null ? '' : v).trim();
  s = s.replace(/^(?:export\s+)?(?:KV|UPSTASH|REDIS)_[A-Z0-9_]*\s*=\s*/, '').trim();
  s = s.replace(/^["'`\u201c\u201d]+|["'`\u201c\u201d]+$/g, '').trim();
  return s;
}

function storeFromEnv(env = process.env) {
  const url = envValue(env.KV_REST_API_URL || env.UPSTASH_REDIS_REST_URL);
  const token = envValue(env.KV_REST_API_TOKEN || env.UPSTASH_REDIS_REST_TOKEN);
  return url && token ? new RestStore(url, token) : null;
}

// Short, secret-free reason for a storage failure (shown as `why` next to {error:'unavailable'}).
function storeWhy(e) {
  const m = String((e && e.message) || e || '');
  if (/WRONGPASS|unauthori|\b401\b/i.test(m)) return 'store_auth';
  if (/NOPERM|read.?only|\b403\b/i.test(m)) return 'store_readonly';
  if (/^store/.test(m)) return 'store_' + ((m.match(/\b(\d{3})\b/) || [])[1] || 'error');
  if (e && e.name === 'TypeError' && /url/i.test(m)) return 'store_url';
  if (/fetch failed|ENOTFOUND|EAI_AGAIN|ECONN|timeout|aborted/i.test(m)) return 'store_net';
  return 'internal';
}

const pack = obj => zlib.deflateRawSync(Buffer.from(JSON.stringify(obj))).toString('base64');
const unpack = s => (s ? JSON.parse(zlib.inflateRawSync(Buffer.from(s, 'base64')).toString()) : null);

module.exports = {
  CHAIN, CHAIN_ID, T, A, SWAPS, BURN, ADDRESS, UA,
  sleep, within, pad, unpad, hex, int, big, num, now, Deadline, Incomplete, fetchJson,
  call, batch, head, logsHead, logs, stats, Limited, codeKinds, blockTimes, decodeString, cleanSymbol,
  RestStore, storeFromEnv, envValue, storeWhy, pack, unpack,
};
