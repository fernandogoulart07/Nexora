"""The Weight of a Wallet · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
Caso didático simulado: ROBINHOOD CHAIN · SIMULATED EXAMPLE."""
FPS = 30
DURATION = 54.0
FRAMES = 1620
NAME = 'NEXORA-The-Weight-of-a-Wallet'
TITLE = 'NEXORA · The Weight of a Wallet · Simulated example (Robinhood Chain)'

SCENES = [
    dict(n=1, img=(0.00, 6.00), vo=(0.50, 5.90), mode='onscreen',
         say='Three wallet links here. Five over there. Which group has higher wallet quality?'),
    dict(n=2, img=(6.00, 14.00), vo=(6.85, 13.60), mode='vo',
         say="I'll open both groups in Nexora and inspect the scores behind their connections."),
    dict(n=3, img=(14.00, 23.00), vo=(15.00, 22.40), mode='onscreen',
         say='This component averages the three highest wallet scores linked to each token.'),
    dict(n=4, img=(23.00, 34.00), vo=(23.55, 31.90), mode='vo',
         say='Ninety-six, ninety-one, and eighty-three average ninety. The second group averages seventy-two.'),
    dict(n=5, img=(34.00, 44.00), vo=(34.60, 43.20), mode='vo',
         say='Wallet quality has a thirty-five percent weight. The token score also uses other factors.'),
    dict(n=6, img=(44.00, 54.00), vo=(44.90, 51.00), mode='onscreen',
         say='Open the token. See which wallets shaped that part of the score.'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 1.05, 'd': 0.95, 'e': 0.85, 'f': 1.1, 'g': 0.8}
TAKES = {1: 'a', 2: 'b', 3: 'e', 4: 'b', 5: 'a', 6: 'g'}
PAUSES = {1: {'here.': 0.28}}
