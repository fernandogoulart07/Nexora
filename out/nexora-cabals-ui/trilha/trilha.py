"""Trilha da demonstração da NEXORA CABALS: música original (84 BPM, Dó menor, clima noir/detetive, mesma paleta do filme
Cabals) + efeitos sonoros em cada ação registrada na gravação (events.json). Tudo sintetizado aqui, sem amostras de terceiros.
Uso: python3 trilha.py EVENTOS.json SAIDA.wav [corte_inicial_s] [duração_s]"""
import json, os, re, subprocess, sys
import numpy as np
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'nexora-trio', 'common'))
import synth as sy
from synth import T, note, env, lp, hp, bp, saw_pad, pluck, sub, kick, hat, click, tick, thock, glass, plip, whoosh, chime, Bus, verb, _wr, _meas

EVF, OUTW = sys.argv[1], sys.argv[2]
CUT = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
EV = [dict(e, t=e['t'] - CUT) for e in json.load(open(EVF))]
DUR = float(sys.argv[4]) if len(sys.argv) > 4 else max(e['t'] for e in EV) + .1
sy.init(DUR, seed=4663)
SR, N = sy.SR, sy.N
tt = sy.tt
R = sy.rng


def first(k, n=0):
    ts = [e['t'] for e in EV if e['k'] == k]
    return ts[n] if len(ts) > n else None


OPEN, ENTER, GUIDE, START = first('open'), first('enter'), first('guide'), first('start')
STAMP, BACK, EXIT = first('stamp'), first('back'), first('exit')
CHAINS = [e for e in EV if e['k'] == 'chain']
ELY = next(e['t'] for e in CHAINS if e.get('ch') == 'ely')
CARD = first('card')
KEYS = [e for e in EV if e['k'] == 'key']

BPM = 84; beat = 60 / BPM; bar = beat * 4; s16 = beat / 4
CH = [[48, 55, 58, 62, 63], [44, 51, 55, 58, 60], [41, 48, 51, 55, 58], [43, 50, 53, 56, 59]]   # Cm9 · A♭maj7 · Fm9 · G7(♭9)
ROOT = [36, 32, 29, 31]
BELL = [72, 75, 77, 79, 82, 86]                                                                 # motivo das seis carteiras
music, drums, sfx = Bus(), Bus(), Bus()
nbars = int(DUR / bar) + 2


def gate(points):
    """envelope por pontos [(t, v)] avaliado num instante"""
    ts, vs = zip(*points)
    return lambda x: float(np.interp(x, ts, vs))


# ------------------------------------------------------------------ música
def bell(m, d=1.2, soft=0):
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t) + .28 * np.sin(2 * np.pi * 2 * f * s_t) * np.exp(-s_t / .25) + .1 * np.sin(2 * np.pi * 3.01 * f * s_t) * np.exp(-s_t / .12)
    s *= np.exp(-s_t / (.42 if not soft else .32)) * env(len(s_t), .004, .05)
    return s + hp(R.standard_normal(len(s_t)), 3500) * np.exp(-s_t / .003) * .1


# pad: um acorde por compasso, entra suave
pad = np.zeros(N)
for k in range(nbars):
    t0 = k * bar
    if t0 >= DUR: break
    d = min(bar + 1.6, DUR - t0)
    s = saw_pad(CH[k % 4], d, min(1.4, d * .4), min(1.6, d * .4), det=.06, saw=.2, sine=.65)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:N - i]
pad = lp(pad, 900) * .7 + lp(pad, 2400) * .3
music.add(pad * sy.curve([(0, 0), (.8, .5), (OPEN, .55), (OPEN + .3, .3), (ENTER, .25), (ENTER + 1, .5), (START, .5), (START + .5, .42),
                          (STAMP, .42), (STAMP + .05, .62), (BACK, .55), (EXIT, .75), (DUR - 2.2, .6), (DUR, 0)]) * .07, 0)

