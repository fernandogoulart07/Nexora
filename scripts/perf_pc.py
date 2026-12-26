"""Computador leve (21/12/2026).

Pedido do dono: "o site está extremamente pesado no computador, comece a otimizar o site".
Medido (Chromium sem placa de vídeo, 1440×900, página parada): o código do site gastava ~0,4 s de CPU a cada 5 s, mas o
navegador inteiro ~6,5 s (mais de um núcleo), quase tudo recompondo a tela a cada quadro. Duas causas:
  1. as telas de carregamento do idioma (#nxlhud) e da NEXORA FM (#nxfmhud) ficam na página
     com opacidade 0 e um desfoque de fundo (backdrop-filter) do tamanho da tela; invisíveis, o navegador refazia o
     desfoque da tela inteira em todo quadro (~88% do custo de cada quadro). Agora ficam escondidas (visibility) quando
     não estão abertas, e o grão do fundo (1% de opacidade com o fundo PALCO, uma camada da tela inteira) sai;
  2. as animações CSS infinitas pediam um quadro novo a cada atualização da tela (60 a 144 por segundo):
     scripts/perf_pc.js as avança a ~15 quadros por segundo, nos mesmos quadros das TVs e do balanço das bolhas;
  3. com a página parada por 20 s (ou a janela fora de foco), TVs, balanço e animações descem para ~5 quadros por segundo;
  4. com uma janela por cima da página inteira (terminal, mapa do dev, fila do scan, premium, FOMO, carteira), a página de
     baixo fica parada (o desfoque da janela era refeito a cada mudança embaixo); com o terminal aberto (97,5% opaco), o
     desfoque dele sai e a página de baixo fica escondida; o fundo animado do terminal desenha a 30 qps com a Mandy
     falando e a 15 parado (antes, a tela inteira a cada quadro); no LITE as janelas grandes ficam sem o desfoque.
  5. BETA 1.1 (21/12/2026): os laços da página (TVs, bolhas, parallax) pediam um quadro vazio a cada atualização da tela
     mesmo sem nada para desenhar; agora, com a página parada, pedem um a cada 66 ms (também no celular, dentro do limite
     de 30 qps do perf.py); a página não anima embaixo da intro; a reverberação da música é calculada sem travar a entrada.
  6. Notebook (22/12/2026, o dono: "o site está extremamente pesado no meu notebook"): a checagem de quadros do próprio
     site (w()) nunca era chamada, então todo computador ficava no HIGH, e a escolha do botão EFEITOS se perdia na visita
     seguinte. Agora a escolha do botão fica guardada (nx_fx); sem placa de vídeo (WebGL recusa failIfMajorPerformanceCaveat)
     o site já abre no LITE; no HIGH, janelas de 2 s de quadros durante o uso (mouse, roda, rolagem): duas janelas com a
     maioria dos quadros atrasados (abaixo de ~40 por segundo) passam para o LITE sozinhas, com um aviso curto ao lado do
     botão, lembrado por 7 dias (nx_fxa). As bolhas que se mexem (mouse em cima, física, troca de vista) eram desenhadas a
     cada atualização da tela (até 144 por segundo): agora ~30 (arrastar uma bolha, ~60; LITE, 20), e o fluxo das ligações
     nas galáxias de carteira e de token ~30 (antes metade da taxa da tela: 72 num monitor de 144 Hz; LITE, 15). A rolagem
     move o fundo no máximo ~60 vezes por segundo. No LITE o fundo não segue o mouse, a Mandy não respira e o descanso
     começa em 8 s. Os dois painéis grandes de vidro (o do mapa e o das seções embaixo) refaziam o desfoque do fundo a cada
     quadro em que algo mudava embaixo ou dentro deles (balanço das bolhas, parallax, rolagem): ~40% do processador sem placa
     de vídeo com a página parada; o desfoque quase não aparece sobre o fundo escuro (comparado lado a lado), e no lugar
     fica uma cor um pouco mais opaca com a mesma linha de luz no topo, também no HIGH.
Chave 'computador_leve' em features.py.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = '/*nx-pc*/'

# the loading screens: hidden (not only transparent) while closed; the fade-out still plays (visibility waits for it)
CSS = ('#nxlhud:not(.on),#nxfmhud:not(.on){visibility:hidden;transition:opacity .2s,visibility 0s .2s}'
       '#nxlhud.on,#nxfmhud.on{visibility:visible}'
       # the grain is 1% opaque with the PALCO background: a full-screen layer nobody sees
       'html.nxbg #grain{display:none!important}'
       # the terminal is 97.5% opaque: its blur of the page behind does not show, and the page behind it is hidden
       'html.mt-on #mt{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}'
       'html.mt-on #app{visibility:hidden}'
       # the page behind the opening screen is transparent but was laid out and layered at every frame of the intro
       'html.intro-on #app{visibility:hidden}'
       # LITE (the site goes there by itself on a slow machine): the big windows lose the blur of the page behind them
       # and get a little darker instead (without a graphics card the blur of the whole screen was redone at every frame)
       'html.lite .nxdv-bg,html.lite .nxpr-bg,html.lite #nxsc,html.lite #nxfo{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}'
       'html.lite .nxdv-bg{background:radial-gradient(ellipse at 50% 40%,rgba(20,30,90,.72),rgba(2,3,10,.93))}'
       'html.lite .nxpr-bg{background:radial-gradient(ellipse at 50% 38%,rgba(60,44,10,.62),rgba(2,3,10,.94))}'
       'html.lite #nxsc{background:radial-gradient(ellipse at 50% 35%,rgba(20,30,90,.72),rgba(2,3,10,.94))}'
       'html.lite #nxfo{background:rgba(2,3,10,.86)}'
       # small glass pieces (top buttons, side TVs, zoom buttons, the tooltip, the map buttons): each blur is a separate
       # pass that is redone whenever anything moves behind it (parallax, scrolling), and over the dark background the blur
       # does not show; the big panels keep their glass
       '.tbtn,.tv,button.z,#tip,#nxgal button,#nxgal a,#nxtm .tm-b{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}'
       # 22/12: the two big glass panels (the map and the sections below it, ~850 × 2.000 px) blurred the page behind them
       # again at every frame in which anything under or inside them changed (the bubbles' sway, the parallax, scrolling):
       # without a graphics card ~40% of the processor with the page still. The blur barely shows over the dark background
       # (compared side by side): a slightly more opaque tint with the same top light line replaces it, in HIGH too
       'html .frame{-webkit-backdrop-filter:none;backdrop-filter:none;background:linear-gradient(90deg,transparent,rgba(150,170,255,.34) 50%,transparent) top/100% 1px no-repeat,'
       'linear-gradient(180deg,rgba(15,20,45,.82),rgba(9,12,28,.8) 36%,rgba(6,9,22,.84))}'
       # 22/12: LITE also stops Mandy's breathing; the note when the site switched to LITE by itself
       'html.lite #mandy .m-in{animation-play-state:paused}'
       '#nxfxn{position:fixed;right:18px;bottom:46px;z-index:9400;max-width:300px;padding:9px 12px;font:500 11px/1.45 var(--f2,monospace);'
       'letter-spacing:.04em;color:#dfe6ff;background:rgba(8,11,24,.95);border:1px solid rgba(143,163,255,.38);border-radius:2px;'
       'box-shadow:0 10px 30px rgba(0,0,0,.5);opacity:0;transform:translateY(6px);transition:opacity .4s,transform .4s;pointer-events:none}'
       '#nxfxn.on{opacity:1;transform:none}'
       '@media (max-width:860px){#nxfxn{left:12px;right:12px;bottom:12px;max-width:none}}')



def _cur(size, stroke, dot):
    c = size / 2
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{size}' height='{size}'>"
           f"<circle cx='{c:g}' cy='{c:g}' r='{c - 1.5:g}' fill='none' stroke='%23060a18' stroke-opacity='.45' stroke-width='2.5'/>"
           f"<circle cx='{c:g}' cy='{c:g}' r='{c - 1.5:g}' fill='none' stroke='{stroke}' stroke-width='1.2'/>"
           f"<circle cx='{c:g}' cy='{c:g}' r='{dot + 2:g}' fill='%234f6dff' fill-opacity='.45'/>"
           f"<circle cx='{c:g}' cy='{c:g}' r='{dot:g}' fill='white'/></svg>")
    svg = svg.replace('<', '%3C').replace('>', '%3E')
    return f'url("data:image/svg+xml,{svg}") {c:g} {c:g}'


# The site drew its own cursor as an element that followed the mouse: every movement recomposed the page (~25% of the cost
# with the mouse moving) and, when the page was late, the cursor was late too. The same ring and dot are now a real cursor,
# drawn by the system. Browsers that refuse an SVG cursor show the normal arrow / hand.
CURSOR = ('#cur{display:none!important}'
          'body.cc,body.cc *{cursor:' + _cur(20, 'rgb(230,236,255)', 1.6) + ',auto!important}'
          'body.cc :where(button,input,[data-open],.node,[data-nav],[data-mt],a[href]),'
          'body.cc :where(button,input,[data-open],.node,[data-nav],[data-mt],a[href]) *{cursor:' + _cur(32, 'white', 7) + ',pointer!important}')
# LITE: the side TVs are flat (each tilted one is a 3D layer with its own drawing pass)
FLAT = ('html.lite .tv,html.lite .tv:nth-child(2n){transform:none}'
        # LITE: the background stays still (it was a layer larger than the screen under everything)
        'html.lite #P1,html.lite #P2,html.lite #P3{transform:none!important;will-change:auto!important}'
        # the names on the map have a visibility of their own and were still drawn, faintly, behind the terminal
        'html.mt-on #app .fig *{visibility:hidden!important}')

HUDS = ('#nxlhud{', '#nxfmhud{')


def apply(html: str) -> str:
    if MARK in html:
        raise SystemExit('perf_pc: o módulo já foi aplicado nesta página')
    # the FM screen only exists with its switch on; the language one always does
    if HUDS[0] not in html:
        raise SystemExit('perf_pc: tela de carregamento do idioma (#nxlhud) não encontrada (conferir o nome e a classe .on)')
    if html.count('</head>') != 1:
        raise SystemExit('perf_pc: </head> não encontrado ou repetido')
    js = (HERE / 'perf_pc.js').read_text(encoding='utf-8')
    if '</script>' in js:
        raise SystemExit('perf_pc: fonte com fechamento de tag')
    # the side TVs and the bubbles' sway (perf.py) follow the resting rate too
    for old, new in (('nxFr("tv","lite"===Ie.tier?132:66)', 'nxFr("tv",nxAmb("lite"===Ie.tier?132:66))'),
                     ('nxFr("g",132)', 'nxFr("g",nxAmb(132))'),
                     # nxSt: 1 = overview with nothing moving (or the map off screen): the loops may wait for the next window
                     ('if(Ze=t,!Je||document.hidden', 'if(Ze=t,self.nxSt=1,!Je||document.hidden'),
                     # (without the bubbles' physics, chave fisica_bolhas, the loop has no NXPH.on)
                     ('tt=o<.3&&!nt&&!NXPH.on,requestAnimationFrame(e)', 'tt=o<.3&&!nt&&!NXPH.on,self.nxSt=tt&&s?1:0,requestAnimationFrame(e)')
                     if 'tt=o<.3&&!nt&&!NXPH.on,requestAnimationFrame(e)' in html else
                     ('tt=o<.3&&!nt,requestAnimationFrame(e)', 'tt=o<.3&&!nt,self.nxSt=tt&&s?1:0,requestAnimationFrame(e)'),
                     # phone cap (perf.py): one of the page's loops alone may wait longer than the 28 ms of the cap
                     ('let q=new Map,id=0,tm=null;const flush=ts=>{', 'let q=new Map,id=0,tm=null,ta=0;const go=at=>{if(tm){if(ta<=at)return;clearTimeout(tm)}ta=at;tm=setTimeout(()=>{tm=null;raf(flush)},Math.max(0,at-performance.now()))};self.nxCapNow=()=>{q.size&&go(performance.now()+1)};const flush=ts=>{'),
                     ('q.set(i,cb);tm||(tm=setTimeout(()=>{tm=null;raf(flush)},28));return i', 'q.set(i,cb);const n=performance.now(),w=self.nxWin?nxWin(cb):0;go(w?n+w-n%w+1:n+28);return i'),
                     # 22/12: the effects level is reachable from perf_pc.js (saved choice, no graphics card, late frames)
                     ('const Ie={tier:"high",auto:!0};function g(e,t){Ie.tier=e,t&&(Ie.auto=!1),',
                      'const Ie={tier:"high",auto:!0};self.nxIe=Ie;self.nxTier=(e,t)=>g(e,t);function g(e,t){Ie.tier=e,t&&(Ie.auto=!1,self.nxFxSave&&nxFxSave(e)),'),
                     # the FX button: AUTO -> HIGH -> LITE, and the label says when the level was picked by itself
                     ('n.textContent="FX · "+("lite"===e?"LITE":"HIGH")', 'n.textContent="FX · "+(Ie.auto?"AUTO · ":"")+("lite"===e?"LITE":"HIGH")'),
                     ('()=>g("lite"===Ie.tier?"high":"lite",!0)', '()=>self.nxFxNext?nxFxNext():g("lite"===Ie.tier?"high":"lite",!0)'),
                     # the site's cursor is now a real mouse cursor (CURSOR below): nothing to move on the page
                     ('yt.style.transform=`translate(${e.clientX}px,${e.clientY}px)`,yt.classList.toggle("hov",!!e.target.closest("button,input,[data-open],.node,[data-nav],[data-mt]"))', '0'),
                     # the site's own check, 3 s right after the intro, goes through the same place (perf_pc.js)
                     ('e>20&&t/e>.4&&g("lite")', 'e>20&&t/e>.4&&(self.nxFxStart?nxFxStart():g("lite"))'),
                     # bubbles moving: ~30 per second (dragging one ~60, LITE 20); links flowing in the wallet and token
                     # galaxies: ~30 (LITE 15) instead of every other refresh of the screen
                     ('i=!(tt&&(s?!nxFr("g",nxAmb(132)):1&++at))',
                      'i=tt?!(s?!nxFr("g",nxAmb(132)):!nxFr("gf",nxAmb("lite"===Ie.tier?66:33))):nxFr("gm",typeof NXPH!=="undefined"&&NXPH.dg?16:"lite"===Ie.tier?50:33)'),
                     # the music's reverb (3 s of noise, two channels) was computed with a power per sample
                     ('t[e]=(2*Math.random()-1)*(1-e/s)**3', '{const q=1-e/s;t[e]=(2*Math.random()-1)*q*q*q}'),
                     # the terminal's background canvas (stars, ring, voice wave) redrew the whole screen at every frame:
                     # 30 per second while Mandy speaks, thinks or listens (or right after a message), 15 when it is still
                     ('"lite"===Ie.tier&&++B%2||Ct(e/1e3)', 'nxFr("mtc",E.spk||x||Oe.listening||performance.now()<k||e/1e3-$<2.4||e/1e3-D<1.2?33:"lite"===Ie.tier?132:66)&&Ct(e/1e3)'),
                     # parallax: the page behind a window stays still (it lerps to the mouse when the window closes)
                     ('if(!j&&!Tt&&!document.hidden&&(Math.abs(t)>5e-4', 'if(!j&&!Tt&&!document.hidden&&!nxCov()&&(Math.abs(t)>5e-4'),
                     # parallax following the mouse moved the whole background at every screen refresh (up to 144 times
                     # per second on fast screens), and every glass panel was blurred again each time: ~30 per second now,
                     # with the same easing per second (nxPx); scrolling keeps the full rate
                     ('(Math.abs(t)>5e-4||Math.abs(n)>5e-4||a!==vt)){gt+=.07*t,wt+=.07*n,', '(Math.abs(t)>5e-4||Math.abs(n)>5e-4||a!==vt)&&(nxPx.k=nxPx(a!==vt))){gt+=nxPx.k*t,wt+=nxPx.k*n,')):
        if html.count(old) != 1:
            raise SystemExit(f'perf_pc: trecho do perf.py não encontrado ou repetido: {old}')
        html = html.replace(old, new)
    # in the <head>: nxAmb must exist before the site's loops start
    return html.replace('</head>', f'<style>{MARK}{CSS}{CURSOR}{FLAT}</style><script>{js}</script></head>', 1)
