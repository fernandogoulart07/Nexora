'use strict';
// The money really in the pool, and who took liquidity out: the server side of scripts/radar/pool_lp.py (22/12/2026).
// Five tokens passed every check with an empty pool: the dev added ETH, took everything out minutes later, and the public quote
// went on showing the old liquidity. Read on chain here: every position of the V4 pool (ModifyLiquidity events, priced at the
// current tick) or the balance of a V2 / V3 pool; who signed each removal; and the other pools the dev group opened and emptied.
const L = require('./_scan_lib.cjs');

const MODIFY = '0xf208f4912782fd25c7f114ca3723a2d5dd6f3bcc3ac8db5af63baa85f711d5ec';
const BURN_V2 = '0xdccd412f0b1252819cb1fd330b93224ca42612892bb3f4f789976e6d81936496';
const BURN_V3 = '0x0c396cd989a39f4459b5fa1aed6a9a8dcdbc45908acfd67e028cd568da98982c';
const ADDS = new Set(['0x4c209b5fc8ad50758f13e2e1088ba56a560dff690a1c6fef26394f4c03821c4f', '0x7a53080ba414158be7ec69b987b5fb7d07dee101fe85488f0853ae16239d0bde']);
const POSM = '0x58daec3116aae6d93017baaea7749052e8a04fa7';       // Uniswap V4 PositionManager on Robinhood
const SPAN = 10000000, BEFORE = 3000, LOOKBACK = 7 * 86400 * 10; // 0.1 s blocks
const MAX_WALLETS = 24, MAX_POOLS = 12, MAX_TXS = 600, MIN_SHARE = 0.2;
const VIA = { seed: 0, funder: 1, eth: 2, weth: 3, usdg: 3, sibling: 4, token: 5 };
const lc = a => String(a || '').toLowerCase();

class Unread extends Error {}
function rethrow(e, what) {
  if (e.soft || e instanceof Unread) throw e;
  if (L.Limited && e instanceof L.Limited) { const b = new L.Incomplete('pool: the node is busy'); b.soft = true; throw b; }
  throw new Unread(what + ': ' + String(e.message || e).slice(0, 80));
}

// ---------------------------------------------------------------- keccak-256 (the storage slot of a V4 pool)
const RC = ['1', '8082', '800000000000808a', '8000000080008000', '808b', '80000001', '8000000080008081', '8000000000008009', '8a', '88', '80008009',
  '8000000a', '8000808b', '800000000000008b', '8000000000008089', '8000000000008003', '8000000000008002', '8000000000000080', '800a',
  '800000008000000a', '8000000080008081', '8000000000008080', '80000001', '8000000080008008'].map(x => BigInt('0x' + x));
const ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]];
const M64 = (1n << 64n) - 1n, rol = (x, n) => (n ? ((x << BigInt(n)) | (x >> BigInt(64 - n))) & M64 : x), I5 = [0, 1, 2, 3, 4];
function keccak(bytes) {                                          // up to 135 bytes: one block is all that is needed here
  const b = Buffer.alloc(136); Buffer.from(bytes).copy(b); b[bytes.length] ^= 1; b[135] ^= 0x80;
  let a = I5.map(() => [0n, 0n, 0n, 0n, 0n]);
  for (let i = 0; i < 17; i++) a[i % 5][Math.floor(i / 5)] = b.readBigUInt64LE(8 * i);
  for (const rc of RC) {
    const c = I5.map(x => a[x].reduce((p, q) => p ^ q, 0n)), d = I5.map(x => c[(x + 4) % 5] ^ rol(c[(x + 1) % 5], 1)), t = I5.map(() => []);
    for (const x of I5) for (const y of I5) t[y][(2 * x + 3 * y) % 5] = rol(a[x][y] ^ d[x], ROT[x][y]);
    a = I5.map(x => I5.map(y => t[x][y] ^ (~t[(x + 1) % 5][y] & M64 & t[(x + 2) % 5][y])));
    a[0][0] ^= rc;
  }
  const o = Buffer.alloc(32); for (let i = 0; i < 4; i++) o.writeBigUInt64LE(a[i][0], 8 * i);
  return o.toString('hex');
}

// ---------------------------------------------------------------- positions of a V4 pool
const word = (d, i) => d.slice(2 + 64 * i, 66 + 64 * i);
const signed = h => BigInt.asIntN(256, BigInt('0x' + h));
function modify(lg) {
  return { pool: lc(lg.topics[1]), by: L.unpad(lg.topics[2]), lo: Number(signed(word(lg.data, 0))), hi: Number(signed(word(lg.data, 1))),
    delta: signed(word(lg.data, 2)), salt: word(lg.data, 3), tx: lg.transactionHash, block: L.int(lg.blockNumber) };
}
function positions(events) {
  const m = new Map();
  for (const e of events) {
    const k = [e.by, e.salt, e.lo, e.hi].join('|'), p = m.get(k) || { by: e.by, salt: e.salt, lo: e.lo, hi: e.hi, liq: 0n };
    p.liq += e.delta; m.set(k, p);
  }
  return [...m.values()].filter(p => p.liq > 0n);
}
function amounts(sqrt, pos) {                                     // [currency0, currency1], raw units
  let a0 = 0, a1 = 0;
  for (const q of pos) {
    const s0 = Math.pow(1.0001, q.lo / 2), s1 = Math.pow(1.0001, q.hi / 2), x = Math.min(Math.max(sqrt, s0), s1), l = Number(q.liq);
    a0 += l * (1 / x - 1 / s1); a1 += l * (x - s0);
  }
  return [a0, a1];
}

