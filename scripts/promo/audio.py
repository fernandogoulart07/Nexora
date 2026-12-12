"""Trilha original dos vídeos (música sintetizada + efeitos) mixada com a voz da Mandy.
Uso: python3 audio.py <bot>  -> audio/mix_<bot>.wav"""
import json, os, subprocess, sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
key = sys.argv[1]
TL = json.load(open(os.path.join(D, f'tl_{key}.json')))
T = TL['T']
SR = 48000
N = int((T['end'] + .2) * SR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)


def t_(d):
    return np.arange(int(d * SR)) / SR


def add(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= N:
        return
    s = sig[:max(0, N - i)] * gain
    L[i:i + len(s)] += s * np.sqrt((1 - pan) / 2) * 1.414
    R[i:i + len(s)] += s * np.sqrt((1 + pan) / 2) * 1.414


def env(n, a, r, shape=1.0):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na) ** shape
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** shape
    return e


def lp(x, fc):
    """passa-baixa de 1 polo (fc pode variar no tempo)"""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); z = 0.0
    for i in range(len(x)):
        z = (1 - a[i]) * x[i] + a[i] * z; y[i] = z
    return y


def lp_fast(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)


def bp_noise(d, f0, f1, q=1.2):
    from scipy.signal import butter, sosfilt
    n = rng.standard_normal(int(d * SR))
    out = np.zeros_like(n); seg = 1024
    fs = np.geomspace(f0, f1, len(n) // seg + 1)
    for k in range(0, len(n), seg):
        f = fs[k // seg]; bw = f / q
        sos = butter(2, [max(20, f - bw / 2), min(SR / 2 - 100, f + bw / 2)], btype='band', fs=SR, output='sos')
        out[k:k + seg] = sosfilt(sos, n[max(0, k - 2048):k + seg])[-len(n[k:k + seg]):]
    return out


def saw(f, tt):
    ph = (f * tt) % 1.0
    return 2 * ph - 1


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------- música ----------
BPM = 96; beat = 60 / BPM; bar = beat * 4
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
roots = [45, 41, 36, 43]
end = T['end']
# pad
tt = np.arange(N) / SR
pad = np.zeros(N)
for ci in range(int(end / bar) + 2):
    c = prog[ci % 4]; t0 = ci * bar
    seg = t_(bar + 1.2)
    s = np.zeros(len(seg))
    for m in c + [c[0] + 12]:
        for det in (-0.08, 0.08):
            s += saw(note(m) * (1 + det / 100), seg) * .5
    s *= env(len(seg), .6, 1.2, 1.5) * .05
    i = int(t0 * SR); s = s[:max(0, N - i)]; pad[i:i + len(s)] += s
cut = 500 + 1600 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 9.0))
cut = np.where(tt < T['stage'], cut, cut * 1.2)
pad = lp_fast(lp_fast(pad, 1800), 2500)
# camada de brilho só no final
add(pad, 0, 0, 1.0)
# baixo: raiz com pulso por tempo (efeito de "sidechain")
bass = np.zeros(N)
for ci in range(int(end / bar) + 2):
    f = note(roots[ci % 4]); t0 = ci * bar; seg = t_(bar)
    s = np.sin(2 * np.pi * f * seg) + .3 * np.sin(2 * np.pi * 2 * f * seg)
    pul = 0.55 + 0.45 * (1 - np.exp(-((seg % beat) / .12)))
    s *= pul * env(len(seg), .02, .1)
    i = int(t0 * SR); s = s[:max(0, N - i)]; bass[i:i + len(s)] += s
bass_env = np.clip((tt - 2.6) / 1.5, 0, 1)
add(bass * bass_env * .11, 0)
# arpejo (colcheias) a partir do site
arp_on = lambda x: np.clip((x - 4.2) / 1.0, 0, 1) * (1 - np.clip((x - (T['toOutro'][0] + .3)) / .8, 0, 1)) + np.clip((x - (T['stage'] + 1.5)) / 2, 0, 1) * .55
k = 0; x = 4.2
while x < end - 1.5:
    ci = int(x / bar) % 4; c = prog[ci]; m = (c + [c[0] + 12, c[1] + 12])[k % 5] + 12
    g = arp_on(x)
    if g > 0.01:
        seg = t_(.45); f = note(m)
        s = (np.sin(2 * np.pi * f * seg) * .6 + saw(f, seg) * .25) * np.exp(-seg * 9)
        add(lp_fast(s, 3800) * .085 * g, x, pan=.35 if k % 2 else -.35)
    k += 1; x += beat / 2
# chimbal (ruído curto) e bumbo leve na parte do meio
from scipy.signal import butter, sosfilt
hh_sos = butter(4, 7000, btype='high', fs=SR, output='sos')
x = 6.0
while x < T['toOutro'][0]:
    seg = int(.05 * SR); s = sosfilt(hh_sos, rng.standard_normal(seg)) * np.exp(-np.arange(seg) / SR * 70)
    acc = 1.0 if int(round(x / (beat / 2))) % 2 else .55
    add(s * .05 * acc, x, pan=.2)
    x += beat / 2
x = T['flash']
while x < T['toOutro'][0] - .2:
    seg = t_(.4); f = 50 + 70 * np.exp(-seg * 25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-seg * 9)
    add(s * .16, x)
    x += beat
