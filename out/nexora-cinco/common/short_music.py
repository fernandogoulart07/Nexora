"""Trilha dos curtas de 14–16 s (120 BPM): instrumentos e acabamento comuns (vêm do w14-buy/music.py).

Cada curta compõe só o arranjo no próprio music.py:
    from short_music import *
    M = Track(D, seed=1501)                  # lê tl.json (E, sfx, words, vo) e prepara os barramentos
    M.place(M.music, kick(...), t, gain=.4) … M.pads(...) … M.gap(7.75, 8.0)
    M.finish(ref=(1.05, 6.45))               # grava audio/mix.wav (−14 LUFS, pico ≤ −1 dBTP)

Barramentos: music (bateria, baixo, lead), pl (plucks e sinos, com eco), wide (acordes largos, com pump e eco curto).
Acabamento (finish), na ordem: pump nos acordes, ecos, silêncios secos antes dos cortes (gap), reverb, nível da rádio do site
(RMS da música = MUS_REF no trecho ref), música abaixando com a fala como no site (0,55 → 0,2, constante de 0,25 s), efeitos
do site (../f5-filter/sfx/audio/sfx/NOME.f32, gravados com o master do site) no volume relativo real, voz (audio/vo.wav em
tl.json → vo.at) VOZ dB acima da música cheia, loudness. Nada de efeito sintetizado: os sons de efeito são todos do site."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth as sy
from synth import T, note, env, lp, hp, bp, sub, kick, hat, SR

SFXD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'f5-filter', 'sfx', 'audio', 'sfx')


# ---------------------------------------------------------------- instrumentos
def saw(f, s_t, ph=0.0): return 2 * ((f * s_t + ph) % 1.0) - 1


def supersaw(ms, d, a=.02, r=.25, voices=5, det=.28):
    s_t = T(d); s = np.zeros(len(s_t))
    for m in ms:
        f = note(m)
        for v in range(voices):
            dd = (v - (voices - 1) / 2) / ((voices - 1) / 2) * det / 100
            s += saw(f * (1 + dd), s_t, sy.rng.random()) * .22
        s += np.sin(2 * np.pi * f * s_t) * .3
    return s * env(len(s_t), a, r, 1.4)


def lead(m, d, glide_from=None, fc=4600):
    s_t = T(d); f = note(m)
    if glide_from is not None: f = note(glide_from) + (f - note(glide_from)) * (1 - np.exp(-s_t / .025))
    vib = 1 + .0045 * np.sin(2 * np.pi * 5.6 * s_t) * np.clip((s_t - .12) / .15, 0, 1)
    ph = np.cumsum(f * vib) / SR
    s = (2 * (ph % 1) - 1) * .5 + (2 * ((ph * 1.004 + .3) % 1) - 1) * .5 + .35 * np.sin(2 * np.pi * ph * .5)
    return lp(s, fc) * env(len(s_t), .008, .07)


def spluck(m, d=.45, dec=7.0, nh=14, bright=1.0):
    """pluck aditivo: harmônicos que caem mais depressa que a fundamental"""
    s_t = T(d); f = note(m); s = np.zeros(len(s_t))
    for h in range(1, nh + 1):
        if f * h > 15000: break
        s += np.sin(2 * np.pi * h * f * s_t + h * .7) / h ** (1.15 / bright) * np.exp(-s_t * dec * (1 + .32 * (h - 1) / bright))
    return s * env(len(s_t), .002, .03)


def clap():
    s_t = T(.3); n = bp(sy.rng.standard_normal(len(s_t)), 900, 5200); e = np.zeros(len(s_t))
    for k, o in enumerate((0, .011, .023)): e += np.exp(-np.clip(s_t - o, 0, None) / .006) * (s_t >= o) * (.8 if k < 2 else 1)
    e += np.exp(-np.clip(s_t - .023, 0, None) / .09) * (s_t >= .023) * .45
    return n * e


def ohat(): return hp(sy.rng.standard_normal(int(.25 * SR)), 7000) * np.exp(-T(.25) / .07)
def chat(g=1.0, d=.06, dec=.016, fc=6500): return hp(hat(d, dec), fc) * g


def snare(g=1.0):
    s_t = T(.2)
    return (bp(sy.rng.standard_normal(len(s_t)), 1000, 7500) * np.exp(-s_t / .045) * .75
            + np.sin(2 * np.pi * 200 * s_t) * np.exp(-s_t / .025) * .5) * g


def rim():
    s_t = T(.08)
    return (np.sin(2 * np.pi * 1650 * s_t) * .6 + bp(sy.rng.standard_normal(len(s_t)), 2500, 6000) * .5) * np.exp(-s_t / .012)


def bell(m, d=1.6, bright=1.0):
    s_t = T(d); f = note(m)
    s = np.sin(2 * np.pi * f * s_t + 1.2 * np.sin(2 * np.pi * 2 * f * s_t) * np.exp(-s_t / .18)) * np.exp(-s_t / .55)
    s += .25 * np.sin(2 * np.pi * 3 * f * s_t) * np.exp(-s_t / .09)
    return lp(s, 5200 * bright) * env(len(s_t), .002, .15)


def boom(d=2.2, f0=50):
    """impacto grave (bumbo longo + sub): instrumento da trilha, não efeito"""
    s_t = T(d); f = f0 * (1 + 1.4 * np.exp(-s_t / .04))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s_t / .6) * env(len(s_t), .002, .3)


def bass_slide(m0, m1, d, g=1.0):
    s_t = T(d); f = note(m0) * 2 ** (((m1 - m0) / 12) * (s_t / d) ** 2)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(len(s_t), .05, .05) * g


# ---------------------------------------------------------------- faixa
class Track:
    def __init__(self, D, seed, bpm=120):
        self.D = D; self.TL = json.load(open(os.path.join(D, 'tl.json'))); self.E = self.TL['E']; self.DUR = self.TL['duration']
        sy.init(self.DUR, seed=seed); self.N = sy.N; self.tt = sy.tt
        self.target = float(os.environ.get('LUFS', -14.0))
        self.mus_ref = float(os.environ.get('MUS', .022))       # RMS da música (rádio do site: estação × 0,55 ≈ 0,011–0,027)
        self.voice_db = float(os.environ.get('VOZ', 5.0))       # voz acima da música cheia (sem abaixar)
        self.beat = 60 / bpm; self.bar = 4 * self.beat; self.s16 = self.beat / 4
        self.music = sy.Bus(); self.pl = sy.Bus(); self.wide = sy.Bus()
        self.kicks = []; self.gaps = []

    def place(self, bus, sig, t, pan=0.0, gain=1.0):
        if gain > 1e-5: bus.add(sig, t, pan=pan, gain=gain)

    def kick(self, t, g=.45, d=.42, dec=.13, f0=46, f1=80):
        self.place(self.music, kick(d, dec, f0, f1), t, gain=g); self.kicks.append(t)

    def boom(self, t, g=.34, d=2.2, f0=50):
        self.place(self.music, boom(d, f0), t, gain=g); self.kicks.append(t)

    def pads(self, spans, x_pts, g_pts, lvl=.055, first_attack=.6):
        """spans = [(t0, t1, notas)] encostados; x_pts = abertura do filtro 0–1 (escuro → aberto); g_pts = volume"""
        sig = np.zeros(self.N)
        for j, (t0, t1, ms) in enumerate(spans):
            s = sy.saw_pad(ms, t1 - t0 + .5, first_attack if j == 0 else .03, .5 if t1 < self.DUR - .5 else 1.4, det=.08, saw=.22, sine=.5)
            i = int(t0 * SR); n = min(len(s), self.N - i); sig[i:i + n] += s[:n]
        dark, mid, bright = lp(sig, 900), lp(sig, 2400), lp(sig, 6000)
        x = sy.curve(x_pts); wd = np.clip(1 - 2 * x, 0, 1); wb = np.clip(2 * x - 1, 0, 1)
        mix = dark * wd + mid * (1 - wd - wb) + bright * wb
        g = sy.curve(g_pts) * lvl
        self.music.addst(mix * g, mix * g)

    def gap(self, a, b):
        """silêncio seco de a até b (só a cauda curta), como o vácuo antes de um drop"""
        self.gaps.append((a, b))

    def finish(self, ref, pump_depth=.7, label=''):
        N, D, TL = self.N, self.D, self.TL
        pump = np.ones(N)
        for t in sorted(self.kicks):
            i = int(t * SR); n = min(N - i, int(.45 * SR))
            if n > 0: pump[i:i + n] = np.minimum(pump[i:i + n], 1 - pump_depth * np.exp(-np.arange(n) / SR / .1))
        self.wide.L *= pump; self.wide.R *= pump
        delay(self.pl, d=.375, fb=.35, n=4, wet=.45); delay(self.wide, d=.25, fb=.25, n=2, wet=.25)
        for bus in (self.pl, self.wide): self.music.addst(bus.L, bus.R)
        music = self.music
        for a, b in self.gaps:
            g = np.ones(N); i0, i1 = int(a * SR), int(b * SR); g[i0:i1] = np.exp(-np.arange(i1 - i0) / SR / .035)
            music.L *= g; music.R *= g
        sy.verb(music, .16, 1.8)
        for a, b in self.gaps:
            g = np.ones(N); i0, i1 = int(a * SR) + int(.06 * SR), int(b * SR); g[i0:i1] = .25; music.L *= g; music.R *= g
        r0, r1 = int(ref[0] * SR), int(ref[1] * SR)
        rms = np.sqrt(np.mean(((music.L + music.R) / 2)[r0:r1] ** 2))
        mL, mR = music.L * self.mus_ref / rms, music.R * self.mus_ref / rms
        # ---- fala: abaixa a música como o site (0,55 → 0,2) e põe a voz
        vo = np.zeros(N); spans = []
        if TL.get('words') and TL.get('vo'):
            for w in TL['words']:
                a, b = w['s'], w['e']
                if spans and a - spans[-1][1] < .45: spans[-1][1] = b
                else: spans.append([a, b])
            ev = sorted([(a - .05, .2 / .55) for a, b in spans] + [(b + .15, 1.0) for a, b in spans])
            gb = np.empty(N); v = 1.0; kk = 0; cur = None; blk = 64
            for i in range(0, N, blk):
                t = i / SR
                while kk < len(ev) and ev[kk][0] <= t: cur = ev[kk]; kk += 1
                if cur: v = cur[1] + (v - cur[1]) * np.exp(-(blk / SR) / .25)
                gb[i:i + blk] = v
            mL *= gb; mR *= gb
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, TL['vo']['file']), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                                 capture_output=True, check=True).stdout
            x = hp(np.frombuffer(raw, np.float32).astype(np.float64), 80)
            i0 = int(round(TL['vo']['at'] * SR)); n = min(len(x), N - i0); vo[i0:i0 + n] = x[:n]
            on = np.zeros(N, bool)
            for a, b in spans: on[int(a * SR):int(b * SR)] = True
            vo *= self.mus_ref * 10 ** (self.voice_db / 20) / np.sqrt(np.mean(vo[on] ** 2))
        # ---- efeitos do site
        sL, sR = np.zeros(N), np.zeros(N)
        for e in TL['sfx']:
            x = np.fromfile(os.path.join(SFXD, e['k'] + '.f32'), np.float32).astype(np.float64).reshape(-1, 2) * e.get('g', 1.0)
            i0 = int(round(e['t'] * SR)); n = min(len(x), N - i0)
            sL[i0:i0 + n] += x[:n, 0]; sR[i0:i0 + n] += x[:n, 1]
        # ---- soma e loudness
        L = mL + sL + vo; R = mR + sR + vo
        fo = np.clip((self.DUR - self.tt) / .35, 0, 1); L *= fo; R *= fo
        A = os.path.join(D, 'audio'); os.makedirs(A, exist_ok=True); pre = os.path.join(A, 'mix_pre.wav')
        pk = max(np.abs(L).max(), np.abs(R).max()); sc = .7 / pk
        sy._wr(pre, L * sc, R * sc)
        I0, _ = sy._meas(pre); gain = self.target - I0
        stems = dict(m_only=(mL, mR), s_only=(sL, sR))
        if spans: stems['v_only'] = (vo, vo)
        for nm, (l, r) in stems.items():
            gg = sc * 10 ** (gain / 20); sy._wr(os.path.join(A, nm + '.wav'), np.clip(l * gg, -1, 1), np.clip(r * gg, -1, 1))
        out = os.path.join(A, 'mix.wav')
        for it in range(6):
            af = f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s24le', out], check=True)
            I, TP = sy._meas(out)
            print(f'passo {it}: ganho {gain:+.2f} dB -> {I:.2f} LUFS, pico verdadeiro {TP:.2f} dBTP')
            if abs(I - self.target) < .15 and TP <= -1.0: break
            gain += self.target - I
        db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
        mm = (mL + mR) / 2; ss = (sL + sR) / 2
        for e in TL['sfx']:
            a, b = int(e['t'] * SR), int((e['t'] + .5) * SR)
            print(f"{e['k']:7s} {e['t']:6.2f}: efeito − música {db(ss[a:b]) - db(mm[a:b]):+5.1f} dB")
        for a, b in spans:
            i, j = int(a * SR), int(b * SR)
            print(f'fala {a:5.2f}–{b:5.2f}: voz − música {db(vo[i:j]) - db(mm[i:j]):+.1f} dB · voz − efeitos {db(vo[i:j]) - db(ss[i:j]):+.1f} dB')
        return out


def delay(bus, d=.375, fb=.38, n=5, fc=3800, wet=.5):
    """eco em pingue-pongue"""
    m = lp((bus.L + bus.R) / 2, fc); k = int(d * SR); N = len(m)
    for i in range(1, n + 1):
        g = wet * fb ** (i - 1); sh = np.zeros(N); sh[k * i:] = m[:N - k * i]
        if i % 2: bus.L += sh * g
        else: bus.R += sh * g
