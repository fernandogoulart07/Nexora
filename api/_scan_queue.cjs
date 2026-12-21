'use strict';
// The scan queue: one analysis at a time, in the order they arrive (owner, 21/12/2026: "a fila vai analisar token um por
// um"). Lives in Upstash Redis (Vercel's Upstash integration); the work runs in short ticks of api/scan.js (each under
// a minute), chained one after the other, so a 10-minute analysis survives the function time limit.
const crypto = require('node:crypto');
const L = require('./_scan_lib.cjs');
const TOKEN = require('./_scan_token.cjs');
const WALLET = require('./_scan_wallet.cjs');

const MOD = { token: TOKEN, wallet: WALLET };
const MAX_WAITING = Number(process.env.SCAN_MAX_WAITING || 40);
const PER_IP_HOUR = Number(process.env.SCAN_PER_IP_HOUR || 6);
const JOB_MAX_MS = Number(process.env.SCAN_JOB_MAX_MS || 16 * 60 * 1000);
const RESULT_TTL = 3 * 86400;
const REUSE_MS = 30 * 60 * 1000;          // the same address sent again within 30 min gets the same result
const LOCK_MS = 75000;
const OVERRUN_MS = 3000;                 // a step still running this long after its deadline is dropped (see tick)
const DEFAULT_MS = { token: 9 * 60 * 1000, wallet: 9 * 60 * 1000 };   // measured 21/12: a full token check ~9 min, a wallet ~9 min
const RECENT = 30;
const TV_BUSY_MS = 20000;                // TV copy of the queue: read again every 20 s while something runs or waits
const TV_IDLE_MS = 90000;                // and every 90 s when the queue is empty

const envName = env => (env.VERCEL_ENV === 'production' ? 'prod' : env.VERCEL_ENV === 'preview' ? 'preview' : 'dev');

class Queue {
  constructor(store, env = process.env) {
    this.store = store;
    this.env = envName(env);
    this.salt = env.SCAN_SALT || 'nexora-scan';
  }
  k(name, shared) { return 'nx:scan:' + (shared ? '' : this.env + ':') + name; }
  cmd(...a) { return this.store.cmd(...a); }
  pipe(c) { return this.store.pipe(c); }

  async getJob(id) {
    const raw = await this.cmd('GET', this.k('job:' + id));
    return raw ? JSON.parse(raw) : null;
  }
  async putJob(job) {
    await this.cmd('SET', this.k('job:' + job.id), JSON.stringify(job), 'EX', RESULT_TTL);
  }

  ipKey(ip) { return crypto.createHash('sha256').update(this.salt + '|' + (ip || '?')).digest('hex').slice(0, 16); }

  // Adds an address (or returns the job already waiting / just finished for it).
  async submit({ address, kind, symbol, ip }) {
    const dedupe = this.k('addr:' + kind + ':' + address);
    const prev = await this.cmd('GET', dedupe);
    if (prev) {
      const job = await this.getJob(prev);
      if (job && (job.status !== 'done' || Date.now() - job.doneAt < REUSE_MS)) return { job, reused: true };
    }
    const who = this.ipKey(ip);
    const [count, waiting] = await this.pipe([['INCR', this.k('rl:' + who)], ['LLEN', this.k('q')]]);
    if (Number(count) === 1) await this.cmd('EXPIRE', this.k('rl:' + who), 3600);
    if (Number(count) > PER_IP_HOUR) return { error: 'rate_limited' };
    if (Number(waiting) >= MAX_WAITING) return { error: 'queue_full' };
    const job = {
      id: crypto.randomBytes(6).toString('hex'), kind, address, symbol: symbol || null, status: 'queued',
      createdAt: Date.now(), startedAt: null, doneAt: null, stage: null, progress: 0, by: who.slice(0, 6),
    };
    await this.pipe([
      ['SET', this.k('job:' + job.id), JSON.stringify(job), 'EX', RESULT_TTL],
      ['SET', dedupe, job.id, 'EX', RESULT_TTL],
      ['RPUSH', this.k('q'), job.id],
      ['DEL', this.k('tv')],               // the side TVs and the terminal panel show the new job on the next look
    ]);
    return { job, reused: false };
  }

