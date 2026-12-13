"""Falas da Mandy na NEXORA CABALS (pedido do dono em 13/12/2026): "sempre que a pessoa entrar no cabals aparecerá a Mandy
explicando que aqui é um teste e que está sendo aprimorado, com a opção de pular o diálogo e uma opção de mostrar o tutorial
completo".

- INTRO: a fala de abertura (uma vez a cada abertura do site). 'first' na primeira visita; depois, as de 'back' em sorteio "de saquinho" (passa por todas
  antes de repetir, como na NEXORA FM). Todas dizem que a página é um teste, que está sendo melhorada, e oferecem PULAR ou o
  TUTORIAL COMPLETO.
- STEPS: o tutorial completo, um passo por parte da tela. 'sel' = o que fica iluminado (seletor CSS dentro do #nxcab; vários
  separados por vírgula viram um retângulo só), 'tab' = aba das evidências aberta no passo, 'pose' = pose do retrato da Mandy
  (números do terminal: 0 aceno, 1 apresentando, 3 apontando, 5 dedo para cima, 8 pensando, 10 explicando, 13 animada,
  14 joinha, 16 cuidado, 17 obrigada).
- UI: textos dos botões e rótulos.
Inglês = voz da Brittney; português = Jessica (gravada pela Raquel e convertida). No português, números por extenso (a voz lê
melhor). Para gravar: python3 scripts/mandy_tts.py en  e  python3 scripts/mandy_tts.py pt  (vão para a chave 'cab' de
data/voice_lines.json). Mudar um texto = gravar de novo (o nome do arquivo vem do texto).
"""

INTRO = {
    'en': {
        'first': "Hi, I'm Mandy. Before you start: NEXORA Cabals is still a test, and we're improving it every day. "
                 "Want me to show you the full tutorial, or skip and go straight to the cases?",
        'back': [
            "Good to see you again, detective. Just a reminder: this page is still a test, and it's being improved. "
            "Skip me, or take the full tutorial again.",
            "Back on the case? Heads up: Cabals is still in testing, so some things may change. "
            "Want the full tutorial, or straight to work?",
            "Hi again. Quick note: everything here is a test version, and we're still polishing it. "
            "Remember, a group is a lead, not proof. Skip, or let me walk you through it.",
        ],
    },
    'pt': {
        'first': "Oi, eu sou a Mandy. Antes de começar: a NEXORA Cabals ainda está em teste, e a gente está melhorando ela "
                 "todos os dias. Quer que eu mostre o tutorial completo, ou prefere pular e ir direto para os casos?",
        'back': [
            "Que bom te ver de novo, detetive. Só lembrando: esta página ainda é um teste e está sendo aprimorada. "
            "Pode me pular, ou ver o tutorial completo de novo.",
            "De volta ao caso? Um aviso: a Cabals ainda está em teste, então algumas coisas podem mudar. "
            "Quer o tutorial completo, ou direto ao trabalho?",
            "Oi de novo. Um recado rápido: tudo aqui é uma versão de teste, e a gente ainda está caprichando. "
            "Lembre: um grupo é uma pista, não uma prova. Pule, ou deixe eu te mostrar tudo.",
        ],
    },
}

