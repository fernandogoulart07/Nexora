"""The Filter · 39 of 482 · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
Dados reais: rodada do radar de 19/12/2026, 00:45 UTC, Robinhood Chain (data/nexora_token_radar.json).
Método misto: as janelas `grok` recebem as tomadas do Grok (grok/*.mp4); sem elas, entra a cena substituta."""
FPS = 30
DURATION = 58.0
FRAMES = 1740
NAME = 'NEXORA-The-Filter-39-of-482'
TITLE = 'NEXORA · The Filter · 39 of 482 · Robinhood Chain'

SCENES = [
    dict(n=1, img=(0.00, 6.00), vo=(0.80, 5.75), mode='vo', grok='A_chuva',
         say='Every day, more than a hundred new tokens start trading on Robinhood Chain.'),
    dict(n=2, img=(6.00, 13.00), vo=(6.60, 12.60), mode='vo',
         say='In one scan, our radar caught four hundred eighty-two. We ran every one through the same filter.'),
    dict(n=3, img=(13.00, 22.50), vo=(13.70, 21.90), mode='vo',
         say='Most were already dead. No buys in the last hour. No real volume. Nothing to sell into.'),
    dict(n=4, img=(22.50, 28.50), vo=(23.10, 28.10), mode='vo', grok='B_inspecao',
         say='Then we open the contract. Honeypots. Hidden taxes. Owner traps.'),
    dict(n=5, img=(28.50, 34.50), vo=(29.10, 33.80), mode='vo',
         say='And real wallets must be able to sell. Not bots.'),
    dict(n=6, img=(34.50, 45.50), vo=(35.20, 44.00), mode='vo', grok='C_venda',
         say='One rule never bends. If the developer sold, even one cent, the token is out. Forever.'),
    dict(n=7, img=(45.50, 53.00), vo=(46.20, 52.50), mode='vo', grok='D_mandy',
         say='Thirty-nine made it. Not a buy signal. Just the short list worth watching.'),
]
LOCKUP = (53.00, 58.00)

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 1.05, 'd': 0.95, 'e': 0.85, 'f': 1.1, 'g': 0.8, 'h': 0.75}
TAKES = {1: 'b', 2: 'b', 3: 'b', 4: 'b', 5: 'b', 6: 'b', 7: 'b'}
PAUSES = {2: {'eighty-two.': 0.3}, 3: {'dead.': 0.15}, 6: {'bends.': 0.35, 'cent,': 0.1, 'out.': 0.3}, 7: {'it.': 0.3}}
