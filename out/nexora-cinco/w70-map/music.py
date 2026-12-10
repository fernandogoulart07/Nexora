"""Mandy apresenta o mapa de bolhas · trilha = a estação DEEP HOUSE da rádio do site (122 BPM, Lá menor: Am7 · Fmaj7 · Cmaj7 · G7),
renderizada fora do navegador com o mesmo motor e a mesma cadeia de efeitos (music_render.js → audio/deephouse.wav).
No clique de "initialize" ela entra abafada (filtro passa-baixa subindo) e abre por inteiro no clique em DEEP HOUSE,
que cai no 1º compasso de um ciclo de 4 acordes. Efeitos sintetizados em cada ação; a música abaixa quando a Mandy fala (master).
Uso: python3 music.py   (antes: node music_render.js 110 audio/deephouse.f32 e o ffmpeg para audio/deephouse.wav)"""
import json, os, sys, wave
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']; DUR = TL['duration']
init(DUR, seed=7070); N = sy.N
music, sfx = Bus(), Bus()
BAR = TL['bar']; DROP = TL['drop']

# ---------------------------------------------------------------- Deep House do site
with wave.open(os.path.join(D, 'audio', 'deephouse.wav')) as f:
    sw, ch, fr = f.getsampwidth(), f.getnchannels(), f.getframerate(); raw = f.readframes(f.getnframes())
assert fr == SR and ch == 2
if sw == 3:
    b3 = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
    x = ((b3[:, 0] | b3[:, 1] << 8 | b3[:, 2] << 16) << 8 >> 8).astype(np.float64) / 2 ** 23
else:
    x = np.frombuffer(raw, '<i2' if sw == 2 else '<i4').astype(np.float64) / (32767 if sw == 2 else 2 ** 31)
x = x.reshape(-1, 2)
OFF = DROP - (.05 + 4 * BAR)                      # o compasso 4 do arquivo (início de um ciclo de acordes) cai no clique em DEEP HOUSE
i0 = int(round(-OFF * SR))                        # OFF < 0: o vídeo começa no meio do arquivo
mL, mR = x[i0:i0 + N, 0], x[i0:i0 + N, 1]
mL = np.pad(mL, (0, N - len(mL))); mR = np.pad(mR, (0, N - len(mR)))
# antes do clique em DEEP HOUSE: abafada, filtro subindo de 260 Hz a 1,1 kHz, e um pouco mais baixa
pre = (sy.tt >= E['init']) & (sy.tt < DROP)
fc = np.geomspace(260, 1100, N)
blk = 1024; fL, fR = np.zeros(N), np.zeros(N)
a, b = int(E['init'] * SR), int(DROP * SR) + 4096
for i in range(a, min(b, N), blk):
    k = (i - a) / max(1, b - a); f0 = 260 * (1100 / 260) ** k
    sos = butter(2, f0, btype='low', fs=SR, output='sos')
    j0 = max(0, i - 8192)
    fL[i:i + blk] = sosfilt(sos, mL[j0:i + blk])[-len(mL[i:i + blk]):]
    fR[i:i + blk] = sosfilt(sos, mR[j0:i + blk])[-len(mR[i:i + blk]):]
xf = np.clip((sy.tt - DROP) / .012, 0, 1)                                     # troca seca no compasso (é o clique)
fade_in = np.clip((sy.tt - E['init']) / 1.2, 0, 1) ** 2
pre_g = 10 ** (-4 / 20)
gL = (fL * pre_g * (1 - xf) + mL * xf) * fade_in
gR = (fR * pre_g * (1 - xf) + mR * xf) * fade_in
# fim: some junto com o cartão (filtro descendo nos últimos 3 s)
t_end0 = DUR - 3.2
tail = sy.tt >= t_end0
if tail.any():
    j = int(t_end0 * SR); seg = slice(j, N)
    lpL, lpR = np.zeros(N - j), np.zeros(N - j)
    for i in range(0, N - j, blk):
        k = i / max(1, N - j); f0 = 12000 * (500 / 12000) ** k
        sos = butter(2, f0, btype='low', fs=SR, output='sos'); s0 = max(0, i - 8192)
        lpL[i:i + blk] = sosfilt(sos, gL[j + s0:j + i + blk])[-len(lpL[i:i + blk]):]
        lpR[i:i + blk] = sosfilt(sos, gR[j + s0:j + i + blk])[-len(lpR[i:i + blk]):]
    g = np.linspace(1, 0, N - j) ** 1.6
    gL[seg] = lpL * g; gR[seg] = lpR * g
music.addst(gL, gR)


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


