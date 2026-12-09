"""Ask Mandy · 10 s · trilha original (92 BPM, Dó menor → Mi bemol maior): pad cobalto, pulso suave de sintetizador,
teclado macio na digitação, um toque de confirmação na resposta, três tons quentes para as posições, uma onda
única para as cinco ligações de atividade e um acorde longo na marca. Sem fala."""
import json, os, sys, wave
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=1105)
music, sfx = Bus(), Bus()
BPM = 92; beat = 60 / BPM; s16 = beat / 4


def pad(ms, t0, t1, g=1.0, cut=1200):
    p = saw_pad(ms, t1 - t0 + 1.2, a=.8, r=1.1, det=.09, saw=.24, sine=.55)
    music.add(lp(p, cut, 2) * g, t0)


def key(g=1.0, f=2600):
    """tecla macia (mecânica abafada)"""
    s_t = T(.06)
    c = bp(sy.rng.standard_normal(len(s_t)), f * .6, f * 1.5) * np.exp(-s_t / .005) * .6
    c += np.sin(2 * np.pi * (210 + 40 * sy.rng.random()) * s_t) * np.exp(-s_t / .012) * .5
    return c * g


def bell(m, d=1.4, g=1.0):
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .9), (2, .3, .5), (3.01, .14, .3), (4.2, .06, .15)):
        s += np.sin(2 * np.pi * f * r * s_t) * a * np.exp(-s_t / dd)
    return s * env(len(s_t), .003, .1) * g


# harmonia: Cm9 · Abmaj7 · Ebmaj9 (marca)
pad([48, 55, 58, 62], 0.0, 3.4, .6, 900)
pad([44, 51, 55, 60], 3.3, 6.1, .7, 1200)
pad([51, 58, 62, 65, 70], 6.0, 8.6, .75, 1500)
pad([39, 51, 58, 62, 67], 8.55, 10.0, .85, 1300)
for t, m, d in ((0.5, 36, 2.6), (3.38, 32, 2.6), (6.0, 39, 2.4), (8.62, 27, 1.4)):
    music.add(sub(note(m), d=d, dec=d * .5) * .9, t)
# pulso em semicolcheias, discreto, do envio até o mapa
ARP = [60, 63, 67, 70, 72, 70, 67, 63]
t = 1.0; i = 0
while t < 8.3:
    base = [0, 0, 0, 0] if t < 3.38 else ([-4, -4, -4, -4] if t < 6.0 else [3, 3, 3, 3])
    m = ARP[i % 8] + base[0]
    g = (.10 + .05 * (i % 4 == 0)) * min(1, .3 + (t - 1.0) / 2.5) * (1 - .5 * (1 - min(1, abs(t - E['trans'][0]) / .6)))
    music.add(lp(pluck(note(m + 12), d=.25, dec=14, h2=.25), 3500) * g, t, pan=-.3 if i % 2 else .3)
    t += s16; i += 1
verb(music, .3, 2.6)

room = lp(sy.rng.standard_normal(sy.N), 300) * .04 * np.clip(np.minimum(sy.tt / .6, (9.8 - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
sfx.add(whoosh(1.1, 120, 900, .35), 0.0)                                      # o terminal acende
for k, ts in enumerate(E['keys']):
    ch = TL['q'][k]
    sfx.add(key(.32 if ch != ' ' else .45, 2300 + 600 * sy.rng.random()), ts, pan=-.15 + .3 * sy.rng.random())
sfx.add(key(.6, 1700) + np.pad(plip(1568, .3, .05) * .3, (0, 0))[:len(key())], E['send'])   # enviar
sfx.add(whoosh(.5, 600, 3000, .3), E['send'] + .02, pan=-.4)
sfx.add(bell(84, 1.2, .5) + np.pad(bell(91, 1.2, .35), (int(.07 * SR), 0))[:int(1.2 * SR)], E['ans'])  # confirmação curta
for k, ts in enumerate(E['rows']): sfx.add(tick(2400 - 200 * k, .004) * .35, ts, pan=.5)
sfx.add(tick(1900, .005) * .4, E['btn'], pan=.5)
sfx.add(thock() * .7, E['tap'], pan=.55)
sfx.add(whoosh(.75, 2400, 300, .35), E['trans'][0])                            # o anel se fecha no token
sfx.add(bell(79, 1.5, .45), E['tok'])
for k, (ts, m) in enumerate(zip(E['hold'], [75, 79, 82])):                     # três posições, três tons quentes
    sfx.add(bell(m, 1.3, .42), ts, pan=.25 + .1 * k)
wave_ = np.zeros(int(1.2 * SR))                                                # cinco ligações: uma onda só
w = whoosh(1.0, 300, 2600, .4); wave_[:len(w)] += w
for k in range(5):
    p = plip(note(87 + [0, 3, 7, 10, 12][k]), .5, .08) * .18; i0 = int(k * .05 * SR); wave_[i0:i0 + len(p)] += p
sfx.add(wave_, E['act'] - .05, pan=-.35)
music.add(bell(87, 2.0, .3), E['lockup'][0] + .05, pan=.1)

os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
with wave.open(os.path.join(D, 'audio', 'vo_track.wav'), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(np.zeros(sy.N, '<i2').tobytes())
master(D, music, sfx, onscreen=(), mus_db=-19, sfx_db=-14, target=-15.0)
