const manifest=require('./_radar_manifest.json');
const initial=require('./_radar_state_initial.json');
const review=require('./_radar_review_snapshot.json');
const {createMarketFeed}=require('./_market_data.cjs');
const {evaluate,validState,keyOf}=require('./_radar_core.cjs');
const getMarket=createMarketFeed(manifest.tokens);
const STATE_URL='https://raw.githubusercontent.com/fernandogoulart07/Nexora/nexora-radar-state/radar/state.json';
const API_URL='https://api.github.com/repos/fernandogoulart07/Nexora/contents/radar/state.json?ref=nexora-radar-state';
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
   return {...evaluated,performancePoints:mature?evaluated.performancePoints:null,marketReview:info?{...info,marketStabilityPoints:mature?info.marketStabilityPoints:null}:null};
  });
  const wallets=manifest.wallets.map(w=>({...w,pnlReview:review.wallets[w.chain+':'+w.address.toLowerCase()]||null}));
  res.setHeader('Cache-Control','public, max-age=0, must-revalidate');
  res.setHeader('Vercel-CDN-Cache-Control',Object.keys(req.query||{}).length?'no-store':'public, s-maxage=10');
  return res.status(200).json({version:1,source:'dexscreener',queriedAt:now,observedAt:manifest.observedAt,reviewedAt:state.data.reviewedAt,reviewCoverage:state.data.coverage||null,stateAvailable:state.available,marketStatus:market.status,counts:{...manifest.counts,available:tokens.filter(t=>t.status==='WATCHLIST').length,excluded:tokens.filter(t=>t.status==='EXCLUDED').length,approved:0},tokens,wallets,historicalWallets:review.historicalWallets,historyReviewedAt:review.reviewedAt});
 }catch(e){console.error('[radar] feed error',e.message);return res.status(503).json({error:'radar_unavailable'});}
};
