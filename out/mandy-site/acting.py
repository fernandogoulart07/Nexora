"""What Mandy does in the office of MANDY FILES (the page), played by ../mandy-kit/perform.py. Every clip leaves from one and the same pose and comes back to it, without speed: any of them can follow any other.
    python3 acting.py takes · gen CLIP… [i n] · tex CLIP… [i n] · poses        (then: python3 ../mandy-kit/lash.py)   · head: down, towards the LEFT of the picture, tilt · look: right of the picture, up     30 pictures a second: only the odd frames of the 60 are made"""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, '..', 'mandy-kit'); sys.path[:0] = [D, K]
import numpy as np
OUT = os.environ.get('SITE_OV', D)                       # poses.json, iris.json, lash.*: made again by every run, not kept
BASE = dict(smirk=.42, browR=.28, squint=.14, lid=.07); HEAD = (1.5, -3.0, -2.5)            # (a step of `feel` starts from BASE: what has to last is written again in the next one) the pose they share: a level look, a trace of a smile, one brow a little higher
LEAD, TAIL = .34, .62                                     # a line: before the first sound, after the last
# the lines of this page that are already recorded: hash, words, first and last sound in the file (acting.py sound prints them)
VO = {'clean1': ('d54c0ecc', 'The dev never sold. Not one cent.', 0.09, 2.03), 'clean2': ('a2739a13', 'Clean: this dev never sold a single token.', 0.06, 2.24), 'clean3': ('8443ffe5', 'Good news: the dev never sold.', 0.08, 1.85),
      'funded': ('f846e52c', 'Before launching, he got funds from another wallet.', 0.08, 2.54), 'side': ('d7793761', 'The dev sold through a side wallet. Out.', 0.1, 2.65), 'burnall': ('9e722b90', 'He burned everything he kept.', 0.1, 1.16), 'hint': ('a6473e0a', 'Tap any bubble for the details.', 0.07, 1.54)}
# said over a gesture, for the lines that are only written: hash, words, second of the clip − second of the recording, the part that is used
VG = {'evening': ('5c793f73', 'Good evening, and welcome.', .42, (.04, 1.32)), 'names': ('42301682', "Names can be faked. Addresses can't.", .28, (.06, 2.10)), 'list': ('23b540f6', 'Only clean devs make the NEXORA list.', .25, (.04, 1.88)), 'worth': ('d0891e29', 'Worth watching, not following yet.', .15, (1.17, 3.06)),
      'pick': ('6ac6b840', 'Good pick!', .92, (.04, .68)), 'taste': ('e6b42f35', 'Great taste.', .92, (0, .74)), 'nice': ('bc963ec8', 'Nice. Keep them coming.', .95, (.02, 1.08)), 'goodone': ('42b4a5f7', "Oh, that's a good one.", .72, (0, 1.05)),
      'still': ('edd1a98f', "I'm still here. What should we look at next?", 4.62, (.02, 1.95)), 'screen': ('9f886e7a', 'Done. Take a look at the screen.', .32, (.60, 1.60)), 'found': ('9af218b9', "Here's what I found. The details are on the screen.", 2.22, (.06, 1.02)),
      'secret': ('313e41af', "I do. Every chord feels like it's telling a secret.", -.62, (1.90, 2.82)), 'laughed': ('2ea80a59', 'Glad I made you laugh. Want another joke, or a look at the wallets?', 1.62, (.05, .95))}
