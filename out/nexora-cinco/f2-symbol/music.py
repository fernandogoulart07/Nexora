"""Same Symbol · trilha original (72 BPM, Mi menor com nona): piano preparado (cordas com borracha e parafuso), ruído suave de
vidro e silêncio entre os movimentos. Um som agudo no foco do símbolo, trilha quase parada na comparação das fichas,
um clique seco na cópia e uma nota de piano com harmônico de vidro no logo."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'common'))
import synth as sy
from synth import *
TL = json.load(open(os.path.join(D, 'tl.json'))); E = TL['E']
init(TL['duration'], seed=4602)
import synth
music, sfx = Bus(), Bus()
BPM = 72; beat = 60 / BPM; bar = beat * 4
END = E['lockup'][0] - .3


def prep(m, d=1.6, rubber=.0, bolt=.0, bright=1.0):
    """piano preparado: cordas levemente inarmônicas; borracha abafa (decaimento curto), parafuso soma um zumbido metálico"""
    s_t = T(d); f = note(m); B = .0004; s = np.zeros(len(s_t))
    dec = lerp_(1.4, .22, rubber)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        s += np.sin(2 * np.pi * fk * s_t + k) * (1 / k ** 1.25) * np.exp(-s_t * k ** .7 / dec)
    if bolt > 0:
        for r, a in ((3.17, .5), (5.93, .3), (8.4, .18)):
            s += np.sin(2 * np.pi * f * r * s_t) * a * bolt * np.exp(-s_t / .5) * (1 + .3 * np.sin(2 * np.pi * 31 * s_t))
    ham = lp(sy.rng.standard_normal(len(s_t)), 1600) * np.exp(-s_t / .008) * .3
    return lp(s + ham, 4200 * bright) * env(len(s_t), .002, .12)


def lerp_(a, b, k): return a + (b - a) * k


def clink(f0=3520, d=.9, g=1.0):
    """toque de vidro: parciais inarmônicas agudas, decaimento médio"""
    s_t = T(d); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, .35), (2.71, .5, .2), (5.2, .25, .1), (8.1, .12, .06)):
        s += np.sin(2 * np.pi * f0 * r * s_t + r) * a * np.exp(-s_t / dd)
    s += hp(sy.rng.standard_normal(len(s_t)), 6000) * np.exp(-s_t / .0015) * .3
    return s * env(len(s_t), .0005, .05) * g


def slide(d=.9, f0=2500, f1=5200, g=1.0):
    """vidro deslizando: ruído estreito, suave"""
    return bp(whoosh(d, f0, f1, 1.0), 1800, 9000) * g


# ---------------------------------------------------------------- leito de vidro (harmônicos senoidais lentos, quase parado)
CH = [[52, 59, 66, 67], [48, 55, 62, 64], [50, 57, 62, 66], [47, 54, 62, 66]]   # Em(add9) · Cmaj9 · D6/9 · Bm7sus
CL = bar * 2
bed = np.zeros(synth.N); k = 0
while k * CL < END + 2:
    t0 = k * CL; dd = min(CL + 3.0, synth.DUR - t0)
    s_t = T(dd); s = np.zeros(len(s_t))
    for i, m in enumerate(CH[k % 4]):
        s += np.sin(2 * np.pi * note(m + 12) * s_t + i) * (1 + .1 * np.sin(2 * np.pi * (.13 + .05 * i) * s_t))
    s *= env(len(s_t), 2.2, 2.6)
    i0 = int(t0 * SR); bed[i0:i0 + len(s)] += s[:synth.N - i0]; k += 1
bed = lp(bed, 2400)
# quase estático na comparação (20–29 s): o leito fica sozinho, um pouco mais presente
music.add(bed * curve([(0, 0), (.8, .25), (6.0, .3), (6.6, .4), (19.4, .4), (20.2, .42), (28.6, .42), (29.4, .35), (36.6, .35),
                       (37.4, .22), (END, .15), (END + 1.5, 0), (synth.DUR, 0)]) * .05, 0)

# ---------------------------------------------------------------- piano preparado: figura curta em colcheias pontuadas, com pausas
MOT = [(0, 64, 0), (.75, 71, 0), (1.5, 66, 1), (2.5, 67, 0), (3.0, 59, 2)]    # (tempo em batidas, nota, preparação)
PREP = {0: (0, .0), 1: (.7, .0), 2: (.3, .8)}                                  # 0 natural · 1 borracha · 2 parafuso
active = [(0.9, 5.2, .28), (6.6, 12.7, .75), (13.9, 19.6, .7), (29.6, 36.2, .7)]   # silêncio entre movimentos e na comparação
x = 0.0; n = 0
while x < END:
    for a, b, g in active:
        if a <= x < b:
            shift = [0, -4, -2, -5][int(x // CL) % 4]
            for (bt, m, pp) in MOT:
                tt = x + bt * beat
                if tt >= b: continue
                r, bo = PREP[pp]
                music.add(prep(m + shift, 1.8, r, bo), tt + (.008 if pp else 0), pan=(-.3 if m < 65 else .3), gain=.13 * g * (.8 if pp == 2 else 1))
            # baixo do piano, uma vez por compasso
            music.add(prep(40 + shift, 2.6, .35, .0, .6), x, pan=-.05, gain=.12 * g)
    x += bar; n += 1

# ---------------------------------------------------------------- encerramento: nota de piano + harmônico de vidro sobre o logo
LK = E['lockup'][0]
music.add(prep(52, 4.5, 0, 0), LK - .05, gain=.2)
music.add(prep(64, 4.0, 0, .25), LK - .02, pan=.1, gain=.1)
music.add(glass(note(76), 3.8, .6), LK + .05, pan=-.1, gain=.05)

# ---------------------------------------------------------------- efeitos
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'glass':
        sfx.add(clink(3300 + (400 if ev.get('pan', 0) > 0 else 0), .9), t, pan=ev.get('pan', 0), gain=.10)
        sfx.add(clink(4100, .7), t + .06, pan=ev.get('pan', 0) + .1, gain=.05)
    elif k == 'turn':
        sfx.add(slide(1.3, 2200, 5200), t, pan=-.1, gain=.35); sfx.add(clink(2800, .6), t + 1.25, pan=.1, gain=.05)
    elif k == 'sym':     # som agudo no foco do símbolo
        s_t = T(1.6); f = note(100)
        hi = (np.sin(2 * np.pi * f * s_t) + .3 * np.sin(2 * np.pi * f * 2.01 * s_t)) * np.exp(-s_t / .5) * env(len(s_t), .003, .2)
        sfx.add(hi, t, pan=0, gain=.07); sfx.add(clink(5274, .8), t, gain=.06)
    elif k == 'move': sfx.add(slide(1.0, 1600, 4200), t, gain=.45)
    elif k == 'lit': sfx.add(plip(note(ev['m']), .5, .1), t, pan=.15, gain=.17); sfx.add(clink(note(ev['m'] + 24), .5), t, pan=.15, gain=.05)
    elif k == 'tag': sfx.add(thock(), t, pan=-.2, gain=.32); sfx.add(plip(note(ev['m']), .45, .09), t + .02, pan=-.2, gain=.15)
    elif k == 'band':     # a faixa opaca do endereço entra inteira
        sfx.add(slide(.45, 3000, 1600), t - .05, pan=.2, gain=.5); sfx.add(thock(), t + .35, pan=.2, gain=.3)
        for i in range(4): sfx.add(tick(2600 + 180 * i, .003), t + .42 + .05 * i, pan=-.3 + .2 * i, gain=.12)
    elif k == 'hinge': sfx.add(slide(1.2, 1400, 4800), t, pan=-.35, gain=.35); sfx.add(prep(47, 1.5, .8, 0, .7), t + .6, pan=-.3, gain=.08)
    elif k == 'seat':     # encaixe de borda
        sfx.add(click(1, 3600), t, pan=-.3, gain=.18); sfx.add(thock(), t + .01, pan=-.3, gain=.14); sfx.add(clink(3900, .6), t + .02, pan=-.3, gain=.05)
    elif k == 'focus':
        s_t = T(.9); sw = np.sin(2 * np.pi * note(83) * s_t) * np.sin(np.pi * s_t / .9) ** 2
        sfx.add(sw, t, gain=.03)
    elif k == 'copy':     # clique seco
        s_t = T(.08); c = hp(sy.rng.standard_normal(len(s_t)), 2500) * np.exp(-s_t / .004) + np.sin(2 * np.pi * 1900 * s_t) * np.exp(-s_t / .008) * .6
        sfx.add(c, t, pan=-.15, gain=.6); sfx.add(thock(), t, pan=-.15, gain=.4)
    elif k == 'copied': sfx.add(plip(note(88), .4, .08), t + .05, pan=-.15, gain=.15); sfx.add(plip(note(95), .4, .08), t + .13, pan=-.15, gain=.12)
    elif k == 'orbit': sfx.add(slide(3.4, 900, 2600, .8), t, pan=.2, gain=.7)
    elif k == 'glint':
        s_t = T(1.4); sh = bp(sy.rng.standard_normal(len(s_t)), 5000, 12000) * np.sin(np.pi * s_t / 1.4) ** 2
        sfx.add(sh, t, pan=-.4, gain=.07); sfx.add(sh[::-1], t + .06, pan=.4, gain=.07)
        sfx.add(clink(4400, 1.2), t + .5, pan=0, gain=.05)
    elif k == 'lockup': pass
verb(music, .26, 2.8); verb(sfx, .18, 2.0)
ons = [(s['vo'][0], s['vo'][1]) for s in TL['scenes'] if s['mode'] == 'onscreen']
print('voz − música nas falas em quadro (dB):', master(D, music, sfx, onscreen=ons))