  async averages() {
    return this.avgOf(await this.cmd('MGET', this.k('avg:token'), this.k('avg:wallet')));
  }

  avgOf(pair) {
    const [t, w] = pair || [];
    return { token: Number(t) || DEFAULT_MS.token, wallet: Number(w) || DEFAULT_MS.wallet };
  }

  remaining(job, avg) {
    const total = avg[job.kind] || DEFAULT_MS.token;
    if (job.status !== 'running') return total;
    const elapsed = Date.now() - (job.startedAt || Date.now());
    // The progress of the long steps is not linear in time: never promise less than the usual length of a full analysis.
    const byProgress = job.progress > 0.15 ? elapsed * (1 - job.progress) / job.progress : 0;
    // Never promise more than the time limit allows: past it the job is closed.
    return Math.max(job.progress > 0.15 ? 15000 : 30000, Math.min(Math.max(byProgress, total - elapsed), JOB_MAX_MS - elapsed));
  }

  // The whole queue as the page shows it: the running analysis, the waiting list (with how long until each starts)
  // and the latest results.
  async snapshot() {
    // Upstash bills each command: one pipeline of 5 and one MGET for all the jobs keep a look at the queue at 6 commands.
    const [cur, ids, recent, pair, lock] = await this.pipe([['GET', this.k('cur')], ['LRANGE', this.k('q'), 0, MAX_WAITING],
      ['LRANGE', this.k('recent'), 0, RECENT - 1], ['MGET', this.k('avg:token'), this.k('avg:wallet')], ['GET', this.k('lock')]]);
    const all = [...new Set([cur, ...(ids || []), ...(recent || [])].filter(Boolean))];
    const raws = all.length ? (await this.cmd('MGET', ...all.map(id => this.k('job:' + id)))) || [] : [];
    const byId = {};
    all.forEach((id, i) => { if (raws[i]) byId[id] = JSON.parse(raws[i]); });
    const avg = this.avgOf(pair);
    const running = cur && byId[cur] ? byId[cur] : null;
    let wait = running ? this.remaining(running, avg) : 0;
    const waiting = [];
    (ids || []).forEach((id, i) => {
      const j = byId[id];
      if (!j) return;
      waiting.push({ ...this.pub(j), position: i + 1, startsInSec: Math.round(wait / 1000), etaSec: Math.round((wait + avg[j.kind]) / 1000) });
      wait += avg[j.kind];
    });
    const out = {
      enabled: true, now: Date.now(), avgSec: { token: Math.round(avg.token / 1000), wallet: Math.round(avg.wallet / 1000) },
      running: running ? { ...this.pub(running), etaSec: Math.round(this.remaining(running, avg) / 1000) } : null,
      waiting, recent: (recent || []).map(id => byId[id]).filter(Boolean).map(j => this.pub(j)),
    };
    // Same answer as hasWork(), without three more commands; left out of the JSON the page gets.
    Object.defineProperty(out, 'busy', { value: { work: !!cur || (ids || []).length > 0, locked: !!lock } });
    return out;
  }

  // Where a job stands (position 0 = being analysed now).
  async status(id) {
    const job = await this.getJob(id);
    if (!job) return null;
    const out = this.pub(job, true);
    if (job.status === 'queued') {
      const snap = await this.snapshot();
      const w = snap.waiting.find(x => x.id === id);
      out.position = w ? w.position : null;
      out.startsInSec = w ? w.startsInSec : null;
      out.etaSec = w ? w.etaSec : null;
    } else if (job.status === 'running') {
      out.position = 0;
      out.etaSec = Math.round(this.remaining(job, await this.averages()) / 1000);
    }
    return out;
  }

  pub(j, full) {
    const o = { id: j.id, kind: j.kind, address: j.address, symbol: j.symbol, status: j.status, stage: j.stage, progress: j.progress,
      detail: j.detail || null, createdAt: j.createdAt, startedAt: j.startedAt, doneAt: j.doneAt };
    if (j.result) o.result = full ? j.result : summary(j.result);
    return o;
  }

