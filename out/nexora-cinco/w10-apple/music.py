"""The Weight of a Wallet · 10 s · trilha original (96 BPM, Ré maior), estilo Apple: piano de feltro, pad quente,
grave limpo e efeitos físicos pequenos (brilho no cobre, oito toques metálicos nas notas, o grafite que esfria,
o encaixe das médias e uma nota longa na marca). Sem fala: a voz é uma faixa muda só para o master comum."""
import json, os, sys, wave
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=1010)
music, sfx = Bus(), Bus()
BPM = 96; beat = 60 / BPM; eighth = beat / 2


def felt(m, d=2.2, vel=1.0, bright=1.0):
    """piano de feltro: parciais com quedas diferentes, ataque macio e o ruído do martelo abafado"""
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for k, (a, dec) in enumerate(((1, 1.6), (.42, .9), (.2, .5), (.09, .3), (.05, .2))):
        s += a * np.sin(2 * np.pi * f * (k + 1) * (1 + .0004 * k * k) * s_t) * np.exp(-s_t / (dec * (1.2 if m < 60 else .9)))
    s += lp(sy.rng.standard_normal(len(s_t)), 900) * np.exp(-s_t / .01) * .25
    s = lp(s, 2600 * bright + 200)
    return s * env(len(s_t), .006, .35) * vel


def pad(ms, t0, t1, g=1.0, cut=1300):
    p = saw_pad(ms, t1 - t0 + 1.2, a=.9, r=1.1, det=.08, saw=.22, sine=.6)
    music.add(lp(p, cut, 2) * g, t0, gain=1.0)


def tink(f, g=1.0):
    """toque metálico pequeno no cobre"""
    s_t = T(.9); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .35), (2.41, .35, .18), (3.87, .18, .09), (5.9, .08, .05)):
        s += np.sin(2 * np.pi * f * r * s_t) * a * np.exp(-s_t / dd)
    return s * env(len(s_t), .0015, .05) * g


# ---------------------------------------------------------------- harmonia: Dmaj9 · Bm9 · Gmaj9 · Asus4→A · Dmaj9
pad([50, 57, 61, 64], 0.0, 2.6, .55, 900)
pad([47, 54, 57, 61], 2.5, 5.1, .7, 1200)
pad([43, 50, 54, 57, 62], 5.0, 6.5, .75, 1300)
pad([45, 52, 57, 62, 64], 6.45, 7.9, .85, 1500)
pad([50, 57, 61, 64, 69], 7.9, 10.0, .8, 1400)
# grave limpo
for t, m, d in ((1.9, 38, 1.2), (2.5, 35, 2.4), (5.0, 31, 1.4), (6.45, 33, 1.4), (8.5, 26, 1.5)):
    music.add(sub(note(m), d=d, dec=d * .55) * .9, t)
# pulso de piano em colcheias (2,5 → 7,8 s), suave, com os tons do acorde da vez
ARP = {0: [62, 66, 69, 73], 1: [59, 62, 66, 69], 2: [55, 62, 66, 69], 3: [57, 62, 64, 69]}
t = 2.5; i = 0
while t < 7.8:
    bar = 1 if t < 5.0 else (2 if t < 6.45 else 3)
    m = ARP[bar][i % 4]
    vel = .22 + .1 * (i % 2 == 0) + .12 * sy.rng.random()
    vel *= min(1.0, .45 + (t - 2.5) / 3.0)
    music.add(felt(m, 1.2, vel, .7), t, pan=-.25 if i % 2 else .25)
    t += eighth; i += 1
# frases nos títulos
music.add(felt(66, 2.4, .8) + felt(73, 2.4, .5), E['h1a'])
music.add(felt(69, 2.4, .8) + felt(76, 2.4, .45), E['h1b'])
music.add(felt(71, 2.4, .75) + felt(78, 2.4, .4), E['h2'])
music.add(felt(69, 2.6, .9) + felt(73, 2.6, .6) + felt(76, 2.6, .5), E['big'])     # as médias aparecem
# encerramento: uma nota longa sustentada
music.add(felt(62, 2.0, .9) + felt(74, 2.0, .5), E['lockup'][0])
music.add(glass(note(81), 1.8, .5) * .25, E['lockup'][0] + .05, pan=.1)
verb(music, .32, 2.8)

# ---------------------------------------------------------------- efeitos
room = lp(sy.rng.standard_normal(sy.N), 260) * .05 * np.clip(np.minimum(sy.tt / .5, (E["fade"][1] - sy.tt) / .6), 0, 1)
sfx.addst(room, room)
sfx.add(tink(2637, .35), .85, pan=-.3)                                   # brilho que corre no cobre (macro)
sfx.add(whoosh(1.4, 180, 1400, .5), E['reveal'][0] - .1)                  # a câmera recua
SC = [86, 88, 90, 93, 95, 98, 100, 102]                                   # oito toques subindo (pentatônica de Ré)
for k, (ts, m) in enumerate(zip(E['scores'], SC)):
    sfx.add(tink(note(m), .5), ts, pan=-.6 + 1.2 * k / 7)
s_t = T(.8)                                                               # os dois discos fora do top 3 esfriam
cool = np.sin(2 * np.pi * np.cumsum(420 * np.exp(-s_t / .25) + 140) / SR) * np.exp(-s_t / .22) * .5
sfx.add(cool, E['sel'], pan=.55); sfx.add(thock() * .6, E['sel'], pan=.55)
sfx.add(whoosh(.7, 400, 3200, .45)[::-1].copy() * 1.0, E['merge'][0] - .25)  # sobe até as médias
sfx.add(tick(2200, .006) * .7, E['merge'][1], pan=-.2); sfx.add(tick(1760, .006) * .6, E['merge'][1] + .03, pan=.2)  # encaixe
sfx.add(tink(note(93), .4), E['line'][0] + .1)                             # a linha de luz
music.add(np.zeros(1), 0)

# faixa de voz muda (o master comum lê audio/vo_track.wav)
os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
with wave.open(os.path.join(D, 'audio', 'vo_track.wav'), 'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(np.zeros(sy.N, "<i2").tobytes())
master(D, music, sfx, onscreen=(), mus_db=-19, sfx_db=-15, target=-15.0)
