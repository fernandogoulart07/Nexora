"""Mandy's two new shots for THE FALL (case 012, 25/12/2026), played by the kit (../mandy-kit, branch claude/stoic-ramanujan-l9nbma), in the black overcoat.
    KIT=…/out/mandy-kit python3 faces.py takes · gen [i n] · tex [i n] · poses        (then: python3 $KIT/lash.py)
30 pictures a second: only the odd frames of the 60 are made. The lines are recorded ones of the site and of the kit (bd10 = bordoes/en/10, copied next to the voices as assets/vo/en/bd10.bt1.mp3)."""
import os, sys
import numpy as np
sys.path[:0] = [os.environ.get('KIT', '')]; OUT, W = os.environ.get('SITE_OV', ''), os.environ.get('NXV_WORK', '')
BASE = dict(smirk=.42, browR=.28, squint=.14, lid=.07); f_ = lambda F: [(-5, {**BASE, **F[0][1]}, .1), *[(t, {**BASE, **q}, s) for t, q, s in F[1:]]]
VO = {'again': ('bd10', 'Good to see you again, detective.', .30, (.02, 1.20)), 'names': ('42301682', "Names can be faked. Addresses can't.", .20, (.08, 2.08))}
SHOTS = {
    # she looks up at the first note, says it, and two fingers go to the hat at 1.60
    'hello': dict(rig='W', a=0., b=3.4, seed=411, still=.35, idle=('neutral', 1), stare=True, breath=[-.35, 2.3], say=[('again', 'happy:.6,contempt:.4', 1, .95)],
                  head=[(0, 9, -4, -5), (.26, -1.5, -3, 1), (.75, 2, -7, -3), (1.12, 1, 1, 3), (1.60, 6, -1, 4), (2.05, 1, -4, -1), (2.7, 2, -2, 2), (3.4, 1.5, -3, 1)],
                  look=[(0, 0, -11), (.12, 0, 0)], nod=[(.62, 1.8), (1.18, 2.2)],
                  feel=f_([(0, dict(lid=.35, squint=.3)), (.15, dict(lid=0, browR=.75, smirk=.6, squint=.22), .2), (1.35, dict(smirk=1.05, smile=.24, squint=.34, browR=.9), .3), (2.5, dict(smirk=.8, browR=.5, smile=.10), .4)]), wink=(1.86, .16)),
    # the finger says no while she says it; at 'addresses' the hand goes and one eyebrow stays up
    'names': dict(rig='W', a=0., b=3.6, seed=419, still=.35, idle=('neutral', 2), stare=True, breath=[-.4, 2.6], say=[('names', 'neutral:.5,contempt:.5', 0, .97)],
                  head=[(0, 5, 5, 2), (.34, 3, -9, -3), (.72, 5, 6, 2), (1.12, 4, -5, -2), (1.50, 0, -2, 1), (1.98, 6, -1, 3), (2.5, 1, -4, -1), (3.6, 1.5, -2, 1)],
                  look=[(0, 0, 0)], nod=[(1.92, 3.0)],
                  feel=f_([(0, dict(squint=.45, frown=.22, lid=.10)), (1.38, dict(frown=0, browR=1.05, browL=.25, squint=.12, lid=0, smirk=.5), .22), (2.35, dict(smirk=1.1, smile=.12, squint=.34, browR=.9), .3)]), blink=[1.30, 2.9])}
LEN = {k: s['b'] for k, s in SHOTS.items()}


def main(a):
    import face; from perform import play, frame, take; from face import Face, Image
    cmd, (i, n) = a[0], (int(a[1]), int(a[2])) if len(a) > 2 else (0, 1); ks = [k for k in SHOTS if os.environ.get('ONLY', k) == k]
    if cmd == 'takes': [take('silence', *SHOTS[k]['idle']) for k in ks]; [take(VO[q[0]][0], q[1], q[2]) for k in ks for q in SHOTS[k]['say']]
    if cmd == 'gen':
        L = Face('W'); o = {}
        for k, f in [(k, f) for k in ks for f in range(1, int(round(LEN[k] * 60)) + 1, 2)][i::n]:
            p = f'{W}/raw/{k}/{f:04d}.png'; os.makedirs(os.path.dirname(p), exist_ok=True)
            if os.path.exists(p): continue
            if k not in o: o = {k: play(SHOTS[k], VO)}
            im = L.frame(frame(o[k], f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex':
        for k in ks: N = int(round(LEN[k] * 60)) + 1; os.makedirs(f'{W}/tex/{k}', exist_ok=True); [open(f'{W}/tex/{k}/{f:04d}.jpg', 'ab').close() for f in range(0, N, 2)]; face.tex(k, 'W', N, i, n)
    if cmd == 'poses':
        for k in ks:
            N = int(round(LEN[k] * 60)) + 1; p = lambda f: f'{W}/raw/{k}/{f:04d}.npy'
            for f in range(0, N, 2): q = [np.load(p(g)) for g in (f - 1, f + 1) if 0 < g < N]; np.save(p(f), sum(q) / len(q))
        face.poses({k: ('W', 0., play(SHOTS[k], VO)) for k in SHOTS}, OUT)


if __name__ == '__main__': main(sys.argv[1:])
