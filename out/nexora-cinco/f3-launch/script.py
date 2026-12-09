"""Minutes After Launch · roteiro e janelas (fonte única para voz, timeline, legendas e áudio).
Caso didático simulado na Base: TOKEN A, abertura da pool 14:00:00 UTC, Wallet A 14:02:14, Wallet B 14:17:40."""
FPS = 30
DURATION = 52.0
FRAMES = 1560
NAME = 'NEXORA-Minutes-After-Launch'
TITLE = 'NEXORA · Minutes After Launch · Base simulated replay'

SCENES = [
    dict(n=1, img=(0.00, 6.00), vo=(0.80, 5.60), mode='onscreen',
         say='How soon after launch did each wallet enter?'),
    dict(n=2, img=(6.00, 14.00), vo=(6.70, 13.40), mode='vo',
         say='Start at pool open. Then select the first observed swap for each wallet.'),
    dict(n=3, img=(14.00, 23.00), vo=(14.90, 22.30), mode='onscreen',
         say='Set the same starting point. Now we can measure both entries in minutes after open.'),
    dict(n=4, img=(23.00, 32.00), vo=(23.80, 31.00), mode='vo',
         say='Wallet A appears two minutes and fourteen seconds after the pool opened.'),
    dict(n=5, img=(32.00, 43.00), vo=(32.70, 41.40), mode='vo',
         say='Wallet B entered at seventeen minutes and forty seconds. The gap is fifteen minutes and twenty-six seconds.'),
    dict(n=6, img=(43.00, 52.00), vo=(43.80, 48.80), mode='onscreen',
         say='Open the timeline to see when the activity happened.'),
]

VOICE = dict(id='kPzsL2i3teMYv0FxEYQ6', name='Brittney', model='eleven_multilingual_v2')
SPEEDS = {'a': 1.0, 'b': 0.9, 'c': 1.05, 'd': 0.95, 'e': 0.85, 'f': 1.1, 'g': 0.8, 'h': 0.75}
TAKES = {1: 'g', 2: 'b', 3: 'g', 4: 'b', 5: 'b', 6: 'g'}
PAUSES = {}
