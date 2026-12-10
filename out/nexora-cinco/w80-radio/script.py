"""Mandy apresenta as rádios da NEXORA · site real gravado quadro a quadro (relógio virtual), voz Brittney, as estações
tocando de verdade (renderizadas fora do navegador com o mesmo motor da rádio do site).
Caminho: entrar no site (NEXORA FM tocando) → ligar a Mandy → TALK (saudação do site) → digitar "play some music"
(resposta real do site, falas 1 e 2) → Esc → a Mandy na página aponta para a rádio → menu RADIO STATIONS →
LO-FI BEATS → SYNTHWAVE → DEEP HOUSE → TECHNO → METAL → AKU AKU BEAT → ORCHESTRAL → NY → estrela em CITY POP →
fecha o menu → seta › (volta para a NEXORA FM, a original) → tchau.
As janelas `vo` são preenchidas pelo timeline.py a partir das durações reais das tomadas."""
FPS = 30
NAME = 'NEXORA-Mandy-Radio'
TITLE = 'NEXORA · Mandy presents the radio'
LANG = 'en'

SCENES = [
    dict(n=1, vo=(0, 99), pose='wave', say="Hey. Fifty wallets, hundreds of tokens, no noise. Where do you want to start?"),
    dict(n=2, vo=(0, 99), pose='idle', say="Tap the radio at the top: nineteen stations, all original and made live in your browser. Nexora FM is my favorite."),
    dict(n=3, vo=(0, 99), pose='point', say="Right up here. Let me play you a few."),
    dict(n=4, vo=(0, 99), pose='idle', say="Lo-fi, for slow research."),
    dict(n=5, vo=(0, 99), pose='idle', say="Synthwave, for late night charts."),
    dict(n=6, vo=(0, 99), pose='idle', say="Deep house, when the wallets start moving."),
    dict(n=7, vo=(0, 99), pose='idle', say="Techno, for launch day."),
    dict(n=8, vo=(0, 99), pose='idle', say="Metal, when a chart goes vertical."),
    dict(n=9, vo=(0, 99), pose='idle', say="An island beat, to catch your breath."),
    dict(n=10, vo=(0, 99), pose='idle', say="Orchestral, for the big moves."),
    dict(n=11, vo=(0, 99), pose='idle', say="And New York rap, for the grind."),
    dict(n=12, vo=(0, 99), pose='point', say="Tap a star to keep a station. The arrows play your favorites."),
    dict(n=13, vo=(0, 99), pose='idle', say="And this one is the original. Nexora FM."),
    dict(n=14, vo=(0, 99), pose='wave', say="Pick a station, and keep hunting. See you on chain!"),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.95, 'c': 1.05, 's1': 1.0}
TAKES = {**{n: 'a' for n in range(1, 15)}, 11: 's1'}   # 11: a tomada 'a' engoliu o "And"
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
