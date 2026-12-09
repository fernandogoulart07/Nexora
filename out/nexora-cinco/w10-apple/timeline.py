"""Tempos do filme de 10 s (fonte única para imagem e som)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
A, B = [96, 91, 83], [78, 72, 66, 62, 60]
top = lambda v: sorted(v, reverse=True)[:3]
QA, QB = sum(top(A)) / 3, sum(top(B)) / 3
assert (QA, QB) == (90.0, 72.0) and len(A) == 3 and len(B) == 5
E = dict(
    light=(0.0, 0.7), macro=(0.0, 1.5), reveal=(1.45, 2.80),
    h1a=1.95, h1b=2.50, lab=2.25, h1out=(3.55, 3.85),
    h2=3.90, scores=[4.00 + .07 * i for i in range(8)], sel=4.80, h2out=(5.80, 6.05),
    merge=(6.05, 6.75), big=6.45, h3=6.20, sub3=6.55,
    fade=(7.85, 8.40), line=(8.00, 8.70), lockup=(8.50, 9.15),
)
json.dump(dict(fps=30, duration=10.0, frames=300, A=A, B=B, QA=QA, QB=QB, E=E), open(os.path.join(D, 'tl.json'), 'w'), indent=1)
print('ok', QA, QB)
