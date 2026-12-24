"""The performance in THE NAMESAKES: the score that perform.py plays. What she looks at, what she feels, what she says; the body does the rest.
112.5 to the minute: a beat is .533 s (32 frames), a bar of four is 2.133 s, and every cut falls on a bar.
    python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses        (after gen: poses also writes where the pupils are, iris.json)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); BR = 128 / 60; b_ = lambda bar, beat=0: bar * BR + beat * BR / 4
# line: recording, its text, shift (second of the film - second of the recording), the part that is used
VO = {'fake': ('42301682', "Names can be faked. Addresses can't.", .50 - .10, (.085, 2.06)),
      'own': ('e68adb10', "Open a token and tap Trade. I copy the contract and open Altcoinist on Telegram, then you paste it there to buy. Always do your own research.", b_(26) + 1.70 - 7.527, (7.51, 8.80))}
OFF = {}
C0 = b_(26); KL, WINK = C0 + .98, b_(27, 2.5) - .10                              # the glass is in place; one eye shuts behind it
SHOTS = {
    # she is there from the first frame, and says it all in six words
    'n1': dict(rig='W', a=0., b=b_(2), seed=24, say=[('fake', 'contempt:.5,neutral:.5', 0, 1.0)], idle=('neutral', 1), breath=[.10, 2.62],
               head=[(-1, 7, -6, 3), (.10, 7, -6, 3), (.50, 1, -1, -2), (1.05, 2, 3, -4), (1.45, 5, 1, -1), (1.80, 0, -1, 3), (2.45, 1, 0, 2), (3.10, 3, 5, -2), (4.4, 3, 7, -3)], nod=[(1.06, 3.0), (1.82, 3.4), (2.18, 2.6)],
               look=[(-1, 9, -10), (.36, 0, 0), (2.92, -11, -3), (3.62, 0, 0)],
               feel=[(-1, dict(lid=.30, squint=.2), .1), (.36, dict(lid=.04, squint=.25), .25), (1.00, dict(browR=.75, sneer=.35, squint=.35), .25), (1.62, dict(browR=.15, sneer=0, frown=.35, squint=.5), .25), (2.55, dict(smirk=.95, frown=0, squint=.55, browR=.65), .45), (3.55, dict(smirk=.8, squint=.4, browR=.9), .3)], blink=[.33, 2.88]),
    # the glass at her eye: that is how one reads a name
    'n2': dict(rig='T', a=C0, b=b_(28), seed=25, say=[('own', 'happy:.5,contempt:.5', 1, .95)], idle=('neutral', 1), breath=[C0 + .95],
               head=[(C0, 4, 6, -4), (C0 + .60, 5, 2, -2), (KL + .10, 2, -1, 2), (C0 + 2.15, 3, 2, 3), (C0 + 2.75, 1, -2, 1), (WINK + .10, 4, 2, 6), (C0 + 4.4, 2, 0, 4)], nod=[(C0 + 1.86, 2.2), (C0 + 2.60, 2.8)],
               look=[(C0 - 1, 12, -12), (C0 + .52, 0, 0)], feel=[(C0 - 1, dict(lid=.10, squint=.2), .2), (KL - .10, dict(browR=1.0, squint=0, lid=0, open=.05), .30), (C0 + 1.62, dict(browR=.7, smirk=.4, squint=.15), .3), (WINK - .10, dict(smirk=1.1, smile=.32, browR=.7, squint=.25), .28), (C0 + 4.0, dict(smirk=.95, smile=.25, browR=.6, squint=.35), .3)], blink=[C0 + .50], wink=(WINK, .30))}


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