  // One tick of the worker: takes the lock, works on the current job until the deadline, saves, releases.
  async tick(deadline, log = () => {}) {
    const lock = crypto.randomBytes(8).toString('hex');
    const got = await this.cmd('SET', this.k('lock'), lock, 'NX', 'PX', LOCK_MS);
    if (got !== 'OK') return { busy: true };
    let more = false;
    try {
      let id = await this.cmd('GET', this.k('cur'));
      if (!id) {
        id = await this.cmd('LPOP', this.k('q'));
        if (!id) return { idle: true };
        await this.cmd('SET', this.k('cur'), id);
      }
      const job = await this.getJob(id);
      if (!job) { await this.cmd('DEL', this.k('cur')); return { more: true }; }
      if (job.status === 'queued') { job.status = 'running'; job.startedAt = Date.now(); }
      const packed = await this.cmd('GET', this.k('st:' + id));
      job.s = packed ? L.unpack(packed) : undefined;
      const mod = MOD[job.kind];
      const ctx = { deadline, store: this.store, k: (n, shared) => this.k(n, shared), log };
      // The time limit is checked before the work too, and a step that outlives its deadline is dropped with the last saved
      // state: a function killed by the platform saves nothing, and the same job would hold the queue forever (21/12/2026).
      const expired = () => Date.now() - job.startedAt > JOB_MAX_MS;
      const close = () => ({ done: true, late: true, result: mod.abort ? mod.abort(job) : failed(job, 'SCAN_TIMEOUT') });
      let r, timer;
      try {
        if (expired()) r = close();
        else {
          const work = { ...job };           // a dropped step keeps running for a moment: it must not touch what is saved
          const late = new Promise(ok => { timer = setTimeout(ok, Math.max(0, deadline.left()) + OVERRUN_MS, 'late'); });
          const step = mod.step(work, ctx);
          step.catch(() => {});
          const got = await Promise.race([step, late]);
          if (got === 'late') {
            log('step dropped: still running after its deadline (' + (work.stage || '?') + ')');
            job.s = packed ? L.unpack(packed) : undefined;
            r = { done: false };
          } else { Object.assign(job, work); r = got; }
        }
      } catch (e) {
        log('step crashed: ' + (e && e.stack || e));
        job.crashes = (job.crashes || 0) + 1;
        r = job.crashes >= 3 ? { done: true, result: failed(job, 'SCAN_FAILED') } : { done: false };
      } finally { clearTimeout(timer); }
      if (!r.done && expired()) r = close();
      job.progress = r.done ? 1 : Math.round(mod.progress(job) * 1000) / 1000;
      job.detail = detail(job);
      if (!job.symbol && job.s && job.s.meta && job.s.meta.symbol) job.symbol = job.s.meta.symbol;
      const state = job.s;
      delete job.s;
      if (r.done) {
        job.status = 'done';
        job.doneAt = Date.now();
        job.result = r.result;
        if (r.result && r.result.symbol) job.symbol = r.result.symbol;
        const took = job.doneAt - job.startedAt;
        const avgKey = this.k('avg:' + job.kind);
        const prev = Number(await this.cmd('GET', avgKey)) || DEFAULT_MS[job.kind];
        const cmds = [
          ['SET', this.k('job:' + id), JSON.stringify(job), 'EX', RESULT_TTL],
          ['DEL', this.k('st:' + id)], ['DEL', this.k('cur')],
          ['LPUSH', this.k('recent'), id], ['LTRIM', this.k('recent'), 0, RECENT - 1],
          ['DEL', this.k('tv')],             // the result shows on the next look, not after the idle copy expires
        ];
        // The waiting time follows full analyses only (a token that fails the first checks ends in seconds).
        if (took >= 120000 && !r.late) cmds.push(['SET', avgKey, String(Math.round(0.7 * prev + 0.3 * took))]);
        if (job.kind === 'wallet' && r.result && r.result.candidate) {
          cmds.push(['HSET', this.k('cand'), job.address, JSON.stringify({ score: r.result.score, at: job.doneAt, id })]);
        }
        await this.pipe(cmds);
        more = Number(await this.cmd('LLEN', this.k('q'))) > 0;
      } else {
        await this.pipe([
          state === undefined ? ['DEL', this.k('st:' + id)] : ['SET', this.k('st:' + id), L.pack(state), 'EX', 86400],
          ['SET', this.k('job:' + id), JSON.stringify(job), 'EX', RESULT_TTL],
        ]);
        more = true;
      }
      return { id, done: r.done, more };
    } finally {
      const holder = await this.cmd('GET', this.k('lock')).catch(() => null);
      if (holder === lock) await this.cmd('DEL', this.k('lock')).catch(() => null);
    }
  }

