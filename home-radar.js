(function(){
'use strict';
const addr=/^0x[0-9a-f]{40}$/i, pool=/^0x(?:[0-9a-f]{40}|[0-9a-f]{64})$/i, tx=/^0x[0-9a-f]{64}$/i;
const net=x=>x==='base'||x==='robinhood', num=x=>typeof x==='number'&&Number.isFinite(x), key=x=>x.chain+':'+x.address.toLowerCase();
const validWallet=w=>w&&net(w.chain)&&addr.test(w.address);
const validToken=t=>validWallet(t)&&pool.test(t.pool)&&typeof t.symbol==='string'&&t.status!=='EXCLUDED';
function cohort(payload){if(!payload||payload.version!==1||!Array.isArray(payload.wallets)||!Array.isArray(payload.tokens)||!payload.counts)throw Error('Invalid radar');const uniq=a=>[...new Map(a.map(w=>[key(w),w])).values()];return{wallets:uniq(payload.wallets.filter(validWallet)),tokens:uniq(payload.tokens.filter(validToken)),queriedAt:payload.queriedAt,reviewedAt:payload.reviewedAt,marketStatus:payload.marketStatus,excluded:payload.tokens.filter(t=>t?.status==='EXCLUDED').length,approved:payload.tokens.filter(t=>t?.approved===true&&t.status==='WATCHLIST').length};}
function points(item,kind,fresh){if(!fresh)return null;const n=kind==='wallets'?item.pnlReview?.score:item.marketReview?.marketStabilityPoints;if(kind==='tokens'&&item.status!=='WATCHLIST')return null;return num(n)&&n>=0&&n<=100?n:null;}
function filter(model,kind,network,search,fresh){const q=search.trim().toLowerCase();return (model?.[kind]||[]).filter(w=>(network==='all'||network===w.chain)&&(!q||w.address.toLowerCase().includes(q)||(kind==='tokens'&&w.symbol.toLowerCase().includes(q)))).sort((a,b)=>(points(b,kind,fresh)??-1)-(points(a,kind,fresh)??-1));}
if(typeof module!=='undefined'&&module.exports){module.exports={cohort,points,filter};return;}
const root=document.getElementById('nx-home-radar');if(!root)return;
const $=id=>document.getElementById(id), el=(tag,txt,cls)=>{const a=document.createElement(tag);if(txt!=null)a.textContent=txt;if(cls)a.className=cls;return a;}, tr=(en,pt)=>document.documentElement.lang.toLowerCase().startsWith('pt')?pt:en;
let data=null,kind='wallets',selected=null,fresh=false,inflight=false,timer=0,mapSig='',localeSig='';
const explorer=chain=>chain==='base'?'https://basescan.org':'https://robinhoodchain.blockscout.com';
const networkName=c=>c==='base'?'Base':'Robinhood';
const money=(v)=>num(v)?new Intl.NumberFormat(tr('en-US','pt-BR'),{style:'currency',currency:'USD',maximumSignificantDigits:6}).format(v):'—';
const pct=(v)=>num(v)?new Intl.NumberFormat(tr('en-US','pt-BR'),{maximumFractionDigits:2,signDisplay:'exceptZero'}).format(v)+'%':'—';
const stamp=v=>v&&Number.isFinite(new Date(v).getTime())?new Date(v).toLocaleString(tr('en-US','pt-BR'),{dateStyle:'short',timeStyle:'medium'}):'—';
const short=a=>a.slice(0,6)+'…'+a.slice(-4);
const status=t=>t.status==='WATCHLIST'?({MATURE_MARKET_REVIEW:tr('Mature · security pending','Maduro · segurança pendente'),HIGH_RISK_REVIEW:tr('High risk · under review','Alto risco · em análise'),RECENT_REVIEW:tr('Recent · under review','Recente · em análise')}[t.marketReview?.stage]||tr('History pending','Histórico pendente')):t.status==='LIQUIDITY_HOLD'?tr('Low liquidity','Baixa liquidez'):t.status==='REVIEW_UNAVAILABLE'?tr('Review unavailable','Revisão indisponível'):tr('Quote unavailable','Cotação indisponível');
function link(url,name){const a=el('a',name+' ↗');a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}
function updateLabels(){const now=document.documentElement.lang.toLowerCase().startsWith('pt')?'pt':'en';if(localeSig===now)return;localeSig=now;root.querySelectorAll('[data-nxhr-en][data-nxhr-pt]').forEach(x=>x.textContent=now==='pt'?x.dataset.nxhrPt:x.dataset.nxhrEn);$('nxhr-search').placeholder=tr('Search symbol or address','Buscar símbolo ou endereço');$('nxhr-chain').setAttribute('aria-label',tr('Network','Rede'));}
function details(item){
 const pane=$('nxhr-detail');pane.replaceChildren();
 if(!item){pane.append(el('p',tr('Select a bubble to inspect.','Selecione uma bolha para analisar.')));return;}
 const wallet=kind==='wallets', score=points(item,kind,fresh), d=el('dl'), row=(label,value)=>{const r=el('div');r.append(el('dt',label),el('dd',String(value??'—')));d.append(r);}, links=el('div',null,'nxhr-links');
 pane.append(el('h3',wallet?short(item.address):item.symbol),el('p',networkName(item.chain)),el('code',item.address));
 if(wallet){
  row(tr('Status','Status'),tr('Under review','Em análise'));
  row(tr('Paired-trade score','Nota de operação pareada'),score==null?'—':score+'/100');
  row(tr('Gross paired ROI','ROI bruto do par'),fresh?pct(item.pnlReview?.roiPct):'—');
  row(tr('Source','Origem'),item.kind==='historical_fomo_lead'?tr('Historical FOMO lead','Pista histórica FOMO'):tr('DEX trade sample','Amostra de trades DEX'));
  if(item.kind!=='historical_fomo_lead')row(tr('Sample buys / sells','Compras / vendas da amostra'),num(item.buys)&&num(item.sells)?item.buys+' / '+item.sells:'—');
  links.append(link(explorer(item.chain)+'/address/'+item.address,tr('Explorer','Explorador')));
  const buy=item.pnlReview?.buyTx||item.buyTx,sell=item.pnlReview?.sellTx||item.sellTx;
  if(tx.test(buy||''))links.append(link(explorer(item.chain)+'/tx/'+buy,tr('Buy evidence','Evidência compra')));
  if(tx.test(sell||''))links.append(link(explorer(item.chain)+'/tx/'+sell,tr('Sell evidence','Evidência venda')));
 }else{
  row(tr('Status','Status'),fresh?status(item):tr('Feed unavailable','Feed indisponível'));
  row(tr('Stability score','Nota de estabilidade'),score==null?'—':score+'/100');
  row(tr('Live market points','Pontos de mercado'),fresh&&num(item.performancePoints)?item.performancePoints+'/100':'—');
  row(tr('Price','Preço'),fresh?money(item.quote?.priceUsd):'—');
  row(tr('Liquidity','Liquidez'),fresh?money(item.quote?.liquidityUsd):'—');
  row(tr('Market cap / FDV','Market cap / FDV'),fresh?money(item.quote?.marketCap??item.quote?.fdv):'—');
  row(tr('Pool buys / sells 5m','Compras / vendas pool 5m'),fresh&&item.quote&&num(item.quote.buys5m)&&num(item.quote.sells5m)?item.quote.buys5m+' / '+item.quote.sells5m:'—');
  row(tr('Pool age','Idade do pool'),num(item.marketReview?.poolAgeDays)?item.marketReview.poolAgeDays+' '+tr('days','dias'):'—');
  row(tr('Security','Segurança'),tr('Not approved','Não aprovado'));
  links.append(link('https://dexscreener.com/'+item.chain+'/'+item.pool,'DEX Screener'),link(explorer(item.chain)+'/address/'+item.address,tr('Contract','Contrato')));
 }
 pane.append(d,links);
}
function render(){
 updateLabels();root.querySelectorAll('[data-nxhr-tab]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.nxhrTab===kind)));
 const list=filter(data,kind,$('nxhr-chain').value,$('nxhr-search').value,fresh);
 if(!list.some(x=>key(x)===selected))selected=list[0]?key(list[0]):null;
 $('nxhr-wallet-count').textContent=data?data.wallets.length:'—';
 $('nxhr-token-count').textContent=data?data.tokens.length:'—';
 $('nxhr-scored-count').textContent=fresh?data.tokens.filter(t=>points(t,'tokens',true)!==null).length:'—';
 $('nxhr-approved-count').textContent=fresh?data.approved:'—';
 $('nxhr-live').dataset.live=fresh?'1':'0';
 $('nxhr-live').textContent=fresh?tr('DEX feed · ','DEX · ')+stamp(data.queriedAt):data?tr('Feed unavailable','Feed indisponível'):tr('Waiting for feed…','Aguardando feed…');
 $('nxhr-caption').textContent=data?list.length+' '+tr('shown','exibidos')+' · '+data.excluded+' '+tr('discarded','descartados'):'';
 const map=$('nxhr-map');map.dataset.kind=kind;
 const sig=JSON.stringify([kind,localeSig,list.map(x=>[key(x),kind==='tokens'?x.symbol:'',points(x,kind,fresh)])]);
 if(sig!==mapSig){
  const frag=document.createDocumentFragment();for(const item of list){const b=el('button',null,'nxhr-bubble '+item.chain), sc=points(item,kind,fresh);b.type='button';b.dataset.candidate=key(item);b.dataset.scored=sc===null?'0':'1';const name=kind==='wallets'?item.address.slice(-4):item.symbol;b.title=(kind==='wallets'?item.address:item.symbol)+' · '+networkName(item.chain)+' · '+(sc==null?tr('Under review','Em análise'):sc+'/100');b.setAttribute('aria-label',b.title);b.append(el('span',name,'nxhr-name'),el('span',sc==null?'—':sc,'nxhr-score'));frag.append(b)}
  if(!list.length)frag.append(el('p',data?tr('No candidates in this filter.','Nenhum candidato neste filtro.'):tr('Waiting for feed…','Aguardando feed…'),'nxhr-empty'));
  map.replaceChildren(frag);mapSig=sig;
 }
 map.querySelectorAll('[data-candidate]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.candidate===selected)));
 details(list.find(x=>key(x)===selected));
}
root.querySelectorAll('[data-nxhr-tab]').forEach(b=>b.addEventListener('click',()=>{if(kind===b.dataset.nxhrTab)return;kind=b.dataset.nxhrTab;selected=null;$('nxhr-search').value='';$('nxhr-map').scrollTop=0;render();}));
$('nxhr-chain').addEventListener('change',()=>{selected=null;render()});$('nxhr-search').addEventListener('input',()=>{selected=null;render()});
$('nxhr-map').addEventListener('click',e=>{const b=e.target.closest('[data-candidate]');if(b){selected=b.dataset.candidate;render();}});
document.querySelectorAll('#menu [data-menu="wallets"],#menu [data-menu="tokens"]').forEach(b=>b.addEventListener('click',()=>{document.getElementById('console')?.scrollIntoView({block:'start',behavior:'smooth'});}));
async function poll(){clearTimeout(timer);if(document.hidden||inflight)return;inflight=true;let delay=10000;try{const res=await fetch('/api/radar',{headers:{Accept:'application/json'},signal:AbortSignal.timeout(12000)});if(!res.ok)throw Error('radar');data=cohort(await res.json());fresh=true;if(Object.values(data.marketStatus||{}).includes('provider_error'))delay=30000;}catch{fresh=false;delay=30000;}finally{inflight=false;render();if(!document.hidden)timer=setTimeout(poll,delay);}}
document.addEventListener('visibilitychange',()=>{clearTimeout(timer);if(!document.hidden)poll()});
new MutationObserver(render).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
render();poll();
})();
