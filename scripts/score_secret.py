"""A Mandy não conta como a NEXORA faz as pontuações (pedido do dono, 13/12/2026).

"Tira a opção da Mandy dizer como é feito o peso das wallets, ela não deve contar como faz pontuações."

O site original (v0.5.2) e o banco de falas explicavam o método: as porcentagens de cada parte do Nexora Score e do score
do token, o peso do risco, os critérios da carteira inteligente, os limites dos filtros (robôs, vinte dólares) e o
painel "SCORING MODEL" do terminal. Este módulo troca tudo isso na fala da Mandy:
- perguntas sobre como o score é feito → ela diz que é a receita da NEXORA e fala do resultado (sem rolar a página até a
  seção de metodologia);
- risco, carteira inteligente, "como funciona", robôs e airdrops → respostas sem critérios, pesos ou limites;
- os convites "or how the scores work" saem das saudações e da ajuda;
- os botões de pergunta "How is the score built?", "Token score weights" e "How is the wallet score built?" viram
  "Elite wallets" e "Latest signal";
- no terminal, a varredura de endereço não mostra mais SCORE COMPONENTS nem quantos componentes o modelo tem, e o
  glossário da carteira inteligente perde as linhas BUILT FROM / TOP WEIGHT.
As falas novas estão no SAY do scripts/i18n/pt.py (gravadas com `python3 scripts/mandy_tts.py en` e `pt`).
O cérebro online (api/mandy.js) tem a mesma regra no texto de instruções.
Chave `pontuacao_secreta` no features.py: desligada, volta tudo como era.
"""

# (texto antigo no site, texto novo); o texto novo precisa estar no SAY do pt.py, com a voz gravada
LINES = [
    ('The Nexora Score weighs risk-adjusted performance 30%, entry timing 20%, consistency 15%, estimated PnL 15%, '
     'risk control 10% and market influence 10%.',
     "That's NEXORA's secret recipe, so it stays with me. What I can show you is the result: the higher the score, "
     "the stronger the wallet."),
    ('The Token Intelligence Score weighs wallet quality 35%, number of qualified wallets 20%, net accumulation 20%, '
     'entry synchronization 15% and risk and liquidity 10%.',
     "How tokens get scored stays inside NEXORA. What I can show you is the result: the higher the score, "
     "the stronger the signal."),
    ('Risk lives inside both scores: risk control is 10% of the wallet score, risk and liquidity 10% of the token score.',
     "Risk shows how hard a wallet or a token can swing. High risk doesn't mean bad, it just means it can move fast."),
    ("Risk mixes liquidity, volatility and how concentrated a position is. High risk doesn't mean bad, it just means it "
     "can swing hard.",
     "Risk shows how hard a wallet or a token can swing. High risk doesn't mean bad, it just means it can move fast."),
    ('A smart wallet has a proven record: early entries, consistent wins and controlled risk. I score each one from 0 to 100.',
     "A smart wallet has a proven record on chain, the kind worth following. I score each one from 0 to 100."),
    ('A smart wallet is one that keeps getting in early on tokens that later grow, with real money, not dust. NEXORA '
     'ranks fifty of them on Elysium.',
     "A smart wallet has a proven record on chain, the kind worth following. I score each one from 0 to 100."),
    ('We read public trades on Elysium, score every wallet by how early and how well it entered, remove coordinated '
     'groups, and keep the top fifty. Then we look at what they hold.',
     "We read public trades on Elysium, pick out the strongest wallets, remove coordinated groups, and keep the top "
     "fifty. Then we look at what they hold."),
    ('Bots are filtered out. Wallets with over a hundred trades in one token, or tens of thousands of transactions, '
     'never make the list.',
     "Bots are filtered out. Wallets that trade like machines never make the list."),
    ("Airdrops don't count. NEXORA only scores tokens a wallet actually bought, with at least twenty dollars.",
     "Airdrops don't count. Only tokens a wallet really bought make it into NEXORA."),
    ('Hi! Ask me about a wallet, a token, or how the scores work.',
     "Hi! Ask me about a wallet or a token, or paste any address."),
    ("Ask me about a token, a wallet like wallet 3 or how the scores work, or paste a token CA or wallet address and "
     "I'll score it. I can open any view for you.",
     "Ask me about a token or a wallet like wallet 3, or paste a token CA or wallet address and I'll score it. "
     "I can open any view for you."),
    ("Welcome to Nexora. I can open any wallet's galaxy for you, compare tokens, or explain how the scores work.",
     "Welcome to Nexora. I can open any wallet's galaxy for you, compare tokens, or show you the latest signal."),
    ('NEXORA reads the on-chain network. Smart wallets are spheres, tokens are double rings, and the lines show where '
     'conviction flows. Quality of wallets beats their count.',
     "NEXORA reads the on-chain network. Smart wallets are spheres, tokens are double rings, and the lines show where "
     "conviction flows."),
]

