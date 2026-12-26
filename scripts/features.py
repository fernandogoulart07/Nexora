"""Chaves das novidades do site (pedido do dono em 12/12/2026: "destrava tudo de uma vez e deixe um checkpoint; se ficar
ruim, vamos ativando aos poucos").

True = ligada, False = desligada. Para mudar: trocar aqui, rodar
    python3 scripts/build_site.py scripts/base_index.html index.html
e publicar (commit + push no main; a Vercel publica sozinha).

Desligada, a parte some do site e ele volta a ser como era antes dela (o menu volta a mostrar LOCKED, os botões voltam ao
que eram). As outras continuam funcionando sozinhas, com estas exceções:
  - 'sintonizador', 'perguntas_radio', 'danca_pagina' e 'fm_visuais' só existem com a 'radio_fm' ligada (usam o pacote e as danças dela).
  - 'fomo_mandy' só existe com a 'fomo' ligada; desligada, volta o cartão antigo do FOMO (com os 3 tokens e "em breve").
  - Sem o 'trade', a página do FOMO e a Mandy não mostram TRADE (a Mandy também não explica como negociar).

Checkpoints (branches no GitHub): checkpoint-antes-tudo-2026-12-12 = o site de 03/12, antes de todas estas novidades;
checkpoint-tudo-ligado-2026-12-12 = o site com tudo ligado, no dia em que foi publicado de uma vez.

Para testar sem mexer aqui: NEXORA_OFF=trade,fomo python3 scripts/build_site.py ... (desliga só nesse build);
NEXORA_ON=identidade_wallets liga só nesse build (prévia). NEXORA_IDENTITY_DEMO=1 usa identidades fictícias (nunca publicar).
"""
import os

