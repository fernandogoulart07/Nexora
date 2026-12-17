const manifest=require('./_radar_manifest.json');
const initial=require('./_radar_state_initial.json');
const {createMarketFeed}=require('./_market_data.cjs');
const {evaluate,validState,keyOf}=require('./_radar_core.cjs');
const getMarket=createMarketFeed(manifest.tokens);
const STATE_URL='https://raw.githubusercontent.com/fernandogoulart07/Nexora/nexora-radar-state/radar/state.json';
let cached=null, expires=0, pending;
async function readState(){
 if(cached&&Date.now()<expires)return {data:cached,available:true};
 if(!pending)pending=(async()=>{
  try{
   const r=await fetch(STATE_URL,{headers:{Accept:'application/json'},cache:'no-store',redirect:'error',signal:AbortSignal.timeout(5000)});
   if(!r.ok)throw Error('HTTP '+r.status);
   const d=await r.json();if(!validState(d))throw Error('invalid state');
   cached=d;expires=Date.now()+60000;return {data:d,available:true};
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
  const tokens=manifest.tokens.map(t=>evaluate(t,market.quotes[keyOf(t)],state.data.tokens[keyOf(t)],state.available,now));
  res.setHeader('Cache-Control','public, max-age=0, must-revalidate');
  res.setHeader('Vercel-CDN-Cache-Control',Object.keys(req.query||{}).length?'no-store':'public, s-maxage=10');
  return res.status(200).json({version:1,source:'dexscreener',queriedAt:now,observedAt:manifest.observedAt,reviewedAt:state.data.reviewedAt,stateAvailable:state.available,marketStatus:market.status,counts:{...manifest.counts,available:tokens.filter(t=>t.status==='WATCHLIST').length,excluded:tokens.filter(t=>t.status==='EXCLUDED').length,approved:0},tokens,wallets:manifest.wallets});
 }catch(e){console.error('[radar] feed error',e.message);return res.status(503).json({error:'radar_unavailable'});}
};
