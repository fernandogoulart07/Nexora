"""Tela inicial BETA 1.0 (16/12/2026, pedido do dono): "na primeira página a logo NEXORA, tira tudo que está escrito embaixo,
coloca bem grande BETA 1.0; assim que a pessoa clicar, o menu se inicia normalmente".

- A logo NEXORA já aparece na abertura (antes só aparecia depois do clique).
- Some "CLICK TO INITIALIZE", "NEXORA // CINEMATIC BUILD 0.5" e "AI WALLET INTELLIGENCE"; no lugar, BETA 1.0 grande, pulsando.
- Clique em qualquer parte: a intro segue como antes (sons, luz), mas entra no site em ~1,8 s (antes 5,6 s).
- Embaixo do BETA 1.0, um mouse clicando (no celular, um toque pulsando) dentro de um anel que se completa em 7 s; se a pessoa
  não clicar, o site abre sozinho quando o anel fecha (16/12/2026, o dono: "faltou algo que peça para clicar; se não clicar,
  o site abre sozinho").
- Chave `intro_beta` no features.py. Desligada, volta a intro antiga.
"""

CSS = ('#itxt{display:none!important}#intro{cursor:pointer}'
       '#cti{position:absolute;left:0;right:0;top:calc(46% + clamp(96px,10vw,176px));padding:16px 0;z-index:4}'
       '#cti span{font:500 clamp(30px,4.4vw,64px)/1 var(--f1);letter-spacing:.42em;padding-left:.42em;color:#e8ecf8;'
       'text-shadow:0 0 24px rgba(79,109,255,.45);animation:breathe2 2.6s ease-in-out infinite}#cti small{display:none}'
       '#cti .nxck{display:block;position:relative;width:46px;height:46px;margin:28px auto 0}'
       '#cti .nxck svg{position:absolute;inset:0;width:100%;height:100%}'
       '#cti .nxck .r{transform:rotate(-90deg)}#cti .nxck .r circle{fill:none;stroke-width:1.6}'
       '#cti .nxck .r .bg{stroke:rgba(143,163,255,.16)}'
       '#cti .nxck .r .fg{stroke:rgba(143,163,255,.75);stroke-dasharray:126;stroke-dashoffset:126;animation:nxckR 7s linear forwards}'
       '#cti .nxck .m rect,#cti .nxck .m path{fill:none;stroke:#e8ecf8;stroke-width:1.5;stroke-linecap:round}'
       '#cti .nxck .m .b{fill:#8fa3ff;stroke:none;opacity:0;animation:nxckB 1.4s ease-in-out infinite}'
       '#cti .nxck .m{animation:nxckM 1.4s ease-in-out infinite}'
       '#cti .nxck .t{display:none}#cti .nxck .t circle{fill:none;stroke:#e8ecf8}'
       '#cti .nxck .t .d{fill:#e8ecf8;stroke:none}#cti .nxck .t .w{stroke-width:1.4;transform-origin:23px 23px;animation:nxckT 1.4s ease-out infinite}'
       '@media (pointer:coarse){#cti .nxck .m{display:none}#cti .nxck .t{display:block}}'
       '@keyframes nxckR{to{stroke-dashoffset:0}}@keyframes nxckB{40%,60%{opacity:1}}'
       '@keyframes nxckM{50%{transform:translateY(1.5px)}}@keyframes nxckT{0%{transform:scale(.4);opacity:1}100%{transform:scale(1.5);opacity:0}}'
       '@media (prefers-reduced-motion:reduce){#cti span,#cti .nxck .m,#cti .nxck .m .b,#cti .nxck .t .w{animation:none}#cti .nxck .m .b{opacity:1}}')

HINT = ('<i class="nxck" aria-hidden="true">'
        '<svg class="r" viewBox="0 0 46 46"><circle class="bg" cx="23" cy="23" r="20"/><circle class="fg" cx="23" cy="23" r="20"/></svg>'
        '<svg class="m" viewBox="0 0 46 46"><rect x="16.5" y="12" width="13" height="21" rx="6.5"/><path d="M23 12v7M16.5 19h13"/>'
        '<path class="b" d="M17.3 18.2V18a5.7 5.7 0 0 1 5-5.6v5.8z"/></svg>'
        '<svg class="t" viewBox="0 0 46 46"><circle class="w" cx="23" cy="23" r="9"/><circle class="d" cx="23" cy="23" r="3.2"/></svg></i>')

# se a pessoa não clicar, o site abre sozinho quando o anel fecha (7 s)
AUTO = ('<script>setTimeout(()=>{const c=document.querySelector("#cti");'
        'if(c&&getComputedStyle(c).display!=="none"&&document.documentElement.classList.contains("intro-on"))c.click()},7000)</script>')


def _one(s, a, b, who):
    if s.count(a) != 1:
        raise SystemExit(f'intro_beta: trecho não encontrado/ambíguo ({who})')
    return s.replace(a, b)


def apply(s):
    s = _one(s, '<button id="cti"><span>CLICK TO INITIALIZE</span><small>NEXORA // CINEMATIC BUILD 0.5</small></button>',
             '<button id="cti" aria-label="NEXORA BETA 1.0"><span>BETA 1.0</span>' + HINT + '</button>', 'botão')
    s = _one(s, '<div id="ilogo" aria-hidden="true">', '<div id="ilogo" class="on" aria-hidden="true">', 'logo')
    s = _one(s, 'e(5600,()=>{i("hum"),K()})', 'e(1800,()=>{i("hum"),K()})', 'tempo')
    s = _one(s, '</body>', AUTO + '</body>', 'fim da página')
    return s.replace('</head>', '<style id="nx-beta">' + CSS + '</style></head>', 1)
