'use strict';
// NEXORA PREMIUM on the server (21/12/2026): putting a token or a wallet in the scan queue needs at least MIN $NEXORA in the
// wallet the page says is connected ("holder"). The balance is read with eth_call balanceOf on the Robinhood Chain RPC.
// Config from the build (scripts/premium.py → api/_premium.json); off = no check.
// There is no signature (the owner removed it on 16/12/2026), so the server cannot prove the person owns the holder
// address: this stops anyone without a holder address, not someone who types a holder's address by hand.
const L = require('./_scan_lib.cjs');

let CFG = { on: false };
try { CFG = require('./_premium.json'); } catch { CFG = { on: false }; }
const ADDRESS = /^0x[0-9a-fA-F]{40}$/;

async function check(holder) {
  if (!CFG.on) return { ok: true, off: true };
  const a = String(holder || '').trim().toLowerCase();
  if (!ADDRESS.test(a)) return { ok: false, reason: 'no_wallet' };
  const [res] = await L.batch([['eth_call', [{ to: CFG.token, data: '0x70a08231' + a.slice(2).padStart(64, '0') }, 'latest']]],
    { workers: 1, tries: 4, timeout: 10000 });
  if (res == null) return { ok: false, reason: 'unavailable' };
  const raw = L.big(res);
  const min = BigInt(CFG.min) * 10n ** BigInt(CFG.dec);
  const tokens = Number(raw / 10n ** BigInt(Math.max(0, CFG.dec - 2))) / 100;
  return { ok: raw >= min, reason: raw >= min ? null : 'low_balance', tokens };
}

// FREE SCANS (25/12/2026, the owner: "pessoas com a wallet recém conectada têm direito a scan grátis até o dia 3 de janeiro"): while
// the promotion is on, a connected wallet without the minimum sends CFG.promo.max TOKENS to the queue (a wallet reads 30 days and
// stays premium). Counted per wallet, in the queue's Redis; CFG.promo.day is a ceiling for the whole site in a day, so a post
// that goes far cannot spend the month of the free Upstash plan. An analysis that already existed does not count (back()).
function promo(now = Date.now()) {
  const p = CFG.on && CFG.promo;
  return p && p.max > 0 && now < p.until ? p : null;
}
const day = now => new Date(now).toISOString().slice(0, 10);
const freeKey = (queue, p, holder) => queue.k('free:' + p.id + ':' + String(holder).trim().toLowerCase());

async function freeLeft(queue, holder, now = Date.now()) {
  const p = promo(now);
  if (!p) return null;
  const n = queue && ADDRESS.test(String(holder || '').trim()) ? Number(await queue.cmd('GET', freeKey(queue, p, holder))) || 0 : 0;
  return { max: p.max, left: Math.max(0, p.max - n), until: p.until };
}

async function freeTake(queue, holder, now = Date.now()) {
  const p = promo(now);
  if (!p) return { ok: false, reason: 'low_balance', free: null };
  const mine = freeKey(queue, p, holder), all = queue.k('free:' + p.id + ':day:' + day(now));
  const ttl = Math.ceil((p.until - now) / 1000) + 86400;
  const [n, d] = await queue.pipe([['INCR', mine], ['INCR', all], ['EXPIRE', mine, ttl], ['EXPIRE', all, 2 * 86400]]);
  const back = () => queue.pipe([['DECR', mine], ['DECR', all]]);
  const free = left => ({ max: p.max, left, until: p.until });
  if (Number(n) > p.max) { await back(); return { ok: false, reason: 'free_used', free: free(0) }; }
  if (Number(d) > p.day) { await back(); return { ok: false, reason: 'free_day', free: free(p.max - Number(n) + 1) }; }
  return { ok: true, free: free(p.max - Number(n)), back: async () => { await back(); return free(p.max - Number(n) + 1); } };
}

module.exports = { CFG, check, promo, freeLeft, freeTake };
