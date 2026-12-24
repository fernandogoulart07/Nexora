"""The performance in THE FASTEST HAND: the score that perform.py plays. What she looks at, what she feels, what she says; the body does the rest.
A duel in a saloon, 120 to the minute: a beat is .5 s, a bar of four is 2 s, and every cut falls on a bar.
    python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses        (after gen: poses also writes where the pupils are, iris.json)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); BR = 2.0; b_ = lambda bar, beat=0: bar * BR + beat * BR / 4
# line: recording, its text, shift (second of the film - second of the recording), the part that is used
VO = {'early': ('01b48455', "Forty two. Or finding a good token early. Probably both.", .80 - 1.385, (1.37, 2.508)),
      'slow': ('c8d0d1dc', "Downtempo. Slow down a little.", b_(28) + .52 - .83, (.81, 1.62)),
      'rush': ('05351125', "House station rules: no rush. Rock side to side, nice and easy.", b_(34) + .50 - 1.147, (1.13, 1.529))}
# said while she is not in the picture
OFF = {'moves': ('28005465', "Robot mode: small, sharp moves, exactly on the beat. Precision is the dance.", b_(9) + .16 - 1.081, (1.065, 3.384)),
       'numbers': ('ab2d37f4', "Take a look at this wallet's numbers on the screen.", b_(21) + .34 - .081, (.066, 2.218))}
KNOCK, WINK = b_(1, 2), b_(35, 1) - .155                                         # somebody drums on the table; two fingers on the brim
D0, C0, E0 = b_(25), b_(28), b_(34)
SHOTS = {
    # she is there from the first frame, with the oldest wish of all; then something knocks on the table
    'h1': dict(rig='W', a=0., b=b_(2), seed=14, say=[('early', 'happy:.6,contempt:.4', 1, .95)], idle=('neutral', 1), breath=[.30, KNOCK + .12],
               head=[(-1, 6, 7, -4), (.10, 6, 7, -4), (.72, 1, 1, 2), (1.30, 0, -3, 4), (1.75, 3, 1, -1), (2.40, 2, 3, -2), (KNOCK + .06, 2, 3, -2), (KNOCK + .55, 3, -12, 2), (4.2, 4, -14, 3)], nod=[(1.34, 2.6), (1.62, 2.8)],
               look=[(-1, 6, 14), (.46, 0, 0), (2.30, -5, 5), (KNOCK - .10, -5, 5), (KNOCK + .12, 20, -6), (KNOCK + .62, 24, -9)],
               feel=[(-1, dict(lid=.38, smirk=.30, smile=.15), .1), (.44, dict(lid=.02, squint=.25, smile=.25), .3), (1.45, dict(smirk=.95, squint=.5, smile=.30, browR=.55), .4), (2.35, dict(smirk=.45, smile=.05, browR=.2, squint=.25), .4), (KNOCK + .08, dict(browR=.95, browL=.5, smirk=0, squint=0, open=.35), .18), (KNOCK + .60, dict(browR=.8, browL=0, open=.05, squint=.65, frown=.3), .35)], blink=[.42, KNOCK + .02]),
    # the duel: she does not blink
    'h2': dict(rig='T', a=D0, b=b_(26), seed=19, still=.35, idle=('neutral', 2), breath=[D0 + .2],
               head=[(D0, 5, 1, 0), (D0 + 1.0, 6, 0, 1), (D0 + 2.0, 7, -1, 2)], look=[(D0 - 1, -4, -2), (D0 + .55, 0, 0), (D0 + 1.45, 3, -1)],
               feel=[(D0 - 1, dict(squint=.35, frown=.35), .2), (D0 + .60, dict(squint=1.0, frown=.75, lid=.16), .5), (D0 + 1.45, dict(squint=.9, frown=.55, browR=.35, lid=.18), .3)], blink=[], stare=1),
    # she did not move. And why
    'h3': dict(rig='T', a=C0, b=b_(30), seed=16, say=[('slow', 'contempt:.55,neutral:.45', 0, 1.0)], idle=('neutral', 3), breath=[C0 + .16, C0 + 2.0],
               head=[(C0, 6, -5, 3), (C0 + .50, 1, 1, -2), (C0 + 1.05, 2, 3, -4), (C0 + 1.50, 1, 0, -2), (C0 + 2.30, 2, 4, 1), (C0 + 2.62, 2, -4, 2), (C0 + 2.94, 2, 3, 1), (C0 + 3.30, 3, -1, 4), (C0 + 4.1, 4, -3, 5)], nod=[(C0 + .82, 2.6), (C0 + 1.12, 2.2)],
               look=[(C0 - 1, 11, -13), (C0 + .34, 0, 0), (C0 + 1.70, 14, -9), (C0 + 2.24, 0, 0)],
               feel=[(C0 - 1, dict(lid=.25, squint=.3), .2), (C0 + .36, dict(lid=.05, squint=.35, browR=.5), .3), (C0 + 1.25, dict(smirk=.95, squint=.55, browR=.75), .4), (C0 + 2.25, dict(smirk=.35, press=.5, browR=.9, frown=.15, squint=.4), .35), (C0 + 3.2, dict(smirk=.8, press=.35, browR=.6, squint=.55), .45)], blink=[C0 + .30, C0 + 2.20]),
    # no rush. Two fingers on the brim
    'h4': dict(rig='T', a=E0, b=b_(36), seed=15, say=[('rush', 'happy:.6,contempt:.4', 1, .95)], idle=('neutral', 1), breath=[E0 + .08, WINK - .8],
               head=[(E0, 5, 7, -4), (E0 + .48, 0, 1, 3), (E0 + 1.10, 1, -3, -2), (E0 + 1.75, 2, 2, 2), (WINK + .12, 6, 3, 8), (WINK + .75, 2, 1, 5), (E0 + 4.1, 1, -3, 3)], nod=[(E0 + .62, 3.0), (E0 + 1.02, 2.0)],
               look=[(E0 - 1, -12, -7), (E0 + .26, 0, 0)], feel=[(E0 - 1, dict(smirk=.2, lid=.10), .2), (E0 + .45, dict(browR=.6, smile=.2), .25), (E0 + 1.0, dict(browR=.25, smirk=.7, squint=.4, smile=.15), .4), (WINK - .12, dict(smirk=1.15, squint=.35, browR=.7, smile=.36, lid=.02), .28), (WINK + .70, dict(browR=.5, smirk=.95, squint=.5, smile=.28), .4)], blink=[E0 + .24], wink=(WINK, .28))}


def main(a):
    import numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd, s = a[0], (a + [''])[1]; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1); P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for S in SHOTS.values() for q in S.get('say', [])]; [take('silence', *S.get('idle', ('neutral', 0))) for S in SHOTS.values()]
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = Face(SHOTS[s]['rig']); o = P(s)
        for f in range(N(s))[i::n]:
            p = f'{W}/raw/{s}/{f:04d}.png'
            if not os.path.exists(p): im = L.frame(frame(o, f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'half':                                                                 # every second frame, and every one while a lid moves; tex() moves the others along the motion between their neighbours
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); o = P(s); n = N(s); d = np.maximum(np.abs(np.diff(o['kl'], prepend=o['kl'][0])), np.abs(np.diff(o['kr'], prepend=o['kr'][0]))); Q = [f for f in range(n) if f % 2 == 0 or f == n - 1 or d[max(0, f - 1):f + 2].max() > .035]; Q = [f for f in Q if not os.path.exists(f'{W}/raw/{s}/{f:04d}.png')]; print(s, n, 'frames,', len(Q), 'to make', flush=True)
        L = Face(SHOTS[s]['rig'])
        for f in Q: p = f'{W}/raw/{s}/{f:04d}.png'; im = L.frame(frame(o, f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'fill':                                                                 # the points of the face in the frames between
        n = N(s); H_ = [f for f in range(n) if os.path.exists(f'{W}/raw/{s}/{f:04d}.png')]; A = np.stack([np.load(f'{W}/raw/{s}/{f:04d}.npy') for f in H_]); B = np.stack([np.interp(np.arange(n), H_, A[:, i, j]) for i in range(A.shape[1]) for j in (0, 1)], 1).reshape(n, -1, 2)
        for f in set(range(n)) - set(H_): np.save(f'{W}/raw/{s}/{f:04d}.npy', B[f].astype(np.float32))
    if cmd == 'tex': face.tex(s, SHOTS[s]['rig'], N(s), i, n)
    if cmd == 'poses': face.poses({k: (SHOTS[k]['rig'], SHOTS[k]['a'], P(k)) for k in SHOTS if not s or k in s.split(',')}, D)


if __name__ == '__main__': main(sys.argv[1:])
