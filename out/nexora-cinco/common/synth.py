"""Primitivas de síntese (numpy/scipy) e mixagem comum aos três filmes (vêm do filme da Elysium).
Uso em cada filme: from synth import *; init(duração); ... ; master(fd, music, sfx, onscreen=[(a,b),...])"""
import os, re, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
N = 0; tt = None; DUR = 0
rng = np.random.default_rng(99901)


def init(dur, seed=99901):
    global N, tt, DUR, rng
    DUR = dur; N = int(dur * SR); tt = np.arange(N) / SR; rng = np.random.default_rng(seed)


def T(d): return np.arange(int(d * SR)) / SR
def note(m): return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, r, shape=1.0):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na) ** shape
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** shape
    return e


def lp(x, fc, order=2): return sosfilt(butter(order, fc, btype='low', fs=SR, output='sos'), x)
def hp(x, fc, order=2): return sosfilt(butter(order, fc, btype='high', fs=SR, output='sos'), x)
def bp(x, f0, f1, order=2): return sosfilt(butter(order, [f0, f1], btype='band', fs=SR, output='sos'), x)


def curve(points):
    ts, vs = zip(*points)
    return np.interp(tt, ts, vs)


def gfun(points):
    ts, vs = zip(*points)
    return lambda x: float(np.interp(x, ts, vs))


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


def saw_pad(ms, d, a=1.2, r=1.6, det=0.06, saw=.32, sine=.5):
    s_t = T(d); s = np.zeros(len(s_t))
    for m in ms:
        f = note(m)
        for dd in (-det, det):
            ph = (f * (1 + dd / 100) * s_t + rng.random()) % 1.0
            s += (2 * ph - 1) * saw
        s += np.sin(2 * np.pi * f * s_t) * sine
    return s * env(len(s_t), a, r, 1.6)


def pluck(f, d=.6, dec=7.5, h2=.12):
    s_t = T(d)
    return (np.sin(2 * np.pi * f * s_t) * .7 + np.sin(2 * np.pi * 2 * f * s_t) * h2) * np.exp(-s_t * dec) * env(len(s_t), .003, .02)


def sub(f, d=.42, dec=.17):
    s_t = T(d)
    s = np.sin(2 * np.pi * f * s_t) + .28 * np.sin(2 * np.pi * 2 * f * s_t) + .1 * np.sin(2 * np.pi * 3 * f * s_t)
    return s * env(len(s_t), .008, .05) * np.exp(-s_t / dec)


def kick(d=.35, dec=.11, f0=48, f1=70):
    s_t = T(d); f = f0 + f1 * np.exp(-s_t / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_t / dec)


def hat(d=.05, dec=.012):
    return rng.standard_normal(int(d * SR)) * np.exp(-T(d) / dec)


def click(n_sub=1, f=2400):
    out = np.zeros(int(.4 * SR))
    for j in range(min(6, max(1, n_sub))):
        s_t = T(.06)
        c = np.sin(2 * np.pi * (f + 300 * j) * s_t) * np.exp(-s_t / .006) * .5
        c += hp(rng.standard_normal(len(s_t)), 3000) * np.exp(-s_t / .004) * .35
        i = int(j * .045 * SR); out[i:i + len(c)] += c * (1 - j * .1)
    return out


def tick(f=1800, dec=.004):
    s_t = T(.05)
    return (np.sin(2 * np.pi * f * s_t) * .6 + hp(rng.standard_normal(len(s_t)), 2500) * .3) * np.exp(-s_t / dec)


def thock():
    """clique físico pequeno (seleção / abertura de cartão)"""
    s_t = T(.12)
    body = np.sin(2 * np.pi * 180 * s_t) * np.exp(-s_t / .018)
    top = bp(rng.standard_normal(len(s_t)), 1800, 5200) * np.exp(-s_t / .006)
    return body * .7 + top * .5


def glass(f0=392.0, d=3.2, warm=1.0):
    s_t = T(d); s = np.zeros(len(s_t))
    for r, a, dd in ((1, 1, 1.4), (2.76, .5 * warm, .8), (5.4, .25 * warm, .45), (8.93, .12 * warm, .3)):
        s += np.sin(2 * np.pi * f0 * r * s_t) * a * np.exp(-s_t / dd)
    return s * env(len(s_t), .002, .2)


def plip(f, d=.35, dec=.07):
    s_t = T(d)
    return (np.sin(2 * np.pi * f * s_t) + .2 * np.sin(2 * np.pi * 2 * f * s_t)) * np.exp(-s_t / dec) * env(len(s_t), .002, .01)


def whoosh(d, f0, f1, gain=1.0):
    n = rng.standard_normal(int(d * SR))
    e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
    fc = np.geomspace(f0, f1, len(n)); out = np.zeros_like(n); blk = 2048
    for i in range(0, len(n), blk):
        f = fc[i]
        out[i:i + blk] = sosfilt(butter(2, [max(40, f * .7), min(SR / 2 - 200, f * 1.4)], btype='band', fs=SR, output='sos'),
                                 n[max(0, i - 4096):i + blk])[-len(n[i:i + blk]):]
    return out * e * gain


