"""Mapa de bolhas DENTRO do terminal da Mandy (pedido do dono, 10/12/2026: "ao invés de ser redirecionado para a página
das bolhas, as bolhas fossem redesenhadas no terminal, para uma experiência mais fluida").

- Os botões "OPEN $X MAP ›" / "OPEN 0x… IN GRAPH ›" das respostas abrem o mapa no próprio terminal (antes fechavam o
  terminal e levavam à galáxia da página inicial; isso continua no botão "FULL GRAPH ↗" do mapa).
- A Mandy não some: o busto dela encolhe e vira um retrato redondo no canto do mapa (continua falando e mexendo a boca),
  com um anel que pulsa quando ela fala. No celular, o retrato fica embaixo, com a última resposta dela ao lado.
- Vistas: TOP CARTEIRAS (as 50 bolhas pelo score) → carteira (tokens dela + outras carteiras nos mesmos tokens) → token
  (carteiras nele + o que mais elas seguram; token segurado por 2+ delas ganha nome e "×N").
- Clicar numa bolha: ela desliza para o centro, o que sai some, o que entra nasce do centro, e a Mandy responde sobre
  ela (a pergunta é enviada ao chat: "wallet 3"/"carteira 3" ou "$GM"). Toda resposta da Mandy sobre um token/carteira
  também move o mapa; perguntar "mapa", "bolhas", "bubble map"… abre o mapa.
- Trilha (TOP CARTEIRAS › 0x… › $GM), VOLTAR, ✕ e Esc (fecha só o mapa). Textos em inglês e português.
- Desenho em canvas, ligado só com o mapa aberto (no modo lite: metade dos quadros, sem brilho nem partículas).

Código JS legível em scripts/mandy_map.js. Aplicado pelo scripts/build_site.py (depois da NEXORA CABALS). Idempotente.
"""
import os
import re

MARK = '/*nx-tmap*/'
HERE = os.path.dirname(os.path.abspath(__file__))

