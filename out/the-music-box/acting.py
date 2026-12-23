"""The performance in THE MUSIC BOX: head, eyes, lids and mouth of each shot, in seconds of the film. The mouth follows align.py (the instant of
every letter in the recording). The film is a waltz at 180 to the minute: a beat is 1/3 s and a bar is exactly 1 s, so every cut is a whole second.
    python3 face.py gen SHOT [i n] · tex SHOT [i n] · poses"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'hear': ('0708f80d', 'This is one of my favorites. When the wallets start moving, this is what I hear.', 4.25, (0, 4.70)),
      'mask': ('8a21f853', 'I love it. Every time it plays, I want to put on a mask and go exploring.', 21.06, (0, 5.35)),
      'names': ('42301682', "Names can be faked. Addresses can't.", 54.20, (0, 2.40)),
      'sway': ('554c107e', 'Slow sway, eyes half closed, like the band is playing just for you.', 59.10, (0, 4.85))}
SAID = dict(THIS='SES', IS='ES', ONE='WAS', OF='AF', MY='MAE', FAVORITES='FEFRES', WHEN='WES', THE='SE', WALLETS='WASES', START='SARS', MOVING='MWFES', WHAT='WAS', I='AE', HEAR='ER', LOVE='SAF', IT='ES', EVERY='EFRE', TIME='SAEM', PLAYS='MSES', WANT='WAS', TO='SW',
            PUT='MWS', ON='AS', A='E', MASK='MASS', AND='AS', GO='SOW', EXPLORING='ESMSORES', SLOW='SOW', SWAY='SWE', EYES='AES', HALF='AF', CLOSED='SOS', LIKE='SAES', BAND='MAS', PLAYING='MSEES', JUST='SAS', FOR='FOR', YOU='EW', NAMES='SEMS', CAN='SES', BE='ME', FAKED='FES', ADDRESSES='ASRESES') | {"CAN'T": 'SAS'}
MOUTH = {'A': (40, 0, 0), 'E': (19, 8, 0), 'O': (25, 0, 13), 'W': (8, 0, 16), 'R': (12, 0, 9), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
SHOTS = {'m1': ('W', 4, 9), 'm2': ('W', 21, 27), 'm3': ('T', 33, 35), 'm4': ('W', 59, 64), 'm5': ('T', 64, 67)}          # rig, from, to
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
BLINK = {'m1': [4.86, 7.36], 'm2': [21.72, 23.42, 26.30], 'm3': [33.06, 34.72], 'm4': [59.72, 63.62], 'm5': [64.16, 66.02]}; WINK = 65.12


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
    w3 = lambda p, a: a * math.sin(2 * math.pi * (t - p) / 2)                                                                       # she moves with the waltz: one sway every two bars
    if s == 'm1': add(dp=curve(t, (4, 15), (4.86, 14), (5.24, 1), (5.80, -1), (6.10, 7), (7.30, 8), (7.62, 0), (8.6, -2)), dy=curve(t, (4, 9), (5.24, 2), (5.9, 0), (6.25, 8), (7.25, -8), (7.65, -1), (9, 2)), dr=curve(t, (4, -2), (5.3, 2), (7.3, -2), (7.8, 4), (9, 5)) + w3(4, 1.2),
                      gx=curve(t, (4, 2), (4.92, 2), (5.02, 0), (5.96, 0), (6.08, 11), (7.30, -11), (7.42, 0)), gy=curve(t, (4, -9), (4.90, -9), (5.02, 0), (5.96, 0), (6.08, -8), (7.30, -8), (7.42, 1)), smile=.34 * sm(t, 4.9, 5.5) - .12 * sm(t, 6.0, 6.4) + .16 * sm(t, 8.2, 8.8), brow=3.5 * sm(t, 7.6, 7.9) * (1 - sm(t, 8.4, 8.8))); low = .22 * (1 - sm(t, 4.9, 5.05)) + .16 * sm(t, 6.0, 6.1) * (1 - sm(t, 7.38, 7.5))
    if s == 'm2': add(dp=curve(t, (21, 2), (21.6, -3), (22.3, 1), (23.9, -1), (24.6, 4), (25.2, 0), (26.4, 2), (27, 3)), dy=curve(t, (21, -9), (21.7, -2), (23.0, 5), (24.4, 2), (25.3, -4), (26.32, -3), (26.62, 13), (27, 14)), dr=curve(t, (21, -4), (22.4, 4), (24.0, -3), (25.0, 3), (26.4, 0)) + w3(21, 1.6),
                      gx=curve(t, (21, 0), (26.30, 0), (26.42, 14), (27, 13)), gy=curve(t, (21, 0), (24.30, 0), (24.42, -6), (24.70, 0), (27, 0)), smile=.42 * sm(t, 21.1, 21.6) - .14 * sm(t, 23.0, 23.6) + .24 * sm(t, 25.2, 26.0) - .50 * sm(t, 26.38, 26.65), brow=4 * sm(t, 21.2, 21.4) * (1 - sm(t, 21.9, 22.3)) - 6 * sm(t, 26.38, 26.6)); low = .16 * sm(t, 26.42, 26.65)
    if s == 'm3': q = 2 * math.pi * (t - 33.0) * .75; k = sm(t, 33.12, 33.4) * (1 - sm(t, 34.60, 34.74)); add(gx=15 * math.sin(q) * k, gy=(-3 + 8 * math.cos(q)) * k, dy=5 * math.sin(q - .5) * k, dp=(2 - 2.5 * math.cos(q - .5)) * k, brow=-4 + 3 * sm(t, 34.7, 34.85)); low = .06 + .10 * (1 - k)
    if s == 'm4': k = sm(t, 59.0, 59.5) * (1 - .55 * sm(t, 62.4, 63.0)); add(dr=8.5 * math.sin(math.pi * (t - 58.9)) * k, dy=curve(t, (59, 6), (61, -3), (62.7, 1), (64, 0)) + 5 * math.sin(math.pi * (t - 59.1)) * k, dp=curve(t, (59, 4), (60.3, -4), (62.0, -3), (62.75, 1), (64, 3)), smile=.30 * sm(t, 59.4, 60.2) - .10 * sm(t, 62.5, 63.0), brow=3 * sm(t, 60.1, 60.5) * (1 - sm(t, 62.5, 62.8)) + 2 * sm(t, 62.8, 63.0) * (1 - sm(t, 63.4, 63.7)), gy=-3 * sm(t, 60.2, 60.5) * (1 - sm(t, 62.62, 62.74))); low = .58 * sm(t, 60.28, 60.62) * (1 - sm(t, 62.60, 62.78))
    if s == 'm5':
        q = wink(t); add(dy=curve(t, (64, 7), (64.7, 3), (65.25, -2), (66.0, -1), (66.5, 5)), dr=curve(t, (64.9, 0), (65.27, 6), (65.8, 4), (66.4, 1)), dp=curve(t, (64, 12), (64.62, 10), (65.0, -1), (65.27, 3), (65.8, 1), (66.3, 9)), gy=curve(t, (64, -8), (64.62, -8), (64.76, 0), (66.02, 0), (66.14, -8)), gx=curve(t, (64, 3), (64.62, 3), (64.76, 0)), smile=.26 * sm(t, 64.7, 65.1) + .34 * sm(t, 64.95, 65.2), wink=5 * q, sq=q, brow=3 * q); low = .24 * (1 - sm(t, 64.66, 64.78)) + .2 * sm(t, 66.06, 66.16)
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
