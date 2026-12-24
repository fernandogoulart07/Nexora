"""Falas e textos da tela PREMIUM da Mandy (21/12/2026), nos dois idiomas.

Pedido do dono: "para a pessoa digitar no terminal, a Mandy vai falar: para você digitar no terminal, você precisa ter…
aí eu já te dou o suporte dos tokens. Para usar o Dev Bubble Map, o mapa vai mostrar 3 tokens de graça; os outros, quando a
pessoa clicar, vai aparecer uma tela da Mandy falando que ele precisa ser premium, precisa ter quantidade de token. Para
colocar token na fila também. […] exigir que a pessoa tenha pelo menos 250 mil tokens."

Cada fala é escolhida pelo motivo da tela (scripts/premium.js): TYPE (digitar no terminal ou na caixinha), DEV (mapa do dev
fora dos 3 grátis, ou um caso real), QUEUE (fila do scan), LOW (carteira conectada com saldo menor), OK (liberado).
O número sai por extenso no português (a voz lê melhor); na tela, o mínimo aparece com algarismos no bloco do requisito.

Voz: chave 'pr' de data/voice_lines.json. Em 21/12/2026 a cota da ElevenLabs acabou (sobravam 21 caracteres até
03/01/2027): sem gravação, a Mandy fala só com o texto (as palavras acendem no tempo estimado). Para gravar depois:
python3 scripts/mandy_tts.py en  e  pt  (custo: ~600 caracteres de texto, mais a conversão Raquel → Jessica no português).
Poses do busto (assets/mt/bNN), só de frente: 0 aceno, 5 dedo para cima, 8 pensando, 10 explicando, 12 apresentando,
13 animada, 14 joinha, 17 obrigada.
"""
import re

LANGS = ('en', 'pt')

LINES = {
    'type': [{'p': [[0, 5], [.5, 12]],
              'en': "To type in the terminal, you need to hold 250,000 NEXORA. Then I'll give you full token support.",
              'pt': "Para digitar no terminal, você precisa ter duzentos e cinquenta mil NEXORA. Aí eu já te dou o suporte dos tokens."}],
    'dev': [{'p': [[0, 12], [.45, 5]],
             'en': "Three dev maps are free. To open all the others, hold 250,000 NEXORA in your wallet.",
             'pt': "Três mapas do dev são grátis. Para abrir todos os outros, tenha duzentos e cinquenta mil NEXORA na carteira."}],
    'queue': [{'p': [[0, 10], [.5, 5]],
               'en': "Putting a token in the scan queue is premium. Hold 250,000 NEXORA and I'll analyse it for you.",
               'pt': "Colocar token na fila do scan é premium. Tenha duzentos e cinquenta mil NEXORA e eu analiso para você."}],
    'files': [{'p': [[0, 12], [.45, 5]],
               'en': "Some of my files are open to everyone. This one opens when you hold 250,000 NEXORA in your wallet.",
               'pt': "Alguns dos meus arquivos são abertos para todos. Este abre com duzentos e cinquenta mil NEXORA na sua carteira."}],
    'low': [{'p': [[0, 8], [.5, 12]],
             'en': "Your wallet doesn't have enough NEXORA yet. You can buy it on Pons.",
             'pt': "Sua carteira ainda não tem NEXORA suficiente. Dá para comprar na Pons."}],
    'ok': [{'p': [[0, 13], [.4, 14]],
            'en': "Premium unlocked. Let's go!",
            'pt': "Premium liberado. Bora!"}],
}

UI = {
    'en': {
        'who': 'MANDY', 'role': 'PREMIUM ACCESS', 'title': 'NEXORA PREMIUM',
        'need': 'Hold at least {min} ${sym} in your wallet', 'needS': 'No payment and no signature: I only read the balance.',
        'perks': 'WHAT PREMIUM UNLOCKS',
        'p_type': 'Type in the terminal: questions, token and wallet addresses',
        'p_dev': 'Every DEV WALLET map ({free} are free)', 'p_queue': 'Put tokens and wallets in the SCAN QUEUE', 'p_files': 'All the MANDY FILES, new ones every day',
        'st_none': 'No wallet connected.', 'st_check': 'Reading the ${sym} balance of {a}…',
        'st_low': '{a} holds {bal} ${sym}. {miss} more to unlock.', 'st_ok': '{a} holds {bal} ${sym}.',
        'st_err': 'Could not read the balance now. Try again in a moment.',
        'connect': 'CONNECT WALLET', 'change': 'CHANGE WALLET', 'retry': 'CHECK AGAIN', 'buy': 'BUY ${sym} ON PONS ↗',
        'later': 'NOT NOW', 'go': 'CONTINUE ›', 'unlocked': 'PREMIUM UNLOCKED', 'copy': 'COPY CA', 'copied': 'COPIED',
        'von': 'Mute Mandy', 'voff': "Turn Mandy's voice on", 'again': 'Hear Mandy again', 'close': 'Close',
        'ph_term': 'Premium: hold {min} ${sym} to type · tap to unlock',
        'ph_box': 'Premium: {min} ${sym} to type · tap here',
        'free': 'FREE', 'lock': 'PREMIUM', 'badge': 'PREMIUM ✓',
        'toast_ok': '✓ PREMIUM UNLOCKED · {bal} ${sym}', 'opening': 'Opening the wallet window…',
    },
    'pt': {
        'who': 'MANDY', 'role': 'ACESSO PREMIUM', 'title': 'NEXORA PREMIUM',
        'need': 'Tenha pelo menos {min} ${sym} na carteira', 'needS': 'Sem pagamento e sem assinatura: eu só leio o saldo.',
        'perks': 'O QUE O PREMIUM LIBERA',
        'p_type': 'Digitar no terminal: perguntas, endereços de token e de carteira',
        'p_dev': 'Todos os mapas da CARTEIRA DO DEV ({free} são grátis)', 'p_queue': 'Colocar tokens e carteiras na FILA DO SCAN', 'p_files': 'Todos os MANDY FILES, com casos novos todo dia',
        'st_none': 'Nenhuma carteira conectada.', 'st_check': 'Lendo o saldo de ${sym} de {a}…',
        'st_low': '{a} tem {bal} ${sym}. Faltam {miss} para liberar.', 'st_ok': '{a} tem {bal} ${sym}.',
        'st_err': 'Não deu para ler o saldo agora. Tente de novo em instantes.',
        'connect': 'CONECTAR CARTEIRA', 'change': 'TROCAR CARTEIRA', 'retry': 'CONFERIR DE NOVO', 'buy': 'COMPRAR ${sym} NA PONS ↗',
        'later': 'AGORA NÃO', 'go': 'CONTINUAR ›', 'unlocked': 'PREMIUM LIBERADO', 'copy': 'COPIAR CA', 'copied': 'COPIADO',
        'von': 'Silenciar a Mandy', 'voff': 'Ligar a voz da Mandy', 'again': 'Ouvir a Mandy de novo', 'close': 'Fechar',
        'ph_term': 'Premium: tenha {min} ${sym} para digitar · toque para liberar',
        'ph_box': 'Premium: {min} ${sym} para digitar · toque aqui',
        'free': 'GRÁTIS', 'lock': 'PREMIUM', 'badge': 'PREMIUM ✓',
        'toast_ok': '✓ PREMIUM LIBERADO · {bal} ${sym}', 'opening': 'Abrindo a janela da carteira…',
    },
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
