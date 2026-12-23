"""The performance in THE REPEAT OFFENDER, third generation: the score that perform.py plays. What she looks at, what she feels, what she says; the body does the rest.
A hot swing at 144 to the minute: a beat is 5/12 s, a bar is 5/3 s, and every cut falls on a beat.
    python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses        (after gen: poses also writes where the pupils are, iris.json)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); BR = 5 / 3; b_ = lambda bar, beat=0: bar * BR + beat * BR / 4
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
WINK = b_(37, 3) - .155; PLUG = b_(38, 2); R0, R1, R2 = b_(17), b_(17, 1), b_(17, 2)
SHOTS = {
    # from the lever to us: she likes what she sees; and back to the lever, which is about to come down
    'r1': dict(rig='W', a=b_(4), b=b_(7), seed=2, say=[('stakes', 'happy:.5,contempt:.5', 0, .86)], idle=('neutral', 0), breath=[6.38, 8.74],
               head=[(6.667, 3, -11, 3), (6.92, 2, -10, 3), (7.42, -1, 2, -4), (8.30, 1, 5, 5), (9.06, -2, -3, 1), (9.92, 1, -6, -4), (10.70, -1, 3, 6), (11.14, 1, 2, 4), (11.667, 3, -11, 1)], nod=[(7.76, 2.0), (8.22, 3.0), (10.02, 2.2), (10.62, 3.2)],
               look=[(6.667, 25, -6), (6.98, 0, 0), (11.18, 27, -6)], feel=[(6.0, dict(smile=.08, smirk=.25), .2), (7.55, dict(browR=.75), .22), (8.10, dict(browR=.15, smirk=.65, squint=.40), .45), (9.10, dict(smirk=.30, squint=.1), .4), (9.86, dict(browL=.45, browR=.55), .2), (10.36, dict(browL=0, browR=.1, smirk=1.0, smile=.26, squint=.65, lid=.12), .45), (11.18, dict(browR=.9, lid=0), .22)], blink=[7.0, 8.80]),
    # three wheels stop, one after the other, and her eyes go with them; and then us
    'r2': dict(rig='T', a=b_(16), b=b_(19), seed=6, still=.35, say=[('back', 'happy:.5,contempt:.5', 1, 1.15)], idle=('neutral', 2), breath=[26.9, 29.02],
               head=[(26.667, 3, 3, -2), (27.7, 1, 1, 1), (R0 + .02, 0, 4, -1), (R1 + .02, 0, 0, 0), (R2 + .02, 1, -4, 1), (29.72, -3, 1, 5), (30.5, 1, -2, 3), (31.667, 2, 2, 5)], nod=[(29.98, 2.6)],
               look=[(26.667, 0, -3), (27.15, 4, -3), (27.5, -4, -2), (27.9, 4, -3), (R0 - .10, -9, -3), (R1 - .06, 0, -3), (R2 - .06, 9, -3), (29.40, 0, 0)], feel=[(26, dict(open=.3, lid=.06), .2), (27.4, dict(squint=.5, frown=.30, open=.15), .6), (R2 + .02, dict(squint=.1, frown=0, open=0), .2), (29.55, dict(browR=1.0, browL=.35), .2), (30.10, dict(browR=.35, browL=0, smirk=.95, smile=.24, squint=.55, lid=.10), .45)], blink=[27.45, 29.38, 31.1]),
    # the paper is in her hands: she reads, and then she tells
    'r3': dict(rig='W', a=b_(29), b=b_(32), seed=4, say=[('found', 'neutral:.6,contempt:.4', 2, .88)], idle=('neutral', 1), breath=[48.90, 51.2],
               head=[(48.333, 8, 5, -2), (49.0, 7, 5, -1), (49.44, -1, -1, 3), (50.15, 1, -4, -3), (50.95, -2, 3, 4), (51.8, 1, 1, 1), (52.34, 7, 5, 0), (53.333, 9, 6, -2)], nod=[(49.80, 2.2), (50.22, 3.2)],
               look=[(48.333, -13, -25), (48.52, -7, -25), (48.68, -1, -25), (48.84, -13, -28), (49.06, 0, 0), (52.10, -13, -25), (52.42, -7, -25), (52.66, -1, -25), (52.92, -13, -29), (53.14, -7, -29)],
               feel=[(48, dict(frown=.45, squint=.35), .2), (49.12, dict(frown=0, squint=0), .3), (49.86, dict(browR=.95, browL=.4), .22), (50.50, dict(browR=.3, browL=0, smirk=.75, squint=.4), .45), (51.3, dict(smirk=.95, smile=.14), .4), (52.10, dict(smirk=.45, smile=.04, squint=.3, browR=.55), .4)], blink=[49.04, 50.86, 52.12]),
    # the wink; and she pulls the plug
    'r4': dict(rig='T', a=b_(36), b=b_(39), seed=9, say=[('worth', 'contempt:.6,happy:.4', 1, .90)], idle=('neutral', 3), breath=[60.10, 63.5],
               head=[(60.0, 4, 8, -3), (60.44, 0, 2, 3), (61.05, -2, -3, 2), (61.72, 1, -5, -3), (62.36, -1, 2, 1), (WINK + .13, 5, -2, 8), (63.40, 2, 0, 6), (63.95, 0, 1, 4), (64.45, 2, -7, 2), (65.0, 3, -8, 1)], nod=[(60.98, 2.8), (61.92, 2.8)],
               look=[(60.0, -14, -12), (60.24, 0, 0), (64.02, 24, -9)], feel=[(59, dict(smirk=.2), .2), (60.84, dict(smirk=.55, squint=.3), .4), (61.55, dict(browR=1.0, lid=.10), .22), (62.10, dict(browR=.3, lid=.04, smirk=.7), .35), (WINK - .12, dict(smirk=1.15, squint=.35, browR=.7, smile=.36, lid=.02), .28), (63.5, dict(smile=.10, smirk=.7, browR=.2), .5)], blink=[60.26], wink=(WINK, .24))}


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
