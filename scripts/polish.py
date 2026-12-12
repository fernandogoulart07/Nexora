"""Polimento visual (02/12/2026): mesma estrutura e identidade, mais profundidade e acabamento.

Princípios (referências: Josh Comeau "Designing Beautiful Shadows", Tobias Ahlin "layered box-shadows", tendências FUI/HUD):
- sombras em camadas, tingidas do azul-marinho do site, com luz vinda de cima (consistente);
- brilho reservado ao que importa (item ativo, foco, hover), bordas finas e luminosas;
- só CSS estático: nenhuma animação nova, nenhum backdrop-filter novo; no modo "lite" volta ao simples.
O terminal da Mandy não é alterado (não usa estas classes). Aplicado pelo scripts/build_site.py, por último.
Para desfazer: remover a linha do polish no build_site.py e gerar o site de novo (ou voltar ao branch de checkpoint).
"""
MARK = '/*nx-polish*/'

CSS = MARK + (
    # tokens de sombra/realce
    ':root{--nx-sh:0 1px 1px hsla(232,70%,2%,.30),0 2px 2px hsla(232,70%,2%,.28),0 4px 4px hsla(232,70%,2%,.26),'
    '0 8px 8px hsla(232,70%,2%,.24),0 16px 16px hsla(232,70%,2%,.22),0 32px 32px hsla(232,70%,2%,.20);'
    '--nx-sh-sm:0 1px 1px hsla(232,70%,2%,.38),0 2px 3px hsla(232,70%,2%,.30),0 6px 12px hsla(232,70%,2%,.24);'
    '--nx-hl:inset 0 1px 0 rgba(214,224,255,.09);--nx-glow:0 0 0 1px rgba(143,163,255,.32),0 0 22px rgba(79,109,255,.30)}'
    # painéis: luz de cima, filete superior, borda mais suave, sombra em camadas
    # (no modo normal os painéis são de vidro translúcido com desfoque: o gradiente mantém a mesma transparência;
    #  no modo "lite" eles são opacos, então o gradiente opaco vai numa regra própria)
    '.frame{background:linear-gradient(90deg,transparent,rgba(150,170,255,.34) 50%,transparent) top/100% 1px no-repeat,'
    'linear-gradient(180deg,rgba(17,23,50,.52),rgba(10,14,30,.44) 36%,rgba(6,9,22,.5));border-color:rgba(200,214,255,.22);'
    'box-shadow:var(--nx-hl),inset 0 0 0 1px rgba(79,109,255,.05),inset 0 0 70px rgba(36,69,255,.05),var(--nx-sh)}'
    '.lite .frame{background:linear-gradient(90deg,transparent,rgba(150,170,255,.34) 50%,transparent) top/100% 1px no-repeat,'
    'linear-gradient(180deg,rgba(13,18,40,.9),rgba(6,9,20,.9) 34%,rgba(4,6,14,.92))}'
    '.frame::before,.frame::after{border-color:#aebcff}'
    # cabeçalhos de seção
    '.sh{background:linear-gradient(180deg,rgba(79,109,255,.07),transparent)}'
    '.sec h3,.side h3{text-shadow:0 0 18px rgba(79,109,255,.30)}'
    '.demo{border-style:solid;border-color:rgba(150,165,215,.24);background:rgba(79,109,255,.05);color:#808baa;border-radius:2px}'
    # tabelas: linhas mais calmas, números alinhados, hover com barra de destaque
    'th{color:rgba(200,210,235,.5);border-bottom-color:rgba(170,188,255,.2)}'
    'td{border-bottom-color:rgba(170,188,255,.075);font-variant-numeric:tabular-nums}'
    'tbody tr[data-open]{cursor:pointer}'
    'tbody tr:hover{background:linear-gradient(90deg,rgba(79,109,255,.17),rgba(79,109,255,.04) 55%,transparent);box-shadow:inset 2px 0 0 #8fa3ff}'
    'tbody tr:hover td{color:#fff}td:first-child{color:rgba(200,210,235,.55)}'
    '.pill.g{box-shadow:0 0 10px rgba(180,255,58,.22) inset,0 0 12px rgba(180,255,58,.10)}'
    '#side .pill{max-width:100%;white-space:normal;text-align:center;line-height:1.35;letter-spacing:.09em;padding:2px 7px}'
    # botões da barra superior (inclui a rádio)
    '.tbtn{background:linear-gradient(180deg,rgba(24,32,64,.44),rgba(8,11,24,.34));border-color:rgba(210,222,255,.24);'
    'box-shadow:var(--nx-hl),var(--nx-sh-sm);transition:border-color .2s,box-shadow .2s,background .2s,transform .12s}'
    '.tbtn:hover{border-color:rgba(214,224,255,.7);background:linear-gradient(180deg,rgba(44,62,140,.46),rgba(16,22,60,.36));'
    'box-shadow:var(--nx-hl),var(--nx-glow),var(--nx-sh-sm)}.tbtn:active{transform:translateY(1px)}'
    '.lite .tbtn{background:linear-gradient(180deg,rgba(20,27,54,.9),rgba(6,8,18,.88))}'
    '.lite .tbtn:hover{background:linear-gradient(180deg,rgba(34,48,112,.9),rgba(10,14,34,.9))}'
    '#nxgal button,#nxgal a{box-shadow:var(--nx-hl),var(--nx-sh-sm)}'
    # menu lateral (computador): mantém o estilo original; só um brilho suave na barra branca do item ativo
    '@media (min-width:861px){.mi.act{box-shadow:-5px 0 16px -6px rgba(150,172,255,.8)}}'
    # painel da Mandy (plinth)
    '#plinth{background:linear-gradient(180deg,rgba(22,29,58,.58),rgba(8,11,24,.5));border-color:rgba(200,214,250,.24);'
    'box-shadow:var(--nx-hl),inset 0 0 0 1px rgba(79,109,255,.05),var(--nx-sh)}'
    '.lite #plinth{background:linear-gradient(180deg,rgba(28,35,62,.95),rgba(9,12,24,.97))}'
    '.chip{box-shadow:var(--nx-hl)}#min:focus{border-color:rgba(143,163,255,.8);box-shadow:0 0 0 3px rgba(79,109,255,.22)}'
    # Mandy (computador): sombra de contato no chão, luz azul no piso e sombra projetada
    '@media (min-width:861px){#mandy .m-p{position:relative}'
    '#mandy .m-p::before{content:"";position:absolute;z-index:-1;left:50%;bottom:-2px;width:86%;height:64px;transform:translateX(-50%);'
    'background:radial-gradient(closest-side,rgba(79,109,255,.26),rgba(79,109,255,.08) 58%,transparent);pointer-events:none}'
    '#mandy .m-p::after{content:"";position:absolute;z-index:-1;left:50%;bottom:4px;width:56%;height:26px;transform:translateX(-50%);'
    'background:radial-gradient(closest-side,rgba(0,0,8,.9),rgba(0,0,8,.5) 48%,transparent);pointer-events:none}'
    # (mantém a luz de recorte original, fria à esquerda e quente à direita, e só acrescenta a sombra projetada;
    #  no modo "lite" fica o filtro original, sem a sombra extra)
    ':where(html:not(.lite)) #mandy picture img{filter:drop-shadow(-1px 0 0 rgba(190,210,255,.55)) drop-shadow(2px -1px 0 rgba(255,214,170,.4)) drop-shadow(0 0 26px rgba(36,69,255,.22)) drop-shadow(0 18px 16px rgba(0,0,10,.46)) brightness(.86) contrast(1.1) saturate(.9)}'
    ':where(html:not(.lite)) #mandy.lit picture img{filter:drop-shadow(-1px 0 0 rgba(200,220,255,.85)) drop-shadow(2px -1px 0 rgba(255,214,170,.55)) drop-shadow(0 0 34px rgba(79,109,255,.38)) drop-shadow(0 18px 16px rgba(0,0,10,.42)) brightness(.98) contrast(1.1) saturate(.95)}'
    ':where(html:not(.lite)) #mandy.tok picture img{filter:drop-shadow(-1px 0 0 rgba(200,220,255,.85)) drop-shadow(2px -1px 0 rgba(255,214,170,.45)) drop-shadow(0 0 34px rgba(110,140,255,.42)) drop-shadow(0 18px 16px rgba(0,0,10,.42)) brightness(.95) contrast(1.1) hue-rotate(-6deg)}'
    ':where(html:not(.lite)) #mandy picture:hover img{filter:drop-shadow(-1px 0 0 rgba(210,225,255,.95)) drop-shadow(2px -1px 0 rgba(255,214,170,.6)) drop-shadow(0 0 40px rgba(79,109,255,.5)) drop-shadow(0 18px 16px rgba(0,0,10,.42)) brightness(1.04) contrast(1.1)}'
    '#mandy.off .m-p::before{opacity:.35}}'
    # painéis laterais (TVs)
    '.tv{box-shadow:inset 0 1px 0 rgba(214,224,255,.1),var(--nx-sh)}'
    # detalhes globais
    'html{scrollbar-color:#2a3a92 #05070f;scrollbar-width:thin}::selection{background:rgba(79,109,255,.45);color:#fff}'
    ':where(button,a,[tabindex]):focus-visible{outline:1px solid rgba(160,178,255,.9);outline-offset:2px}'
    # celular: sombra acima do painel fixo da Mandy
    '@media (max-width:860px){#plinth{box-shadow:var(--nx-hl),0 -14px 30px rgba(0,0,0,.55),var(--nx-sh)}}'
    # modo leve: sombras simples
    '.lite .frame,.lite #plinth{box-shadow:var(--nx-hl),0 12px 30px rgba(0,0,0,.55)}'
    # telas estreitas (iPhone SE, 320-374 px): os botões fixos do topo cobriam o logo; o logo desce abaixo deles
    '@media (max-width:374px){#hud .logo{padding-top:42px}#mstat{display:none}}'
    # cursor próprio do site (#cur, a seta do sistema fica escondida): por cima das janelas (NEXORA FM 9000, menu TRADE 200),
    # senão o mouse sumia nelas (12/12/2026); só as telas de carregamento (9998+) ficam acima
    '#cur{z-index:9500}'
)


def apply(html: str) -> str:
    if MARK in html:
        return html
    if html.count('</style>') != 1:
        raise SystemExit('polish: </style> não encontrado/ambíguo')
    return html.replace('</style>', CSS + '</style>')
