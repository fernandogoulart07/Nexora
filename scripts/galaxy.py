"""Gráfico "galáxia": anéis que se expandem, zoom/arrastar e links externos.

- Wallet aberta: mostra os 12 tokens mais relevantes; "SHOW MORE" abre um 2º anel (até 30). Token aberto: 16 wallets → até 60.
- Tokens já vendidos aparecem menores, com rótulo "TRADED".
- Botões + − ⟲, Ctrl+roda/pinça do trackpad, pinça com dois dedos no celular, arrastar quando houver zoom.
- Link "FULL PORTFOLIO · DEBANK ↗" (wallet) e "DEXSCREENER ↗" (token).
Aplicado pelo scripts/build_site.py depois dos dados. Idempotente.
"""
MARK = '/*nx-galaxy*/'

CSS = (MARK + '.fig{position:relative}#nxgal{position:absolute;left:12px;bottom:10px;display:none;gap:8px;flex-wrap:wrap;'
       'z-index:5;align-items:center;max-width:calc(100% - 24px)}#nxgal.on{display:flex}'
       '#nxgal button,#nxgal a{font:inherit;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:#c9d4ff;'
       'background:rgba(10,14,40,.74);border:1px solid rgba(143,163,255,.45);padding:7px 11px;border-radius:2px;cursor:pointer;'
       'text-decoration:none;line-height:1.2;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}'
       '#nxgal button:hover,#nxgal a:hover,#nxgal button:focus-visible,#nxgal a:focus-visible{background:rgba(79,109,255,.3);color:#fff;outline:none}'
       '#nxgal .z{padding:7px 0;width:32px;text-align:center}#nxgal .cnt{font-size:10px;letter-spacing:.14em;color:#8fa3ff;padding:0 4px}'
       '#g.nxpan{cursor:grab}#g.nxpan.nxdrag{cursor:grabbing}'
       '@media (max-width:640px){#nxgal{left:8px;bottom:6px;gap:6px}#nxgal button,#nxgal a{font-size:9.5px;padding:6px 8px}}')

JS = (MARK + r'''const NXN={},NXDEF={wallet:12,token:16},NXMAX={wallet:30,token:60};let NXvb=[0,0,1000,560],NXkey="",NXmoved=0;function nxLim(v,id,tot){return Math.min(tot,NXN[v+":"+id]||NXDEF[v]||tot)}function nxRing(t,l){if(l<=12)return[t/l,1,1];if(t<12)return[t/12,.62,.9];const m=l-12;return[(t-12+.5)/m,1.13,.66]}function nxSetVB(){const g=X("#g");if(!g)return;g.setAttribute("viewBox",NXvb.map(v=>+v.toFixed(1)).join(" "));const z=NXvb[2]<999;g.classList.toggle("nxpan",z);g.style.touchAction=z?"none":"pan-y"}function nxClamp(){const w=NXvb[2],h=NXvb[3];if(w>=999){NXvb=[0,0,1000,560];return}NXvb[0]=Math.min(Math.max(NXvb[0],-150),1150-w);NXvb[1]=Math.min(Math.max(NXvb[1],-100),660-h)}function nxZoom(f,cx,cy){const g=X("#g");if(!g)return;const r=g.getBoundingClientRect();cx=cx==null?r.left+r.width/2:cx;cy=cy==null?r.top+r.height/2:cy;const px=NXvb[0]+(cx-r.left)/r.width*NXvb[2],py=NXvb[1]+(cy-r.top)/r.height*NXvb[3],w=Math.min(1000,Math.max(220,NXvb[2]*f)),h=w*.56;NXvb=[px-(px-NXvb[0])*w/NXvb[2],py-(py-NXvb[1])*h/NXvb[3],w,h];nxClamp();nxSetVB()}function nxCtl(v,id){const g=X("#g"),fig=g&&g.parentElement;if(!fig)return;let c=X("#nxgal");if(!c){c=document.createElement("div");c.id="nxgal";fig.appendChild(c);c.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b)return;ev.stopPropagation();const z=b.dataset.z;if(z)return void(z==="reset"?(NXvb=[0,0,1000,560],nxSetVB()):nxZoom(z==="in"?.8:1.25));const V=c.dataset.v,I=c.dataset.id,o=V==="wallet"?ae[I]:se[I],tot=o?o.e.length:0,k=V+":"+I,cur=nxLim(V,I,tot);NXN[k]=b.dataset.m==="more"?(cur<NXMAX[V]?Math.min(tot,NXMAX[V]):tot):NXDEF[V];R()})}const key=v+":"+id;if(key!==NXkey){NXkey=key;NXvb=[0,0,1000,560];nxSetVB()}c.dataset.v=v;c.dataset.id=id||"";let h='<button class="z" data-z="in" aria-label="Zoom in">+</button><button class="z" data-z="out" aria-label="Zoom out">−</button><button class="z" data-z="reset" aria-label="Reset view">⟲</button>';if(v==="wallet"||v==="token"){const o=v==="wallet"?ae[id]:se[id],tot=o?o.e.length:0,sh=nxLim(v,id,tot),nx=sh<NXMAX[v]?Math.min(tot,NXMAX[v]):tot;h+=`<span class="cnt">${sh} / ${tot} ${v==="wallet"?"TOKENS":"WALLETS"}</span>`;if(tot>sh)h+=`<button data-m="more">SHOW MORE (+${nx-sh})</button>`;if(sh>NXDEF[v])h+='<button data-m="less">SHOW LESS</button>';if(v==="wallet"&&o&&o.full)h+=`<a href="https://debank.com/profile/${o.full}" target="_blank" rel="noopener noreferrer">FULL PORTFOLIO · DEBANK ↗</a>`;if(v==="token"&&o&&o.full)h+=`<a href="https://dexscreener.com/${(typeof NXDS!=="undefined"&&NXDS[o.chain])||o.chain||"elysium"}/${o.full}" target="_blank" rel="noopener noreferrer">DEXSCREENER ↗</a>`}c.innerHTML=h;c.classList.add("on")}(function nxGest(){const g=X("#g");if(!g)return void setTimeout(nxGest,400);const P2=new Map;let st=null;g.addEventListener("wheel",e=>{if(!(e.ctrlKey||e.metaKey))return;e.preventDefault();nxZoom(e.deltaY>0?1.1:1/1.1,e.clientX,e.clientY)},{passive:!1});g.addEventListener("pointerdown",e=>{P2.set(e.pointerId,[e.clientX,e.clientY]);NXmoved=0;if(P2.size===1)st={x:e.clientX,y:e.clientY,vb:[...NXvb]};else if(P2.size===2){const a=[...P2.values()];st={d:Math.hypot(a[0][0]-a[1][0],a[0][1]-a[1][1])||1,vb:[...NXvb],cx:(a[0][0]+a[1][0])/2,cy:(a[0][1]+a[1][1])/2}}});g.addEventListener("pointermove",e=>{if(!P2.has(e.pointerId)||!st)return;P2.set(e.pointerId,[e.clientX,e.clientY]);const r=g.getBoundingClientRect();if(P2.size===2&&st.d){const a=[...P2.values()],d=Math.hypot(a[0][0]-a[1][0],a[0][1]-a[1][1])||1;NXvb=[...st.vb];nxZoom(st.d/d,st.cx,st.cy);NXmoved=99;return}if(P2.size===1&&NXvb[2]<999){const m=Math.abs(e.clientX-st.x)+Math.abs(e.clientY-st.y);if(m>4){NXmoved=m;g.classList.add("nxdrag");NXvb=[st.vb[0]-(e.clientX-st.x)/r.width*st.vb[2],st.vb[1]-(e.clientY-st.y)/r.height*st.vb[3],st.vb[2],st.vb[3]];nxClamp();nxSetVB()}}});const up=e=>{P2.delete(e.pointerId);g.classList.remove("nxdrag");if(!P2.size)st=null;else{const v=[...P2.values()][0];st={x:v[0],y:v[1],vb:[...NXvb]}}};g.addEventListener("pointerup",up);g.addEventListener("pointercancel",up);g.addEventListener("click",e=>{if(NXmoved>4){e.stopPropagation();e.preventDefault()}NXmoved=0},!0)})();''')


