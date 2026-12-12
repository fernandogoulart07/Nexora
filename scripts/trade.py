"""Botão TRADE nos tokens: abrir o token num bot de trade do Telegram (Altcoinist e BasedBot). Fase D8.

Pedido do dono (10/12/2026): "o token deve ter a opção de abrir no BasedBot / Altcoinist" (o fluxo que aparece nos
vídeos: TRADE → Trade on BasedBot / Trade on Altcoinist).

Onde aparece:
- página inicial, vista do token: botão "TRADE ▾" na barra do gráfico, ao lado do DEXSCREENER ↗ (desde 12/12/2026), e
  "TRADE $SYM ▾" no fim do painel TOKENS INTELLIGENCE;
- respostas da Mandy sobre um token (terminal e mapa do terminal): botão "TRADE ▾" ao lado do DEXSCREENER ↗;
- página "Mandy no FOMO" (scripts/fomo.py), nos sinais do dia.
O botão abre um menu com o contrato (copiar) e os bots. Tocar num bot copia o contrato e abre o bot no Telegram, onde a
pessoa cola o endereço para comprar. Nenhum dos dois bots documenta um link que já abra um token específico (só links de
convite), por isso o contrato vai copiado.

Links (trocar aqui quando o dono mandar os links com código de indicação):
- Altcoinist: https://t.me/altcoinist_ai, o link do "Altcoinist Bot" no FAQ oficial (altcoinist.com/faq, lido em
  10/12/2026). Redes do FAQ: Base, Ethereum, Solana, BNB Chain (fora do projeto), Monad, HyperEVM, Elysium, Robinhood, Ink
  e Arc. O convite padrão do próprio site é https://t.me/altcoinist_ai/app?startapp=inv-ALTCOINIST.
- BasedBot: link oficial NÃO confirmado (o site basedbot.app bloqueia leitura automática e há muitos bots falsos no
  Telegram). Enquanto `u` for None, a opção aparece desativada ("LINK COMING SOON"). Redes: quando o link entrar, `c`
  None = vale para todas.
Aplicado pelo scripts/build_site.py depois do mandy_map (precisa do nxRender com nxTMopen) e antes do i18n_site.
"""
import json

MARK = '/*nx-trade*/'

BOTS = [
    {'id': 'alt', 'n': 'ALTCOINIST', 'u': 'https://t.me/altcoinist_ai',
     'c': ['base', 'ethereum', 'eth', 'solana', 'monad', 'hyperevm', 'elysium', 'robinhood', 'ink', 'arc']},
    {'id': 'bb', 'n': 'BASEDBOT', 'u': None, 'c': None},
]
NETS = {'elysium': 'ELYSIUM', 'robinhood': 'ROBINHOOD', 'base': 'BASE', 'eth': 'ETHEREUM', 'ethereum': 'ETHEREUM'}

