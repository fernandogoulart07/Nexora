"""As três trilhas da identidade do site, a 96 BPM. A partitura tem 48 batidas; MONTA escolhe os trechos que entram no filme (no filter.js, 36 batidas = 22,5 s) e com o MESMO tema da NEXORA: aaa (orquestra + pulso
digital), 8bit (chiptune) e lofi. Nada de jazz. Efeitos: os do site (render_sfx.js) mais um grave na pancada.
NXV_WORK=… python3 score.py aaa|8bit|lofi → $NXV_WORK/mix-<nome>.wav (−14 LUFS). Precisa de fluidsynth, mido, scipy e musescore-general-soundfont."""
import os, random, subprocess, sys
import numpy as np, mido
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, lfilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../nexora-trio/common'); import synth as sy
ST, W = sys.argv[1], os.environ['NXV_WORK']; SF = '/usr/share/sounds/sf3/MuseScore_General.sf3'
SR, B, DUR = 48000, .625, 30; N = DUR * SR; t = np.arange(N) / SR; rng = np.random.default_rng(96); rnd = random.Random(96)
bq = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); db = lambda x: 10 ** (x / 20); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# ---------- a partitura comum (batida, nota, duração). Ré menor → ré maior no fim
MOTIF = [(0, 69, 1), (1, 74, .5), (1.5, 76, .5), (2, 77, 1), (3, 81, 1)]                                  # assinatura: lá-ré-mi-fá-lá
THEME = [(16, 74, 1.5), (17.5, 76, .5), (18, 77, 1), (19, 81, 1), (20, 82, 1.5), (21.5, 81, .5), (22, 77, 1), (23, 74, 1), (24, 77, 1), (25, 72, 2.5),
         (28, 79, 1), (29, 82, 1), (30, 86, 1.5), (31.5, 84, .5), (32, 81, 1), (33, 76, 1),
         (34, 77, 1.5), (35.5, 76, .5), (36, 74, 2), (38, 77, .5), (38.5, 79, .5), (39, 81, .5), (39.5, 82, .5), (40, 84, 1), (41, 76, 1)]
END = [(42, 81, .5), (42.5, 86, .5), (43, 88, .5), (43.5, 90, 1), (44.5, 93, 3)]                          # a assinatura em ré maior
CH = [(0, 8, 38, [50, 57, 62]), (8, 4, 38, [50, 57, 62, 65]), (12, 3.5, 33, [49, 57, 61, 64]), (16, 4, 38, [50, 57, 62, 65]), (20, 4, 34, [46, 53, 58, 62]), (24, 1, 41, [48, 53, 57, 60]),
      (25, 3, 36, [48, 55, 60, 64]), (28, 2, 31, [50, 55, 58, 62]), (30, 2, 34, [50, 58, 62, 65]), (32, 2, 33, [49, 57, 61, 64]), (34, 4, 38, [50, 57, 62, 65]), (38, 2, 34, [46, 53, 58, 62]), (40, 2, 36, [48, 55, 60, 64]), (42, 6, 38, [50, 57, 62, 66])]
chord = lambda b: next(c for c in CH[::-1] if b >= c[0])
gate = np.interp(t / B, [0, 15.42, 15.5, 15.985, 15.99, 48], [1, 1, 0, 0, 1, 1])[:, None]                    # o vazio antes da pancada
dry, send = np.zeros((N, 2)), np.zeros((N, 2))
def put(x, s, g=1, pan=0, w=0.):
    i = int(max(0, s) * SR); k = min(len(x), N - i)
    if k <= 0: return
    a = (pan + 1) * np.pi / 4; y = x[:k, None] * [np.cos(a) * 1.41 * g, np.sin(a) * 1.41 * g] if x.ndim == 1 else x[:k] * g; dry[i:i + k] += y; send[i:i + k] += y * w
# ---------- banco de instrumentos de verdade (soundfont)
PROG, T = {}, {}
def note(p, b, n, l, v, hu=.004):
    c = 9 if PROG[p][0] else 0; s = max(0, b * B + rnd.gauss(0, hu)); v = int(max(1, min(127, v + rnd.gauss(0, 3)))); T.setdefault(p, []).extend([(s, 1, mido.Message('note_on', channel=c, note=n, velocity=v)), (s + l * B, 0, mido.Message('note_off', channel=c, note=n, velocity=0))])