  // The side TVs of the page (21/12/2026): a small copy of the queue, kept in one key so that pages watching it cost one
  // command per look (Upstash bills each command) and the whole queue is read again at most every TV_FRESH ms.
  async tv() {
    const raw = await this.cmd('GET', this.k('tv'));
    const old = raw ? JSON.parse(raw) : null;
    if (old && Date.now() - old.at < (old.idle ? TV_IDLE_MS : TV_BUSY_MS)) return { tv: old, busy: null };
    const snap = await this.snapshot();
    const v = j => {
      const r = j.result;
      if (!r) return 'q';
      if (r.verdict === 'REJECTED') return 'no';
      if (j.kind === 'wallet') return r.status === 'WATCHLIST' ? 'watch' : 'q';
      return r.passed ? 'ok' : 'watch';
    };
    const brief = j => ({ id: j.id, kind: j.kind, address: j.address, symbol: j.symbol || null });
    const r = snap.running;
    const tv = {
      enabled: true, at: Date.now(), idle: !r && !snap.waiting.length,
      running: r ? Object.assign(brief(r), { stage: r.stage, progress: r.progress || 0, etaSec: r.etaSec, startedAt: r.startedAt }) : null,
      waiting: snap.waiting.length,
      next: snap.waiting.slice(0, 4).map(j => Object.assign(brief(j), { startsInSec: j.startsInSec })),
      recent: snap.recent.slice(0, 8).map(j => Object.assign(brief(j), { v: v(j), doneAt: j.doneAt })),
    };
    await this.cmd('SET', this.k('tv'), JSON.stringify(tv), 'EX', 900);
    return { tv, busy: snap.busy };
  }

  async hasWork() {
    const [cur, n, lock] = await this.pipe([['GET', this.k('cur')], ['LLEN', this.k('q')], ['GET', this.k('lock')]]);
    return { work: !!cur || Number(n) > 0, locked: !!lock };
  }
}

function failed(job, reason) {
  return { kind: job.kind, chain: L.CHAIN, address: job.address, verdict: 'QUARANTINE', status: 'NO_DATA', passed: false,
    reasons: [reason], observedAt: new Date().toISOString() };
}

// What the page shows while it runs: the stage and, in the long steps, how far it got.
function detail(job) {
  const s = job.s || {};
  if (job.kind === 'token' && s.deep && s.deep.phase && s.deep.hi > s.deep.lo) {
    return { blocks: Math.min(s.deep.hi - s.deep.lo, s.deep.scanned || 0), of: s.deep.hi - s.deep.lo, phase: s.deep.phase };
  }
  if (job.kind === 'wallet' && s.end && s.start && s.cursor != null) {
    const of = s.end - s.start;
    return { blocks: Math.min(of, s.end - s.cursor), of, days: Math.round(10 * (s.end - s.cursor) / Math.max(1, of) * 30) / 10 };
  }
  return null;
}

// Short form of a result for the list (the full result comes with ?id=).
function summary(r) {
  if (!r) return null;
  const o = { verdict: r.verdict, passed: !!r.passed, reasons: (r.reasons || []).slice(0, 6), status: r.status };
  if (r.kind === 'wallet') { o.score = r.score; o.closed = r.stats ? r.stats.closed : null; o.onMap = r.onMap || null; }
  if (r.kind === 'token' && r.market) { o.fdv = r.market.fdv; o.liquidity = r.market.liquidity; }
  return o;
}

module.exports = { Queue, MOD, summary, envName, DEFAULT_MS };
