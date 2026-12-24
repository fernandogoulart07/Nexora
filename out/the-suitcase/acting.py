"""The performance in THE SUITCASE: the score that perform.py plays. What she looks at, what she feels, what she says; the body does the rest.
A walking bass, 100 to the minute: a beat is .6 s, a bar of four is 2.4 s, and every cut falls on a bar.
    python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses        (after gen: poses also writes where the pupils are, iris.json)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); BR = 2.4; b_ = lambda bar, beat=0: bar * BR + beat * BR / 4
# line: recording, its text, shift (second of the film - second of the recording), the part that is used
VO = {'midnight': ('39fba22b', "Lounge jazz is jazz with the volume down: a walking bass line, brushes on the snare, seventh chords and a lot of swing. It sounds like a hotel bar at midnight.", .92 - 7.86, (7.84, 9.46)),
      'flags': ('5961943d', "Why did the smart wallet break up with the meme coin? Too many red flags and not enough liquidity.", b_(24) + .86 - 3.60, (3.58, 5.64)),
      'check': ('21924cc9', "Always check a token yourself before anything. Its profile shows liquidity and risk, and the buttons under my answers open it on DexScreener.", b_(27) + .62, (0, 2.27))}
# said while she is not in the picture
OFF = {'steps': ('7dbf2cd4', "A walking bass in jazz plays one note on every beat, like footsteps. That's where the name comes from.", b_(3, 2) - 1.64, (1.62, 3.55)),
       'pool': ('03f93118', "Liquidity is how much money sits in a token's pool. With little of it, a sale can move the price a lot. Each token profile shows its liquidity.", b_(6, 1), (0, 2.60))}
WALK, WINK = b_(1, 1), b_(28, 2) - .155                                          # the shadow with the suitcase crosses her face; two fingers on the brim
F0, C0, E0 = b_(24), b_(27), b_(17)
HOPS = [(-20, 5), (14, -3), (-9, 7), (20, 3), (3, -6), (-16, -2), (11, 6), (0, 1)]         # the windows she follows, one every half beat
SHOTS = {
    # she is there from the first frame, listening; a line; and somebody goes by with a suitcase
    's1': dict(rig='W', a=0., b=b_(2), seed=4, say=[('midnight', 'happy:.45,contempt:.55', 1, .95)], idle=('neutral', 1), breath=[.34, WALK + .10],
               head=[(-1, 8, 5, -3), (.10, 8, 5, -3), (.80, 1, 0, 3), (1.45, 2, -3, 4), (2.10, 0, 2, 1), (2.62, 2, 0, 0), (WALK, 1, 9, -1), (WALK + .55, 1, 2, 0), (WALK + 1.15, -1, -12, 2), (4.8, 0, -15, 3)], nod=[(1.66, 2.4), (2.10, 3.0)],
               look=[(-1, 0, 0), (2.70, -9, 1), (WALK - .10, -23, 0), (WALK + .22, -12, 0), (WALK + .48, 0, 0), (WALK + .74, 13, 0), (WALK + 1.02, 24, 1), (4.45, 20, -7)],
               feel=[(-1, dict(lid=.42, smirk=.30), .1), (.30, dict(lid=.04, squint=.25), .35), (1.40, dict(smirk=.85, squint=.5, smile=.22, browR=.35), .45), (2.62, dict(smirk=.15, smile=0, browR=.9, browL=.35, squint=0), .24), (WALK + .30, dict(open=.45), .3), (WALK + 1.0, dict(browR=.95, browL=0, open=.10, squint=.55, smirk=.60), .4)], blink=[.22, 2.64]),
    # a hotel at night in her eyes: one window is lit, never two, and she follows it
    's2': dict(rig='T', a=E0, b=b_(18), seed=9, still=.5, idle=('neutral', 2), breath=[E0 + .3],
               head=[(E0, 3, 2, 2), (E0 + 1.2, 2, -2, 1), (E0 + 2.4, 4, 1, 3)], look=[(E0 - 1, *HOPS[-1])] + [(E0 + .30 * i + .06, *HOPS[i]) for i in range(8)],
               feel=[(E0 - 1, dict(lid=.05, squint=.35, frown=.2), .2), (E0 + 1.3, dict(squint=.85, frown=.55, lid=.12), .6), (E0 + 2.05, dict(browR=.8, frown=0, smirk=.5), .3)], blink=[], stare=1),
    # the verdict, dry
    's3': dict(rig='T', a=F0, b=b_(26), seed=6, say=[('flags', 'contempt:.6,neutral:.4', 0, 1.0)], idle=('neutral', 3), breath=[F0 + .30, F0 + 3.3],
               head=[(F0, 7, 6, -4), (F0 + .75, 1, 1, 3), (F0 + 1.55, 0, 4, 5), (F0 + 2.05, 2, -3, -3), (F0 + 2.75, 3, -1, -4), (F0 + 3.30, 1, 0, 1), (F0 + 4.8, 3, 7, -3)], nod=[(F0 + 1.42, 3.0), (F0 + 2.10, 3.4)],
               look=[(F0 - 1, -10, -15), (F0 + .42, 0, 0), (F0 + 3.70, -20, -9), (F0 + 4.34, -20, -9)],
               feel=[(F0 - 1, dict(lid=.25), .2), (F0 + .44, dict(lid=.05, squint=.2), .3), (F0 + 1.15, dict(browR=.85, squint=.3), .25), (F0 + 2.0, dict(browR=.25, frown=.35, press=.2), .3), (F0 + 2.95, dict(press=.55, smirk=.9, frown=0, squint=.6, browR=.7), .45)], blink=[F0 + .40, F0 + 3.72]),
    # and what she always says. Two fingers on the brim
    's4': dict(rig='T', a=C0, b=b_(29), seed=5, say=[('check', 'happy:.5,contempt:.5', 1, .95)], idle=('neutral', 1), breath=[C0 + .05, WINK - .7],
               head=[(C0, 4, -6, -3), (C0 + .60, 0, -1, 3), (C0 + 1.40, -1, 4, -3), (C0 + 2.10, 2, -3, 2), (C0 + 2.75, 0, 1, 4), (WINK + .12, 6, 3, 8), (WINK + .75, 2, 1, 5), (C0 + 4.8, 1, -3, 3)], nod=[(C0 + 1.05, 3.2), (C0 + 1.72, 2.8), (C0 + 2.64, 3.0)],
               look=[(C0 - 1, 12, -6), (C0 + .22, 0, 0)], feel=[(C0 - 1, dict(smirk=.2, lid=.05), .2), (C0 + .95, dict(browR=.7), .25), (C0 + 1.6, dict(browR=.2, smirk=.6, squint=.35), .4), (WINK - .12, dict(smirk=1.15, squint=.35, browR=.7, smile=.36, lid=.02), .28), (WINK + .75, dict(browR=.5, smirk=.9, squint=.5, smile=.26), .4)], blink=[C0 + .20], wink=(WINK, .28))}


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
