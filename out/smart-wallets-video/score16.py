"""Trilhas em 16 bits. NXV_WORK=… python3 score16.py fight → a música da luta com som de Super Nintendo · python3 score16.py race → corrida original (150 BPM, ré menor, 32 s) → $NXV_WORK/mix-<nome>.wav
Som do console: amostras a 16 kHz e 8 bits, 8 vozes apertadas e o eco do chip (atraso curto com filtro)."""
import os, sys
D0 = os.path.dirname(os.path.abspath(__file__)); M = sys.argv[1]
SNES = '''
def snes(x, bits=8, fs=16000):
    n = int(len(x) * fs / SR); q = np.arange(n) * SR / fs; y = np.stack([np.interp(q, np.arange(len(x)), c) for c in bq(x.T, 'lowpass', fs * .42)], 1); p = np.sqrt(np.convolve((y ** 2).mean(1), np.ones(320) / 320, 'same')) * 4 + 1e-4; p = p[:, None]; y = np.round(np.clip(y / p, -1, 1) * 2 ** (bits - 1)) / 2 ** (bits - 1) * p
    k = np.arange(len(x)) * fs / SR; i = np.clip(k.astype(int), 1, n - 3); f = (k - i)[:, None]; a, b, c, d = y[i - 1], y[i], y[i + 1], y[i + 2]; return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
def echo(x, ms, fb=.42, g=.24):
    o = np.zeros_like(x); d = int(ms * SR / 1000); e = x
    for k in range(5): e = np.vstack([np.zeros((d, 2)), e[:-d]])[:, ::-1]; e = np.stack([bq(c, 'lowpass', 4200) for c in e.T], 1); o += e * g * fb ** k
    return o
'''
if M == 'fight':
    T = open(D0 + '/score_fight.py').read(); __file__ = D0 + '/score_fight.py'
    T = T.replace("gtr=(0, 30), gt2=(0, 29), lead=(0, 81), bass=(0, 34), brass=(0, 61), str=(0, 48)", "gtr=(0, 30), gt2=(0, 30), lead=(0, 80), bass=(0, 36), brass=(0, 62), str=(0, 50)").replace("def pw(", SNES + "def pw(", 1).replace("music_dry, music_send = dry, send;", "dry = snes(dry); dry += echo(dry, 125); send *= .25\nmusic_dry, music_send = dry, send;").replace("print([(a, 'mus'", "print([(a, 'mus'")
    exec(T); sys.exit()
Q = D0 + '/../site-identity/score.py'; S = open(Q).read(); __file__ = Q
exec(S[S.index('import os, random'):S.index("if ST == 'aaa'")].replace("B, DUR = 48000, .625, 30", "B, DUR = 48000, .4, 32")); exec(SNES)
PROG.update(bass=(0, 36), lead=(0, 81), ld2=(0, 80), arp=(0, 87), pad=(0, 50), brass=(0, 62), gtr=(0, 30), kit=(128, 16), glock=(0, 9), timp=(0, 47), cym=(128, 48))
CD = {'Dm': (38, [62, 65, 69]), 'Bb': (34, [62, 65, 70]), 'C': (36, [60, 64, 67]), 'Am': (33, [60, 64, 69]), 'Gm': (31, [62, 67, 70]), 'F': (41, [60, 65, 69]), 'A': (33, [61, 64, 69]), 'D': (38, [62, 66, 69]), 'G': (43, [62, 67, 71]), 'Em': (40, [64, 67, 71]), 'Cm': (36, [60, 63, 67]), 'Fm': (41, [60, 65, 68]), 'Ab': (32, [60, 63, 68]), 'Eb': (39, [58, 63, 67]), 'B': (35, [59, 63, 66])}
def lo(n): return n if n >= 28 else n + 12
def bass(b, l, c, tr=0, v=112):                                                                # baixo de slap em semicolcheias com saltos de oitava
    r = lo(CD[c][0] + tr - (12 if CD[c][0] + tr > 40 else 0))
    for i in range(int(l * 4)): q = i % 8; q in (0, 2, 3, 5, 6, 7) and note('bass', b + i / 4, r + (12 if q in (3, 6) else 7 if q == 7 else 0), .2, v - (0 if q in (0, 3) else 12))
