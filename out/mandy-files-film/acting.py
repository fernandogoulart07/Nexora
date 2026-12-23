"""The performance in the MANDY FILES film (23/12/2026): head, eyes, lids and mouth of each shot, in seconds of the film. The mouth follows align.py (the
instant of every letter in the recording). A swing at 150 to the minute: a beat is 0.4 s, a bar is 1.6 s and every cut falls on a bar.
    python3 face.py gen SHOT [i n] · tex SHOT [i n] · poses"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'good': ('8eac9ec1', "Good to see you again, detective. Just a reminder: this page is still a test, and it's being improved. Skip me, or take the full tutorial again.", 3.94, (0, 1.34)),
      'find': ('9b9db65d', "Back already? Let's find something interesting.", 14.13, (.98, 2.40)),
      'got': ('da4a92af', "Got it. Everything is right here on the screen.", 40.82, (0, .56)),
      'next': ('8bdee6d6', "Hey you, don't miss the next one! Follow me on FOMO and see every result.", 50.10, (0, 1.52))}
# said while she is not in the picture
OFF = {'files': ('ab842111', "These are the case files. Each case is a group of wallets that NEXORA kept off the main ranking, because they seem to move together.", 8.2, (0, 1.36)),
       'flag': ('c2b78348', "Red flag: the dev sold.", 20.8, (0, 1.60))}
SAID = dict(GOOD='SWS', TO='SW', SEE='SE', YOU='EW', AGAIN='ASES', DETECTIVE='SESESEF', FIND='FAES', SOMETHING='SAMSES', INTERESTING='ESERESES', GOT='SAS', IT='ES', HEY='AE', MISS='MES', THE='SE', NEXT='SESS', ONE='WAS') | {"LET'S": 'SES', "DON'T": 'SOS'}
MOUTH = {'A': (40, 0, 0), 'E': (19, 8, 0), 'O': (25, 0, 13), 'W': (8, 0, 16), 'R': (12, 0, 9), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
SHOTS = {'r1': ('W', 3.2, 6.4), 'r2': ('T', 14.4, 17.6), 'r3': ('T', 40.0, 41.6), 'r4': ('T', 49.6, 52.8)}          # rig, from, to
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))
BLINK = {'r1': [3.62, 5.74], 'r2': [14.94, 16.88], 'r3': [40.48], 'r4': [49.98]}; WINK = 51.65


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
    if s == 'r1': add(dp=curve(t, (3.2, 10), (3.6, 9), (4.0, 0), (4.9, -2), (5.5, -1), (6.1, 1), (6.4, 3)) + p2(4.98, 3), dy=curve(t, (3.2, -13), (3.6, -12), (4.0, 1), (4.7, 4), (5.3, 2), (6.4, -3)), dr=curve(t, (3.2, 3), (4.0, -2), (4.8, -5), (5.6, -3), (6.4, 0)),
                      gx=curve(t, (3.2, -9), (3.6, -9), (3.72, 0)), gy=curve(t, (3.2, -7), (3.6, -7), (3.72, 0)), smile=.12 + .36 * sm(t, 4.4, 4.95), brow=4.5 * sm(t, 4.62, 4.82) * (1 - sm(t, 5.4, 5.7))); low = .18 * (1 - sm(t, 3.6, 3.76))
    if s == 'r2': add(dp=curve(t, (14.4, 8), (14.9, 8), (15.25, -1), (16.0, -3), (16.7, 0), (17.6, 4)) + p2(15.72, 2.5), dy=curve(t, (14.4, 8), (14.9, 7), (15.25, -2), (16.0, -6), (16.6, -3), (17.1, 10), (17.6, 12)), dr=curve(t, (14.4, -2), (15.3, 3), (16.1, 7), (16.9, 4), (17.6, -2)),
                      gx=curve(t, (14.4, 0), (16.9, 0), (17.02, 13)), gy=curve(t, (14.4, -13), (14.93, -13), (15.06, 0), (16.9, 0), (17.02, -3)), smile=.08 + .34 * sm(t, 15.4, 15.9) + .10 * sm(t, 16.5, 16.9), brow=8 * sm(t, 14.52, 14.72) * (1 - sm(t, 14.95, 15.2)) + 4 * sm(t, 16.0, 16.2) * (1 - sm(t, 16.8, 17.1))); low = .16 * sm(t, 17.0, 17.3)
    if s == 'r3': add(dp=curve(t, (40.0, -2), (40.5, -3), (40.82, 1), (41.6, 0)) + p2(41.05, 3.5), dy=curve(t, (40.0, 6), (40.55, 5), (40.85, 0), (41.6, -2)), dr=curve(t, (40.0, -3), (40.9, 3), (41.6, 5)),
                      gx=curve(t, (40.0, 5), (40.48, 5), (40.6, 0)), gy=curve(t, (40.0, 8), (40.48, 8), (40.6, 0)), smile=.12 + .42 * sm(t, 40.85, 41.2), brow=6 * sm(t, 40.08, 40.24) * (1 - sm(t, 40.5, 40.8)) + 3.5 * sm(t, 40.9, 41.05))
    if s == 'r4':
        q = wink(t); add(dp=curve(t, (49.6, 7), (49.98, 5), (50.3, -1), (51.0, -2), (51.5, 0), (51.78, 3), (52.3, 1), (52.8, 5)) + p2(50.68, 2.5) + p2(51.2, 3), dy=curve(t, (49.6, 10), (49.98, 8), (50.3, -1), (51.1, -4), (51.77, 2), (52.5, 1), (52.8, -2)), dr=curve(t, (49.6, 0), (50.3, -4), (51.1, 1), (51.8, 7), (52.3, 5), (52.8, 1)),
                      gx=curve(t, (49.6, 9), (49.98, 9), (50.1, 0)), gy=curve(t, (49.6, -5), (49.98, -5), (50.1, 0)), smile=.16 + .20 * sm(t, 50.2, 50.6) + .36 * sm(t, 51.45, 51.75), wink=5 * q, sq=q, brow=3.5 * sm(t, 50.55, 50.7) * (1 - sm(t, 51.2, 51.45)) + 3 * q)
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
