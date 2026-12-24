const {test}=require('node:test');
const assert=require('node:assert/strict');
const {selectQuote,createMarketFeed,RULE,marketRule,volumeLevel,noVolume6h}=require('../api/_market_data.cjs');
const a='0x'+'a'.repeat(40), b='0x'+'b'.repeat(40);
const pool=(address,liquidity,price,chain='base')=>({chainId:chain,baseToken:{address},liquidity:{usd:liquidity},priceUsd:price,txns:{m5:{buys:7,sells:0}},marketCap:null,fdv:4500});
test('selects exact base token and deepest nonempty pool without mixing chains or FDV',()=>{
 const q=selectQuote([pool(a,100,'0.1'),pool(a,500,'0.2'),pool(b,1000,'8'),pool(a,10000,'9','robinhood'),pool(a,9999,'0')],'base',a,42);
 assert.equal(q.priceUsd,.2); assert.equal(q.liquidityUsd,500); assert.equal(q.marketCap,null);
 assert.equal(q.fdv,4500); assert.equal(q.sells5m,0); assert.equal(q.queriedAt,42);
});
test('missing pool or zero liquidity is unavailable',()=>{
 assert.equal(selectQuote([pool(b,100,'1'),pool(a,0,'1')],'base',a,1),null);
});
test('same network batch, concurrent cache, separate chain, unavailable quote',async()=>{
 let time=1000, count=0;
 const feed=createMarketFeed([{chain:'base',address:a},{chain:'base',address:b},{chain:'robinhood',address:a},{chain:'bnb',address:a}],async url=>{
  count++; const chain=url.includes('/base/')?'base':'robinhood'; return {ok:true,json:async()=>[pool(a,100,'2',chain)]};
 },()=>time);
 const [first,second]=await Promise.all([feed(),feed()]);
 assert.equal(count,2); assert.deepEqual(first,second); assert.equal(first.quotes['base:'+a].priceUsd,2);
 assert.equal(first.status['base:'+b],'unavailable'); assert.equal(first.status['robinhood:'+a],'available');
 time+=10001; await feed(); assert.equal(count,4);
});
test('batches max 30, rejects invalid and unsupported contracts',async()=>{
 const tokens=Array.from({length:31},(_,i)=>({chain:'base',address:'0x'+i.toString(16).padStart(40,'0')}));
 tokens.push({chain:'base',address:'../../'},{chain:'bsc',address:a});
 let calls=[];
 const feed=createMarketFeed(tokens,async url=>{calls.push(url);return {ok:true,json:async()=>[]};});
 const data=await feed();assert.equal(calls.length,2);assert.deepEqual(calls.map(u=>u.split('/').at(-1).split(',').length),[30,1]);assert.equal(Object.keys(data.status).length,31);
});
test('provider error is not a zero price; backs off before retry',async()=>{
 let count=0, time=1000;
 const feed=createMarketFeed([{chain:'base',address:a}],async()=>{count++;return {ok:false,status:429};},()=>time);
 const data=await feed();assert.equal(data.status['base:'+a],'provider_error');assert.deepEqual(data.quotes,{});
 time+=15000;await feed();assert.equal(count,1);time+=16000;await feed();assert.equal(count,2);
});
test('empty manifest is valid',async()=>{const r=await createMarketFeed([],async()=>{throw Error('called')})();assert.deepEqual(r.quotes,{});});
test('volume level by the standard of the market today; the numbers stay on the server',async()=>{
 const G=require('../api/_scan_data.json').gate;      // the same numbers as token_gate.py
 for(const [k,v] of Object.entries(RULE)) assert.equal(v,G[k],k);
 const none={low:1000,high:20000},std={low:2500,high:28600};
 assert.deepEqual(marketRule(null),none);assert.deepEqual(marketRule({std}),std);assert.deepEqual(marketRule({std:'x'}),none);
 assert.deepEqual(marketRule({std:{low:1,high:1}}),{low:1000,high:5000});
 assert.deepEqual(marketRule({std:{low:9e9,high:9e9}}),{low:5000,high:9e9});       // the volume never above the old fixed rule
 assert.deepEqual([0,2499,2500,28599,28600,null].map(v=>volumeLevel(v,std)),[0,0,1,1,2,null]);
 assert.deepEqual([499,500,null].map(v=>noVolume6h(v,std)),[true,false,false]);
 const real=global.fetch, pools=new Map(require('../api/_market_tokens.json').map(t=>[t.address.toLowerCase(),t.pool]));
 global.fetch=async u=>({ok:true,status:200,json:async()=>String(u).includes('raw.github')?{version:1,std:String(u).includes('base.json')?{low:2500,high:28600}:{low:1100,high:11500},list:[]}:
  /tokens\/v1\/([a-z]+)\/(.*)$/.exec(u)[2].split(',').map(x=>({...pool(x,100,'2',/v1\/([a-z]+)/.exec(u)[1]),pairAddress:pools.get(x)||undefined,volume:{h24:12000,h6:300}}))});
 try{
  const res={h:{},setHeader(k,v){this.h[k]=v},status(c){this.c=c;return this},json(b){this.b=b;return this}};
  await require('../api/market.js')({method:'GET',query:{}},res);
  assert.equal(res.c,200);const q=Object.values(res.b.quotes);
  assert.ok(q.some(x=>x.chain==='base')&&q.some(x=>x.chain==='robinhood'));
  assert.ok(q.every(x=>x.volumeLevel===(x.chain==='base'?1:2)&&x.noVolume6h===(x.chain==='base')));
  assert.ok(!JSON.stringify(res.b).includes('"std"')&&!JSON.stringify(res.b).includes('28600'));
 }finally{global.fetch=real}
});