const view = async (to, data) => {
  const r = await L.call('eth_call', [{ to, data }, 'latest'], { tries: 3 }).catch(e => rethrow(e, 'call'));
  if (!r || r === '0x') throw new Unread('call ' + data.slice(0, 10) + ' empty');
  return r;
};
// `keep` (saved with the analysis): the pool's events are asked by check() and again by linked(); short lists are read once.
const KEEP_ROWS = 300;
async function logs(lo, head, topics, address, deadline, keep) {
  const key = keep && [address, topics.join(), lo, head].join('|');
  if (key && keep[key]) return keep[key];
  const rows = await L.logs(Math.max(0, lo), head, topics, { address, span: SPAN, deadline }).catch(e => rethrow(e, 'logs'));
  if (key && rows.length <= KEEP_ROWS) keep[key] = rows.map(r => ({ topics: r.topics, data: r.data, blockNumber: r.blockNumber, transactionHash: r.transactionHash }));
  return rows;
}
async function many(calls, what) {
  const r = calls.length ? await L.batch(calls, { workers: 3 }).catch(e => rethrow(e, what)) : [];
  if (r.some(x => x == null)) throw new Unread(what);
  return r;
}
async function signers(hashes) {
  const hs = [...new Set(hashes)];
  if (hs.length > MAX_TXS) throw new Unread('too many liquidity transactions');
  const tx = await many(hs.map(h => ['eth_getTransactionByHash', [h]]), 'liquidity transaction');
  return Object.fromEntries(hs.map((h, i) => [h, lc(tx[i].from)]));
}

// The liquidity went into another pool in the same transaction (launchpad graduation, range move): not taken out.
function movedPool(receipt, token, pools) {
  let out = 0n, into = 0n, adds = false;
  for (const lg of (receipt && receipt.logs) || []) {
    const t = lg.topics || [];
    if (ADDS.has(t[0]) || (t[0] === MODIFY && signed(word(lg.data, 2)) > 0n)) adds = true;
    if (t[0] === L.T.TRANSFER && t.length === 3 && lc(lg.address) === token) {
      const v = L.big(lg.data);
      if (pools.includes(L.unpad(t[1]))) out += v;
      if (pools.includes(L.unpad(t[2])) || adds) into += v;
    }
  }
  return adds && into * 10n >= out * 9n;
}

async function removed(token, removals, pools, group) {
  if (!removals.length) return [];
  const who = await signers(removals.map(r => r.tx));
  const mine = new Map(removals.filter(r => group.has(who[r.tx])).map(r => [r.tx, r.block])), hs = [...mine.keys()];
  const rc = await many(hs.map(h => ['eth_getTransactionReceipt', [h]]), 'removal receipt');
  return hs.filter((h, i) => !movedPool(rc[i], token, pools)).map(h => ({ tx: h, wallet: who[h], block: mine.get(h) }));
}

async function removalsOf(pool, from, head, deadline, keep) {
  if (pool.length === 66) {
    const ev = (await logs(from, head, [MODIFY, pool], L.A.POOL_MANAGER, deadline, keep)).map(modify);
    return { ev, list: ev.filter(e => e.delta < 0n), pools: [L.A.POOL_MANAGER] };
  }
  const v2 = await logs(from, head, [BURN_V2], pool, deadline, keep);
  const v3 = (await logs(from, head, [BURN_V3], pool, deadline, keep)).filter(x => BigInt('0x' + word(x.data, 0)) > 0n);
  return { ev: [], list: [...v2, ...v3].map(x => ({ tx: x.transactionHash, block: L.int(x.blockNumber) })), pools: [pool] };
}