# ---------- efeitos ----------
def click(g=1.0):
    seg = t_(.06); s = np.sin(2 * np.pi * 2300 * seg) * np.exp(-seg * 90) + rng.standard_normal(len(seg)) * np.exp(-seg * 300) * .3
    return s * .22 * g
def pop(f0=600, f1=1200, g=1.0):
    seg = t_(.14); f = np.geomspace(f0, f1, len(seg)); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-seg * 28)
    return s * .18 * g
def whoosh(d, f0, f1, g=1.0):
    s = bp_noise(d, f0, f1); e = np.sin(np.pi * np.linspace(0, 1, len(s))) ** 1.6
    return s * e * .5 * g
def boom(g=1.0):
    seg = t_(1.6); f = 38 + 60 * np.exp(-seg * 8); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-seg * 2.6)
    s += lp_fast(rng.standard_normal(len(seg)), 900) * np.exp(-seg * 6) * .5
    return s * .42 * g
def chime(g=1.0):
    out = np.zeros(int(2.2 * SR))
    for j, (m, v) in enumerate([(84, .08), (88, .06), (91, .05), (96, .035)]):
        seg = t_(2.2 - j * .07); s = np.sin(2 * np.pi * note(m) * seg) * np.exp(-seg * 2.8) * v
        i = int(j * .07 * SR); out[i:i + len(s)] += s
    return out * g * 1.6
def riser(d, g=1.0):
    s = bp_noise(d, 300, 6000, q=2.0); e = np.linspace(0, 1, len(s)) ** 2.2
    seg = t_(d); f = np.geomspace(200, 1400, len(seg)); s2 = np.sin(2 * np.pi * np.cumsum(f) / SR) * e * .15
    return (s * e * .35 + s2) * g
def shimmer(d, g=1.0):
    seg = t_(d); out = np.zeros(len(seg))
    for m in (79, 84, 88, 91):
        out += np.sin(2 * np.pi * note(m) * seg + np.sin(2 * np.pi * 5 * seg) * .8)
    return out * env(len(seg), d * .4, d * .5) * .03 * g

add(boom(.6), .35); add(chime(.5), .35)                         # logo da intro
add(shimmer(2.0, .8), .3)
add(whoosh(1.0, 200, 1600, .55), T['winIn'] - .1, -.3)  # janela entra
for c in (T['click1'], T['click2'], T['click3']):
    add(click(), c)
add(pop(500, 1100, .8), T['menu'])
add(riser(1.2, .6), T['click3'] - .6)
add(whoosh(1.0, 3000, 300, .9), T['flash'], .2)
add(boom(.75), T['flash'] + .05)
add(whoosh(1.1, 250, 2200, .6), T['phoneIn'][0], .5)
for c in (T['tap1'], T['tap2']):
    add(click(.8) * .8, c)
add(pop(900, 1800, .7), T['outMsg'], .3)
for j in range(5):
    add(click(.18), T['typing'][0] + .12 + j * .15, .3)
add(pop(700, 1000, .9), T['card'], .3); add(pop(1000, 1400, .7), T['card'] + .07, .3)
add(pop(800, 1100, .6), T['buying'], .3)
add(chime(1.0), T['bought'], .25)
add(riser(1.0, .7), T['toOutro'][0])
add(boom(1.0), T['stage'] + .05)
add(whoosh(1.2, 300, 3000, .4), T['toOutro'][0] + .3)
add(shimmer(1.2, 1.4), T['mandyIn'][0])
add(boom(.45), T['logos'][0] + .1); add(chime(.55), T['logos'][0] + .1)
# ---------- voz e mixagem ----------
vo = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'audio', f'vo_{key}.mp3'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                    capture_output=True).stdout
vo = np.frombuffer(vo, np.float32).astype(float)
duck = np.ones(N)
a, b = int((T['vo'] - .25) * SR), int((T['voEnd'] + .2) * SR)
duck[a:b] = .38
from scipy.ndimage import uniform_filter1d
duck = uniform_filter1d(duck, int(.25 * SR))
# reverb simples (resposta ao impulso sintética) na música e efeitos
ir_len = int(2.4 * SR)
ir = rng.standard_normal(ir_len) * np.exp(-np.arange(ir_len) / SR * 2.6)
ir = lp_fast(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
from scipy.signal import fftconvolve
wetL = fftconvolve(L, ir)[:N]; wetR = fftconvolve(R, np.roll(ir, 97))[:N]
L2 = (L + wetL * .28) * duck * .55; R2 = (R + wetR * .28) * duck * .55
v = np.zeros(N); i = int(T['vo'] * SR); v[i:i + len(vo)] = vo[:N - i]
vwet = fftconvolve(v, ir[:int(.8 * SR)] * np.exp(-np.arange(int(.8 * SR)) / SR * 6))[:N]
L2 += v * 1.05 + vwet * .06; R2 += v * 1.05 + vwet * .06
# fim: fade com o vídeo
fade = np.clip((T['fade'][1] + .1 - tt) / (T['fade'][1] - T['fade'][0] + .4), 0, 1)
L2 *= fade; R2 *= fade
st = np.stack([L2, R2], 1)
st = np.tanh(st * 1.1) / np.tanh(1.1)
st /= max(1e-9, np.abs(st).max()) / .89
raw = os.path.join(D, 'audio', f'raw_{key}.wav')
import wave
with wave.open(raw, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
out = os.path.join(D, 'audio', f'mix_{key}.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11', '-ar', str(SR), out], check=True)
print('ok', out, round(N / SR, 2), 's')
