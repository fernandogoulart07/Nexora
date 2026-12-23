"""The performance in CLEAN HANDS (23/12/2026): head, eyes, lids and mouth of each shot, in seconds of the film. The mouth follows align.py (the
instant of every letter in the recording). A prowl at 100 to the minute: a beat is 0.6 s, a bar is 2.4 s and every cut falls on a beat.
    python3 face.py gen SHOT [i n] · tex SHOT [i n] · poses"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'low': ('3f4e8927', "Jazz Lounge. Low lights, slow bass, nothing to worry about.", 4.36, (1.0, 3.68)),
      'spread': ('68fbb173', "He spread tokens to other wallets, and they sold.", 46.1, (0, 2.45)),
      'real': ('3cb1a1ae', "The wallets and trades are real and public. The scores are estimates, so use them as a map, not as a promise.", 60.4, (0, 2.40))}
# said while she is not in the picture
OFF = {'good': ('8443ffe5', "Good news: the dev never sold.", 10.12, (0, 1.80)), 'there': ('ae2de789', "There you are. Pick up where we left off, or ask me something new.", 31.83, (0, .62))}
SAID = dict(LOW='SOW', LIGHTS='SAES', SLOW='SOW', BASS='MES', NOTHING='SASES', TO='SW', WORRY='WARE', ABOUT='AMAWS', HE='AE', SPREAD='SMRES', TOKENS='SOSES', OTHER='ASER', WALLETS='WASES', AND='AES', THEY='SEE', SOLD='SOS', THE='SE', TRADES='SREES', ARE='AR', REAL='REAS', PUBLIC='MASMES')
MOUTH = {'A': (40, 0, 0), 'E': (19, 8, 0), 'O': (25, 0, 13), 'W': (8, 0, 16), 'R': (12, 0, 9), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
SHOTS = {'r1': ('W', 4.8, 9.6), 'r2': ('T', 24.0, 28.8), 'r3': ('T', 45.6, 50.4), 'r4': ('T', 60.0, 64.8)}          # rig, from, to
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
BLINK = {'r1': [5.16, 7.02, 8.62], 'r2': [24.30, 26.02, 27.52], 'r3': [45.92, 48.62], 'r4': [60.30, 61.62]}; WINK = 62.96


def curve(t, *P):
    """eased line through (second, value)"""
    if t <= P[0][0]: return P[0][1]
    for (a, x), (b, y) in zip(P, P[1:]):
        if t < b: return x + (y - x) * sm(t, a, b)
    return P[-1][1]


def blink(t, t0, s=1.): u = (t - t0) / s; return 0 if u < 0 else min(1, (u / .085)) ** 1.6 if u < .085 else 1 if u < .125 else max(0, 1 - sm(u, .125, .33))      # down fast, a breath shut, up slower
def wink(t): u = t - WINK; return 0 if u < 0 else sm(u, 0, .16) if u < .16 else 1 if u < .40 else 1 - sm(u, .40, .66)


def said():
    f = f'{D}/mouth.json'
    if os.path.exists(f): return json.load(open(f))
    from align import align, words; out = {}
    for n, (h, t, sh, (a, b)) in VO.items():
        K = [(a + sh - .1, '_')]
        for x, y, w in words(align(h, t)[0]):
            if x < a - .02 or y > b + .02: continue
            v = SAID[w]; k = [1.7 if c in 'AEOW' else 1 for c in v]; c = np.cumsum([0] + k) / sum(k); x, y = x - .035, max(y + .05, x + .09)
            if x + sh - K[-1][0] > .22: K += [(K[-1][0] + .10, '_'), (x + sh - .07, '_')]
            K += [(round(float(x + sh + (y - x) * (c[i] + c[i + 1]) / 2), 3), v[i]) for i in range(len(v))]
        out[n] = K + [(K[-1][0] + .16, '_')]
    json.dump(out, open(f, 'w')); return out


def mouth(t, S=[None]):
    S[0] = S[0] or said(); out = np.zeros(3)
    for w in np.linspace(-.032, .032, 7):                    # the lips never jump from one shape to the next
        for P in S[0].values():
            u = t + w + .02
            for (a, x), (b, y) in zip(P, P[1:]):
                if a <= u < b: k = .5 - .5 * math.cos(math.pi * (u - a) / (b - a)); out += (1 - k) * np.array(MOUTH[x]) + k * np.array(MOUTH[y])
    return out / 7


def act(s, t):
    n = lambda f, p, a: a * math.sin(t * f + p); m = dict(dp=n(.9, 1, .8), dy=n(.7, 2, .9), dr=n(.55, 0, .8)); add = lambda **k: [m.__setitem__(q, m.get(q, 0) + v) for q, v in k.items()]      # she is never frozen
    b = max([blink(t, x) for x in BLINK[s]] + [0]); low = 0                                                                        # low: lids half down
    j = math.floor(t / .62); h = lambda q: math.modf(abs(math.sin(q * 127.1) * 43758.5))[0] - .5; k = sm(t / .62 - j, 0, .07); add(gx=2.2 * (h(j) + (h(j + 1) - h(j)) * k), gy=1.4 * (h(j + 9) + (h(j + 10) - h(j + 9)) * k))      # eyes are never still: small jumps
    p2 = lambda t0, a, w=.16: a * sm(t, t0 - .05, t0 + .04) * (1 - sm(t, t0 + .06, t0 + .06 + w * 2))                                  # a small nod on a word
    if s == 'r1': add(dp=curve(t, (4.8, 9), (5.2, 8), (5.62, 0), (6.5, -3), (7.4, 1), (8.3, -1), (9.6, 5)) + p2(5.76, 2.2) + p2(6.42, 2.2) + p2(7.52, 2.6), dy=curve(t, (4.8, 14), (5.2, 13), (5.7, 2), (6.5, -5), (7.5, 3), (8.4, 0), (9.6, -8)), dr=curve(t, (4.8, -3), (5.7, 2), (6.6, 6), (7.6, 1), (8.5, 4), (9.6, 0)),
                      gx=curve(t, (4.8, 9), (5.16, 9), (5.3, 0), (8.66, 0), (8.80, -8)), gy=curve(t, (4.8, -6), (5.16, -6), (5.3, 0), (8.66, 0), (8.80, -8)), smile=.14 + .22 * sm(t, 6.3, 6.8) + .18 * sm(t, 7.7, 8.2), brow=4.5 * sm(t, 7.0, 7.2) * (1 - sm(t, 7.9, 8.2)), a=9 * math.exp(-((t - 5.34) / .10) ** 2)); low = .22 * (1 - sm(t, 5.2, 5.4)) + .13 * sm(t, 5.5, 6.2) * (1 - sm(t, 7.0, 7.2)) + .15 * sm(t, 8.7, 8.95)
    if s == 'r2':
        hit = sm(t, 25.20, 25.28) * (1 - sm(t, 25.55, 26.05)); add(dp=curve(t, (24.0, -6), (24.6, -6), (25.1, 1), (25.35, 3), (26.0, 1), (26.6, -2), (27.5, -1), (28.1, 7), (28.8, 9)), dy=curve(t, (24.0, -12), (24.6, -10), (25.15, 2), (25.9, 4), (26.6, -1), (27.5, -3), (28.1, 7), (28.8, 9)), dr=curve(t, (24.0, 3), (25.2, -2), (26.1, 1), (27.4, 5), (28.2, 0), (28.8, -2)),
                      gx=curve(t, (24.0, -11), (24.62, -11), (24.76, 0), (27.54, 0), (27.68, 8)), gy=curve(t, (24.0, 9), (24.62, 9), (24.76, 0), (27.54, 0), (27.68, -10)), smile=.06 + .20 * sm(t, 26.5, 27.1), brow=9 * sm(t, 24.04, 24.2) * (1 - sm(t, 24.9, 25.2)) - 3.5 * hit + 4.5 * sm(t, 26.15, 26.35) * (1 - sm(t, 27.2, 27.5)), a=5 * sm(t, 24.6, 24.8) * (1 - sm(t, 25.6, 26.0))); low = .42 * hit + .14 * sm(t, 27.7, 28.0)      # the light comes on under her eyes: she narrows them, and the pupils close
    if s == 'r3': add(dp=curve(t, (45.6, 6), (45.95, 5), (46.3, -1), (47.2, 1), (47.9, -2), (48.5, 2), (49.4, -2), (50.4, 0)) + p2(46.52, 2.6) + p2(48.24, 4.2, .2), dy=curve(t, (45.6, 10), (45.95, 9), (46.35, 1), (47.2, -6), (47.9, 2), (48.7, -1), (49.5, 4), (50.4, 5)), dr=curve(t, (45.6, 0), (46.4, -4), (47.3, 2), (48.3, 6), (49.4, 2), (50.4, 3)),
                      gx=curve(t, (45.6, 9), (45.93, 9), (46.06, 0), (49.28, 0), (49.42, 9)), gy=curve(t, (45.6, -9), (45.93, -9), (46.06, 0), (49.28, 0), (49.42, -2)), smile=.08 + .10 * sm(t, 46.4, 46.8) + .34 * sm(t, 48.5, 49.05), brow=5.5 * sm(t, 47.1, 47.3) * (1 - sm(t, 47.8, 48.0)) - 2.5 * sm(t, 47.95, 48.1) * (1 - sm(t, 48.5, 48.8)) + 6 * sm(t, 48.75, 48.95) * (1 - sm(t, 49.5, 49.9))); low = .13 * sm(t, 48.0, 48.15) * (1 - sm(t, 48.55, 48.75)) + .14 * sm(t, 49.3, 49.6)
    if s == 'r4':
        q = wink(t); add(dp=curve(t, (60.0, 5), (60.32, 4), (60.6, -1), (61.5, 1), (62.3, -2), (62.85, 0), (63.12, 4), (63.7, 1), (64.8, 5)) + p2(61.46, 2.4) + p2(62.12, 3), dy=curve(t, (60.0, -9), (60.32, -8), (60.65, 1), (61.5, 5), (62.3, -3), (63.1, 3), (63.8, 1), (64.8, -4)), dr=curve(t, (60.0, 3), (60.7, -3), (61.6, 1), (62.5, 0), (63.12, 8), (63.7, 6), (64.8, 2)),
                      gx=curve(t, (60.0, -9), (60.32, -9), (60.45, 0)), gy=curve(t, (60.0, -4), (60.32, -4), (60.45, 0)), smile=.14 + .18 * sm(t, 61.4, 61.9) + .38 * sm(t, 62.75, 63.08), wink=5 * q, sq=q, brow=3.5 * sm(t, 61.3, 61.5) * (1 - sm(t, 62.3, 62.6)) + 3 * q)
        m['kl'] = q; m['kr'] = .11 * q
    a, e, w = mouth(t); m['kl'] = max(b, low, m.get('kl', 0)); m['kr'] = max(b, low, m.get('kr', 0)); add(dp=.8 * b, brow=-1.2 * b, a=float(a), e=float(e), w=float(w)); return m


def frames(s): return int(round((SHOTS[s][2] - SHOTS[s][1]) * 60)) + 1
def wanted(s):
    """every other frame, and every frame where a lid moves"""
    t0, n = SHOTS[s][1], frames(s); k = [(lambda m: (m['kl'], m['kr']))(act(s, t0 + f / 60)) for f in range(n)]; return [f for f in range(n) if f % 2 == 0 or f == n - 1 or max(abs(x - y) for x, y in zip(k[f - 1], k[min(n - 1, f + 1)])) > .05]


def main(a):
    import face; from face import Face, W, np, Image; cmd, s = a[0], (a + [''])[1]; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1)
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = Face(SHOTS[s][0])
        for f in wanted(s)[i::n]:
            p = f'{W}/raw/{s}/{f:04d}.png'
            if not os.path.exists(p): Image.fromarray((L.frame(act(s, SHOTS[s][1] + f / 60)) * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex': face.tex(s, SHOTS[s][0], frames(s), i, n)
    if cmd == 'poses':                                       # the rigid move of the head in every frame, for the hat and the hair
        out = {'q': {}, 'rig': {}}
        for r in 'WT':
            L = face.f18.LP(r); out['rig'][r] = dict(p=L.p, y=L.y, r=L.r, s=float(L.sc[0, 0]), t=L.t[0].tolist())
            for k in [k for k in SHOTS if SHOTS[k][0] == r]:
                Q = []
                for f in range(frames(k)): m = act(k, SHOTS[k][1] + f / 60); K = L.kp({q: v for q, v in m.items() if q not in ('kl', 'kr', 'sq')}); o = (L.st.run(None, {'source': K, 'target': L.src})[0].reshape(1, 21, 3) - K)[0].mean(0); Q.append([round(float(v), 5) for v in (m['dp'], m['dy'], m['dr'], *(o[:2]))])
                out['q'][k] = dict(rig=r, t0=SHOTS[k][1], f=Q)
        json.dump(out, open(f'{D}/poses.json', 'w'), separators=(',', ':'))
