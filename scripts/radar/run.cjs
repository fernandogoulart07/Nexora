#!/usr/bin/env node
'use strict';
// Backend scheduler entry point (GitHub Actions). Writes only data files under
// STATE_DIR/radar/ of the state branch checkout; never app code.
//   node scripts/radar/run.cjs collect STATE_DIR [--trigger schedule|push|manual]
//   node scripts/radar/run.cjs review  STATE_DIR [--collect] [--trigger ...] [--policy FILE]
// Lot: data/nexora_radar_lote.json (100 wallets / 31 tokens). Policy: risk-intelligence/policy.json.
const fs = require('fs');
const path = require('path');
const E = require('./engine.cjs');

const ROOT = path.resolve(__dirname, '../..');
const [cmd, stateDir, ...rest] = process.argv.slice(2);
const opt = k => { const i = rest.indexOf('--' + k); return i >= 0 ? rest[i + 1] : null; };
if (!['collect', 'review'].includes(cmd) || !stateDir) { console.error('usage: run.cjs collect|review STATE_DIR'); process.exit(2); }

const dir = path.join(stateDir, 'radar');
fs.mkdirSync(path.join(dir, 'history'), {recursive: true});
const readJson = (f, dflt = null) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return dflt; } };
const writeJson = (f, v) => { const tmp = f + '.tmp'; fs.writeFileSync(tmp, JSON.stringify(v, null, 1) + '\n'); fs.renameSync(tmp, f); };

const lotFile = readJson(path.join(ROOT, 'data/nexora_radar_lote.json'));
const tokens = lotFile.tokens.map(t => ({chain: t.network, address: t.contract.toLowerCase(), pool: t.pool.toLowerCase(), symbol: t.symbol, status: t.status, reason: t.review_reason}));
const excluded = new Map((readJson(path.join(ROOT, 'data/nexora_radar_wallet_exclusions.json'), {wallets: []}).wallets)
  .map(x => [x.network + ':' + x.address.toLowerCase(), x.reason]));
const wallets = lotFile.wallets.map(w => ({chain: w.network, address: w.address.toLowerCase(), category: w.category,
  excludedReason: excluded.get(w.network + ':' + w.address.toLowerCase()) || null}));
const lot = Object.fromEntries(tokens.map(t => [E.obsKey(t), {status: t.status, reason: t.reason}]));
// Only the active set is quoted; discarded tokens stay in history and are not collected.
const active = tokens.filter(t => t.status !== 'DESCARTADO');
const trigger = opt('trigger') || 'schedule';

(async () => {
  if (cmd === 'collect') {
    const quotesFile = path.join(dir, 'quotes.json');
    const col = await E.collectQuotes(active);
    const doc = E.applyCollection(readJson(quotesFile), active, col, {trigger});
    writeJson(quotesFile, doc);
    const last = doc.runs[doc.runs.length - 1];
    console.log(`[radar] collect ${last.at}: ${last.available} with quote, ${last.unavailable} without, ${last.errors} provider errors`);
    return;
  }
  const stateFile = path.join(dir, 'state.json');
  const prevState = readJson(stateFile);
  const now = Date.now();
  try {
    const policy = readJson(opt('policy') || path.join(ROOT, 'risk-intelligence/policy.json'));
    const security = readJson(path.join(dir, 'security.json'), {});
    // --collect: a fresh in-memory collection right before the review (the policy's data-age
    // limit is 120 s). It is not written to quotes.json, which only the quotes job writes,
    // so the two jobs never touch the same file.
    let quotes = readJson(path.join(dir, 'quotes.json'));
    if (rest.includes('--collect')) quotes = E.applyCollection(quotes, active, await E.collectQuotes(active), {trigger: 'review-' + trigger});
    const histFile = path.join(dir, 'history', E.dayOf(now) + '.json');
    const collectedAt = quotes && Date.parse(quotes.collectedAt);
    const collectionOk = Number.isFinite(collectedAt) && now - collectedAt <= 15 * 60e3;
    const {state, history} = E.review({tokens, wallets, lot, prevState, prevHistory: readJson(histFile), quotes, policy, security, now,
      policyVersion: policy.version, trigger, collectionOk});
    state.engine.lastCollectionAt = quotes ? quotes.collectedAt : null;
    writeJson(histFile, history);
    writeJson(stateFile, state);
    console.log(`[radar] review ${state.reviewedAt} hour ${state.engine.hour}: ` + JSON.stringify(state.decisions) + ' ' + JSON.stringify(state.coverage));
  } catch (e) {
    // Never erase history on failure: keep the previous state and flag the failed job.
    if (prevState) { prevState.engine = {...(prevState.engine || {}), status: 'failed', failedAt: new Date(now).toISOString(), error: String(e.message).slice(0, 200)}; writeJson(stateFile, prevState); }
    console.error('[radar] review failed', e);
    process.exitCode = 1;
  }
})().catch(e => { console.error(e); process.exitCode = 1; });