CSS = (MARK +
       '#nxtr{position:fixed;z-index:200;width:300px;max-width:calc(100vw - 16px);box-sizing:border-box;padding:12px;'
       'background:rgba(6,9,24,.97);border:1px solid rgba(143,163,255,.4);border-radius:3px;'
       'box-shadow:0 18px 50px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,214,166,.08);font:300 11px/1.5 var(--f2);'
       'color:#c9d4ff;letter-spacing:.06em;opacity:0;transform:translateY(4px);transition:opacity .16s,transform .16s;'
       'pointer-events:none;visibility:hidden}'
       '#nxtr.on{opacity:1;transform:none;pointer-events:auto;visibility:visible}'
       '#nxtr .hd{display:flex;align-items:center;gap:8px;margin-bottom:9px}'
       '#nxtr .hd b{font:500 17px/1 var(--f1);color:#fff;letter-spacing:.06em}#nxtr .hd .sy{color:#ffe8cc}'
       '#nxtr .hd .ch{font-size:9px;letter-spacing:.16em;color:#ffd8ac;border:1px solid rgba(255,214,166,.4);padding:2px 5px}'
       '#nxtr .x{margin-left:auto;font:inherit;font-size:12px;color:#c9d4ff;background:none;border:0;cursor:pointer;padding:2px 4px}'
       '#nxtr .x:hover{color:#fff}'
       '#nxtr .ca{display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;box-sizing:border-box;'
       'font:inherit;color:#e4eaff;background:rgba(79,109,255,.08);border:1px dashed rgba(143,163,255,.4);padding:7px 9px;'
       'cursor:pointer;border-radius:2px}#nxtr .ca code{font:inherit;letter-spacing:.04em}'
       '#nxtr .ca span{font-size:9px;letter-spacing:.16em;color:#8fa3ff}#nxtr .ca:hover{border-color:#c9d4ff}'
       '#nxtr .bot{display:flex;align-items:center;gap:10px;padding:10px;margin-top:7px;border:1px solid rgba(143,163,255,.3);'
       'border-radius:2px;color:#e4eaff;text-decoration:none;background:rgba(10,14,40,.6);transition:border-color .15s,background .15s}'
       '#nxtr a.bot:hover,#nxtr a.bot:focus-visible{border-color:#ffd8ac;background:rgba(255,214,166,.08);outline:none}'
       '#nxtr .bot b{display:block;font:500 15px/1.1 var(--f1);letter-spacing:.08em;color:#fff}'
       '#nxtr .bot em{display:block;font-style:normal;font-size:9px;letter-spacing:.14em;color:rgba(170,186,230,.85)}'
       '#nxtr .bot .ar{margin-left:auto;color:#ffd8ac;font-size:13px}#nxtr .bot.off{opacity:.45}'
       '#nxtr .lg{width:24px;height:24px;border-radius:50%;flex:none;display:grid;place-items:center;font:600 12px/1 var(--f1);color:#0a0d22}'
       '#nxtr .lg.alt{background:linear-gradient(135deg,#ffe8cc,#e9b67c)}#nxtr .lg.bb{background:linear-gradient(135deg,#c9d4ff,#4f6dff)}'
       '#nxtr .ft{margin:9px 0 0;font-size:9px;line-height:1.55;color:rgba(170,186,230,.72);letter-spacing:.05em}'
       '#nxtoast{position:fixed;left:50%;bottom:28px;z-index:201;transform:translate(-50%,10px);opacity:0;pointer-events:none;'
       'font:400 10.5px/1.4 var(--f2);letter-spacing:.14em;color:#ffe8cc;background:rgba(6,9,24,.96);'
       'border:1px solid rgba(255,214,166,.45);padding:9px 14px;border-radius:2px;transition:opacity .2s,transform .2s;white-space:nowrap}'
       '#nxtoast.on{opacity:1;transform:translate(-50%,0)}'
       '.nxtrp{display:flex;align-items:center;justify-content:center;gap:.5em;width:100%;margin-top:16px;padding:11px 12px;font:inherit;font-size:11px;letter-spacing:.24em;cursor:pointer;border:1px solid;border-radius:2px;transition:background .2s,color .2s}'
       '.mt-act-b.tr,.nxtrp,.nxfo-b.tr{color:#ffe8cc;border-color:rgba(255,214,166,.6);background:rgba(255,214,166,.1)}'
       '.mt-act-b.tr:hover,.nxtrp:hover,.nxfo-b.tr:hover{background:rgba(255,214,166,.22);color:#fff}'
       '#nxgal .nxtrb{width:auto;margin:0;padding:6px 10px;font-size:9.5px;letter-spacing:.14em;color:#ffe8cc;'
       'border-color:rgba(255,214,166,.6);background:rgba(40,30,20,.78)}'
       '#nxgal .nxtrb:hover,#nxgal .nxtrb:focus-visible{background:rgba(255,214,166,.24);color:#fff}'
       '@media (max-width:640px){#nxtr{left:8px!important;right:8px;top:auto!important;bottom:8px;width:auto;max-width:none}}'
       '@media (prefers-reduced-motion:reduce){#nxtr,#nxtoast{transition:none}}')