def apply(html: str) -> str:
    if MARK in html:
        return html
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'galaxy: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)
    once('</style>', CSS + '</style>')
    once('function P(e,t,n=!0,a){', JS + 'function P(e,t,n=!0,a){')
    # limite + anéis no layout das visões de detalhe
    once('const o="wallet"===e?i.d.e.map(e=>({n:je[e.t],e:e,lab:"ALLOC "+e.al.toFixed(1)+"%",sz:30+.55*e.al})):i.d.e.map(e=>({n:je[e.w]',
         'const NXL=nxLim(e,t,i.d.e.length),o="wallet"===e?i.d.e.slice(0,NXL).map(e=>({n:je[e.t],e:e,lab:e.rc<1?"TRADED":"ALLOC "+e.al.toFixed(1)+"%",sz:e.rc<1?24:30+.55*e.al})):i.d.e.slice(0,NXL).map(e=>({n:je[e.w]')
    once('o.forEach((e,t)=>{const i=d+t/l*Math.PI*2;e.n.tx=n+Math.cos(i)*r,e.n.ty=a+Math.sin(i)*c,e.n.ts=e.sz/e.n.r,',
         'o.forEach((e,t)=>{const K=nxRing(t,l),i=d+K[0]*Math.PI*2;e.n.tx=n+Math.cos(i)*r*K[1],e.n.ty=a+Math.sin(i)*c*K[1],e.n.ts=e.sz*K[2]/e.n.r,')
    once('Object.values(je).forEach(e=>{e.g.style.pointerEvents=e.to>0?"auto":"none"',
         'nxCtl(e,t),Object.values(je).forEach(e=>{e.g.style.pointerEvents=e.to>0?"auto":"none"')
    # visão de tokens: só o Top 100 no gráfico e na tabela (os demais seguem visíveis dentro das wallets)
    once('if(dt(e)){const t="wallets"===e?"w":"t";Object.values(je).forEach(e=>{if(e.k===t){',
         'if(dt(e)){const t="wallets"===e?"w":"t";Object.values(je).forEach(e=>{if(e.k===t&&("t"!==t||te.indexOf(e.d)<100)){')
    once('t=te.map((e,t)=>`<tr data-open="t:${e.id}"', 't=te.slice(0,100).map((e,t)=>`<tr data-open="t:${e.id}"')
    # peso das wallets no token: se todas as ligações forem de vendidos (alocação 0), reparte igual (evita NaN%)
    once('t.tw="nxr"===e.id?ie[t.w]:n[s]/a*100', 't.tw="nxr"===e.id?ie[t.w]:a?n[s]/a*100:100/e.e.length')
    # ordem dos tokens da wallet: relevância (rv) quando existir
    once('n.e=ne.filter(e=>e.w===n.id).sort((e,t)=>t.al-e.al)', 'n.e=ne.filter(e=>e.w===n.id).sort((e,t)=>(t.rv??t.al)-(e.rv??e.al))')
    return html
