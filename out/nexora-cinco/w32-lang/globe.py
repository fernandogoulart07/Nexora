"""Pontos de terra do globo (fundo do ato "em breve, mais países").
Lê o land-110m.json do pacote world-atlas (Natural Earth, domínio público) e grava globe.json:
pontos [lat, lon] numa grade de ~1,5° com área parecida (sem a Antártida).
Uso: python3 globe.py CAMINHO/land-110m.json"""
import json, math, os, sys
import numpy as np


class Path:   # ponto dentro de polígono (raio cruzando as arestas), vetorizado
    def __init__(self, v):
        self.v = v; self.lo = v.min(0); self.hi = v.max(0)

    def contains_points(self, q):
        out = np.zeros(len(q), bool)
        m = (q[:, 0] >= self.lo[0]) & (q[:, 0] <= self.hi[0]) & (q[:, 1] >= self.lo[1]) & (q[:, 1] <= self.hi[1])
        if not m.any(): return out
        qq = q[m]; x, y = self.v[:, 0], self.v[:, 1]; x2, y2 = np.roll(x, -1), np.roll(y, -1)
        qx, qy = qq[:, :1], qq[:, 1:2]
        with np.errstate(divide='ignore', invalid='ignore'):
            c = ((y > qy) != (y2 > qy)) & (qx < (x2 - x) * (qy - y) / (y2 - y) + x)
        out[m] = c.sum(1) % 2 == 1
        return out

T = json.load(open(sys.argv[1]))
sc, tr = T['transform']['scale'], T['transform']['translate']
ARCS = []
for a in T['arcs']:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    ARCS.append(pts)


def ring(ix):
    pts = []
    for i in ix:
        seg = ARCS[i] if i >= 0 else ARCS[~i][::-1]
        pts += seg[1:] if pts else seg
    return pts


polys = []
for g in T['objects']['land']['geometries']:
    P = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
    for poly in P:
        polys.append([Path(np.array(ring(r))) for r in poly])

pts = []
step = 1.5
lat = -58.0
while lat <= 84:
    n = max(1, int(round(360 * math.cos(math.radians(lat)) / step)))
    lons = np.linspace(-180, 180, n, endpoint=False) + (step / 2 if int(lat / step) % 2 else 0)
    q = np.column_stack([lons, np.full(n, lat)])
    inside = np.zeros(n, bool)
    for rings in polys:
        m = rings[0].contains_points(q)
        for h in rings[1:]: m &= ~h.contains_points(q)
        inside |= m
    pts += [[round(lat, 2), round(float(lo), 2)] for lo in lons[inside]]
    lat += step
json.dump(dict(source='Natural Earth 1:110m land (world-atlas), domínio público', step=step, pts=pts),
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'globe.json'), 'w'), separators=(',', ':'))
print(len(pts), 'pontos')
