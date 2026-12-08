"""Trilha original (90 BPM, sintetizada em numpy), efeitos nos eventos da timeline e mixagem com a voz da Mandy.
Saída: audio/mix.wav (48 kHz, estéreo, −15 LUFS integrados, pico verdadeiro ≤ −1 dBTP) e audio/music_stem.wav."""
import json, os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter

D = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(D, 'tl.json')))
E = TL['E']
SR = 48000
DUR = TL['duration']
N = int(DUR * SR)
tt = np.arange(N) / SR
rng = np.random.default_rng(99901)


def T(d):
    return np.arange(int(d * SR)) / SR


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, r, shape=1.0):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na) ** shape
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** shape
    return e


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype='low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype='high', fs=SR, output='sos'), x)


def bp(x, f0, f1, order=2):
    return sosfilt(butter(order, [f0, f1], btype='band', fs=SR, output='sos'), x)


def curve(points):
    """envelope por pontos [(t, valor), ...] interpolado linearmente"""
    ts, vs = zip(*points)
    return np.interp(tt, ts, vs)


class Bus:
    def __init__(self):
        self.L = np.zeros(N); self.R = np.zeros(N)

    def add(self, sig, at, pan=0.0, gain=1.0):
        i = int(round(at * SR))
        if i >= N: return
        if i < 0: sig = sig[-i:]; i = 0
        s = sig[:N - i] * gain
        self.L[i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4) * 1.414
        self.R[i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4) * 1.414

    def addst(self, l, r, gain=1.0):
        self.L += l * gain; self.R += r * gain


music, sfx = Bus(), Bus()

# ======================================================================= música
BPM = 90; beat = 60 / BPM; bar = beat * 4
M0 = E['light']                    # a música nasce com o primeiro ponto de luz
# acordes (2 compassos cada): Dm(add9) · B♭maj7 · Fmaj7/C · Gm7  — final em Fmaj9
CH = [[50, 57, 64, 65], [46, 53, 57, 62], [48, 53, 57, 64], [43, 50, 53, 57, 60]]
ROOT = [38, 34, 36, 31]
FINAL = [41, 48, 57, 64, 67, 72]
chord_len = bar * 2


