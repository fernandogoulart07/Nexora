"""Same Symbol · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
Contratos públicos de WETH: Base (8453) e Robinhood Chain (4663)."""
FPS = 30
DURATION = 46.0
FRAMES = 1380
NAME = 'NEXORA-Same-Symbol'
TITLE = 'NEXORA · Same Symbol · WETH on Base and Robinhood Chain'

SCENES = [
    dict(n=1, img=(0.00, 6.00), vo=(0.70, 5.70), mode='onscreen',
         say="Both cards say WETH. Let's open the details."),
    dict(n=2, img=(6.00, 13.00), vo=(6.60, 12.60), mode='vo',
         say='Open the Base card. The network and token contract are right here.'),
    dict(n=3, img=(13.00, 20.00), vo=(13.60, 19.60), mode='vo',
         say='Switch to Robinhood Chain. WETH has its own contract on this network.'),
    dict(n=4, img=(20.00, 29.00), vo=(21.00, 27.60), mode='onscreen',
         say='When I open a token, I read the network and contract together.'),
    dict(n=5, img=(29.00, 37.00), vo=(29.60, 35.80), mode='vo',
         say="Copy the address from the card for the network you're inspecting."),
    dict(n=6, img=(37.00, 46.00), vo=(38.20, 41.20), mode='onscreen',
         say='Which detail do you check first?'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 1.05, 'd': 0.95, 'e': 0.85, 'f': 1.1, 'g': 0.8, 'h': 0.75}
TAKES = {1: 'b', 2: 'g', 3: 'b', 4: 'g', 5: 'h', 6: 'g'}
PAUSES = {1: {'WETH.': 0.2}}
