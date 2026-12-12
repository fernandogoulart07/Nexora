"""Página "Mandy no FOMO": o perfil da Mandy no app FOMO, onde o dono vai postar sinais de tokens. Fase D8.

Pedido do dono (10/12/2026): "uma função aonde mostra a página do FOMO da Mandy, aonde eu irei criar um perfil para ela
e soltar sinais de tokens lá". FOMO = app de trading social da FOMO Labs (fomo.family): perfis, carteiras de outros
traders em tempo real, teses no gráfico. O link de perfil/convite que aparece em guias é fomo.family/r/USUÁRIO (conferir
no app quando o perfil existir).

O que faz:
- o 4º item do menu (antes "LOCKED") vira "04 MANDY FOMO" (selo NEW) e abre o cartão "MANDY ON FOMO" por cima do site;
  também abre pelo link direto #fomo e pelo botão "MANDY ON FOMO ›" da resposta da Mandy ("fomo", "seus sinais"...);
- cartão: retrato da Mandy, @perfil, o que ela posta, botão "OPEN MANDY'S FOMO ↗" e QR para seguir pelo celular
  (QR só se o pacote `segno` estiver instalado no build); embaixo, "TODAY ON NEXORA": os 3 tokens com maior score do
  snapshot, com MAP › (abre a vista do token) e TRADE ▾ (scripts/trade.py), marcados como snapshot, não post do FOMO;
- enquanto FOMO_URL for None (perfil ainda não criado), o botão fica desativado e aparece "COMING SOON", e a Mandy
  responde com a fala "em breve". Quando o dono mandar o link: preencher FOMO_URL e FOMO_HANDLE e rodar o build
  (as duas falas já estão gravadas).
Não dá para mostrar os posts do FOMO dentro do site: o FOMO não tem API pública conhecida nem página para embutir.
Aplicado pelo scripts/build_site.py depois do trade e antes do i18n_site.
"""
import json
import re

MARK = '/*nx-fomo*/'

FOMO_URL = None      # ex.: 'https://fomo.family/r/USUARIO' (o dono cria o perfil e manda o link)
FOMO_HANDLE = None   # ex.: '@mandy'

# falas da Mandy (as duas gravadas nas duas vozes; scripts/i18n/pt.py tem a tradução)
SAY_SOON = "My FOMO page is coming soon. That's where I'll post my token signals, so tap the button below to see it."
SAY_LIVE = "I post my token signals on FOMO. Tap the button below to open my page and follow me there."
SAY = SAY_LIVE if FOMO_URL else SAY_SOON
WORDS = ['fomo', 'mandy fomo', 'your signals', 'seus sinais', 'teus sinais', 'your calls', 'suas calls', 'your posts',
         'where do you post', 'onde voce posta', 'onde vc posta', 'follow you', 'te seguir', 'seguir voce', 'seguir vc',
         'your profile', 'seu perfil', 'token signals', 'sinais de tokens', 'sinais de token', 'signals channel',
         'canal de sinais', 'grupo de sinais']
# como comprar: abre um token e toca em TRADE (scripts/trade.py)
SAY_BUY = ("Open a token and tap Trade. I copy the contract and open Altcoinist on Telegram, "
           "then you paste it there to buy. Always do your own research.")
WORDS_BUY = ['how to buy', 'how do i buy', 'where to buy', 'where can i buy', 'how can i buy', 'como comprar',
             'como compro', 'como eu compro', 'onde comprar', 'onde compro', 'onde eu compro', 'altcoinist', 'basedbot',
             'based bot', 'trade on', 'como negociar', 'onde negociar', 'trading bot', 'bot de trade']

