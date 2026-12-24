'use strict';
// The scan queue, in the order they arrive. Since 22/12/2026 up to 5 analyses run at the same time, one per side TV of the
// page (owner: "existem 5 tvs, 1 sendo pesquisado em cada tv, mostrando várias fases do processo, e ao clicar na tv mostra o
// token sendo investigado em tempo real"); before that, one at a time ("a fila vai analisar token um por um"). SCAN_SLOTS=1
// goes back to one at a time. Lives in Upstash Redis; the work runs in short ticks of api/scan.js (each under a minute),
// chained one after the other, so a 10-minute analysis survives the function time limit. Each slot (TV) has its own current
// job and lock: slot 0 keeps the old key names (`cur`, `lock`), so a job running when this version goes live goes on.
const crypto = require('node:crypto');
const L = require('./_scan_lib.cjs');
const TOKEN = require('./_scan_token.cjs');
const WALLET = require('./_scan_wallet.cjs');
const AUTO = require('./_scan_auto.cjs');
const LINKS = require('./_scan_links.cjs');
const NAMES = require('./_scan_names.cjs');

const MOD = { token: TOKEN, wallet: WALLET };
const MAX_WAITING = Number(process.env.SCAN_MAX_WAITING || 40);
const PER_IP_HOUR = Number(process.env.SCAN_PER_IP_HOUR || 6);
const JOB_MAX_MS = Number(process.env.SCAN_JOB_MAX_MS || 40 * 60 * 1000);   // owner, 22/12/2026 (it was 16)
const IDLE_MS = 90 * 1000;                // no tick for this long = nobody was working on the job: not counted in its time
const KEEP_MS = 2000;                    // a step's work is kept at most this often, in case the step is dropped
const RESULT_TTL = 3 * 86400;
const REUSE_UNREAD_MS = 60 * 1000;         // ...but one that could not be checked can be asked again after a minute
const REUSE_MS = 30 * 60 * 1000;          // the same address sent again within 30 min gets the same result
const LOCK_MS = 75000;
const OVERRUN_MS = 3000;                 // a step still running this long after its deadline is dropped (see tick)
const DEFAULT_MS = { token: 9 * 60 * 1000, wallet: 9 * 60 * 1000 };   // measured 21/12: a full token check ~9 min, a wallet ~9 min
const RECENT = 30;
const WALLETS_KEEP_S = 14 * 86400;       // how long the reading of a wallet counts for the rotation of the map
const TV_BUSY_MS = 12000;                // TV copy of the queue: read again every 12 s while something runs or waits
const TV_IDLE_MS = 90000;                // and every 90 s when the queue is empty
const SLOTS_MAX = 5;                     // the page has 5 side TVs
const LIVE_MS = Number(process.env.SCAN_LIVE_MS || 8000);   // a running job is saved this often in the middle of a tick (live screen)
const AVG = { v: null, at: 0 };          // averages, kept a minute in memory for the live screen (?live=)

// Jobs the server put in the queue by itself have a longer id, so the queue tells them apart without reading them.
const AUTO_ID = /^a[0-9a-f]{12}$/;
const isAuto = id => AUTO_ID.test(id || '');

const envName = env => (env.VERCEL_ENV === 'production' ? 'prod' : env.VERCEL_ENV === 'preview' ? 'preview' : 'dev');

// How an analysis ended, in one word: the side TVs, and the address of a token whose result is gone.
function short(j) {
  const r = j.result;
  if (!r) return 'q';
  if (r.verdict === 'REJECTED') return 'no';
  if (j.kind === 'wallet') return r.status === 'WATCHLIST' ? 'watch' : 'q';
  return r.passed ? 'ok' : r.unchecked ? 'nc' : 'watch';
}

