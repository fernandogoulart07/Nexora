"""Falas da Mandy no cartão MANDY NO FOMO (menu 04, #fomo), nos dois idiomas. Fase D8b (13/12/2026).

Pedido do dono: "na bolinha coloque ela falando algo como: ei, entre no FOMO e veja os resultados; cada vez que entrar,
uma linha de diálogo diferente, pelo menos umas 3". Cada vez que o cartão abre, ela fala uma destas falas, sorteadas "de
saquinho" (scripts/fomo_card.js, nx_fob): passa por todas antes de repetir, e a rodada nova não começa pela última dita.
Todas levam a pessoa ao botão grande do FOMO (o FOMO é o app onde saem os sinais da Mandy; nada de "em breve").

Gravar ou regravar: python3 scripts/mandy_tts.py en  e  pt  (chave 'fo' de data/voice_lines.json).
Mais falas = mais itens em LINES (o site aceita qualquer quantidade); o português vai sem algarismos (a voz lê melhor).
Cada fala tem as poses do busto da Mandy (assets/mt/bNN) durante a fala: [[andamento de 0 a 1, pose], ...].
Só poses de frente (na bolinha, as de perfil ficam olhando para o lado): 0 aceno, 5 dedo para cima, 8 pensando,
10 explicando, 12 apresentando, 13 animada, 14 joinha, 17 obrigada.
"""
import re

LANGS = ('en', 'pt')

LINES = [
    {'p': [[0, 0], [.42, 13], [.74, 14]],
     'en': "Hey! Hop into FOMO and see the results for yourself. Just hit the big button.",
     'pt': "Ei! Entra no FOMO e vem ver os resultados com os seus próprios olhos. É só clicar no botão grande."},
    {'p': [[0, 10], [.4, 12], [.76, 17]],
     'en': "My signals go out on FOMO. Come in, follow me, and see how each one played out.",
     'pt': "Eu solto os meus sinais no FOMO. Entra lá, me segue e vê como cada um se saiu."},
    {'p': [[0, 8], [.36, 10], [.74, 14]],
     'en': "Want to see how my calls did? Wins and losses, it's all on FOMO. Hit the button and take a look.",
     'pt': "Quer ver como foram os meus sinais? Acertos e erros, tá tudo no FOMO. Clica no botão e dá uma olhada."},
    {'p': [[0, 5], [.4, 13], [.75, 12]],
     'en': "Here's the thing: FOMO is where it all happens. Come see the results and catch my next signal.",
     'pt': "Olha só: é no FOMO que tudo acontece. Vem ver os resultados e pega o meu próximo sinal."},
    {'p': [[0, 13], [.4, 10], [.76, 17]],
     'en': "Hey you, don't miss the next one! Follow me on FOMO and see every result.",
     'pt': "Ei, você! Não perde o próximo. Me segue no FOMO e acompanha cada resultado."},
]

UI = {
    'en': {'who': 'MANDY', 'role': 'SIGNALS ON FOMO', 'dlg': 'Mandy on FOMO', 'close': 'Close',
           'go': 'ENTER', 'goP': 'OPEN PROFILE', 'sub': 'fomo.family', 'qr': 'SCAN TO FOLLOW',
           'btn': 'Open FOMO', 'von': 'Mute Mandy', 'voff': 'Turn Mandy\'s voice on',
           'ft': 'Signals are not financial advice. FOMO is a third-party app'},
    'pt': {'who': 'MANDY', 'role': 'SINAIS NO FOMO', 'dlg': 'Mandy no FOMO', 'close': 'Fechar',
           'go': 'ENTRAR', 'goP': 'VER PERFIL', 'sub': 'fomo.family', 'qr': 'ESCANEIE PARA SEGUIR',
           'btn': 'Abrir o FOMO', 'von': 'Silenciar a Mandy', 'voff': 'Ligar a voz da Mandy',
           'ft': 'Sinais não são recomendação de investimento. O FOMO é um app de terceiros'},
}


def texts(lang):
    """Todas as falas de um idioma (para o scripts/mandy_tts.py gravar)."""
    return [ln[lang] for ln in LINES]


def _check():
    assert len(LINES) >= 3, 'o dono pediu pelo menos 3 falas'
    for lang in LANGS:
        t = texts(lang)
        assert len(set(t)) == len(t), f'fala repetida em {lang}'
        assert set(UI[lang]) == set(UI['en']), f'UI incompleta em {lang}'
    for ln in LINES:
        assert not re.search(r'\d', ln['pt']), f'algarismo no português: {ln["pt"]}'
        assert ln['p'][0][0] == 0 and all(0 <= f < 1 and 0 <= p < 18 for f, p in ln['p']), ln['p']
        for lang in LANGS:
            assert 'FOMO' in ln[lang], f'a fala tem que falar do FOMO: {ln[lang]}'


_check()

if __name__ == '__main__':
    for lang in LANGS:
        print(lang, len(texts(lang)), 'falas,', sum(len(x) for x in texts(lang)), 'caracteres')
