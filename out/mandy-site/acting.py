"""What Mandy does in the office of MANDY FILES (the page), played by ../mandy-kit/perform.py. Every clip leaves from one and the same pose and comes back to it, without speed: any of them can follow any other.
    python3 acting.py takes · gen CLIP… [i n] · tex CLIP… [i n] · poses        (then: python3 ../mandy-kit/lash.py)   · head: down, towards the LEFT of the picture, tilt · look: right of the picture, up     30 pictures a second: only the odd frames of the 60 are made"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, '..', 'mandy-kit'); sys.path[:0] = [D, K]
import numpy as np
OUT = os.environ.get('SITE_OV', D)                       # poses.json, iris.json, lash.*: made again by every run, not kept
BASE = dict(smirk=.42, browR=.28, squint=.14, lid=.07); HEAD = (1.5, -3.0, -2.5)            # the pose they share: a level look, a trace of a smile, one brow a little higher
LEAD, TAIL = .34, .62                                     # a line: before the first sound, after the last
# the lines of this page that are already recorded: hash, words, first and last sound in the file (acting.py sound prints them)
VO = {'clean1': ('d54c0ecc', 'The dev never sold. Not one cent.', 0.09, 2.03), 'clean2': ('a2739a13', 'Clean: this dev never sold a single token.', 0.06, 2.24), 'clean3': ('8443ffe5', 'Good news: the dev never sold.', 0.08, 1.85),
      'funded': ('f846e52c', 'Before launching, he got funds from another wallet.', 0.08, 2.54), 'side': ('d7793761', 'The dev sold through a side wallet. Out.', 0.1, 2.65), 'burnall': ('9e722b90', 'He burned everything he kept.', 0.1, 1.16), 'hint': ('a6473e0a', 'Tap any bubble for the details.', 0.07, 1.54)}
# said over a gesture, for the lines that are only written: hash, words, second of the clip − second of the recording, the part that is used
VG = {'evening': ('5c793f73', 'Good evening, and welcome.', .42, (.04, 1.32)), 'names': ('42301682', "Names can be faked. Addresses can't.", .28, (.06, 2.10)), 'list': ('23b540f6', 'Only clean devs make the NEXORA list.', .25, (.04, 1.88)), 'worth': ('d0891e29', 'Worth watching, not following yet.', .15, (1.17, 3.06))}
N3 = lambda t: (t, *HEAD)
def clip(d, seed, head=(), look=(), feel=(), **o): return dict(rig='W', a=0., b=d, seed=seed, still=o.pop('still', .25), idle=o.pop('idle', ('neutral', seed % 4)), head=[N3(0), *head, N3(d - .55), N3(d)], look=[(0, 0, 0), *look], feel=[(-5, BASE, .1), *[(f[0], {**BASE, **f[1]}, *f[2:]) for f in feel], (d - .95, {**{k: 0 for f in feel for k in f[1]}, **BASE}, .42)], **o)
def line(n, seed, mood, take, head=(), feel=(), **o): h, _, x, y = VO[n]; return clip(LEAD + y - x + TAIL, seed, head, o.pop('look', ()), feel, say=[(n, mood, take, .95)], breath=[-.35], **o)
SHOTS = {
    # she waits, and is never still
    'idle1': clip(4.0, 3, [(1.1, 1, -1, -4), (2.5, 3, -6, -1)], [(1.55, -7, -4), (2.05, 0, 0)], [(1.0, dict(smirk=.55), .5)], blink=[.85, 2.95], breath=[.25]),
    'idle2': clip(4.6, 5, [(.62, 1, 0, 0), (1.15, -1, 11, 4), (2.5, 0, 10, 3), (3.1, 2, -2, -1)], [(.55, -30, 6), (1.5, -35, 2), (2.62, 0, 0)], [(.6, dict(squint=.45, browR=.10), .4), (2.6, dict(browR=.65, smirk=.6), .3)], blink=[2.64], breath=[.15, 3.0]),
    'idle3': clip(3.7, 11, [(.9, 3, -1, 4), (1.9, 2, 0, 6), (2.7, 1, -3, 0)], [(2.3, 5, -3), (2.7, 0, 0)], [(.7, dict(smirk=.95, smile=.18, browR=.45, squint=.30), .45), (2.2, dict(smirk=.6), .4)], blink=[.62, 1.02], breath=[.9]),
    # she follows the game: on the desk to her left (the office, the phone) or to her right (the cases)
    'look_r': clip(3.6, 7, [(.70, 5, -14, -4), (1.6, 7, -18, -5), (2.5, 5, -13, -3)], [(.35, 27, -10), (1.05, 40, -15), (1.62, 31, -18), (2.15, 38, -11), (2.72, 0, 0)], [(.4, dict(squint=.42, browR=.12, smirk=.3), .3), (1.7, dict(browR=.75, squint=.3), .3)], blink=[.37, 2.74], breath=[.5]),
    'look_l': clip(3.6, 9, [(.70, 5, 10, 3), (1.6, 7, 14, 5), (2.5, 5, 9, 2)], [(.35, -27, -10), (1.05, -38, -15), (1.62, -29, -18), (2.15, -36, -11), (2.72, 0, 0)], [(.4, dict(squint=.42, browR=.12, smirk=.3), .3), (1.7, dict(browR=.75, squint=.3), .3)], blink=[.37, 2.74], breath=[.5]),
    # two fingers to the hat, and a wink
    'brim': clip(3.0, 13, [(.50, -1, -4, -1), (.98, 7, -1, 4), (1.45, 4, 0, 6), (2.1, 1, -2, 2)], [], [(.35, dict(smirk=.7, browR=.5), .3), (.95, dict(smirk=1.15, smile=.36, squint=.35, browR=.7, lid=.02), .28), (1.7, dict(smirk=.8, smile=.2, browR=.4), .35)], wink=(1.02, .24), breath=[-.1], still=.4, say=[('evening', 'happy:.55,contempt:.45', 1, .95)]),
    'loupe': clip(4.4, 17, [(.55, 0, -4, -3), (1.10, 4, -1, 3), (1.9, 5, 2, 5), (2.8, 4, -3, 2), (3.4, 1, -3, -1)], [(1.55, 9, -3), (2.15, -8, -2), (2.65, 0, 0)], [(.4, dict(browR=.6), .3), (1.0, dict(browR=1.25, open=.25, squint=0, lid=0, smirk=.55), .3), (3.0, dict(browR=.5, smirk=.8), .35)], blink=[.6, 2.63], breath=[.7], still=.45, say=[('worth', 'contempt:.6,happy:.4', 1, .95)]),
    'hush': clip(3.3, 19, [(.55, 2, -4, -3), (.98, 6, -2, 3), (1.7, 5, -1, 5), (2.3, 3, -3, 1)], [(.42, -13, 1), (.86, 0, 0)], [(.35, dict(squint=.4), .3), (.85, dict(browR=1.1, squint=.55, smirk=0, press=.55, lid=.10), .28), (2.0, dict(browR=.6, smirk=.75, press=0, smile=.1), .35)], blink=[.44], breath=[.3], still=.45),
    # no: small, slow, sure. Yes: once down, and half way again
    'no': clip(2.7, 23, [(.42, 4, -12, -2), (.82, 5, 8, 1), (1.22, 4, -11, -2), (1.62, 3, 4, 0)], [], [(.15, dict(squint=.45, frown=.18, smirk=.15, press=.25, lid=.14), .3), (1.45, dict(browR=1.0, smirk=.7, press=0, frown=0), .3)], blink=[.34, 1.72], breath=[-.3], say=[('names', 'neutral:.5,contempt:.5', 0, .95)]),
    'yes': clip(2.6, 29, [(.30, -2, -3, 0), (.68, 11, -2, 3), (1.05, 2, -1, 4), (1.40, 7, -2, 4), (1.75, 1, -2, 2)], [], [(.2, dict(smirk=.95, smile=.34, browR=.65, squint=.25), .32), (1.3, dict(smirk=1.05, smile=.24, squint=.35, browR=.35), .3)], blink=[.52], breath=[-.2], say=[('list', 'happy:.6,contempt:.4', 1, .95)]),
    'think': clip(4.0, 31, [(.60, -3, -10, -6), (1.5, -5, -13, -8), (2.6, -2, -6, -3), (3.0, 3, -2, 0)], [(.38, 26, 13), (1.25, 21, 16), (1.9, 32, 12), (2.78, 0, 0)], [(.4, dict(squint=.50, press=.30, smirk=.15, browR=.8), .35), (2.75, dict(smirk=.95, browR=.5, press=0, smile=.12), .3)], blink=[.40, 2.80], breath=[.3]),
    # the lines
    'clean1': line('clean1', 41, 'neutral:.6,contempt:.4', 0, [(.5, -1, -5, -4), (1.1, 4, 1, 2), (1.75, 3, -1, 5)], [(.2, dict(browR=.55), .3), (1.3, dict(browR=1.0, squint=.35, smirk=.6), .3)], nod=[(.62, 3.2), (1.45, 2.6), (1.85, 3.4)]),
    'clean2': line('clean2', 43, 'happy:.5,contempt:.5', 1, [(.45, 5, -2, 3), (1.1, 0, -6, -3), (2.0, 4, 0, 2)], [(.2, dict(smirk=.7, smile=.15), .3), (1.0, dict(browR=.8), .3)], nod=[(.50, 3.4), (1.55, 2.6), (2.25, 2.6)]),
    'clean3': line('clean3', 47, 'happy:.6,contempt:.4', 2, [(.45, -1, 0, 4), (1.2, 4, -4, 1)], [(.15, dict(smirk=.8, smile=.28, browR=.5), .3)], nod=[(.55, 3.4), (1.35, 3.0)]),
    'funded': line('funded', 53, 'neutral:.6,contempt:.4', 1, [(.55, 3, 6, 4), (1.4, 0, -3, -1), (2.2, 5, 1, 3)], [(.2, dict(squint=.45, browR=.2), .3), (1.6, dict(browR=.9, squint=.3), .3)], look=[(.5, -24, -4), (1.15, 0, 0)], nod=[(1.0, 2.6), (2.0, 3.0), (2.5, 2.4)]),
    'side': line('side', 59, 'neutral:.5,contempt:.5', 2, [(.5, 4, -1, -4), (1.3, 1, -7, -1), (2.35, 5, -2, 2)], [(.2, dict(frown=.15, squint=.4, browR=.1), .3), (2.0, dict(browR=.8, frown=0, squint=.5, smirk=.5), .3)], nod=[(.75, 3.0), (1.6, 2.4), (2.55, 5.0)]),
    'burnall': line('burnall', 61, 'neutral:.7,contempt:.3', 0, [(.5, -1, -2, 3), (1.1, 4, -4, 5)], [(.2, dict(browR=.75, squint=.2), .3)], nod=[(.65, 3.0), (1.2, 2.8)]),
    'hint': line('hint', 67, 'happy:.5,contempt:.5', 3, [(.5, 4, -10, -4), (1.2, 1, -2, 2)], [(.15, dict(smirk=.7, browR=.55, smile=.12), .3)], look=[(.45, 26, -10), (1.05, 0, 0)], nod=[(1.3, 2.8)])}
LEN = {k: S['b'] for k, S in SHOTS.items()}
VO_ = {**VG, **{n: (h, w, LEAD - x, (x, y)) for n, (h, w, x, y) in VO.items()}}


def score(k):
    """the clip as perform.py plays it, tied at both ends to the pose they share"""
    from perform import play, sm
    S = SHOTS[k]; o = play(S, VO_); n = play(dict(rig='W', a=0., b=1., seed=1, still=1., stare=True, head=[N3(-1)], look=[(0, 0, 0)], feel=[(-5, BASE, .1)], breath=[-9], idle=('neutral', 0)), VO_); N = len(o['dp']); t = np.arange(N) / 60; e = t[-1]; w = sm(t, 0, .34) * (1 - sm(t, e - .46, e - .05))
    for q, v in o.items(): z = {'br': 0, 'by': 0, 'bz': 0, 'bx': 0, 'talk': 0}.get(q, n[q][30]); k_ = w.reshape(-1, *[1] * (v.ndim - 1)); o[q] = (z + (v - z) * k_).astype(v.dtype)
    return o


def main(a):
    import json, face; from perform import frame, take; from face import Face, W, Image; cmd = a[0]; i, n = (int(a[-2]), int(a[-1])) if len(a) > 3 and a[-1].isdigit() else (0, 1); ks = [k for k in a[1:] if k in SHOTS] or list(SHOTS)
    if cmd == 'sound':
        from align import wav
        for q, (h, w, x, y) in VO.items(): v = np.abs(wav(h)); e = np.array([v[j:j + 160].max() for j in range(0, len(v), 160)]); m = np.where(e > .035 * e.max())[0]; print(q, h, round(m[0] / 100, 2), round((m[-1] + 1) / 100, 2), w)
    if cmd == 'takes': [take(VO_[q[0]][0], q[1], q[2]) for k in ks for q in SHOTS[k].get('say', [])]; [take('silence', *SHOTS[k]['idle']) for k in ks]
    if cmd == 'gen':
        L = Face('W'); J = [(k, f) for k in ks for f in range(1, int(round(LEN[k] * 60)) + 1, 2)][i::n]; o = {}
        for k, f in J:
            p = f'{W}/raw/{k}/{f:04d}.png'; os.makedirs(os.path.dirname(p), exist_ok=True)
            if os.path.exists(p): continue
            if k not in o: o = {k: score(k)}
            im = L.frame(frame(o[k], f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex':
        import builtins
        for k in ks[i::n]:
            N = int(round(LEN[k] * 60)) + 1; os.makedirs(f'{W}/tex/{k}', exist_ok=True); [open(f'{W}/tex/{k}/{f:04d}.jpg', 'ab').close() for f in range(0, N, 2)]                   # the even ones are never shown
            face.tex(k, 'W', N)
    if cmd == 'poses':
        for k in ks:                                       # the points of the even frames, half way between their neighbours: lash.py and the irises want all of them
            N = int(round(LEN[k] * 60)) + 1; p = lambda f: f'{W}/raw/{k}/{f:04d}.npy'
            for f in range(0, N, 2): q = [np.load(p(g)) for g in (f - 1, f + 1) if 0 < g < N]; np.save(p(f), sum(q) / len(q))
        face.poses({k: ('W', 0., score(k)) for k in SHOTS}, OUT)


if __name__ == '__main__': main(sys.argv[1:])
