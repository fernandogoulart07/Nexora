"""Tela inicial: só o nome NEXORA e um START pequeno (26/12/2026, o dono: "tire o Beta e deixe só o nome Nexora e o start pequeno"). Desde 16/12/2026 ela dizia BETA 1.0 e depois BETA 1.1, bem grande.

- O toque em qualquer parte começa um dos quatro filmes da abertura (opening.py). Sem filme (menos movimento, economia de dados, erro, link direto), roda a entrada de antes, ~5,6 s: as letras somem e se
  formam de novo uma a uma, as partículas voam para o logo, a linha de luz passa embaixo e o site entra.
- Se a pessoa não tocar, o site abre sozinho em 7 s (16/12/2026, o dono: "se não clicar, o site abre sozinho").
- Chave `intro_beta` no features.py. Desligada, volta a intro antiga.
"""

CSS = ('#intro:not(.nxgo) #itxt{display:none!important}#ilogo.nxrs .ch{transition:none!important}#intro{cursor:pointer}'
       '#cti{position:absolute;left:0;right:0;top:calc(46% + clamp(84px,9.6vw,172px));padding:18px 0;z-index:4}#cti small{display:none}'
       '#cti .nxck{display:block;margin:0 auto;font:400 13px/1 var(--f2);font-style:normal;letter-spacing:.62em;padding-left:.62em;color:#dfe6ff;opacity:.8;animation:nxckP 2.4s ease-in-out infinite}'
       '#cti:hover .nxck{color:#fff}@keyframes nxckP{50%{opacity:.28}}'
       '@media (max-width:520px){#cti .nxck{font-size:11px}}'
       '@media (prefers-reduced-motion:reduce){#cti .nxck{animation:none}}')

HINT = '<em class="nxck">START</em>'

# se a pessoa não clicar, o site abre sozinho em 7 s
AUTO = ('<script>setTimeout(()=>{const c=document.querySelector("#cti");'
        'if(c&&getComputedStyle(c).display!=="none"&&document.documentElement.classList.contains("intro-on"))c.click()},7000)</script>')


def _one(s, a, b, who):
    if s.count(a) != 1:
        raise SystemExit(f'intro_beta: trecho não encontrado/ambíguo ({who})')
    return s.replace(a, b)


def apply(s):
    s = _one(s, '<button id="cti"><span>CLICK TO INITIALIZE</span><small>NEXORA // CINEMATIC BUILD 0.5</small></button>',
             '<button id="cti" aria-label="NEXORA: START">' + HINT + '</button>', 'botão')
    s = _one(s, '<div id="ilogo" aria-hidden="true">', '<div id="ilogo" class="on" aria-hidden="true">', 'logo')
    # ao clicar, o logo que já estava na tela é zerado sem transição, para a intro de antes formá-lo de novo, letra a letra
    s = _one(s, 'X("#cti").style.display="none",X("#skip").classList.add("show")',
             'X("#cti").style.display="none",(()=>{X("#intro").classList.add("nxgo");const L=X("#ilogo");L.classList.add("nxrs");L.classList.remove("on");'
             'void L.offsetWidth;L.classList.remove("nxrs")})(),X("#skip").classList.add("show")', 'clique')
    s = _one(s, '<span>NEXORA v0.5 · CINEMATIC BUILD</span>', '<span>NEXORA · BETA 1.1</span>', 'rodapé')
    s = _one(s, '</body>', AUTO + '</body>', 'fim da página')
    return s.replace('</head>', '<style id="nx-beta">' + CSS + '</style></head>', 1)
