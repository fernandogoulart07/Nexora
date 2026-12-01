"""Botões de navegação nas respostas da Mandy.

Embaixo de cada resposta da Mandy aparece uma linha de botões:
- token/wallet que está no site  -> "OPEN ... MAP/IN GRAPH" fecha o terminal e abre a visão de bolhas
  (token com as wallets conectadas, ou wallet com os tokens conectados)
- token fora do site (CA escaneado) -> link do DexScreener (rede descoberta pela API do DexScreener)
- wallet fora do site               -> DeBank (portfólio EVM) e Basescan
- tokens/wallets reais do site também ganham DexScreener / DeBank / explorador da rede

Uso: python3 scripts/mandy_links.py index.html   (aplica no lugar; é idempotente)
Também é chamado pelo scripts/build_site.py.
"""
import sys

MARK = '/*nx-mandy-links*/'

CSS = (MARK + '.mt-acts{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 2px}'
       '.mt-act-b{font:inherit;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:#c9d4ff;'
       'background:rgba(79,109,255,.10);border:1px solid rgba(143,163,255,.42);padding:7px 11px;border-radius:2px;'
       'cursor:pointer;text-decoration:none;line-height:1.2;transition:background .2s,color .2s,border-color .2s}'
       '.mt-act-b:hover,.mt-act-b:focus-visible{background:rgba(79,109,255,.28);color:#fff;border-color:#c9d4ff;outline:none}'
       '.mt-act-b.go{color:#fff;border-color:#8fa3ff}.mt-act-b.off{opacity:.5;cursor:default}')

JS = (MARK + r'''const NXDS={elysium:"elysium",robinhood:"robinhood",base:"base",eth:"ethereum",ethereum:"ethereum"},NXEX={elysium:"https://elysium.kinetiq.xyz/explorer/address/",robinhood:"https://robinhoodchain.blockscout.com/address/",base:"https://basescan.org/address/",eth:"https://etherscan.io/address/"};function nxOpen(k,id){try{Ht.hide()}catch(e){}setTimeout(()=>P(k,id),450)}function nxActs(n){const A=[],T=t=>{if(!t)return;A.push({k:"t",id:t.id,l:"OPEN "+t.sym+" MAP ›"});t.full&&A.push({href:"https://dexscreener.com/"+(NXDS[t.chain]||t.chain||"search")+"/"+t.full,l:"DEXSCREENER ↗"})},W=w=>{if(!w)return;A.push({k:"w",id:w.id,l:"OPEN "+w.a+" IN GRAPH ›"});w.full&&(A.push({href:"https://debank.com/profile/"+w.full,l:"DEBANK ↗"}),w.net&&NXEX[w.net]&&A.push({href:NXEX[w.net]+w.full,l:"EXPLORER ↗"}))},lc=x=>String(x||"").toLowerCase();switch(n&&n.k){case"token":T(n.t);break;case"wallet":W(n.w);break;case"cmp":T(n.a),T(n.b);break;case"tokens":te.slice(0,3).forEach(t=>A.push({k:"t",id:t.id,l:"OPEN "+t.sym+" ›"}));break;case"wallets":[...ee].sort((a,b)=>b.s-a.s).slice(0,3).forEach(w=>A.push({k:"w",id:w.id,l:"OPEN "+w.a+" ›"}));break;case"xtoken":{const a=n.d&&n.d.a,t=te.find(t=>t.full&&lc(t.full)===lc(a));t?T(t):a&&A.push({ds:a,l:"FINDING ON DEXSCREENER…"});break}case"xwallet":{const a=n.d&&n.d.a,w=ee.find(w=>w.full&&lc(w.full)===lc(a));w?W(w):a&&(A.push({href:"https://debank.com/profile/"+a,l:"DEBANK ↗"}),A.push({href:"https://basescan.org/address/"+a,l:"BASESCAN ↗"}));break}}return A}function nxRender(turn,n){if(!turn||turn.querySelector(".mt-acts"))return;const A=nxActs(n);if(!A.length)return;const d=document.createElement("div");d.className="mt-acts";A.forEach(x=>{let b;if(x.href||x.ds){b=document.createElement("a");b.target="_blank";b.rel="noopener noreferrer";if(x.href)b.href=x.href;else{b.classList.add("off");fetch("https://api.dexscreener.com/latest/dex/tokens/"+x.ds).then(r=>r.json()).then(j=>{const p=(j.pairs||[]).sort((a,c)=>((c.liquidity||{}).usd||0)-((a.liquidity||{}).usd||0))[0];p&&p.url?(b.href=p.url,b.textContent="DEXSCREENER · "+String(p.chainId).toUpperCase()+" ↗",b.classList.remove("off")):b.textContent="NOT LISTED ON DEXSCREENER"}).catch(()=>{b.textContent="DEXSCREENER UNAVAILABLE"})}}else{b=document.createElement("button");b.type="button";b.addEventListener("click",()=>nxOpen(x.k,x.id))}b.className+=(b.className?" ":"")+"mt-act-b"+(x.k?" go":"");b.textContent=x.l;d.appendChild(b)});turn.insertBefore(d,turn.querySelector(".mt-code"))}''')


def apply(html: str) -> str:
    if MARK in html:
        return html
    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'mandy_links: ponto de inserção não encontrado/ambíguo: {old[:60]}')
        html = html.replace(old, new)
    once('</style>', CSS + '</style>')
    once('function P(e,t,n=!0,a){', JS + 'function P(e,t,n=!0,a){')
    once('Et(n),R=me(),wt(n)', 'Et(n),nxRender(e,n),R=me(),wt(n)')
    return html


if __name__ == '__main__':
    p = sys.argv[1]
    src = open(p).read()
    out = apply(src)
    open(p, 'w').write(out)
    print('ok', p)