JS = (MARK + 'const NXTB=' + json.dumps(BOTS, separators=(',', ':')) + ',NXNET=' + json.dumps(NETS, separators=(',', ':')) + ';' + r'''
function nxCopy(t){const f=()=>{const a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.cssText="position:fixed;top:0;opacity:0";document.body.appendChild(a);a.select();try{document.execCommand("copy")}catch(e){}a.remove()};try{if(navigator.clipboard&&window.isSecureContext)return void navigator.clipboard.writeText(t).catch(f)}catch(e){}f()}
function nxToast(m){let t=document.getElementById("nxtoast");if(!t){t=document.createElement("div");t.id="nxtoast";t.setAttribute("role","status");document.body.appendChild(t)}t.textContent=m;t.classList.add("on");clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("on"),2600)}
function nxOvl(){const a=document.getElementById("nxtr"),b=document.getElementById("nxfo");return!!(a&&a.classList.contains("on")||b&&b.classList.contains("on"))}function nxTrX(){const p=document.getElementById("nxtr");if(p&&p.classList.contains("on")){p.classList.remove("on");return!0}return!1}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("button.nxtrp[data-tr]");b&&se[b.dataset.tr]&&nxTrade(b,se[b.dataset.tr])});function nxTrade(btn,t){if(!t||!t.full)return;let p=document.getElementById("nxtr");if(!p){p=document.createElement("div");p.id="nxtr";p.setAttribute("role","dialog");p.setAttribute("aria-label","Trade");document.body.appendChild(p);
p.addEventListener("click",e=>{e.stopPropagation();if(e.target.closest(".x"))return void nxTrX();const c=e.target.closest("[data-copy]");if(c){nxCopy(p._ca);nxToast("CA COPIED");c.lastChild.textContent="COPIED ✓";return}if(e.target.closest("a.bot")){nxCopy(p._ca);nxToast("CA COPIED · PASTE IT IN THE BOT");setTimeout(nxTrX,250)}});
document.addEventListener("pointerdown",e=>{p.classList.contains("on")&&!p.contains(e.target)&&!e.target.closest("[data-tr]")&&nxTrX()},!0);
addEventListener("keydown",e=>{e.key==="Escape"&&nxTrX()&&(e.preventDefault(),e.stopImmediatePropagation(),p._b&&p._b.focus&&p._b.focus())},!0);
addEventListener("resize",()=>nxTrX())}
if(p.classList.contains("on")&&p._b===btn)return void nxTrX();
const ch=String(t.chain||"").toLowerCase(),net=NXNET[ch]||ch.toUpperCase()||"EVM";p._ca=t.full;p._b=btn;
let h=`<div class="hd"><b>TRADE</b><b class="sy">${_(t.sym)}</b><span class="ch">${_(net)}</span><button class="x" type="button" aria-label="Close">✕</button></div><button class="ca" type="button" data-copy title="${_(t.full)}"><code>${_(t.full.slice(0,8)+"…"+t.full.slice(-6))}</code><span>COPY CA</span></button>`;
NXTB.forEach(b=>{const ok=b.u&&(!b.c||b.c.includes(ch));h+=ok?`<a class="bot" href="${_(b.u)}" target="_blank" rel="noopener noreferrer"><i class="lg ${b.id}">${b.n[0]}</i><span><b>${b.n}</b><em>TELEGRAM · COPIES THE CA</em></span><span class="ar">↗</span></a>`:`<div class="bot off" aria-disabled="true"><i class="lg ${b.id}">${b.n[0]}</i><span><b>${b.n}</b><em>${b.u?"NOT ON THIS NETWORK":"LINK COMING SOON"}</em></span></div>`});
h+=`<p class="ft">Opens the bot in Telegram and copies the contract. Paste it in the chat to trade. DYOR, not financial advice.</p>`;p.innerHTML=h;
const r=btn.getBoundingClientRect(),W=Math.min(300,innerWidth-16);p.style.left=Math.min(Math.max(8,r.left),innerWidth-W-8)+"px";p.style.top=r.bottom+8+"px";p.classList.add("on");
const q=p.getBoundingClientRect();q.bottom>innerHeight-8&&(p.style.top=Math.max(8,r.top-q.height-8)+"px");
const f=p.querySelector("a.bot");f&&f.focus({preventScroll:!0})}
''').replace('\n', '')


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'trade: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    once('function P(e,t,n=!0,a){', JS + 'function P(e,t,n=!0,a){')
    # com o menu TRADE ou o cartão do FOMO abertos por cima do terminal, o terminal não captura as teclas
    # (senão o Esc fecharia o terminal e o Tab ficaria preso nele)
    once('if(E.open){if(t.stopImmediatePropagation(),"Escape"===t.key)', 'if(E.open&&!nxOvl()){if(t.stopImmediatePropagation(),"Escape"===t.key)')
    # página inicial, vista do token: botão "TRADE $SYM ▾" no fim do painel TOKENS INTELLIGENCE
    # (na barra do gráfico ele cobria o rótulo da bolha de baixo)
    once('${st("LAST SIGNIFICANT CONNECTION",t.last,0,1)}`}',
         '${st("LAST SIGNIFICANT CONNECTION",t.last,0,1)}${t.full?`<button type="button" class="nxtrp" data-tr="${t.id}" aria-haspopup="dialog"><span>TRADE</span> ${_(t.sym)} ▾</button>`:""}`}')
    # respostas da Mandy sobre um token: TRADE antes do DEXSCREENER
    once('t.full&&A.push({href:"https://dexscreener.com/"+(NXDS[t.chain]||t.chain||"search")+"/"+t.full,l:"DEXSCREENER ↗"})',
         't.full&&(A.push({tr:t,l:"TRADE ▾"}),A.push({href:"https://dexscreener.com/"+(NXDS[t.chain]||t.chain||"search")+"/"+t.full,l:"DEXSCREENER ↗"}))')
    # o botão das respostas abre o mapa do terminal (com o 'mapa_terminal' ligado) ou a página (desligado, nxOpen)
    for fn in ('nxTMopen', 'nxOpen'):
        o = 'else{b=document.createElement("button");b.type="button";b.addEventListener("click",()=>' + fn + '(x.k,x.id))}'
        if html.count(o) == 1:
            once(o, 'else{b=document.createElement("button");b.type="button";x.tr?(b.dataset.tr="",b.setAttribute("aria-haspopup","dialog"),'
                 'b.addEventListener("click",ev=>{ev.stopPropagation();nxTrade(b,x.tr)})):b.addEventListener("click",()=>' + fn + '(x.k,x.id))}')
            break
    else:
        raise SystemExit('trade: botão das respostas da Mandy não encontrado')
    once('b.className+=(b.className?" ":"")+"mt-act-b"+(x.k?" go":"");', 'b.className+=(b.className?" ":"")+"mt-act-b"+(x.k?" go":"")+(x.tr?" tr":"");')
    # 12/12/2026 (o dono não achava o TRADE no fim do painel): botão "TRADE ▾" também na barra do gráfico, ao lado do
    # DEXSCREENER ↗, onde a Fase Q pediu. A barra ignora o clique dele (senão trataria como SHOW LESS) e o clique segue
    # para o nxTrade.
    once('DEXSCREENER ↗</a>`}c.innerHTML=h;',
         'DEXSCREENER ↗</a><button type="button" class="nxtrp nxtrb" data-tr="${id}" aria-haspopup="dialog">TRADE ▾</button>`}c.innerHTML=h;')
    once('c.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b)return;ev.stopPropagation();',
         'c.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b||b.dataset.tr)return;ev.stopPropagation();')
    return html