import said; VO.update(said.VO)
N3 = lambda t: (t, *HEAD)
HA = dict(smile=.62, smirk=1.0, squint=.85, lid=.30, browR=.55)          # laughing
def clip(d, seed, head=(), look=(), feel=(), **o): return dict(rig='W', mum=1, a=0., b=d, seed=seed, still=o.pop('still', .25), idle=o.pop('idle', ('neutral', seed % 4)), head=[N3(0), *head, N3(d - .55), N3(d)], look=[(0, 0, 0), *look], feel=[(-5, BASE, .1), *[(f[0], {**BASE, **f[1]}, *f[2:]) for f in feel], (d - .95, {**{k: 0 for f in feel for k in f[1]}, **BASE}, .42)], **o)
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
    # ---- 25/12/2026, the owner: "ela tem poucas animacoes, precisamos deixar ela mais completa". The hands and what they hold are in office.js, with the same instants
    # a gloved finger towards the board
    'point_r': clip(3.4, 71, [(.55, 1, -4, -2), (1.02, 4, -13, -5), (1.9, 2, -9, -2), (2.5, 1, -2, 0)], [(.42, 30, -7), (1.42, 0, 0)], [(.35, dict(browR=.75, smirk=.7), .3), (1.45, dict(smirk=.95, smile=.12, squint=.3), .3)], blink=[.44], breath=[.05], say=[('screen', 'happy:.5,contempt:.5', 1, .95)]),
    'point_l': clip(3.4, 73, [(.55, 1, 3, 1), (1.02, 4, 10, 4), (1.9, 2, 5, 1), (2.5, 1, -2, 0)], [(.42, -30, -7), (1.42, 0, 0)], [(.35, dict(browR=.75, smirk=.7), .3), (1.45, dict(smirk=.95, smile=.12, squint=.3), .3)], blink=[.44], breath=[.05], say=[('screen', 'happy:.5,contempt:.5', 2, .95)]),
    # a coin goes up at 1.0 and comes back at 1.92; her eyes go with it
    'coin': clip(4.0, 79, [(.62, 5, -8, -3), (1.30, -4, -9, -4), (1.92, 6, -8, -2), (2.6, 1, -1, 4), (3.1, 1, -2, 1)], [(.42, 15, -14), (1.02, 16, 2), (1.18, 16, 11), (1.62, 15, 4), (1.80, 15, -13), (2.42, 0, 0)], [(.4, dict(smirk=.75), .3), (2.3, dict(smirk=1.15, browR=.8, squint=.35, smile=.12), .32)], blink=[.44, 2.44], breath=[.3], still=.4),
    # the knot of her tie, put straight: chin up, a look down her nose
    'tie': clip(3.6, 83, [(.62, 1, -2, -1), (1.05, -5, 3, -4), (1.6, -5, -7, 2), (2.1, -4, 2, -3), (2.8, 2, -3, 0)], [(.5, 6, -12), (1.05, 14, 3), (1.75, -12, 4), (2.28, 0, 0)], [(.5, dict(press=.35, squint=.35, smirk=.2), .3), (2.35, dict(press=0, smirk=1.0, browR=.7), .3)], blink=[.52, 2.30], breath=[.6]),
    # her chin in her hand; the finger taps
    'chin': clip(4.6, 89, [(.70, -1, 4, 3), (1.25, 1, 7, 6), (2.4, 3, 4, 5), (3.05, 2, -2, 1)], [(.42, -26, 9), (1.45, -18, 13), (2.2, -27, 7), (2.92, 0, 0)], [(.4, dict(squint=.55, browR=.7, press=.2, smirk=.15), .35), (2.95, dict(browR=1.0, press=0, smirk=.85, squint=.3), .3)], blink=[.44, 2.94], breath=[.35], still=.45),
    # she has it: two fingers snap at .94
    'snap': clip(2.9, 97, [(.55, -2, -3, -3), (1.02, 5, -5, 2), (1.6, 2, -2, 3)], [], [(.3, dict(browR=.8, smirk=.6), .3), (.90, dict(smirk=1.1, smile=.36, browR=.9, squint=.35), .2)], blink=[.86], breath=[-.1], nod=[(1.04, 3.4)], say=[('pick', 'happy:.7,contempt:.3', 1, .95)]),
    # one finger, side to side
    'wag': clip(3.1, 101, [(.62, 3, -6, -3), (1.05, 4, 4, 2), (1.48, 4, -7, -2), (1.95, 3, 2, 1), (2.4, 1, -4, -2)], [], [(.3, dict(squint=.50, browR=.55, smirk=.25, press=.35, frown=.10), .3), (1.9, dict(press=0, smirk=.9, browR=1.0, frown=0, smile=.08), .3)], blink=[.50], breath=[.1], still=.4),
    # three slow claps, at 1.00, 1.50 and 2.00
    'clap': clip(3.6, 103, [(.60, 0, -4, -2), (1.0, 4, -2, 2), (1.5, 4, -5, 0), (2.0, 4, -1, 3), (2.6, 1, -3, 1)], [], [(.35, dict(smirk=.95, smile=.30, browR=.6), .35), (1.6, dict(smirk=1.15, smile=.42, squint=.4), .3)], blink=[.70, 2.42], breath=[.1], nod=[(1.02, 2.6), (2.02, 3.2)], say=[('nice', 'happy:.7,contempt:.3', 0, .95)]),
    # coffee: at her lips from 1.30 to 2.30
    'coffee': clip(5.0, 107, [(.70, 5, -5, -1), (1.25, 2, -3, 0), (1.75, -5, -3, 0), (2.25, -4, -3, 0), (2.95, 3, -2, 2), (3.8, 1, -5, 4)], [(.42, 9, -15), (2.72, 0, 0)], [(.9, dict(press=.15, smirk=.1), .3), (1.15, dict(lid=.80), .30), (2.45, dict(lid=.10, smirk=.8, smile=.20, press=0, browR=.35), .45), (3.2, dict(smirk=1.05, squint=.35), .4)], blink=[.44, 3.55], breath=[2.55], still=.5),
    # what time is it: a gold watch, looked at from .95 to 2.35
    'watch': clip(4.2, 109, [(.68, 5, -9, -3), (1.6, 6, -11, -4), (2.1, 5, -8, -2), (2.65, 1, -2, 3), (3.2, 1, -3, 0)], [(.40, 14, -16), (1.45, 11, -17), (1.95, 15, -16), (2.40, 0, 0)], [(.4, dict(squint=.35, smirk=.15, press=.2), .3), (2.40, dict(browR=1.2, press=0, smirk=.9, squint=.15), .28)], blink=[.42, 2.42], breath=[.4], still=.4),
    # a photograph: she looks at it, then turns it round (2.0) and holds it out until 3.55
    'photo': clip(4.7, 113, [(.70, 4, -8, -4), (1.45, 5, -10, -2), (2.15, 2, -3, 1), (3.0, 3, -2, 4), (3.7, 1, -3, 0)], [(.42, 16, -9), (1.05, 12, -13), (1.55, 17, -7), (2.05, 0, 0)], [(.4, dict(squint=.45, press=.15, smirk=.2), .3), (1.95, dict(browR=1.0, press=0, smirk=.75, squint=.25), .3)], blink=[.44, 2.07, 3.5], breath=[1.7], still=.4, say=[('found', 'contempt:.6,happy:.4', 1, .95)]),
    # a word in private: one look at each side, then a hand at her mouth
    'whisper': clip(3.9, 127, [(.45, 1, 7, 2), (.88, 2, -10, -2), (1.30, 7, -4, 6), (2.3, 6, -3, 7), (2.95, 1, -2, 1)], [(.22, -30, 0), (.66, 30, 0), (1.10, 0, 0)], [(.2, dict(squint=.45, smirk=.25), .3), (1.1, dict(browR=1.0, smirk=.75, squint=.4), .3)], blink=[.68, 2.75], breath=[.7], still=.4, say=[('secret', 'contempt:.5,happy:.5', 1, .85)]),
    'wink': clip(2.9, 131, [(.52, -1, -4, -2), (1.0, 5, -2, 4), (1.7, 2, -3, 4)], [], [(.3, dict(smirk=.95, browR=.55, smile=.28), .3), (1.0, dict(smirk=1.15, smile=.38, squint=.35), .3)], wink=(1.72, .16), breath=[-.1], nod=[(1.05, 3.0)], say=[('taste', 'happy:.7,contempt:.3', 1, .95)]),
    # the brim comes down over her eyes (1.05), and from under it she looks up
    'hat': clip(4.2, 137, [(.60, 3, -3, -1), (1.12, 13, -4, -3), (2.0, 13, -2, -2), (2.75, 3, -3, 1), (3.2, 1, -3, -1)], [(.55, 0, -10), (1.72, 0, 0)], [(.6, dict(lid=.70, smirk=.3), .3), (1.62, dict(lid=.0, squint=.60, smirk=1.0, browR=.3), .35), (2.7, dict(browR=.9, smirk=.95, squint=.3), .3)], blink=[2.80], breath=[.5], still=.5),
    # only her face
    'laugh': clip(3.6, 139, [(.45, -3, -4, -3), (1.0, 5, -1, 4), (1.5, 1, -6, 2), (2.4, 2, -2, 4)], [], [(.25, dict(HA, open=.85), .24), (.80, dict(HA, open=.30), .12), (.92, dict(HA, open=.85), .12), (1.05, dict(HA, open=.30), .12), (1.18, dict(HA, open=.72), .12), (1.32, dict(HA, open=.12, lid=.22), .16), (2.4, dict(smile=.25, squint=.35, lid=.07), .4)], breath=[-.1, 1.45], blink=[2.5], nod=[(.55, 3.2), (.80, 2.6), (1.05, 3.0), (1.30, 2.0)], say=[('laughed', 'happy:1', 1, .85)]),
    'wow': clip(2.9, 149, [(.30, -5, -3, -1), (.85, -4, -5, 2), (1.5, 3, -2, 3)], [], [(.12, dict(browR=1.25, browL=.75, open=.85, lid=0, squint=0, smirk=.2), .18), (.80, dict(open=0), .2), (1.2, dict(browL=.1, browR=.7, smirk=.95, smile=.28, squint=.3), .4)], blink=[1.35], breath=[.05], say=[('goodone', 'surprise:.5,happy:.5', 1, .95)]),
    'sigh': clip(3.6, 151, [(.55, -5, 4, 3), (1.05, -4, -7, -3), (1.75, 7, -8, -5), (2.5, 3, -2, 0)], [(.30, -20, 12), (.62, 2, 15), (.90, 24, 11), (1.45, 16, -9), (2.30, 0, 0)], [(.3, dict(press=.35, smirk=.05, browR=.5, browL=.3), .3), (1.35, dict(press=0, open=.5, lid=.35), .3), (1.95, dict(open=0, browL=0), .35), (2.3, dict(smirk=.75, browR=.8, lid=.07), .35)], blink=[1.42, 2.32], breath=[.35]),
    # the paper in front of her: three lines, then you
    'read': clip(4.6, 157, [(.60, 5, 3, 1), (1.3, 6, -5, 0), (1.9, 6, 1, 1), (2.7, 7, -6, 0), (3.35, 1, -2, 2)], [(.36, -10, -15), (.62, -3, -15), (.88, 5, -15), (1.14, 11, -15), (1.40, -10, -16), (1.68, -2, -16), (1.94, 6, -16), (2.18, 11, -16), (2.42, -9, -17), (2.70, 2, -17), (3.02, 0, 0)], [(.4, dict(squint=.30, smirk=.15, press=.12), .3), (2.0, dict(browR=.9), .3), (3.05, dict(browR=1.0, smirk=.95, press=0, squint=.3), .3)], blink=[.38, 1.42, 3.04], breath=[.4], still=.4),
    # nobody touched anything for a long time: she nods off, and wakes with a start at 3.95
    'doze': clip(7.2, 163, [(.75, 2, 0, 1), (1.7, 5, 3, 5), (2.5, 4, 3, 5), (3.6, 13, 5, 8), (4.12, -5, -4, -3), (4.6, 1, 6, 1), (5.2, 2, -4, 2), (6.2, 2, -2, 1)], [(4.05, 0, 0), (4.32, -26, 0), (4.60, 22, 0), (4.86, 0, 0)], [(.35, dict(lid=.55, smirk=.15, browR=.05), .6), (1.15, dict(lid=1.0), .5), (2.2, dict(lid=1.0, open=.30, smirk=.15, browR=.05), .6), (3.92, dict(lid=0, open=.7, browR=1.2, browL=.8), .10), (4.45, dict(open=0, browL=0), .25), (4.95, dict(browR=.55, smirk=.95, smile=.22, squint=.25), .35)], blink=[4.34, 4.62, 6.35], breath=[.3, 2.2, 3.98], still=.5, stare=True, say=[('still', 'happy:.6,contempt:.4', 1, .95)]),
    # the music of the page, 76 to the minute: a beat is .79 s
    'groove': clip(4.0, 167, [(.42, 4, -6, -5), (.81, 0, -2, 0), (1.21, 4, 4, 4), (1.60, 0, 0, 1), (2.00, 4, -7, -5), (2.40, 0, -3, 0), (2.79, 4, 2, 4)], [], [(.25, dict(lid=.92, smirk=.95, smile=.24, browR=.5), .35), (2.9, dict(lid=.07, smirk=.8), .35)], breath=[.0, 2.5], still=.3, stare=True),
    # the lines
    'clean1': line('clean1', 41, 'neutral:.6,contempt:.4', 0, [(.5, -1, -5, -4), (1.1, 4, 1, 2), (1.75, 3, -1, 5)], [(.2, dict(browR=.55), .3), (1.3, dict(browR=1.0, squint=.35, smirk=.6), .3)], nod=[(.62, 3.2), (1.45, 2.6), (1.85, 3.4)]),
    'clean2': line('clean2', 43, 'happy:.5,contempt:.5', 1, [(.45, 5, -2, 3), (1.1, 0, -6, -3), (2.0, 4, 0, 2)], [(.2, dict(smirk=.7, smile=.15), .3), (1.0, dict(browR=.8), .3)], nod=[(.50, 3.4), (1.55, 2.6), (2.25, 2.6)]),
    'clean3': line('clean3', 47, 'happy:.6,contempt:.4', 2, [(.45, -1, 0, 4), (1.2, 4, -4, 1)], [(.15, dict(smirk=.8, smile=.28, browR=.5), .3)], nod=[(.55, 3.4), (1.35, 3.0)]),
    'funded': line('funded', 53, 'neutral:.6,contempt:.4', 1, [(.55, 3, 6, 4), (1.4, 0, -3, -1), (2.2, 5, 1, 3)], [(.2, dict(squint=.45, browR=.2), .3), (1.6, dict(browR=.9, squint=.3), .3)], look=[(.5, -24, -4), (1.15, 0, 0)], nod=[(1.0, 2.6), (2.0, 3.0), (2.5, 2.4)]),
    'side': line('side', 59, 'neutral:.5,contempt:.5', 2, [(.5, 4, -1, -4), (1.3, 1, -7, -1), (2.35, 5, -2, 2)], [(.2, dict(frown=.15, squint=.4, browR=.1), .3), (2.0, dict(browR=.8, frown=0, squint=.5, smirk=.5), .3)], nod=[(.75, 3.0), (1.6, 2.4), (2.55, 5.0)]),
    'burnall': line('burnall', 61, 'neutral:.7,contempt:.3', 0, [(.5, -1, -2, 3), (1.1, 4, -4, 5)], [(.2, dict(browR=.75, squint=.2), .3)], nod=[(.65, 3.0), (1.2, 2.8)]),
    'hint': line('hint', 67, 'happy:.5,contempt:.5', 3, [(.5, 4, -10, -4), (1.2, 1, -2, 2)], [(.15, dict(smirk=.7, browR=.55, smile=.12), .3)], look=[(.45, 26, -10), (1.05, 0, 0)], nod=[(1.3, 2.8)])}
