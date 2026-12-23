"""The performance in THE REPEAT OFFENDER (23/12/2026): head, eyes, lids and mouth of each shot, in seconds of the film. The mouth follows align.py
(the instant of every letter in the recording). A hot swing at 144 to the minute: a beat is 5/12 s, a bar is 5/3 s, and every cut falls on a beat.
    python3 face.py gen SHOT [i n] · tex SHOT [i n] · poses"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); BR = 5 / 3; b_ = lambda bar, beat=0: bar * BR + beat * BR / 4
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'stakes': ('dd30e986', "I like it when the stakes are high. It makes a token launch sound like a battle.", 7.06, (0, 3.98)),
      'back': ('9b9db65d', "Back already? Let's find something interesting.", 29.56, (0, .80)),
      'found': ('9af218b9', "Here's what I found. The details are on the screen.", 49.52, (0, 1.10)),
      'worth': ('d0891e29', "Wallet scanned. Worth watching, not following yet.", 59.52, (1.06, 3.25))}
# said while she is not in the picture
OFF = {'coin': ('0506e3e5', "Retro eight-bit. Insert coin!", -.42, (.86, 1.66)), 'cool': ('8a9bd279', "Step to the left on boom, step back on bap. Repeat until it feels cool.", b_(11) - 2.90, (2.84, 4.90)),
       'one': ('51ec4098', "Testing, one, two, three. Can you hear me clearly? This is my voice, and I can read every signal out loud for you.", b_(25) - .95, (.86, 1.30)),
       'two': ('51ec4098', "Testing, one, two, three. Can you hear me clearly? This is my voice, and I can read every signal out loud for you.", b_(25, 2) - 1.52, (1.40, 1.95)),
       'three': ('51ec4098', "Testing, one, two, three. Can you hear me clearly? This is my voice, and I can read every signal out loud for you.", b_(26) - 2.62, (2.50, 3.20))}
SAID = dict(I='AS', LIKE='AES', IT='ES', WHEN='WES', THE='SE', STAKES='SEAES', ARE='AR', HIGH='AAE', MAKES='MEES', A='E', TOKEN='SOSES', LAUNCH='SAAS', SOUND='SAWS', BATTLE='MASO', BACK='MAAS', ALREADY='OSREE', HERES='EERS', WHAT='WAS', FOUND='FAAWS', WORTH='WRRS', WATCHING='WAASES', NOT='SAS', FOLLOWING='FASOWES', YET='SEES')
SAID["HERE'S"] = 'EERS'
MOUTH = {'A': (40, 0, 0), 'E': (19, 8, 0), 'O': (25, 0, 13), 'W': (8, 0, 16), 'R': (12, 0, 9), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
SHOTS = {'r1': ('W', b_(4), b_(7)), 'r2': ('T', b_(16), b_(19)), 'r3': ('W', b_(29), b_(32)), 'r4': ('T', b_(36), b_(39))}          # rig, from, to
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
BLINK = {'r1': [6.98, 8.72, 11.12], 'r2': [27.22, 29.36, 30.88], 'r3': [48.96, 50.62, 52.10], 'r4': [60.18, 61.98]}; WINK = b_(37, 3) - .155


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
    if s == 'r1':      # from the lever to us: she likes what she sees
        add(dp=curve(t, (6.667, 7), (7.0, 6), (7.35, -1), (8.0, 1), (8.40, -3), (9.0, 1), (9.8, -2), (10.6, 2), (11.2, -2), (11.667, 3)) + p2(7.76, 2.4) + p2(8.22, 3.4) + p2(9.42, 2.4) + p2(10.62, 3.6), dy=curve(t, (6.667, -13), (7.0, -12), (7.4, 1), (8.2, 5), (9.0, -2), (9.9, -5), (10.7, 2), (11.1, 1), (11.667, 11)), dr=curve(t, (6.667, 2), (7.4, -3), (8.3, 5), (9.2, 1), (10.0, -4), (10.8, 5), (11.667, 1)),
            gx=curve(t, (6.667, -10), (7.0, -10), (7.13, 0), (11.16, 0), (11.30, 10)), gy=curve(t, (6.667, -3), (7.0, -3), (7.13, 0), (11.16, 0), (11.30, -2)), smile=.16 + .26 * sm(t, 8.0, 8.5) - .16 * sm(t, 9.2, 9.5) + .30 * sm(t, 10.5, 11.0), brow=6 * sm(t, 7.62, 7.80) * (1 - sm(t, 8.5, 8.8)) + 4 * sm(t, 9.9, 10.1) * (1 - sm(t, 10.4, 10.6)) - 2.5 * sm(t, 10.5, 10.65) * (1 - sm(t, 11.0, 11.2)), a=7 * math.exp(-((t - 7.0) / .09) ** 2)); low = .12 * sm(t, 8.2, 8.5) * (1 - sm(t, 9.1, 9.3)) + .18 * sm(t, 10.6, 10.9)
    if s == 'r2':      # three wheels, one after the other; and then us
        R = [b_(17), b_(17, 1), b_(17, 2)]; add(dp=curve(t, (26.667, 2), (27.6, 1), (28.3, -1), (28.42, 1), (28.83, 0), (29.25, 2), (29.5, 1), (29.62, -3), (30.2, 1), (31.0, -1), (31.667, 2)), dy=curve(t, (26.667, 4), (27.8, 2), (28.3, -6), (28.65, -5), (28.85, 0), (29.10, 0), (29.28, 6), (29.45, 5), (29.75, 0), (30.6, -3), (31.667, 1)), dr=curve(t, (26.667, -2), (28.2, 1), (29.5, -1), (29.9, 5), (31.0, 3), (31.667, 4)),
            gx=curve(t, (26.667, 0), (27.2, 5), (27.5, -4), (27.9, 4), (R[0] - .09, -3), (R[0] + .02, -10), (R[1] - .06, -10), (R[1] + .04, 0), (R[2] - .06, 0), (R[2] + .04, 10), (29.38, 10), (29.52, 0)), gy=curve(t, (26.667, -3), (29.38, -3), (29.52, 0)), smile=.05 + .10 * sm(t, 27.8, 28.4) + .34 * sm(t, 29.55, 30.1), brow=4 * sm(t, 28.34, 28.42) * (1 - sm(t, 28.55, 28.8)) + 8 * sm(t, 29.62, 29.80) * (1 - sm(t, 30.5, 31.0)), a=4 * sm(t, 26.8, 27.4) * (1 - sm(t, 29.2, 29.5))); low = .16 * sm(t, 27.0, 27.6) * (1 - sm(t, 28.2, 28.34)) + .12 * sm(t, 30.3, 30.9)
    if s == 'r3':      # the paper is in her hands: she reads, and then she tells
        add(dp=curve(t, (48.333, 9), (49.0, 8), (49.42, -1), (50.1, 1), (50.9, -2), (51.7, 3), (52.3, 9), (53.333, 11)) + p2(49.80, 2.4) + p2(50.22, 3.4), dy=curve(t, (48.333, 7), (49.0, 6), (49.5, -1), (50.2, -4), (51.0, 2), (51.9, 0), (52.4, 6), (53.333, 8)), dr=curve(t, (48.333, -2), (49.5, 3), (50.4, -3), (51.4, 4), (52.4, 0), (53.333, -2)),
            gx=curve(t, (48.333, -5), (48.62, 6), (48.68, -5), (48.96, 6), (49.10, 0), (52.12, 0), (52.26, 5), (52.7, -4), (52.76, 6), (53.2, -4)), gy=curve(t, (48.333, -13), (48.98, -13), (49.12, 0), (52.12, 0), (52.26, -13)), smile=.08 + .12 * sm(t, 49.5, 50.0) + .24 * sm(t, 50.6, 51.2) - .14 * sm(t, 52.2, 52.5), brow=5.5 * sm(t, 49.86, 50.04) * (1 - sm(t, 50.9, 51.3))); low = .36 * (1 - sm(t, 48.98, 49.14)) + .10 * sm(t, 51.0, 51.4) + .28 * sm(t, 52.14, 52.32)
    if s == 'r4':
        q = wink(t); W0 = WINK + .155; add(dp=curve(t, (60.0, 4), (60.45, 1), (60.95, -2), (61.7, 1), (62.4, -1), (W0, 5), (63.6, 1), (64.2, -1), (65.0, 3)) + p2(60.98, 3.2) + p2(61.92, 2.6), dy=curve(t, (60.0, 8), (60.5, 4), (61.0, -2), (61.7, -5), (62.4, 2), (W0, -2), (63.6, 0), (64.1, 7), (65.0, 8)), dr=curve(t, (60.0, -3), (60.8, 3), (61.6, -1), (62.3, 1), (W0, 8), (63.7, 6), (65.0, 2)),
                      gx=curve(t, (60.0, 8), (60.2, 8), (60.34, 0), (63.96, 0), (64.08, 9)), gy=curve(t, (60.0, -2), (60.2, -2), (60.34, 0), (63.96, 0), (64.08, -6)), smile=.10 + .16 * sm(t, 60.9, 61.4) + .40 * sm(t, W0 - .25, W0 + .06), wink=5 * q, sq=q, brow=4.5 * sm(t, 61.55, 61.72) * (1 - sm(t, 62.2, 62.45)) + 3 * q)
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
