"""Tela inicial BETA 1.1 (16/12/2026, pedido do dono): "na primeira página a logo NEXORA, tira tudo que está escrito embaixo,
coloca bem grande BETA 1.1; assim que a pessoa clicar, o menu se inicia normalmente".

- A logo NEXORA já aparece na abertura (antes só aparecia depois do clique).
- Some "CLICK TO INITIALIZE", "NEXORA // CINEMATIC BUILD 0.5" e "AI WALLET INTELLIGENCE"; no lugar, BETA 1.1 grande, pulsando.
- Clique em qualquer parte: a intro completa de antes roda inteira (~5,6 s): as letras somem e se formam de novo uma a uma,
  as partículas voam para o logo, a linha de luz passa embaixo, "AI WALLET INTELLIGENCE" aparece (só depois do clique), os sons tocam e o site entra. (Por algumas horas de 16/12 ela
  foi cortada em 1,8 s; o dono: "a intro está incompleta".)
- Embaixo do BETA 1.1, "CLICK TO START" (PT: CLIQUE PARA INICIAR) piscando devagar; se a pessoa não clicar, o site abre
  sozinho em 7 s (o mouse e o anel do 1º teste saíram: o dono achou feio) (16/12/2026, o dono: "faltou algo que peça para clicar; se não clicar,
  o site abre sozinho").
- Chave `intro_beta` no features.py. Desligada, volta a intro antiga.
"""

CSS = ('#intro:not(.nxgo) #itxt{display:none!important}#ilogo.nxrs .ch{transition:none!important}#intro{cursor:pointer}'
       '#cti{position:absolute;left:0;right:0;top:calc(46% + clamp(96px,10vw,176px));padding:16px 0;z-index:4}'
       '#cti span{font:500 clamp(30px,4.4vw,64px)/1 var(--f1);letter-spacing:.42em;padding-left:.42em;color:#e8ecf8;'
       'text-shadow:0 0 24px rgba(79,109,255,.45);animation:breathe2 2.6s ease-in-out infinite}#cti small{display:none}'
       '#cti .nxck{display:block;margin:30px auto 0;font:500 13px/1 Barlow,system-ui,sans-serif;font-style:normal;'
       'letter-spacing:.42em;padding-left:.42em;color:#e8ecf8;opacity:.85;animation:nxckP 1.6s ease-in-out infinite}'
       '@keyframes nxckP{50%{opacity:.3}}'
       '@media (max-width:520px){#cti .nxck{font-size:11px;letter-spacing:.34em;padding-left:.34em}}'
       '@media (prefers-reduced-motion:reduce){#cti span,#cti .nxck{animation:none}}')

HINT = '<em class="nxck">CLICK TO START</em>'

# se a pessoa não clicar, o site abre sozinho em 7 s
AUTO = ('<script>setTimeout(()=>{const c=document.querySelector("#cti");'
        'if(c&&getComputedStyle(c).display!=="none"&&document.documentElement.classList.contains("intro-on"))c.click()},7000)</script>')


def _one(s, a, b, who):
    if s.count(a) != 1:
        raise SystemExit(f'intro_beta: trecho não encontrado/ambíguo ({who})')
    return s.replace(a, b)


def apply(s):
    s = _one(s, '<button id="cti"><span>CLICK TO INITIALIZE</span><small>NEXORA // CINEMATIC BUILD 0.5</small></button>',
             '<button id="cti" aria-label="NEXORA BETA 1.1"><span>BETA 1.1</span>' + HINT + '</button>', 'botão')
    s = _one(s, '<div id="ilogo" aria-hidden="true">', '<div id="ilogo" class="on" aria-hidden="true">', 'logo')
    # ao clicar, o logo que já estava na tela é zerado sem transição, para a intro de antes formá-lo de novo, letra a letra
    s = _one(s, 'X("#cti").style.display="none",X("#skip").classList.add("show")',
             'X("#cti").style.display="none",(()=>{X("#intro").classList.add("nxgo");const L=X("#ilogo");L.classList.add("nxrs");L.classList.remove("on");'
             'void L.offsetWidth;L.classList.remove("nxrs")})(),X("#skip").classList.add("show")', 'clique')
    s = _one(s, '<span>NEXORA v0.5 · CINEMATIC BUILD</span>', '<span>NEXORA · BETA 1.1</span>', 'rodapé')
    s = _one(s, '</body>', AUTO + '</body>', 'fim da página')
    return s.replace('</head>', '<style id="nx-beta">' + CSS + '</style></head>', 1)
