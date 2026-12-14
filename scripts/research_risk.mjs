import { readFileSync } from 'node:fs';
import { evaluateToken, highRiskScore } from '../risk-intelligence/filter.mjs';

const { observed_at, tokens } = JSON.parse(readFileSync(0, 'utf8'));
const nowMs = Date.parse(observed_at);
if (!Number.isFinite(nowMs)) throw new Error('Research snapshot needs an observation date');

const decisions = tokens.map(row => {
  const marketCapKnown = row.market_cap_usd > 0;
  const evidence = row.observation ?? {
    identity_verified: row.dexscreener_contract_confirmed === true && row.dexscreener_pool_confirmed === true
      ? true : null,
    valuation_usd: marketCapKnown ? row.market_cap_usd : row.fdv_usd,
    valuation_type: marketCapKnown ? 'market_cap' : row.fdv_usd > 0 ? 'fdv' : null,
    liquidity_usd: row.liquidity_usd,
    drawdown_pct: row.drawdown_from_studied_peak_pct,
  };
  const identity = { chain_id: row.chain, token_address: row.contract, pair_address: row.pool };
  for (const [key, value] of Object.entries(identity)) {
    if (evidence[key] !== undefined && String(evidence[key]).toLowerCase() !== value) {
      throw new Error(`Observation ${key} does not match ${row.chain}/${row.contract}`);
    }
  }
  const review = evaluateToken({
    ...evidence,
    ...identity,
    permanent_block: row.status === 'REJECTED' || evidence.permanent_block,
  }, { nowMs });
  return {
    ...review,
    show: review.risk_score === null || review.risk_score < highRiskScore,
    observed_at_ms: row.observation?.observed_at_ms ?? null,
  };
});

process.stdout.write(JSON.stringify(decisions));
