// Preview only: bounded public DEX trade discovery; NEVER creates approval or signals.
const API = 'https://api.geckoterminal.com/api/v2/networks';
const QUOTES = new Set(['ETH','WETH','USDC','USDT','USDT0','USDG','DAI','WBTC','CBBTC','BTC','USDE','USDC.E','WUSD','USD₮0','RHUSD','USDC.E']);
const ADDR = /^0x[0-9a-f]{40}$/i;
function num(x){return x===null||x===undefined||x===''?null:Number.isFinite(Number(x))?Number(x):null}
async function req(path){const r=await fetch(API+path,{headers:{accept:'application/json'},signal:AbortSignal.timeout(12000)});if(!r.ok)throw new Error('upstream_'+r.status);return r.json()}
function poolList(v,network){const inc=new Map((v.included||[]).map(d=>[d.id,d.attributes]));return (v.data||[]).flatMap(p=>{
 const a=p.attributes||{},base=p.relationships?.base_token?.data?.id,quote=p.relationships?.quote_token?.data?.id;
 const b=inc.get(base),q=inc.get(quote),sym=b?.symbol||a.name?.split(' / ')[0],qs=q?.symbol||a.name?.split(' / ')[1];
 const token=base?.split('_').pop(),pool=a.address;
 if(!ADDR.test(token||'')||!ADDR.test(pool||'')||!sym||QUOTES.has(sym.toUpperCase())||!QUOTES.has((qs||'').toUpperCase()))return [];
 return [{chain:network,token,pool,symbol:sym,quote:qs,created:a.pool_created_at,liquidity:num(a.reserve_in_usd),fdv:num(a.fdv_usd),market_cap:num(a.market_cap_usd),price:num(a.base_token_price_usd),volume24h:num(a.volume_usd?.h24),change15m:num(a.price_change_percentage?.m15),change24h:num(a.price_change_percentage?.h24),transactions:a.transactions?.h24||null}];
})}
async function scan(network,batch){
 const errors=[],pools=new Map();
 for(const [kind,path] of [['new','new_pools?page=1&include=base_token,quote_token'],['trending','trending_pools?duration=24h&page=1&include=base_token,quote_token']]){
  try{for(const p of poolList(await req('/'+network+'/'+path),network)){const old=pools.get(p.token);if(!old||(p.volume24h||0)>(old.volume24h||0))pools.set(p.token,{...p,source:kind});}}catch(e){errors.push({kind,error:e.message});if(e.message==='upstream_429')break;}
 }
 const all=[...pools.values()];const trending=all.filter(p=>p.source==='trending'&&p.liquidity>=500).sort((a,b)=>(b.volume24h||0)-(a.volume24h||0));const fresh=all.filter(p=>p.source==='new'&&p.liquidity>=500).sort((a,b)=>(b.volume24h||0)-(a.volume24h||0));
 const early=all.filter(p=>p.liquidity>=2000&&(p.market_cap>0?p.market_cap:p.fdv)>0&&(p.market_cap>0?p.market_cap:p.fdv)<=150000&&(p.volume24h||0)>=100).sort((a,b)=>(b.volume24h||0)-(a.volume24h||0));const prioritized=batch==='busy'?[...trending,...all.sort((a,b)=>(b.volume24h||0)-(a.volume24h||0))]:[...early.slice(0,3),...trending.slice(0,4),...fresh.slice(0,2),...trending,...fresh];const selected=[...new Set(prioritized)].slice(0,4);
 const wallets=new Map(),sync=new Map(),now=Date.now();
 for(const p of all){p.trade_sample='not_sampled';p.disposition='QUARANTINE';p.reasons=['INDEPENDENT_APPROVED_BUYERS_UNVERIFIED','SECURITY_CHECKS_INCOMPLETE'];if(p.liquidity!==null&&p.liquidity<2000)p.reasons.push('LOW_LIQUIDITY');if(p.change24h!==null&&p.change24h<=-90)p.reasons.push('SEVERE_24H_DROP');}
 for(const p of selected){
 try{
  const d=await req('/'+network+'/pools/'+p.pool+'/trades?trade_volume_in_usd_greater_than=20');
  const sample=(d.data||[]).map(x=>x.attributes).filter(t=>t&&!t.is_anomalous&&ADDR.test(t.tx_from_address||'')&&['buy','sell'].includes(t.kind)&&num(t.volume_in_usd)>=20&&Number.isFinite(Date.parse(t.block_timestamp))&&typeof t.tx_hash==='string');
  p.trade_sample='observed';p.trade_count=sample.length;p.latest_trade=sample.map(t=>t.block_timestamp).sort().at(-1)||null;p.recent_buys=0;p.recent_sells=0;
  const first=new Map();
  for(const t of sample){const address=t.tx_from_address.toLowerCase(),ts=Date.parse(t.block_timestamp),buy=t.kind==='buy',usd=num(t.volume_in_usd);
    if(ts>now+60000)continue;
    if(now-ts<=3600000)buy?p.recent_buys++:p.recent_sells++;
    if(!wallets.has(address))wallets.set(address,{address,chain:network,buys:0,sells:0,buy_usd:0,sell_usd:0,tokens:new Set(),recent_buy_count:0,last_trade:0,examples:{},first_buys:new Map()});
    const w=wallets.get(address);w.tokens.add(p.token);w.last_trade=Math.max(w.last_trade,ts);
    if(buy){w.buys++;w.buy_usd+=usd;if(now-ts<=3600000)w.recent_buy_count++;if(!w.examples.buy||w.examples.buy[2]<ts)w.examples.buy=[p.token,t.tx_hash,ts];const x=first.get(address);if(!x||x.ts>ts)first.set(address,{address,ts,hash:t.tx_hash,block:t.block_number});}
    else {w.sells++;w.sell_usd+=usd;if(!w.examples.sell||w.examples.sell[2]<ts)w.examples.sell=[p.token,t.tx_hash,ts];}
  }
  const buyers=[...first.values()].sort((a,b)=>a.ts-b.ts);
  for(let i=0;i<buyers.length;i++){for(let j=i+1;j<buyers.length&&buyers[j].ts-buyers[i].ts<=2000;j++){
     const a=buyers[i],b=buyers[j],k=[a.address,b.address].sort().join(':');if(!sync.has(k))sync.set(k,[]);
     sync.get(k).push({token:p.token,hashes:[a.hash,b.hash],timestamps:[a.ts,b.ts]});
  }}
  if(!p.recent_buys)p.reasons.push('NO_RECENT_PAID_BUY_IN_SAMPLE');
 }catch(e){p.trade_sample='provider_error';errors.push({pool:p.pool,error:e.message});if(e.message==='upstream_429')break;}
 }
 const links=[...sync].filter(([k,v])=>new Set(v.map(x=>x.token)).size>=2).map(([k,v])=>({addresses:k.split(':'),evidence:v.slice(0,4),status:'REVIEW_ONLY_NOT_PROVEN'})).slice(0,40);
 const suspects=new Set(links.flatMap(x=>x.addresses));
 const total=wallets.size, eligible=[...wallets.values()].filter(w=>w.buys>0&&w.sells>0&&!suspects.has(w.address)).sort((a,b)=>b.tokens.size-a.tokens.size||Number(b.recent_buy_count>0)-Number(a.recent_buy_count>0)||b.buys+b.sells-a.buys-a.sells||b.last_trade-a.last_trade);
 const compact=eligible.slice(0,120).map(w=>[w.address,w.tokens.size,w.buys,w.sells,w.recent_buy_count,Math.round(w.buy_usd),Math.round(w.sell_usd),w.last_trade,w.examples.buy,w.examples.sell]);
 return {network,observed_at:new Date().toISOString(),source:'GeckoTerminal public pool trades; sample not full history',wallet_fields:['address','sample_distinct_tokens','sample_buys','sample_sells','recent_buys','sample_buy_usd','sample_sell_usd','last_trade_ms','buy_example_token_tx_ms','sell_example_token_tx_ms'],counts:{pools_discovered:all.length,pools_sampled:all.filter(p=>p.trade_sample==='observed').length,trades:all.reduce((s,p)=>s+(p.trade_count||0),0),unique_trade_senders:total,two_sided_candidates:eligible.length,suspects:suspects.size},tokens:all,coordination_review:links,wallets:compact,errors};
}
module.exports=async function(req,res){
 if(process.env.VERCEL_ENV!=='preview')return res.status(404).end();
 if(req.method!=='GET')return res.status(405).end();
 const network=req.query?.network,batch=req.query?.batch||'early';if(!['base','robinhood'].includes(network)||!['early','busy'].includes(batch)||Object.keys(req.query||{}).some(k=>!['network','batch','_vercel_share'].includes(k)))return res.status(400).json({error:'invalid_network'});
 try{const data=await scan(network,batch);res.setHeader('Cache-Control','no-store');return res.status(200).json(data)}catch(e){console.error('research scan',e.message);return res.status(503).json({error:'scan_failed'})}
};