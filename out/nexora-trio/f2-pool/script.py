"""Inside the Pool · roteiro e janelas (fonte única para voz, timeline, legendas e áudio)."""
FPS = 30
DURATION = 50.0
FRAMES = 1500
NAME = 'NEXORA-Inside-the-Pool-Robinhood'
TITLE = 'NEXORA · Inside the Pool · PONS/WETH on Robinhood Chain (Dec 08, 2026)'

SCENES = [
    dict(n=1, img=(0.00, 5.20), vo=(0.45, 4.90), mode='onscreen',
         say='I opened one Pons pool. Here are the two numbers I checked.',
         sub='I opened one PONS pool.\nHere are the two numbers I checked.'),
    dict(n=2, img=(5.20, 11.90), vo=(5.70, 11.35), mode='vo',
         say='This is Pons paired with wrapped ether on Robinhood Chain.',
         sub='This is PONS paired with wrapped ether\non Robinhood Chain.'),
    dict(n=3, img=(11.90, 18.30), vo=(12.35, 17.85), mode='vo',
         say='Volume adds up the trades in the previous twenty-four hours.',
         sub='Volume adds up the trades\nin the previous 24 hours.'),
    dict(n=4, img=(18.30, 26.75), vo=(18.90, 26.00), mode='onscreen',
         say='The same pool showed one point one six million dollars in liquidity at the snapshot.',
         sub='The same pool showed $1.16 million\nin liquidity at the snapshot.'),
    dict(n=5, img=(26.75, 34.50), vo=(27.30, 33.85), mode='vo',
         say='Volume covers a window. Liquidity is a reading at one point in time.',
         sub='Volume covers a window.\nLiquidity is a reading at one point in time.'),
    dict(n=6, img=(34.50, 42.70), vo=(35.10, 42.05), mode='vo',
         say='Open the source to check the network, the token contract, and the exact pool.',
         sub='Open the source to check the network,\nthe token contract, and the exact pool.'),
    dict(n=7, img=(42.70, 50.00), vo=(43.25, 47.70), mode='onscreen',
         say='Which number would you check first?',
         sub='Which number would you check first?'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 0.8, 'd': 0.72, 'e': 0.8, 'f': 0.8, 'g': 0.72}
TAKES = {1: 'c', 2: 'f', 3: 'g', 4: 'c', 5: 'c', 6: 'b', 7: 'g'}
PAUSES = {5: {'window.': 0.12}, 7: {'check': 0.22}}