# baixo: figura sincopada em semicolcheias (fundamental, oitava, 7ª menor, 5ª)
BPAT = [(0, 0, .9), (3, 0, .45), (6, 12, .55), (8, 0, .85), (11, 10, .5), (14, 7, .6)]
bg = gate([(0, 0), (ENTER - .01, 0), (ENTER, .55), (START, .6), (START + .2, 1), (STAMP, 1), (STAMP + .02, 0), (STAMP + bar * 1.2, 0),
           (STAMP + bar * 1.25, .7), (BACK, .7), (BACK + .05, 0), (99, 0)])
for k in range(nbars):
    for pos, iv, g in BPAT:
        t = k * bar + pos * s16
        if t >= DUR: break
        a = bg(t)
        if a > .01: music.add(lp(sub(note(ROOT[k % 4] + iv), .42 if pos % 4 else .55, .16), 900) * g * a, t, gain=.36)
# intro: pulso grave tipo batimento (só no site principal)
for k in range(int(OPEN / beat) + 1):
    t = k * beat
    if t > OPEN - .1: break
    if k % 2 == 0: music.add(lp(sub(note(36), .5, .12), 300), t, gain=.16 * min(1, t / 2.5))

# arpejo em pluck: começa quando a investigação começa, some no veredito e volta mais calmo
ag = gate([(0, 0), (START, 0), (START + bar, .9), (ELY, .9), (ELY + .3, .6), (CARD, .6), (CARD + .2, 1), (STAMP, 1), (STAMP + .05, 0),
           (STAMP + bar * 1.2, 0), (STAMP + bar * 1.6, .5), (BACK, .5), (BACK + .2, 0), (99, 0)])
