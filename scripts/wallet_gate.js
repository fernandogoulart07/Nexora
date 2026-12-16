/* NEXORA · conexão de wallet e acesso por saldo (Fase W). Fonte legível; o wallet_gate.py injeta no index.html.
   Prefixo nxw/NXW. CFG vem do wallet_gate.py (troca de token/rede: só lá). nxwDbg() mostra o estado para testes. */
{
const CFG=__NXW_CFG__;
const LS="nxw.v1",HEX="0x"+CFG.chain.id.toString(16),$=s=>document.querySelector(s);
const M=$("#nxw"),B=$("#nxw-b"),BTN=$("#nxwb"),LBL=BTN.querySelector(".tx"),steps=M.querySelectorAll(".st li");
const esc=v=>String(v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
const short=a=>a.slice(0,6)+"…"+a.slice(-4);
const units=b=>{const d=10n**BigInt(CFG.token.decimals),w=b/d,f=(b%d).toString().padStart(CFG.token.decimals,"0").slice(0,2);return Number(w).toLocaleString("en-US")+"."+f};
const MIN=BigInt(Math.round(CFG.token.min*10**CFG.token.decimals));
const st={addr:null,bal:null,ok:false,prov:null,viaAK:0,view:"list",err:""};
const wallets=new Map();
let busy=false,akConnecting=false;
const isMobile=()=>/Android|iPhone|iPad|iPod/i.test(navigator.userAgent)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1);
const validAddress=a=>typeof a==="string"&&/^0x[0-9a-f]{40}$/i.test(a);

/* ── textos EN/PT (o i18n do site pula [data-noi18n]; aqui o idioma vem do NXI.lang) ── */
const S=CFG.token.symbol,N=CFG.chain.name,Q=CFG.token.min;
const TX={
 en:{k:"NEXORA · ACCESS",t:"CONNECT WALLET",s:["01 CONNECT","02 VERIFY"],f:"READ-ONLY BALANCE CHECK · NO TRANSACTION · NOTHING LEAVES YOUR WALLET",
  rq:`Hold at least <b>${Q} ${esc(S)}</b> on <b>${esc(N)}</b> to unlock NEXORA.`,det:"DETECTED IN THIS BROWSER",none:"NO BROWSER WALLET FOUND",app:"OPEN IN WALLET APP",inst:"INSTALLED",
  w0:"Approve the connection in your wallet…",w1:`Checking ${S} balance on ${N}…`,wc:"Loading WalletConnect…",wcBtn:"WalletConnect · All wallets",wcHint:"If your wallet does not open, try the app links below or open this site in your wallet’s browser.",
  cw:"WALLET",cn:"NETWORK",cb:"BALANCE",cs:"STATUS",ok:"ACCESS GRANTED",no:"INSUFFICIENT",enter:"ENTER NEXORA",out:"DISCONNECT",re:"CHECK AGAIN",chg:"CHANGE WALLET",retry:"TRY AGAIN",
  need:`You need at least <b>${Q} ${esc(S)}</b> on ${esc(N)} in this wallet. Add funds and check again.`,
  e1:"Request rejected in your wallet.",e2:"Your wallet already has a pending request — open it to continue.",e3:"Couldn't reach the wallet. Unlock it and try again.",
  btn:"CONNECT WALLET",load:"LOADING…",close:"Close",
  lk:"NEXORA LOCKED",lkt:`To unlock NEXORA you need at least <b>${Q} ${esc(S)}</b> on the <b>${esc(N)}</b> network.`,
  lkd:"Connect your wallet and we only read the balance. No transaction, nothing leaves your wallet.",
  cn2:"CONNECT WALLET",later:"NOT NOW",chk:"CHECKING…",fail:"Couldn't read the balance right now. Try again.",
  low:"NOT ENOUGH BALANCE",lowt:(h,m)=>`This wallet has <b>${h} ${esc(S)}</b> on ${esc(N)}. Add <b>${m} ${esc(S)}</b> more to unlock NEXORA.`,
  okh:"ACCESS GRANTED",okt:(h)=>`Welcome to NEXORA. Your wallet holds <b>${h} ${esc(S)}</b> on ${esc(N)}: everything is unlocked.`,
 title:"Connect wallet"},
 pt:{k:"NEXORA · ACESSO",t:"CONECTAR WALLET",s:["01 CONECTAR","02 VERIFICAR"],f:"SÓ LEITURA DO SALDO · NENHUMA TRANSAÇÃO · NADA SAI DA SUA WALLET",
  rq:`Tenha pelo menos <b>${Q} ${esc(S)}</b> na <b>${esc(N)}</b> para liberar a NEXORA.`,det:"DETECTADAS NESTE NAVEGADOR",none:"NENHUMA WALLET NO NAVEGADOR",app:"ABRIR NO APP DA WALLET",inst:"INSTALADA",
  w0:"Aprove a conexão na sua wallet…",w1:`Conferindo o saldo de ${S} na ${N}…`,wc:"Carregando o WalletConnect…",wcBtn:"WalletConnect · Todas as wallets",wcHint:"Se a wallet não abrir, use os links de app abaixo ou abra o site pelo navegador da própria carteira.",
  cw:"WALLET",cn:"REDE",cb:"SALDO",cs:"STATUS",ok:"ACESSO LIBERADO",no:"INSUFICIENTE",enter:"ENTRAR NA NEXORA",out:"DESCONECTAR",re:"CONFERIR DE NOVO",chg:"TROCAR WALLET",retry:"TENTAR DE NOVO",
  need:`Você precisa de pelo menos <b>${Q} ${esc(S)}</b> na ${esc(N)} nesta wallet. Adicione saldo e confira de novo.`,
  e1:"Pedido recusado na wallet.",e2:"Sua wallet já tem um pedido aberto — abra a wallet para continuar.",e3:"Não deu para falar com a wallet. Desbloqueie e tente de novo.",
  btn:"CONECTAR WALLET",load:"CARREGANDO…",close:"Fechar",
  lk:"NEXORA BLOQUEADA",lkt:`Para liberar a NEXORA você precisa ter pelo menos <b>${Q} ${esc(S)}</b> na rede <b>${esc(N)}</b>.`,
  lkd:"Conecte sua wallet: a gente só confere o saldo. Nenhuma transação, nada sai da sua carteira.",
  cn2:"CONECTAR WALLET",later:"AGORA NÃO",chk:"CONFERINDO…",fail:"Não deu para ler o saldo agora. Tente de novo.",
  low:"SALDO INSUFICIENTE",lowt:(h,m)=>`Esta wallet tem <b>${h} ${esc(S)}</b> na ${esc(N)}. Faltam <b>${m} ${esc(S)}</b> para liberar a NEXORA.`,
  okh:"ACESSO LIBERADO",okt:(h)=>`Bem-vindo à NEXORA. Sua wallet tem <b>${h} ${esc(S)}</b> na ${esc(N)}: tudo liberado.`,
 title:"Conectar wallet"}};
const OPTIONAL={
 en:{k:"NEXORA · WALLET",s:["01 CONNECT",""],f:"OPTIONAL CONNECTION · NO TRANSACTION",rq:"Connecting a wallet is optional. No token balance is required.",ok:"CONNECTED"},
 pt:{k:"NEXORA · CARTEIRA",s:["01 CONECTAR",""],f:"CONEXÃO OPCIONAL · NENHUMA TRANSAÇÃO",rq:"Conectar uma carteira é opcional. Nenhum saldo em tokens é exigido.",ok:"CONECTADA"}
};
const T=()=>{const l=(window.NXI&&NXI.lang)==="pt"?"pt":"en";return CFG.gate?TX[l]:{...TX[l],...OPTIONAL[l]}};
const connected=()=>!!st.addr&&(st.bal!=null||!CFG.gate);

/* ── descoberta de wallets EVM (EIP-6963 + window.ethereum) ── */
addEventListener("eip6963:announceProvider",e=>{const d=e.detail,k=d&&d.info&&(d.info.rdns||d.info.uuid);if(k&&d.provider&&!wallets.has(k)){wallets.delete("legacy");wallets.set(k,d);if(!M.hidden&&st.view==="list")render()}});
dispatchEvent(new Event("eip6963:requestProvider"));
function legacy(){const e=window.ethereum;if(!e||wallets.size)return;wallets.set("legacy",{info:{name:e.isRabby?"Rabby":e.isCoinbaseWallet?"Coinbase Wallet":e.isMetaMask?"MetaMask":"Browser Wallet",icon:""},provider:e})}

/* ── tela ── */
const ico={lock:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="5" y="10.5" width="14" height="10" rx="1.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/><circle cx="12" cy="15.5" r="1.3" fill="currentColor"/></svg>',ok:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="12" cy="12" r="9"/><path d="M7.5 12.5l3 3 6-6.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',wc:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M5 9.5c3.9-3.6 10.1-3.6 14 0M7.6 12.2c2.4-2.2 6.4-2.2 8.8 0M10.3 14.9c1-.9 2.4-.9 3.4 0" stroke-linecap="round"/></svg>',lk:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M14 4h6v6M20 4l-9 9M18 14v5H5V6h5" stroke-linecap="round" stroke-linejoin="round"/></svg>',wl:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><rect x="3" y="6" width="18" height="13" rx="2"/><path d="M16 12.5h2M3 9h15V6"/></svg>'};
function lowH(t){const m=st.bal<MIN?MIN-st.bal:0n;return `<div class="hero"><div class="lki no">${ico.lock}</div><p class="big">${t.lowt(units(st.bal),units(m))}</p></div>`+card(t)+`<div class="ac"><button class="bt pr" type="button" data-re>${t.re}</button><button class="bt" type="button" data-out>${t.chg}</button></div>`}
function setStep(n,done){steps.forEach((li,i)=>{li.className=i<done?"d":i===n?"a":""})}
/* ROADMAP brilha como notificação de videogame: só depois que a wallet libera o acesso, até a pessoa clicar nele uma vez (nx_rmg) */
function rmGlow(){const b=document.querySelector("#nxrtb");if(!b)return;let seen=0;try{seen=localStorage.getItem("nx_rmg")}catch(_){}b.classList.toggle("nxglow",(st.ok||!CFG.gate)&&!seen);
  if(!b.dataset.g){b.dataset.g=1;b.addEventListener("click",()=>{b.classList.remove("nxglow");try{localStorage.setItem("nx_rmg","1")}catch(_){}})}}
function syncBtn(){rmGlow();const t=T();BTN.classList.toggle("on",st.ok);BTN.classList.toggle("bad",!!st.addr&&!st.ok);BTN.classList.toggle("need",CFG.gate&&!st.addr);BTN.setAttribute("aria-pressed",st.ok);BTN.title=t.title;LBL.textContent=st.addr?short(st.addr)+(st.bal!=null?" · "+units(st.bal)+" "+S:""):t.btn;document.documentElement.classList.toggle("nxw-ok",st.ok)}
function card(t){if(!CFG.gate)return `<div class="cd"><div><span>${t.cw}</span><b>${esc(short(st.addr))}</b></div></div>`;return `<div class="cd"><div><span>${t.cw}</span><b>${esc(short(st.addr))}</b></div><div><span>${t.cn}</span><b>${esc(N)}</b></div><div><span>${t.cb}</span><b class="${st.ok?"ok":"no"}">${st.bal!=null?units(st.bal):"—"} ${esc(S)}</b></div><div><span>${t.cs}</span><b class="${st.ok?"ok":"no"}">${st.ok?t.ok:t.no}</b></div></div>`}
function render(){
  const t=T(),v=st.view;
  M.dataset.v=v==="res"?(st.ok?"ok":"low"):v;
  $("#nxw-k").textContent=t.k;$("#nxw-t").textContent=v==="lock"?t.lk:v==="res"?(st.ok?t.okh:t.low):t.t;$("#nxw-f").textContent=t.f;$("#nxw-rq").innerHTML=t.rq;
  steps.forEach((li,i)=>li.textContent=t.s[i]);M.querySelector(".x").setAttribute("aria-label",t.close);
  if(v==="lock"){setStep(0,0);
    if(st.addr&&st.bal!=null&&!st.ok){M.dataset.v="low";$("#nxw-t").textContent=t.low;B.innerHTML=lowH(t);return}
    B.innerHTML=`<div class="hero"><div class="lki">${ico.lock}</div><p class="big">${t.lkt}</p><p class="sm">${t.lkd}</p></div><div class="ac"><button class="bt pr" type="button" data-go>${t.cn2}</button><button class="bt" type="button" data-x>${t.later}</button></div>`;return}
  if(v==="list"){
    legacy();setStep(0,0);
    const here=encodeURIComponent(location.href),host=location.host+location.pathname;
    let h='<div class="ls">';
    if(wallets.size){h+=`<div class="gp">${t.det}</div>`;for(const[k,w]of wallets)h+=`<button class="w" type="button" data-w="${esc(k)}">${w.info.icon&&/^data:image\//.test(w.info.icon)?`<img src="${esc(w.info.icon)}" alt="">`:`<span class="ic">${ico.wl}</span>`}${esc(w.info.name)}<em>${t.inst}</em></button>`}
    else h+=`<div class="gp">${t.none}</div>`;
    if(CFG.ak)h+=`<button class="w" type="button" data-wc><span class="ic">${ico.wc}</span>${esc(t.wcBtn)}</button>`;
    if(!wallets.size)h+=`<p class="sm">${esc(t.wcHint)}</p><div class="gp">${t.app}</div><a class="w" href="https://metamask.app.link/dapp/${esc(host)}" rel="noopener"><span class="ic">${ico.lk}</span>MetaMask<em>APP</em></a><a class="w" href="https://go.cb-w.com/dapp?cb_url=${here}" rel="noopener"><span class="ic">${ico.lk}</span>Coinbase Wallet<em>APP</em></a><a class="w" href="https://link.trustwallet.com/open_url?coin_id=8453&url=${here}" rel="noopener"><span class="ic">${ico.lk}</span>Trust Wallet<em>APP</em></a>`;
    B.innerHTML=h+"</div>";
  }else if(v[0]==="w"){const n=+v[1];setStep(n,n);B.innerHTML=`<div class="bz"><div class="sp"></div>${esc(t["w"+(v.length>2?"c":n)])}</div>`}
  else if(v==="res"){if(st.ok){setStep(2,2);B.innerHTML=`<div class="hero"><div class="lki ok">${ico.ok}</div><p class="big">${t.okt(units(st.bal))}</p></div>`+card(t)+`<div class="ac"><button class="bt pr" type="button" data-x>${t.enter}</button><button class="bt" type="button" data-out>${t.out}</button></div>`}
    else{setStep(1,1);B.innerHTML=lowH(t)}}
  else if(v==="err"){setStep(0,0);B.innerHTML=`<p class="ms no">${esc(t[st.err]||t.e3)}</p><div class="ac"><button class="bt pr" type="button" data-back>${t.retry}</button></div>`}
}
const go=v=>{st.view=v;render()};
function show(v){M.hidden=false;go(v);setTimeout(()=>M.querySelector(".pn button,.pn a")?.focus(),30)}
function open(){if(!M.hidden||busy)return;if(st.addr&&st.bal!=null)return show("res");connectStart()}
function connectStart(){st.want=1;legacy();if(CFG.ak&&!isMobile()){M.hidden=true;return openAK()}show("list")}
function lock(){if(busy)return;if(!M.hidden&&st.view==="lock")return;show("lock")}
function close(){M.hidden=true;BTN.focus({preventScroll:true})}
new MutationObserver(()=>{syncBtn();if(!M.hidden)render()}).observe(document.documentElement,{attributes:true,attributeFilter:["lang"]});

/* ── AppKit da Reown (o mesmo tipo de janela da Virtuals: todas as wallets EVM + QR), baixado só no 1º clique ── */
let ak=null,akP=null;
function loadAK(){
  if(akP)return akP;
  akP=import(new URL(CFG.ak,location.href).href).then(()=>{ak=window.nxAKInit({projectId:CFG.wcProjectId});
    ak.subscribeAccount(a=>{const ad=a&&a.isConnected&&a.address?String(a.address).toLowerCase():null;
      if(ad&&ad!==st.addr&&!busy&&st.want)viaAK(ad);else if(!ad&&st.viaAK&&st.addr)out(true)});
    return ak}).catch(e=>{akP=null;throw e});
  return akP;
}
async function akProv(){for(let i=0;i<30;i++){const p=ak&&ak.getWalletProvider();if(p&&p.request)return p;await new Promise(r=>setTimeout(r,100))}throw Error("no provider")}
async function viaAK(address){
  if(akConnecting||busy)return;akConnecting=true;
  try{
    const p=await akProv();
    // AppKit already negotiated the session. Never prompt the mobile app a second time.
    const a=validAddress(address)?address:(await p.request({method:"eth_accounts"}))?.[0];
    if(!validAddress(a))throw Error("no authorized account");
    try{await ak.close()}catch(_){}
    st.viaAK=1;M.hidden=false;await connect(p,a);
  }catch(e){show("list")}finally{akConnecting=false}
}
function openAK(){
  if(BTN.classList.contains("ld"))return;
  const t=T();LBL.textContent=t.load;BTN.classList.add("ld");
  st.want=1;loadAK().then(k=>{if(k.getIsConnectedState&&k.getIsConnectedState()&&!st.addr)return viaAK();return k.open()})
    .catch(()=>show("list")).finally(()=>{BTN.classList.remove("ld");syncBtn()});
}

/* ── rede e saldo: RPC público primeiro (sem pedir nada à wallet); se falhar, pela própria wallet na rede certa ── */
async function rpc(u,method,params){const r=await fetch(u,{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({jsonrpc:"2.0",id:1,method,params})});const j=await r.json();if(j.error)throw Error(j.error.message);return j.result}
async function onChain(p){
  if((await p.request({method:"eth_chainId"}))?.toLowerCase()===HEX)return;
  try{await p.request({method:"wallet_switchEthereumChain",params:[{chainId:HEX}]})}
  catch(e){if(e?.code!==4902&&e?.data?.originalError?.code!==4902)throw e;await p.request({method:"wallet_addEthereumChain",params:[{chainId:HEX,chainName:N,rpcUrls:CFG.chain.rpc,nativeCurrency:CFG.chain.currency,blockExplorerUrls:[CFG.chain.explorer]}]})}
}
async function balance(addr,p){
  const call=[{to:CFG.token.address,data:"0x70a08231"+addr.slice(2).toLowerCase().padStart(64,"0")},"latest"],big=r=>BigInt(!r||r==="0x"?0:r);
  for(const u of CFG.chain.rpc){try{return big(await rpc(u,"eth_call",call))}catch(_){}}
  if(!p)throw Error("rpc");
  await onChain(p);return big(await p.request({method:"eth_call",params:call}));
}

/* ── fluxo: conectar → assinar (prova de posse) → verificar saldo ── */
function why(e){const c=e?.code??e?.data?.originalError?.code;if(c===4001||/reject|denied|cancel/i.test(e?.message||""))return"e1";if(c===-32002)return"e2";return"e3"}
function fail(e){st.err=why(e);go("err")}
async function connect(p,authorizedAddress){
  if(busy)return;busy=true;st.prov=p;
  try{
    go("w0");
    const a=authorizedAddress??(await p.request({method:"eth_requestAccounts"}))?.[0];if(!validAddress(a))throw Error("no account");
    st.addr=a.toLowerCase();
    if(CFG.gate){
      go("w1");st.bal=await balance(st.addr,p);st.ok=st.bal>=MIN;
      try{localStorage.setItem(LS,JSON.stringify({a:st.addr,t:Date.now(),b:st.bal.toString()}))}catch(_){}
    }else{st.bal=null;st.ok=true;}
    watch(p);syncBtn();M.hidden=true;flash();
  }catch(e){if(st.bal==null)st.addr=null;syncBtn();fail(e)}
  finally{busy=false}
}
let watched=null;
function watch(p){if(watched===p||!p?.on)return;watched=p;p.on("accountsChanged",a=>{if(!a?.[0]||a[0].toLowerCase()!==st.addr)out(true)});p.on("disconnect",()=>out(true))}
function out(silent){
  try{localStorage.removeItem(LS)}catch(_){}
  try{st.prov?.request?.({method:"wallet_revokePermissions",params:[{eth_accounts:{}}]})?.catch(()=>{})}catch(_){}
  if(ak){try{ak.disconnect().catch(()=>{})}catch(_){}}else try{for(const k of Object.keys(localStorage))if(/^(wagmi|@appkit|@w3m|W3M|wc@2)/.test(k))localStorage.removeItem(k)}catch(_){}
  Object.assign(st,{addr:null,bal:null,ok:false,prov:null,viaAK:0});P.hidden=true;syncBtn();if(!silent||!M.hidden)go("list");
}

/* ── eventos ── */
BTN.addEventListener("click",e=>{e.stopPropagation();if(connected())return pop(P.hidden);open()});
/* ── cartão pequeno da wallet conectada (abre no clique do botão, perto dele; não cobre o site) ── */
const P=document.createElement("div");P.id="nxwp";P.hidden=true;P.setAttribute("data-noi18n","");P.setAttribute("role","dialog");document.body.appendChild(P);
function recheck(){return balance(st.addr,st.prov).then(b=>{st.bal=b;st.ok=b>=MIN;try{const s0=JSON.parse(localStorage.getItem(LS)||"null");if(s0){s0.b=b.toString();s0.t=Date.now();localStorage.setItem(LS,JSON.stringify(s0))}}catch(_){}syncBtn()})}
function popH(msg){const t=T();P.className=st.ok?"ok":"no";P.innerHTML=`<div class="ph"><i></i><b>${st.ok?t.ok:t.no}</b><button type="button" class="px" data-pc aria-label="${t.close}">×</button></div>`+card(t)+(st.ok?"":`<p class="pm">${t.lowt(units(st.bal),units(st.bal<MIN?MIN-st.bal:0n))}</p>`)+(msg?`<p class="pm no">${esc(msg)}</p>`:"")+`<div class="pa">${CFG.gate?`<button type="button" data-pr>${t.re}</button>`:""}<button type="button" data-po>${t.out}</button></div>`}
function place(){const r=BTN.getBoundingClientRect(),w=Math.min(300,innerWidth-16);P.style.width=w+"px";P.style.top=Math.round(r.bottom+8)+"px";P.style.left=Math.round(Math.max(8,Math.min(innerWidth-w-8,r.right-w)))+"px"}
function pop(on){if(!on){P.hidden=true;return}popH();place();P.hidden=false}
P.addEventListener("click",e=>{e.stopPropagation();const t=e.target.closest("[data-pc],[data-pr],[data-po]");if(!t)return;
  if(t.hasAttribute("data-pc"))return pop(false);
  if(t.hasAttribute("data-po")){pop(false);return out(true)}
  t.textContent=T().chk;t.disabled=true;recheck().then(()=>{popH();place()}).catch(()=>{popH(T().fail);place()})});
addEventListener("click",e=>{if(!P.hidden&&!P.contains(e.target))pop(false)});
addEventListener("keydown",e=>{if(e.key==="Escape"&&!P.hidden)pop(false)});
addEventListener("resize",()=>{if(!P.hidden)place()});addEventListener("scroll",()=>{if(!P.hidden)place()},{passive:true});
function flash(){BTN.classList.remove("fl");void BTN.offsetWidth;BTN.classList.add("fl")}
M.addEventListener("click",e=>{const t=e.target.closest("[data-x],[data-w],[data-wc],[data-out],[data-re],[data-back],[data-go]");if(!t)return;
  if(t.hasAttribute("data-go"))return connectStart();
  if(t.hasAttribute("data-x"))close();
  else if(t.hasAttribute("data-wc"))openAK();
  else if(t.dataset.w){const w=wallets.get(t.dataset.w);if(w)connect(w.provider)}
  else if(t.hasAttribute("data-out"))out();
  else if(t.hasAttribute("data-back"))connectStart();
  else if(t.hasAttribute("data-re")){go("w1");recheck().then(()=>{if(st.ok){M.hidden=true;flash()}else go("res")}).catch(fail)}
});
M.addEventListener("keydown",e=>{if(e.key==="Escape"){e.stopPropagation();close()}else if(e.key==="Tab"){const f=[...M.querySelectorAll("button,a")];if(!f.length)return;const i=f.indexOf(document.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();f.at(-1).focus()}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus()}}});

/* ── trava: sem acesso, clicar em qualquer parte do site abre a conexão (topo, intro e o próprio modal ficam livres) ── */
const FREE="#topr,#nxw,#intro,#nxwb,#nxwp",INT="a,button,input,select,textarea,summary,label,[data-nav],[data-open],[data-menu],[data-hl],[role=button],[tabindex],#mimg,.m-in";
function guard(e){
  if(st.ok||!CFG.gate)return;const t=e.target;if(!(t instanceof Element)||t.closest(FREE))return;
  if(e.type==="keydown"){const k=e.key;if(!(k==="t"||k==="T"||((k==="Enter"||k===" ")&&t.closest(INT))))return;if(t.closest("input,textarea,[contenteditable]")&&k!=="Enter")return}
  else if(!t.closest(INT))return;
  e.preventDefault();e.stopImmediatePropagation();if(e.type!=="pointerdown")lock();
}
for(const ev of["pointerdown","click","keydown"])addEventListener(ev,guard,true);

/* ── sessão salva: restaura e reconfere o saldo em silêncio ── */
if(CFG.gate)try{const s=JSON.parse(localStorage.getItem(LS)||"null");if(s&&s.a&&Date.now()-s.t<CFG.sessionHours*36e5){st.addr=s.a;st.bal=BigInt(s.b||0);st.ok=st.bal>=MIN;balance(st.addr).then(b=>{st.bal=b;st.ok=b>=MIN;if(!st.ok)try{localStorage.removeItem(LS)}catch(_){}syncBtn()}).catch(()=>{})}else localStorage.removeItem(LS)}catch(_){}
/* ── celular: o botão vai para a linha do X (embaixo do logo), à direita, rolando com a página; no topo ele cobria o texto ── */
{const mq=matchMedia("(max-width:520px)"),top=BTN.parentNode,place=()=>{const row=document.querySelector("#nxtok");if(mq.matches&&row){if(BTN.parentNode!==row)row.appendChild(BTN);BTN.classList.add("row")}else{if(BTN.parentNode!==top)top.appendChild(BTN);BTN.classList.remove("row")}};place();mq.addEventListener?mq.addEventListener("change",place):mq.addListener(place)}
if(CFG.ak&&CFG.gate&&!st.ok){const pre=()=>loadAK().catch(()=>{});addEventListener("load",()=>setTimeout(()=>("requestIdleCallback"in window?requestIdleCallback(pre,{timeout:4000}):pre()),2500),{once:true})}
syncBtn();
window.nxwDbg=()=>({ak:!!ak,viaAK:st.viaAK,addr:st.addr,bal:st.bal==null?null:units(st.bal),ok:st.ok,view:st.view,wallets:[...wallets.keys()],cfg:CFG});
}
