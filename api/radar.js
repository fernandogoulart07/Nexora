const manifest=require('./_radar_manifest.json');
const initial=require('./_radar_state_initial.json');
const review=require('./_radar_review_snapshot.json');
const {createMarketFeed}=require('./_market_data.cjs');
const {evaluate,validState,keyOf}=require('./_radar_core.cjs');
const getMarket=createMarketFeed(manifest.tokens);
// Preview deployments read the preview state branch, so a preview never writes or reads production data.
const STATE_BRANCH=process.env.VERCEL_ENV==='preview'?'nexora-radar-state-preview':'nexora-radar-state';
const STATE_URL='https://raw.githubusercontent.com/fernandogoulart07/Nexora/'+STATE_BRANCH+'/radar/state.json';
const API_URL='https://api.github.com/repos/fernandogoulart07/Nexora/contents/radar/state.json?ref='+STATE_BRANCH;
let cached=null, cachedAvailable=false, expires=0, pending, nextFallback=0;
const stamp=x=>x?.reviewedAt?Date.parse(x.reviewedAt):0;
const admissible=x=>validState(x)&&stamp(x)<=Date.now()+60000;
function newest(...states){return states.filter(admissible).sort((a,b)=>stamp(b)-stamp(a))[0]||initial;}
async function readState(){
 if(cached&&Date.now()<expires)return {data:cached,available:cachedAvailable};
 if(!pending)pending=(async()=>{
  try{
   const url=STATE_URL+'?minute='+Math.floor(Date.now()/60000);
   const r=await fetch(url,{headers:{Accept:'application/json'},cache:'no-store',redirect:'error',signal:AbortSignal.timeout(5000)});
   if(!r.ok)throw Error('HTTP '+r.status);
   let d=await r.json();if(!admissible(d))throw Error('invalid state');
   const previous=newest(cached,initial);
   // A stale raw-CDN response must not erase a previously observed checkpoint.
   // The public contents API is a bounded fallback, not a per-request dependency.
   if((stamp(d)<stamp(previous)||!stamp(d)||Date.now()-stamp(d)>5400000)&&Date.now()>=nextFallback){
    nextFallback=Date.now()+300000;
    try {
     const rr=await fetch(API_URL,{headers:{Accept:'application/vnd.github+json'},cache:'no-store',redirect:'error',signal:AbortSignal.timeout(3500)});
     if(rr.ok){const item=await rr.json();if(item.encoding==='base64'&&typeof item.content==='string'&&item.content.length<250000){const fallback=JSON.parse(Buffer.from(item.content,'base64').toString('utf8'));if(admissible(fallback))d=newest(d,fallback);}}
    }catch(e){console.warn('[radar] checkpoint fallback unavailable',e.message);}
   }
   cached=newest(d,previous);cachedAvailable=stamp(d)>=stamp(previous);expires=Date.now()+60000;
   return {data:cached,available:cachedAvailable};
  }catch(e){console.warn('[radar] state unavailable',e.message);return {data:cached||initial,available:false};}
 })().finally(()=>{pending=null});
 return pending;
}
// Engine decision for one token (hourly review on the state branch). Additive, data only.
const DECISIONS=new Set(['APROVADO','EM_OBSERVACAO','DESCARTADO']);
const num=v=>typeof v==='number'&&Number.isFinite(v)?v:null;
function engineView(cp,t){
 if(!cp||!DECISIONS.has(cp.decision)||typeof cp.pool!=='string'||cp.pool.toLowerCase()!==t.pool.toLowerCase())return null;
 const q=cp.quote||cp.lastValidQuote,quote=q&&typeof q.quotedAt==='string'&&typeof q.pool==='string'&&q.pool.toLowerCase()===t.pool.toLowerCase()&&num(q.priceUsd)>0?
  {quotedAt:q.quotedAt,source:'dexscreener',pool:q.pool,priceUsd:q.priceUsd,liquidityUsd:num(q.liquidityUsd),marketCap:num(q.marketCap),fdv:num(q.fdv),volume24h:num(q.volume24h),change24h:num(q.change24h),poolAgeDays:num(q.poolAgeDays)}:null;
 return {decision:cp.decision,decisionAt:typeof cp.lastReviewAt==='string'?cp.lastReviewAt:null,publicReason:typeof cp.reason==='string'?cp.reason.slice(0,80):null,
  marketScore:Number.isInteger(cp.marketScore)?cp.marketScore:null,scoreGap:typeof cp.scoreGap==='string'?cp.scoreGap.slice(0,80):null,lastValidQuote:quote};
}
function engineStatus(st,now){
 const e=st&&st.engine;if(!e||typeof e!=='object')return null;
 const at=Date.parse(st.reviewedAt);
 return {status:['ok','degraded','failed'].includes(e.status)?e.status:null,policyVersion:typeof e.policyVersion==='string'?e.policyVersion:null,
  lastReviewAt:Number.isFinite(at)?st.reviewedAt:null,lastCollectionAt:typeof e.lastCollectionAt==='string'?e.lastCollectionAt:null,
  stale:!Number.isFinite(at)||now-at>2*3600e3||e.status==='failed',decisions:st.decisions&&typeof st.decisions==='object'?st.decisions:null};
}
const addr=/^0x[0-9a-f]{40}$/i,tx=/^0x[0-9a-f]{64}$/i,raw=/^[0-9]{1,78}$/;
function verifiedPairedSample(r,w,now){
 if(!r||r.verifiedReceiptPair!==true||r.chain!==w.chain||typeof r.address!=='string'||r.address.toLowerCase()!==w.address.toLowerCase()||!addr.test(r.token||'')||!addr.test(r.quoteAsset||'')||r.token.toLowerCase()===r.quoteAsset.toLowerCase()||!tx.test(r.buyTx||'')||!tx.test(r.sellTx||'')||r.buyTx===r.sellTx||![r.buyTokenRaw,r.sellTokenRaw,r.quotePaidRaw,r.quoteReceivedRaw].every(x=>typeof x==='string'&&raw.test(x))||!Number.isFinite(Date.parse(r.observedAt))||Date.parse(r.observedAt)>now+1000)return null;
 const amount=BigInt(r.buyTokenRaw),paid=BigInt(r.quotePaidRaw),received=BigInt(r.quoteReceivedRaw);
 if(amount<=0n||amount!==BigInt(r.sellTokenRaw)||paid<=0n||received<=0n)return null;
 const roiPct=Number(received-paid)/Number(paid)*100;if(!Number.isFinite(roiPct))return null;
 return {score:Math.max(0,Math.min(100,Math.round(50+roiPct/2))),roiPct,quoteAsset:r.quoteAsset,quotePaidRaw:r.quotePaidRaw,quoteReceivedRaw:r.quoteReceivedRaw,buyTx:r.buyTx,sellTx:r.sellTx,token:r.token,matchedTokenRaw:r.buyTokenRaw,closedSampleCount:1,observedAt:r.observedAt,netPnlVerified:false,approved:false};
}
module.exports=async(req,res)=>{
 if(req.method!=='GET'){res.setHeader('Allow','GET');return res.status(405).json({error:'method_not_allowed'});}
 if(Object.keys(req.query||{}).some(k=>k!=='_vercel_share'))return res.status(400).json({error:'unexpected_query'});
 try{
  const [market,state]=await Promise.all([getMarket(),readState()]);
  const now=Date.now();
  const tokens=manifest.tokens.map(t=>{
   const k=keyOf(t),r=review.tokens[k],info=r?.pool===t.pool?r:null;
   const historicalExclusion=info?.stage==='HISTORICAL_EXCLUSION';
   const cp=state.data.tokens[k];
   const evaluated=evaluate(t,market.quotes[k],historicalExclusion?{...cp,pool:t.pool,excluded:true,reason:'HISTORICAL_DAILY_CLOSE_DRAWDOWN_90_PERCENT'}:cp,state.available,now);
   const mature=info?.stage==='MATURE_MARKET_REVIEW'&&evaluated.status==='WATCHLIST';
   const hourlyAt=Date.parse(cp?.hourlyScoredAt);
   const hourly=mature&&cp?.pool===t.pool&&Number.isInteger(cp.hourlyMarketPoints)&&cp.hourlyMarketPoints>=0&&cp.hourlyMarketPoints<=100&&Number.isFinite(hourlyAt)&&hourlyAt<=now+1000&&now-hourlyAt<=7200000;
   return {...evaluated,engine:engineView(cp,t),performancePoints:mature?evaluated.performancePoints:null,hourlyMarketPoints:hourly?cp.hourlyMarketPoints:null,hourlyScoredAt:hourly?cp.hourlyScoredAt:null,marketReview:info?{...info,marketStabilityPoints:mature?info.marketStabilityPoints:null}:null};
  });
  const wallets=manifest.wallets.map(w=>{const k=w.chain+':'+w.address.toLowerCase(),historic=review.wallets[k]||null,newSample=verifiedPairedSample(state.data.walletReviews?.[k],w,now);const ew=state.data.wallets?.[k],engineWallet=ew&&DECISIONS.has(ew.status)?{status:ew.status,reason:typeof ew.reason==='string'?ew.reason.slice(0,80):null}:null;return {...w,engine:engineWallet,pnlReview:newSample&&Date.parse(newSample.observedAt)>Date.parse(historic?.observedAt||'1970-01-01T00:00:00Z')?newSample:historic};});
  res.setHeader('Cache-Control','public, max-age=0, must-revalidate');
  res.setHeader('Vercel-CDN-Cache-Control',Object.keys(req.query||{}).length?'no-store':'public, s-maxage=10');
  return res.status(200).json({version:1,source:'dexscreener',queriedAt:now,observedAt:manifest.observedAt,reviewedAt:state.data.reviewedAt,reviewCoverage:state.data.coverage||null,stateAvailable:state.available,marketStatus:market.status,counts:{...manifest.counts,available:tokens.filter(t=>t.status==='WATCHLIST').length,excluded:tokens.filter(t=>t.status==='EXCLUDED').length,approved:0},tokens,wallets,historicalWallets:review.historicalWallets,historyReviewedAt:review.reviewedAt,engine:engineStatus(state.data,now)});
 }catch(e){console.error('[radar] feed error',e.message);return res.status(503).json({error:'radar_unavailable'});}
};
