(()=>{'use strict';
const $=id=>document.getElementById(id);let data=null,lang='en',timer=0,pending=false,requestOK=false;
try{lang=localStorage.getItem('nexora-radar-lang')==='pt'?'pt':'en'}catch{}
const tr=(en,pt)=>lang==='pt'?pt:en;
const fmt=(v,opts={})=>Number.isFinite(v)?new Intl.NumberFormat(lang==='pt'?'pt-BR':'en-US',opts).format(v):'—';
const usd=(v,digits=5)=>fmt(v,{style:'currency',currency:'USD',maximumSignificantDigits:digits});
const pct=v=>Number.isFinite(v)?(v>0?'+':'')+fmt(v,{maximumFractionDigits:2})+'%':'—';
const dt=v=>v&&Number.isFinite(new Date(v).getTime())?new Date(v).toLocaleString(lang==='pt'?'pt-BR':'en-GB',{dateStyle:'short',timeStyle:'medium'}):'—';
const el=(tag,text,cls)=>{const x=document.createElement(tag);if(text!=null)x.textContent=text;if(cls)x.className=cls;return x};
const link=(url,text)=>{const a=el('a',text);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a};
const chainLabel=c=>c==='base'?'Base':'Robinhood';
const explorer=c=>c==='base'?'https://basescan.org':'https://robinhoodchain.blockscout.com';
const addr=/^0x[0-9a-f]{40}$/i,hash=/^0x[0-9a-f]{64}$/i,pool=/^0x(?:[0-9a-f]{40}|[0-9a-f]{64})$/i;
const chainOK=c=>c==='base'||c==='robinhood';
function td(row,x,cls){const c=el('td',null,cls);if(x instanceof Node)c.append(x);else c.textContent=String(x??'—');row.append(c);return c}
function empty(body,cols,text){const r=el('tr');const c=td(r,text,'empty');c.colSpan=cols;body.replaceChildren(r)}
function label(st){switch(st){case 'WATCHLIST':return tr('Under review','Em análise');case 'EXCLUDED':return tr('Excluded','Descartado');case 'LIQUIDITY_HOLD':return tr('Low liquidity','Baixa liquidez');case 'REVIEW_UNAVAILABLE':return tr('Review unavailable','Revisão indisponível');default:return tr('Quote unavailable','Cotação indisponível')}}
function displayTokens(){
 const body=$('token-rows');if(!data){empty(body,8,tr('Awaiting feed…','Aguardando feed…'));return}
 const search=$('search').value.trim().toLowerCase(),net=$('chain').value,st=$('status').value;
 const entries=data.tokens.filter(t=>chainOK(t.chain)&&addr.test(t.address)&&pool.test(t.pool)&&(net==='all'||net===t.chain)&&(!search||(t.symbol+' '+t.address).toLowerCase().includes(search))&&(st==='excluded'?t.status==='EXCLUDED':st==='live'?t.status==='WATCHLIST':t.status!=='EXCLUDED')).sort((a,b)=>(Number.isFinite(b.performancePoints)?b.performancePoints:-1)-(Number.isFinite(a.performancePoints)?a.performancePoints:-1));
 if(!entries.length){empty(body,8,tr('No tokens in this filter.','Nenhum token neste filtro.'));return}
 const frag=document.createDocumentFragment();
 for(const t of entries){const r=el('tr'),name=el('div');name.append(link('https://dexscreener.com/'+t.chain+'/'+t.pool,t.symbol||t.address.slice(0,10)),el('small',chainLabel(t.chain)+' · '+t.address.slice(0,6)+'…'+t.address.slice(-4),'network '+t.chain));td(r,name);
 const q=requestOK?t.quote:null,points=requestOK?t.performancePoints:null,change=q?t.returnPct:null;
 td(r,points==null?'—':points+'/100','score');td(r,usd(q?.priceUsd,7));td(r,pct(change),Number.isFinite(change)?change>=0?'positive':'negative':'');
 const cap=q?.marketCap>0?q.marketCap:q?.fdv>0?q.fdv:null;td(r,Number.isFinite(cap)?usd(cap,4)+(q.marketCap>0?'':' FDV'):'—');td(r,usd(q?.liquidityUsd,5));td(r,q?fmt(q.buys5m)+' / '+fmt(q.sells5m):'—');
 td(r,el('span',requestOK?label(t.status):tr('Feed unavailable','Feed indisponível'),'tag '+(t.status==='WATCHLIST'?'watch':t.status==='EXCLUDED'?'excluded':'')));frag.append(r)}
 body.replaceChildren(frag);
}
function displayWallets(){const body=$('wallet-rows');if(!data){empty(body,5,tr('Awaiting cohort…','Aguardando coorte…'));return}const s=$('wallet-search').value.trim().toLowerCase(),c=$('wallet-chain').value;
 const list=data.wallets.filter(w=>chainOK(w.chain)&&addr.test(w.address)&&(c==='all'||w.chain===c)&&(!s||w.address.toLowerCase().includes(s)));const frag=document.createDocumentFragment();
 for(const w of list){const r=el('tr');td(r,link(explorer(w.chain)+'/address/'+w.address,w.address),'mono');td(r,el('span',chainLabel(w.chain),'network '+w.chain));td(r,w.kind==='historical_fomo_lead'?tr('Historical FOMO rank ','Ranking FOMO histórico ')+'#'+w.rank+' · '+w.window:tr('Sample: ','Amostra: ')+w.buys+' / '+w.sells+' '+tr('buys / sells','compras / vendas'));
 const evidence=el('div');if(hash.test(w.buyTx||''))evidence.append(link(explorer(w.chain)+'/tx/'+w.buyTx,tr('Buy','Compra')));if(hash.test(w.sellTx||'')){evidence.append(document.createTextNode(' · '),link(explorer(w.chain)+'/tx/'+w.sellTx,tr('Sell','Venda')))}if(!evidence.childNodes.length)evidence.textContent=dt(w.observedAt);td(r,evidence);td(r,el('span',tr('Under review','Em análise'),'tag watch'));frag.append(r)}
 if(!list.length)empty(body,5,tr('No matching wallets.','Nenhuma carteira encontrada.'));else body.replaceChildren(frag)}
function render(){if(!data){displayTokens();displayWallets();return}const c=data.counts;
 $('wallet-count').textContent=c.wallets;$('reserve-count').textContent=c.reserve+tr(' reserve',' na reserva');$('token-count').textContent=c.tokens;$('available-count').textContent=requestOK?c.available+tr(' live quotes under review',' cotações em análise'):tr('Feed unavailable','Feed indisponível');$('approved-count').textContent='0';$('excluded-count').textContent=c.excluded;$('cabal-known').textContent=c.knownCabalsExcluded;$('cabal-pending').textContent=c.newCabalsReviewWallets;
 $('dot').classList.toggle('live',requestOK&&c.available>0);$('feed').textContent=requestOK?tr('DEX Screener • fetched','DEX Screener • consultado'):tr('Feed unavailable','Feed indisponível');
 $('quote-time').textContent=tr('Last request: ','Última consulta: ')+dt(data.queriedAt);const cover=data.reviewCoverage;const attempt=data.reviewedAt?tr('Last review attempt: ','Última tentativa de revisão: ')+dt(data.reviewedAt)+(Date.now()-Date.parse(data.reviewedAt)>7200000?tr(' · overdue',' · atrasada'):''):tr('Hourly review: pending','Revisão horária: pendente');$('review-time').textContent=attempt+(cover&&Number.isFinite(cover.marketQuotesVerified)?' · '+cover.marketQuotesVerified+'/'+c.tokens+tr(' market quotes checked',' cotações conferidas'):'')+(!data.stateAvailable?tr(' · state refresh unavailable',' · atualização do estado indisponível'):'');
 displayTokens();displayWallets();}
function setLanguage(){document.documentElement.lang=lang==='pt'?'pt-BR':'en';document.querySelectorAll('[data-en][data-pt]').forEach(x=>x.textContent=x.dataset[lang]);$('language').textContent=lang==='pt'?'EN':'PT';$('search').placeholder=tr('Search token or contract','Buscar token ou contrato');$('wallet-search').placeholder=tr('Search wallet address','Buscar endereço de carteira');for(const id of ['chain','wallet-chain'])$(id).options[0].text=tr('All networks','Todas as redes');$('status').options[0].text=tr('All non-excluded','Todos não descartados');$('status').options[1].text=tr('Live quotes','Cotações ao vivo');$('status').options[2].text=tr('Excluded archive','Histórico descartados');render();}
$('language').onclick=()=>{lang=lang==='pt'?'en':'pt';try{localStorage.setItem('nexora-radar-lang',lang)}catch{}setLanguage()};
['search','chain','status'].forEach(id=>$(id).addEventListener('input',displayTokens));['wallet-search','wallet-chain'].forEach(id=>$(id).addEventListener('input',displayWallets));
async function refresh(){clearTimeout(timer);if(document.hidden||pending)return;pending=true;let delay=10000;try{const r=await fetch('/api/radar',{headers:{Accept:'application/json'},signal:AbortSignal.timeout(12000)});if(!r.ok)throw Error('feed');const d=await r.json();if(d.version!==1||!Array.isArray(d.tokens)||!Array.isArray(d.wallets)||!d.counts)throw Error('schema');data=d;requestOK=true;if(Object.values(d.marketStatus||{}).includes('provider_error'))delay=30000;}catch{requestOK=false;delay=30000;$('dot').classList.remove('live');$('feed').textContent=tr('Feed unavailable','Feed indisponível');}finally{pending=false;render();if(!document.hidden)timer=setTimeout(refresh,delay);}}
document.addEventListener('visibilitychange',()=>{clearTimeout(timer);if(!document.hidden)refresh()});setLanguage();refresh();
})();