# trechos de código: (antigo, novo, quantas vezes aparece)
CODE = [
    # pergunta sobre o método: só a resposta, sem rolar a página até a seção SCORING METHODOLOGY
    ('?Ve:Ue,act:e=>{m(e),dt(n)&&k("SCORING METHODOLOGY")}}', '?Ve:Ue}', 1),
    # ação do cérebro online (api/mandy.js já não oferece show_methodology): mostra o ranking, sem a metodologia
    ('case"show_methodology":return dt(ut.view)?m(t):B("wallets",t),k("SCORING METHODOLOGY");',
     'case"show_methodology":return dt(ut.view)?m(t):B("wallets",t);', 1),
    # comparação de dois tokens: sem a frase que explica de onde vem a diferença
    ('has ${t.elite}. Quality of wallets drives the gap, not their count.`', 'has ${t.elite}.`', 1),
    # botões de pergunta (página e terminal)
    ('"How is the wallet score built?"', '"Elite wallets"', 2),
    ('"How is the score built?"', '"Elite wallets"', 2),
    ('"Token score weights"', '"Latest signal"', 4),
    # glossário da carteira inteligente no terminal
    (',["BUILT FROM","6 SIGNALS"],["TOP WEIGHT","RISK-ADJ. PERFORMANCE 30%"]', '', 1),
    # varredura de endereço no terminal: sem os componentes do score e sem quantos são
    ('+dt("SCORE COMPONENTS")+ft.map((e,s)=>rt(e,t.comp[s],{n:t.comp[s],d:0,b:t.comp[s],sm:1})).join("")', '', 1),
    ('+dt("SCORE COMPONENTS")+pt.map((e,s)=>rt(e,t.comp[s],{n:t.comp[s],d:0,b:t.comp[s],sm:1})).join("")', '', 1),
    ('${"t"===s?"token_v1 · 5":"nexora_v1 · 6"} components`', '${"t"===s?"token_v1":"nexora_v1"}`', 1),
    ('MODEL ${e.w?"nexora_score":"token_score"} · weights:${e.w?6:5}`', 'MODEL ${e.w?"nexora_score":"token_score"}`', 1),
]


def apply(html: str) -> str:
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'i18n'))
    import pt
    for old, new in LINES:
        if new not in pt.SAY:
            raise SystemExit(f'score_secret: falta a tradução (e a voz) no pt.SAY: {new[:60]}')
        if old not in html:
            raise SystemExit(f'score_secret: texto não encontrado: {old[:70]}')
        html = html.replace(old, new)
    for old, new, count in CODE:
        n = html.count(old)
        if n != count:
            raise SystemExit(f'score_secret: esperava {count}x, achei {n}x: {old[:70]}')
        html = html.replace(old, new)
    for left in ("weighs risk-adjusted", "weighs wallet quality", "how the scores work", "Risk lives inside",
                 "getting in early on tokens",
                 'SCORE COMPONENTS")+', 'TOP WEIGHT'):
        if left in html:
            raise SystemExit(f'score_secret: ainda sobrou "{left}" no site')
    return html
