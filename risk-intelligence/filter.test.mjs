import test from 'node:test';
import assert from 'node:assert/strict';
import { evaluateToken,filterUniverse,highRiskScore } from './filter.mjs';
const nowMs=1796160659000;
const good={token_address:'0x'+'1'.repeat(40),pair_address:'0x'+'2'.repeat(64),chain_id:'elysium',identity_verified:true,observed_at_ms:nowMs,valuation_usd:10000,valuation_type:'fdv',liquidity_usd:5000,liquidity_loss_pct:0,drawdown_pct:10,drop_15m_pct:5,sell_impact_pct:2,quote_size_usd:100,buy_sell_verified:true,independent_recent_buyers:2,smart_money_net_buy_usd:200,actual_swaps_verified:true,cabal_volume_share:0.1,volume_24h_usd:5000,volume_integrity_verified:true,entry_multiple:1.2,rug_confirmed:false,honeypot_confirmed:false,abusive_mint_confirmed:false,abusive_tax_confirmed:false,wash_trading_confirmed:false,fraudulent_identity_confirmed:false,permanent_block:false,deployer_risk:false,dangerous_admin:false,insider_distribution:false,holder_concentration_risk:false,funding_cluster_risk:false,liquidity_custody_risk:false,market_activity_risk:false};
const check=(patch,status)=>assert.equal(evaluateToken({...good,...patch},{nowMs}).status,status);
test('new 10K token is eligible',()=>check({},'APPROVED'));
test('100K alpha eligible',()=>check({valuation_usd:100000,liquidity_usd:20000},'APPROVED'));
test('same 10K after 90% crash rejected',()=>check({drawdown_pct:90},'REJECTED'));
test('zero liquidity rejected',()=>check({liquidity_usd:0},'REJECTED'));
test('liquidity drain rejected',()=>check({liquidity_loss_pct:71},'REJECTED'));
test('rug veto overrides perfect signal',()=>check({rug_confirmed:true,independent_recent_buyers:100},'REJECTED'));
test('pool used as token rejected',()=>check({token_address:good.pair_address},'REJECTED'));
test('unknown evidence quarantined',()=>check({honeypot_confirmed:null},'QUARANTINE'));
test('stale data quarantined',()=>check({observed_at_ms:nowMs-121000},'QUARANTINE'));
test('cabal dominance quarantined',()=>check({cabal_volume_share:.8},'QUARANTINE'));
test('old buying signal quarantined',()=>check({entry_multiple:4},'QUARANTINE'));
test('no minimum token count',()=>assert.equal(filterUniverse([{...good,drawdown_pct:99}],{nowMs}).approved.length,0));
test('confirmed wash trading rejected',()=>check({wash_trading_confirmed:true},'REJECTED'));
test('no net buying quarantined',()=>check({smart_money_net_buy_usd:0},'QUARANTINE'));
test('missing identity quarantined',()=>check({identity_verified:null},'QUARANTINE'));
test('fake volume quarantined',()=>check({volume_24h_usd:200000,volume_integrity_verified:false},'QUARANTINE'));
test('actual swaps required',()=>check({actual_swaps_verified:false},'QUARANTINE'));

test('risk score rises as liquidity falls and drops when it recovers', () => {
  const updates = [9000, 2200, 1900, 9000].map(liquidity_usd =>
    evaluateToken({ ...good, liquidity_usd }, { nowMs }));
  assert.ok(updates[0].risk_score < updates[1].risk_score);
  assert.ok(updates[1].risk_score < highRiskScore);
  assert.ok(updates[2].risk_score >= highRiskScore);
  assert.equal(updates[2].status, 'QUARANTINE');
  assert.equal(updates[3].risk_score, updates[0].risk_score);
});

test('risk preserves unknown measurements and gives confirmed vetoes maximum severity', () => {
  const identity = { chain_id: good.chain_id, token_address: good.token_address, pair_address: good.pair_address };
  const unknown = evaluateToken(identity, { nowMs });
  assert.equal(unknown.risk_score, null);
  assert.equal(unknown.eligible, false);
  const blocked = evaluateToken({ ...identity, honeypot_confirmed: true }, { nowMs });
  assert.equal(blocked.risk_score, 100);
  assert.equal(blocked.eligible, false);
});

test('partial risk can be zero and stale or unverified observations cannot qualify', () => {
  const partial = evaluateToken({
    chain_id: good.chain_id, token_address: good.token_address, pair_address: good.pair_address,
    drawdown_pct: 0, sell_impact_pct: 99, buy_sell_verified: false,
  }, { nowMs });
  assert.equal(partial.risk_score, 0);
  assert.equal(partial.eligible, false);
  assert.equal(evaluateToken(good, { nowMs: nowMs + 121000 }).eligible, false);
});
