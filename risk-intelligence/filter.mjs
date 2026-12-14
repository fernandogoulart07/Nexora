import { readFileSync } from 'node:fs';
export const policy = JSON.parse(readFileSync(new URL('./policy.json', import.meta.url), 'utf8'));
const finite = v => typeof v === 'number' && Number.isFinite(v);
const address = v => typeof v === 'string' && /^0x[a-f0-9]{40}$/i.test(v) && !/^0x0{40}$/i.test(v);
const poolId = v => typeof v === 'string' && /^0x(?:[a-f0-9]{40}|[a-f0-9]{64})$/i.test(v) && !/^0x0+$/i.test(v);
export const highRiskScore = 50;

export function evaluateToken(t, { nowMs = Date.now(), config = policy } = {}) {
  const p = config.thresholds;
  const reject = [], review = [];
  const exposure = [];
  let highRisk = false;
  const veto = code => reject.push(code);
  const wait = code => review.push(code);
  const riskAlert = code => { highRisk = true; wait(code); };
  const required = (key, min=0, max=Infinity) => {
    if (!finite(t[key]) || t[key]<min || t[key]>max) {wait('MISSING_OR_INVALID_'+key.toUpperCase()); return false;}
    return true;
  };
  if (!address(t.token_address) || !poolId(t.pair_address) || typeof t.chain_id !== 'string' || !t.chain_id.trim() ||
      String(t.token_address).toLowerCase()===String(t.pair_address).toLowerCase() || t.identity_verified===false) veto('R19_R20_INVALID_IDENTITY');
  else if(t.identity_verified!==true) wait('IDENTITY_UNVERIFIED');
  for (const [key,code] of Object.entries({rug_confirmed:'R01_RUG',honeypot_confirmed:'R02_HONEYPOT',abusive_mint_confirmed:'R03_ABUSIVE_MINT',abusive_tax_confirmed:'R04_ABUSIVE_TAX',wash_trading_confirmed:'R12_WASH_TRADING',fraudulent_identity_confirmed:'R19_FRAUDULENT_IDENTITY',permanent_block:'PERMANENT_BLOCK'})) {
    if(t[key]===true) veto(code); else if(t[key]!==false) wait('UNVERIFIED_'+key.toUpperCase());
  }
  for(const [key,code] of Object.entries({deployer_risk:'R05_DEPLOYER',dangerous_admin:'R07_ADMIN',insider_distribution:'R08_DISTRIBUTION',holder_concentration_risk:'R09_CONCENTRATION',funding_cluster_risk:'R10_FUNDING',liquidity_custody_risk:'R06_CUSTODY',market_activity_risk:'R16_ACTIVITY'})) {
    if(t[key]===true) riskAlert(code); else if(t[key]!==false) wait('UNVERIFIED_'+key.toUpperCase());
  }
  if (!finite(t.observed_at_ms) || t.observed_at_ms>nowMs || nowMs-t.observed_at_ms>p.max_data_age_seconds*1000) wait('STALE_OR_MISSING_DATA');
  const val=required('valuation_usd',Number.MIN_VALUE);
  if(!['market_cap','fdv'].includes(t.valuation_type)) wait('VALUATION_TYPE_UNKNOWN');
  const liq=required('liquidity_usd');
  if(liq && t.liquidity_usd===0) veto('R01_ZERO_LIQUIDITY');
  else if(liq) {
    exposure.push(p.min_liquidity_usd / t.liquidity_usd);
    if(t.liquidity_usd<p.min_liquidity_usd) riskAlert('LOW_EXECUTABLE_LIQUIDITY');
  }
  if(val && liq) {
    const ratio = t.liquidity_usd / t.valuation_usd;
    if(ratio>0) exposure.push(p.min_liquidity_to_valuation_ratio / ratio);
    if(ratio<p.min_liquidity_to_valuation_ratio) riskAlert('LOW_RELATIVE_LIQUIDITY');
  }
  if(required('liquidity_loss_pct',0,100)) {
    exposure.push(t.liquidity_loss_pct / p.liquidity_loss_pct);
    if(t.liquidity_loss_pct>=p.liquidity_loss_pct) veto('R01_LIQUIDITY_DRAIN');
  }
  if(required('drawdown_pct',0,100)) {
    exposure.push(t.drawdown_pct / p.max_drawdown_pct);
    if(t.drawdown_pct>=p.max_drawdown_pct) veto(t.drawdown_pct>=p.critical_drawdown_pct?'R15_CRITICAL_DRAWDOWN':'R15_DRAWDOWN');
  }
  if(required('drop_15m_pct',0,100)) {
    exposure.push(t.drop_15m_pct / p.rapid_drop_15m_pct);
    if(t.drop_15m_pct>=p.rapid_drop_15m_pct) riskAlert('R14_RAPID_DROP');
  }
  const quoteVerified = t.quote_size_usd === p.quote_size_usd && t.buy_sell_verified === true;
  if(required('sell_impact_pct',0)) {
    if(quoteVerified) exposure.push(t.sell_impact_pct / p.max_sell_impact_pct);
    if(t.sell_impact_pct>p.max_sell_impact_pct) {
      if(quoteVerified) riskAlert('SELL_IMPACT'); else wait('SELL_IMPACT');
    }
  }
  if(!quoteVerified) wait('EXECUTION_QUOTE_UNVERIFIED');
  if(required('independent_recent_buyers',0) && (!Number.isInteger(t.independent_recent_buyers)||t.independent_recent_buyers<p.min_independent_buyers)) wait('R17_INSUFFICIENT_INDEPENDENT_BUYERS');
  if(!finite(t.smart_money_net_buy_usd)||t.smart_money_net_buy_usd<=0) wait('R17_NO_NET_BUYING');
  if(t.actual_swaps_verified!==true) wait('R18_REAL_SWAPS_UNVERIFIED');
  if(required('cabal_volume_share',0,1)) {
    exposure.push(t.cabal_volume_share / p.max_cabal_volume_share);
    if(t.cabal_volume_share>=p.max_cabal_volume_share) riskAlert('R11_CABAL_DOMINANCE');
  }
  const vol=required('volume_24h_usd');
  if(vol && liq && t.liquidity_usd>0 && t.volume_24h_usd/t.liquidity_usd>=p.turnover_review_ratio && t.volume_integrity_verified!==true) wait('R13_TURNOVER_REVIEW');
  if(t.volume_integrity_verified!==true) wait('VOLUME_INTEGRITY_UNVERIFIED');
  if(required('entry_multiple',Number.MIN_VALUE) && t.entry_multiple>=p.max_entry_multiple && t.fresh_reaccumulation_verified!==true) wait('LATE_ENTRY');
  const category=!val?'UNKNOWN':t.fresh_reaccumulation_verified===true?'REACCUMULATION':t.valuation_usd<=config.market_cap.early_upper_usd?'EARLY_GEM':t.valuation_usd<=config.market_cap.alpha_upper_usd?'ALPHA_DISCOVERY':'ESTABLISHED';
  const status=reject.length?'REJECTED':review.length?'QUARANTINE':'APPROVED';
  let riskScore = null;
  if (exposure.length || highRisk) {
    const points = Math.round(highRiskScore * Math.max(0, ...exposure));
    riskScore = highRisk ? Math.max(highRiskScore, Math.min(99, points)) : Math.min(highRiskScore - 1, points);
  }
  if (reject.length) riskScore = 100;
  return {status,category,eligible:status==='APPROVED',risk_score:riskScore,reasons:[...new Set([...reject,...review])],policy_version:config.version};
}
export function filterUniverse(tokens, opts) {
  const decisions=tokens.map(token=>({token,...evaluateToken(token,opts)}));
  return {approved:decisions.filter(d=>d.eligible),decisions};
}
