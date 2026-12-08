"""Follow the Swap · roteiro e janelas (fonte única para voz, timeline, legendas e áudio)."""
FPS = 30
DURATION = 54.0
FRAMES = 1620
NAME = 'NEXORA-Follow-the-Swap-Base'

SCENES = [
    dict(n=1, img=(0.00, 5.20), vo=(0.55, 4.80), mode='onscreen',
         say="I followed one swap on Base. Here's where it led.",
         sub="I followed one swap on Base.\nHere's where it led."),
    dict(n=2, img=(5.20, 11.40), vo=(5.65, 10.95), mode='vo',
         say='I opened this wallet and selected the swap for Virtual.',
         sub='I opened this wallet\nand selected the swap for VIRTUAL.'),
    dict(n=3, img=(11.40, 18.90), vo=(12.00, 18.10), mode='vo',
         say='The wallet called a router, and the swap went through Aerodrome.',
         sub='The wallet called a router,\nand the swap went through Aerodrome.'),
    dict(n=4, img=(18.90, 27.20), vo=(19.55, 25.90), mode='onscreen',
         say='The same receipt shows what left the wallet and what came back.',
         sub='The same receipt shows what left the wallet\nand what came back.'),
    dict(n=5, img=(27.20, 36.80), vo=(27.95, 35.85), mode='vo',
         say='Wrapped ether went to the pool. A little under one hundred thirty-three Virtual came back.',
         sub='Wrapped ether went to the pool.\nA little under 133 VIRTUAL came back.'),
    dict(n=6, img=(36.80, 45.00), vo=(37.20, 43.95), mode='vo',
         say='Both movements share one transaction hash. Open it to check the amounts.',
         sub='Both movements share one transaction hash.\nOpen it to check the amounts.'),
    dict(n=7, img=(45.00, 54.00), vo=(45.65, 51.20), mode='onscreen',
         say='Pick a wallet. Follow a swap. Open the evidence.',
         sub='Pick a wallet. Follow a swap.\nOpen the evidence.'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')

# tomadas escolhidas (tag → velocidade) e pausas extras depois da palavra indicada
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 0.8, 'd': 0.72}
TAKES = {1: 'b', 2: 'd', 3: 'c', 4: 'd', 5: 'c', 6: 'c', 7: 'c'}
PAUSES = {3: {'router,': 0.25}, 5: {'pool.': 0.15}, 7: {'wallet.': 0.30, 'swap.': 0.30}}
TITLE = 'NEXORA · Follow the Swap · Base (Dec 08, 2026)'
