"""NEXORA LIVE · linha do tempo (30 qps, 1920×1080).
Cenas: abertura synthwave → estúdio (telas reais do site) → varredura das carteiras → checagem do token → sinal no
Altcoinist e no FOMO → gráfico subindo → encerramento. Tudo depois da abertura é prévia de conceito com dados simulados.
Saída: tl.json. Uso: python3 timeline.py"""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
FPS, W, H = 30, 1920, 1080

SC = [  # id, início, fim
    ('open', 0.0, 6.0), ('studio', 6.0, 14.4), ('scan', 14.4, 21.6), ('token', 21.6, 28.8),
    ('send', 28.8, 34.2), ('pump', 34.2, 44.4), ('outro', 44.4, 51.6),
]
# fala, início, pose
VO = [(1, 6.5, 'wave'), (2, 10.75, 'idle'), (3, 15.0, 'point'), (4, 22.3, 'idle'), (5, 28.95, 'listening'), (6, 35.6, 'idle'),
      (7, 44.8, 'wave')]
# poses entre as falas (a Mandy entra no estúdio acenando e aponta para o token achado)
POSES = [(6.0, 'wave'), (10.6, 'idle'), (14.9, 'point'), (20.6, 'idle'), (28.8, 'listening'), (33.2, 'idle'), (44.4, 'wave')]
SFX = [(0.05, 'swell'), (2.35, 'swoosh'), (5.85, 'swoosh'), (14.3, 'swoosh'), (16.0, 'wallet'), (16.55, 'wallet'), (17.1, 'wallet'),
       (18.0, 'token'), (21.5, 'swoosh'), (22.55, 'tick'), (24.0, 'tick'), (25.95, 'chime'), (28.7, 'swoosh'), (29.6, 'swoosh'),
       (30.6, 'swoosh'), (31.2, 'chime'), (32.3, 'rise'), (44.3, 'swoosh'), (50.95, 'rev')]

vos = []
for n, t, pose in VO:
    j = json.load(open(os.path.join(D, 'audio', 'takes', f'vo{n}.json')))
    w = [[x, round(t + a, 4), round(t + b, 4)] for x, a, b in j['words']]
    vos.append(dict(n=n, t=t, pose=pose, text=j['text'], words=w, t1=w[-1][2]))
for a, b in zip(vos, vos[1:]):
    assert a['t1'] + .15 < b['t'], (a['n'], a['t1'], b['t'])
DUR = SC[-1][2]
tl = dict(fps=FPS, w=W, h=H, duration=DUR, frames=int(round(DUR * FPS)), scenes=[dict(id=i, t0=a, t1=b) for i, a, b in SC],
          vo=vos, poses=[dict(t=t, pose=p) for t, p in POSES], sfx=SFX, mandy_in=6.0)
json.dump(tl, open(os.path.join(D, 'tl.json'), 'w'), indent=1)
for s in SC: print(f'{s[1]:5.1f}–{s[2]:5.1f}  {s[0]}')
for v in vos: print(f"  fala {v['n']}  {v['t']:5.2f}–{v['t1']:5.2f}  {v['pose']:9s} {v['text']}")
print('duração', DUR, 's ·', tl['frames'], 'quadros')