class Queue {
  constructor(store, env = process.env) {
    this.store = store;
    this.env = envName(env);
    this.salt = env.SCAN_SALT || 'nexora-scan';
    this.slots = Math.max(1, Math.min(SLOTS_MAX, Math.round(Number(env.SCAN_SLOTS || SLOTS_MAX)) || SLOTS_MAX));
  }
  k(name, shared) { return 'nx:scan:' + (shared ? '' : this.env + ':') + name; }
  curK(i) { return this.k(i ? 'cur:' + i : 'cur'); }
  lockK(i) { return this.k(i ? 'lock:' + i : 'lock'); }
  curKeys() { return Array.from({ length: this.slots }, (_, i) => this.curK(i)); }
  lockKeys() { return Array.from({ length: this.slots }, (_, i) => this.lockK(i)); }
  // Can a fresh tick do something? (a slot with a job and nobody on it, or a free slot and someone waiting)
  busyOf(curs, len, locks) {
    let can = false;
    for (let i = 0; i < this.slots; i++) if (!(locks || [])[i] && ((curs || [])[i] || len > 0)) can = true;
    return { work: (curs || []).some(Boolean) || len > 0, locked: !can };
  }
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
      if (job && (job.status !== 'done' || Date.now() - job.doneAt < (job.result && job.result.unchecked ? REUSE_UNREAD_MS : REUSE_MS))) return { job, reused: true };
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
    await this.nameIt(job);
    await this.pipe([
      ['SET', this.k('job:' + job.id), JSON.stringify(job), 'EX', RESULT_TTL],
      ['SET', dedupe, job.id, 'EX', RESULT_TTL],
      ['RPUSH', this.k('q'), job.id],
      ['DEL', this.k('tv')],               // the side TVs and the terminal panel show the new job on the next look
    ]);
    return { job, reused: false };
  }

  // Its address on the site, /$name (api/_scan_names.cjs), as soon as the symbol is known. Without one the page uses the contract.
  async nameIt(job) {
    if (job.kind === 'token' && job.symbol && !job.sl) job.sl = await NAMES.claim(this.store, this.k('names'), job.address, job.symbol).catch(() => null);
  }

  // GET /api/scan?name=: the last analysis of the token (or wallet) of an address, or what is left of it after 3 days.
  async byName(name) {
    const n = await NAMES.find(this.store, this.k('names'), name);
    if (!n) return null;
    const [t, w] = (await this.cmd('MGET', this.k('addr:token:' + n.address), this.k('addr:wallet:' + n.address))) || [];
    const job = (t || w) ? await this.status(t || w) : null;
    return job ? { job } : n.symbol ? { gone: n } : null;
  }

  // Is the 12-hour round on? It starts by itself the first time the queue is found empty after this code goes live (one key per round).
  async round(now = Date.now()) {
    if (!AUTO.ROUND) return false;
    const key = this.k('auto:round:' + AUTO.ROUND);
    let at = Number(await this.cmd('GET', key));
    if (!at) { await this.cmd('SET', key, String(now), 'NX', 'EX', 30 * 86400); at = now; }
    return now - at < AUTO.ROUND_MS;
  }

  // The five of a batch ended (nobody running, nobody waiting): the next five, while the 12-hour round is on.
  async refill(pick = AUTO.pick) {
    if (!AUTO.on() || !AUTO.ROUND) return 0;
    const [curs, n] = await this.pipe([['MGET', ...this.curKeys()], ['LLEN', this.k('q')]]);
    if ((curs || []).some(Boolean) || Number(n) > 0 || !(await this.round())) return 0;
    return this.auto(pick);
  }

  // Empty queue: the server fills it by itself (api/_scan_auto.cjs), once an hour, or as soon as the last five end while the
  // 12-hour round is on. Returns how many it added.
  async auto(pick = AUTO.pick) {
    if (!AUTO.on()) return 0;
    if (await this.cmd('SET', this.k('auto:due'), '1', 'NX', 'EX', AUTO.EVERY_S) !== 'OK') return 0;
    if (await this.round()) await this.cmd('SET', this.k('auto:due'), '1', 'EX', AUTO.ROUND_GAP_S);
    const raw = await this.cmd('GET', this.k('auto:st'));
    const { items, state } = await pick(raw ? JSON.parse(raw) : {});
    if (!items.length) {                      // the sources did not answer: try again in 5 minutes, not in an hour
      await this.cmd('SET', this.k('auto:due'), '1', 'EX', 300);
      return 0;
    }
    const cmds = [['SET', this.k('auto:st'), JSON.stringify(state), 'EX', 30 * 86400]];
    for (const x of items) {
      const job = { id: 'a' + crypto.randomBytes(6).toString('hex'), kind: x.kind, address: x.address, symbol: x.symbol || null,
        status: 'queued', createdAt: Date.now(), startedAt: null, doneAt: null, stage: null, progress: 0, by: 'auto', auto: true };
      cmds.push(['SET', this.k('job:' + job.id), JSON.stringify(job), 'EX', RESULT_TTL],
        ['SET', this.k('addr:' + x.kind + ':' + x.address), job.id, 'EX', RESULT_TTL], ['RPUSH', this.k('q'), job.id]);
    }
    cmds.push(['DEL', this.k('tv')]);
    await this.pipe(cmds);
    return items.length;
  }

  // The job this slot works on now. A visitor never waits for an analysis the server started by itself: that one goes back
  // to the end of the queue, with what it already read, and the visitor's takes the slot.
  async next(slot, id) {
    const curKey = this.curK(slot);
    for (let i = 0; i <= MAX_WAITING; i++) {
      if (id && !isAuto(id)) return id;
      if (id) {
        const ids = (await this.cmd('LRANGE', this.k('q'), 0, MAX_WAITING)) || [];
        if (!ids.some(x => !isAuto(x))) return id;
        const job = await this.getJob(id);
        if (job && job.status === 'running') {
          job.status = 'queued'; job.pausedAt = Date.now(); delete job.slot; delete job.workedAt;
          await this.cmd('SET', this.k('job:' + id), JSON.stringify(job), 'EX', RESULT_TTL);
        }
        await this.pipe([['RPUSH', this.k('q'), id], ['DEL', curKey]]);
      }
      id = await this.cmd('LPOP', this.k('q'));
      if (!id) return null;
      await this.cmd('SET', curKey, id);
    }
    return id;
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

  // The whole queue as the page shows it: the running analyses (one per slot / TV), the waiting list (with how long until
  // each starts: the next slot to free up takes it) and the latest results.
  async snapshot() {
    // Upstash bills each command: one pipeline of 5 and one MGET for all the jobs keep a look at the queue at 6 commands.
    const [curs, ids, recent, pair, locks] = await this.pipe([['MGET', ...this.curKeys()], ['LRANGE', this.k('q'), 0, MAX_WAITING],
      ['LRANGE', this.k('recent'), 0, RECENT - 1], ['MGET', this.k('avg:token'), this.k('avg:wallet')], ['MGET', ...this.lockKeys()]]);
    const cur = curs || [];
    const all = [...new Set([...cur, ...(ids || []), ...(recent || [])].filter(Boolean))];
    const raws = all.length ? (await this.cmd('MGET', ...all.map(id => this.k('job:' + id)))) || [] : [];
    const byId = {};
    all.forEach((id, i) => { if (raws[i]) byId[id] = JSON.parse(raws[i]); });
    const avg = this.avgOf(pair);
    const runs = [];
    const times = [];
    for (let i = 0; i < this.slots; i++) {
      const j = cur[i] && byId[cur[i]];
      times.push(j ? this.remaining(j, avg) : 0);
      if (j) runs.push({ ...this.pub(j), slot: i, etaSec: Math.round(this.remaining(j, avg) / 1000) });
    }
    const waiting = [];
    // Visitors first; an analysis the server started by itself gives its slot to them within one tick (see next()).
    const line = [...(ids || []).filter(id => !isAuto(id)), ...(ids || []).filter(isAuto)];
    if (line.length && !isAuto(line[0])) for (let i = 0; i < this.slots; i++) if (isAuto(cur[i])) times[i] = Math.min(times[i], 50000);
    line.forEach((id, i) => {
      const j = byId[id];
      if (!j) return;
      let k = 0;
      for (let x = 1; x < times.length; x++) if (times[x] < times[k]) k = x;
      const wait = times[k];
      waiting.push({ ...this.pub(j), position: i + 1, startsInSec: Math.round(wait / 1000), etaSec: Math.round((wait + avg[j.kind]) / 1000) });
      times[k] = wait + avg[j.kind];
    });
    const first = runs.slice().sort((a, b) => (a.startedAt || 0) - (b.startedAt || 0))[0] || null;
    const out = {
      enabled: true, now: Date.now(), slots: this.slots, avgSec: { token: Math.round(avg.token / 1000), wallet: Math.round(avg.wallet / 1000) },
      running: first, runs,
      waiting, recent: (recent || []).map(id => byId[id]).filter(Boolean).map(j => this.pub(j)),
    };
    // Same answer as hasWork(), without three more commands; left out of the JSON the page gets.
    Object.defineProperty(out, 'busy', { value: this.busyOf(cur, (ids || []).length, locks) });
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
    const o = { id: j.id, kind: j.kind, address: j.address, symbol: j.symbol, ...(j.sl ? { sl: j.sl } : {}), status: j.status, stage: j.stage, progress: j.progress,
      detail: j.detail || null, createdAt: j.createdAt, startedAt: j.startedAt, doneAt: j.doneAt };
    if (j.slot != null) o.slot = j.slot;
    if (j.earlyAt) o.earlyAt = j.earlyAt;
    if (j.early && j.status === 'running') o.early = j.early;   // it cannot pass any more: the reason is known, the rest goes on
    // the phases and what was read so far: whole while it runs (and in the full result), as a short code in the lists
    if (j.live) { if (full || j.status === 'running') o.live = j.live; else o.p = phaseCode(j.live); }
    if (j.log && (full || j.status === 'running')) o.log = full ? j.log : j.log.slice(-2);      // the messages of the analysis
    if (j.result) o.result = full ? j.result : summary(j.result);
    return o;
  }

  // A running job as the live screen follows it (GET /api/scan?live=<id>): one command, no snapshot of the queue.
  async peek(id) {
    const job = await this.getJob(id);
    if (!job) return null;
    const out = this.pub(job, false);
    if (job.live) out.live = job.live;
    if (job.log) out.log = job.log;
    if (job.status === 'running') {
      if (!AVG.v || Date.now() - AVG.at > 60000) { AVG.v = await this.averages(); AVG.at = Date.now(); }
      out.position = 0;
      out.etaSec = Math.round(this.remaining(job, AVG.v) / 1000);
    }
    return out;
  }

  // One tick of the worker: picks a slot (a started job nobody is working on first, then a free slot when someone waits),
  // takes its lock, works on its job until the deadline, saves, releases. `fanout`: this tick started a job, others wait and
  // another slot is free, so api/scan.js starts one more chain of ticks (that is how up to 5 run at the same time).
  async tick(deadline, log = () => {}) {
    const [curs, len, locks] = await this.pipe([['MGET', ...this.curKeys()], ['LLEN', this.k('q')], ['MGET', ...this.lockKeys()]]);
    const cur = curs || [], lk = locks || [], waiting = Number(len) || 0;
    const order = [];
    for (let i = 0; i < this.slots; i++) if (cur[i] && !lk[i]) order.push(i);
    if (waiting > 0) for (let i = 0; i < this.slots; i++) if (!cur[i] && !lk[i]) order.push(i);
    if (!order.length) return cur.some(Boolean) || waiting > 0 ? { busy: true } : { idle: true };
    const lock = crypto.randomBytes(8).toString('hex');
    const free = order.filter(i => !cur[i]).length;
    for (const slot of order) {
      const got = await this.cmd('SET', this.lockK(slot), lock, 'NX', 'PX', LOCK_MS);
      if (got === 'OK') return this.runSlot(slot, lock, deadline, log, free);
    }
    return { busy: true };
  }

  async runSlot(slot, lock, deadline, log, free) {
    const curKey = this.curK(slot);
    let more = false, fanout = false;
    try {
      let id = await this.cmd('GET', curKey);
      const had = !!id;
      id = await this.next(slot, id);
      if (!id) return { idle: true };
      if (!had) fanout = free > 1 && Number(await this.cmd('LLEN', this.k('q'))) > 0;
      const job = await this.getJob(id);
      if (!job) { await this.cmd('DEL', curKey); return { more: true }; }
      if (job.status === 'queued') {
        job.status = 'running';
        if (job.pausedAt && job.startedAt) {   // it had given its slot to a visitor: the pause does not count
          const gap = Date.now() - job.pausedAt;
          job.startedAt += gap;
          for (const k of Object.keys(job.ts || {})) if (typeof job.ts[k] === 'number') job.ts[k] += gap;
        } else job.startedAt = Date.now();
        delete job.pausedAt;
      }
      job.slot = slot;
      await this.nameIt(job);
      // The time limit counts work, not the time a job stood still with nobody moving the queue (at most 6 such gaps).
      const still = job.workedAt ? Date.now() - job.workedAt : 0;
      if (still > IDLE_MS && (job.gaps || 0) < 6) {
        job.gaps = (job.gaps || 0) + 1;
        job.startedAt += still;
        for (const k of Object.keys(job.ts || {})) if (typeof job.ts[k] === 'number') job.ts[k] += still;
      }
      job.workedAt = Date.now();
      const packed = await this.cmd('GET', this.k('st:' + id));
      job.s = packed ? L.unpack(packed) : undefined;
      const mod = MOD[job.kind];
      // What the step finished so far, in case it has to be dropped: called by the analyses only where their state is whole.
      let kept = null, keptAt = 0, working = null;
      const save = () => {
        if (!working || !working.s) return;
        working.s.fails = 0;                 // it moved on: only failures in a row count
        if (Date.now() - keptAt < KEEP_MS) return;
        kept = L.pack(working.s); keptAt = Date.now();
      };
      const ctx = { deadline, store: this.store, k: (n, shared) => this.k(n, shared), log, save };
      // The time limit is checked before the work too, and a step that outlives its deadline is dropped with the last saved
      // state: a function killed by the platform saves nothing, and the same job would hold the queue forever (21/12/2026).
      const expired = () => Date.now() - job.startedAt > JOB_MAX_MS;
      const close = () => ({ done: true, late: true, result: mod.abort ? mod.abort(job) : failed(job, 'SCAN_TIMEOUT') });
      let r, timer, beat, saving = null;
      try {
        if (expired()) r = close();
        else {
          const work = { ...job };           // a dropped step keeps running for a moment: it must not touch what is saved
          working = work;
          // Live: while the step runs, the job is saved every LIVE_MS with its phase and what it read so far (the TVs and the
          // live screen follow it). The last save is awaited before the end of the tick, so it never lands after it.
          const show = () => {
            if (saving || working !== work) return;
            let view;
            try { view = this.view(work, mod); } catch (e) { return; }
            saving = this.cmd('SET', this.k('job:' + id), JSON.stringify(view), 'EX', RESULT_TTL).catch(() => null).then(() => { saving = null; });
          };
          beat = setInterval(show, LIVE_MS);
          ctx.show = show;                   // something worth seeing now (the early answer): not in 8 s
          const late = new Promise(ok => { timer = setTimeout(ok, Math.max(0, deadline.left()) + OVERRUN_MS, 'late'); });
          const step = mod.step(work, ctx);
          step.catch(() => {});
          const got = await Promise.race([step, late]);
          clearInterval(beat);
          if (got === 'late') {
            log('step dropped: still running after its deadline (' + (work.stage || '?') + ')');
            working = null;
            const back = kept || packed;
            job.s = back ? L.unpack(back) : undefined;
            if (work.log) job.log = work.log;
            if (kept) { job.ts = { ...work.ts }; job.stage = work.stage; }
            r = { done: false };
          } else { Object.assign(job, work); r = got; }
        }
      } catch (e) {
        log('step crashed: ' + (e && e.stack || e));
        job.crashes = (job.crashes || 0) + 1;
        r = job.crashes >= 3 ? { done: true, result: failed(job, 'SCAN_FAILED') } : { done: false };
      } finally { clearTimeout(timer); clearInterval(beat); if (saving) await saving; }
      if (!r.done && expired()) r = close();
      job.progress = r.done ? 1 : Math.round(mod.progress(job) * 1000) / 1000;
      job.detail = detail(job);
      job.workedAt = Date.now();
      try { job.live = mod.live ? closeLive(mod.live(job), r.done) : null; } catch (e) { job.live = null; }
      if (!job.symbol && job.s && job.s.meta && job.s.meta.symbol) job.symbol = job.s.meta.symbol;
      await this.nameIt(job);
      const state = job.s;
      delete job.s;
      if (r.done) {
        job.status = 'done';
        delete job.early;
        job.doneAt = Date.now();
        job.result = r.result;
        if (r.result && r.result.symbol) job.symbol = r.result.symbol;
        const keep = job.keep;
        delete job.keep;
        const took = job.doneAt - job.startedAt;
        const avgKey = this.k('avg:' + job.kind);
        const prev = Number(await this.cmd('GET', avgKey)) || DEFAULT_MS[job.kind];
        const cmds = [
          ['SET', this.k('job:' + id), JSON.stringify(job), 'EX', RESULT_TTL],
          ['DEL', this.k('st:' + id)], ['DEL', curKey],
          ['LPUSH', this.k('recent'), id], ['LTRIM', this.k('recent'), 0, RECENT - 1],
          ...(job.sl ? [['HSET', this.k('names'), job.sl, NAMES.row(job, short(job))]] : []),
          ['DEL', this.k('tv')],             // the result shows on the next look, not after the idle copy expires
        ];
        // The waiting time follows full analyses only (a token that fails the first checks ends in seconds).
        if (took >= 120000 && !r.late) cmds.push(['SET', avgKey, String(Math.round(0.7 * prev + 0.3 * took))]);
        if (job.kind === 'wallet' && r.result && r.result.candidate) {
          cmds.push(['HSET', this.k('cand'), job.address, JSON.stringify({ score: r.result.score, at: job.doneAt, id })]);
        }
        // every wallet read again: the ones of the map (still good?) and the approved ones that may take a place there
        if (job.kind === 'wallet' && keep) cmds.push(['HSET', this.k('wr'), job.address, JSON.stringify({ ...keep, at: Math.floor(job.doneAt / 1000), id })]);
        else if (job.kind === 'wallet' && r.result && r.result.coverage && r.result.coverage.complete) cmds.push(['HDEL', this.k('wr'), job.address]);
        await this.pipe(cmds);
        more = Number(await this.cmd('LLEN', this.k('q'))) > 0;
      } else {
        await this.pipe([
          state === undefined ? ['DEL', this.k('st:' + id)] : ['SET', this.k('st:' + id), L.pack(state), 'EX', 86400],
          ['SET', this.k('job:' + id), JSON.stringify(job), 'EX', RESULT_TTL],
        ]);
        more = true;
      }
      return { id, slot, done: r.done, more, fanout };
    } finally {
      const holder = await this.cmd('GET', this.lockK(slot)).catch(() => null);
      if (holder === lock) await this.cmd('DEL', this.lockK(slot)).catch(() => null);
    }
  }

  // The job as saved in the middle of a tick: the work copy's stage, progress and live view, without the analysis state.
  view(work, mod) {
    const v = { ...work };
    v.progress = Math.round(mod.progress(work) * 1000) / 1000;
    v.detail = detail(work);
    v.live = mod.live ? mod.live(work) : null;
    if (!v.symbol && work.s && work.s.meta && work.s.meta.symbol) v.symbol = work.s.meta.symbol;
    delete v.s;
    return v;
  }

  // The side TVs of the page (21/12/2026): a small copy of the queue, kept in one key so that pages watching it cost one
  // command per look (Upstash bills each command) and the whole queue is read again at most every TV_FRESH ms.
  async tv() {
    const raw = await this.cmd('GET', this.k('tv'));
    const old = raw ? JSON.parse(raw) : null;
    if (old && Date.now() - old.at < (old.idle ? TV_IDLE_MS : TV_BUSY_MS)) return { tv: old, busy: null };
    const snap = await this.snapshot();
    const brief = j => ({ id: j.id, kind: j.kind, address: j.address, symbol: j.symbol || null, ...(j.sl ? { sl: j.sl } : {}) });
    const run = r => Object.assign(brief(r), { slot: r.slot, stage: r.stage, progress: r.progress || 0, etaSec: r.etaSec, startedAt: r.startedAt,
      detail: r.detail || null, live: r.live || null, ...(r.log ? { log: r.log.slice(-2) } : {}), ...(r.early ? { early: r.early } : {}) });
    const runs = snap.runs.map(run);
    const r = snap.running;
    const tv = {
      enabled: true, at: Date.now(), idle: !runs.length && !snap.waiting.length, slots: snap.slots,
      running: r ? run(r) : null, runs,                        // `running` = the oldest run (pages from before the 5 TVs)
      waiting: snap.waiting.length,
      next: snap.waiting.slice(0, 4).map(j => Object.assign(brief(j), { startsInSec: j.startsInSec })),
      recent: snap.recent.slice(0, 8).map(j => Object.assign(brief(j), { v: short(j), doneAt: j.doneAt }, j.p ? { p: j.p } : {})),
    };
    await this.cmd('SET', this.k('tv'), JSON.stringify(tv), 'EX', 900);
    return { tv, busy: snap.busy, empty: tv.idle };
  }

  // The tokens that passed (FASE 2), newest first: read by the top 10 job (scripts/radar/top10.py) and by the TOP TOKENS page.
  async passed() {
    const key = this.k('acc');
    const { keep, old } = await LINKS.accepted(this.store, key);
    if (old.length) await this.cmd('HDEL', key, ...old);
    return { enabled: true, at: Math.floor(Date.now() / 1000), tokens: keep };
  }

  // The wallets read in the last days, for the rotation of the map (GET /api/scan?wallets=1): `rev` = wallets of the map read
  // again, `cand` = approved wallets that are not on it.
  async wallets(now = Math.floor(Date.now() / 1000)) {
    const flat = (await this.cmd('HGETALL', this.k('wr'))) || [], all = [], old = [];
    for (let i = 0; i + 1 < flat.length; i += 2) {
      let v; try { v = JSON.parse(flat[i + 1]); } catch { v = null; }
      if (!v || !L.ADDRESS.test(flat[i]) || now - v.at > WALLETS_KEEP_S) old.push(flat[i]); else all.push({ a: flat[i], ...v });
    }
    if (old.length) await this.cmd('HDEL', this.k('wr'), ...old);
    all.sort((x, y) => (y.s || 0) - (x.s || 0));
    return { enabled: true, at: now, cand: all.filter(x => !x.map && x.ok).slice(0, 60), rev: all.filter(x => x.map) };
  }

  async hasWork() {
    const [curs, n, locks] = await this.pipe([['MGET', ...this.curKeys()], ['LLEN', this.k('q')], ['MGET', ...this.lockKeys()]]);
    return this.busyOf(curs, Number(n) || 0, locks);
  }
}

// A finished analysis: a phase that was still running was cut (time limit or failure), the ones after it never ran.
function closeLive(lv, done) {
  if (!lv || !done) return lv;
  lv.ph = lv.ph.map(p => (p.st === 'run' ? { ...p, st: 'cut' } : p.st === 'wait' ? { ...p, st: 'skip' } : p));
  return lv;
}

// The phases in a few letters, for the lists and the TVs: o passed, x failed, s skipped, c cut, r running, . waiting.
function phaseCode(lv) {
  return lv && lv.ph ? lv.ph.map(p => ({ ok: 'o', no: 'x', skip: 's', cut: 'c', run: 'r' }[p.st] || '.')).join('') : null;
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
  if (r.unchecked) o.unchecked = true;
  if (r.kind === 'token' && r.market) { o.fdv = r.market.fdv; o.liquidity = r.market.liquidity; }
  if (r.phase2) o.p2 = { n: r.phase2.links ? r.phase2.links.length : null, place: r.phase2.place };
  return o;
}

module.exports = { Queue, MOD, summary, envName, DEFAULT_MS, phaseCode, SLOTS_MAX, isAuto };
