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

Cartão novo (Fase D8b, 13/12/2026, chave 'fomo_mandy'; pedido do dono: "faça o mesmo [que na CABALS] no FOMO: um botão
bem grande com a logo do FOMO; na bolinha, ela falando 'ei, entre no FOMO e veja os resultados'; tire os tokens de baixo e
deixe mais limpo; cada vez que entrar, uma linha de diálogo diferente, pelo menos umas 3"):
- a cada abertura a Mandy fala na bolinha (retrato redondo) uma das falas de scripts/fomo_lines.py, gravadas nas duas vozes,
  sorteadas sem repetir (nx_fob); as palavras acendem no tempo da voz, a pose muda e o anel pulsa; botão de voz (nx_fov);
- botão grande com a logo do FOMO (símbolo + nome "fomo", de scripts/brand/): abre o perfil da Mandy (FOMO_URL) ou, sem ele,
  o fomo.family; os 3 tokens ("TODAY ON NEXORA") saíram; o "COMING SOON" também (o FOMO é o canal dos sinais);
- código legível em scripts/fomo_card.js; a logo em WebP é gerada com `python3 scripts/fomo.py --logo` (precisa do Pillow).
Com a chave 'fomo_mandy' desligada (scripts/features.py), volta o cartão antigo.
"""
import hashlib
import json
import os
import re

import features

MARK = '/*nx-fomo*/'

FOMO_URL = None      # ex.: 'https://fomo.family/r/USUARIO' (o dono cria o perfil e manda o link)
FOMO_HANDLE = None   # ex.: '@mandy'

# falas da Mandy (as duas gravadas nas duas vozes; scripts/i18n/pt.py tem a tradução)
SAY_SOON = "My FOMO page is coming soon. That's where I'll post my token signals, so tap the button below to see it."
SAY_LIVE = "I post my token signals on FOMO. Tap the button below to open my page and follow me there."
# com o cartão novo a Mandy não fala mais em "em breve": o FOMO é o canal dos sinais (o botão grande abre o FOMO)
SAY = SAY_LIVE if FOMO_URL or features.on('fomo_mandy') else SAY_SOON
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAND = os.path.join(ROOT, 'scripts', 'brand')

# cartão novo (chave 'fomo_mandy'): a Mandy falando na bolinha + botão grande do FOMO
CSS2 = ('''
#nxfo .card.fo2{width:min(600px,100%);padding:26px 26px 18px}
#nxfo .fo-say{display:flex;align-items:center;gap:20px;padding-right:26px}
#nxfo .fo-av{position:relative;flex:none;width:112px;height:112px}
#nxfo .fo-avi{position:absolute;inset:0;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 32%,#3550d8,#0b1040 72%);box-shadow:0 0 0 2px rgba(255,214,166,.75),0 0 0 7px rgba(79,109,255,.16),0 0 40px rgba(79,109,255,.45)}
#nxfo .fo-avi picture{position:absolute;inset:0;opacity:0;transition:opacity .28s}#nxfo .fo-avi picture.on{opacity:1}
#nxfo .fo-avi img{position:absolute;width:421.5%;max-width:none;height:auto;left:-160.75%;top:17.7%;user-select:none}
#nxfo .fo-av .ring{position:absolute;inset:-6px;border-radius:50%;border:1.5px solid rgba(255,214,166,.65);opacity:0;pointer-events:none}
#nxfo.talk .fo-av .ring{animation:foRing 1.2s ease-out infinite}#nxfo.talk .fo-av .r2{animation-delay:.6s}
@keyframes foRing{0%{opacity:.85;transform:scale(.94)}100%{opacity:0;transform:scale(1.22)}}
#nxfo .fo-bub{position:relative;flex:1;min-width:0;padding:13px 16px 14px;border:1px solid rgba(143,163,255,.35);border-radius:14px;background:linear-gradient(180deg,rgba(26,34,84,.88),rgba(10,14,40,.92));box-shadow:inset 0 1px 0 rgba(200,212,255,.18)}
#nxfo .fo-bub::before{content:"";position:absolute;left:-7px;top:calc(50% - 6px);width:12px;height:12px;transform:rotate(45deg);background:#131a45;border-left:1px solid rgba(143,163,255,.35);border-bottom:1px solid rgba(143,163,255,.35)}
#nxfo .fo-hd{display:flex;align-items:center;gap:10px;min-width:0}
#nxfo .fo-hd .who{font:500 22px/1 var(--f1);letter-spacing:.16em;color:#fff}
#nxfo .fo-hd .role{overflow:hidden;font-size:9.5px;letter-spacing:.22em;color:#ffd8ac;white-space:nowrap;text-overflow:ellipsis}
#nxfo .fo-eq{display:flex;flex:none;gap:2px;align-items:flex-end;height:12px;margin-left:auto;opacity:.25;transition:opacity .3s}
#nxfo .fo-eq i{width:3px;height:100%;border-radius:1px;background:linear-gradient(#ffd8ac,#8fa3ff);transform-origin:50% 100%;transform:scaleY(.25)}
#nxfo.talk .fo-eq{opacity:1}#nxfo.talk .fo-eq i{animation:foEq .8s ease-in-out infinite}
#nxfo .fo-eq i:nth-child(2){animation-delay:-.2s}#nxfo .fo-eq i:nth-child(3){animation-delay:-.5s}#nxfo .fo-eq i:nth-child(4){animation-delay:-.35s}#nxfo .fo-eq i:nth-child(5){animation-delay:-.65s}
@keyframes foEq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}
#nxfo .fo-vo{flex:none;display:grid;place-items:center;width:30px;height:30px;padding:0;border:1px solid rgba(143,163,255,.42);border-radius:50%;background:rgba(79,109,255,.1);cursor:pointer;transition:border-color .2s,box-shadow .2s}
#nxfo .fo-vo:hover{border-color:#dfe6ff;box-shadow:0 0 12px rgba(79,109,255,.5)}
#nxfo .fo-vo svg{width:15px;height:15px;fill:none;stroke:#dfe6ff;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
#nxfo .fo-vo .xx,#nxfo .fo-vo.off .w{display:none}#nxfo .fo-vo.off .xx{display:inline}#nxfo .fo-vo.off{opacity:.7}
#nxfo .fo-tx{margin:10px 0 0;min-height:4.8em;font:400 15px/1.6 var(--f2);letter-spacing:.02em;color:#eef1ff}
#nxfo .fo-tx span{opacity:.28;transition:opacity .18s}#nxfo .fo-tx span.v,#nxfo .fo-tx.all span{opacity:1}
#nxfo .fo-big{position:relative;display:flex;align-items:center;gap:18px;margin-top:22px;padding:14px 16px;min-height:94px;box-sizing:border-box;overflow:hidden;border:1px solid rgba(234,237,255,.4);border-radius:22px;text-decoration:none;background:radial-gradient(120% 150% at 0% 0%,rgba(234,237,255,.15),transparent 55%),linear-gradient(135deg,#1a1640,#0b091f 58%,#140f32);box-shadow:0 16px 40px -14px rgba(150,140,255,.6),0 0 30px rgba(203,208,235,.1);transition:transform .2s,box-shadow .2s,border-color .2s}
#nxfo .fo-big:hover,#nxfo .fo-big:focus-visible{transform:translateY(-2px);border-color:rgba(234,237,255,.8);outline:none;box-shadow:0 20px 46px -14px rgba(150,140,255,.75),0 0 40px rgba(203,208,235,.22)}
#nxfo .fo-big .sym{position:relative;z-index:1;flex:none;width:64px;height:64px;overflow:hidden;border-radius:19px;box-shadow:0 0 0 1px rgba(234,237,255,.28),0 6px 18px rgba(0,0,0,.55)}
#nxfo .fo-big .sym img{display:block;width:100%;height:100%}
#nxfo .fo-big .wm{position:relative;z-index:1;display:flex;flex:1;flex-direction:column;gap:8px;min-width:0}
#nxfo .fo-big .wm svg{display:block;width:120px;height:auto}
#nxfo .fo-big .wm small{overflow:hidden;font:400 10px/1 var(--f2);letter-spacing:.2em;color:rgba(203,208,235,.72);white-space:nowrap;text-overflow:ellipsis}
#nxfo .fo-big .go{position:relative;z-index:1;flex:none;display:flex;align-items:center;gap:10px;height:48px;padding:0 22px;border-radius:24px;background:#eaedff;color:#0b091f;font:600 16px/1 var(--f1);letter-spacing:.2em;box-shadow:0 4px 18px rgba(234,237,255,.25)}
#nxfo .fo-big .go b{font-weight:600}
#nxfo .fo-big .sh{position:absolute;inset:0;background:linear-gradient(100deg,transparent 30%,rgba(234,237,255,.14) 45%,transparent 60%);transform:translateX(-100%);pointer-events:none}
#nxfo.on .fo-big .sh{animation:foSh 4.2s 1s ease-in-out infinite}
@keyframes foSh{0%{transform:translateX(-100%)}38%,100%{transform:translateX(100%)}}
#nxfo .fo-big.pulse{animation:foGlow 1.6s ease-in-out 3}
@keyframes foGlow{0%,100%{box-shadow:0 16px 40px -14px rgba(150,140,255,.6),0 0 0 0 rgba(234,237,255,0)}50%{box-shadow:0 16px 40px -14px rgba(150,140,255,.6),0 0 0 6px rgba(234,237,255,.12),0 0 36px rgba(234,237,255,.4)}}
#nxfo .fo-ft{display:flex;align-items:center;gap:14px;margin-top:14px}
#nxfo .fo-ft p{flex:1;margin:0;font-size:9.5px;line-height:1.5;letter-spacing:.06em;color:rgba(170,186,230,.65)}
#nxfo .fo-ft a{color:inherit;text-decoration:underline;text-underline-offset:2px}#nxfo .fo-ft a:hover{color:#dfe6ff}
#nxfo .fo-ft .qr{margin:0;text-align:center;font-size:8px;line-height:1.3;letter-spacing:.14em;color:rgba(170,186,230,.8)}
#nxfo .fo-ft .qr svg{display:block;width:76px;height:76px;margin:0 auto 5px;padding:5px;border-radius:2px;background:#fff}
@media (max-width:640px){#nxfo{padding:0;place-items:end stretch}#nxfo .card.fo2{padding:38px 14px calc(14px + env(safe-area-inset-bottom));max-height:92vh;border-radius:14px 14px 0 0}#nxfo .fo-say{gap:14px;padding-right:0}#nxfo .fo-hd .role{display:none}#nxfo .fo-av{width:76px;height:76px}
#nxfo .fo-bub{padding:11px 12px 12px}#nxfo .fo-hd{gap:8px}#nxfo .fo-hd .who{font-size:19px}#nxfo .fo-vo{width:28px;height:28px}
#nxfo .fo-tx{margin-top:8px;min-height:0;font-size:13px;line-height:1.55}
#nxfo .fo-big{gap:14px;margin-top:16px;min-height:80px;padding:12px;border-radius:20px}#nxfo .fo-big .sym{width:54px;height:54px;border-radius:16px}
#nxfo .fo-big .wm svg{width:92px}#nxfo .fo-big .wm small{font-size:9px;letter-spacing:.14em}
#nxfo .fo-big .go{height:42px;padding:0 15px;font-size:14px;letter-spacing:.16em}#nxfo .fo-ft .qr{display:none}}
@media (max-width:380px){#nxfo .fo-big{gap:11px}#nxfo .fo-big .wm svg{width:76px}#nxfo .fo-big .go{padding:0 12px;letter-spacing:.12em}}
@media (orientation:landscape) and (max-height:500px){#nxfo .card.fo2{padding:20px 22px 12px}#nxfo .fo-av{width:76px;height:76px}#nxfo .fo-tx{min-height:0;font-size:13px}#nxfo .fo-big{margin-top:12px;min-height:72px;padding:10px 14px}#nxfo .fo-big .sym{width:50px;height:50px;border-radius:15px}#nxfo .fo-ft{margin-top:8px}}
@media (prefers-reduced-motion:reduce){#nxfo,#nxfo *,#nxfo *::before{animation:none!important;transition:none!important}}
''').replace('\n', '')

JS = r'''let NXfoB=null;function nxFoX(){const p=document.getElementById("nxfo");if(!p||!p.classList.contains("on"))return!1;p.classList.remove("on");p.setAttribute("aria-hidden","true");location.hash==="#fomo"&&history.replaceState(null,"",location.pathname+location.search);NXfoB&&NXfoB.focus&&NXfoB.focus({preventScroll:!0});return!0}
function nxFomo(){const L=!!NXFO.u;NXfoB=document.activeElement;let p=document.getElementById("nxfo");if(!p){p=document.createElement("div");p.id="nxfo";p.setAttribute("role","dialog");p.setAttribute("aria-modal","true");p.setAttribute("aria-label","Mandy on FOMO");document.body.appendChild(p);
p.addEventListener("click",e=>{if(e.target===p||e.target.closest(".x"))return void nxFoX();const m=e.target.closest("[data-map]");if(m){let o=!1;try{o=Ht.open;o&&Ht.hide()}catch(x){}nxFoX();setTimeout(()=>{P("t",m.dataset.map);const g=document.querySelector(".gwrap");g&&g.scrollIntoView({behavior:"smooth",block:"center"})},o?450:120);return}const t=e.target.closest("[data-tr]");t&&(e.stopPropagation(),nxTrade(t,se[t.dataset.tr]))});
addEventListener("keydown",e=>{if(e.key!=="Escape")return;const tr=document.getElementById("nxtr");tr&&tr.classList.contains("on")||nxFoX()&&(e.preventDefault(),e.stopImmediatePropagation())},!0)}
const top=te.slice(0,3);p.innerHTML=`<div class="card"><button class="x" type="button" aria-label="Close">✕</button><div class="top"><div class="av"><img src="${NXFO.img}" alt="Mandy" width="334" height="503"></div><div class="id"><span class="kk">SIGNALS · FOMO</span><h2>MANDY ON FOMO</h2><p class="hn">${L&&NXFO.h?_(NXFO.h):"COMING SOON"}</p><p class="ds">Mandy posts NEXORA's strongest token signals on FOMO: the token, the smart wallets behind it and the score. Follow her there to catch every new call.</p><div class="cta">${L?`<a class="nxfo-b go" href="${_(NXFO.u)}" target="_blank" rel="noopener noreferrer">OPEN MANDY'S FOMO ↗</a>`:`<span class="nxfo-b off" aria-disabled="true">PROFILE COMING SOON</span>`}<a class="nxfo-b" href="https://fomo.family" target="_blank" rel="noopener noreferrer">WHAT IS FOMO? ↗</a></div></div>${L&&NXFO.qr?`<figure class="qr">${NXFO.qr}<figcaption>SCAN TO FOLLOW ON YOUR PHONE</figcaption></figure>`:""}</div><div class="sig"><h3><span>TODAY ON NEXORA</span><em>SNAPSHOT · NOT A FOMO POST</em></h3>${top.map((t,i)=>`<div class="row"><span class="rk">#${i+1}</span><b class="sy">${_(t.sym)}</b><span class="sc">${t.s.toFixed(1)}</span><span class="sg">${_(t.sig)}</span><span class="wc"><b>${t.e.length}</b> <span>${t.e.length===1?"SMART WALLET":"SMART WALLETS"}</span></span><span class="ac"><button class="nxfo-b" type="button" data-map="${t.id}">MAP ›</button>${t.full?`<button class="nxfo-b tr" type="button" data-tr="${t.id}" aria-haspopup="dialog">TRADE ▾</button>`:""}</span></div>`).join("")}</div><p class="ft">Signals are not financial advice. FOMO is a third-party app (fomo.family).</p></div>`;
p.removeAttribute("aria-hidden");p.classList.add("on");const f=p.querySelector(".nxfo-b.go")||p.querySelector(".x");f&&f.focus({preventScroll:!0})}
(function nxFoH(){const h=()=>{location.hash==="#fomo"&&setTimeout(nxFomo,document.readyState==="complete"?0:900)};h();addEventListener("hashchange",h)})();
'''.replace('\n', '')


def logo_path():
    """Logo do FOMO em WebP (gerada por `python3 scripts/fomo.py --logo`): assets/fomo/sym.<hash>.webp."""
    d = os.path.join(ROOT, 'assets', 'fomo')
    fs = sorted(f for f in os.listdir(d) if re.fullmatch(r'sym\.[0-9a-f]{8}\.webp', f)) if os.path.isdir(d) else []
    if not fs:
        raise SystemExit('fomo: logo do FOMO ausente (rode: python3 scripts/fomo.py --logo)')
    return 'assets/fomo/' + fs[-1]


def make_logo():
    """Símbolo oficial do FOMO (scripts/brand/fomo_symbol.png, do favicon de fomo.family) → WebP 192 px, nome com hash."""
    from PIL import Image
    import io
    im = Image.open(os.path.join(BRAND, 'fomo_symbol.png')).convert('RGB').resize((192, 192), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=92, method=6); data = b.getvalue()
    d = os.path.join(ROOT, 'assets', 'fomo'); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.startswith('sym.'):
            os.remove(os.path.join(d, f))
    name = f'sym.{hashlib.sha1(data).hexdigest()[:8]}.webp'
    open(os.path.join(d, name), 'wb').write(data)
    print('fomo: logo', 'assets/fomo/' + name, len(data), 'bytes')


def wordmark():
    """Nome "fomo" (SVG oficial do topo de fomo.family), embutido no botão."""
    s = open(os.path.join(BRAND, 'fomo_wordmark.svg'), encoding='utf-8').read().strip()
    assert s.startswith('<svg') and '<script' not in s.lower() and 'on' not in re.findall(r'\s(on)\w+=', s)
    return s.replace('<svg ', '<svg aria-hidden="true" focusable="false" ', 1)


def card_cfg(html):
    """Dados do cartão novo: falas com a voz de cada idioma (data/voice_lines.json, chave 'fo'), poses, logo."""
    import fomo_lines as LN
    from mandy_tts import vk
    imgs = {}
    for m in re.finditer(r'assets/mt/b(\d\d)\.[0-9a-f]+\.(webp|avif)', html):
        imgs.setdefault(m.group(2), {})[int(m.group(1))] = m.group(0)
    if not imgs.get('webp') or len(imgs['webp']) != 18:
        raise SystemExit('fomo: imagens do busto da Mandy (assets/mt/bNN) não encontradas no site')
    B = {k: [v.get(j, '') for j in range(18)] for k, v in imgs.items()}
    B.setdefault('avif', [''] * 18)
    man = json.load(open(os.path.join(ROOT, 'data', 'voice_lines.json')))
    L, miss = {}, []
    for lang in LN.LANGS:
        files = man.get(lang, {}).get('fo', {})

        def item(ln):
            f = files.get(vk(ln[lang]))
            if not (f and os.path.exists(os.path.join(ROOT, f))):
                miss.append((lang, ln[lang][:40])); f = ''
            return [ln[lang], f, ln['p']]
        L[lang] = {'lines': [item(ln) for ln in LN.LINES], 'ui': LN.UI[lang]}
    if miss:
        print(f'fomo: {len(miss)} falas sem gravação (rode scripts/mandy_tts.py en|pt): {miss[:2]}')
    return {'u': FOMO_URL, 'h': FOMO_HANDLE, 'sym': logo_path(), 'wm': wordmark(),
            'qr': qr_svg(FOMO_URL) if FOMO_URL else '', 'B': B, 'L': L}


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

    trade_on = features.on('trade')
    if features.on('fomo_mandy'):   # cartão novo: a Mandy falando na bolinha + botão grande do FOMO (scripts/fomo_card.js)
        cfg = card_cfg(html)
        once('</style>', CSS.split('#nxfo .top{')[0] + CSS2 + '</style>')
        js = open(os.path.join(ROOT, 'scripts', 'fomo_card.js'), encoding='utf-8').read()
        js = js.split('*/', 1)[1] if js.startswith('/*') else js   # o cabeçalho fica só no arquivo-fonte
    else:
        img = re.search(r'assets/mandy-s\.[0-9a-f]+\.webp', html)
        cfg = {'u': FOMO_URL, 'h': FOMO_HANDLE, 'img': img.group(0) if img else '', 'qr': qr_svg(FOMO_URL) if FOMO_URL else ''}
        once('</style>', CSS + '</style>')
        js = JS
    if not trade_on and not features.on('fomo_mandy'):   # sem o 'trade' (scripts/features.py): o cartão não mostra TRADE
        tb = '${t.full?`<button class="nxfo-b tr" type="button" data-tr="${t.id}" aria-haspopup="dialog">TRADE ▾</button>`:""}'
        assert js.count(tb) == 1 and js.count('nxTrade(t,se[t.dataset.tr])') == 1
        js = js.replace(tb, '').replace('nxTrade(t,se[t.dataset.tr])', '0')
    if not trade_on:   # o nxOvl (o terminal não captura as teclas com o cartão por cima) vem do trade.py; sem ele, fica aqui
        js += 'function nxOvl(){const b=document.getElementById("nxfo");return!!(b&&b.classList.contains("on"))}'
        once('if(E.open){if(t.stopImmediatePropagation(),"Escape"===t.key)', 'if(E.open&&!nxOvl()){if(t.stopImmediatePropagation(),"Escape"===t.key)')
    once('function P(e,t,n=!0,a){', MARK + 'const NXFO=' + json.dumps(cfg, ensure_ascii=False, separators=(',', ':')) + ';' + js + 'function P(e,t,n=!0,a){')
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


if __name__ == '__main__':
    import sys
    if '--logo' in sys.argv:
        make_logo()
    else:
        print(__doc__)
