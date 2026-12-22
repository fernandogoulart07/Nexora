"""The performance: what the head, the eyes and the mouth do in each shot, in seconds of the film. The mouth shapes were aligned by hand
to the recorded lines (energy of the voice every 20 ms). face.py turns this into frames; film.js reads poses.json to move the hat."""
import json, math, os, sys
import numpy as np
# line: (start in the film, start inside the recording, [(second, mouth), …])
VO = {
 'low':   (.75, .93, [(.04,'S'),(.14,'O'),(.36,'S'),(.44,'A'),(.54,'E'),(.60,'S'),(.74,'S'),(.84,'O'),(1.02,'M'),(1.14,'A'),(1.28,'S'),(1.46,'S'),(1.56,'A'),(1.66,'F'),(1.76,'E'),(1.86,'S'),(1.90,'O'),(1.95,'W'),(2.02,'R'),(2.12,'E'),(2.18,'A'),(2.23,'M'),(2.32,'A'),(2.42,'O'),(2.50,'S'),(2.72,'_')]),
 'check': (8.3, 0, [(.04,'S'),(.10,'E'),(.19,'S'),(.23,'M'),(.29,'E'),(.35,'S'),(.41,'E'),(.48,'S'),(.54,'E'),(.61,'S'),(.69,'E'),(.77,'F'),(.81,'S'),(.87,'W'),(.97,'A'),(1.05,'S'),(1.10,'E'),(1.2,'S'),(1.32,'_')]),
 'flag':  (31.0, 0, [(.04,'R'),(.11,'E'),(.19,'S'),(.25,'F'),(.30,'S'),(.37,'A'),(.48,'S'),(.58,'_'),(.80,'S'),(.90,'E'),(.99,'F'),(1.06,'S'),(1.17,'O'),(1.30,'S'),(1.42,'S'),(1.56,'_')]),
 'names': (40.6, 0, [(.05,'S'),(.16,'A'),(.23,'E'),(.28,'M'),(.34,'S'),(.39,'S'),(.46,'A'),(.52,'S'),(.565,'M'),(.61,'E'),(.665,'F'),(.73,'A'),(.80,'E'),(.86,'S'),(.93,'S'),(1.06,'_'),(1.23,'A'),(1.33,'R'),(1.42,'E'),(1.53,'S'),(1.61,'E'),(1.68,'S'),(1.75,'S'),(1.85,'A'),(1.96,'S'),(2.10,'S'),(2.24,'_')]),
 'hunt':  (45.0, 7.66, [(.04,'S'),(.11,'A'),(.20,'M'),(.28,'E'),(.37,'S'),(.45,'A'),(.53,'S'),(.60,'E'),(.67,'S'),(.75,'E'),(.81,'S'),(.92,'E'),(1.02,'S'),(1.12,'E'),(1.21,'F'),(1.34,'_')])}
MOUTH = {'A': (38, 0, 0), 'E': (19, 7, 0), 'O': (24, 0, 12), 'W': (8, 0, 15), 'R': (12, 0, 8), 'S': (9, 3, 0), 'F': (1, 2, 0), 'M': (-9, 0, 0), '_': (0, 0, 0)}
# shot: (rig, from, to, frames per second)
SHOTS = {'s1': ('T', 0, 4, 30), 's3': ('W', 8, 10.2, 30), 's4c': ('W', 18, 20.1, 15), 's4e': ('T', 22, 25.1, 15), 's5': ('T', 30.4, 34.1, 30), 's7': ('W', 40, 44, 30), 's8': ('W', 44, 47.6, 30)}
sm = lambda t, a, b: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1, max(0, (t - a) / (b - a))))


def curve(t, *P):
    """eased line through (second, value)"""
    if t <= P[0][0]: return P[0][1]
    for (a, x), (b, y) in zip(P, P[1:]):
        if t < b: return x + (y - x) * sm(t, a, b)
    return P[-1][1]


def blink(t, t0, d=.3): k = (t - t0) / d; return 0 if k < 0 or k > 1 else (sm(k, 0, .32) if k < .4 else 1 - sm(k, .46, 1))


def mouth(t):
    out = np.zeros(3)
    for w in np.linspace(-.035, .035, 7):                    # the lips never jump from one shape to the next
        for s, _, K in VO.values():
            u = t + w - s + .02
            if -.12 < u < K[-1][0] + .1:
                P = [(-.1, '_')] + K
                for (a, x), (b, y) in zip(P, P[1:]):
                    if a <= u < b: k = .5 - .5 * math.cos(math.pi * (u - a) / (b - a)); out += (1 - k) * np.array(MOUTH[x]) + k * np.array(MOUTH[y])
    return out / 7