CSS = (MARK +
       '#mt .mt-bust{transform-origin:50% 20%;clip-path:circle(160% at 50% 20%);'
       'transition:transform .95s cubic-bezier(.2,.7,.2,1),clip-path .95s cubic-bezier(.2,.7,.2,1)}'
       '#mt.nxm .mt-bust{z-index:5;transform:translateX(-50%) translate(var(--tmx,0px),var(--tmy,0px)) scale(var(--tmk,1));'
       'clip-path:circle(calc(var(--bh) * .2) at 50% 20%)}'
       '#mt.nxm .mt-glow{opacity:0!important;transition:opacity .5s}'
       '#nxtm{position:absolute;z-index:2;opacity:0;transition:opacity .55s .12s;pointer-events:none;'
       'font:400 10px/1.4 var(--f2);letter-spacing:.14em;color:#c9d4ff}'
       '#nxtm.on{opacity:1;pointer-events:auto}#nxtm[hidden]{display:none}'
       '#nxtm .tm-cv{position:absolute;inset:0;width:100%;height:100%;touch-action:none;letter-spacing:0}#nxtm .tm-cv.hand{cursor:pointer}'
       '#nxtm .tm-cv.grab{cursor:grabbing}#nxtm .tm-zr{color:#ffe2bf}'
       '#nxtm .tm-top{position:absolute;left:calc(var(--rp,48px) * 2 + 34px);top:6px;right:260px}'
       '#nxtm .tm-cr{display:flex;flex-wrap:wrap;align-items:center;gap:2px 6px}'
       '#nxtm .tm-cr button{font:inherit;font-size:10px;letter-spacing:.14em;color:rgba(201,212,255,.62);background:none;border:0;'
       'padding:5px 2px;cursor:pointer;text-transform:uppercase}'
       '#nxtm .tm-cr button:hover,#nxtm .tm-cr button:focus-visible{color:#fff;outline:none}'
       '#nxtm .tm-cr button.on{color:#fff}#nxtm .tm-cr i{font-style:normal;color:rgba(143,163,255,.5)}'
       '#nxtm .tm-hint{margin:2px 0 0;font-size:9.5px;letter-spacing:.2em;color:rgba(255,216,172,.78);white-space:nowrap}'
       '#nxtm .tm-tools{position:absolute;right:0;top:6px;display:flex;gap:6px}'
       '#nxtm .tm-go{position:absolute;right:0;top:44px;display:flex;gap:6px}#nxtm .tm-go:empty{display:none}'
       '#nxtm .tm-go .tm-sq{width:34px;min-width:34px;height:32px}#nxtm .tm-go .tm-sq img{width:20px;height:20px}'
       '#nxtm .tm-b{font:inherit;font-size:10px;letter-spacing:.14em;color:#c9d4ff;background:rgba(10,14,40,.62);'
       'border:1px solid rgba(143,163,255,.42);padding:6px 10px;border-radius:2px;cursor:pointer;line-height:1.2;'
       '-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}'
       '#nxtm .tm-b:hover,#nxtm .tm-b:focus-visible{background:rgba(79,109,255,.3);color:#fff;outline:none}'
       '#nxtm .tm-b[disabled]{opacity:.35;cursor:default}'
       '#nxtm .tm-tip{position:absolute;min-width:170px;max-width:240px;padding:10px 12px;background:rgba(6,9,22,.93);'
       'border:1px solid rgba(143,163,255,.42);border-radius:2px;box-shadow:0 10px 30px rgba(0,0,0,.5);pointer-events:none;z-index:3}'
       '#nxtm .tm-tip b{display:block;font:500 15px/1.2 var(--f1);letter-spacing:.06em;color:#fff;margin-bottom:5px}'
       '#nxtm .tm-tip span{display:block;font-size:9.5px;line-height:1.55;color:rgba(201,212,255,.88)}'
       '#nxtm .tm-tip em{display:block;margin-top:6px;font-style:normal;font-size:9px;color:rgba(255,216,172,.88)}'
       '#nxtm .tm-leg{position:absolute;left:0;right:0;bottom:2px;text-align:center;font-size:9px;letter-spacing:.12em;'
       'color:rgba(160,175,215,.58);padding:0 6%;line-height:1.6;max-height:3.2em;overflow:hidden}'
       '#nxtm .tm-leg .tm-dot{white-space:nowrap}'
       '#nxtm .tm-cap{display:none}'
       '#nxtm .tm-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}'
       '@media (max-width:859px){#nxtm{z-index:4;background:radial-gradient(120% 80% at 50% 40%,#0a1030 0%,#03050e 70%)}'
       '#mt.nxm{overflow:hidden}#mt.nxm .mt-left,#mt.nxm .mt-right{visibility:hidden}'
       '#nxtm .tm-top{left:12px;right:auto;max-width:58%}#nxtm .tm-hint{display:none}#nxtm .tm-tools{right:10px}''#nxtm .tm-go{right:10px;top:46px}'
       '#nxtm .tm-b{padding:6px 9px}#nxtm .tm-leg{display:none}'
       '#nxtm .tm-cap{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;position:absolute;'
       'left:calc(var(--rp,27px) * 2 + 32px);right:12px;bottom:12px;max-height:calc(var(--rp,27px) * 2 + 8px);overflow:hidden;'
       'font:300 14px/1.3 var(--f1);letter-spacing:.02em;color:#f2f5ff}}'
       # RADAR / TOP WALLETS tabs (scored wallets) and the colored moment legend
       '#nxtm .tm-tabs{display:inline-flex;gap:0;border:1px solid rgba(143,163,255,.42);border-radius:2px;overflow:hidden;margin-right:2px}'
       '#nxtm .tm-cr button.tm-tab{padding:6px 10px;color:rgba(201,212,255,.7);background:rgba(10,14,40,.62)}'
       '#nxtm .tm-cr button.tm-tab+button.tm-tab{border-left:1px solid rgba(143,163,255,.3)}'
       '#nxtm .tm-cr button.tm-tab.sel{color:#0b0f26;background:#ffd6a6}'
       '#nxtm .tm-leg .tm-dot{display:inline-flex;align-items:center;gap:5px;margin-right:12px;color:rgba(var(--c),.95)}'
       '#nxtm .tm-leg .tm-dot::before{content:"";width:7px;height:7px;border-radius:50%;background:rgb(var(--c));box-shadow:0 0 6px rgba(var(--c),.8)}'
       # BUBBLE MAP button on top of the terminal (always visible; opens and closes the map)
       '#mtmap{border-color:rgba(255,214,166,.7);color:#ffe2bf;background:rgba(255,190,120,.1);box-shadow:0 0 14px rgba(255,190,120,.18)}'
       '#mtmap:hover,#mtmap:focus-visible{background:rgba(255,190,120,.22);border-color:#ffd6a6}'
       '#mtmap[aria-pressed=true]{color:#0b0f26;background:#ffd6a6;border-color:#ffd6a6}'
       '#mtmap svg{width:16px;height:16px;flex:none}#mtmap .s2{display:none}'
       '@media (max-width:860px){#mtmap .s1{display:none}#mtmap .s2{display:inline}'
       # on phones the three pills must fit next to the MANDY title: tighter spacing, no shrinking
       '#mt .mt-act{gap:6px}#mt .mt-act .mt-pill{flex:none;letter-spacing:.12em;padding:0 9px;gap:6px}}'
       '@media (max-width:430px){#mtvo span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}'
       '@media (max-width:360px){#mtmap .s2{display:none}#mtmap{padding:0 8px}}'
       '@media (prefers-reduced-motion:reduce){#mt .mt-bust{transition:none}}')


