"""Das bolhas à compra · 32 s · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
O caminho até um token bom, com a estética do site: a galáxia das 50 smart wallets (bolhas, tamanho = score) →
a wallet nº 1 aberta com os tokens que ela segura → o TOKEN B aparece em 9 das 50 → mapa de convicção do token
(entradas cedo, liquidez, sem cabala) → TRADE → Trade on Altcoinist → o bot no Telegram compra $50 em um toque.
Dados simulados (o mesmo TOKEN B do filme Token Hunter); o bot é uma maquete estilizada (ILLUSTRATIVE SIMULATION)."""
FPS = 30
DURATION = 32.0
FRAMES = 960
NAME = 'NEXORA-Bubbles-to-Altcoinist-32s'
TITLE = 'NEXORA · From wallet bubbles to a buy on Altcoinist · 32 s'
LANG = 'en'

SCENES = [
    dict(n=1, vo=(1.00, 4.90), mode='onscreen', pose='listening', say='Every bubble is a smart wallet. Bigger means a higher score.'),
    dict(n=2, vo=(5.30, 6.80), mode='onscreen', pose='listening', say="Let's open the top one."),
    dict(n=3, vo=(9.50, 13.15), mode='onscreen', pose='listening', say='Token B keeps showing up. Nine top wallets are holding it.'),
    dict(n=4, vo=(14.70, 19.40), mode='onscreen', pose='listening', say="Early entries, real liquidity, and no cabal. That's a good one."),
    dict(n=5, vo=(19.75, 22.00), mode='onscreen', pose='listening', say='Tap Trade, then Altcoinist.'),
    dict(n=6, vo=(24.30, 25.95), mode='onscreen', pose='listening', say="One tap, and it's yours."),
    dict(n=7, vo=(28.10, 29.20), mode='onscreen', pose='wave', say='Happy hunting!'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.95, 'c': 1.05}
TAKES = {1: 'a', 2: 'a', 3: 'a', 4: 'b', 5: 'a', 6: 'a', 7: 'a'}
PAUSES = {}