// {usd, out: [{tx, wallet, block}], holds: share of the pool the group can still take out}
async function check(token, pool, priceUsd, mintBlock, head, group, deadline, keep) {
  const from = mintBlock - BEFORE, st = await removalsOf(pool, from, head, deadline, keep);
  let quote, raw, per, pos = [], c0, c1;
  if (pool.length === 66) {
    const init = await logs(from, head, [L.T.INIT_V4, pool], L.A.POOL_MANAGER, deadline);
    if (!init.length) throw new Unread('pool older than the launch or not found');
    c0 = L.unpad(init[0].topics[2]); c1 = L.unpad(init[0].topics[3]);
    if (token !== c0 && token !== c1) throw new Unread('pool of another token');
    const slot = keccak(Buffer.from(pool.slice(2) + '6'.padStart(64, '0'), 'hex'));
    const sq = BigInt(await view(L.A.POOL_MANAGER, '0x1e2eaeaf' + slot)) & ((1n << 160n) - 1n);
    const s = Number(sq) / 2 ** 96, p = s * s;
    pos = positions(st.ev);
    const a = amounts(s, pos);
    [quote, raw, per] = token === c0 ? [c1, a[1], p] : [c0, a[0], p ? 1 / p : 0];
  } else {
    c0 = L.unpad(await view(pool, '0x0dfe1681')); c1 = L.unpad(await view(pool, '0xd21220a7'));
    quote = token === c0 ? c1 : c0;
    const bal = async a => Number(BigInt(await view(a, '0x70a08231' + L.pad(pool).slice(2))));
    raw = await bal(quote);
    const s0 = await L.call('eth_call', [{ to: pool, data: '0x3850c7bd' }, 'latest'], { tries: 2 }).catch(e => { if (e.soft) throw e; return null; });
    if (s0 && s0.length > 66) { const p = (Number(BigInt('0x' + word(s0, 0))) / 2 ** 96) ** 2; per = token === c0 ? p : p ? 1 / p : 0; }
    else { const mine = await bal(token); per = mine ? raw / mine : 0; }
  }
  const dec = async a => (a === L.A.NATIVE ? 18 : Number(BigInt(await view(a, '0x313ce567'))));
  const qd = await dec(quote), qUsd = quote === L.A.USDG ? 1 : per && priceUsd ? priceUsd / (per * 10 ** (await dec(token) - qd)) : null;
  const usd = !raw ? 0 : qUsd == null ? null : raw / 10 ** qd * qUsd;
  const out = await removed(token, st.list, st.pools, group);
  let holds = 0;
  const total = pos.reduce((a, p) => a + p.liq, 0n);
  if (total && !out.length) {
    const big = pos.filter(p => p.liq * 100n >= total).sort((a, b) => (b.liq > a.liq ? 1 : -1)).slice(0, 40);
    const own = await L.batch(big.map(p => ['eth_call', [{ to: p.by, data: '0x6352211e' + p.salt }, 'latest']]), { workers: 2, tries: 2 }).catch(e => { if (e.soft) throw e; return []; });
    holds = big.reduce((a, p, i) => a + (own[i] && own[i].length >= 66 && group.has(L.unpad(own[i].slice(0, 66))) ? Number(p.liq * 10000n / total) / 10000 : 0), 0);
  }
  return { usd, out, holds };
}

// Liquidity taken out by a wallet linked to the dev (via 'lp'), or another pool one of them opened and emptied (via 'rug').
async function linked(token, pool, members, mintBlock, head, deadline, keep) {
  const st = await removalsOf(pool, mintBlock - BEFORE, head, deadline, keep);
  const out = await removed(token, st.list, st.pools, new Set(Object.keys(members)));
  if (out.length) return out.map(x => ({ wallet: x.wallet, via: 'lp', tx: x.tx, block: x.block }));
  const order = Object.keys(members).sort((a, b) => (VIA[members[a].via] ?? 9) - (VIA[members[b].via] ?? 9)).slice(0, MAX_WALLETS), found = new Map();
  for (const w of order) {
    for (const lg of await logs(mintBlock - LOOKBACK, head, [L.T.TRANSFER, L.pad(L.A.NATIVE), L.pad(w)], POSM, deadline)) if (!found.has(lg.transactionHash)) found.set(lg.transactionHash, w);
  }
  const hs = [...found.keys()].slice(0, 80), rc = await many(hs.map(h => ['eth_getTransactionReceipt', [h]]), 'position receipt'), pools = new Map();
  hs.forEach((h, i) => {
    const opened = new Set(rc[i].logs.filter(l => l.topics[0] === L.T.INIT_V4).map(l => lc(l.topics[1])));
    for (const l of rc[i].logs) {
      if (l.topics[0] !== MODIFY) continue;
      const e = modify(l);
      if (opened.has(e.pool) && e.pool !== pool && e.delta > 0n && !pools.has(e.pool)) pools.set(e.pool, [found.get(h), e.block]);
    }
  });
  const bad = [];
  for (const [pid, [w, block]] of [...pools].slice(0, MAX_POOLS)) {
    const ev = (await logs(block, head, [MODIFY, pid], L.A.POOL_MANAGER, deadline)).map(modify), who = await signers(ev.map(e => e.tx));
    const mine = ev.filter(e => who[e.tx] === w), put = mine.reduce((a, e) => a + (e.delta > 0n ? e.delta : 0n), 0n), took = mine.filter(e => e.delta < 0n);
    if (put > 0n && took.reduce((a, e) => a - e.delta, 0n) * 2n >= put) bad.push({ wallet: w, via: 'rug', tx: took[took.length - 1].tx, block: took[took.length - 1].block, pool: pid });
  }
  return bad;
}

// The other side of a DEX Screener pair in US$ (it can be old: check() has the last word).
function quoteUsd(p) {
  const q = L.num((p.liquidity || {}).quote), u = L.num(p.priceUsd), n = L.num(p.priceNative);
  return q != null && u != null && n > 0 ? Math.round(q * u / n * 100) / 100 : null;
}

module.exports = { check, linked, quoteUsd, keccak, positions, amounts, modify, movedPool, Unread, MIN_SHARE, MODIFY };
