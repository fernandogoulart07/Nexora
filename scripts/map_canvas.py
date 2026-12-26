"""O mapa de bolhas da página pintado num canvas (26/12/2026).

Pedido do dono: "Otimização do mapa de bolhas, eles tem que ter um esquema de só ser renderizado quando são vistos pois estão
travando muito, ou então renderizar uma vez ao abrir o site e ficarem pré renderizados, aprimore isso e deixe tudo mais fluido
e bonito, com regras de design".

O mapa era um SVG de ~3.100 elementos que o navegador recalculava e repintava inteiro a cada movimento. Agora quem pinta é um
canvas (scripts/map_canvas.js): cada esfera e cada nome são desenhados uma vez e reaproveitados, só o que está à vista é
copiado em cada quadro e nada é desenhado com o mapa fora da tela. O SVG continua na página, invisível, recebendo o mouse e o
toque: cliques, zoom, arrasto, teclado e os destaques do Roadmap são os mesmos de antes.

Chave `mapa_canvas` (precisa da `bolhas_novas`). Desligada, a página sai idêntica à de antes.
"""
import os

import features

HERE = os.path.dirname(os.path.abspath(__file__))
MARK = '/*nx-cv*/'


def js_source() -> str:
    """lê o map_canvas.js e tira os comentários de linha inteira e a indentação (o código continua legível no .js)"""
    out = []
    for ln in open(os.path.join(HERE, 'map_canvas.js'), encoding='utf-8').read().splitlines():
        s = ln.strip()
        if not s or s.startswith('//'):
            continue
        out.append(s)
    js = '\n'.join(out)
    if '</script' in js.lower():
        raise SystemExit('map_canvas: o JS não pode conter </script>')
    return js


def css_source() -> str:
    css = open(os.path.join(HERE, 'map_canvas.css'), encoding='utf-8').read()
    return ' '.join(ln.strip() for ln in css.splitlines() if ln.strip())


def apply(html: str) -> str:
    if MARK in html:
        return html

    def once(old, new):
        nonlocal html
        n = html.count(old)
        if n != 1:
            raise SystemExit(f'map_canvas: ponto de inserção inválido ({n}x): {old[:80]}')
        html = html.replace(old, new)

    def any_of(*pairs):
        nonlocal html
        html = features.once_any(html, list(pairs), 'map_canvas')

    once('</head>', '<style id="nxcv-css">' + css_source() + '</style></head>')
    once('function R(){const e=ut.view,t=ut.id,n=500,a=280;', js_source() + '\nfunction R(){const e=ut.view,t=ut.id,n=500,a=280;')
    # começa quando as bolhas já existem, logo antes do laço do mapa
    once('et=Object.values(je),requestAnimationFrame(function e(t){', 'et=Object.values(je),nxCvInit(),requestAnimationFrame(function e(t){')

    # O LAÇO DO MAPA: com o canvas ligado, o SVG só recebe o que o mouse precisa (o lugar de cada bolha quando ela anda de
    # verdade); o que era só para os olhos não é mais escrito nele (opacidade, anel girando, linhas, rótulos das linhas)
    once('e.g.setAttribute("transform",`translate(${e.rx.toFixed(1)},${e.ry.toFixed(1)}) scale(${e.s.toFixed(3)})`);',
         'if(NXCV.on){nxCvNode(e);continue}'
         'e.g.setAttribute("transform",`translate(${e.rx.toFixed(1)},${e.ry.toFixed(1)}) scale(${e.s.toFixed(3)})`);')
    once('if(e.hid&&(e.g.style.display="",e.hid=0),!i)continue;const n=je[e.e.w]',
         'if(e.hid&&(e.g.style.display="",e.hid=0),!i||NXCV.on)continue;const n=je[e.e.w]')
    once('Qe.forEach(e=>{if(e.o+=(1-e.o)*a*.7,o=Math.max(o,40*(1-e.o)),!i)return;',
         'Qe.forEach(e=>{if(e.o+=(1-e.o)*a*.7,o=Math.max(o,40*(1-e.o)),!i||NXCV.on)return;')
    # no fim de cada quadro do laço, o canvas pede o dele (antes do `tt=`: o perf_pc.py remenda o trecho que vem depois)
    any_of(('tt=o<.3&&!nt&&!NXPH.on,', 'nxCvFrame(t,i,o<.3&&!nt&&!NXPH.on),tt=o<.3&&!nt&&!NXPH.on,'),
           ('tt=o<.3&&!nt,', 'nxCvFrame(t,i,o<.3&&!nt),tt=o<.3&&!nt,'))

    # ZOOM E ARRASTO: o canvas pinta no próximo quadro. O SVG continua recebendo o zoom a cada passo (ele não é mais pintado,
    # então isso custa pouco, e o mouse sempre acerta o que está desenhado)
    once('g.setAttribute("viewBox",NXvb.map(v=>+v.toFixed(1)).join(" "));',
         'NXCV.on&&nxCvVB();g.setAttribute("viewBox",NXvb.map(v=>+v.toFixed(1)).join(" "));')
    # o número do zoom ("2.3×") só é escrito quando muda (antes, a cada passo)
    once('zl&&(zl.textContent=(1e3/NXvb[2]).toFixed(1)+"×");',
         'if(zl){const s=(1e3/NXvb[2]).toFixed(1)+"×";zl.textContent!==s&&(zl.textContent=s)}')

    # NOMES E DESTAQUE: quem arruma e desenha os nomes, o nome sob o mouse e o destaque é o canvas
    once('function nxLbZ(g){', 'function nxLbZ(g){if(NXCV.on)return nxCvZoom();')
    once('function nxLbPlace(){', 'function nxLbPlace(){if(NXCV.on)return nxCvLb();')
    once('function nxHov(id){', 'function nxHov(id){if(NXCV.on)return nxCvHov(id);')
    any_of(('function C(e){nxHov(e);nxPhyHov(e);const t=X("#g");', 'function C(e){nxHov(e);nxPhyHov(e);if(NXCV.on)return nxCvHl(e);const t=X("#g");'),
           ('function C(e){nxHov(e);const t=X("#g");', 'function C(e){nxHov(e);if(NXCV.on)return nxCvHl(e);const t=X("#g");'))

    # as bolhas do SVG não são mais pintadas (visibility:hidden): para continuarem sentindo o mouse, pointer-events "all"
    once('e.g.style.pointerEvents=e.to>0?"auto":"none"', 'e.g.style.pointerEvents=e.to>0?NXCV.on?"all":"auto":"none"')
    # o mapinha do canto: o quadro do que está à vista e os pontos vão para um canvas pequeno (nada no SVG dele a cada passo)
    once('const r=n.querySelector(".vr");r.setAttribute("x",NXvb[0].toFixed(1));',
         'if(NXCV.on)return void nxCvNav(n);const r=n.querySelector(".vr");r.setAttribute("x",NXvb[0].toFixed(1));')
    # o cartão que segue o mouse anda por `translate` (camada própria): não refaz layout nem pintura a cada movimento
    once('t.style.left=n+"px",t.style.top=a+"px"}', 'NXCV.on?nxCvTip(t,n,a):(t.style.left=n+"px",t.style.top=a+"px")}')
    # arrastar uma bolha (física): a posição do mouse sai do zoom de agora, sem pedir a matriz do SVG (que força um layout)
    if 'const pt=e=>{const m=g.getScreenCTM();' in html:
        once('const pt=e=>{const m=g.getScreenCTM();', 'const pt=e=>{if(NXCV.on)return nxCvPt(e.clientX,e.clientY);const m=g.getScreenCTM();')
    return html