def ch(p, b, ns, l, v, roll=0): [note(p, b + i * roll, n, l - i * roll, v) for i, n in enumerate(ns)]
def band(BAND):
    os.makedirs(f'{W}/st-{ST}', exist_ok=True); ps = []
    for p, E in T.items():
        f = f'{W}/st-{ST}/{p}'; mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); c = 9 if PROG[p][0] else 0; tr += [mido.MetaMessage('set_tempo', tempo=500000), mido.Message('program_change', channel=c, program=PROG[p][1])]; last = 0
        for s, _, m in sorted(E, key=lambda e: e[:2]): k = round(s * 1920); m.time = k - last; last = k; tr.append(m)
        tr.append(mido.MetaMessage('end_of_track', time=5760)); mid.save(f + '.mid'); ps.append(subprocess.Popen(['fluidsynth', '-ni', '-q', '-g', '.7', '-R', '0', '-C', '0', '-r', '48000', '-O', 'float', '-T', 'wav', '-F', f + '.wav', SF, f + '.mid'], stdout=subprocess.DEVNULL))
        if len(ps) == 2: [x.wait() for x in ps]; ps = []
    [x.wait() for x in ps]
    for p, (L, pan, w) in BAND.items():
        _, x = wavfile.read(f'{W}/st-{ST}/{p}.wav'); x = x.astype(float)[:N]; x = np.pad(x, ((0, N - len(x)), (0, 0))); e = np.sqrt((x ** 2).mean(1).reshape(-1, SR // 10).mean(1)); x *= db(L) / np.sqrt((e[e > e.max() * .1] ** 2).mean()); a = (pan + 1) * np.pi / 4; x = x * [np.cos(a) * 1.41, np.sin(a) * 1.41]; dry[:] += x; send[:] += x * w
# ---------- vozes digitais
def osc(kind, f, d, duty=.5, vib=0, a=.004, r=.03, dec=0, lp=0, det=0):
    n = int((d + r) * SR); q = np.arange(n) / SR; ff = f * (1 + vib * .006 * np.sin(2 * np.pi * 5.6 * q) * np.clip((q - .16) * 5, 0, 1)); y = 0
    for dt in ([1] if not det else [1 - det, 1 + det]):
        ph = np.cumsum(ff * dt) / SR
        if kind == 'pulse': k = np.arange(1, max(2, min(26, int(15000 / f)))); y = y + sum(np.sin(np.pi * h * duty) / h * np.cos(2 * np.pi * h * ph) for h in k) * .9
        elif kind == 'tri': y = y + np.round((2 * np.abs(2 * (ph % 1) - 1) - 1) * 7.5) / 7.5
        elif kind == 'saw': k = np.arange(1, max(2, min(24, int(9000 / f)))); y = y + sum(np.sin(2 * np.pi * h * ph) / h for h in k) * .6
        else: y = y + np.sin(2 * np.pi * ph)
    e = np.minimum(1, q / a) * np.minimum(1, np.maximum(0, (d + r - q) / r)); e *= np.exp(-q * dec) if dec else 1; y = y * e; return bq(y, 'lowpass', lp) if lp else y
def boom(d=1.7, f0=100, f1=34, k=3.4): q = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-q * 15)) / SR) * np.exp(-q * k)
def nz(d, k, f, dec): n = int(d * SR); return bq(rng.standard_normal(n), k, f) * np.exp(-np.arange(n) / SR * dec)
def rise(d, lo, hi): n = int(d * SR); q = np.linspace(0, 1, n); x = rng.standard_normal(n); a, b = bq(x, 'bandpass', [lo, lo * 2.4]), bq(x, 'bandpass', [hi, hi * 2]); return (a * (1 - q) + b * q) * q ** 2.6