FEATURES = {
    'bolhas_novas': True,     # Fase D7: visual novo das bolhas da página inicial (esferas, nomes em todas, zoom inicial)
    'mapa_terminal': True,    # Fase D6: mapa de bolhas dentro do terminal da Mandy
    'trade': True,            # Fase D8: botão TRADE ▾ (copia o contrato e abre o Altcoinist no Telegram)
    'fomo': True,             # Fase D8: página "Mandy no FOMO" (menu 04, #fomo)
    'fomo_mandy': True,       # Fase D8b: no cartão do FOMO a Mandy fala na bolinha (3+ falas) + botão grande com a logo do FOMO (13/12/2026)
    'radio_fm': True,         # Fase D9: NEXORA FM, o estúdio da rádio com a Mandy locutora (menu de estações, #fm)
    'sintonizador': True,     # Fase D9: na NEXORA FM, frequências, botão giratório, chiado e mistura
    'perguntas_radio': True,  # Fase D9: na NEXORA FM, botão PERGUNTAR com perguntas prontas e respostas gravadas
    'danca_pagina': False,    # Fase D9: na página, a Mandy dança a cada troca de estação e comenta de vez em quando (DESLIGADA pelo dono em 12/12/2026)
    'fm_visuais': True,       # 26/12/2026: NEXORA FM com as visualizações de música atrás da Mandy, tocar/pausar no disco, volume e o acabamento novo do design moderno (scripts/radio_fm_vis.js + .css); desligada, a tela de antes
    'clique_terminal': True,  # ao ser ligada, a Mandy diz "clique em mim para ser direcionado ao terminal" (12/12/2026)
    # feitas entre 04 e 07/12/2026 no branch mandy-video e trazidas para o main em 12/12/2026
    'fundo_palco': True,      # Fase O: fundo PALCO (holofote na Mandy, chão com grade; sem a poeira de tela cheia)
    'idioma_portal': True,    # Fase P: animação Portal ao trocar de idioma (globo com a Mandy)
    'faixa_token': True,      # Fase S: faixa embaixo do logo (X @nexora_Pons, Pons, CA) e item ROADMAP no menu
    'fisica_bolhas': True,    # 19/12/2026: bolhas afastadas (sem encostar), física (empurram, arrastar e soltar) e a roda do mouse dá zoom no mapa
    'roadmap_mandy': True,    # ROADMAP (13/12/2026): o item ROADMAP do menu abre o terminal de visita guiada com a Mandy (8 capítulos)
    'bolhas_vidro': False,    # Fase R: bolhas de vidro do Bubble Lab (07/12); a D7 'bolhas_novas' (10/12) é a escolha mais nova
    # 13/12/2026: identidade global das carteiras (SMART MONEY / WHALE / INFLUENCER + FOMO) em todas as telas.
    # DESLIGADA até o dono aprovar a prévia e o FOMO autorizar por escrito o uso da marca (risk-intelligence/identity-config.json).
    'identidade_wallets': False,
    'intro_beta': True,       # 16/12/2026: tela inicial; desde 26/12/2026 só o nome NEXORA e um START pequeno
    'abertura_site': False,   # 26/12/2026: quatro filmes de abertura; DESLIGADA no mesmo dia pelo dono ("muito bizarro, cancele do site essa intro")
    'abertura_minima': True,  # 26/12/2026: a entrada minimalista: uma linha de luz e o nome vai para o lugar dele (precisa da intro_beta; não vale com a abertura_site ligada)
    'wallet_icon': True,      # conexão RainbowKit (o saldo de $NEXORA libera o PREMIUM, chave 'premium')
    'wallets_retrospectiva': True,  # recorte histórico Robinhood/Base e Top Tokens sem sinais pendentes de validação
    # 18/12/2026: carteiras da Robinhood pontuadas (30 dias on-chain, Score V3) + radar de tokens de baixo valor de mercado
    # + atividade ao vivo das carteiras vigiadas. Desligada, volta a retrospectiva.
    'carteiras_v3': True,
    # 21/12/2026: CARTEIRA DO DEV: mapa de bolhas das movimentações do dev (ETH antes e depois do lançamento, token, WETH/USDG,
    # carteiras laterais) com o link do DeBank, aberto na própria tela pelos tokens da lista do radar.
    'mapa_dev': True,
    # 22/12/2026: MANDY FILES: casos abertos (tokens da lista, sem red flag) e casos fechados (dossiês com as provas on-chain),
    # abertos pelo mapa do dev, pela lista do radar e por /mandyfiles.
    'mandy_files': True,      # MANDY FILES (menu 03, /mandyfiles): casos reais fechados, cada um com uma cena para jogar; precisa da mapa_dev (22/12/2026)
    'caso_008': True,         # caso 008 (o1) em destaque no MANDY FILES: filme + dossiê (24/12/2026); precisa da mandy_files. Para tirar do ar depressa: False, build e push
    # 21/12/2026: FILA DO SCAN (Fase AG): token ou carteira colado no terminal da Mandy vai para a fila de análise real
    # (/api/scan, um por vez). Sem o Upstash Redis na Vercel, a API responde {enabled:false} e o terminal volta à busca antiga.
    'scan_real': True,
    # 21/12/2026: a FILA DO SCAN ao vivo nas TVs laterais (computador) e numa faixa embaixo do rádio (celular e tablet, onde as
    # TVs não aparecem). Pedido do dono: "coloque a fila nas tvs, no telefone não precisa, arrume outra solução". Desde
    # 22/12/2026, as 5 TVs: uma análise em cada, com as fases, e o clique abre a investigação ao vivo.
    'fila_tvs': True,
    # 21/12/2026, o dono: "A fila de tokens deve estar presente no terminal" e "deixe várias falas prontas pra quando eu tiver
    # crédito no ElevenLabs": painel da fila e cartão ao vivo no terminal da Mandy + falas (scripts/scan_lines.py)
    'fila_terminal': True,
    # 24/12/2026: FASE 2 da FILA DO SCAN: o token que passa no filtro ganha atenção: carteiras do site que negociaram ele, entrada na
    # lista (fora do TOP 10), CARTEIRA DO DEV e a análise completa do servidor (top10.py), que diz se ele cabe no TOP 10. Com
    # mensagens do processo o tempo todo na tela ao vivo, nas TVs e no terminal.
    'fase2': True,
    # 24/12/2026: rotação das carteiras do mapa ("Wallets aprovadas entram para a analise para substituir wallets que nao sao mais
    # interessantes"): todo dia à meia-noite de Brasília, até 5 aprovadas entram no lugar das que perderam o interesse
    # (scripts/radar/wallet_rotation.py → radar/wallets.json), com o quadro ROTAÇÃO DAS CARTEIRAS embaixo da tabela.
    'rotacao_carteiras': True,
    # 21/12/2026: TOP 10 AO VIVO (Fase AH): o servidor (GitHub Actions, scripts/radar/top10.py) refaz o scan completo dos tokens do
    # top 10 a cada ~10 min e, quando um token sai, analisa o que entra antes de mostrar; o site segue essa lista (radar/top10.json).
    'top10_vivo': True,
    # 21/12/2026: TOKENS REJEITADOS (Fase AJ): o token que estava no TOP TOKENS e reprovou depois não some: cai para a página
    # TOKENS REJEITADOS (embaixo do TOP TOKENS, mapa e lista com o motivo) e fica vermelho nas galáxias das carteiras.
    # "Saiu de vez" (o dev ou uma carteira dele vendeu, contrato) ou "mercado fraco" (volta para o top quando o mercado passar).
    'tokens_rejeitados': True,
    # 21/12/2026: NEXORA PREMIUM: com pelo menos 250 mil $NEXORA na carteira conectada (RainbowKit) a pessoa digita no terminal
    # da Mandy, abre todos os mapas do dev (3 grátis) e coloca endereços na fila do scan (o servidor confere o saldo de novo).
    'premium': True,
    # 21/12/2026: o som volta depois de sair do site (iPhone: o som ficava "interrupted" e o site não acordava; audio_wake.py)
    'audio_volta': True,
    # 21/12/2026: computador leve: telas de carregamento invisíveis escondidas de verdade (o desfoque delas era refeito em
    # todo quadro) e animações infinitas a ~15 quadros por segundo (perf_pc.py)
    'computador_leve': True,
    'analytics': True,        # 20/12/2026: Vercel Web Analytics (conta visitas e pessoas diferentes; precisa estar ativado no painel da Vercel)
    'abertura_files': True,   # 25/12/2026: a abertura do MANDY FILES (uma de três, por sorteio, na 1ª vez depois de carregar o site); desligada, só o carregamento rápido (scripts/mandy_files_open.js)
    'banda': True,            # 25/12/2026: a banda dos filmes (instrumentos gravados) na estação JAZZ LOUNGE e no MANDY FILES; desligada, volta a música gerada no navegador (scripts/band.py)
    'pagina_nova': True,      # 24/12/2026: a aba com o site antigo percebe a versão nova e se atualiza (scripts/fresh.js)
    # 26/12/2026, o dono: "Otimização do mapa de bolhas, eles tem que ter um esquema de só ser renderizado quando são vistos pois
    # estão travando muito, ou então renderizar uma vez ao abrir o site e ficarem pré renderizados": o mapa de bolhas da página
    # pintado num canvas, com as bolhas e os nomes desenhados uma vez e só o que está à vista copiado em cada quadro; o SVG fica
    # invisível recebendo o mouse (scripts/map_canvas.py). Desligada, volta o SVG pintando, como antes.
    'mapa_canvas': True,
}