def chord_at(t):
    k = int(max(0, t - M0) // chord_len)
    return k % 4


# --- pad: serras desafinadas filtradas + senoides, troca a cada 2 compassos
pad = np.zeros(N)
k = 0
while M0 + k * chord_len < E['lockup'][0] - 0.2:
    t0 = M0 + k * chord_len
    seg_d = min(chord_len + 1.6, DUR - t0)
    s_t = T(seg_d)
    s = np.zeros(len(s_t))
    for m in CH[k % 4]:
        f = note(m)
        for det in (-0.06, 0.06):
            ph = (f * (1 + det / 100) * s_t + rng.random()) % 1.0
            s += (2 * ph - 1) * .32
        s += np.sin(2 * np.pi * f * s_t) * .5
    s *= env(len(s_t), 1.2 if k else 2.4, 1.6, 1.6)
    i = int(t0 * SR); pad[i:i + len(s)] += s[:N - i]
    k += 1
# acorde final (lockup) com cauda até o fim
t0 = E['lockup'][0] - 0.25
s_t = T(DUR - t0)
s = np.zeros(len(s_t))
for m in FINAL:
    f = note(m)
    for det in (-0.07, 0.07):
        ph = (f * (1 + det / 100) * s_t) % 1.0
        s += (2 * ph - 1) * .28
    s += np.sin(2 * np.pi * f * s_t) * .55
s *= env(len(s_t), 1.1, 0.0, 1.5) * np.exp(-np.maximum(0, s_t - 1.4) / 2.2)
i = int(t0 * SR); n_ = min(len(s), N - i); pad[i:i + n_] += s[:n_]
# filtro do pad abre quando o mapa toma a tela, fecha na queda antes de "One sender"
pad = lp(pad, 900) * 0.6 + lp(pad, 2600) * 0.4
pad_g = curve([(0, 0), (0.3, .55), (5.0, .7), (6.5, .85), (19.6, .85), (25.4, .6), (E['drop'], .16), (27.5, .22),
               (33.0, .5), (39.8, .62), (47.2, .7), (51.6, .62), (55.4, .55), (55.8, 1.0), (DUR, 1.0)])
music.add(pad * pad_g * .055, 0)

# --- nota tonal limpa no primeiro ponto de luz
s_t = T(5.5)
tone = (np.sin(2 * np.pi * note(74) * s_t) + .25 * np.sin(2 * np.pi * note(86) * s_t) + .08 * np.sin(2 * np.pi * note(93) * s_t))
tone *= env(len(s_t), .006, .0) * np.exp(-s_t / 1.6)
music.add(tone * .2, E["light"])

# --- pulsos graves curtos (um por tempo), com "sidechain" suave
bass = np.zeros(N)
nb = int((DUR - M0) / beat) + 1
for b in range(nb):
    t0 = M0 + b * beat
    if t0 >= DUR: break
    f = note(ROOT[chord_at(t0)])
    s_t = T(.42)
    s = np.sin(2 * np.pi * f * s_t) + .28 * np.sin(2 * np.pi * 2 * f * s_t) + .1 * np.sin(2 * np.pi * 3 * f * s_t)
    s *= env(len(s_t), .008, .05) * np.exp(-s_t / .17)
    acc = 1.0 if b % 4 == 0 else .72
    i = int(t0 * SR); bass[i:i + len(s)] += s[:N - i] * acc
bass_g = curve([(0, 0), (4.6, 0), (6.0, .9), (19.4, .9), (25.3, .7), (E['drop'] - .05, .55), (E['drop'] + .02, 0),
                (E['bass'] - .3, 0), (E['bass'] + .9, 1.0), (51.3, .9), (53.0, .35), (55.0, 0), (DUR, 0)])
music.add(lp(bass, 400) * bass_g * .13, 0)

# --- arpejo em colcheias (plucks) quando o mapa se abre; volta mais leve no score e no pódio
arp_g = lambda x: float(np.interp(x, [0, 6.6, 8.0, 19.3, 20.2, 25.5, 33.6, 34.5, 39.4, 40.2, 51.0, 52.2, DUR],
                                       [0, 0, .9, .9, .45, 0, 0, .5, .5, .75, .75, 0, 0]))
x = M0; kk = 0
while x < DUR - .5:
    g = arp_g(x)
    if g > .01:
        c = CH[chord_at(x)]
        seq = c + [c[1] + 12, c[2] + 12]
        m = seq[[0, 2, 1, 3, 4, 2, 3, 1][kk % 8] % len(seq)] + 12
        s_t = T(.6); f = note(m)
        s = (np.sin(2 * np.pi * f * s_t) * .7 + np.sin(2 * np.pi * 2 * f * s_t) * .12) * np.exp(-s_t * 7.5) * env(len(s_t), .003, .02)
        music.add(s * .055 * g, x, pan=.4 if kk % 2 else -.4)
    kk += 1; x += beat / 2

# --- percussão mínima: chimbal suave nos contratempos e bumbo leve no pódio
hh = np.zeros(N)
hat_g = lambda x: float(np.interp(x, [0, 7.0, 8.0, 19.2, 19.8, 40.4, 41.4, 51.0, 51.8, DUR], [0, 0, 1, 1, 0, 0, .8, .8, 0, 0]))
for b in range(nb):
    t0 = M0 + b * beat + beat / 2
    g = hat_g(t0)
    if g > .01:
        n = rng.standard_normal(int(.05 * SR)) * np.exp(-T(.05) / .012)
        i = int(t0 * SR); hh[i:i + len(n)] += n[:N - i] * g
music.add(hp(hh, 7500, 4) * .03, 0, pan=.15)
kick_g = lambda x: float(np.interp(x, [0, 39.6, 40.0, 51.2, 51.8, DUR], [0, 0, 1, 1, 0, 0]))
for b in range(0, nb, 2):
    t0 = M0 + b * beat
    g = kick_g(t0)
    if g > .01:
        s_t = T(.35); f = 48 + 70 * np.exp(-s_t / .03)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_t / .11)
        music.add(s * .09 * g, t0)

# --- ambiência que se abre com o mapa (ar filtrado + brilho agudo lento) e fica bem baixa depois da queda
air = bp(rng.standard_normal(N), 900, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 7.3))
air_g = curve([(0, 0), (5.4, 0), (7.5, .9), (19.6, .9), (25.3, .6), (E['drop'], .45), (27, .35), (33, .3), (39.8, .4), (51.5, .4), (55, .2), (DUR, .3)])
music.add(air * air_g * .006, 0)
shim = np.zeros(N)
for m, ph in ((81, 0), (88, 1.3), (93, 2.1)):
    shim += np.sin(2 * np.pi * note(m) * tt + ph) * (0.5 + 0.5 * np.sin(2 * np.pi * tt / (5 + ph)))
shim_g = curve([(0, 0), (6.0, 0), (9.0, 1), (19.4, 1), (20.5, .3), (25.4, .2), (E['drop'], 0), (40, 0), (45.2, .6), (51, .4), (54, 0), (DUR, 0)])
music.add(shim * shim_g * .006, 0)

# --- revelação: ataque macio + cauda tonal
s_t = T(5.0)
rev = np.zeros(len(s_t))
for m, a in ((65, .5), (69, .5), (72, .45), (76, .35), (79, .3), (84, .2)):
    rev += np.sin(2 * np.pi * note(m) * s_t) * a
