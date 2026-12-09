"""Inside a Position · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
Composição local simulada na Robinhood Chain: Wallet A com quatro posições rastreadas
(Asset A $240 · B $120 · C $90 · D $50 = $500 TRACKED; 48% · 24% · 18% · 10%)."""
FPS = 30
DURATION = 56.0
FRAMES = 1680
NAME = 'NEXORA-Inside-a-Position'
TITLE = 'NEXORA · Inside a Position · Robinhood Chain simulated portfolio'

SCENES = [
    dict(n=1, img=(0.00, 7.00), vo=(0.75, 6.85), mode='onscreen',
         say='This position is worth two hundred forty dollars. How much of the tracked wallet is that?'),
    dict(n=2, img=(7.00, 15.00), vo=(7.80, 14.40), mode='vo',
         say='Open Asset A, then follow the holding link to Wallet A.'),
    dict(n=3, img=(15.00, 24.00), vo=(15.90, 23.30), mode='onscreen',
         say='The four positions shown here add up to five hundred dollars.'),
    dict(n=4, img=(24.00, 35.00), vo=(25.00, 31.00), mode='vo',
         say='The first position makes up forty-eight percent of that tracked value.'),
    dict(n=5, img=(35.00, 45.00), vo=(35.80, 44.30), mode='vo',
         say='Select the coral slice to open the position that contributes most to this view.'),
    dict(n=6, img=(45.00, 56.00), vo=(45.90, 52.40), mode='onscreen',
         say='Open a wallet to see how each position fits into the portfolio.'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 1.05, 'd': 0.95, 'e': 0.85, 'f': 1.1, 'g': 0.8, 'h': 0.75}
TAKES = {1: 'a', 2: 'g', 3: 'g', 4: 'g', 5: 'g', 6: 'g'}
PAUSES = {}
