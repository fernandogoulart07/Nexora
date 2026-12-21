"""Falas da Mandy na CARTEIRA DO DEV (Fase AF, 21/12/2026), nos dois idiomas.

Pedido do dono: "com a Mandy conversando também: na hora que abre, falando: o dev nunca vendeu, ou então o dev vendeu;
gera algumas falas em inglês e português (o dev vendeu, o dev não vendeu, o dev queimou); veja só as informações;
alguma coisa bem simples, que caiba nos APIs que eu tenho".

Quando o mapa abre, a Mandy fala uma sequência curta escolhida pelos FATOS do mapa (scripts/dev_wallet.js, nxDvTalk):
abertura (OPEN na 1ª vez da visita, depois INTRO) → veredito (CLEAN, SOLD, SIDE) → até 2 detalhes → fecho (LIST ou HINT).
As falas são genéricas, sem números: os números ficam escritos nas etiquetas e na história (a voz gravada não muda de
token para token, e a cota da ElevenLabs é curta: ~4,5 mil caracteres até 03/01/2027). As mesmas gravações narram o vídeo.

Gravar: python3 scripts/mandy_tts.py en  e  pt  (chave 'dv' de data/voice_lines.json). O português vai sem algarismos.
Poses do busto (assets/mt/bNN) durante a fala: [[andamento de 0 a 1, pose], ...]. Só poses de frente:
0 aceno, 5 dedo para cima, 8 pensando, 10 explicando, 12 apresentando, 13 animada, 14 joinha, 17 obrigada.
"""
import re

LANGS = ('en', 'pt')

# chave -> variações (o site sorteia "de saquinho" entre as variações da mesma chave)
LINES = {
    'open': [{'p': [[0, 0], [.5, 12]], 'en': "New on NEXORA: the dev wallet map.", 'pt': "Novidade na NEXORA: o mapa da carteira do dev."}],
    'intro': [
        {'p': [[0, 8]], 'en': "Let me check this dev's wallet.", 'pt': "Deixa eu ver a carteira desse dev."},
        {'p': [[0, 10]], 'en': "Scanning the dev's moves.", 'pt': "Vasculhando os movimentos do dev."},
    ],
    'clean': [
        {'p': [[0, 14]], 'en': "The dev never sold. Not one cent.", 'pt': "O dev nunca vendeu. Nem um centavo."},
        {'p': [[0, 13], [.5, 14]], 'en': "Clean: this dev never sold a single token.", 'pt': "Limpo: esse dev nunca vendeu nenhum token."},
        {'p': [[0, 13]], 'en': "Good news: the dev never sold.", 'pt': "Boa notícia: o dev nunca vendeu."},
    ],
    'sold': [
        {'p': [[0, 5]], 'en': "The dev sold. This token is out.", 'pt': "O dev vendeu. Esse token tá fora."},
        {'p': [[0, 8], [.45, 5]], 'en': "Red flag: the dev sold.", 'pt': "Alerta: o dev vendeu."},
    ],
    'side': [{'p': [[0, 8], [.45, 5]], 'en': "The dev sold through a side wallet. Out.", 'pt': "O dev vendeu por uma carteira lateral. Tá fora."}],
    'spread': [{'p': [[0, 10], [.6, 5]], 'en': "He spread tokens to other wallets, and they sold.", 'pt': "Ele espalhou tokens em outras carteiras, e elas venderam."}],
    'serial': [{'p': [[0, 5], [.5, 10]], 'en': "His money came from a wallet that launched other tokens.", 'pt': "O dinheiro dele veio de uma carteira que já lançou outros tokens."}],
    'funded': [{'p': [[0, 10]], 'en': "Before launching, he got funds from another wallet.", 'pt': "Antes de lançar, ele recebeu dinheiro de outra carteira."}],
    'burn': [{'p': [[0, 12]], 'en': "He burned part of his tokens.", 'pt': "Ele queimou parte dos tokens."}],
    'burnall': [{'p': [[0, 13]], 'en': "He burned everything he kept.", 'pt': "Ele queimou tudo o que tinha."}],
    'lock': [{'p': [[0, 10], [.55, 14]], 'en': "He locked tokens in a contract. That's not a sale.", 'pt': "Ele travou tokens num contrato. Isso não é venda."}],
    'buy': [{'p': [[0, 12]], 'en': "And he kept buying after the launch.", 'pt': "E ele continuou comprando depois do lançamento."}],
    'big': [{'p': [[0, 5]], 'en': "Heads up: he still holds a big share.", 'pt': "Atenção: ele ainda segura uma fatia grande."}],
    'sideok': [{'p': [[0, 14]], 'en': "His side wallets didn't sell either.", 'pt': "As carteiras laterais também não venderam."}],
    'nobuy': [{'p': [[0, 10]], 'en': "He launched without buying any.", 'pt': "Ele lançou sem comprar nada."}],
    'list': [{'p': [[0, 17]], 'en': "Only clean devs make the NEXORA list.", 'pt': "Só dev limpo entra na lista da NEXORA."}],
    'hint': [{'p': [[0, 12]], 'en': "Tap any bubble for the details.", 'pt': "Toque numa bolha para ver os detalhes."}],
}

UI = {
    'en': {'who': 'MANDY', 'role': 'DEV CHECK', 'von': 'Mute Mandy', 'voff': "Turn Mandy's voice on", 'again': 'Hear Mandy again',
           'scan': 'CHECKING', 'cases': 'REAL CASES', 'casesT': 'Real cases from the chain: why a token is out (or in)',
           'back': 'BACK TO'},
    'pt': {'who': 'MANDY', 'role': 'CHECAGEM DO DEV', 'von': 'Silenciar a Mandy', 'voff': 'Ligar a voz da Mandy', 'again': 'Ouvir a Mandy de novo',
           'scan': 'CHECANDO', 'cases': 'CASOS REAIS', 'casesT': 'Casos reais da blockchain: por que um token fica fora (ou entra)',
           'back': 'VOLTAR PARA'},
}


def texts(lang):
    """Todas as falas de um idioma (para o scripts/mandy_tts.py gravar)."""
    return [ln[lang] for group in LINES.values() for ln in group]


def _check():
    for lang in LANGS:
        t = texts(lang)
        assert len(set(t)) == len(t), f'fala repetida em {lang}'
        assert set(UI[lang]) == set(UI['en']), f'UI incompleta em {lang}'
    for group in LINES.values():
        for ln in group:
            assert not re.search(r'\d', ln['pt']), f'algarismo no português: {ln["pt"]}'
            assert ln['p'][0][0] == 0 and all(0 <= f < 1 and 0 <= p < 18 for f, p in ln['p']), ln['p']


_check()

if __name__ == '__main__':
    for lang in LANGS:
        print(lang, len(texts(lang)), 'falas,', sum(len(x) for x in texts(lang)), 'caracteres')
