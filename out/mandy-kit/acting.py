"""The performance in THE PARTNER (23/12/2026): head, eyes, lids and mouth of each shot, in seconds of the film. The mouth follows align.py (the instant
of every letter in the recording). A slow waltz, 90 to the minute: a beat is 2/3 s, a bar of three is 2 s, and every cut falls on a bar.
    python3 face.py gen SHOT [i n] · tex SHOT [i n] · poses"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); BR = 2.0; b_ = lambda bar, beat=0: bar * BR + beat * BR / 3
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'secret': ('313e41af', "I do. Every chord feels like it's telling a secret.", 8.62, (.74, 2.82)),
      'together': ('9a7a46c1', "Cabals is still in testing. It holds groups of wallets that seem to move together, organized as cases.", 27.40, (2.36, 4.36)),
      'danger': ('e7b9cb9d', "Yes, it makes me feel a little dangerous. In a friendly way.", 62.46, (.38, 3.42))}
# said while she is not in the picture
OFF = {'behind': ('dec13456', "This is the token ranking. Ring size is the Intelligence Score and ring segments are qualified wallets. Pick a token to see who stands behind it.", 39.46, (6.74, 8.84))}
SAID = {'I': 'AS', 'DO': 'SW', 'EVERY': 'EFREE', 'CHORD': 'SOORS', 'FEELS': 'FEES', 'LIKE': 'AES', "IT'S": 'ESS', 'TELLING': 'SESES', 'A': 'E', 'SECRET': 'SEESRES', 'GROUPS': 'SRWMS', 'OF': 'AF', 'WALLETS': 'WASES', 'THAT': 'SAS',
        'SEEM': 'SEEM', 'TO': 'SW', 'MOVE': 'MWWF', 'TOGETHER': 'SOSESR', 'IT': 'ES', 'MAKES': 'MEES', 'ME': 'MEE', 'FEEL': 'FEES', 'LITTLE': 'SESO', 'DANGEROUS': 'SEESRAS', 'IN': 'ES', 'FRIENDLY': 'FRESSEE', 'WAY': 'WEE'}
MOUTH = {'A': (40, 0, 0), 'E': (19, 8, 0), 'O': (25, 0, 13), 'W': (8, 0, 16), 'R': (12, 0, 9), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
SHOTS = {'r1': ('W', b_(4), b_(7)), 'r2': ('T', b_(14), b_(17)), 'r3': ('T', b_(31), b_(34))}          # rig, from, to
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
BLINK = {'r1': [10.02, 11.72], 'r2': [28.92, 31.72, 33.30], 'r3': [62.62, 64.66]}; WINK = b_(33, 1) - .155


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
    if s == 'r1':      # she listens to the waltz with her eyes shut, and tells; then the sky lights up, and there was something at the window
        F_ = b_(6, 1); add(dp=curve(t, (8.0, 6), (8.9, 3), (9.4, -1), (10.3, 2), (11.3, -1), (12.2, 2), (F_, 1), (F_ + .22, -3), (14.0, -1)) + p2(9.72, 2.6) + p2(10.62, 2.8) + p2(11.12, 3.6), dy=curve(t, (8.0, -4), (9.0, 2), (10.1, -3), (11.2, 3), (12.2, 0), (F_ + .05, 0), (F_ + .36, 13), (14.0, 15)), dr=5 * math.sin((t - 8) * math.pi / 2) * (1 - sm(t, F_, F_ + .3)) + 2 * sm(t, F_, F_ + .4),
            gx=curve(t, (F_ + .02, 0), (F_ + .13, 11), (14.0, 9)), gy=curve(t, (F_ + .02, 0), (F_ + .13, -3)), smile=.18 + .16 * sm(t, 8.6, 9.2) - .10 * sm(t, 9.6, 9.8) + .26 * sm(t, 11.2, 11.7) - .38 * sm(t, F_ + .05, F_ + .35), brow=5 * sm(t, 10.5, 10.7) * (1 - sm(t, 11.5, 11.8)) + 8 * sm(t, F_ + .03, F_ + .14) * (1 - .5 * sm(t, F_ + .3, F_ + .9)), a=8 * math.exp(-((t - 9.12) / .10) ** 2) + 5 * sm(t, F_ + .1, F_ + .3) * (1 - .6 * sm(t, 13.3, 13.9))); low = 1 * (1 - sm(t, 8.86, 9.12)) + .20 * sm(t, 11.3, 11.7) * (1 - sm(t, F_, F_ + .08))
    if s == 'r2':      # what she sees is in her eyes: she does not move while she says it
        add(dp=curve(t, (28.0, 4), (28.8, 2), (29.6, 0), (30.6, 2), (31.6, 0), (32.6, 3), (34.0, 5)) + p2(30.32, 2.4) + p2(31.18, 2.6) + p2(31.44, 3.2), dy=curve(t, (28.0, -5), (29.2, -1), (30.4, 1), (31.6, -1), (34.0, -4)), dr=curve(t, (28.0, -2), (29.8, 2), (31.4, -1), (32.6, 3), (34.0, 4)),
            gx=curve(t, (28.0, 0), (28.5, 2), (28.56, -2), (29.2, -2), (29.3, 0)), gy=curve(t, (28.0, -2), (34.0, -2)), smile=.04 + .12 * sm(t, 31.6, 32.2), brow=6 * sm(t, 31.1, 31.35) * (1 - sm(t, 32.4, 32.9)) - 3 * sm(t, 32.9, 33.4), a=3 * sm(t, 28.2, 28.7) * (1 - sm(t, 29.2, 29.5)))
        low = .14 + .12 * sm(t, 32.7, 33.3)
    if s == 'r3':      # she knows very well who is behind her
        q = wink(t); W0 = WINK + .155; add(dp=curve(t, (62.0, 3), (62.9, 0), (63.7, -2), (64.5, 1), (65.3, -1), (W0, 5), (67.0, 2), (68.0, 4)) + p2(63.10, 2.2) + p2(63.86, 3.6) + p2(65.32, 3.0), dy=curve(t, (62.0, 6), (62.9, 2), (63.7, -3), (64.6, -5), (65.4, 2), (W0, -2), (67.1, 0), (67.5, 5), (68.0, 7)), dr=curve(t, (62.0, -3), (63.2, 2), (64.4, -4), (65.4, 2), (W0, 8), (67.1, 5), (68.0, 3)),
                      gx=curve(t, (67.24, 0), (67.36, 11), (68.0, 11)), gy=curve(t, (67.24, 0), (67.36, -1)), smile=.14 + .10 * sm(t, 63.0, 63.4) - .10 * sm(t, 63.6, 63.8) + .22 * sm(t, 64.3, 64.8) - .10 * sm(t, 65.0, 65.2) + .34 * sm(t, W0 - .25, W0 + .06) - .12 * sm(t, 67.2, 67.6), wink=5 * q, sq=q, brow=5 * sm(t, 63.72, 63.90) * (1 - sm(t, 64.5, 64.8)) + 3 * q + 3 * sm(t, 67.26, 67.45))
        m['kl'] = q; m['kr'] = .11 * q; low = .12 * sm(t, 63.7, 64.0) * (1 - sm(t, 64.6, 64.9))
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
