"""The band of THE PARTNER (new here: a strumstick from VCSL, plucked fast on two strings like a mandolin; and before: clarinet, bassoon and flute from VSCO 2 CE, concert harp, bongos and two hands that clap from VCSL): a small sampler over real recordings (all CC0): upright bass and brushes by Karoryfer (meatbass, swirly-drums), muted trumpet,
trombones, horn, tuba, strings, glockenspiel, timpani and cymbals from VSCO 2 CE, vibraphone, Steinway, chromatic harmonica (two of them and
its accents, in octaves, make the bandoneon) and rubbed wine glasses from VCSL (both Versilian Studios).
A melody is best played with line(): one breath, notes that melt into each other. Every note is the nearest recording, moved to the right pitch by what is measured in it (file names are not trusted), with its own attack, bend,
vibrato and swell. Instruments live outside the project: NXV_BAND (default /home/user)."""
import glob, json, os, re, random
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
SR = 48000; Z = os.environ.get('NXV_BAND', '/home/user'); V, C, K = Z + '/sgossner/vsco-2-ce/', Z + '/sgossner/vcsl/', Z + '/sfzinstruments/'
W = os.environ['NXV_WORK']; PC = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
rnd = random.Random(42)
SRC = {  # name: (folder, pattern of the files, group that says how loud)
 'bass': (K + 'karoryfer.meatbass/Samples/pizz', r'^(a|c|eb|gb)(\d)_vl(\d+)_rr\d\.wav$'), 'trumpet': (V + 'Brass/Trumpet/harmonM-sus', r'_([A-G]#?)(\d)_v(\d)'), 'open': (V + 'Brass/Trumpet/susvib', r'_([A-G]#?)(\d)_v(\d)'),
 'stab': (V + 'Brass/Trumpet/stac', r'_([A-G]#?)(\d)_v(\d)'), 'bone': (V + 'Brass/OldTrombone/Sustain', r'_([A-G]#?)(\d)_v(\d)'), 'bonest': (V + 'Brass/Tenor Trombone/stac', r'_([A-G]#?)(\d)_v(\d)'), 'tuba': (V + 'Brass/Tuba/stac', r'_([A-G]#?)(\d)_v(\d)'),
 'ctrem': (V + 'Strings/Cello Section/trem', r'_([A-G]#?)(\d)_v(\d)'), 'cello': (V + 'Strings/Cello Section/susvib', r'_([A-G]#?)(\d)_v(\d)'), 'cpizz': (V + 'Strings/Cello Section/pizzT', r'_([A-G]#?)(\d)_v(\d)'), 'vtrem': (V + 'Strings/Violin Section/Trem', r'_([A-G]#?)(\d)_v(\d)'),
 'violin': (V + 'Strings/Violin Section/susVib', r'_([A-G]#?)(\d)_v(\d)'), 'viola': (V + 'Strings/Viola Section/susvib', r'_([A-G]#?)(\d)_v(\d)'), 'pizz': (V + 'Strings/Violin Section/Pizz', r'_([A-G]#?)(\d)_v(\d)'),
 'sax': (C + 'Aerophones/Reed Aerophones/Tenor Saxophone/Non-Vibrato', r'_([A-G]#?)(\d)_vl(\d)'), 'vibes': (C + 'Idiophones/Struck Idiophones/Vibraphone/Soft Mallets', r'_([A-G]#?)(\d)_v(\d)'), 'bowed': (C + 'Idiophones/Struck Idiophones/Vibraphone/Bowed', r'_([A-G]#?)(\d)()_'),
 'bdn': (C + 'Aerophones/Free Aerophones/Harmonica-Hohner-Super64/Sustains/Normal', r'_([A-G]#?)(\d)()\.wav'), 'bdna': (C + 'Aerophones/Free Aerophones/Harmonica-Hohner-Super64/Sustains/Accented', r'_([A-G]#?)(\d)()\.wav'),
 'glass': (C + 'Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow', r'_([A-G]#?)(\d)()_'),
 'clar': (V + 'Woodwinds/Clarinet/susLong', r'_([A-G]#?)(\d)_v(\d)'), 'clst': (V + 'Woodwinds/Clarinet/stac', r'_([A-G]#?)(\d)_v(\d)'), 'bsn': (V + 'Woodwinds/Bassoon/sus', r'_([A-G]#?)(\d)_v(\d)'), 'bsst': (V + 'Woodwinds/Bassoon/stac', r'_([A-G]#?)(\d)_v(\d)'),
 'flute': (V + 'Woodwinds/Flute/expvib', r'_([A-G]#?)(\d)_v(\d)'), 'harp': (C + 'Chordophones/Composite Chordophones/Concert Harp', r'_([A-G]#?)(\d)_(?:mf|f|p|mp|ff)(\d)'),
 'xylo': (C + 'Idiophones/Struck Idiophones/Xylophone/Hard Mallets', r'_([A-G]#?)(\d)_(pp|ff)_'), 'honky': (C + 'Chordophones/Zithers/Upright Piano, Knight/Sustains', r'(?=.*_rr1_([A-G]#?)(\d)\.wav)Player_vl(\d)'),
 'slo': (C + 'Aerophones/Reed Aerophones/Saxello/Vibrato', r'_([A-G]#?)(\d)_vl(\d)'), 'slst': (C + 'Aerophones/Reed Aerophones/Saxello/Staccato', r'_([A-G]#?)(\d)_vl(\d)'),
 'strum': (C + 'Chordophones/Composite Chordophones/Strumstick/Finger', r'Main_([A-G]#?)(\d)_vl(\d)'),
 'glock': (V + 'Percussion/Glock', r'_([A-G]#?)(\d)()\.wav'), 'horn': (V + 'Brass/F Horn/mute', r'_([A-G]#?)(\d)_v(\d)'),
 'piano': (C + 'Chordophones/Zithers/Grand Piano, Steinway B/Sus', r'_([A-G]#?)(\d)_vl(\d)'), 'timp': (V + 'Percussion/Timpani', r'()()_?v(\d)')}


