"""NEXORA · Top Tokens · 14,5 s · tempos (fonte única para a imagem e o som). 120 BPM: uma batida = 0,5 s, um compasso = 2 s.
Sem voz. Cortes na batida: 1,0 (mapa de tokens + radar), 3,5 (galáxia do $TOKEN A), 8,0 (queda: abre o B, o C e o D
seguindo a mesma carteira), 11,0 (rede dos quatro), 12,0 (assinatura). Dados simulados; tokens fictícios ($TOKEN A…)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
DUR = 14.5; FPS = 30
E = dict(
    logo=(0.0, 1.0), zoom1=(0.78, 1.04),
    map=(1.0, 3.5), type=(1.1, 1.7), pops=(1.0, 1.9), radar=(1.25, 1.75), lock=2.0, chips=(2.25, 2.5, 2.75), cur1=(2.45, 2.92),
    click1=3.0, zoom2=(3.0, 3.5),
    gal=(3.5, 8.0), ring1=(3.55, 4.2), lines=(3.75, 4.45), ring2=(4.3, 4.9), head=(4.0, 7.6), checks=(5.0, 5.25, 5.5, 5.75, 6.0, 6.25),
    cur2=(5.95, 6.35), click2=6.45, card=6.5, toast=7.25, zoom3=(7.75, 8.0),
    opens=(8.0, 9.0, 10.0), net=11.0, whip2=(11.75, 12.0),
    end=(12.0, 14.5), words=(12.0, 12.5, 13.0), foot=13.3, out=(14.15, 14.5),
)
HITS = [(0.0, 1.0), (2.0, .25), (3.5, .6), (6.5, .8), (8.0, 1.0), (9.0, .35), (10.0, .35), (11.0, .5), (12.0, .7)]
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=2.0, k='token'), dict(t=3.0, k='swoosh'), dict(t=3.5, k='wallet'),
       dict(t=6.2, k='rise'), dict(t=6.5, k='wallet'), dict(t=7.25, k='token'), dict(t=7.75, k='swoosh'), dict(t=8.0, k='pulse'),
       dict(t=9.0, k='wallet'), dict(t=10.0, k='token'), dict(t=10.76, k='swoosh'), dict(t=11.72, k='swoosh'), dict(t=12.0, k='swell')]
SIM = dict(token='$TOKEN A', wallets=12, holding=9, fdv='$84K', liq='$21K', vol='$63K', age='31H',
           wallet='0x91ad…07ce', rank=4, score=81.2)
json.dump(dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']), sim=SIM),
          open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', DUR, 's ·', len(SFX), 'efeitos')