def js_source() -> str:
    """lê o mandy_map.js e tira comentários de linha inteira e a indentação (o código continua legível no .js)."""
    out = []
    for ln in open(os.path.join(HERE, 'mandy_map.js'), encoding='utf-8').read().splitlines():
        s = ln.strip()
        if not s or (s.startswith('//') and not s.startswith('///')):
            continue
        out.append(s)
    js = '\n'.join(out)
    if '</script' in js.lower():
        raise SystemExit('mandy_map: o JS não pode conter </script>')
    return js


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        if html.count(old) != 1:
            raise SystemExit(f'mandy_map: ponto de inserção não encontrado/ambíguo: {old[:70]}')
        html = html.replace(old, new)

    once('</style>', CSS + '</style>')
    once('function P(e,t,n=!0,a){', js_source() + '\nfunction P(e,t,n=!0,a){')
    # fundo do terminal (anel e curvas) segue o retrato da Mandy com o mapa aberto; E.rl = recalcular posições
    once('G={x:e.left+.5*e.width,y:e.top+.36*e.height,R:.37*e.height,h:e.height}',
         'G=nxTMg(e)||{x:e.left+.5*e.width,y:e.top+.36*e.height,R:.37*e.height,h:e.height}')
    once('return E.say=function(e,t){', 'return E.rl=It,E.say=function(e,t){')
    # depois de cada resposta, o mapa acompanha a conversa
    once('Et(n),nxRender(e,n),', 'Et(n),nxRender(e,n),nxTMctx(e,n),')
    # Esc com o mapa aberto fecha só o mapa (o terminal captura todas as teclas antes de qualquer outro código)
    once('if(E.open){if(t.stopImmediatePropagation(),"Escape"===t.key)return t.preventDefault(),void E.hide();',
         'if(E.open){if(t.stopImmediatePropagation(),"Escape"===t.key)return t.preventDefault(),void(nxTMS&&nxTMS.on?nxTMclose():E.hide());')
    # botões das respostas: abrem o mapa no terminal (o "FULL GRAPH ↗" do mapa leva à galáxia da página)
    once('b.addEventListener("click",()=>nxOpen(x.k,x.id))', 'b.addEventListener("click",()=>nxTMopen(x.k,x.id))')
    once('l:"OPEN "+w.a+" ›"}));break;', 'l:"OPEN "+w.a+" ›"}));A.push({k:"o",id:"",l:"BUBBLE MAP ›"});break;')
    # botão BUBBLE MAP fixo no topo do terminal, ao lado do VOZ (pedido do dono, 18/12/2026: "o Bubble Map tem que ficar
    # muito de fácil acesso"); abre o mapa (no RADAR, com as carteiras pontuadas) e fecha de novo
    once('<div class="mt-act"><button id="mtvo"',
         '<div class="mt-act"><button id="mtmap" class="mt-pill" type="button" aria-pressed="false" title="Bubble map">'
         '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="8" cy="14" r="4.5"/>'
         '<circle cx="16.5" cy="8.5" r="3.5"/><circle cx="17" cy="17.5" r="2.2"/></svg>'
         '<span class="s1">BUBBLE MAP</span><span class="s2">MAP</span></button><button id="mtvo"')
    once('function P(e,t,n=!0,a){', 'document.addEventListener("click",e=>{const b=e.target.closest&&e.target.closest("#mtmap");'
         'b&&(e.preventDefault(),e.stopPropagation(),nxTMtoggle())},!0);function P(e,t,n=!0,a){')
    # com o mapa aberto, a curva do retrato até o painel da direita cortava o mapa inteiro
    once('const s=o.querySelector(".mt-h");if(s){', 'const s=!(nxTMS&&nxTMS.on)&&o.querySelector(".mt-h");if(s){')
    # sugestão "Bubble map" entre as perguntas prontas do terminal
    once('"Best wallet?","Top token?","How is the score built?","What\'s a smart wallet?","Latest signal"]',
         '"Best wallet?","Bubble map","Top token?","How is the score built?","Latest signal"]')
    return html


if __name__ == '__main__':
    import sys
    p = sys.argv[1]
    src = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(apply(src))
    print('ok', p)