# um passo por parte da tela; 'h' = título curto do passo
STEPS = [
    dict(id='cases', sel='.cb-list', pose=3,
         en=("CASE FILES", "These are the case files. Each case is a group of wallets that NEXORA kept off the main ranking, "
                           "because they seem to move together."),
         pt=("ARQUIVOS DE CASOS", "Estes são os arquivos dos casos. Cada caso é um grupo de carteiras que a NEXORA tirou do "
                                  "ranking principal, porque elas parecem se mover juntas.")),
    dict(id='chains', sel='.cb-chn', pose=1,
         en=("NETWORKS", "Pick a network here: Robinhood, Base or Elysium. Or see all of them together."),
         pt=("REDES", "Aqui você escolhe a rede: Robinhood, Base ou Elysium. Ou vê todas juntas.")),
    dict(id='search', sel='.cb-q,.cb-flt', pose=10,
         en=("SEARCH AND FILTERS", "Search for a case, a token or a wallet address. The filters split the open cases from the "
                                   "ones you have already judged."),
         pt=("BUSCA E FILTROS", "Busque um caso, um token ou o endereço de uma carteira. Os filtros separam os casos abertos "
                                "dos que você já julgou.")),
    dict(id='case', sel='.cb-bh', pose=5,
         en=("THE CASE", "This is the open case: the network, the kind of group, and the suspicion score, up to ninety-nine."),
         pt=("O CASO", "Este é o caso aberto: a rede, o tipo de grupo e a nota de suspeita, que vai até noventa e nove.")),
    dict(id='stats', sel='.cb-stats', pose=10,
         en=("THE NUMBERS", "These numbers show how many wallets and tokens the group has, how much it bought, how much it "
                            "cashed out, and what it still holds."),
         pt=("OS NÚMEROS", "Estes números mostram quantas carteiras e quantos tokens o grupo tem, quanto ele comprou, quanto "
                           "já realizou e quanto ainda segura.")),
    dict(id='timeline', sel='.cb-tlh,.cb-tlw', pose=13,
         en=("TIMELINE", "This is the timeline, the heart of the case. Each lane is a token, and each row is the same wallet "
                         "across every lane. The gold band is the tightest entry window."),
         pt=("LINHA DO TEMPO", "Esta é a linha do tempo, o coração do caso. Cada trilha é um token, e cada linha é a mesma "
                               "carteira em todas as trilhas. A faixa dourada é a janela de entrada mais apertada.")),
    dict(id='legend', sel='.cb-leg', pose=3,
         en=("LEGEND", "The legend explains the marks: a gold dot entered more than one of these tokens, a red ring bought in "
                       "the same block, and a green ring got tokens from another wallet in the group."),
         pt=("LEGENDA", "A legenda explica as marcas: ponto dourado entrou em mais de um desses tokens, anel vermelho comprou "
                        "no mesmo bloco, e anel verde recebeu tokens de outra carteira do grupo.")),
    dict(id='clues', sel='.cb-ev', tab='clues', pose=8,
         en=("CLUES", "In the Clues tab, I list what I found: same second, same block, same buy size, wallets selling "
                      "together. Tap Show to highlight the wallets behind each clue."),
         pt=("PISTAS", "Na aba Pistas eu listo o que encontrei: mesmo segundo, mesmo bloco, mesmo tamanho de compra, carteiras "
                       "vendendo juntas. Toque em Mostrar para destacar as carteiras de cada pista.")),
    dict(id='wallet', sel='.cb-ev', tab='wallet', pose=1,
         en=("WALLET RECORD", "Tap any row of the timeline to open that wallet's record: when it entered, when it sold, where "
                              "the money came from, and links to the explorer."),
         pt=("FICHA DA CARTEIRA", "Toque em qualquer linha da linha do tempo para abrir a ficha da carteira: quando entrou, "
                                  "quando vendeu, de onde veio o dinheiro e os links do explorador.")),
    dict(id='verdict', sel='.cb-ev', tab='verdict', pose=16,
         en=("YOUR VERDICT", "When you're sure, give your verdict: suspect, inconclusive or cleared. Your notes stay only in "
                             "this browser."),
         pt=("SEU VEREDITO", "Quando tiver certeza, dê o seu veredito: suspeito, inconclusivo ou liberado. Suas anotações "
                             "ficam só neste navegador.")),
    dict(id='end', sel='.cb-help', pose=14,
         en=("ALL SET", "That's the tour. Remember, this is a test, and a group is a lead, not proof. You can replay this "
                        "tutorial anytime with this button. Happy hunting, detective."),
         pt=("TUDO PRONTO", "Esse foi o tutorial. Lembre: isto é um teste, e um grupo é uma pista, não uma prova. Você pode "
                            "rever o tutorial quando quiser neste botão. Boa investigação, detetive.")),
]

UI = {
    'en': dict(who="MANDY", role="YOUR GUIDE", beta="BETA · TEST VERSION", stamp="TEST", skip="SKIP", tour="FULL TUTORIAL",
               back="‹ BACK", next="NEXT ›", done="FINISH", quit="SKIP TUTORIAL", step="STEP", help="? TUTORIAL",
               helpT="Replay Mandy's tutorial", von="Mandy's voice: on", voff="Mandy's voice: off", dlg="Mandy, your guide"),
    'pt': dict(who="MANDY", role="SUA GUIA", beta="BETA · VERSÃO DE TESTE", stamp="TESTE", skip="PULAR", tour="TUTORIAL COMPLETO",
               back="‹ VOLTAR", next="PRÓXIMO ›", done="CONCLUIR", quit="PULAR TUTORIAL", step="PASSO", help="? TUTORIAL",
               helpT="Ver de novo o tutorial da Mandy", von="Voz da Mandy: ligada", voff="Voz da Mandy: desligada",
               dlg="Mandy, sua guia"),
}

LANGS = ('en', 'pt')


def texts(lang):
    """todas as falas gravadas de um idioma (usado pelo scripts/mandy_tts.py)"""
    i = INTRO[lang]
    return [i['first'], *i['back'], *(s[lang][1] for s in STEPS)]


def _check():
    import re
    for lang in LANGS:
        t = texts(lang)
        assert len(t) == len(set(t)), f'cabals_mandy_lines: fala repetida em {lang}'
        assert len(INTRO[lang]['back']) >= 2
        assert set(UI[lang]) == set(UI['en']), f'cabals_mandy_lines: UI de {lang} incompleta'
    for s in texts('pt'):
        assert not re.search(r'\d', s), f'cabals_mandy_lines: algarismo no português (escrever por extenso): {s[:50]}'
    ids = [s['id'] for s in STEPS]
    assert len(ids) == len(set(ids))


_check()