rev *= env(len(s_t), .09, .2, 1.4) * np.exp(-s_t / 1.9)
music.add(rev * .09, E["arc"] - .02)

# ======================================================================= efeitos
def click(n_sub=1):
    out = np.zeros(int(.4 * SR))
    for j in range(min(6, max(1, n_sub // 3 + 1))):
        s_t = T(.06)
        c = np.sin(2 * np.pi * (2400 + 300 * j) * s_t) * np.exp(-s_t / .006) * .5
        c += hp(rng.standard_normal(len(s_t)), 3000) * np.exp(-s_t / .004) * .35
        i = int(j * .045 * SR); out[i:i + len(c)] += c * (1 - j * .1)
    return out


def glass_low():
    s_t = T(3.2); f0 = 392.0
    s = np.zeros(len(s_t))
    for r, a, d in ((1, 1, 1.4), (2.76, .5, .8), (5.4, .25, .45), (8.93, .12, .3)):
        s += np.sin(2 * np.pi * f0 * r * s_t) * a * np.exp(-s_t / d)
    return s * env(len(s_t), .002, .2)


def plip(f):
    s_t = T(.35)
    return (np.sin(2 * np.pi * f * s_t) + .2 * np.sin(2 * np.pi * 2 * f * s_t)) * np.exp(-s_t / .07) * env(len(s_t), .002, .01)


def whoosh(d, f0, f1, gain=1.0):
    n = rng.standard_normal(int(d * SR))
    e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
    fc = np.geomspace(f0, f1, len(n))
    out = np.zeros_like(n); blk = 2048
    for i in range(0, len(n), blk):
        f = fc[i]
        out[i:i + blk] = sosfilt(butter(2, [max(40, f * .7), min(SR / 2 - 200, f * 1.4)], btype='band', fs=SR, output='sos'), n[max(0, i - 4096):i + blk])[-len(n[i:i + blk]):]
    return out * e * gain


def chime(ms, d=1.6, a=.006):
    s_t = T(d); s = np.zeros(len(s_t))
    for m, g in ms: s += np.sin(2 * np.pi * note(m) * s_t) * g
    return s * env(len(s_t), a, .1) * np.exp(-s_t / (d / 3))


arr_groups = E['arrivalGroups']
for ev in TL['sfx']:
    t, k = ev['t'], ev['k']
    if k == 'click':
        sfx.add(click(ev['n']), t, pan=.25, gain=.05)
    elif k == 'glass':
        sfx.add(glass_low(), t, pan=-.1, gain=.034)
    elif k == 'pulse':
        g = [x for x in TL['sfx'] if x['k'] == 'pulse'].index(ev)
        base = [74, 76, 77, 79, 81][g]
        for j in range(ev['n']):
            sfx.add(plip(note(base + [0, 5, 7, 12][j % 4])), t - .25 + j * .07, pan=-.3 + .2 * j, gain=.028)
    elif k == 'panel':
        sfx.add(whoosh(.7, 600, 2400, .02), t - .2, pan=.3)
        sfx.add(chime([(81, .6), (88, .3)], 1.2), t + .05, pan=.35, gain=.03)
    elif k == 'settle':
        s_t = T(1.6); s = np.sin(2 * np.pi * note(38) * s_t) * np.exp(-s_t / .5) * env(len(s_t), .02, .1)
        sfx.add(s, t, gain=.07)
        sfx.add(chime([(62, .5), (69, .4)], 1.8, .03), t, gain=.022)
    elif k == 'trace':
        sfx.add(whoosh(1.0, 800, 3500, .02), t, pan=.4)
        sfx.add(chime([(76, .5), (83, .3)], 1.4, .02), t + .7, pan=.5, gain=.03)
    elif k == 'warn':
        sfx.add(chime([(57, .6), (56, .0)], .9, .01), t, gain=.035)
        sfx.add(chime([(56, .55)], .9, .01), t + .16, gain=.03)
    elif k == 'dot':
        sfx.add(chime([(84, .5), (91, .25)], 2.0, .004), t, pan=.2, gain=.035)
    elif k == 'tone' or k == 'reveal' or k == 'lockup':
        pass  # já estão na música
# transições de câmera e luz
for t, d, f0, f1, g in ((4.15, 1.3, 300, 2200, .022), (12.6, 1.6, 400, 1600, .012), (16.7, 1.8, 1600, 400, .012),
                        (22.6, 2.4, 300, 1800, .02), (25.0, .6, 2000, 600, .012), (32.8, .8, 1500, 500, .012),
                        (38.9, 1.1, 500, 2400, .016), (47.15, .7, 900, 2500, .012), (51.3, 1.2, 2200, 600, .016)):
    sfx.add(whoosh(d, f0, f1, g), t)

# ======================================================================= reverberação (IR sintética) e voz
def ir(d=2.6, pre=.018):
    n = int(d * SR); s_t = np.arange(n) / SR
    l = rng.standard_normal(n) * np.exp(-s_t / (d / 6.5)); r = rng.standard_normal(n) * np.exp(-s_t / (d / 6.5))
    l = lp(l, 6500); r = lp(r, 6500)
    z = np.zeros(int(pre * SR))
    return np.concatenate([z, l]), np.concatenate([z, r])


IRL, IRR = ir()
def verb(bus, wet):
    m = (bus.L + bus.R) / 2
    return fftconvolve(m, IRL)[:N] * wet, fftconvolve(m, IRR)[:N] * wet


ml, mr = verb(music, .18); music.addst(ml, mr)
sl, sr_ = verb(sfx, .22); sfx.addst(sl, sr_)

with wave.open(os.path.join(D, 'audio', 'vo_track.wav')) as f:
    vo = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(np.float64) / 32767
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo = hp(vo, 80)
# espaço discreto na voz (sala curta, bem baixa)
vir = np.exp(-np.arange(int(.35 * SR)) / SR / .06) * rng.standard_normal(int(.35 * SR))
vroom = fftconvolve(vo, lp(vir, 5000))[:N]
vroom *= .035 / (np.abs(vroom).max() + 1e-9) * np.abs(vo).max()

# --- ducking: a música recua ~6 dB com a fala e volta aos poucos nas pausas
hop = 240
rms = np.sqrt(np.convolve(vo ** 2, np.ones(hop * 4) / (hop * 4), 'same'))
gate = (rms > 10 ** (-42 / 20)).astype(float)
# ataque 120 ms, soltura 450 ms
g = np.zeros(N); a_att = np.exp(-1 / (.12 * SR)); a_rel = np.exp(-1 / (.45 * SR))
g = lfilter([1 - a_att], [1, -a_att], gate)
g2 = np.empty(N); z = 0.0
gs = gate[::hop]; out = np.empty(len(gs))
aa, ar = np.exp(-hop / (.12 * SR)), np.exp(-hop / (.45 * SR))
for i, v in enumerate(gs):
    z = aa * z + (1 - aa) * v if v > z else ar * z + (1 - ar) * v
    out[i] = z
duck = np.interp(np.arange(N), np.arange(len(gs)) * hop, out)
music_gain = 10 ** (-6.0 * duck / 20)
sfx_gain = 10 ** (-3.0 * duck / 20)

MUS, SFXL = 10 ** (-21 / 20), 10 ** (-12 / 20)   # níveis de mixagem: a voz fica ~11 dB acima da música durante a fala
music.L *= MUS; music.R *= MUS; sfx.L *= SFXL; sfx.R *= SFXL
L = music.L * music_gain + sfx.L * sfx_gain + vo + vroom
R = music.R * music_gain + sfx.R * sfx_gain + vo + vroom
# cauda natural no fim (sem corte seco)
fo = np.clip((DUR - tt) / .25, 0, 1) ** .5
L *= fo; R *= fo


def wr(path, l, r):
    st = np.stack([l, r], 1)
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR)
        x = np.clip(st, -1, 1) * (2 ** 23 - 1)
        x = x.astype('<i4')
        b = np.frombuffer(x.tobytes(), np.uint8).reshape(-1, 4)[:, :3]
        f.writeframes(b.tobytes())


pre = os.path.join(D, 'audio', 'mix_pre.wav')
pk = max(np.abs(L).max(), np.abs(R).max())
wr(pre, L / pk * .7, R / pk * .7)
wr(os.path.join(D, 'audio', 'music_stem.wav'), (music.L * music_gain + sfx.L * sfx_gain) / pk * .7, (music.R * music_gain + sfx.R * sfx_gain) / pk * .7)
wr(os.path.join(D, 'audio', 'm_only.wav'), music.L * music_gain / pk * .7, music.R * music_gain / pk * .7)
wr(os.path.join(D, 'audio', 's_only.wav'), sfx.L * sfx_gain / pk * .7, sfx.R * sfx_gain / pk * .7)

# --- volume final: ganho linear + limitador sobreamostrado (4x) para o pico verdadeiro; ajusta até −15 LUFS
def meas(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    summ = err[err.rindex('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1))


out = os.path.join(D, 'audio', 'mix.wav')
I0, _ = meas(pre)
gain = -15.0 - I0
for it in range(4):
    af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
    I, TP = meas(out)
    print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico verdadeiro {TP:.2f} dBTP')
    if abs(I + 15.0) < .15:
        break
    gain += -15.0 - I