def f0(x, sr, lo, hi):                                                      # YIN on the body of the note, median of several windows
    n = int(sr * .09) if lo > 60 else int(sr * .14); R = []
    for a in np.linspace(.16, min(.9, len(x) / sr * .5), 7):
        s = x[int(a * sr):int(a * sr) + 2 * n]
        if len(s) < 2 * n: break
        T = np.arange(int(sr / hi), int(sr / lo) + 2); T = T[T < n]; F = np.fft.rfft(s, 4 * n); w = s[:n]; r = np.fft.irfft(F * np.conj(np.fft.rfft(w, 4 * n)))[:n]; c = np.concatenate([[0], np.cumsum(s * s)]); d = c[n] + (c[n:2 * n] - c[:n]) - 2 * r[:n]; d = np.maximum(d, 0); m = np.ones(n); m[1:] = d[1:] * np.arange(1, n) / np.maximum(np.cumsum(d[1:]), 1e-12); q = m[T]; ok = np.where(q < .16)[0]; i = ok[0] if len(ok) else int(np.argmin(q))
        while i + 1 < len(q) and q[i + 1] < q[i]: i += 1
        t = T[i]
        if 0 < i < len(q) - 1: a0, b0, c0 = m[t - 1], m[t], m[t + 1]; t = t + .5 * (a0 - c0) / max(a0 - 2 * b0 + c0, 1e-9)
        R.append(sr / t)
    return float(np.median(R)) if R else 0


def read(p):
    x, sr = sf.read(p, dtype='float32', always_2d=True); x = x if x.shape[1] == 2 else np.repeat(x, 2, 1); m = np.abs(x).max(1); pk = m.max() or 1; on = int(np.argmax(m > pk * .06)); return x[max(0, on - int(.004 * sr)):], sr


def index():
    J = f'{W}/band.json'
    D = json.load(open(J)) if os.path.exists(J) else {}
    if all(k in D for k in SRC): return D
    for k, (d, pat) in SRC.items():
        if k in D: continue
        L = []
        for p in sorted(glob.glob(d + '/*.wav')):
            g = re.search(pat, os.path.basename(p))
            if not g: continue
            pc, o, v = g.groups(); v = {'pp': 1, 'ff': 2}.get(v) or int(v or 1); x, sr = read(p); m = x.mean(1); rms = float(np.sqrt((m[int(.03 * sr):int(.5 * sr)] ** 2).mean()) + 1e-9)
            if k == 'timp': L.append([p, 0, v, rms]); continue
            if k == 'bass': pc = {'a': 'A', 'c': 'C', 'eb': 'D#', 'gb': 'F#'}[pc]
            guess = 440 * 2 ** ((PC[pc] + 12 * (int(o) + 1) - 69) / 12); f = f0(m, sr, max(28, guess * .45), guess * 4.6); n = 69 + 12 * np.log2(max(f, 1) / 440); near = min((PC[pc] + 12 * q for q in range(0, 10)), key=lambda q: abs(q - n))
            if abs(near - n) > .6: L.append([p, None, v, rms, near, n]); continue
            L.append([p, n, v, rms])
        good = [e for e in L if e[1] is not None]; sh = 0
        if k != 'timp' and good:                                          # the octave the folder is written in, by the majority
            off = [round((e[1] - (PC[{'a': 'A', 'c': 'C', 'eb': 'D#', 'gb': 'F#'}.get(re.search(pat, os.path.basename(e[0])).group(1), re.search(pat, os.path.basename(e[0])).group(1))] + 12 * (int(re.search(pat, os.path.basename(e[0])).group(2)) + 1))) / 12) for e in good]; sh = max(set(off), key=off.count)
            for e in L:
                g = re.search(pat, os.path.basename(e[0])); pc = {'a': 'A', 'c': 'C', 'eb': 'D#', 'gb': 'F#'}.get(g.group(1), g.group(1)); want = PC[pc] + 12 * (int(g.group(2)) + 1 + sh); e[1] = want + ((e[1] - want) if e[1] is not None and abs(e[1] - want) < .6 else 0); del e[4:]
        D[k] = L; print(k, len(L), 'measured', len(good), 'octave', sh, 'range', min((e[1] for e in L), default=0), max((e[1] for e in L), default=0), 'detune', np.round(np.std([e[1] - round(e[1]) for e in L]) * 100, 1), 'cents')
    json.dump(D, open(J, 'w')); return D