CSS = (MARK +
       '.mi.nxfob{color:rgba(255,232,204,.88)}.mi.nxfob .nw{margin-left:12px;font:400 9.5px/1 var(--f2);letter-spacing:.18em;'
       'color:#ffe8cc;border:1px solid rgba(255,214,166,.5);padding:4px 6px 3px;border-radius:9px;background:rgba(255,214,166,.08)}'
       '.mi.nxfob:hover,.mi.nxfob.kf{color:#fff;background:linear-gradient(90deg,rgba(255,206,150,.18),transparent)}'
       '#nxfo{position:fixed;inset:0;z-index:190;display:grid;place-items:center;padding:16px;box-sizing:border-box;'
       'background:rgba(2,3,10,.72);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);opacity:0;visibility:hidden;'
       'transition:opacity .25s,visibility 0s linear .25s}#nxfo.on{opacity:1;visibility:visible;transition-delay:0s}'
       '#nxfo .card{position:relative;width:min(780px,100%);max-height:calc(100vh - 32px);overflow:auto;box-sizing:border-box;'
       'padding:28px 30px 20px;background:radial-gradient(ellipse 70% 60% at 14% 0%,rgba(79,109,255,.24),transparent 70%),'
       'radial-gradient(ellipse 50% 50% at 100% 100%,rgba(255,206,150,.10),transparent 70%),rgba(5,7,20,.97);'
       'border:1px solid rgba(143,163,255,.35);border-radius:3px;box-shadow:0 30px 80px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,214,166,.1);'
       'font:300 12px/1.6 var(--f2);color:#c9d4ff;letter-spacing:.04em;transform:translateY(10px) scale(.985);transition:transform .3s}'
       '#nxfo.on .card{transform:none}'
       '#nxfo .x{position:absolute;top:10px;right:12px;font:inherit;font-size:14px;color:#c9d4ff;background:none;border:0;cursor:pointer;padding:4px 6px}'
       '#nxfo .x:hover{color:#fff}#nxfo .top{display:flex;gap:24px;align-items:center}'
       '#nxfo .av{flex:none;width:118px;height:118px;border-radius:50%;overflow:hidden;position:relative;'
       'background:radial-gradient(circle at 50% 30%,#3550d8,#0b1040 70%);'
       'box-shadow:0 0 0 2px rgba(255,214,166,.75),0 0 0 7px rgba(79,109,255,.16),0 0 46px rgba(79,109,255,.5)}'
       '#nxfo .av img{position:absolute;width:334px;max-width:none;height:auto;left:-91px;top:3px}'
       '#nxfo .kk{font-size:9.5px;letter-spacing:.24em;color:#ffd8ac}'
       '#nxfo h2{margin:5px 0 3px;font:500 36px/1 var(--f1);letter-spacing:.08em;color:#fff}'
       '#nxfo .hn{margin:0 0 9px;font-size:11px;letter-spacing:.16em;color:#8fa3ff}#nxfo .ds{margin:0 0 15px;max-width:470px}'
       '#nxfo .cta{display:flex;flex-wrap:wrap;gap:8px}'
       '.nxfo-b{display:inline-block;font:inherit;font-size:10.5px;letter-spacing:.14em;color:#c9d4ff;background:rgba(79,109,255,.1);'
       'border:1px solid rgba(143,163,255,.42);padding:8px 12px;border-radius:2px;cursor:pointer;text-decoration:none;line-height:1.2;'
       'transition:background .2s,color .2s}.nxfo-b:hover,.nxfo-b:focus-visible{background:rgba(79,109,255,.28);color:#fff;outline:none}'
       '.nxfo-b.go{color:#0a0d22;background:linear-gradient(135deg,#ffe8cc,#e9b67c);border-color:transparent;font-weight:500}'
       '.nxfo-b.go:hover{color:#0a0d22;filter:brightness(1.08)}.nxfo-b.off{opacity:.45;cursor:default}'
       '#nxfo .qr{margin:0 0 0 auto;text-align:center;font-size:8.5px;letter-spacing:.14em;line-height:1.4;color:rgba(170,186,230,.8);max-width:124px}'
       '#nxfo .qr svg{display:block;width:118px;height:118px;margin:0 auto 6px;background:#fff;padding:6px;border-radius:2px}'
       '#nxfo .sig{margin-top:22px;border-top:1px solid rgba(143,163,255,.2);padding-top:14px}'
       '#nxfo .sig h3{display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin:0 0 6px;font:500 15px/1 var(--f1);letter-spacing:.14em;color:#fff}'
       '#nxfo .sig h3 em{font:300 9px var(--f2);letter-spacing:.16em;color:rgba(255,216,172,.85);font-style:normal}'
       '#nxfo .row{display:grid;grid-template-columns:30px minmax(96px,1.1fr) 50px 1fr 1.3fr auto;align-items:center;gap:10px;'
       'padding:9px 4px;border-bottom:1px solid rgba(143,163,255,.12)}'
       '#nxfo .rk{color:#8fa3ff}#nxfo .row .sy{font:500 18px/1 var(--f1);letter-spacing:.06em;color:#ffe8cc}'
       '#nxfo .sc{font-size:13px;color:#fff}#nxfo .sg{font-size:9.5px;letter-spacing:.14em;color:#ffd8ac}'
       '#nxfo .wc{font-size:9.5px;letter-spacing:.12em}#nxfo .wc b{color:#fff;font-weight:500}#nxfo .ac{display:flex;gap:6px}'
       '#nxfo .ft{margin:14px 0 0;font-size:9.5px;color:rgba(170,186,230,.65);letter-spacing:.06em}'
       '@media (max-width:640px){#nxfo .qr{display:none}#nxfo{padding:0;place-items:end stretch}#nxfo .card{padding:22px 16px 16px;max-height:92vh;border-radius:12px 12px 0 0}'
       '#nxfo .top{flex-direction:column;align-items:flex-start;gap:12px}#nxfo .av{width:92px;height:92px}'
       '#nxfo .av img{width:260px;left:-71px}#nxfo h2{font-size:29px}#nxfo .qr,#nxfo .sg,#nxfo .wc{display:none}'
       '#nxfo .row{grid-template-columns:26px 1fr 44px auto;gap:8px}#nxfo .sig h3{flex-direction:column;gap:4px}}'
       '@media (prefers-reduced-motion:reduce){#nxfo,#nxfo .card{transition:none}}')

