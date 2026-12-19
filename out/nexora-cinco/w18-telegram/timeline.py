"""NEXORA · Telegram · 15,5 s · tempos (120 BPM: batida 0,5 s) → tl.json.
Cortes: 1,0 (o site: a faixa X · Pons · Telegram · Dex), 3,0 (o Telegram abre no celular: entrar), 5,0 (as novidades),
8,0 (queda: a comunidade conversando), 10,5 (os atalhos: site, FOMO, X), 12,5 (assinatura; a Mandy chama para o Telegram).
Mensagens ilustrativas; celular estilizado."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
DUR = 15.5; FPS = 30
VO = json.load(open(os.path.join(D, 'audio', 'vo.json')))
VO_AT = 12.75
words = [dict(w=w, s=round(VO_AT + s, 3), e=round(VO_AT + e, 3)) for w, s, e in VO['words']]
E = dict(logo=(0.0, 1.0), zoom1=(0.78, 1.04),
         site=(1.0, 3.0), bar=(1.15, 1.6), lock=2.0, cur1=(1.95, 2.35), click1=2.5, zoom2=(2.5, 3.0),
         phone=(3.0, 3.45), fing1=(3.55, 3.85), join=4.0, chat=(4.5, 4.8),
         adm=(5.0, 5.75, 6.5), zoom3=(7.75, 8.0),
         comm=(8.0, 8.5, 9.0, 9.5, 10.0), reply=9.5, react=(8.25, 8.75, 9.25, 10.25),
         links=10.5, fing2=(11.0, 11.35), tapopen=11.5, whip2=(12.25, 12.5),
         end=(12.5, 15.5), words=(12.5, 13.0, 13.5), vo=VO_AT, foot=14.2, out=(15.15, 15.5))
HITS = [(0.0, 1.0), (2.0, .25), (3.0, .6), (4.0, .5), (8.0, 1.0), (10.5, .4), (12.5, .7)]
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=2.0, k='token'), dict(t=2.5, k='swoosh'), dict(t=3.0, k='wallet'),
       dict(t=4.0, k='chime'), dict(t=4.47, k='swoosh'), dict(t=5.0, k='token'), dict(t=6.0, k='rise'), dict(t=7.75, k='swoosh'),
       dict(t=8.0, k='pulse'), dict(t=9.5, k='token'), dict(t=10.5, k='wallet'), dict(t=11.5, k='token'),
       dict(t=12.22, k='swoosh'), dict(t=12.5, k='swell')]
json.dump(dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']),
               words=words, vo=dict(file='audio/vo.wav', at=VO_AT)), open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', DUR, 's · fala em', VO_AT, '→', words[-1]['e'])
