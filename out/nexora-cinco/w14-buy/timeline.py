"""Find · Check · Buy · 14,5 s · tempos (fonte única para a imagem e o som). 120 BPM: uma batida = 0,5 s, um compasso = 2 s.
Sem voz. Cortes na batida: 1,0 (entra a galáxia), 3,5 (zoom brusco na carteira), 4,5 (chicote para o token),
8,0 (queda da música: o celular entra), 12,0 (assinatura). Dados simulados; o bot é uma maquete estilizada."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
DUR = 14.5; FPS = 30
E = dict(
    logo=(0.0, 1.0), zoom1=(0.78, 1.04),                       # NEXORA com glitch → atravessa o logo
    find=(1.0, 3.5), type=(1.1, 1.7), sweep=(1.0, 2.0), lock=2.0, chips=(2.25, 2.5, 2.75), cur1=(2.45, 2.92), click1=3.0,
    zoom2=(3.0, 3.5),                                          # zoom brusco na bolha nº 1
    wallet=(3.5, 4.5), ring=(3.5, 4.0), rowhot=4.0, click2=4.25,
    whip1=(4.5, 4.75),                                         # chicote para o token
    token=(4.5, 8.0), chart=(4.7, 5.4), checks=(5.0, 5.25, 5.5, 5.75, 6.0, 6.25), stamp=6.5, btn=6.75, copied=7.25, click3=7.2,
    zoom3=(7.75, 8.0),
    phone=(8.0, 8.55), paste=8.6, typing=(8.95, 9.25), card=9.25, kb=9.5, finger=(9.6, 9.95), tap=10.0, buying=10.0, bought=10.5,
    whip2=(11.75, 12.0),
    end=(12.0, 14.5), words=(12.0, 12.5, 13.0), foot=13.3, out=(14.15, 14.5),
)
HITS = [(0.0, 1.0), (2.0, .25), (3.5, .6), (6.5, 1.0), (8.0, 1.0), (10.5, .35), (12.0, .7)]   # tremida de câmera (tempo, força)
SFX = [dict(t=0.0, k='pulse'), dict(t=.76, k='swoosh'), dict(t=2.0, k='wallet'), dict(t=3.0, k='swoosh'), dict(t=4.47, k='swoosh'),
       dict(t=6.5, k='wallet'), dict(t=6.2, k='rise'), dict(t=7.25, k='token'), dict(t=7.75, k='swoosh'), dict(t=8.0, k='pulse'),
       dict(t=10.0, k='token'), dict(t=10.5, k='chime'), dict(t=11.72, k='swoosh'), dict(t=12.0, k='swell')]
SIM = dict(wallet='0x7a3c…91f2', score=88.4, closed=17, win=71, x2=6, realized=18.2,
           token='TOKEN B', ca='0x9f3c…e21a', fdv=48_000, liq=12_400, vol=31_000, smart=9, sellers=42, holders=210, burn=4,
           buy=0.05, got=1_240_000)
json.dump(dict(fps=FPS, duration=DUR, frames=int(round(DUR * FPS)), E=E, hits=HITS, sfx=sorted(SFX, key=lambda d: d['t']), sim=SIM),
          open(os.path.join(D, 'tl.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', DUR, 's ·', len(SFX), 'efeitos')
