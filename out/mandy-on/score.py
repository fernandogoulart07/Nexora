#!/usr/bin/env python3
"""The music of each film, with the same instruments as out/clean-video/score.py (everything is synthesised there): python3 score.py fomo|alt → FILM/audio/mix.wav (120 BPM, −14 LUFS).
The notes and hits are in FILM/arrange.py, on the beats of FILM.js."""
import os, sys
D = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(D, '..', 'clean-video'); F = os.path.join(D, sys.argv[1]); s = open(C + '/score.py').read()
for a, b in (("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {F!r}"), ("f'{A}/sfx/{n}.f32'", f"{C!r} + f'/audio/sfx/{{n}}.f32'")): assert a in s; s = s.replace(a, b)
exec(compile(s, 'score', 'exec'))
