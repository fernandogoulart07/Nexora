"""Cabals · A Pattern Worth Reviewing · roteiro e janelas (fonte única para voz, timeline, legendas e áudio)."""
FPS = 30
DURATION = 62.0
FRAMES = 1860
NAME = 'NEXORA-Cabals-Concept-Base-Robinhood'
TITLE = 'NEXORA · Cabals · Concept preview with simulated data (Base and Robinhood Chain)'

SCENES = [
    dict(n=1, img=(0.00, 5.80), vo=(0.50, 5.30), mode='onscreen',
         say='Six wallets arrived early across three simulated launches. Watch their timing.'),
    dict(n=2, img=(5.80, 13.60), vo=(6.35, 12.90), mode='vo',
         say='Imagine a Cabals view in Nexora. Start with twelve wallets across two networks.'),
    dict(n=3, img=(13.60, 21.70), vo=(14.10, 20.95), mode='vo',
         say='Launch A has seven entries in its highlighted window. Follow the wallet IDs.'),
    dict(n=4, img=(21.70, 29.70), vo=(22.35, 28.95), mode='vo',
         say='Launch B changes one address in that early group. Six IDs match.'),
    dict(n=5, img=(29.70, 37.60), vo=(30.30, 36.80), mode='vo',
         say='Launch C changes the extra address again. The same six still line up.'),
    dict(n=6, img=(37.60, 47.20), vo=(38.20, 45.95), mode='onscreen',
         say="The repeated timing flags a cluster worth reviewing. I'd start by opening the swap records."),
    dict(n=7, img=(47.20, 55.40), vo=(47.65, 54.30), mode='vo',
         say='Select a wallet to see its entry time and the launches that produced the flag.'),
    dict(n=8, img=(55.40, 62.00), vo=(55.85, 60.50), mode='onscreen',
         say='If we build it, what evidence would you want next?'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 0.9, 'b': 0.8, 'c': 1.0, 'd': 0.7, 'e': 1.05, 'f': 1.1, 'g': 1.0}
TAKES = {1: 'f', 2: 'a', 3: 'a', 4: 'a', 5: 'b', 6: 'b', 7: 'd', 8: 'd'}
PAUSES = {7: {'time': 0.28}}
