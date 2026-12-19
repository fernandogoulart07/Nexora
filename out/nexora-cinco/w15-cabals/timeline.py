"""NEXORA CABALS · 15,5 s · tempos (120 BPM: batida 0,5 s) → tl.json. A fala da Mandy entra em VO_AT e o "test." cai em 10,5."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
DUR = 15.5; FPS = 30
VO = json.load(open(os.path.join(D, 'audio', 'vo.json')))
w_test = next(w for w in VO['words'] if w[0].startswith('test'))
VO_AT = round(10.5 - w_test[1], 3)
words = [dict(w=w, s=round(VO_AT + s, 3), e=round(VO_AT + e, 3)) for w, s, e in VO['words']]
E = dict(logo=(0.0, 1.0), zoom1=(0.78, 1.04),
         cases=(1.0, 3.5), type=(1.15, 1.75), sweep=(1.0, 1.9), lock=2.0, chips=(2.25, 2.5, 2.75), cur1=(2.45, 2.92), click1=3.0, zoom2=(3.0, 3.5),
         board=(3.5, 4.5), strings=(3.55, 4.15), whip1=(4.5, 4.75),
         clues=(4.5, 8.0), lanes=(4.7, 5.35), checks=(5.0, 5.25, 5.5, 5.75, 6.0, 6.25), stamp=6.5, toast=7.25, zoom3=(7.75, 8.0),
         mandy=(8.0, 13.0), vo=VO_AT, test=10.5, whip2=(12.75, 13.0),
         end=(13.0, 15.5), words=(13.0, 13.5), test2=14.0, foot=14.35, out=(15.15, 15.5))
HITS = [(0.0, 1.0), (2.0, .25), (3.5, .6), (6.5, 1.0), (8.0, 1.0), (10.5, .45), (13.0, .7), (14.0, .7)]
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=2.0, k='token'), dict(t=3.0, k='swoosh'), dict(t=3.5, k='wallet'),
       dict(t=4.47, k='swoosh'), dict(t=6.2, k='rise'), dict(t=6.5, k='err'), dict(t=7.25, k='token'), dict(t=7.75, k='swoosh'),
       dict(t=8.0, k='pulse'), dict(t=12.72, k='swoosh'), dict(t=13.0, k='swell'), dict(t=14.0, k='wallet')]
SIM = dict(case='CABALA-HOOD-007', score=87, wallets=6, tokens=3, bought='$41.2K', kind='SYNCHRONIZED ENTRY')
json.dump(dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']), sim=SIM,
               words=words, vo=dict(file='audio/vo.wav', at=VO_AT)), open(os.path.join(D, 'tl.json'), 'w'), indent=1)
print('ok', DUR, 's · fala em', VO_AT, '→', words[-1]['e'])
