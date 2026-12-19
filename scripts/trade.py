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

Links de indicação fornecidos pelo dono (17/12/2026): mantenha cada URL completa e preserve o parâmetro `start`.
A lista de redes do BasedBot segue https://docs.basedbot.app/get-started/supported-chains, sem BNB Chain (fora do projeto).
Aplicado pelo scripts/build_site.py depois do mandy_map (precisa do nxRender com nxTMopen) e antes do i18n_site.
"""
import glob
import hashlib
import io
import json
import os
import sys

MARK = '/*nx-trade*/'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

# Logos dos bots (12/12/2026, pedido do dono: "coloque a logo do Alt e do BasedBot nos respectivos links; eles também devem
# estar no terminal; tem que facilitar para o usuário ver"). Mesmas imagens e mesmo estilo dos vídeos promocionais
# (scripts/promo/logo): quadrado preto arredondado, a do Altcoinist com 86% do tamanho. Gerar de novo (precisa do Pillow):
#     python3 scripts/trade.py --logos
# Grava assets/bots/<id>.<hash>.webp (96×96); o build só procura o arquivo, não precisa do Pillow.
LOGO_SRC = {'alt': ('scripts/promo/logo/altcoinist.png', .86), 'bb': ('scripts/promo/logo/basedbot.jpg', 1.0)}


def make_logos():
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(ROOT, 'assets', 'bots'), exist_ok=True)
    S, N = 384, 96
    for k, (src, fr) in LOGO_SRC.items():
        im = Image.open(os.path.join(ROOT, src)).convert('RGBA')
        side = min(im.size)
        im = im.crop(((im.width - side) // 2, (im.height - side) // 2, (im.width + side) // 2, (im.height + side) // 2))
        c = Image.new('RGBA', (S, S), (0, 0, 0, 255))
        z = round(S * fr)
        c.alpha_composite(im.resize((z, z), Image.LANCZOS), ((S - z) // 2, (S - z) // 2))
        m = Image.new('L', (S, S), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, S - 1, S - 1), radius=S // 4, fill=255)
        c.putalpha(m)
        c = c.resize((N, N), Image.LANCZOS)
        b = io.BytesIO()
        c.save(b, 'WEBP', quality=92, method=6)
        h = hashlib.sha1(b.getvalue()).hexdigest()[:8]
        for old in glob.glob(os.path.join(ROOT, 'assets', 'bots', k + '.*.webp')):
            os.remove(old)
        out = os.path.join(ROOT, 'assets', 'bots', f'{k}.{h}.webp')
        open(out, 'wb').write(b.getvalue())
        print('trade: logo', os.path.relpath(out, ROOT), len(b.getvalue()), 'bytes')


def _logo(k):
    f = glob.glob(os.path.join(ROOT, 'assets', 'bots', k + '.*.webp'))
    if len(f) != 1:
        raise SystemExit(f'trade: logo do bot {k!r} não encontrada em assets/bots (rode: python3 scripts/trade.py --logos)')
    return 'assets/bots/' + os.path.basename(f[0])


if __name__ == '__main__' and '--logos' in sys.argv:
    make_logos()


BOTS = [
    {'id': 'alt', 'n': 'ALTCOINIST', 'u': 'https://t.me/altcoinist_trenchbot?start=ref-u_8a4c1106844a0b3116bb',
     'c': ['base', 'ethereum', 'eth', 'solana', 'monad', 'hyperevm', 'elysium', 'robinhood', 'ink', 'arc']},
    {'id': 'bb', 'n': 'BASEDBOT', 'u': 'https://t.me/based_eth_bot?start=r_9165236432',
     'c': ['base', 'ethereum', 'eth', 'abstract', 'avalanche', 'hyperevm', 'arbitrum', 'ink', 'story', 'xlayer', 'plasma', 'unichain', 'monad', 'megaeth', 'tempo', 'robinhood', 'arc', 'stable', 'elysium', 'solana']},
]
for _b in BOTS:
    _b['lg'] = _logo(_b['id'])
LG = {b['id']: b['lg'] for b in BOTS}
# FOMO no menu de compra (18/12/2026, pedido do dono: "na hora que coloca comprar token, aparece o FOMO, o Altcoinist ou o
# Based Bot"). O FOMO não tem página de token pública conferida: o link abre o app (sem indicação, por enquanto) e copia o CA.
import fomo as _fomo  # noqa: E402
FOMO_BUY = {'id': 'fomo', 'n': 'FOMO', 'u': 'https://fomo.family', 'c': None, 'lg': _fomo.logo_path(), 'app': 1}
# Quadrados com logo (DEX Screener e launchpad do token), sem nome escrito (pedido do dono, 18/12/2026): scripts/brand_links.py
import brand_links as _bl  # noqa: E402
LPCFG = _bl.js_config()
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
       '#nxtr .lg{width:30px;height:30px;border-radius:8px;flex:none;display:block;box-shadow:0 0 0 1px rgba(255,255,255,.14)}'
       # logos nos botões dos bots (terminal, painel do token) e o par de logos nos botões TRADE ▾
       '.nxbot{display:inline-flex;align-items:center;gap:8px;text-decoration:none;cursor:pointer}'
       '.nxbot img{width:18px;height:18px;border-radius:5px;flex:none;display:block;box-shadow:0 0 0 1px rgba(255,255,255,.14)}'
       '.nxbot .sn{font-size:8.5px;letter-spacing:.16em;color:#ffd8ac;border:1px solid rgba(255,214,166,.4);padding:2px 5px;line-height:1}'
       '.nxbot.off{opacity:.72}'
       '.mt-act-b.nxbot{color:#ffe8cc;border-color:rgba(255,214,166,.55);background:rgba(255,214,166,.08);padding:5px 11px 5px 6px}'
       '.mt-act-b.nxbot:hover,.mt-act-b.nxbot:focus-visible{background:rgba(255,214,166,.2);color:#fff}'
       '.nxbots{margin-top:16px}.nxbots .cap{margin:0 0 8px;font-size:9.5px;letter-spacing:.22em;color:rgba(170,186,230,.85)}'
       '.nxbots .cap b{font-weight:400;color:#ffe8cc}.nxbots .row{display:flex;flex-direction:column;gap:8px}'
       '.nxbotp{justify-content:flex-start;padding:9px 12px 9px 9px;font:inherit;font-size:11px;letter-spacing:.14em;color:#ffe8cc;'
       'border:1px solid rgba(255,214,166,.55);background:rgba(255,214,166,.08);border-radius:2px;transition:background .2s,color .2s}'
       '.nxbotp:hover,.nxbotp:focus-visible{background:rgba(255,214,166,.2);color:#fff;outline:none}'
       '.nxbotp img{width:22px;height:22px}.nxbotp .sn{margin-left:auto}'
       '.nxsq{display:inline-flex!important;align-items:center;justify-content:center;width:30px;min-width:30px;height:28px;padding:0!important;box-sizing:border-box}'
       '.nxsq img{width:18px;height:18px;border-radius:4px;display:block}'
       '#nxgal a.nxsq{width:30px;height:28px}'
       '.nxtrb,.mt-act-b.tr,.nxfo-b.tr{display:inline-flex;align-items:center;gap:7px}'
       '.nxtrb::before,.mt-act-b.tr::before,.nxfo-b.tr::before{content:"";flex:none;width:51px;height:15px;'
       'background:url(__LGF__) 0 50%/15px 15px no-repeat,url(__LGA__) 50% 50%/15px 15px no-repeat,url(__LGB__) 100% 50%/15px 15px no-repeat}'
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
       '@media (prefers-reduced-motion:reduce){#nxtr,#nxtoast{transition:none}}').replace('__LGA__', LG['alt']).replace('__LGB__', LG['bb']).replace('__LGF__', FOMO_BUY['lg'])

JS = (MARK + 'const NXTB=' + json.dumps(BOTS, separators=(',', ':')) + ',NXTBF=' + json.dumps(FOMO_BUY, separators=(',', ':')) + ',NXLP=' + json.dumps(LPCFG, separators=(',', ':')) + ',NXNET=' + json.dumps(NETS, separators=(',', ':')) + ';' + r'''
function nxCopy(t){const f=()=>{const a=document.createElement("textarea");a.value=t;a.setAttribute("readonly","");a.style.cssText="position:fixed;top:0;opacity:0";document.body.appendChild(a);a.select();try{document.execCommand("copy")}catch(e){}a.remove()};try{if(navigator.clipboard&&window.isSecureContext)return void navigator.clipboard.writeText(t).catch(f)}catch(e){}f()}
function nxToast(m){let t=document.getElementById("nxtoast");if(!t){t=document.createElement("div");t.id="nxtoast";t.setAttribute("role","status");document.body.appendChild(t)}t.textContent=m;t.classList.add("on");clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("on"),2600)}
function nxBotH(t,c){const ch=String(t.chain||"").toLowerCase();return NXTB.map(b=>{const ok=b.u&&(!b.c||b.c.includes(ch)),i=`<img src="${_(b.lg)}" alt="" width="18" height="18">`;return ok?`<a class="${c} nxbot" data-bot="${b.id}" data-t="${t.id}" href="${_(b.u)}" target="_blank" rel="noopener noreferrer" title="TELEGRAM · COPIES THE CA">${i}<span>${b.n}</span> ↗</a>`:`<button type="button" class="${c} nxbot off" data-bot="${b.id}" data-t="${t.id}" data-tr="${t.id}" aria-haspopup="dialog">${i}<span>${b.n}</span><span class="sn">${b.u?"N/A":"SOON"}</span></button>`}).join("")}
document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("[data-bot]");if(!a)return;const t=se[a.dataset.t];if(!t||!t.full)return;if(a.tagName==="A"){nxCopy(t.full);nxToast("CA COPIED · PASTE IT IN THE BOT")}else{e.preventDefault();e.stopPropagation();nxTrade(a,t)}},!0);
function nxOvl(){const a=document.getElementById("nxtr"),b=document.getElementById("nxfo");return!!(a&&a.classList.contains("on")||b&&b.classList.contains("on"))}function nxTrX(){const p=document.getElementById("nxtr");if(p&&p.classList.contains("on")){p.classList.remove("on");return!0}return!1}
document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("button.nxtrp[data-tr]");b&&se[b.dataset.tr]&&nxTrade(b,se[b.dataset.tr],b.dataset.buy)});
function nxSqH(t,c){if(!t||!t.full)return"";const ds=NXLP.dex,l=t.lp&&NXLP[t.lp],u=l&&(l.u?l.u.replace("{ca}",t.full):l.s),dx=t.dex||"https://dexscreener.com/"+(NXDS[t.chain]||t.chain||"search")+"/"+t.full,pt=/^pt/i.test(document.documentElement.lang),lt=l&&t.sym+(l.u?(pt?" na ":" on ")+l.n:" · "+l.n),dt=t.sym+(pt?" no ":" on ")+"DEX Screener";let h="";u&&(h+=`<a class="${c} nxsq" href="${_(u)}" target="_blank" rel="noopener noreferrer" title="${_(lt)}" aria-label="${_(lt)}"><img src="${l.lg}" alt="" width="18" height="18"></a>`);return h+`<a class="${c} nxsq" href="${_(dx)}" target="_blank" rel="noopener noreferrer" title="${_(dt)}" aria-label="${_(dt)}"><img src="${ds.lg}" alt="" width="18" height="18"></a>`}function nxTrade(btn,t,buy){if(!t||!t.full)return;let p=document.getElementById("nxtr");if(!p){p=document.createElement("div");p.id="nxtr";p.setAttribute("role","dialog");p.setAttribute("aria-label","Trade");document.body.appendChild(p);
p.addEventListener("click",e=>{e.stopPropagation();if(e.target.closest(".x"))return void nxTrX();const c=e.target.closest("[data-copy]");if(c){nxCopy(p._ca);nxToast("CA COPIED");c.lastChild.textContent="COPIED ✓";return}if(e.target.closest("a.bot")){nxCopy(p._ca);nxToast("CA COPIED · PASTE IT IN THE BOT");setTimeout(nxTrX,250)}});
document.addEventListener("pointerdown",e=>{p.classList.contains("on")&&!p.contains(e.target)&&!e.target.closest("[data-tr]")&&nxTrX()},!0);
addEventListener("keydown",e=>{e.key==="Escape"&&nxTrX()&&(e.preventDefault(),e.stopImmediatePropagation(),p._b&&p._b.focus&&p._b.focus())},!0);
addEventListener("resize",()=>nxTrX())}
if(p.classList.contains("on")&&p._b===btn)return void nxTrX();
const ch=String(t.chain||"").toLowerCase(),net=NXNET[ch]||ch.toUpperCase()||"EVM";p._ca=t.full;p._b=btn;
let h=`<div class="hd"><b>${buy?"BUY TOKEN":"TRADE"}</b><b class="sy">${_(t.sym)}</b><span class="ch">${_(net)}</span><button class="x" type="button" aria-label="Close">✕</button></div><button class="ca" type="button" data-copy title="${_(t.full)}"><code>${_(t.full.slice(0,8)+"…"+t.full.slice(-6))}</code><span>COPY CA</span></button>`;
[NXTBF].concat(NXTB).forEach(b=>{const ok=b.u&&(!b.c||b.c.includes(ch));h+=ok?`<a class="bot" href="${_(b.u)}" target="_blank" rel="noopener noreferrer"><img class="lg" src="${_(b.lg)}" alt="" width="30" height="30"><span><b>${b.n}</b><em>${b.app?"APP · COPIES THE CA":"TELEGRAM · COPIES THE CA"}</em></span><span class="ar">↗</span></a>`:`<div class="bot off" aria-disabled="true"><img class="lg" src="${_(b.lg)}" alt="" width="30" height="30"><span><b>${b.n}</b><em>${b.u?"NOT ON THIS NETWORK":"LINK COMING SOON"}</em></span></div>`});
h+=`<p class="ft">Copies the contract and opens FOMO or the bot in Telegram. Paste it there to buy. DYOR, not financial advice.</p>`;p.innerHTML=h;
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
    # 12/12/2026: no lugar do "TRADE $SYM ▾", os dois bots à vista com as logos (clicar copia o CA e abre o bot)
    once('${st("LAST SIGNIFICANT CONNECTION",t.last,0,1)}`}',
         '${st("LAST SIGNIFICANT CONNECTION",t.last,0,1)}${t.full?`<div class="nxbots"><p class="cap"><span>TRADE</span> <b>${_(t.sym)}</b></p><div class="row">${nxBotH(t,"nxbotp")}</div></div>`:""}`}')
    # respostas da Mandy sobre um token: TRADE antes do DEXSCREENER
    # 12/12/2026: resposta sobre UM token mostra os bots à vista (logo + nome); comparação de dois tokens usa o TRADE ▾ (com as logos)
    once('t.full&&A.push({href:"https://dexscreener.com/"+(NXDS[t.chain]||t.chain||"search")+"/"+t.full,l:"DEXSCREENER ↗"})',
         't.full&&(A.push(c?{tr:t,l:"TRADE ▾"}:{tr:t,l:"BUY TOKEN ▾",buy:1}),A.push({sq:t}))')
    once('T=t=>{if(!t)return;A.push({k:"t",id:t.id,l:"OPEN "+t.sym+" MAP ›"});', 'T=(t,c)=>{if(!t)return;A.push({k:"t",id:t.id,l:"OPEN "+t.sym+" MAP ›"});')
    once('case"cmp":T(n.a),T(n.b);break;', 'case"cmp":T(n.a,1),T(n.b,1);break;')
    once('A.forEach(x=>{let b;if(x.href||x.ds){', 'A.forEach(x=>{let b;if(x.bot){d.insertAdjacentHTML("beforeend",nxBotH(x.bot,"mt-act-b"));return}if(x.sq){d.insertAdjacentHTML("beforeend",nxSqH(x.sq,"mt-act-b"));return}if(x.href||x.ds){')
    # o botão das respostas abre o mapa do terminal (com o 'mapa_terminal' ligado) ou a página (desligado, nxOpen)
    for fn in ('nxTMopen', 'nxOpen'):
        o = 'else{b=document.createElement("button");b.type="button";b.addEventListener("click",()=>' + fn + '(x.k,x.id))}'
        if html.count(o) == 1:
            once(o, 'else{b=document.createElement("button");b.type="button";x.tr?(b.dataset.tr="",b.setAttribute("aria-haspopup","dialog"),'
                 'b.addEventListener("click",ev=>{ev.stopPropagation();nxTrade(b,x.tr,x.buy)})):b.addEventListener("click",()=>' + fn + '(x.k,x.id))}')
            break
    else:
        raise SystemExit('trade: botão das respostas da Mandy não encontrado')
    once('b.className+=(b.className?" ":"")+"mt-act-b"+(x.k?" go":"");', 'b.className+=(b.className?" ":"")+"mt-act-b"+(x.k?" go":"")+(x.tr?" tr":"");')
    # 12/12/2026 (o dono não achava o TRADE no fim do painel): botão "TRADE ▾" também na barra do gráfico, ao lado do
    # DEXSCREENER ↗, onde a Fase Q pediu. A barra ignora o clique dele (senão trataria como SHOW LESS) e o clique segue
    # para o nxTrade.
    once('rel="noopener noreferrer">DEXSCREENER ↗</a>`}c.innerHTML=h;',
         'rel="noopener noreferrer" class="nxsq" title="DEX Screener" aria-label="DEX Screener"><img src="${NXLP.dex.lg}" alt="" width="18" height="18"></a>'
         '${(()=>{const l=o.lp&&NXLP[o.lp],u=l&&(l.u?l.u.replace("{ca}",o.full):l.s);return u?`<a href="${_(u)}" target="_blank" rel="noopener noreferrer" class="nxsq" title="${_(l.n)}" aria-label="${_(l.n)}"><img src="${l.lg}" alt="" width="18" height="18"></a>`:""})()}'
         '<button type="button" class="nxtrp nxtrb" data-tr="${id}" data-buy="1" aria-haspopup="dialog">BUY TOKEN ▾</button>`}c.innerHTML=h;')
    once('c.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b)return;ev.stopPropagation();',
         'c.addEventListener("click",ev=>{const b=ev.target.closest("button");if(!b||b.dataset.tr)return;ev.stopPropagation();')
    return html

