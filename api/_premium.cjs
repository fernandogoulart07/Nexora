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

module.exports = { CFG, check };