def arp(b, l, c, tr=0, v=66):
    n = CD[c][1]; n = n + [n[0] + 12]
    for i in range(int(l * 4)): note('arp', b + i / 4, n[[0, 1, 2, 3, 2, 1, 2, 1][i % 8]] + 12 + tr, .18, v + (10 if i % 4 == 0 else 0))
def pad(b, l, c, tr=0, v=72): ch('pad', b, [n + tr for n in CD[c][1]], l - .05, v)
def gt(b, l, c, tr=0, v=84):
    r = CD[c][0] + tr + (12 if CD[c][0] < 36 else 0)
    for i in range(int(l * 2)): i % 4 in (0, 3) and ch('gtr', b + i / 2, [r, r + 7], .4 if i % 4 else .9, v)
def drums(a, b, big=1):
    for i in range(int(a * 4), int(b * 4)):
        q, d = i / 4, i % 16; d in (0, 6, 8, 10) and note('kit', q, 36, .2, 122); d in (4, 12) and note('kit', q, 38, .2, 124); big and d in (7, 15) and note('kit', q, 38, .1, 52); note('kit', q, 42, .1, 96 if i % 2 == 0 else 60); d == 14 and note('kit', q, 46, .2, 84)
def fill(b, n=8):
    for k in range(n): note('kit', b + k / 4, [38, 38, 50, 50, 47, 47, 45, 43][k % 8], .1, 90 + 4 * k)
def mel(b, L, tr=0, v=112, h=1):
    for q, n, l in L: note('lead', b + q, n + tr, l, v); note('ld2', b + q, n + tr, l, v - 14)