def act(s, t):
    n = lambda f, p, a: a * math.sin(t * f + p); m = dict(dp=n(.9, 1, .7), dy=n(.7, 2, .8), dr=n(.55, 0, .7))      # she is never frozen
    add = lambda **k: [m.__setitem__(q, m.get(q, 0) + v) for q, v in k.items()]
    if s == 's1': add(dp=curve(t, (0, 9), (1.1, 1), (4, -2)), dy=curve(t, (0, -5), (2.2, 1), (4, 4)), lid=max(1 - sm(t, .22, .62), blink(t, 2.02)), smile=.28 * sm(t, 2.6, 3.4), brow=4 * sm(t, 2.5, 3))
    if s == 's3': add(dy=curve(t, (8, -17), (8.7, -7), (10, -3)), dp=curve(t, (8, 0), (9.45, 1), (9.95, 11)), lid=.0 + .5 * sm(t, 9.5, 9.8) + blink(t, 8.12), gx=curve(t, (8, 8), (8.5, 0)))
    if s == 's4c': add(dy=curve(t, (18, 9), (20, 5)), dp=curve(t, (18, 3), (20, 5)), gx=curve(t, (18, 9), (19.05, -2), (20, -10)), lid=max(.12, blink(t, 19.0, .34)))
    if s == 's4e': add(dp=4, dy=curve(t, (22.6, 0), (23.05, -7), (23.6, 7), (24.1, -5), (24.6, 1)), lid=max(.2 * sm(t, 22, 22.6), blink(t, 24.5, .34)), brow=-5)
    if s == 's5': add(dp=curve(t, (30.4, 13), (31, 2), (34, 0)), dy=curve(t, (30.4, 5), (31.1, 0), (34, -3)), lid=max(.55 * (1 - sm(t, 30.5, 30.95)), blink(t, 32.75)), brow=-7)
    if s == 's7': add(dy=curve(t, (40, 13), (41.7, 4), (44, -2)), dp=curve(t, (40, 2), (41.5, 0), (44, 2)), lid=max(blink(t, 40.3), blink(t, 41.66), blink(t, 43.2)), brow=5 * sm(t, 41.7, 42) * (1 - sm(t, 42.6, 43.2)))
    if s == 's8': add(dy=curve(t, (44, -8), (45, -2), (46.4, 3), (47.3, 5)), dr=curve(t, (45.9, 0), (46.5, 4)), dp=curve(t, (44, 2), (46.45, 0), (47.35, 19)), smile=.62 * sm(t, 45.9, 46.35), wink=27 * blink(t, 46.3, .52), lid=blink(t, 44.35))
    a, e, w = mouth(t); add(a=float(a), e=float(e), w=float(w)); return m


def main(a):
    from face import LP, S, W, up, cv2, Image, ex
    cmd, s = a[0], (a + [''])[1]; rig, t0, t1, fps = SHOTS[s] if s in SHOTS else (0,) * 4; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1)
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = LP(rig); N = int(round((t1 - t0) * fps)) + 1; todo = [int(x) for x in os.environ['ONLY'].split(',')] if 'ONLY' in os.environ else range(i, N, n)
        E = S('live_portrait_eye_retargeter').run(None, {'input': np.concatenate([L.src.reshape(1, 63), [[.4, .4, 0]]], 1).astype(np.float32)})[0].reshape(1, 21, 3)
        for f in todo:
            p = f'{W}/raw/{s}/{f:04d}.png'
            if os.path.exists(p) and 'ONLY' not in os.environ: continue
            m = act(s, t0 + f / fps); lid = m.pop('lid', 0); m['wink'] = m.get('wink', 0) + 11 * lid
            k = L.kp(m); kd = (L.st.run(None, {'source': k, 'target': L.src})[0].reshape(1, 21, 3) + E * lid * 1.12).astype(np.float32)
            r = np.clip(L.gen.run(None, {'feature_volume': L.f, 'source': kd, 'target': L.src})[0][0].transpose(1, 2, 0), 0, 1)
            Image.fromarray((r * 255 + .5).astype(np.uint8)).save(p, compress_level=2)
    if cmd == 'tex': __import__('face').tex(s, rig, fps, i, n)
    if cmd == 'poses':                                    # the rigid move of the head in every frame, for the hat
        out = {'q': {}, 'rig': {}}
        for r in 'WT': L = LP(r); out['rig'][r] = dict(p=L.p, y=L.y, r=L.r, s=float(L.sc[0, 0]), t=L.t[0].tolist())
        for r, sh in [('W', [k for k in SHOTS if SHOTS[k][0] == 'W']), ('T', [k for k in SHOTS if SHOTS[k][0] == 'T'])]:
            L = LP(r)
            for k in sh:
                _, x, y, fp = SHOTS[k]; Q = []
                for f in range(int(round((y - x) * fp)) + 1):
                    m = act(k, x + f / fp); m.pop('lid', 0); K = L.kp(m); kd = L.st.run(None, {'source': K, 'target': L.src})[0].reshape(1, 21, 3); o = (kd - K)[0].mean(0)
                    Q.append([round(float(v), 5) for v in (m['dp'], m['dy'], m['dr'], *(o[:2]))])
                out['q'][k] = dict(rig=r, t0=x, fps=fp, f=Q)
        json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poses.json'), 'w'), separators=(',', ':'))