if ST == 'aaa':
    PROG.update(spic=(0, 48), cell=(0, 48), str=(0, 48), horn=(0, 60), brass=(0, 61), bone=(0, 57), choir=(0, 52), timp=(0, 47), taiko=(0, 116), piano=(0, 0), cel=(0, 8), harp=(0, 46), bell=(0, 14), cym=(128, 48), glock=(0, 9))
    for b, n, l in [(1, 69, 1), (2, 74, .5), (2.5, 76, .5), (3, 77, 1), (4, 81, 4)]: note('piano', b, n, l + 1, 74); note('cel', b, n + 12, l, 58)                 # a assinatura, longe
    ch('str', 0, [38, 50, 57], 8, 52); ch('choir', 2, [62, 69], 6, 56); note('timp', 4, 38, 2, 78); note('piano', 4, 26, 4, 84); note('piano', 0, 26, 4, 70)
    for i in range(int(7.5 * 4)): b = 8 + i / 4; g = i / 30; r = chord(b)[2]; note('cell', b, r + 12 + [0, 0, 7, 0, 12, 0, 7, 3 if r == 38 else 4][i % 8], .2, 62 + 44 * g + (12 if i % 4 == 0 else 0))
    for b in range(8, 15): note('taiko', b, 48, .5, 62 + (b - 8) * 7); b > 11 and note('taiko', b + .5, 50, .4, 60 + (b - 8) * 7)
    ch('str', 8, [57, 62, 65], 4, 58); ch('str', 12, [57, 61, 64, 69], 3.5, 86); ch('choir', 12, [57, 61, 64], 3.5, 82); ch('bone', 12, [33, 45], 3.5, 78); note('timp', 13, 33, 2.5, 60)
    for k in range(20): note('timp', 13 + k / 8, 33, .1, 44 + k * 3.6)
    for b0, l, r, c in CH[3:]:
        ch('str', b0, [n + 12 for n in c], l, 92 if b0 < 34 or b0 >= 38 else 70); ch('choir', b0, [n + 12 for n in c[:3]], l, 88 if b0 < 34 or b0 >= 38 else 60); ch('bone', b0, [r, r + 12], l * .95, 100 if b0 < 34 or b0 >= 38 else 66); b0 in (16, 20, 24, 28, 30, 38, 40, 42) and ch('brass', b0, c, .8, 108)
    for i in range(16 * 4, 34 * 4): b = i / 4; _, _, r, c = chord(b); note('spic', b, (c + [c[0] + 12])[[0, 2, 1, 2, 3, 2, 1, 2][i % 8]] + 12, .2, 92 if i % 4 == 0 else 70); note('cell', b, r + 12 + (0 if i % 2 == 0 else 7 if i % 4 == 1 else 12), .2, 96 if i % 4 == 0 else 74)
    for i in range(34 * 2, 42 * 2): b = i / 2; c = chord(b)[3]; note('harp', b, c[i % 4] + 12, 1, 70); b >= 38 and [note('spic', b + k / 4, c[(i + k) % 4] + 12, .2, 84) for k in (0, 1)]
    for b, n, l in THEME: soft = 34 <= b < 38; note('horn', b, n - 12, l, 78 if soft else 112); not soft and note('brass', b, n - 12, l, 92); soft and note('cel', b, n + 12, l, 64); not soft and note('str', b, n, l, 100)
    for b in range(16, 34): note('taiko', b, 45, .5, 112 if b % 2 == 0 else 84); note('taiko', b + .5, 48, .3, 66); b % 2 and note('cym', b, 38, .3, 76)
    for b in (16, 20, 24, 25, 28, 30, 34, 38, 42): note('timp', b, chord(b)[2] + (12 if chord(b)[2] < 36 else 0), 2, 112); note('cym', b, 49, 4, 104 if b in (16, 28, 42) else 74); note('cym', b, 36, 1, 112)
    for k in range(12): note('cym', 40.5 + k / 8, 38, .1, 36 + k * 6)
    for b, n, l in END: note('horn', b, n - 12, l, 112); note('brass', b, n - 12, l, 104); note('glock', b, n, l, 72); note('str', b, n, l, 100); note('piano', b, n, l, 80)
    note('bell', 42, 62, 5, 88); note('taiko', 44.5, 43, 2, 112); note('timp', 44.5, 38, 2, 104); note('cym', 44.5, 49, 4, 84); ch('piano', 44.5, [26, 38, 50, 57, 62, 66], 4, 86)
    band(dict(spic=(-23.5, -.35, .35), cell=(-21.5, .25, .3), str=(-22, -.05, .55), horn=(-20, .2, .5), brass=(-22.5, .3, .42), bone=(-22, -.25, .35), choir=(-24, 0, .7), timp=(-21, .1, .45), taiko=(-19.5, 0, .35), piano=(-24, -.2, .4), cel=(-27, .35, .6), harp=(-25, -.4, .5), bell=(-27, .2, .6), cym=(-25, .1, .45), glock=(-28, .3, .5)))
    for i in range(16 * 4, 42 * 4): b = i / 4; c = chord(b)[3]; put(osc('pulse', hz(c[i % 3] + 24), .07, .25, dec=16, lp=5200), b * B, .035 if b < 34 else .028, .55 * (1 if i % 2 else -1), .3)   # o pulso de 8-bit do site por baixo
    for b0, l, r, _ in CH[3:]: put(osc('sine', hz(r - 12 if r > 35 else r), l * B * .95, a=.02, r=.12), b0 * B, .13)