NEEDS = {'sintonizador': 'radio_fm', 'perguntas_radio': 'radio_fm', 'danca_pagina': 'radio_fm', 'fm_visuais': 'radio_fm', 'fomo_mandy': 'fomo', 'carteiras_v3': 'wallets_retrospectiva', 'mapa_dev': 'carteiras_v3', 'mandy_files': 'mapa_dev', 'caso_008': 'mandy_files', 'abertura_files': 'mandy_files', 'top10_vivo': 'carteiras_v3', 'rotacao_carteiras': 'carteiras_v3', 'tokens_rejeitados': 'carteiras_v3', 'premium': 'wallet_icon', 'fila_tvs': 'scan_real', 'fila_terminal': 'fila_tvs', 'fase2': 'scan_real', 'mapa_canvas': 'bolhas_novas', 'fisica_bolhas': 'bolhas_novas'}
# 'bolhas_vidro' troca a mesma parte que a 'bolhas_novas': só funciona com a 'bolhas_novas' desligada (o build avisa).

_OFF = {x.strip() for x in os.environ.get('NEXORA_OFF', '').split(',') if x.strip()}
assert _OFF <= set(FEATURES), f'NEXORA_OFF com chave desconhecida: {_OFF - set(FEATURES)}'
# NEXORA_ON=identidade_wallets liga uma chave só nesse build (prévias; não muda este arquivo)
_ON = {x.strip() for x in os.environ.get('NEXORA_ON', '').split(',') if x.strip()}
assert _ON <= set(FEATURES), f'NEXORA_ON com chave desconhecida: {_ON - set(FEATURES)}'


def on(name):
    if name not in FEATURES:
        raise KeyError(f'features: chave desconhecida {name!r}')
    if name in _OFF or not (FEATURES[name] or name in _ON):
        return False
    return on(NEEDS[name]) if name in NEEDS else True


def summary():
    return ' '.join(f'{k}={"on" if on(k) else "OFF"}' for k in FEATURES)


def once_any(html, pairs, who):
    """Troca o primeiro trecho que existir exatamente uma vez (variantes do mesmo ponto com uma parte ligada ou desligada)."""
    for old, new in pairs:
        if html.count(old) == 1:
            return html.replace(old, new)
    raise SystemExit(f'{who}: ponto de inserção não encontrado/ambíguo: {pairs[0][0][:70]}')
