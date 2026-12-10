"""Mandy apresenta o mapa de bolhas · site real gravado quadro a quadro (relógio virtual) · voz, Deep House da rádio do site.
Caminho (dados reais do snapshot da Elysium): entrar no site → rádio em DEEP HOUSE → ligar a Mandy → TALK →
"Bubble map" (50 carteiras; falas 1 e 2 = as do próprio site) → nº 1 (0xE032…2843, 96, 2/3 em $CLU) → $CLU (4 carteiras: 2 seguram, 2 negociaram) →
pergunta digitada "wallet 2" → nº 2 (0x4E99…BC67, 59% em $MARKETS) → $MARKETS (nº 2 e nº 7 seguram mais da metade) →
nº 7 (0xF792…575D, 56% em $MARKETS) → TOP WALLETS → Esc → tchau.
As janelas `vo` são preenchidas pelo timeline.py a partir das durações reais das tomadas."""
FPS = 30
NAME = 'NEXORA-Mandy-Bubble-Map'
TITLE = 'NEXORA · Mandy presents the bubble map'
LANG = 'en'

SCENES = [
    dict(n=1, vo=(0, 99), pose='wave', say="Hi, I'm Mandy, your NEXORA guide. Ask me about any wallet, token or score, or tap a question below."),
    dict(n=2, vo=(0, 99), pose='idle', say="Each sphere is a smart wallet, and its size is the score. Tap one and its token galaxy opens, showing what it holds."),
    dict(n=3, vo=(0, 99), pose='idle', say='This is the number one wallet. A score of ninety-six, and two thirds of its bag is in C.L.U.'),
    dict(n=4, vo=(0, 99), pose='idle', say='Four smart wallets are in C.L.U. Gold lines are still holding. Dashed lines only traded.'),
    dict(n=5, vo=(0, 99), pose='listening', say='You can also just ask me.'),
    dict(n=6, vo=(0, 99), pose='idle', say='Wallet number two put more than half of its bag into Markets.'),
    dict(n=7, vo=(0, 99), pose='idle', say='And wallet number seven did the same. When top wallets agree, I pay attention.'),
    dict(n=8, vo=(0, 99), pose='idle', say='Every bubble opens the next one. Follow it as deep as you want.'),
    dict(n=9, vo=(0, 99), pose='idle', say="Tap any bubble, and I'll explain it."),
    dict(n=10, vo=(0, 99), pose='wave', say='See you on chain!'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.95, 'c': 1.05}
TAKES = {n: 'a' for n in range(1, 11)}
PAUSES = {}
DURATION = 99.0

# janelas reais (escritas pelo timeline.py)
import json as _j, os as _o
try:
    _W = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), 'audio', 'windows.json')))
    for _s in SCENES: _s['vo'] = tuple(_W[str(_s['n'])])
    DURATION = _W['_dur']
except FileNotFoundError:
    pass
FRAMES = int(round(DURATION * FPS))