def chime(ms, d=1.6, a=.006):
    s_t = T(d); s = np.zeros(len(s_t))
    for m, g in ms: s += np.sin(2 * np.pi * note(m) * s_t) * g
    return s * env(len(s_t), a, .1) * np.exp(-s_t / (d / 3))


def ir(d=2.6, pre=.018):
    n = int(d * SR); s_t = np.arange(n) / SR
    l = lp(rng.standard_normal(n) * np.exp(-s_t / (d / 6.5)), 6500); r = lp(rng.standard_normal(n) * np.exp(-s_t / (d / 6.5)), 6500)
    z = np.zeros(int(pre * SR))
    return np.concatenate([z, l]), np.concatenate([z, r])


def verb(bus, wet, d=2.6):
    IRL, IRR = ir(d); m = (bus.L + bus.R) / 2
    bus.addst(fftconvolve(m, IRL)[:N] * wet, fftconvolve(m, IRR)[:N] * wet)


def _wr(path, l, r):
    st = np.stack([l, r], 1)
    with wave.open(path, 'wb') as f:
        f.setnchannels(2); f.setsampwidth(3); f.setframerate(SR)
        x = (np.clip(st, -1, 1) * (2 ** 23 - 1)).astype('<i4')
        f.writeframes(np.frombuffer(x.tobytes(), np.uint8).reshape(-1, 4)[:, :3].tobytes())


def _meas(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    summ = err[err.rindex('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1))


def master(fd, music, sfx, onscreen=(), mus_db=-21, sfx_db=-12, duck_db=6.0, onscreen_db=3.0, target=-15.0):
    """voz (audio/vo_track.wav) + música + efeitos; ducking com a fala, recuo extra nas falas em quadro;
    ganho linear + limitador sobreamostrado até o alvo de loudness (pico verdadeiro ≤ −1 dBTP)."""
    with wave.open(os.path.join(fd, 'audio', 'vo_track.wav')) as f:
        raw = f.readframes(f.getnframes()); sw = f.getsampwidth()
    vo = (np.frombuffer(raw, '<i2').astype(np.float64) / 32767) if sw == 2 else None
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    vo = hp(vo, 80)
    vir = np.exp(-np.arange(int(.35 * SR)) / SR / .06) * rng.standard_normal(int(.35 * SR))
    vroom = fftconvolve(vo, lp(vir, 5000))[:N]
    vroom *= .035 / (np.abs(vroom).max() + 1e-9) * np.abs(vo).max()
    hop = 240
    rms = np.sqrt(np.convolve(vo ** 2, np.ones(hop * 4) / (hop * 4), 'same'))
    gs = (rms > 10 ** (-42 / 20)).astype(float)[::hop]; out = np.empty(len(gs)); z = 0.0
    aa, ar = np.exp(-hop / (.12 * SR)), np.exp(-hop / (.45 * SR))
    for i, v in enumerate(gs):
        z = aa * z + (1 - aa) * v if v > z else ar * z + (1 - ar) * v
        out[i] = z
    duck = np.interp(np.arange(N), np.arange(len(gs)) * hop, out)
    ons = np.zeros(N)
    for a, b in onscreen:
        ons = np.maximum(ons, np.clip(np.minimum((tt - a + .4) / .4, (b + .5 - tt) / .5), 0, 1))
    mg = 10 ** (-(duck_db * duck + onscreen_db * ons) / 20); sg = 10 ** (-3.0 * duck / 20)
    MUS, SFXL = 10 ** (mus_db / 20), 10 ** (sfx_db / 20)
    mL, mR = music.L * MUS * mg, music.R * MUS * mg
    sL, sR = sfx.L * SFXL * sg, sfx.R * SFXL * sg
    L = mL + sL + vo + vroom; R = mR + sR + vo + vroom
    fo = np.clip((DUR - tt) / .25, 0, 1) ** .5; L *= fo; R *= fo
    A = os.path.join(fd, 'audio'); pre = os.path.join(A, 'mix_pre.wav')
    pk = max(np.abs(L).max(), np.abs(R).max())
    _wr(pre, L / pk * .7, R / pk * .7)
    _wr(os.path.join(A, 'm_only.wav'), mL / pk * .7, mR / pk * .7)
    _wr(os.path.join(A, 's_only.wav'), sL / pk * .7, sR / pk * .7)
    _wr(os.path.join(A, 'v_only.wav'), (vo + vroom) / pk * .7, (vo + vroom) / pk * .7)
    out = os.path.join(A, 'mix.wav')
    I0, _ = _meas(pre); gain = target - I0
    for it in range(5):
        af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
        I, TP = _meas(out)
        print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico verdadeiro {TP:.2f} dBTP')
        if abs(I - target) < .15 and TP <= -1.0: break
        gain += target - I
    # relação voz/música por janela de fala
    db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    return [(round(db((vo + vroom)[int(a * SR):int(b * SR)]) - db(((mL + mR) / 2)[int(a * SR):int(b * SR)]), 1)) for a, b in onscreen]
