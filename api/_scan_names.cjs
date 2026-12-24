'use strict';
// The address of a scanned token, nexorapons.app/$name (24/12/2026, the owner: "escaneei um token, o ideal seria mostrar
// nexorapons.app/$name, nome do token"). The page side is scripts/addresses.js; the rule of the names is the same there and in
// scripts/addresses.py.
//  - A name belongs to one contract. The tokens of the site come first (`names` in _scan_data.json, a copy of
//    data/nexora_names.json); then the first contract that was scanned with it. Another one gets the end of its contract,
//    /$nodal-3f9a: a clone never takes the address of the real one.
//  - One Redis hash, no expiry: name -> contract | symbol | when it was analysed | how it ended. The analysis itself is kept for
//    3 days; after that the address still knows which contract it is, and the page offers to scan it again.
const DATA = require('./_scan_data.json');

const SITE = DATA.names || {};                                    // name -> contract
const OWN = Object.fromEntries(Object.entries(SITE).map(([s, a]) => [a, s]));
const ADDRESS = /^0x[0-9a-f]{40}$/;
const clean = v => String(v || '').split('·')[0].toLowerCase().replace(/[^\p{L}\p{N}_]+/gu, '-').replace(/^[-_]+|[-_]+$/g, '');
const base = sym => clean(sym).slice(0, 24) || 'token';
const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
// /$ovrd-86c4: the name and the end (or the start) of the contract
const split = s => { const k = s.lastIndexOf('-'); return k > 0 && s.length - k > 4 ? [s.slice(0, k), s.slice(k + 1)] : null; };
const fits = (a, end) => a.endsWith(end) || a.startsWith('0x' + end);

// The name of a contract: its own when it already has one, else the first free one.
async function claim(store, key, address, symbol) {
  const a = String(address).toLowerCase(), b = base(symbol);
  if (has(OWN, a)) return OWN[a];
  for (const s of [b, `${b}-${a.slice(-4)}`, `${b}-${a.slice(2, 6)}`, `${b}-${a.slice(2)}`]) {
    if (has(SITE, s)) continue;
    if (Number(await store.cmd('HSETNX', key, s, a)) === 1) return s;
    if (String(await store.cmd('HGET', key, s)).startsWith(a)) return s;
  }
  return null;
}

// What stays after the analysis is gone: the contract, the symbol, when and how it ended.
const row = (job, v) => [job.address, job.symbol || '', Math.round(job.doneAt / 1000), v].join('|');
function read(raw) {
  const [address, symbol, at, v] = String(raw || '').split('|');
  return ADDRESS.test(address) ? { address, symbol: symbol || null, at: Number(at) || null, v: v || null } : null;
}

// A name of an address (or a contract) -> what is known about it, or null.
async function find(store, key, name) {
  const q = String(name || '').trim().toLowerCase();
  if (ADDRESS.test(q)) return { address: q, symbol: null, at: null, v: null };
  const s = clean(q);
  if (!s || s.length > 72) return null;
  if (has(SITE, s)) return { address: SITE[s], symbol: s.toUpperCase(), at: null, v: null };
  const own = read(await store.cmd('HGET', key, s));
  if (own) return own;
  const two = split(s);
  if (!two) return null;
  if (has(SITE, two[0]) && fits(SITE[two[0]], two[1])) return { address: SITE[two[0]], symbol: two[0].toUpperCase(), at: null, v: null };
  const other = read(await store.cmd('HGET', key, two[0]));
  return other && fits(other.address, two[1]) ? other : null;
}

// The same, in a list of jobs (the test site reads the queue of a site that may not know the names yet: api/scan.js).
function among(jobs, name) {
  const q = String(name || '').trim().toLowerCase(), s = clean(q), two = split(s);
  const same = j => ADDRESS.test(q) ? j.address === q : j.kind === 'token' && j.symbol && (j.sl === s || base(j.symbol) === s || two && base(j.symbol) === two[0] && fits(j.address, two[1]));
  return jobs.filter(j => j && same(j)).sort((a, b) => (b.createdAt || 0) - (a.createdAt || 0))[0] || null;
}

module.exports = { claim, row, find, among, base, clean };