IX = index(); CACHE = {}
def raw(p):
    if p not in CACHE: CACHE[p] = read(p)
    return CACHE[p]


class Part:
    """One player: a stem of N seconds. note(t, midi, seconds, loudness 0..1, …)."""
    def __init__(s, name, dur, gain=1.0, pan=0.0, width=.6): s.n, s.y, s.g, s.pan, s.wd, s.last = name, np.zeros((int(dur * SR), 2), np.float32), gain, pan, width, None
    def pick(s, k, n, v):
        L = IX[k]; ns = sorted({round(e[1]) for e in L}, key=lambda q: (abs(q - n), q > n)); L = [e for e in L if round(e[1]) == ns[0]]; vs = sorted({e[2] for e in L}); L = [e for e in L if e[2] == vs[min(len(vs) - 1, int(v * len(vs)))]]; L2 = [e for e in L if e[0] != s.last] or L; e = rnd.choice(L2); s.last = e[0]; return e
    def add(s, t, x):
        a = int(round(t * SR)); m = x.mean(1, keepdims=True); x = m + (x - m) * s.wd; l, r = np.cos((s.pan + 1) * np.pi / 4) * 1.414, np.sin((s.pan + 1) * np.pi / 4) * 1.414; x = x * [[l, r]]
        if a < 0: x = x[-a:]; a = 0
        n = min(len(x), len(s.y) - a)
        if n > 0: s.y[a:a + n] += x[:n] * s.g
    def note(s, t, n, d, v=.6, k=None, at=.004, rel=.08, bend=0, bt=.09, vib=0, vr=5.4, vd=.28, swell=None, off=0, fall=0, cut=None, hum=.004, eq=None):
        """bend: semitones it starts below (scoop) · vib: cents · swell: [(share of the length, gain)…] · fall: semitones it drops at the end · off: seconds skipped in the recording"""
        k = k or s.n; e = s.pick(k, n, v); x, sr = raw(e[0]); N = int((d + rel) * SR); T = np.arange(N) / SR; c = (n - e[1]) + 0. * T
        if bend: c -= bend * np.maximum(0, 1 - T / bt) ** 1.7
        if vib: c += vib / 100 * np.clip((T - vd) / .30, 0, 1) * np.sin(2 * np.pi * vr * (T - vd) * (1 + .02 * np.sin(T * 3)))
        if fall: c -= fall * np.clip((T - (d - .16)) / (.16 + rel), 0, 1) ** 1.6
        pos = off * sr + np.concatenate([[0], np.cumsum(2 ** (c[:-1] / 12))]) * sr / SR; L = len(x); loop = pos[-1] > L - 8
        if loop:                                                          # longer than the recording: go back and forth in its body, crossfaded
            a, b = int(L * .35), int(L * .80); f = int(.25 * sr); y = x[:b].copy(); seg = x[a:b].copy(); w = np.linspace(0, 1, f)[:, None]
            while len(y) < pos[-1] + 9: y[-f:] = y[-f:] * np.cos(w * np.pi / 2) + seg[:f] * np.sin(w * np.pi / 2); y = np.concatenate([y, seg[f:]])
            x = y
        i = pos.astype(int); i = np.minimum(i, len(x) - 3); f = (pos - i)[:, None].astype(np.float32); p0, p1, p2, p3 = x[np.maximum(i - 1, 0)], x[i], x[i + 1], x[i + 2]; y = p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))
        g = np.minimum(1, T / at) * np.where(T < d, 1, np.maximum(0, 1 - (T - d) / rel) ** 1.5)
        if swell: g = g * np.interp(T / d, *zip(*swell))
        lv = .10 / e[3] * (.18 + .82 * v ** 1.5); lv *= min(1, 4.2 / (float(np.abs(x[:int(.08 * sr)]).max()) / e[3])) if k == 'strum' else 1;                  # a short string is all attack: it is measured by that
        y = y * (g * lv)[:, None]
        if cut: y = sosfilt(butter(2, cut, 'low', fs=SR, output='sos'), y, 0)
        s.add(t + rnd.gauss(0, hum), y.astype(np.float32))
    def chord(s, t, ns, d, v=.6, roll=0, **o):
        for i, n in enumerate(ns): s.note(t + i * roll, n, d - i * roll, v * rnd.uniform(.94, 1.06), **o)
    def line(s, N, v=.6, k=None, slur=.055, late=.0, vib=24, vr=5.2, breath=.5, scoop=.5, bright=1.0, arch=.38, fall=0, rel=.16):
        """A phrase in one breath: N = [(t, midi, seconds, accent)…]. A wind player does not start again at every note: the air goes on, the finger moves. So from the second note of a slur on,
        the attack of the recording is skipped, the two notes melt over `slur` seconds and the pitch slides a little through the change. Loudness is one arch over the whole phrase, and louder is
        also brighter; the vibrato comes late and grows; the pitch is never quite still; and one hears the breath that is taken before."""
        k = k or s.n; N = [(*q, 0)[:4] for q in N]; t0, t1 = N[0][0], N[-1][0] + N[-1][2]; top = max(range(len(N)), key=lambda i: N[i][1] + 2.5 * min(N[i][2], 1.6)); pk = np.clip((N[top][0] + .4 * N[top][2] - t0) / (t1 - t0), .25, .8); r = np.random.default_rng(int(t0 * 1000) % 99991)
        A = lambda T: (1 - arch) + arch * np.sin(np.clip(np.where((T - t0) / (t1 - t0) < pk, .5 * (T - t0) / (t1 - t0) / pk, .5 + .5 * ((T - t0) / (t1 - t0) - pk) / (1 - pk)), 0, 1) * np.pi) ** .8
        if breath: n = int(.20 * SR); q = sosfilt(butter(2, [1300, 5200], 'band', fs=SR, output='sos'), r.standard_normal((n, 2)), 0) * (np.linspace(0, 1, n) ** 2.2 * np.minimum(1, np.linspace(9, 0, n)))[:, None]; s.add(t0 - .23, (q * .0042 * breath * (.5 + v)).astype(np.float32))
        for i, (t, n, d, ac) in enumerate(N):
            t = t + late + (r.normal(0, .005) if i else 0); pr = i > 0 and N[i - 1][0] + N[i - 1][2] > N[i][0] - .035; nx = i + 1 < len(N) and t + d > N[i + 1][0] - .035; same = pr and N[i - 1][1] == n; join = pr and not same; vv = min(1, v * (1 + .16 * ac) * float(A(np.array(t + .4 * d))) * (1.04 if d > .5 else .97)); e = s.pick(k, n, vv); x, sr = raw(e[0]); hold = slur if nx else rel; M = int((d + hold) * SR); T = np.arange(M) / SR
            c = (n - e[1]) + 0 * T; g1 = r.standard_normal(M // 960 + 3); g1 = np.convolve(g1, np.ones(3) / 3, 'same'); c += .045 * np.interp(T * 50, np.arange(len(g1)), g1)                       # five cents of life
            if join: iv = np.clip(N[i - 1][1] - n, -4, 4); c += iv * .42 * np.maximum(0, 1 - T / (slur * 1.15)) ** 2
            elif not pr and scoop: c -= scoop * np.maximum(0, 1 - T / .10) ** 1.7
            if nx: iv = np.clip(N[i + 1][1] - n, -4, 4); c += iv * .30 * np.clip((T - d + .012) / (slur + .012), 0, 1) ** 2
            if vib and d > .42: gr = np.clip((T - .24 - .12 * r.random()) / max(.35, d * .5), 0, 1); c += vib / 100 * gr * np.sin(2 * np.pi * np.cumsum(vr * (1 + .05 * gr) * (1 + .03 * np.sin(T * 2.3 + i))) / SR)
            if fall and i == len(N) - 1: c -= fall * np.clip((T - (d - .20)) / (.20 + rel), 0, 1) ** 1.6
            off = .11 if join else 0; pos = off * sr + np.concatenate([[0], np.cumsum(2 ** (c[:-1] / 12))]) * sr / SR; L = len(x)
            if pos[-1] > L - 8:
                a, b = int(L * .35), int(L * .80); f = int(.25 * sr); y = x[:b].copy(); seg = x[a:b].copy(); w = np.linspace(0, 1, f)[:, None]
                while len(y) < pos[-1] + 9: y[-f:] = y[-f:] * np.cos(w * np.pi / 2) + seg[:f] * np.sin(w * np.pi / 2); y = np.concatenate([y, seg[f:]])
                x = y
            j = np.minimum(pos.astype(int), len(x) - 3); f = (pos - j)[:, None].astype(np.float32); p0, p1, p2, p3 = x[np.maximum(j - 1, 0)], x[j], x[j + 1], x[j + 2]; y = p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))
            up = np.sin(np.minimum(1, T / (slur if join else .018)) * np.pi / 2) ** (1 if join else 1.4); dn = np.where(T < d, 1, np.cos(np.clip((T - d) / hold, 0, 1) * np.pi / 2) ** (1 if nx else 1.6)); a = A(t + T); inner = 1 + (.10 * np.sin(np.pi * np.clip(T / d, 0, 1)) if d > .5 else 0) - .10 * np.clip((T - .6 * d) / d, 0, 1); lv = .10 / e[3] * (.18 + .82 * (v * (1 + .16 * ac)) ** 1.5)
            lo = sosfilt(butter(1, 1500, 'low', fs=SR, output='sos'), y, 0); h = 1 + bright * np.clip(1.5 * (a * (.6 + .6 * v) - .78), -.55, .5); y = (lo + (y - lo) * h[:, None]) * (up * dn * a * inner * lv)[:, None]; s.add(t, y.astype(np.float32))
    def hit(s, t, pat, v=.7, g=1.0, d=None, rate=1.0, off=0, at=.002, rel=.12, cut=None, hum=.003):
        """a drum: the recording whose number is nearest to the loudness asked for"""
        F = CACHE.setdefault('?' + pat, sorted(glob.glob(pat))); vs = sorted({int(q.group(1)) for q in (re.search(r'_(?:vl|v|dl)(\d+)', f) for f in F) if q}); sel = [f for f in F if not vs or int(re.search(r'_(?:vl|v|dl)(\d+)', f).group(1)) == vs[min(len(vs) - 1, int(v * len(vs)))]]; sel2 = [f for f in sel if f != s.last] or sel; p = rnd.choice(sel2); s.last = p; x, sr = raw(p); x = x[int(off * sr):]; N = min(int((len(x) - 3) / rate * SR / sr), int((d + rel) * SR) if d else 10 ** 9); q = np.arange(N) * rate * sr / SR; i = q.astype(int); f = (q - i)[:, None]; y = x[i] * (1 - f) + x[i + 1] * f; T = np.arange(N) / SR; e = np.minimum(1, T / at) * (np.clip(1 - (T - d) / rel, 0, 1) if d else np.clip((N / SR - T) / .05, 0, 1)); pk = CACHE.setdefault('!' + p, float(np.abs(x).max()) or 1); y = y * (e * g * (.12 + .88 * v ** 1.4) * .5 / pk)[:, None]
        if cut: y = sosfilt(butter(2, cut, 'low', fs=SR, output='sos'), y, 0)
        s.add(t + rnd.gauss(0, hum), y.astype(np.float32))


def room(x, t60=1.1, pre=.012, hp=220, lp=5200, seed=3):
    """a small dark club: a few early walls and a soft tail"""
    r = np.random.default_rng(seed); n = int(t60 * 1.3 * SR); t = np.arange(n) / SR; h = r.normal(size=(n, 2)) * (10 ** (-3 * t / t60))[:, None]; h[:int(.018 * SR)] *= np.linspace(0, 1, int(.018 * SR))[:, None]; h = sosfilt(butter(2, [hp, lp], 'band', fs=SR, output='sos'), h, 0); h /= np.sqrt((h ** 2).sum(0)); h *= .7
    for d, g, p in ((.009, .5, -.5), (.014, .42, .6), (.021, .34, -.2), (.029, .26, .4)): h[int(d * SR)] += [g * (1 - p), g * (1 + p)]
    h = np.concatenate([np.zeros((int(pre * SR), 2)), h]); return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1).astype(np.float32)
if __name__ == '__main__': print({k: len(v) for k, v in IX.items()})
