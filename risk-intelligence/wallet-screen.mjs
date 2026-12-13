import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
export const policy=JSON.parse(readFileSync(new URL('./wallet-policy.json',import.meta.url),'utf8'));
// Snapshot screening only. realized_usd is gross recorded proceeds, not realized PnL.
// holding_usd=0 is not proof of a complete exit; multiple must corroborate proceeds.
export function screenSnapshot(w,cabal=false,p=policy){
 const valid=(w.positions||[]).filter(x=>Number.isFinite(x.bought_usd)&&x.bought_usd>=p.min_paid_entry_usd&&Number.isFinite(x.realized_usd)&&x.realized_usd>=0&&Number.isFinite(x.holding_usd)&&x.holding_usd>=0&&typeof x.token_address==='string');
 const distinct=new Set(valid.map(x=>x.token_address.toLowerCase())).size;
 const counts=new Map(); for(const x of valid){const k=x.token_address.toLowerCase(); counts.set(k,(counts.get(k)||0)+1);}
 const closed=valid.filter(x=>x.holding_usd===0&&counts.get(x.token_address.toLowerCase())===1);
 const winners=closed.filter(x=>x.realized_usd>x.bought_usd&&x.multiple>1);
 const doubles=closed.filter(x=>x.realized_usd>=2*x.bought_usd&&x.multiple>=2);
 const cashflow=closed.reduce((a,x)=>a+x.realized_usd-x.bought_usd,0);
 const reasons=[];
 if(cabal) reasons.push('KNOWN_CABAL');
 if(distinct<p.min_distinct_tokens) reasons.push('INSUFFICIENT_DISTINCT_TOKENS');
 if(closed.length<p.min_verified_closed_positions) reasons.push('INSUFFICIENT_APPARENT_EXITS');
 if(doubles.length<p.min_realized_2x_tokens) reasons.push('INSUFFICIENT_CORROBORATED_2X');
 if(!closed.length||winners.length/closed.length<p.min_closed_win_rate) reasons.push('INSUFFICIENT_CORROBORATED_WIN_RATE');
 if(cashflow<=0) reasons.push('NONPOSITIVE_CASHFLOW_PROXY');
 return {address:w.address,chain:w.chain,rank:w.rank,distinct_tokens:distinct,apparent_exits:closed.length,corroborated_wins:winners.length,corroborated_2x:doubles.length,cashflow_proxy_usd:Math.round(cashflow*100)/100,screen_pass:reasons.length===0,eligible:false,status:cabal?'REJECTED':'QUARANTINE',reasons:[...reasons,'FULL_LEDGER_AND_INDEPENDENCE_UNVERIFIED']};
}
export function auditSnapshot(main,reserve,cabals){
 const seen=new Map();for(const w of [...main.wallets,...reserve.wallets])seen.set(w.chain+':'+w.address.toLowerCase(),w);
 const cab=new Set(cabals.groups.flatMap(g=>g.members.map(m=>m.address.toLowerCase())));
 const decisions=[...seen.values()].map(w=>screenSnapshot(w,cab.has(w.address.toLowerCase())));
 return {source_snapshot:main.generated_at,mode:'historical_screen_only',policy_version:policy.version,counts:{total:decisions.length,distinct_5:decisions.filter(x=>x.distinct_tokens>=5).length,apparent_exits_5:decisions.filter(x=>x.distinct_tokens>=5&&x.apparent_exits>=5).length,screen_pass:decisions.filter(x=>x.screen_pass).length,approved:0},decisions};
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const read=name=>JSON.parse(readFileSync(new URL('../data/'+name,import.meta.url),'utf8'));
 console.log(JSON.stringify(auditSnapshot(read('nexora_wallets.json'),read('nexora_reserve.json'),read('nexora_cabals.json')),null,2));
}
