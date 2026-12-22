"""The performance in THE BOSS: head, eyes, lids and mouth of each shot, in seconds of the film. The mouth follows align.py (the instant of every
letter in the recording). The film runs at 120 to the minute: a beat is .5 s, a bar 2 s.
    python3 face.py gen SHOT [i n] · tex SHOT [i n] · poses"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'night': ('9ebc2089', 'NY. Late night, dark piano, heavy drums.', .24, (.70, 2.06)),
      'story': ('3f2fd4d3', "I love the moment someone opens a wallet and finds a good story in it. That's my favorite part of the job.", 8.25, (0, 3.62)),
      'money': ('5aaeb96d', 'Every sphere is a smart wallet. Open one and follow the money.', 17.62, (2.80, 3.80)),
      'clock': ('cd605001', "I don't follow the clock or the weather, only the blockchain. But it's always a good time to check the wallets.", 30.33, (0, 3.50)),
      'job':   ('3f2fd4d3', "I love the moment someone opens a wallet and finds a good story in it. That's my favorite part of the job.", 48.85, (4.20, 6.15))}
SAID = dict(LATE='SES', NIGHT='SAES', DARK='SARS', PIANO='MEASO', I='AE', LOVE='SAF', THE='SE', MOMENT='MOMES', SOMEONE='SAMWAS', OPENS='OMES', A='E', WALLET='WASES', AND='AS', FINDS='FAES', GOOD='SWS', STORY='SORE', IN='ES', IT='ES', FOLLOW='FASO', MONEY='MASE',
            CLOCK='SAS', OR='OR', WEATHER='WESR', ONLY='OSE', BLOCKCHAIN='MSASSES', MY='MAE', FAVORITE='FEFRES', PART='MARS', OF='AF', JOB='SAM') | {"DON'T": 'SOS', "THAT'S": 'SAS'}
MOUTH = {'A': (40, 0, 0), 'E': (19, 8, 0), 'O': (25, 0, 13), 'W': (8, 0, 16), 'R': (12, 0, 9), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
SHOTS = {'s1': ('T', .4, 4.0), 's2': ('W', 8, 12), 's3': ('T', 20, 22), 's4': ('W', 30, 34), 's5': ('W', 52, 57)}          # rig, from, to
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
BLINK = {'s1': [2.42], 's2': [8.12, 10.02, 11.72], 's3': [21.42], 's4': [31.50, 32.32], 's5': [52.42, 54.86]}; WINK = 55.10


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
    if s == 's1': low = .60 * (1 - sm(t, .78, 1.0)) + .42 * sm(t, 2.92, 3.12); add(dp=curve(t, (.5, 13), (.8, 12), (1.35, 1), (2.6, -1), (3.0, -1), (3.3, 6), (3.45, 3)), dy=curve(t, (.4, 7), (.8, 6), (1.4, -2), (2.8, 1), (3.3, 3)), gy=curve(t, (.7, -6), (.86, 0), (2.92, 0), (3.02, -7)), smile=.25 * sm(t, 2.5, 2.8) * (1 - sm(t, 2.9, 3.1)), w=21 * sm(t, 3.02, 3.26) * (1 - sm(t, 3.62, 3.85)), a=5 * sm(t, 3.2, 3.3) * (1 - sm(t, 3.6, 3.8)), brow=3 * sm(t, 2.4, 2.7) * (1 - sm(t, 2.9, 3.1)))
    if s == 's2': add(dy=curve(t, (8, 17), (8.8, 13), (10.05, 10), (11.0, -1), (12, -4)), dp=curve(t, (8, 3), (9.4, -2), (10.7, 2), (12, 0)), dr=curve(t, (8, -2), (10.6, 2), (12, 3)), gx=curve(t, (8, 7), (9.98, 8), (10.12, -2), (12, 0)), smile=.40 * sm(t, 10.6, 11.4), brow=3.5 * sm(t, 8.9, 9.2) * (1 - sm(t, 9.8, 10.2)))
    if s == 's3': low = .10; add(dp=curve(t, (20, 4), (21, 5), (22, 3)), dy=curve(t, (20, 9), (20.35, 8), (21.1, -7), (21.5, -1), (22, 0)), gx=curve(t, (20, 15), (20.28, 15), (21.02, -15), (21.36, -15), (21.52, 0)), brow=-5 + 4 * sm(t, 21.5, 21.7))
    if s == 's4': add(dy=curve(t, (30, -11), (31.2, -6), (32.3, -9), (32.72, 2), (34, 4)), dp=curve(t, (30, 4), (31.1, 0), (32.3, 3), (32.75, -2), (33.6, 1)), dr=curve(t, (30, 3), (32.4, -1), (33.2, 2)), gx=curve(t, (30, -5), (31.55, -6), (31.68, -10), (32.38, -9), (32.5, 1)), brow=4 * sm(t, 32.6, 32.8) * (1 - sm(t, 33.5, 33.9)), smile=.18 * sm(t, 33.5, 33.9))
    if s == 's5':
        q = wink(t); add(dy=curve(t, (52, 10), (53.0, 2), (54.4, -2), (55.25, 3), (56, 4)), dr=curve(t, (54.9, 0), (55.25, 5.5), (55.8, 4), (56.4, 2)), dp=curve(t, (52, 2), (53.2, 0), (54.95, -1), (55.25, 3), (55.75, 2), (56.45, 21)), smile=.30 * sm(t, 52.6, 53.0) + .30 * sm(t, 54.6, 55.15), wink=5 * q, sq=q, brow=3 * q, gx=curve(t, (52, 6), (52.42, 6), (52.55, 0))); low = .35 * sm(t, 55.95, 56.3)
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
