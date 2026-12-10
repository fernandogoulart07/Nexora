"""Mandy apresenta a rádio · trilha = as próprias estações do site, renderizadas fora do navegador com o mesmo motor e a mesma
cadeia de efeitos (render_station.js → audio/st/NN.f32, uma por trecho, com a última nota agendada no clique seguinte).
As trocas imitam o nxRSet do site: no clique o ganho cai (constante de .12 s), 380 ms depois o agendador recomeça na estação
nova (1ª nota em clique + .46) e o ganho sobe de volta (constante de .6 s); as caudas de eco e reverb da anterior seguem no bus.
No clique de "initialize" a NEXORA FM entra abafada (passa-baixa subindo) e abre por inteiro no "skip intro".
Efeitos sintetizados em cada ação; a música abaixa quando a Mandy fala (master).
Uso: python3 music.py   (antes, um arquivo por trecho de tl.json['ST'] = [1ª nota, estação, clique], i = 0, 1, 2…:
  node render_station.js "ESTAÇÃO" PARA+3.5 audio/st/0i.f32 PARA, com PARA = clique seguinte + .1 − (1ª nota − .05);
  no último trecho, PARA = duração − (1ª nota − .05))"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
init(DUR, seed=8080); N = sy.N
music, sfx = Bus(), Bus()
ST = TL['ST']                                      # [1ª nota, estação, clique]

# ---------------------------------------------------------------- estações do site
# volumes: o site já equilibra as estações (RMS ~.02–.05); aqui metade da diferença até a mediana é corrigida,
# para a troca não dar saltos grandes de volume no vídeo
segs = []
for i, (s, name, tc) in enumerate(ST):
    x = np.fromfile(os.path.join(D, 'audio', 'st', f'{i:02d}.f32'), np.float32).astype(np.float64).reshape(-1, 2)
    stop = (ST[i + 1][2] + .1 - (s - .05)) if i + 1 < len(ST) else DUR
    r = np.sqrt(np.mean(x[:int(min(stop, 4) * SR)] ** 2)); segs.append((s - .05, x, r, name))
med = float(np.median([r for _, _, r, _ in segs]))
mL, mR = np.zeros(N), np.zeros(N)
for off, x, r, name in segs:
    g = (med / r) ** .5
    i0 = int(round(off * SR)); n = min(len(x), N - i0)
    mL[i0:i0 + n] += x[:n, 0] * g; mR[i0:i0 + n] += x[:n, 1] * g
    print(f'{name:14s} {20 * np.log10(g):+.1f} dB')

# ganho do bus, como o do site (normalizado em 1 = .55)
gb = np.zeros(N); tt = sy.tt
a = tt >= E['init']; gb[a] = 1 - np.exp(-(tt[a] - E['init']) / .5)        # entrada no "initialize"
for _, name, tc in ST[1:]:
    j = int(tc * SR); v = gb[j]
    seg = (tt >= tc) & (tt < tc + .38); gb[seg] = v * np.exp(-(tt[seg] - tc) / .12)
    v1 = v * np.exp(-.38 / .12); seg = tt >= tc + .38
    gb[seg] = 1 + (v1 - 1) * np.exp(-(tt[seg] - tc - .38) / .6)
mL *= gb; mR *= gb

# intro: abafada, filtro subindo de 280 Hz a 2,4 kHz até o "skip intro", e abre em 0,35 s
blk = 1024; fL, fR = mL.copy(), mR.copy()
a, b = int(E['init'] * SR), int((E['skip'] + .4) * SR)
for i in range(a, min(b, N), blk):
    k = min(1, (i - a) / max(1, int((E['skip'] - E['init']) * SR))); f0 = 280 * (2400 / 280) ** k
    sos = butter(2, f0, btype='low', fs=SR, output='sos'); j0 = max(0, i - 8192)
    fL[i:i + blk] = sosfilt(sos, mL[j0:i + blk])[-len(mL[i:i + blk]):]
    fR[i:i + blk] = sosfilt(sos, mR[j0:i + blk])[-len(mR[i:i + blk]):]
xf = np.clip((tt - E['skip']) / .35, 0, 1)
pre_g = np.where(tt < E['skip'] + .35, 10 ** (-3 / 20), 1.0)
mL = fL * pre_g * (1 - xf) + mL * xf; mR = fR * pre_g * (1 - xf) + mR * xf

# fim: some junto com o cartão (filtro descendo nos últimos 3,2 s)
t_end0 = DUR - 3.2; j = int(t_end0 * SR)
lpL, lpR = np.zeros(N - j), np.zeros(N - j)
for i in range(0, N - j, blk):
    k = i / max(1, N - j); f0 = 12000 * (500 / 12000) ** k
    sos = butter(2, f0, btype='low', fs=SR, output='sos'); s0 = max(0, i - 8192)
    lpL[i:i + blk] = sosfilt(sos, mL[j + s0:j + i + blk])[-len(lpL[i:i + blk]):]
    lpR[i:i + blk] = sosfilt(sos, mR[j + s0:j + i + blk])[-len(lpR[i:i + blk]):]
g = np.linspace(1, 0, N - j) ** 1.6
mL[j:] = lpL * g; mR[j:] = lpR * g
music.addst(mL, mR)


# ---------------------------------------------------------------- efeitos
def key(g=1.0, f=2600):
    s_t = T(.06)
    c = bp(sy.rng.standard_normal(len(s_t)), f * .6, f * 1.5) * np.exp(-s_t / .005) * .6
    c += np.sin(2 * np.pi * (210 + 40 * sy.rng.random()) * s_t) * np.exp(-s_t / .012) * .5
    return c * g


def bell(m, d=1.4, g=1.0):
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for r, a_, dd in ((1, 1, .9), (2, .3, .5), (3.01, .14, .3), (4.2, .06, .15)):
        s += np.sin(2 * np.pi * f * r * s_t) * a_ * np.exp(-s_t / dd)
    return s * env(len(s_t), .003, .1) * g


def boom(g=1.0, d=1.6):
    s_t = T(d)
    return np.sin(2 * np.pi * 42 * s_t * (1 + 1.2 * np.exp(-s_t / .05))) * np.exp(-s_t / .5) * env(len(s_t), .002, .3) * g


def tune(g=1.0):
    """troca de estação: chiado de sintonia curto (faixa estreita varrendo para cima) e um bipe"""
    d = .22; s_t = T(d); n = sy.rng.standard_normal(len(s_t)); out = np.zeros(len(s_t)); blk_ = 512
    for i in range(0, len(s_t), blk_):
        f0 = 900 * (3800 / 900) ** (i / len(s_t))
        out[i:i + blk_] = bp(n[max(0, i - 2048):i + blk_], f0 * .8, f0 * 1.25)[-len(out[i:i + blk_]):]
    out *= np.sin(np.linspace(0, np.pi, len(s_t))) ** 1.5 * .5
    return out * g


def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts); out = np.zeros(n)
    for o, p in parts: i = int(o * SR); out[i:i + len(p)] += p
    return out


room = lp(sy.rng.standard_normal(sy.N), 300) * .035 * np.clip(np.minimum(sy.tt / .6, (DUR - .2 - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
for t, k in TL['sfx']:
    if k == 'init':      # "click to initialize": clique, sopro que abre e vidro (o logo acende)
        sfx.add(mix((0, key(1.0, 1900)), (0, thock() * .5), (.05, whoosh(1.6, 150, 1400, .55)), (.6, glass(587.33, 2.6, .7) * .1),
                    (.9, glass(880.0, 2.2, .6) * .07)), t, pan=.1)
    elif k == 'tick':
        sfx.add(mix((0, key(.9, 2000)), (0, thock() * .45)), t, pan=.3)
    elif k == 'power':   # liga a Mandy
        sfx.add(mix((0, key(1.0, 1900)), (0, thock() * .55), (.02, whoosh(.9, 200, 2600, .5)), (.25, glass(1046.5, 1.8, .7) * .12),
                    (.32, glass(1318.5, 1.6, .5) * .08)), t, pan=-.5)
    elif k == 'open':    # abre o terminal
        sfx.add(mix((0, key(1.0, 1900)), (0, thock() * .6), (.03, whoosh(1.1, 180, 1800, .7)), (.08, boom(.35, 1.0)),
                    (.4, bell(76, 1.6, .14)), (.47, bell(83, 1.4, .1))), t, pan=-.2)
    elif k == 'key':
        sfx.add(key(.55 + .25 * sy.rng.random(), 2300 + 500 * sy.rng.random()), t, pan=-.15)
    elif k == 'send':
        sfx.add(mix((0, key(.9, 1900)), (.03, plip(1318.5, .2, .05) * .4), (.1, plip(1760, .25, .06) * .3)), t, pan=-.1)
    elif k == 'close':   # Esc: o terminal fecha e a página volta
        sfx.add(mix((0, key(.8, 1700)), (.01, whoosh(.9, 2600, 240, .6)), (.12, boom(.25, 1.0))), t, pan=.1)
    elif k == 'menu':    # abre a lista das 19 estações: sopro curto e as linhas acendendo
        sfx.add(whoosh(.45, 600, 3000, .42), t, pan=.35)
        for j_ in range(6): sfx.add(plip(note(84 + [0, 2, 4, 7, 9, 12][j_]), .3, .05) * .12, t + .12 + j_ * .045, pan=.2 + .05 * j_)
    elif k == 'station':  # toca numa estação
        sfx.add(mix((0, key(1.0, 2000)), (0, thock() * .55), (.01, tune(.55)), (.2, plip(note(93), .25, .05) * .18)), t, pan=.35)
    elif k == 'star':    # ★ favorita: brilho subindo
        sfx.add(mix((0, key(.9, 2200)), *[(.03 + .05 * j_, plip(note(88 + m), .4, .08) * .2) for j_, m in enumerate((0, 4, 7, 12))],
                    (.18, glass(2093.0, 1.4, .5) * .08)), t, pan=.4)
    elif k == 'close2':  # fecha a lista
        sfx.add(mix((0, key(.8, 1800)), (.01, whoosh(.5, 2800, 500, .38))), t, pan=.35)
    elif k == 'card':    # cartão final
        sfx.add(mix((0, bell(81, 2.6, .5)), (.08, bell(88, 2.4, .36)), (.16, bell(93, 2.2, .26)), (0, glass(1760, 2.0, .5) * .12),
                    (0, whoosh(1.4, 200, 1200, .4))), t, pan=0)
verb(sfx, .18, 2.2)

on = [tuple(v) for k, v in TL['W'].items() if not k.startswith('_')]
r = master(D, music, sfx, onscreen=on, mus_db=float(os.environ.get('MUSDB', 4)), sfx_db=float(os.environ.get('SFXDB', -14)),
           duck_db=float(os.environ.get('DUCK', 4.5)), onscreen_db=float(os.environ.get('ONS', 1.5)), target=-15.0)
print('voz − música por fala (dB):', r)
