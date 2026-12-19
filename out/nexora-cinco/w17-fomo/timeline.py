"""NEXORA · Mandy on FOMO · 15,5 s · tempos (120 BPM: batida 0,5 s) → tl.json.
Cortes: 1,0 (o site e o menu), 3,0 (cartão MANDY NO FOMO: ela fala), 6,0 (o celular: perfil e sinais), 8,0 (queda: a compra),
10,5 (a comunidade), 13,0 (assinatura). A fala entra em 3,15 e termina antes do clique em ENTER (5,75). Dados simulados; celular estilizado."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
DUR = 15.5; FPS = 30
VO = json.load(open(os.path.join(D, 'audio', 'vo.json')))
w_fomo = next(w for w in VO['words'] if w[0].startswith('FOMO'))
VO_AT = 3.15
words = [dict(w=w, s=round(VO_AT + s, 3), e=round(VO_AT + e, 3)) for w, s, e in VO['words']]
E = dict(logo=(0.0, 1.0), zoom1=(0.78, 1.04),
         site=(1.0, 3.0), menu=(1.1, 1.6), lock=2.0, cur1=(1.95, 2.35), click1=2.5, zoom2=(2.5, 3.0),
         card=(3.0, 6.0), vo=VO_AT, btn=5.45, cur2=(5.25, 5.62), click2=5.75, whip1=(5.75, 6.0),
         phone=(5.8, 6.3), fing1=(6.2, 6.42), follow=6.5, sigs=(6.75, 7.0, 7.25), fing2=(7.3, 7.5), tapsig=7.6, zoom3=(7.75, 8.0),
         detail=8.0, fing3=(8.4, 8.65), tapbuy=8.75, sheet=8.8, pick=9.1, fing4=(9.2, 9.4), confirm=9.5, bought=10.0,
         comm=10.5, msgs=(10.65, 10.9, 11.15, 11.4, 11.65), pin=11.15, whip2=(12.75, 13.0),
         end=(13.0, 15.5), words=(13.0, 13.5, 14.0), foot=14.35, out=(15.15, 15.5))
HITS = [(0.0, 1.0), (2.0, .25), (3.0, .6), (6.0, .6), (8.0, 1.0), (10.0, .4), (10.5, .3), (13.0, .7)]
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=2.0, k='token'), dict(t=2.5, k='swoosh'), dict(t=3.0, k='wallet'),
       dict(t=5.72, k='swoosh'), dict(t=6.2, k='rise'), dict(t=6.5, k='token'), dict(t=7.75, k='swoosh'), dict(t=8.0, k='pulse'),
       dict(t=8.75, k='token'), dict(t=9.5, k='wallet'), dict(t=10.0, k='chime'), dict(t=10.26, k='swoosh'), dict(t=11.15, k='token'),
       dict(t=12.72, k='swoosh'), dict(t=13.0, k='swell')]
SIM = dict(token='$TOKEN A', wallets=9, buy='0.05 ETH')
json.dump(dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']), sim=SIM,
               words=words, vo=dict(file='audio/vo.wav', at=VO_AT)), open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', DUR, 's · fala em', VO_AT, '→', words[-1]['e'])