def har(b, L, tr=0, v=92): [note('brass', b + q, n + tr, l, v) for q, n, l in L]
def run(b, cs, l, tr=0, v=0): [(bass(b + i * l, l, c, tr), arp(b + i * l, l, c, tr, 64 + v), pad(b + i * l, l, c, tr), gt(b + i * l, l, c, tr, 82 + v)) for i, c in enumerate(cs)]
# melodias originais; o refrão abre com a assinatura da NEXORA (lá-ré-mi-fá-lá)
VERSE = [(0, 74, .75), (.75, 77, .75), (1.5, 76, .5), (2, 74, .5), (2.5, 72, .5), (3, 70, .9), (4, 72, .75), (4.75, 76, .75), (5.5, 79, .5), (6, 77, .5), (6.5, 76, .5), (7, 72, .9)]
CHOR = [(0, 69, .5), (.5, 74, .5), (1, 76, .5), (1.5, 77, 1), (2.5, 81, 1.4), (4, 82, .75), (4.75, 81, .75), (5.5, 77, .5), (6, 79, 1.4), (7.5, 76, .5), (8, 77, .75), (8.75, 76, .75), (9.5, 74, .5), (10, 81, 1.4), (11.5, 84, .5), (12, 86, 1.5), (13.5, 85, .5), (14, 81, 1.8)]
HARM = [(0, 65, 1.4), (1.5, 74, 1), (2.5, 77, 1.4), (4, 77, 1.4), (5.5, 74, .5), (6, 76, 1.9), (8, 74, 1.4), (9.5, 70, .5), (10, 77, 1.9), (12, 81, 1.5), (13.5, 81, .5), (14, 76, 1.8)]
# 0–8 título
note('cym', 0, 49, 3, 100); run(0, ['Dm', 'Bb', 'C', 'Am'], 2, v=-4); drums(4, 7); fill(7, 4); mel(1, [(0, 69, .5), (.5, 74, .5), (1, 76, .5), (1.5, 77, .5), (2, 81, 2.4), (5, 79, .5), (5.5, 76, .5), (6, 77, .5), (6.5, 76, .5)])
# 8–16 largada: tensão sobre o lá; contagem nas batidas 12, 13, 14, GO na 15
pad(8, 8, 'A', v=80); [note('bass', 8 + i / 2, 33 if i % 4 else 45, .3, 88 + i) for i in range(14)]; [note('timp', 8 + i / 2, 45, .3, 50 + 4 * i) for i in range(14)]; [note('kit', 8 + i / 4, 42, .1, 50 + i) for i in range(28)]; ch('brass', 15, [57, 61, 64, 69], .9, 118); fill(15, 4)
# 16–36 corrida, dia: verso duas vezes e subida
note('cym', 16, 49, 3, 112); drums(16, 35); run(16, ['Dm', 'Bb', 'C', 'Am'] * 2, 2); mel(16, VERSE); mel(24, VERSE[:6]); mel(28, [(0, 72, .5), (.5, 76, .5), (1, 79, .5), (1.5, 82, 1), (2.5, 81, .5), (3, 79, .9)]); har(24, [(0, 65, 1.4), (1.5, 72, .5), (2, 70, 1.9), (4, 67, 1.9), (6, 72, 1.9)]); run(32, ['Bb', 'C'], 1.5); bass(35, 1, 'A'); mel(32, [(0, 74, .5), (.5, 77, .5), (1, 82, .5), (1.5, 76, .5), (2, 79, .5), (2.5, 84, .5), (3, 85, .9)]); fill(35, 4)
# 36–40 box: quase silêncio, baixo sozinho, motor
pad(36, 4, 'Gm', v=66); [note('bass', 36 + q, n, .3, 100) for q, n in ((0, 31), (.75, 31), (1, 43), (1.75, 41), (2, 38), (2.75, 38), (3, 45), (3.5, 45))]; [note('glock', 36.7 + k / 4, n, .5, 84) for k, n in enumerate((69, 74, 76, 77, 81))]; fill(39, 4)
# 40–60 virada: refrão com segunda voz; na liderança (52) sobe um tom
note('cym', 40, 49, 3, 118); drums(40, 59.5); run(40, ['Dm', 'Bb', 'C', 'Dm', 'Gm', 'A'], 2, v=8); mel(40, CHOR[:12]); har(40, HARM[:8])
note('cym', 52.6, 49, 3, 120); run(52, ['Dm', 'Bb', 'C', 'A'], 2, 2, 12); mel(52, CHOR[:9], 2, 118); har(52, HARM[:6], 2, 100)
# 60–64 chegada
ch('brass', 60, [52, 64, 68, 71, 76], 1.4, 122); pad(60, 4, 'Em', v=90); note('cym', 60, 49, 4, 124); note('kit', 60, 36, .3, 124); ch('brass', 61.5, [54, 66, 69, 74], .4, 112); ch('brass', 62, [57, 64, 69, 73], 1.7, 118); note('timp', 62, 45, 1.5, 116); [note('timp', 63 + k / 8, 45, .1, 70 + 6 * k) for k in range(8)]; [note('glock', 60 + k / 4, n, .4, 90) for k, n in enumerate((76, 80, 83, 88))]
# 64–74 pódio em ré maior; o troféu sobe na 67,6
drums(68, 73.5, 0); [(pad(b, 2, c, v=88), bass(b, 2, c, 0, 96), arp(b, 2, c, 0, 60)) for b, c in ((64, 'D'), (66, 'G'), (68, 'D'), (70, 'Bb'), (72, 'C'))]; [note('kit', 66 + k / 4, 38, .1, 46 + 7 * k) for k in range(7)]; ch('brass', 67.6, [62, 66, 69, 74], 2, 120); note('cym', 67.6, 49, 4, 118)
mel(64, [(0, 69, .5), (.5, 74, .5), (1, 76, .5), (1.5, 78, 1), (2.5, 81, 1), (4, 86, 1.4), (5.5, 85, .5), (6, 82, 1), (7, 86, .9), (8, 84, .75), (8.75, 88, 1.1)], 0, 114); fill(73, 4)
# 74–80 logo
[(pad(b, l, c, v=96), bass(b, l - .5, c)) for b, l, c in ((74, 4.6, 'D'),)]; ch('brass', 74, [50, 57, 62, 66, 69], 3.6, 112); note('cym', 74, 49, 4, 118); drums(74, 76, 0); mel(74.5, [(0, 81, .5), (.5, 86, .5), (1, 88, .5), (1.5, 90, .5), (2, 93, 2.2)], 0, 104); arp(74, 4, 'D', 0, 56)
band(dict(bass=(-17, 0, .02), lead=(-18.5, .12, .12), ld2=(-23, -.2, .12), arp=(-26, .5, .12), pad=(-26, -.15, .2), brass=(-22, -.3, .15), gtr=(-26, -.5, .05), kit=(-15.5, 0, .03), glock=(-25, .3, .2), timp=(-21, 0, .1), cym=(-24, .1, .1)))
dry = snes(dry); dry += echo(dry, 200); send *= .2
F_ = S[S.index('def sf('):S.index("A = [('swell'")]; G_ = S[S.index('def hall('):S.index("print([(a, b, 'música'")]
music_dry, music_send = dry, send; dry, send = np.zeros((N, 2)), np.zeros((N, 2)); gate = np.interp(t / B, [0, 35.9, 35.97, 36, 80], [1, 1, .2, 1, 1])[:, None]; exec(F_)
A = [('swell', 0, -6), ('pulse', 1, -4), ('pulse', 2, -1), ('swoosh', 7.6, -4), ('swoosh', 35.6, -3), ('swoosh', 39.5, -3), ('swoosh', 63.6, -4), ('chime', 52.6, -5), ('chime', 67.6, -3), ('pulse', 74, -2), ('chime', 74, -5)] + [('tick', b, 5) for b in (3, 4, 5, 6, 7)]
[A.append(('token', b, -3)) for b in (42, 46.5, 48, 49.5, 51, 54, 55.5, 58.5)]; [sf(*a, .08) for a in A]
for b in (12, 13, 14): put(osc('pulse', 660, .16, .5, dec=6, lp=6000), b * B, .3)
put(osc('pulse', 1320, .55, .5, dec=3, lp=7000), 15 * B, .3)
# motor: serra grave com marchas que sobem, só no fundo
def motor(a, z, prof, g):
    n = int((z - a) * B * SR); q = a + np.arange(n) / SR / B; f = prof(q) * (1 + .012 * np.sin(q * 61)); ph = np.cumsum(f) / SR; x = (ph % 1 - .5) + .7 * ((ph * .5) % 1 - .5); x = bq(x, 'lowpass', 1500) * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / 2400); put(np.round(x * 24) / 24, a * B, g)
