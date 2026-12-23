"""The performance in THE SUSPECT: head, eyes, lids and mouth of each shot, in seconds of the film. The mouth follows align.py (the instant of
every letter in the recording). The film is a tango at 120 to the minute: a beat is half a second and a bar is 2 s, so every cut is an even second.
    python3 face.py gen SHOT [i n] · tex SHOT [i n] · poses"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'check': ('0e5ae4b8', "Let me check this dev's wallet.", 5.0, (0, 1.40)),
      'like': ('f7810d95', "I love it. It's the station with the most attitude, just like me on a good day.", 23.75, (3.20, 4.72)),
      'yes': ('f0f3daf7', "Honestly? Yes. It makes me feel like the main character, even when I'm just reading charts.", 38.0, (0, 1.36)),
      'mandy': ('9e2bb91d', "Hi, I'm Mandy. Click me and I'll take you to the terminal.", 43.0, (0, 1.0)),
      'never': ('d54c0ecc', "The dev never sold. Not one cent.", 54.5, (0, 2.09))}
# said while she is not in the picture
OFF = {'burned': ('9e722b90', "He burned everything he kept.", 51.5, (0, 1.30)), 'verdict': ('05f0fd7a', "When you're sure, give your verdict: suspect, inconclusive or cleared. Your notes stay only in this browser.", 57.9, (2.05, 4.66))}
SAID = dict(LET='SES', ME='ME', CHECK='SES', THIS='SES', WALLET='WASES', JUST='SAS', LIKE='SAES', ON='AS', A='E', GOOD='SWS', DAY='SEE', HONESTLY='ASESE', YES='ES', HI='AE', MANDY='MASE', THE='SE', DEV='SEF', NEVER='SEFER', SOLD='SOS', NOT='SAS', ONE='WAS', CENT='SES') | {"DEV'S": 'SEFS', "I'M": 'AEM'}
MOUTH = {'A': (40, 0, 0), 'E': (19, 8, 0), 'O': (25, 0, 13), 'W': (8, 0, 16), 'R': (12, 0, 9), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
SHOTS = {'r1': ('W', 4, 8), 'r2': ('T', 26, 30), 'r3': ('T', 36, 40), 'r4': ('W', 42, 46), 'r5': ('W', 54, 58), 'r6': ('T', 64, 67), 'ph': ('W', 100, 100.02)}          # rig, from, to
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
BLINK = {'r1': [4.84, 7.36], 'r2': [26.74, 29.06], 'r3': [36.10, 37.62, 38.66], 'r4': [42.60, 44.55], 'r5': [54.22, 55.60, 57.30], 'r6': [64.12, 66.10], 'ph': []}; WINK = 65.0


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
    if s == 'r1': add(dp=curve(t, (4, 14), (4.80, 13), (5.18, 0), (6.3, -2), (6.9, -1), (7.32, 1), (7.75, 12)) + p2(5.70, 2.5), dy=curve(t, (4, -10), (4.84, -8), (5.25, 1), (6.3, 3), (7.3, 0), (7.8, -9)), dr=curve(t, (4, 2), (5.2, -2), (6.2, 3), (7.6, 1)),
                      gx=curve(t, (4, -7), (4.84, -7), (4.95, 0), (7.38, 0), (7.48, -8)), gy=curve(t, (4, -10), (4.84, -10), (4.95, 0), (7.38, 0), (7.48, -10)), smile=.10 + .26 * sm(t, 6.15, 6.7) * (1 - sm(t, 7.3, 7.6)), brow=-3 * (1 - sm(t, 4.9, 5.1)) + 4 * sm(t, 5.55, 5.8) * (1 - sm(t, 6.7, 7.1))); low = .20 * (1 - sm(t, 4.86, 5.0)) + .18 * sm(t, 7.40, 7.5)
    if s == 'r2': add(dp=curve(t, (26, 2), (26.7, 4), (27.05, -2), (28.0, -3), (28.8, -1), (29.3, 5), (30, 7)) + p2(27.88, 3), dy=curve(t, (26, 13), (26.70, 12), (27.05, 0), (28.2, -5), (28.95, -4), (29.35, 12), (30, 14)), dr=curve(t, (26, -7), (26.75, -5), (27.3, 4), (28.2, 7), (29.0, 5), (29.5, -3), (30, -4)),
                      gx=curve(t, (26, 12), (26.72, 12), (26.84, 0), (29.04, 0), (29.18, 13)), gy=curve(t, (26, -3), (26.72, -3), (26.84, 0), (29.04, 0), (29.18, -4)), smile=.12 + .34 * sm(t, 26.85, 27.3) + .12 * sm(t, 28.1, 28.5) - .56 * sm(t, 29.08, 29.7), brow=3 * sm(t, 26.2, 26.5) * (1 - sm(t, 27.2, 27.5)) + 3.5 * sm(t, 27.8, 28.0) * (1 - sm(t, 28.6, 28.9)) - 7 * sm(t, 29.15, 29.55)); low = .14 * sm(t, 29.2, 29.6)
    if s == 'r3': add(dp=curve(t, (36, 9), (37.0, 10), (37.55, 9), (37.86, -1), (38.45, -3), (38.80, 0), (40, 1)) + p2(39.02, 5, .2), dy=curve(t, (36, 3), (37.5, 4), (37.9, 0), (38.5, -4), (38.9, 0), (39.55, 0), (39.85, -9), (40, -10)), dr=curve(t, (36, 0), (37.6, 1), (38.2, 6), (38.75, 5), (39.1, 0), (40, 0)),
                      gx=curve(t, (36, 0), (36.45, 0), (36.52, -4), (36.95, -4), (37.02, 4), (37.4, 4), (37.60, 0), (39.62, 0), (39.72, -12)), gy=curve(t, (36, -15), (37.58, -15), (37.72, 0), (39.62, 0), (39.72, 3)), smile=.04 + .22 * sm(t, 38.0, 38.3) * (1 - sm(t, 38.55, 38.8)) + .34 * sm(t, 39.0, 39.35) * (1 - sm(t, 39.6, 39.8)), brow=10 * sm(t, 36.62, 36.86) * (1 - sm(t, 37.5, 37.8)) + 8 * sm(t, 37.95, 38.15) * (1 - sm(t, 38.55, 38.85)) + 3 * sm(t, 39.65, 39.78)); low = .20 * (1 - sm(t, 37.6, 37.75)) * (1 - .7 * sm(t, 36.62, 36.86))
    if s == 'r4': add(dp=curve(t, (42, 3), (42.9, 0), (43.2, -3), (44.0, -2), (44.9, -4), (46, -6)) + p2(43.66, 3), dy=curve(t, (42, 0), (43.0, 0), (43.3, 3), (44.4, 0), (45.2, -2), (46, -3)), dr=curve(t, (42, 0), (43.0, 0), (43.4, -5), (44.4, -2), (45.0, 0), (46, 1)),
                      gx=curve(t, (42, -5), (42.62, -5), (42.74, 0)), gy=curve(t, (42, 2), (42.62, 2), (42.74, 0)), smile=.36 * sm(t, 42.95, 43.2) + .14 * sm(t, 43.8, 44.1) - .30 * sm(t, 44.7, 45.2), brow=4 * sm(t, 42.98, 43.1) * (1 - sm(t, 43.9, 44.2)) - 3 * sm(t, 45.0, 45.4)); low = .22 * sm(t, 42.0, 42.06) * (1 - sm(t, 42.62, 42.8)) + .12 * sm(t, 45.0, 45.4)
    if s == 'r5': add(dp=curve(t, (54, 7), (54.3, 5), (54.7, 0), (55.5, 1), (56.0, -3), (56.8, -2), (58, 2)) + p2(55.30, 3) + p2(56.30, 3.5), dy=curve(t, (54, 10), (54.24, 9), (54.6, 0), (54.86, 5), (55.05, -5), (55.3, 1), (56.0, -3), (57.2, 0), (58, 8)), dr=curve(t, (54, 2), (54.7, 0), (55.8, 4), (56.4, 6), (57.4, 2)),
                      gx=curve(t, (54, 12), (54.24, 12), (54.36, 0), (57.32, 0), (57.44, 12)), gy=curve(t, (54, -5), (54.24, -5), (54.36, 0), (57.32, 0), (57.44, -4)), smile=.06 + .30 * sm(t, 56.4, 56.9) * (1 - .5 * sm(t, 57.35, 57.8)), brow=-3 * sm(t, 54.6, 54.8) * (1 - sm(t, 55.6, 55.8)) + 5 * sm(t, 55.75, 55.95) * (1 - sm(t, 56.9, 57.3))); low = .10 * sm(t, 54.6, 54.8) * (1 - sm(t, 55.6, 55.7)) + .12 * sm(t, 57.4, 57.6)
    if s == 'ph': m = dict(dp=4, dy=-10, dr=5, gx=0, gy=1, smile=.20, brow=-2.5); low = .10                                            # the photograph of the suspect
    if s == 'r6':
        q = wink(t); add(dy=curve(t, (64, -8), (64.5, -5), (65.12, 2), (65.9, 1), (66.4, -4)), dr=curve(t, (64.6, 0), (65.15, 7), (65.7, 5), (66.3, 1)), dp=curve(t, (64, 6), (64.6, 4), (64.9, -1), (65.15, 3), (65.7, 1), (66.3, 8)), gy=curve(t, (64, -7), (64.12, -7), (64.24, 0), (66.12, 0), (66.24, -8)), gx=curve(t, (64, -6), (64.12, -6), (64.24, 0)), smile=.22 + .16 * sm(t, 64.4, 64.8) + .34 * sm(t, 64.85, 65.1), wink=5 * q, sq=q, brow=3 * q); low = .2 * sm(t, 66.16, 66.26)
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