SHOTS.update(said.shots(line))
# Her mouth moves only when there is a line (25/12/2026, the owner: "ela so deve mecher a boca quando tiver linhas de dialogo (exeto reacoes sem fala)"), and then the shapes of lips.py are laid on it, whatever she is
# doing: so no clip has a mouth that talks. A gesture keeps nothing of the words it was made for; the lines above lend their nods and brows to the six ways she has of talking.
TALK = dict(talk1='clean1', talk2='funded', talk3='side', talk4='again1', talk5='school', talk6='joke2')
for k, n in TALK.items(): SHOTS[k] = {**SHOTS[n], 'mime': 1}
for k in [*VO, *'s1 s3'.split()]: SHOTS.pop(k, 0)
for S in SHOTS.values(): S.get('mime') or S.pop('say', 0)
# the sheet: one picture for each shape (shapes.npy), all in the pose the clips share
KM = len(np.load(D + '/shapes.npy')) if os.path.exists(D + '/shapes.npy') else 0
if KM: SHOTS['mouths'] = dict(rig='W', a=0., b=KM / 30)
LEN = {k: S['b'] for k, S in SHOTS.items()}
VO_ = {**VG, **{n: (h, w, LEAD - x, (x, y)) for n, (h, w, x, y) in VO.items()}}


def score(k):
    """the clip as perform.py plays it, tied at both ends to the pose they share"""
    from perform import play, sm
    S = SHOTS[k]; n = play(dict(rig='W', a=0., b=1., seed=1, still=1., stare=True, head=[N3(-1)], look=[(0, 0, 0)], feel=[(-5, BASE, .1)], breath=[-9], idle=('neutral', 0)), VO_)
    if k == 'mouths':
        Z = np.load(D + '/shapes.npy'); N = int(round(LEN[k] * 60)) + 1; o = {q: np.repeat(v[30:31], N, 0) for q, v in n.items()}
        for f in range(1, N, 2): o['E'][f, [6, 12, 14, 17, 19, 20]] += Z[f // 2]
        return o
    o = play(S, VO_); N = len(o['dp']); t = np.arange(N) / 60; e = t[-1]; w = sm(t, 0, .34) * (1 - sm(t, e - .46, e - .05))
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