JS = r'''let NXfoB=null;function nxFoX(){const p=document.getElementById("nxfo");if(!p||!p.classList.contains("on"))return!1;p.classList.remove("on");p.setAttribute("aria-hidden","true");location.hash==="#fomo"&&history.replaceState(null,"",location.pathname+location.search);NXfoB&&NXfoB.focus&&NXfoB.focus({preventScroll:!0});return!0}
function nxFomo(){const L=!!NXFO.u;NXfoB=document.activeElement;let p=document.getElementById("nxfo");if(!p){p=document.createElement("div");p.id="nxfo";p.setAttribute("role","dialog");p.setAttribute("aria-modal","true");p.setAttribute("aria-label","Mandy on FOMO");document.body.appendChild(p);
p.addEventListener("click",e=>{if(e.target===p||e.target.closest(".x"))return void nxFoX();const m=e.target.closest("[data-map]");if(m){let o=!1;try{o=Ht.open;o&&Ht.hide()}catch(x){}nxFoX();setTimeout(()=>{P("t",m.dataset.map);const g=document.querySelector(".gwrap");g&&g.scrollIntoView({behavior:"smooth",block:"center"})},o?450:120);return}const t=e.target.closest("[data-tr]");t&&(e.stopPropagation(),nxTrade(t,se[t.dataset.tr]))});
addEventListener("keydown",e=>{if(e.key!=="Escape")return;const tr=document.getElementById("nxtr");tr&&tr.classList.contains("on")||nxFoX()&&(e.preventDefault(),e.stopImmediatePropagation())},!0)}
const top=te.slice(0,3);p.innerHTML=`<div class="card"><button class="x" type="button" aria-label="Close">✕</button><div class="top"><div class="av"><img src="${NXFO.img}" alt="Mandy" width="334" height="503"></div><div class="id"><span class="kk">SIGNALS · FOMO</span><h2>MANDY ON FOMO</h2><p class="hn">${L&&NXFO.h?_(NXFO.h):"COMING SOON"}</p><p class="ds">Mandy posts NEXORA's strongest token signals on FOMO: the token, the smart wallets behind it and the score. Follow her there to catch every new call.</p><div class="cta">${L?`<a class="nxfo-b go" href="${_(NXFO.u)}" target="_blank" rel="noopener noreferrer">OPEN MANDY'S FOMO ↗</a>`:`<span class="nxfo-b off" aria-disabled="true">PROFILE COMING SOON</span>`}<a class="nxfo-b" href="https://fomo.family" target="_blank" rel="noopener noreferrer">WHAT IS FOMO? ↗</a></div></div>${L&&NXFO.qr?`<figure class="qr">${NXFO.qr}<figcaption>SCAN TO FOLLOW ON YOUR PHONE</figcaption></figure>`:""}</div><div class="sig"><h3><span>TODAY ON NEXORA</span><em>SNAPSHOT · NOT A FOMO POST</em></h3>${top.map((t,i)=>`<div class="row"><span class="rk">#${i+1}</span><b class="sy">${_(t.sym)}</b><span class="sc">${t.s.toFixed(1)}</span><span class="sg">${_(t.sig)}</span><span class="wc"><b>${t.e.length}</b> <span>${t.e.length===1?"SMART WALLET":"SMART WALLETS"}</span></span><span class="ac"><button class="nxfo-b" type="button" data-map="${t.id}">MAP ›</button>${t.full?`<button class="nxfo-b tr" type="button" data-tr="${t.id}" aria-haspopup="dialog">TRADE ▾</button>`:""}</span></div>`).join("")}</div><p class="ft">Signals are not financial advice. FOMO is a third-party app (fomo.family).</p></div>`;
p.removeAttribute("aria-hidden");p.classList.add("on");const f=p.querySelector(".nxfo-b.go")||p.querySelector(".x");f&&f.focus({preventScroll:!0})}
(function nxFoH(){const h=()=>{location.hash==="#fomo"&&setTimeout(nxFomo,document.readyState==="complete"?0:900)};h();addEventListener("hashchange",h)})();
'''.replace('\n', '')


