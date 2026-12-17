// Market performance is not NEXORA conviction, wallet PnL, or a security approval.
const finite = v => typeof v === 'number' && Number.isFinite(v);
const validPrice = v => finite(v) && v > 0;
const MAX_AGE = 30000;
const keyOf=t=>t.chain+':'+t.address.toLowerCase();
function evaluate(t, q, checkpoint, stateAvailable, now=Date.now()) {
 const key=keyOf(t), samePool=q?.pairAddress?.toLowerCase()===t.pool.toLowerCase();
 const live=!!(q && q.chain===t.chain && q.address?.toLowerCase()===t.address.toLowerCase() && samePool && validPrice(q.priceUsd) && finite(q.queriedAt) && q.queriedAt<=now+1000 && now-q.queriedAt<=MAX_AGE);
 const cp=checkpoint?.pool?.toLowerCase()===t.pool.toLowerCase()?checkpoint:null;
 const base=validPrice(t.baselinePrice)?t.baselinePrice:null;
 const peak=Math.max(base||0,validPrice(cp?.peakPrice)?cp.peakPrice:0,live?q.priceUsd:0);
 const ret=live&&base!==null?100*(q.priceUsd/base-1):null;
 const draw=live&&peak>0?Math.max(0,100*(1-q.priceUsd/peak)):null;
 const points=ret===null?null:Math.max(0,Math.min(100,Math.round(50+ret/2)));
 const crash=draw!==null&&draw>=90-1e-9||live&&finite(q.change24h)&&q.change24h<=-90;
 const persisted=cp?.excluded===true;
 const lowLiquidity=live&&(!finite(q.liquidityUsd)||q.liquidityUsd<2000);
 const status=persisted||crash?'EXCLUDED':!live?'UNAVAILABLE':!stateAvailable?'REVIEW_UNAVAILABLE':lowLiquidity?'LIQUIDITY_HOLD':'WATCHLIST';
 const reason=persisted?'EXCLUDED_AT_REVIEW':crash?'PRICE_DROP_90_PERCENT':!live?'NO_FRESH_EXACT_POOL_QUOTE':!stateAvailable?'REVIEW_STATE_UNAVAILABLE':lowLiquidity?'LOW_LIQUIDITY':'SECURITY_UNVERIFIED';
 return {chain:t.chain,address:t.address,pool:t.pool,symbol:t.symbol,observedAt:t.observedAt,baselinePrice:base,initialLiquidity:t.initialLiquidity,valuation:t.valuation,valuationType:t.valuationType,key,status,reason,security:'UNVERIFIED',approved:false,quote:live?q:null,performancePoints:status==='WATCHLIST'?points:null,returnPct:live?ret:null,drawdownPct:live?draw:null,observedPeakPrice:peak>0?peak:null,lastReviewAt:typeof cp?.lastReviewAt==='string'?cp.lastReviewAt:null,reviewReason:typeof cp?.reason==='string'?cp.reason.slice(0,180):null};
}
function validState(value) {
 return value && value.version===1 && value.tokens && typeof value.tokens==='object' && !Array.isArray(value.tokens) &&
   (value.reviewedAt===null || typeof value.reviewedAt==='string'&&Number.isFinite(Date.parse(value.reviewedAt)));
}
module.exports={evaluate,validState,keyOf};