APAT = [0, 2, 1, 3, 2, 4, 3, 1]
for k in range(nbars):
    tones = sorted(CH[k % 4])[1:] + [CH[k % 4][1] + 12]
    for j in range(16):
        t = k * bar + j * s16
        if t >= DUR: break
        a = ag(t)
        if a < .01 or j % 2: continue
        m = tones[APAT[(j // 2) % 8] % len(tones)] + 12
        music.add(lp(pluck(note(m), .5, 9.0, .18), 3200) * a, t, pan=-.35 if (j // 2) % 2 else .35, gain=.12)

# motivo das seis notas: abertura do site, troca para a Base e final
def motif(t0, gap=.13, g=.07, soft=1, pan0=-.45):
    for j, m in enumerate(BELL):
        music.add(bell(m, soft=soft), t0 + gap * j, pan=pan0 + .18 * j, gain=g)


motif(first('site') + .1, .15, .06)
motif(4.2, .15, .045)
base_t = next(e['t'] for e in CHAINS if e.get('ch') == 'base')
motif(base_t + .5, .11, .05)

# acorde final (volta ao site): Dó menor com 9ª, sino dourado por cima
s_t = T(DUR - EXIT); fin = np.zeros(len(s_t))
for m in (48, 55, 60, 63, 67, 74):
    f = note(m); fin += (np.sin(2 * np.pi * f * s_t) + .25 * np.sin(2 * np.pi * 2 * f * s_t)) * (1 + .02 * np.sin(2 * np.pi * (4 + m * .02) * s_t))
fin *= env(len(s_t), .25, 0) * np.clip((len(s_t) / SR - s_t) / 2.2, 0, 1) ** 1.4
music.add(lp(fin, 3500) * .05, EXIT)
motif(EXIT + .25, .16, .06, pan0=-.3)

# ------------------------------------------------------------------ bateria
def snare():
    s_t = T(.25)
    return bp(R.standard_normal(len(s_t)), 1500, 7000) * np.exp(-s_t / .055) * .8 + np.sin(2 * np.pi * 190 * s_t) * np.exp(-s_t / .03) * .6


def rim():
    s_t = T(.08)
    return bp(R.standard_normal(len(s_t)), 2500, 6000) * np.exp(-s_t / .012) * .6 + np.sin(2 * np.pi * 820 * s_t) * np.exp(-s_t / .01) * .5


def shaker():
    s_t = T(.07)
    return bp(R.standard_normal(len(s_t)), 4500, 11000) * env(len(s_t), .006, .01) * np.exp(-s_t / .025)


full = gate([(0, 0), (START, 0), (START + .01, 1), (STAMP, 1), (STAMP + .01, 0), (99, 0)])
lite = gate([(0, 0), (ENTER, 0), (ENTER + .01, 1), (START, 1), (START + .01, 0), (STAMP + bar * 1.2, 0), (STAMP + bar * 1.21, 1),
             (BACK, 1), (BACK + .01, 0), (99, 0)])
for k in range(nbars):
    for j in range(16):
        t = k * bar + j * s16
        if t >= DUR: break
        F, L = full(t), lite(t)
        if F + L < .01: continue
        kick_off = ELY - .05 < t < CARD - .05                       # tensão na troca para a Elysium: some o bumbo
        if j in (0, 8) and not kick_off: drums.add(kick(.4, .12, 46, 75), t, gain=.55 * max(F, L * .8))
        if j == 10 and F and k % 2 and not kick_off: drums.add(kick(.3, .09, 46, 70), t, gain=.32 * F)
        if j in (4, 12) and F: drums.add(snare() if not kick_off else rim(), t, pan=.05, gain=.22 * F)
        if j in (4, 12) and L and not F: drums.add(rim(), t, pan=.1, gain=.12 * L)
        if F: drums.add(hp(hat(.05, .01 if j % 2 else .016), 7000), t + (.012 if j % 2 else 0), pan=.3, gain=(.05 if j % 2 else .08) * F)
        if L and not F and j % 2 == 0: drums.add(shaker(), t, pan=-.3, gain=.07 * L)
# virada de caixa antes de o bumbo voltar (cartão da Elysium)
for j in range(6):
    drums.add(snare(), CARD - .05 - (6 - j) * s16 * .5, pan=-.2 + .08 * j, gain=.06 + .03 * j)

# ------------------------------------------------------------------ efeitos
def riser(d, f0, f1):
    s_t = T(d); f = np.geomspace(f0, f1, len(s_t))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * (s_t / d) ** 2
    return tone * .35 + whoosh(d, 300, 5000, 1.0) * (s_t / d) ** 1.5


def boom(d=2.2):
    s_t = T(d); f = 36 + 60 * np.exp(-s_t / .06)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_t / .55) + lp(R.standard_normal(len(s_t)), 200) * np.exp(-s_t / .25) * .4


def stamp():
    s_t = T(.9)
    body = np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-s_t / .02)) / SR) * np.exp(-s_t / .09)
    slap = bp(R.standard_normal(len(s_t)), 700, 4200) * np.exp(-s_t / .018)
    ring = glass(523.25, .9, .6) * .25
    return body * .9 + slap * .8 + ring


def key(c):
    s_t = T(.06)
    f0 = 1700 + 1600 * R.random()
    k = bp(R.standard_normal(len(s_t)), f0, min(f0 * 2.4, 9000)) * np.exp(-s_t / .006)
    body = np.sin(2 * np.pi * (140 if c == ' ' else 260) * s_t) * np.exp(-s_t / .012)
    return k * .7 + body * (.5 if c == ' ' else .25)


G = [1.0]


def A(sig, at, pan=0.0, gain=1.0):
    sfx.add(sig, at, pan=pan, gain=gain * G[0])


def cascade(t0, n=22, d=.9, g=.022, f0=2200):
    """pontos da linha do tempo surgindo: chuvinha de ticks"""
    for j in range(n):
        x = t0 + d * (j / n) ** .8 + R.random() * .02
        A(tick(f0 + 900 * R.random(), .003), x, pan=-.6 + 1.2 * R.random(), gain=g * (1 - .5 * j / n))


def chatter(t0, d):
    x = t0
    while x < t0 + d:
        p = (x - t0) / d
        A(tick(1800 + 3200 * R.random(), .0025), x, pan=-.7 + 1.4 * R.random(), gain=.02 + .02 * p)
        x += .07 - .05 * p + .01 * R.random()


CHT = {'hood': 84, 'base': 79, 'ely': 75}
GK = dict(site=1.7, open=7.5, enter=.6, guide=8.0, start=5.3, chain=10.0, card=8.5, clue=7.8, clueoff=10.6, row=16.0, hover=15.0,
          arrow=10.0, tab=27.0, stamp=1.2, field=2.8, key=3.5, back=9.0)
for e in EV:
    t, k = e['t'], e['k']
    G[0] = GK.get(k, 1.0)
    if k == 'site': A(glass(784, 2.2, .5), t + .05, pan=.2, gain=.035)
    elif k == 'open':
        A(thock(), t, pan=-.55, gain=.12); A(plip(note(91), .3, .05), t + .02, pan=-.55, gain=.04)
        chatter(t + .05, ENTER - t - .05)
        A(riser(ENTER - t, 220, 1800), t, gain=.1)
    elif k == 'enter':
        A(boom(), t, gain=.08)
        A(chime([(72, .5), (79, .35), (84, .3), (91, .18)], 2.4, .004), t + .02, pan=.1, gain=.09)
        A(whoosh(.9, 3200, 700, 1.0), t - .05, gain=.14)
    elif k == 'guide':
        A(whoosh(.45, 900, 2400, 1.0), t - .1, pan=.1, gain=.05); A(chime([(79, .4), (86, .25)], 1.2), t + .1, pan=.1, gain=.04)
    elif k == 'start':
        A(click(1, 2200), t, gain=.1)
        for j, m in enumerate((72, 79, 84)): A(plip(note(m), .5, .12), t + .06 + .07 * j, pan=-.2 + .2 * j, gain=.05)
        A(whoosh(.6, 2600, 600, 1.0), t + .05, gain=.07)
    elif k == 'chain':
        x = e.get('x', .1) * 2 - 1
        A(click(1, 2600), t, pan=x, gain=.09)
        A(whoosh(.55, 800, 3000, 1.0), t + .02, pan=x * .5, gain=.06)
        A(chime([(CHT[e['ch']], .45), (CHT[e['ch']] + 7, .25)], 1.4), t + .05, pan=x * .5, gain=.04)
        cascade(t + .18)
    elif k == 'card':
        A(thock(), t, pan=-.6, gain=.12)
        A(lp(whoosh(.3, 1400, 3800, 1.0), 6000), t + .02, pan=-.4, gain=.05)
        cascade(t + .2, 28)
    elif k == 'clue':
        x = e.get('x', .8) * 2 - 1
        A(click(1, 2400), t, pan=x, gain=.08)
        A(whoosh(.5, 600, 6000, 1.0), t + .03, pan=-.2, gain=.07)
        A(glass(1046.5, 1.4, .4), t + .3, pan=0, gain=.04)
    elif k == 'clueoff':
        A(click(1, 2000), t, pan=.6, gain=.06); A(plip(note(84), .3, .05), t + .03, pan=.6, gain=.025)
        A(plip(note(79), .3, .05), t + .1, pan=.6, gain=.022)
    elif k == 'row':
        A(thock(), t, pan=-.3, gain=.1)
        for j in range(3): A(tick(2300 + 200 * j, .004), t + .12 + .06 * j, pan=.6, gain=.04)
    elif k == 'hover': A(plip(note(96), .25, .04), t + .05, pan=.1, gain=.03)
    elif k == 'arrow':
        A(click(1, 2600), t, pan=.7, gain=.07); A(whoosh(.4, 1200, 3200, 1.0), t + .03, pan=.4, gain=.06)
        cascade(t + .15, 14, .5)
    elif k == 'tab': A(tick(2100, .005), t, pan=.6, gain=.08); A(click(1, 1800), t, pan=.6, gain=.05)
    elif k == 'stamp':
        A(stamp(), t, pan=.45, gain=.5)
        A(boom(1.6), t, gain=.3)
    elif k == 'field': A(click(1, 2000), t, pan=.5, gain=.06)
    elif k == 'key': A(key(e['c']), t, pan=.45 + .1 * (R.random() - .5), gain=.12)
    elif k == 'back':
        A(thock(), t, pan=-.6, gain=.1)
        s = whoosh(.75, 3000, 260, 1.0); A(s, t + .02, gain=.09)
        A(lp(boom(1.4), 400), EXIT - .05, gain=.022)

# acorde "stab" no veredito (música para por um compasso)
s_t = T(1.4); st = np.zeros(len(s_t))
for m in (36, 48, 55, 60, 63):
    f = note(m); ph = (f * s_t) % 1
    st += (2 * ph - 1) * .4 + np.sin(2 * np.pi * f * s_t) * .6
st = lp(st, 2200) * np.exp(-s_t / .35) * env(len(s_t), .005, .3)
music.add(st, STAMP, gain=.09)

# ------------------------------------------------------------------ mixagem
verb(music, .18); verb(sfx, .14); verb(drums, .05, 1.2)
# a música recua um pouco quando há efeito forte (sidechain suave)
se = np.abs(sfx.L) + np.abs(sfx.R)
k = int(.03 * SR); env_s = np.sqrt(np.convolve(se ** 2, np.ones(k) / k, 'same'))
z = np.zeros(N); a, r = np.exp(-1 / (.01 * SR)), np.exp(-1 / (.35 * SR)); acc = 0.0
v = env_s / (env_s.max() + 1e-9)
step = 64
vs = v[::step]; out = np.empty(len(vs))
for i, x in enumerate(vs):
    acc = (a ** step) * acc + (1 - a ** step) * x if x > acc else (r ** step) * acc + (1 - r ** step) * x
    out[i] = acc
duckc = np.interp(np.arange(N), np.arange(len(vs)) * step, out)
mg = 10 ** (-4.5 * np.clip(duckc * 2.2, 0, 1) / 20)
# filtro "abafado" da música durante o carregamento e o guia
w = sy.curve([(0, 0), (OPEN, 0), (OPEN + .3, 1), (ENTER, 1), (ENTER + .2, .8), (START - .1, .8), (START + .4, 0), (DUR, 0)])
ML = music.L + drums.L; MR = music.R + drums.R
ML = ML * (1 - w) + lp(ML, 650, 2) * w * 1.3; MR = MR * (1 - w) + lp(MR, 650, 2) * w * 1.3
MUS, SFX = 10 ** (-13 / 20), 10 ** (-10 / 20)
L = ML * MUS * mg + sfx.L * SFX; Rr = MR * MUS * mg + sfx.R * SFX
fo = np.clip((DUR - tt) / 1.2, 0, 1) ** .6 * np.clip(tt / .3, 0, 1); L *= fo; Rr *= fo
pk = max(np.abs(L).max(), np.abs(Rr).max())
pre = OUTW.replace('.wav', '_pre.wav')
_wr(pre, L / pk * .7, Rr / pk * .7)
_wr(OUTW.replace('.wav', '_musica.wav'), ML * MUS * mg / pk * .7, MR * MUS * mg / pk * .7)
_wr(OUTW.replace('.wav', '_efeitos.wav'), sfx.L * SFX / pk * .7, sfx.R * SFX / pk * .7)
target = -16.0
I0, _ = _meas(pre); gain = target - I0
for it in range(5):
    af = f'highpass=f=30,bass=g=-2:f=110,volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', OUTW], check=True)
    I, TP = _meas(OUTW)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico verdadeiro {TP:.2f} dBTP')
    if abs(I - target) < .15 and TP <= -1.0: break
    gain += target - I
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
print('música', round(db((ML * MUS * mg + MR * MUS * mg) / 2), 1), 'dB · efeitos', round(db((sfx.L + sfx.R) / 2 * SFX), 1), 'dB (antes do ganho final)')
