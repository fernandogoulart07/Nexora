"""Mandy, Token Hunter · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
Conversa simulada no terminal da Mandy: ela procura tokens em Robinhood Chain, Base e Elysium,
descarta o ruído (poeira, robô, cabala) e mostra três finalistas. Dados simulados, rotulados na tela."""
FPS = 30
DURATION = 32.0
FRAMES = 960
NAME = 'NEXORA-Mandy-Token-Hunter-32s'
TITLE = 'NEXORA · Mandy, Token Hunter · Simulated data'
LANG = 'en'

# janelas das falas (s); tomadas escolhidas em TAKES
SCENES = [
    dict(n=1, vo=(0.90, 3.50), mode='onscreen', pose='listening', say="Hey, I'm Mandy. What are we hunting today?"),
    dict(n=2, vo=(6.30, 9.70), mode='onscreen', pose='listening', say='On it. Scanning Robinhood Chain, Base and Elysium.'),
    dict(n=3, vo=(10.05, 14.40), mode='onscreen', pose='listening', say='Skipping the noise. Dust, bots, and a cabal buying in the same block.'),
    dict(n=4, vo=(14.75, 19.80), mode='onscreen', pose='listening', say='Three made the cut. Token B leads: nine smart wallets, all in early.'),
    dict(n=5, vo=(21.20, 24.60), mode='onscreen', pose='listening', say='A hundred and twelve thousand. Healthy for its size.'),
    dict(n=6, vo=(28.30, 29.60), mode='onscreen', pose='wave', say='Happy hunting!'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.95, 'c': 1.05}
TAKES = {1: 'b', 2: 'a', 3: 'a', 4: 'b', 5: 'b', 6: 'b'}
PAUSES = {}
