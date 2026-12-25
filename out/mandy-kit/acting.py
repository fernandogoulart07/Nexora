"""The performance in THE PARTNER, third generation: the score that perform.py plays. What she looks at, what she feels, what she says; the body does the rest.
A slow waltz, 90 to the minute: a beat is 2/3 s, a bar of three is 2 s, and every cut falls on a bar.
    python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses        (after gen: poses also writes where the pupils are, iris.json)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); BR = 2.0; b_ = lambda bar, beat=0: bar * BR + beat * BR / 3
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'secret': ('313e41af', "I do. Every chord feels like it's telling a secret.", 8.62, (.74, 2.82)),
      'together': ('9a7a46c1', "Cabals is still in testing. It holds groups of wallets that seem to move together, organized as cases.", 27.40, (2.36, 4.36)),
      'danger': ('e7b9cb9d', "Yes, it makes me feel a little dangerous. In a friendly way.", 62.46, (.38, 3.42))}
# said while she is not in the picture
OFF = {'behind': ('dec13456', "This is the token ranking. Ring size is the Intelligence Score and ring segments are qualified wallets. Pick a token to see who stands behind it.", 39.46, (6.74, 8.84))}
F_ = b_(6, 1); WINK = b_(33, 1) - .155
# the screen test of the kit has its own clock: the magnifying glass (gestures.js, loupe) is in place at KL and stays KH seconds
VO['found'] = ('9af218b9', "Here's what I found. The details are on the screen.", 3.34, (0, 1.10)); KL, KH, KW = 1.15, 4.0, 4.78; HU, HH = 1.50, 1.50
SHOTS = {
    # she listens to the waltz with her eyes shut, and tells; then the sky lights up, and there was something at the window
    'r1': dict(rig='W', a=b_(4), b=b_(7), seed=3, say=[('secret', 'happy:.45,contempt:.55', 1, .92)], idle=('neutral', 1), breath=[8.72, F_ + .08],
               head=[(8.0, 6, -5, -5), (9.0, 1, 3, 4.5), (10.0, 2, -5, -4.5), (11.0, -1, 5, 4), (12.1, 2, -2, -1), (F_ + .10, 1, -2, 0), (F_ + .50, -4, -14, 2), (14.0, -3, -15, 1)], nod=[(9.72, 2.6), (10.62, 2.6), (11.12, 3.4)],
               look=[(8.0, 0, 0), (8.95, 0, 0), (F_ + .06, 27, 5), (F_ + .62, 22, 1)], feel=[(7.4, dict(lid=1, smile=.10), .2), (8.86, dict(lid=0), .30), (9.0, dict(smirk=.45, squint=.4), .5), (11.2, dict(smirk=.95, squint=.7, smile=.24, lid=.16), .5), (F_ + .06, dict(smirk=0, squint=0, smile=0, lid=0), .22), (F_ + .05, dict(browR=1.15, browL=.5, open=.9), .16), (F_ + .62, dict(browR=.5, browL=.1, open=.3, frown=.35), .5)], blink=[10.05, F_ + .30]),
    # what she sees is in her eyes: she does not move while she says it
    'r2': dict(rig='T', a=b_(14), b=b_(17), seed=8, still=.45, say=[('together', 'neutral:.7,contempt:.3', 0, 1.0)], idle=('neutral', 2), breath=[29.05, 32.2],
               head=[(28.0, 4, 3, -2), (29.2, 1, 1, 1), (30.4, 2, -1, 1), (31.6, 1, 1, -1), (32.8, 3, 2, 2), (34.0, 5, 3, 4)], nod=[(30.32, 2.2), (31.18, 2.2), (31.44, 2.8)], look=[(28.0, -4, 1), (28.55, 3, -1), (29.1, -1, 0), (29.6, 0, 0), (32.2, 0, 1)],
               feel=[(27, dict(lid=.10, open=.25), .2), (28.5, dict(open=.05), .5), (31.12, dict(browR=.9), .22), (31.9, dict(browR=.25, smirk=.35), .5), (32.7, dict(squint=1.0, lid=.24, frown=.55, browR=0), .7)], blink=[28.95, 31.95], stare=1),
    # she knows very well who is behind her
    'r3': dict(rig='T', a=b_(31), b=b_(34), seed=5, say=[('danger', 'happy:.5,contempt:.5', 2, .90)], idle=('neutral', 3), breath=[62.22, 65.98],
               head=[(62.0, 4, -7, -4), (62.9, 0, -2, 2), (63.7, -2, 4, -5), (64.6, 2, 6, -4), (65.35, 0, -3, 3), (WINK + .12, 5, 3, 8), (67.05, 2, 1, 6), (67.5, 1, -6, 4), (68.0, 2, -8, 3)], nod=[(63.10, 2.2), (63.86, 3.4), (65.32, 3.0)], look=[(62.0, 0, 0), (64.35, -13, -5), (64.98, 0, 0), (67.22, 27, 2)],
               feel=[(61, dict(smirk=.25, lid=.06), .2), (63.62, dict(browR=1.0, lid=.20), .24), (64.3, dict(browR=.2, smirk=.8, squint=.5, lid=.10), .4), (65.0, dict(smirk=.5), .3), (WINK - .12, dict(smirk=1.15, squint=.35, browR=.7, smile=.36, lid=.02), .28), (67.2, dict(browR=1.1, smirk=.8, squint=.6, smile=.22), .3)], blink=[62.62], wink=(WINK, .26)),
    # through the glass: she looks for it at her side, lifts it, one huge eye goes over the room, comes back to you, and winks
    'k1': dict(rig='T', a=0., b=6.6, seed=11, say=[('found', 'neutral:.6,contempt:.4', 2, .88)], idle=('neutral', 1), breath=[2.92, 5.55],
               head=[(0., 3, -4, -3), (.62, 7, -11, -4), (1.40, -2, 2, 4), (2.12, 1, 8, 3), (2.78, 1, -6, 1), (3.30, -1, 1, 3), (3.95, 3, -2, 1), (KW + .12, 5, 3, 8), (5.35, 2, 0, 5), (5.95, 1, -4, 3), (6.6, 2, -6, 2)], nod=[(3.58, 2.6), (4.06, 3.0)],
               look=[(0., 0, 0), (.28, 17, -17), (1.02, 0, 0), (1.80, -18, 3), (2.42, 17, -2), (3.02, 0, 0), (5.42, 15, -15), (5.98, 0, 0)],
               feel=[(-1., dict(smirk=.20, lid=.04), .2), (1.18, dict(browR=1.0, open=.55), .30), (2.95, dict(browR=.25, open=.10, squint=.45, smirk=.55), .35), (KW - .12, dict(smirk=1.15, squint=.35, browR=.7, smile=.36, lid=.02), .28), (5.45, dict(smile=.12, smirk=.75, browR=.35, squint=.2), .5)], blink=[.92, 5.86], wink=(KW, .28)),
    # nobody is listening? then a gloved finger on her lips (gestures.js, hush: it is there at HU and stays HH seconds)
    'k2': dict(rig='T', a=0., b=5.4, seed=17, still=.3, idle=('neutral', 2), breath=[.55, 3.55],
               head=[(0., 2, -9, -2), (.60, 1, -10, -2), (1.16, 3, 1, 3), (1.90, 4, 2, 4), (2.70, 5, 1, 5), (3.25, 3, 4, 7), (4.1, 1, -2, 4), (5.4, 1, -4, 3)], nod=[(2.30, 1.6)],
               look=[(0., 21, -1), (.70, 0, 0), (2.10, -9, 1), (2.42, 0, 0)],
               feel=[(-1., dict(squint=.35, frown=.35), .2), (.68, dict(squint=.15, frown=0, browR=.35), .4), (HU - .06, dict(browR=1.0, press=.35, squint=.35), .30), (3.05, dict(browR=.45, press=0, smirk=1.0, squint=.6, smile=.22), .45)], blink=[.68, 4.05])}


def main(a):
    import numpy as np, face; from perform import play, frame, take; from face import Face, W, Image; cmd, s = a[0], (a + [''])[1]; i, n = (int(a[2]), int(a[3])) if len(a) > 3 else (0, 1); P = lambda k: play(SHOTS[k], VO); N = lambda k: int(round((SHOTS[k]['b'] - SHOTS[k]['a']) * 60)) + 1
    if cmd == 'takes': [take(VO[q[0]][0], q[1], q[2]) for S in SHOTS.values() for q in S.get('say', [])]; [take('silence', *S.get('idle', ('neutral', 0))) for S in SHOTS.values()]
    if cmd == 'gen':
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); L = Face(SHOTS[s]['rig']); o = P(s)
        for f in range(N(s))[i::n]:
            p = f'{W}/raw/{s}/{f:04d}.png'
            if not os.path.exists(p): im = L.frame(frame(o, f)); np.save(p[:-4] + '.npy', L.pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
    if cmd == 'tex': face.tex(s, SHOTS[s]['rig'], N(s), i, n)
    if cmd == 'poses': face.poses({k: (SHOTS[k]['rig'], SHOTS[k]['a'], P(k)) for k in SHOTS if not s or k in s.split(',')}, D)


if __name__ == '__main__': main(sys.argv[1:])
