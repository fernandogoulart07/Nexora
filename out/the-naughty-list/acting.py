"""The performance in THE NAUGHTY LIST: the score that perform.py plays. What she looks at, what she feels, what she says; the body does the rest.
120 to the minute, swung: a beat is half a second, a bar is 2 s, and every cut falls on a bar.
    python3 acting.py takes · gen SHOT [i n] · tex SHOT [i n] · poses        (after gen: poses also writes where the pupils are, iris.json)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); BR = 2.0; b_ = lambda bar, beat=0: bar * BR + beat * BR / 4
# line: recording, its text, shift (second of the film − second of the recording), the part that is used
VO = {'evening': ('5c793f73', "Good evening, and welcome. Curious where the smart money is sitting today? Just ask.", 8.28, (.04, 1.34)),
      'names': ('42301682', "Names can be faked. Addresses can't.", 31.40, (.06, 1.00)),
      'clean': ('23b540f6', "Only clean devs make the NEXORA list.", 42.46, (.04, 1.90))}
# said while she is not in the picture
OFF = {'asleep': ('0015474a', "Late night grind. When everyone's asleep and you're still building.", 1.10, (1.72, 2.86)),
       'there': ('ae2de789', "There you are. Pick up where we left off, or ask me something new.", 22.02, (.06, .62)),
       'smile': ('dcf7e5f4', "Arms crossed, head nod, little bounce. Don't smile. Okay, smile.", 34.36, (2.18, 4.62))}
JING, WINK = 6.90, 44.98
SHOTS = {
    # a small bell somewhere in the dark: the eyes go there first. Then she has a guest to greet, and a list to read
    's1': dict(rig='W', a=b_(3), b=b_(6), seed=23, say=[('evening', 'happy:.55,contempt:.45', 1, .95)], idle=('neutral', 1), breath=[7.72, 10.2],
               head=[(6.0, 6, 3, -4), (6.6, 4, 3, -3), (JING + .16, 0, 13, 2), (7.75, 1, 14, 3), (8.22, 1, 1, 4), (8.8, -1, -3, -3), (9.45, 3, 2, 3), (10.1, 1, -2, 2), (10.62, 9, -7, -3), (11.3, 11, -9, -4), (12.0, 10, -8, -3)], nod=[(8.62, 2.6), (9.36, 3.2)],
               look=[(6.0, -4, -9), (6.45, 0, 0), (JING, -27, 2), (8.02, 0, 0), (10.36, 14, -17), (11.2, 9, -17), (11.62, 16, -17)],
               feel=[(5, dict(lid=.10, smirk=.10), .2), (JING, dict(browR=1.0, open=.45, browL=.4, lid=0), .18), (7.5, dict(browR=.35, squint=.55, open=.10, browL=0, smirk=.45), .4), (8.16, dict(smirk=.75, squint=.30, browR=.20, smile=.20), .4), (9.8, dict(smirk=1.05, smile=.26, squint=.45, browR=.55), .35), (10.5, dict(browR=.9, smirk=.7, squint=.35), .4)], blink=[6.42, 8.04, 10.38]),
    # Santa has very long teeth. She has seen better disguises
    's2': dict(rig='T', a=30.75, b=33.0, seed=31, still=.35, say=[('names', 'neutral:.5,contempt:.5', 0, .95)], idle=('neutral', 2), breath=[30.9],
               head=[(30.75, 1, 8, -2), (31.35, 0, 5, 2), (31.95, 3, 2, 5), (32.6, 2, 5, 7), (33.0, 2, 6, 7)], nod=[(31.72, 2.0), (32.20, 3.4)], look=[(30.75, -17, 2), (31.42, -15, 1), (32.36, 0, 0)],
               feel=[(30, dict(squint=.75, frown=.25, lid=.10), .2), (31.5, dict(browR=1.15, frown=0, squint=.4), .25), (32.3, dict(smirk=1.0, browR=.95, squint=.5, smile=.15), .3)], blink=[32.42]),
    # who gets a present. And a wink for whoever is watching
    's3': dict(rig='T', a=b_(21), b=b_(23), seed=9, say=[('clean', 'happy:.6,contempt:.4', 1, .92)], idle=('neutral', 3), breath=[42.02, 45.4],
               head=[(42.0, 3, -7, -3), (42.6, 1, -3, 2), (43.2, 0, 3, -4), (43.75, 3, 4, -2), (44.3, 1, -1, 3), (WINK + .12, 5, 3, 8), (45.5, 2, 0, 6), (46.0, 1, -3, 4)], nod=[(42.86, 3.0), (43.12, 2.2), (44.10, 3.0)], look=[(42.0, 12, -10), (42.36, 0, 0), (43.60, -9, -3), (44.02, 0, 0)],
               feel=[(41, dict(smirk=.30, lid=.05), .2), (42.8, dict(browR=.55, smirk=.55), .25), (43.5, dict(browR=1.0, smirk=.6, squint=.3), .25), (44.35, dict(browR=.3, smirk=.8, smile=.2), .3), (WINK - .12, dict(smirk=1.15, squint=.35, browR=.7, smile=.40, lid=.02), .28), (45.45, dict(smile=.34, smirk=.9, browR=.5, squint=.35), .4)], blink=[42.38, 43.62], wink=(WINK, .28))}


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