def riser(d, f0, f1, g=1.0):
    w = whoosh(d, f0, f1, 1.0); e = np.linspace(0, 1, len(w)) ** 2.2
    return w / (np.sin(np.linspace(0, np.pi, len(w))) ** 2 + .05) * e * .05 * g


def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts); out = np.zeros(n)
    for o, p in parts: i = int(o * SR); out[i:i + len(p)] += p
    return out


Am = [69, 72, 76, 79]
room = lp(sy.rng.standard_normal(sy.N), 300) * .035 * np.clip(np.minimum(sy.tt / .6, (DUR - .2 - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
for t, k in TL['sfx']:
    if k == 'init':      # "click to initialize": clique, sopro que abre e vidro (o logo acende)
        sfx.add(mix((0, key(1.0, 1900)), (0, thock() * .5), (.05, whoosh(1.6, 150, 1400, .55)), (.6, glass(587.33, 2.6, .7) * .1),
                    (.9, glass(880.0, 2.2, .6) * .07)), t, pan=.1)
    elif k == 'tick':
        sfx.add(mix((0, key(.9, 2000)), (0, thock() * .45)), t, pan=.3)
    elif k == 'menu':    # menu da rádio abre + subida até o clique em DEEP HOUSE
        sfx.add(whoosh(.35, 700, 3200, .4), t, pan=.35)
        sfx.add(riser(DROP - t - .02, 260, 5200, .9), t + .02, pan=.2)
    elif k == 'drop':    # DEEP HOUSE: clique, grave e um brilho
        sfx.add(mix((0, key(1.1, 1800)), (0, thock() * .7), (0, boom(.85)), (.02, whoosh(1.2, 4200, 300, .35)),
                    (.03, bell(81, 1.6, .16)), (.06, bell(88, 1.4, .1))), t, pan=.25)
    elif k == 'power':   # liga a Mandy
        sfx.add(mix((0, key(1.0, 1900)), (0, thock() * .55), (.02, whoosh(.9, 200, 2600, .5)), (.25, glass(1046.5, 1.8, .7) * .12),
                    (.32, glass(1318.5, 1.6, .5) * .08)), t, pan=-.5)
    elif k == 'open':    # abre o terminal
        sfx.add(mix((0, key(1.0, 1900)), (0, thock() * .6), (.03, whoosh(1.1, 180, 1800, .7)), (.08, boom(.35, 1.0)),
                    (.4, bell(76, 1.6, .14)), (.47, bell(83, 1.4, .1))), t, pan=-.2)
    elif k == 'mapopen':  # o mapa sobe: sopro e as bolhas acendendo em sequência
        sfx.add(whoosh(1.0, 2600, 320, .6), t - .2, pan=.1)
        for j in range(8): sfx.add(plip(note(81 + [0, 3, 5, 7, 10, 12, 15, 17][j]), .35, .06) * .16, t + .25 + j * .07, pan=-.3 + .08 * j)
    elif k == 'node':    # clique numa bolha: o mapa recentraliza
        sfx.add(mix((0, key(1.0, 1800)), (0, thock() * .6), (.02, whoosh(.75, 300, 2400, .42)),
                    (.18, plip(note(84), .3, .06) * .28), (.26, plip(note(91), .3, .06) * .2)), t, pan=.15)
    elif k == 'key':
        sfx.add(key(.55 + .25 * sy.rng.random(), 2300 + 500 * sy.rng.random()), t, pan=-.15)
    elif k == 'send':
        sfx.add(mix((0, key(.9, 1900)), (.03, plip(1318.5, .2, .05) * .4), (.1, plip(1760, .25, .06) * .3)), t, pan=-.1)
    elif k == 'close':   # Esc: o mapa fecha
        sfx.add(mix((0, key(.8, 1700)), (.01, whoosh(.8, 2600, 260, .55))), t, pan=.1)
    elif k == 'card':    # cartão final
        sfx.add(mix((0, bell(81, 2.6, .5)), (.08, bell(88, 2.4, .36)), (.16, bell(93, 2.2, .26)), (0, glass(1760, 2.0, .5) * .12),
                    (0, whoosh(1.4, 200, 1200, .4))), t, pan=0)
verb(sfx, .18, 2.2)

on = [tuple(v) for k, v in TL['W'].items() if not k.startswith('_')]
r = master(D, music, sfx, onscreen=on, mus_db=float(os.environ.get('MUSDB', 4)), sfx_db=float(os.environ.get('SFXDB', -14)),
           duck_db=float(os.environ.get('DUCK', 5)), onscreen_db=float(os.environ.get('ONS', 2)), target=-15.0)
print('voz − música por fala (dB):', r)