gear = lambda q0, T: (lambda q: 62 + 70 * (((q - q0) / T) % 1) ** .7 + 12 * np.minimum(4, np.floor((q - q0) / T)))
motor(8, 15, lambda q: 52 + 26 * np.maximum(0, np.sin(q * 3.14159)) ** 2, .12); motor(15, 36, gear(15, 2.6), .085); motor(37.2, 40, lambda q: 60 + 95 * np.clip((q - 38.6) / 1.4, 0, 1) + 14 * np.sin(q * 6.28) * (q < 38.6), .15); motor(40, 60, gear(40, 2.2), .09)
def skid(b, l, g): n = int(l * B * SR); q = np.linspace(0, 1, n); put((bq(rng.standard_normal(n), 'bandpass', [1500, 2500]) + .3 * np.sign(np.sin(2 * np.pi * np.cumsum(900 - 250 * q) / SR))) * np.sin(np.pi * q ** .6), b * B, g, .1)
skid(15.1, 1.2, .12); skid(39, 1, .14); skid(57, .8, .2)
for b, l in zip((42, 46.5, 48, 49.5, 51, 54, 55.5, 58.5), (3, 1, 1, 1, 2, 1, 1, 1)): put(rise(l * B, 300, 3600)[::-1] if 0 else rise(l * B, 300, 3600), b * B, .16, 0, .05); put(boom(.6, 140, 45, 7), b * B, .5)
crowd = bq(rng.standard_normal((N, 2)), 'bandpass', [420, 1900]) * np.interp(t / B, [59, 60, 63, 64, 67, 67.6, 70, 74, 76], [0, .1, .05, .04, .04, .12, .07, .05, 0])[:, None]; dry += crowd
for b, g in ((2, .4), (15, .5), (60, .6), (67.6, .5), (74, .4)): put(boom(1.4, 110, 34, 3.4), b * B, g)
exec(G_.replace('int(12 * B * SR):int(26 * B * SR)', 'int(16 * B * SR):int(59 * B * SR)').replace("2.4 if ST == 'aaa' else 1.2", '1.3'))
print([(a, 'mus', seg(mu * gate, a, b), 'fx', seg(fx, a, b)) for a, b in zip([0, 8, 16, 36, 40, 52, 60, 64, 74], [8, 15, 35, 40, 52, 60, 64, 74, 79])])