elif ST == '8bit':
    for i in range(0, 32): b = i / 4; put(osc('pulse', hz([62, 69, 74, 69][i % 4] + (12 if (i // 4) % 4 == 3 else 0)), .10, .125, dec=11), b * B, .045 + .05 * i / 32, (.5 if i % 2 else -.5), .35)
    for b, n, l in [(1, 69, 1), (2, 74, .5), (2.5, 76, .5), (3, 77, 1), (4, 81, 3)]: put(osc('pulse', hz(n), l * B * .92, .5, 1), b * B, .10, .1, .4)
    for b in (0, 4): put(osc('tri', hz(38), 3.6 * B, r=.08), b * B, .26)
    for i in range(30): b = 8 + i / 4; r = chord(b)[2]; put(osc('tri', hz(r + (12 if i % 2 else 0)), .115), b * B, .30); g = i / 30; put(osc('pulse', hz([57, 62, 65, 69][i % 4] + (12 if b >= 12 else 0) - (1 if b >= 12 and i % 4 == 1 else 0)), .10, .25, dec=8), b * B, .05 + .06 * g, -.4, .25)
    for i in range(20): put(osc('pulse', hz(57 + i * 1.5), .07, .5), (13 + i / 8) * B, .03 + .003 * i, .4, .2)                                              # subida de "carregando"
    for i in range(8 * 2, 31): b = i / 2; put(nz(.05, 'highpass', 6500, 70), b * B, .07); i % 2 == 0 and b >= 10 and put(boom(.16, 170, 50, 16), b * B, .42)
    for i in range(16 * 4, 48 * 4 - 14):
        b = i / 4; _, _, r, c = chord(b); half = 34 <= b < 38; fim = b >= 42; fast = i % 4
        if not half: put(osc('tri', hz(r + (12 if fast in (2, 3) else 0)), .12 if fast != 3 else .07), b * B, .33 if b < 44.5 else .0)
        elif fast == 0: put(osc('tri', hz(r), .5), b * B, .30)
        for k in range(3): put(osc('pulse', hz(c[(k + (i % 2)) % len(c)] + 12), .045, .125, r=.008), (b + k / 12) * B, (.046 if not half else .03) * (1 if b < 45 else max(0, 1 - (b - 45) / 2.5)), -.45 if k % 2 else .45, .2)
        if b < 44.5:
            d = i % 8
            if not half: d in (0, 6) and put(boom(.17, 190, 48, 15), b * B, .62); d == 4 and (put(nz(.16, 'bandpass', [900, 7800], 22), b * B, .34, 0, .15), put(osc('tri', 190, .06, dec=24), b * B, .22))
            i % 2 == 0 and put(nz(.035, 'highpass', 7500, 95), b * B, .085, .2)
    for b, n, l in THEME + END:
        soft = 34 <= b < 38; g = .105 if soft else .15; put(osc('pulse', hz(n), l * B * .93, .5 if soft else .25, 1), b * B, g, -.08, .28); not soft and put(osc('pulse', hz(n - (3 if b < 42 else 4) if n % 12 in (5, 9, 0) else n - 12), l * B * .9, .5, 1), b * B, .05, .4, .2)
        for e, ge in ((.375, .34), (.75, .13)): put(osc('pulse', hz(n), min(l * B, .3), .125), (b + e) * B, g * ge, .6 if e < .5 else -.6, .2)
    for i in range(16): put(osc('pulse', hz([62, 66, 69, 74][i % 4] + 12 * (i // 4)), .06, .125), (44.5 + i / 16) * B, .05, i / 8 - 1, .4)
    put(osc('tri', hz(38), 2.4 * B, r=.5), 44.5 * B, .3)
else:
    PROG.update(ep=(0, 4), mb=(0, 10), pad=(0, 89), gtr=(0, 24), bass=(0, 33)); SW = .09
    V = {38: [57, 60, 65, 69], 33: [55, 61, 64, 69], 34: [53, 57, 62, 65], 41: [57, 60, 64, 67], 36: [55, 60, 64, 67], 31: [53, 58, 62, 65]}
    for b0, l, r, _ in CH:
        v = V[r] if b0 < 42 else [57, 61, 66, 69]; x = b0
        while x < b0 + l: k = min(2, b0 + l - x); ch('ep', x + .02, v, k * .92, 74 if b0 >= 16 else 60, .035); k == 2 and b0 >= 8 and ch('ep', x + 1.5 + SW, v[1:], .4, 52, .01); x += 2
        ch('pad', b0, [n for n in v[:3]], l, 58)
        if b0 >= 8 and b0 < 42: [note('bass', b0 + q, r + o, ll, 92, .008) for q, o, ll in ((0, 0, 1.3), (1.5 + SW, 0, .4), (2, 7, .9), (3 + SW, 12, .5)) if q < l]
    note('bass', 42, 38, 2.2, 92); note('bass', 44.5, 38, 3, 84)
    for b, n, l in [(1, 69, 1), (2, 74, .5), (2.5, 76, .5), (3, 77, 1), (4, 81, 3)]: note('mb', b, n, l, 72, .012)
    for b, n, l in THEME + END: s = SW if (b * 2) % 2 == 1 else 0; note('mb', b + s, n, l, 80, .012); note('gtr', b + s, n - 12, l, 66, .012)
    for i in range(16, 90): b = i / 2; b < 15 and b >= 12 and note('gtr', b, [57, 61, 64, 69][i % 4], .5, 56)
    band(dict(ep=(-20.5, -.12, .3), mb=(-22.5, .25, .5), pad=(-29, 0, .5), gtr=(-24.5, -.3, .3), bass=(-20, 0, .03)))
    for i in range(8 * 4, 45 * 4):
        b = i / 4; d = i % 16; s = (SW if i % 2 == 0 and i % 4 == 2 else 0); on = 16 <= b < 44.5
        if on or (b < 15.4 and b >= 10): d in ((0, 7, 10) if on else (0, 8)) and put(np.tanh(boom(.3, 120, 46, 9) * 1.6), (b + s) * B, .46 if on else .3)
        if on: d in (4, 12) and put(nz(.2, 'bandpass', [500, 5200], 19), b * B + .012, .30, .05, .2)
        i % 2 == 0 and b < 44.5 and put(nz(.05, 'highpass', 5600, 60), (b + s) * B, .075 if i % 4 == 0 else .05, .25)
    # fita e vinil: agudos fechados, oscilação leve de afinação, chiado
    q = t + .0011 * np.sin(2 * np.pi * .55 * t) + .00016 * np.sin(2 * np.pi * 6.3 * t); lpx = lambda x: np.stack([np.interp(q, t, bq(x[:, c], 'lowpass', 5600)) for c in (0, 1)], 1); dry[:] = np.tanh(lpx(dry) * 1.6) / 1.45; send[:] = lpx(send)
    cr = np.zeros(N); 
    for i in rng.integers(0, N - 60, 520): cr[i:i + 40] += rng.standard_normal(40) * np.exp(-np.arange(40) / 7) * rng.random() ** 3
    dry += (bq(cr, 'bandpass', [900, 6500]) * .20 + bq(rng.standard_normal(N), 'bandpass', [400, 5000]) * .0022)[:, None]
# ---------- montagem: trechos da partitura (em batidas) colados na ordem do filme; as caudas vêm da sala, que entra depois do corte
MONTA = [(0, 4), (8, 34), (42, 48)]; END_B = sum(b - a for a, b in MONTA)
def corta(x):
    P = []
    for a, b in MONTA: y = x[int(a * B * SR):int(b * B * SR)].copy(); f = np.linspace(0, 1, 240)[:, None]; y[:240] *= f; y[-240:] *= f[::-1]; P.append(y)
    return np.concatenate(P)
music_dry, music_send = corta(dry), corta(send); N = len(music_dry); DUR = N / SR; t = np.arange(N) / SR; dry, send = np.zeros((N, 2)), np.zeros((N, 2))
gate = np.interp(t / B, [0, 11.42, 11.5, 11.985, 11.99, END_B], [1, 1, 0, 0, 1, 1])[:, None]
# ---------- efeitos: os do site, nas ações da tela; graves só nas pancadas
def sf(name, b, g=0, w=0): f = f'{W}/sfx/{name}.f32'; x = np.fromfile(f, np.float32).astype(float).reshape(-1, 2); put(x, b * B, db(g), 0, w)
A = [('swell', 0, -2), ('pulse', 2.6, -7), ('swoosh', 3.5, -4), ('tick', 4.15, 8), ('tick', 4.45, 8), ('blip', 5.5, 6), ('blip', 6.5, 6), ('blip', 7.5, 6), ('blip', 8.25, 6), ('wallet', 9, -3), ('rev', 10.85, -2), ('pulse', 12, 0), ('pulse', 26, -3), ('chime', 26.4, -1), ('swoosh', 29.5, -5), ('pulse', 30, -4), ('chime', 30, -4)]
for k in (14, 17, 20, 23): A += [('swoosh', k - .45, -4), ('token', k + .7, -5), ('wallet', k + 1.35, -2)]                                                  # fase entra, a lâmina passa, os reprovados caem
[sf(*a, .1) for a in A]
put(rise(2.5 * B, 260, 4200), 9 * B, .22, 0, .2); put(boom(2.4, 110, 31, 2.4), 12 * B, .62); put(nz(2.4, 'lowpass', 900, 2.2), 12 * B, .30, 0, .3); put(boom(1.6), 26 * B, .34); put(boom(1.6), 30 * B, .34)
for g, n in enumerate((60, 14, 2, 8)):                                                                                                                           # esferas batendo no chão
    for i in range(n): f = 260 + 520 * rng.random(); put(bq(rng.standard_normal(2600), 'bandpass', [f, f * 1.5]) * np.exp(-np.arange(2600) / 420), (14 + 3 * g + 1.75 + .75 * rng.random()) * B, .30 / max(1, n ** .35), rng.random() * 1.2 - .6, .15)
air = bq(rng.standard_normal((N, 2)), 'bandpass', [180, 2600]) * np.interp(t / B, [11.99, 12.02, 13.6, 14.2], [0, .10, .06, 0])[:, None] * (.7 + .3 * np.sin(t * 9) * np.sin(t * 2.3))[:, None]; dry += air
def hall(x, d):
    n = int(d * SR); q = np.arange(n) / SR; r = np.random.default_rng(5); ir = bq(bq(r.standard_normal((n, 2)), 'lowpass', 5200) * np.exp(-6.9 * q / d)[:, None], 'highpass', 180); ir /= np.sqrt((ir ** 2).sum(0)); return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
lv = np.sqrt((music_dry[int(12 * B * SR):int(26 * B * SR)] ** 2).mean()); mu = (music_dry + hall(music_send, 2.4 if ST == 'aaa' else 1.2) * .9) * .16 / lv
fx = dry + hall(send, 1.8) * .7; x = np.tanh(mu * gate * 1.25) / 1.1 + fx * gate * .8
x *= np.interp(t, [0, .02, DUR - 1.4, DUR - .1, DUR], [0, 1, 1, 0, 0])[:, None]; x = bq(x, 'highpass', 28); x *= .7 / np.abs(x).max()
pre, out = f'{W}/pre-{ST}.wav', f'{W}/mix-{ST}.wav'; sy.SR = SR; sy._wr(pre, x[:, 0], x[:, 1]); G = -14 - sy._meas(pre)[0]
for _ in range(6):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=disabled,aresample=48000', '-c:a', 'pcm_s24le', out], check=True); I, P = sy._meas(out)
    if abs(I + 14) < .15: break
    G += -14 - I
print(ST, f'{I:.2f} LUFS pico {P:.2f}'); seg = lambda y, a, b: round(float(20 * np.log10(np.sqrt((y[int(a * B * SR):int(b * B * SR)] ** 2).mean()) + 1e-9)), 1)
print([(a, b, 'música', seg(mu, a, b), 'efeitos', seg(fx, a, b)) for a, b in zip([0, 4, 9, 12, 14, 17, 20, 23, 26, 30], [4, 9, 11.4, 14, 17, 20, 23, 26, 30, 35])])
