"""What Mandy does in the opening of MANDY FILES (25/12/2026), played by the kit (../mandy-kit, branch claude/stoic-ramanujan-l9nbma).
    KIT=…/out/mandy-kit python3 faces.py takes · gen [i n] · tex [i n] · poses        (then: python3 $KIT/lash.py)
Seconds of the clip = seconds of the music (76 to the minute: a beat is .789 s). 30 pictures a second: only the odd frames of the 60 are made. Both end in the pose of her desk on the page (HEAD, BASE of ../mandy-site/acting.py)."""
import os, sys
import numpy as np
K = os.environ['KIT']; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [K]; OUT, W = os.environ['SITE_OV'], os.environ['NXV_WORK']
BASE = dict(smirk=.42, browR=.28, squint=.14, lid=.07); HEAD = (1.5, -3.0, -2.5); N3 = lambda t: (t, *HEAD)
f_ = lambda F, d: [(-5, {**BASE, **F[0][1]}, .1), *[(t, {**BASE, **q}, s) for t, q, s in F[1:]], (d - 1.0, {**{k: 0 for x in F for k in x[1]}, **BASE}, .45)]
SHOTS = {
    # in the dark with her head down, the hat over her eyes; she lifts it as the last letters come, and at 4.74 the lamp finds her looking at you
    'open': dict(rig='W', mum=1, a=0., b=7.4, seed=301, still=.45, idle=('neutral', 1), stare=True, breath=[.35, 3.55],
                 head=[(0, 15, -5, -5), (1.5, 14, -2, -3), (2.9, 15.5, -5, -5), (3.75, 15, -4, -4), (4.70, -1.0, -3.5, -1.0), (5.3, 2.5, -2, 3), (6.1, 1.5, -3.5, 1), N3(6.75), N3(7.4)],
                 look=[(0, 0, -12), (3.9, 0, -9), (4.52, 0, 0)],
                 feel=f_([(0, dict(lid=.75, smirk=.35, browR=.1)), (3.8, dict(lid=.95, smirk=.4, browR=.1), .3), (4.50, dict(lid=.0, squint=.30, smirk=.55, browR=.45), .22), (5.25, dict(smirk=1.05, smile=.14, squint=.38, browR=.9), .35)], 7.4), wink=(5.62, .15)),
    # a match lights her mouth; her eyes come up over the flame, she blows it out (3.10); the lamp at 6.32
    'match': dict(rig='W', mum=1, a=0., b=8.0, seed=307, still=.40, idle=('neutral', 2), stare=True, breath=[2.35, 5.2],
                  head=[(0, 9, -3, -3), (.9, 9.5, 1, -2), (1.7, 8, 0, -4), (2.35, 3, -1, -3), (2.95, 3, 2, -4), (3.15, 5.5, 3, -4), (3.6, 7, 0, -3), (5.2, 9, -4, -2), (6.25, 0, -3, 0), (6.9, 2.5, -2, 2), N3(7.45), N3(8.0)],
                  look=[(0, -9, -14), (1.72, 0, 0), (2.80, -8, -13), (3.8, 0, -6), (6.10, 0, 0)],
                  feel=f_([(0, dict(lid=.50, smirk=.25, browR=.15)), (1.70, dict(lid=.10, squint=.34, smirk=.75, browR=.6), .25), (2.72, dict(lid=.28, smirk=.0, press=-.6, open=.30, browR=.35), .22), (3.45, dict(lid=.35, smirk=.8, open=0, press=0), .3), (6.02, dict(lid=.0, squint=.30, smirk=.6, browR=.5), .25), (6.75, dict(smirk=1.0, smile=.12, squint=.36, browR=.85), .35)], 8.0), blink=[1.70, 6.02])}
LEN = {k: s['b'] for k, s in SHOTS.items()}


def score(k):
    """tied at its end to the pose of the desk"""
    from perform import play, sm
    S = SHOTS[k]; o = play(S, {}); n = play(dict(rig='W', a=0., b=1., seed=1, still=1., stare=True, head=[N3(-1)], look=[(0, 0, 0)], feel=[(-5, BASE, .1)], breath=[-9], idle=('neutral', 0)), {}); t = np.arange(len(o['dp'])) / 60; e = t[-1]; w = 1 - sm(t, e - .6, e - .08)
    for q, v in o.items(): z = {'br': 0, 'by': 0, 'bz': 0, 'bx': 0, 'talk': 0}.get(q, n[q][30]); o[q] = (z + (v - z) * w.reshape(-1, *[1] * (v.ndim - 1))).astype(v.dtype)
    return o


def main(a):
    import face; from perform import frame, take; from face import Face, Image
    cmd, (i, n) = a[0], (int(a[1]), int(a[2])) if len(a) > 2 else (0, 1); ks = [k for k in SHOTS if os.environ.get('ONLY', k) == k]
    if cmd == 'takes': [take('silence', *SHOTS[k]['idle']) for k in SHOTS]; take('silence', 'neutral', 0)
    if cmd == 'gen':
        L = Face('W'); o = {}
        for k, f in [(k, f) for k in ks for f in range(1, int(round(LEN[k] * 60)) + 1, 2)][i::n]:
            p = f'{W}/raw/{k}/{f:04d}.png'; os.makedirs(os.path.dirname(p), exist_ok=True)
            if os.path.exists(p): continue
            if k not in o: o = {k: score(k)}
            im = L.frame(frame(o[k], f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex':
        for k in ks: N = int(round(LEN[k] * 60)) + 1; os.makedirs(f'{W}/tex/{k}', exist_ok=True); [open(f'{W}/tex/{k}/{f:04d}.jpg', 'ab').close() for f in range(0, N, 2)]; face.tex(k, 'W', N, i, n)
    if cmd == 'poses':
        for k in ks:
            N = int(round(LEN[k] * 60)) + 1; p = lambda f: f'{W}/raw/{k}/{f:04d}.npy'
            for f in range(0, N, 2): q = [np.load(p(g)) for g in (f - 1, f + 1) if 0 < g < N]; np.save(p(f), sum(q) / len(q))
        face.poses({k: ('W', 0., score(k)) for k in SHOTS}, OUT)


if __name__ == '__main__': main(sys.argv[1:])