def qr_svg(url):
    """QR em SVG (só com o pacote segno instalado; sem ele, o cartão fica sem QR)."""
    try:
        import segno
        import io
    except ImportError:
        print('fomo: pacote segno ausente, cartão sem QR (pip install segno)')
        return ''
    b = io.BytesIO()
    segno.make(url, error='m').save(b, kind='svg', xmldecl=False, svgns=True, nl=False, border=1, dark='#05071a')
    return re.sub(r'\s(width|height)="[^"]*"', '', b.getvalue().decode(), count=2)


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'fomo: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    import features
    img = re.search(r'assets/mandy-s\.[0-9a-f]+\.webp', html)
    cfg = {'u': FOMO_URL, 'h': FOMO_HANDLE, 'img': img.group(0) if img else '', 'qr': qr_svg(FOMO_URL) if FOMO_URL else ''}
    once('</style>', CSS + '</style>')
    trade_on = features.on('trade')
    js = JS
    if not trade_on:   # sem o 'trade' (scripts/features.py): o cartão não mostra TRADE
        tb = '${t.full?`<button class="nxfo-b tr" type="button" data-tr="${t.id}" aria-haspopup="dialog">TRADE ▾</button>`:""}'
        assert js.count(tb) == 1 and js.count('nxTrade(t,se[t.dataset.tr])') == 1
        js = js.replace(tb, '').replace('nxTrade(t,se[t.dataset.tr])', '0')
    if not trade_on:   # o nxOvl (o terminal não captura as teclas com o cartão por cima) vem do trade.py; sem ele, fica aqui
        js += 'function nxOvl(){const b=document.getElementById("nxfo");return!!(b&&b.classList.contains("on"))}'
        once('if(E.open){if(t.stopImmediatePropagation(),"Escape"===t.key)', 'if(E.open&&!nxOvl()){if(t.stopImmediatePropagation(),"Escape"===t.key)')
    once('function P(e,t,n=!0,a){', MARK + 'const NXFO=' + json.dumps(cfg, separators=(',', ':')) + ';' + js + 'function P(e,t,n=!0,a){')
    # menu: o último "LOCKED" vira "04 MANDY FOMO"
    lock = '<li><button class="mi lock" data-nav data-menu="lock"><span class="bul"></span>...<span class="lk">LOCKED</span></button></li>'
    item = ('<li><button class="mi nxfob" id="nxfob" data-nav data-menu="fomo" title="MANDY ON FOMO" aria-haspopup="dialog">'
            '<span class="bul"></span>04  MANDY FOMO<span class="nw">NEW</span></button></li>')
    if html.count(lock) == 2:   # NEXORA CABALS desligada (scripts/features.py): os dois LOCKED estão lá; troca o último
        i = html.rindex(lock); html = html[:i] + item + html[i + len(lock):]
    else:
        once(lock, item)
    html = features.once_any(html, [('if(n)"cabals"===n.dataset.menu?nxcbOpen():', 'if(n)"fomo"===n.dataset.menu?nxFomo():"cabals"===n.dataset.menu?nxcbOpen():'),
                                    ('if(n)"lock"===n.dataset.menu?(', 'if(n)"fomo"===n.dataset.menu?nxFomo():"lock"===n.dataset.menu?(')], 'fomo')
    # respostas da Mandy: "fomo / seus sinais" → botão MANDY ON FOMO ›
    # o contexto dos botões sai do texto da resposta (a fala do FOMO está no NXSAY e cairia em "network");
    # "como comprar": com um token aberto na página, os botões dele (TRADE incluído); senão, nenhum
    once('const n=E.nextCtx||function(e){if(window.NXSAY', 'const n=E.nextCtx||function(e){if(/FOMO page|signals on FOMO/.test(e))return{k:"fomo"};'
         'if(/^Open a token and tap Trade/.test(e))return"token"===ut.view&&se[ut.id]?{k:"token",t:se[ut.id]}:{k:"network"};if(window.NXSAY')
    # "como comprar?" responde antes da trava de conselho financeiro (que pega qualquer "buy"/"comprar");
    # com um $TOKEN ou 0x na pergunta a trava continua valendo
    trade_on and once('if(De(t,"buy","sell",', 'if(!/[$]|0x/.test(t)&&De(t,' + ','.join(json.dumps(w) for w in WORDS_BUY) + '))return{text:' + json.dumps(SAY_BUY) + '};if(De(t,"buy","sell",')
    once('switch(n&&n.k){case"token":T(n.t);break;', 'switch(n&&n.k){case"fomo":A.push({fomo:1,l:"MANDY ON FOMO ›"});break;case"token":T(n.t);break;')
    pairs = []
    for fn in ('nxTMopen', 'nxOpen'):   # mapa do terminal ligado / desligado
        for pre in (':', 'b.type="button";'):   # trade ligado (ternário) / desligado
            o = pre + 'b.addEventListener("click",()=>' + fn + '(x.k,x.id))}'
            pairs.append((o, pre + 'x.fomo?b.addEventListener("click",()=>nxFomo()):b.addEventListener("click",()=>' + fn + '(x.k,x.id))}'))
    html = features.once_any(html, pairs, 'fomo')
    html = features.once_any(html, [('+(x.tr?" tr":"");', '+(x.tr?" tr":"")+(x.fomo?" go":"");'),
                                    ('"mt-act-b"+(x.k?" go":"");', '"mt-act-b"+(x.k?" go":"")+(x.fomo?" go":"");')], 'fomo')
    return html
