"""The set of the opening, in Blender (Cycles): the name as a real sign (steel channels, a tube of light in each), its frame, a concrete wall, a polished floor. Every letter and every lamp is a light of its own
(light groups), so the films strike them one by one afterwards.   python set.py SHOT OUT.npz [scale] [samples]      (needs: pip install bpy numpy)"""
import bpy, math, sys, numpy as np
from mathutils import Vector
A = sys.argv; SHOT, OUT = A[1], A[2]; SC = float(A[3]) if len(A) > 3 else 1.; SPP = int(A[4]) if len(A) > 4 else 128
arc = lambda cx, cy, rx, ry, a, b, n=28: [(cx + rx * math.cos(a + (b - a) * i / n), cy + ry * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]
P = math.pi; ring = arc(.226, .54, .1385, .1365, 0, P) + arc(.226, .159, .1385, .1365, P, 2 * P)
GL = {'N': [[(.1055, .02), (.1055, .68), (.383, .02), (.383, .68)]], 'E': [[(.383, .6765), (.1055, .6765), (.1055, .0235), (.383, .0235)], [(.1055, .3505), (.298, .3505)]], 'X': [[(.075, .02), (.349, .68)], [(.075, .68), (.349, .02)]],
      'O': [ring + ring[:1]], 'R': [[(.1055, .02), (.1055, .6765), (.241, .6765)] + arc(.241, .5135, .1325, .163, P / 2, -P / 2)[1:] + [(.1055, .3505)], [(.262, .345), (.370, .02)]], 'A': [[(.046, .02), (.195, .685), (.344, .02)], [(.082, .166), (.308, .166)]]}
ADV = {'N': .488, 'E': .427, 'X': .423, 'O': .451, 'R': .436, 'A': .391}
# c: from the lens to her; fh: height of the frame where she stands (m); z: height of the lens; d: from her to the sign; em, trk, gap, x, sz: size, spacing, free place in the middle, middle and foot of the name; res: the frame (rendered 15% wider)
SHOTS = {
    'A': dict(c=1.55, fh=.63, z=1.52, d=4.2, em=.73, trk=.20, gap=1.12, x=0, sz=1.34, res=(1920, 1080)),
    'Av': dict(c=2.4, fh=1.12, z=1.42, d=4.2, em=.376, trk=.20, gap=0, x=0, sz=2.12, res=(900, 1800)),
    'B': dict(c=1.9, fh=.80, z=1.46, d=4.4, em=.70, trk=.20, gap=0, x=-.80, sz=1.36, res=(1920, 1080)),
    'Bv': dict(c=2.4, fh=1.16, z=1.42, d=4.4, em=.392, trk=.20, gap=0, x=0, sz=2.16, res=(900, 1800)),
    'C': dict(c=1.7, fh=.68, z=1.50, d=4.0, em=.66, trk=.20, gap=0, x=.72, sz=1.36, res=(1920, 1080)),
    'Cv': dict(c=2.4, fh=1.12, z=1.42, d=4.0, em=.350, trk=.20, gap=0, x=0, sz=2.10, res=(900, 1800)),
    'D': dict(c=6.0, fh=5.18, z=.62, d=2.2, em=1.12, trk=.20, gap=0, x=0, sz=2.22, res=(1920, 2826), sh=-.67, wet=1, wall=1.3),
    'Dv': dict(c=6.0, fh=5.85, z=.62, d=2.2, em=.650, trk=.20, gap=0, x=0, sz=2.25, res=(900, 2692), sh=-.795, wet=1, wall=1.3),
}
Q = SHOTS[SHOT]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection


def mat(n, base, rough=.5, metal=0., emit=None, es=0., bump=None, **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    if 'coat' in k: b.inputs['Coat Weight'].default_value = k['coat']; b.inputs['Coat Roughness'].default_value = .06
    return m, t, b
def noise(t, scale, detail=8, dist=0., rough=.55, vec=None, sc3=None):
    n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Distortion'].default_value = dist; n.inputs['Roughness'].default_value = rough
    c = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); t.links.new(c.outputs['Object'], mp.inputs['Vector']); t.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    if sc3: mp.inputs['Scale'].default_value = sc3
    return n.outputs[0]
def ramp(t, src, a, b, lo, hi):
    r = t.nodes.new('ShaderNodeMapRange'); t.links.new(src, r.inputs['Value']); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi; return r.outputs[0]
def tint(t, src, c0, c1):
    m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; t.links.new(src, m.inputs[0]); m.inputs[6].default_value = (*c0, 1); m.inputs[7].default_value = (*c1, 1); return m.outputs[2]
def bump(t, b, src, s, d=.01):
    n = t.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = s; n.inputs['Distance'].default_value = d; t.links.new(src, n.inputs['Height'])
    if b.inputs['Normal'].is_linked: t.links.new(b.inputs['Normal'].links[0].from_socket, n.inputs['Normal'])
    t.links.new(n.outputs[0], b.inputs['Normal'])


steel, t, b = mat('steel', (.050, .056, .075), .34, .9); n = noise(t, 9, 10); t.links.new(ramp(t, n, .3, .7, .24, .50), b.inputs['Roughness']); bump(t, b, noise(t, 60, 6), .05)
inner, t, b = mat('inner', (.03, .05, .50), .40, 0); n = noise(t, 14, 8); t.links.new(tint(t, ramp(t, n, .35, .75, 0, 1), (.022, .035, .44), (.045, .070, .58)), b.inputs['Base Color'])
rust, t, b = mat('frame', (.030, .032, .038), .55, .8); n = noise(t, 18, 10); t.links.new(ramp(t, n, .3, .7, .35, .75), b.inputs['Roughness'])
rubber, *_ = mat('rubber', (.012, .012, .014), .55); cap_, *_ = mat('cap', (.02, .02, .022), .4)
wall, t, b = mat('wall', (.10, .105, .115), .82); n1, n2 = noise(t, .9, 12, .6, .62), noise(t, 7, 12, .2, .6); t.links.new(tint(t, ramp(t, n1, .32, .70, 0, 1), (.050, .053, .062), (.135, .140, .155)), b.inputs['Base Color']); bump(t, b, n2, .35, .02); bump(t, b, noise(t, 46, 6), .16, .006)
floor, t, b = mat('floor', (.020, .021, .025), .2, 0, coat=.0); n1 = noise(t, 1.25, 9, .9, .58); n2 = noise(t, 9, 10); t.links.new(ramp(t, n1, *((.645, .80, .012, .16) if Q.get('wet') else (.42, .60, .045, .34))), b.inputs['Roughness']); t.links.new(tint(t, ramp(t, n1, .35, .7, 0, 1), (.012, .013, .016), (.045, .047, .054)), b.inputs['Base Color']); bump(t, b, n2, .025 if Q.get('wet') else .07, .006)
def tube(i): return mat(f'tube{i}', (.8, .82, .86), .12, 0, (.62, .76, 1.), 16., coat=1.)[0]


def obj(n, V, F, m, lg=None, smooth=False):
    e = bpy.data.meshes.new(n); e.from_pydata([tuple(v) for v in V], [], F); e.update(); e.materials.append(m); o = bpy.data.objects.new(n, e); col.objects.link(o)
    if smooth: e.shade_smooth()
    if lg: o.lightgroup = lg
    return o
def curve(n, pts, r, m, lg=None, cyc=False, res=5):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = cyc; c.materials.append(m); o = bpy.data.objects.new(n, c); col.objects.link(o)
    if lg: o.lightgroup = lg
    return o
def box(n, x0, x1, y0, y1, z0, z1, m, bev=.004):
    o = obj(n, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if bev: k = o.modifiers.new('b', 'BEVEL'); k.width = bev; k.segments = 2
    return o


# ---- the letters: the strokes made wide (shapely), walled, with a floor; the tube runs in the middle, its corners bent as glass is
from shapely.geometry import LineString, Polygon, MultiPolygon
from shapely.ops import unary_union, triangulate
import shapely
em = Q['em']; Q['trk'] *= 1; Q.setdefault('zz', Q['sz']); LZ = Q['sz']; D, HW, TH = .115 * em, .046 * em, .0045 * em; Y0 = Q['d']
def rounded(p, r):                                                                                             # a line whose corners are arcs
    o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        a, b, c = map(np.array, (a, b, c)); u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; q = min(r, lu * .45, lv * .45)
        if np.dot(u, v) < -.985: o.append(tuple(b)); continue
        s, e = b + u * q, b + v * q; o += [tuple((1 - k) ** 2 * s + 2 * k * (1 - k) * b + k * k * e) for k in np.linspace(0, 1, 9)]
    return o + [p[-1]]
W = sum(ADV[c] for c in 'NEXORA') * em + (5 - (1 if Q['gap'] else 0)) * Q['trk'] * em + Q['gap']; x = Q['x'] - W / 2; INFO = []
for i, c in enumerate('NEXORA'):
    lg = f'n{i}'; T = lambda p: (x + p[0] * em, LZ + p[1] * em); S = [[T(p) for p in s] for s in GL[c]]; G = unary_union([LineString(s).buffer(HW, cap_style='square' if c in 'NEXA' else 'flat', join_style='mitre' if c in 'NEA' else 'round', mitre_limit=1.6, quad_segs=10) for s in S])
    if c in 'NXAR': G = G.intersection(shapely.box(x - 1, LZ - .012 * em, x + 2 * em, LZ + .712 * em))
    g = G if isinstance(G, Polygon) else max(G.geoms, key=lambda q: q.area); IN = g.buffer(-TH, join_style='mitre'); INFO.append((x, em, g.bounds))
    def walls(ply, y0, y1, flip, m, nm):
        for ri, r in enumerate([ply.exterior, *ply.interiors]):
            q = list(r.coords)[:-1]; k = len(q); V = [(a, y0, z) for a, z in q] + [(a, y1, z) for a, z in q]; obj(f'{nm}{ri}', V, [(j, (j + 1) % k, (j + 1) % k + k, j + k) for j in range(k)], m)
    walls(g, Y0, Y0 + D, 0, steel, f'{c}out'); walls(IN, Y0, Y0 + D * .96, 1, inner, f'{c}in')
    def sheet(ply, y, m, nm, lg=None):
        tr = shapely.constrained_delaunay_triangles(ply) if hasattr(shapely, 'constrained_delaunay_triangles') else MultiPolygon([q for q in triangulate(ply) if ply.contains(q.representative_point())]); V, F = [], []
        for q in tr.geoms: V += [(a, y, z) for a, z in list(q.exterior.coords)[:3]]; F.append((len(V) - 3, len(V) - 2, len(V) - 1))
        obj(nm, V, F, m, lg)
    sheet(g.difference(IN), Y0, steel, f'{c}rim'); sheet(IN, Y0 + D * .96, inner, f'{c}back')
    halo = mat(f'halo{i}', (.02, .02, .03), .6, 0, (.16, .26, 1.), 7.)[0]; h_ = g.buffer(-.012 * em); [sheet(q, Y0 + D * 1.02, halo, f'{c}halo', lg) for q in ([h_] if isinstance(h_, Polygon) else h_.geoms)]
    ym = Y0 + D * .42; r = .0098 * em; tm = tube(i)
    for j, s in enumerate(GL[c]):
        closed = c == 'O'; p = rounded([T(q) for q in s], .035 * em) if c != 'O' else [T(q) for q in s[:-1]]
        if not closed:                                                                                           # the ends stop before the wall, turn back into the box and wear a cap
            a, b_ = np.array(p[0]), np.array(p[1]); u = (b_ - a) / np.linalg.norm(b_ - a); p[0] = tuple(a + u * .016 * em); a, b_ = np.array(p[-1]), np.array(p[-2]); u = (b_ - a) / np.linalg.norm(b_ - a); p[-1] = tuple(a + u * .016 * em)
        L = [(a, ym + (.012 * em if j else 0), z) for a, z in p]
        if not closed: L = [(L[0][0], Y0 + D * .9, L[0][2])] + L + [(L[-1][0], Y0 + D * .9, L[-1][2])]
        curve(f'{c}tube{j}', L, r, tm, lg, closed, 6)
        for q in ([L[1], L[-2]] if not closed else []): curve(f'{c}cap', [(q[0], ym + .02 * em, q[2]), (q[0], Y0 + D * .95, q[2])], r * 1.5, cap_)
        d = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(p, p[1:])])]; k = max(2, int(d[-1] / (.24 * em)))
        for f in np.linspace(.14, .86, k): a = [np.interp(f * d[-1], d, [q[h] for q in p]) for h in (0, 1)]; curve(f'{c}hold', [(a[0], ym + r, a[1]), (a[0], Y0 + D * .96, a[1])], r * .42, rubber)
    x += ADV[c] * em + Q['trk'] * em + (Q['gap'] - Q['trk'] * em if i == 2 and Q['gap'] else 0)

# ---- what carries it: two rails, posts, braces, cables that hang from box to box
x0, x1 = Q['x'] - W / 2 - .3 * em, Q['x'] + W / 2 + .3 * em; k = .020 * em; yb = Y0 + D + .06 * em
for z in (LZ + .10 * em, LZ + .60 * em): box('rail', x0, x1, yb, yb + 2 * k, z - k, z + k, rust)
top = LZ + .78 * em 
for a in np.linspace(x0 + .1 * em, x1 - .1 * em, 6): box('post', a - k, a + k, yb + 2 * k, yb + 4 * k, 0, top, rust)
for a, b_ in zip(np.linspace(x0 + .1 * em, x1 - .1 * em, 6)[:-1], np.linspace(x0 + .1 * em, x1 - .1 * em, 6)[1:]): curve('brace', [(a, yb + 3 * k, LZ + .10 * em), (b_, yb + 3 * k, LZ + .60 * em)], k * .45, rust)
rng = np.random.default_rng(4)
for (xa, _, ba), (xb, _, bb) in zip(INFO, INFO[1:]):
    a, b_ = ba[2] - .03 * em, bb[0] + .03 * em
    for j in range(2): zz = LZ + (.05 + .03 * j) * em; s = (.10 + .10 * rng.random()) * em * min(1, (b_ - a) / em * 2); curve('cable', [(a + (b_ - a) * u, yb - .01 * em, zz - s * 4 * u * (1 - u)) for u in np.linspace(0, 1, 30)], .0055 * em, rubber)

obj('floor', [(-30, -12, 0), (30, -12, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], floor)
YW = Y0 + Q.get('wall', .95); obj('wall', [(-30, YW, -1), (30, YW, -1), (30, YW, 14), (-30, YW, 14)], [(0, 1, 2, 3)], wall)
for a in np.arange(-24, 25, 2.4): box('seam', a - .012, a + .012, YW - .012, YW + .1, 0, 14, rubber, 0)
for z in (2.45, 4.9, 7.3): box('seam', -30, 30, YW - .012, YW + .1, z - .012, z + .012, rubber, 0)
for a in np.arange(-24, 25, 2.4):
    for dx in (-.95, .95):
        for z in (.5, 1.95, 2.95, 4.4): curve('hole', [(a + 1.2 + dx, YW - .004, z), (a + 1.2 + dx, YW + .02, z)], .022, rubber)


def lamp(n, kind, loc, look, energy, color, lg, **k):
    d = bpy.data.lights.new(n, kind); d.energy = energy; d.color = color; o = bpy.data.objects.new(n, d); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.lightgroup = lg
    for a, v in k.items(): setattr(d, a, v)
    return o
# back: the lamp behind her, that only the set sees from behind; top: seven lamps on a pipe, raking the wall and the sign; fill: a breath of blue
lamp('back', 'SPOT', (Q['x'] * 0, 2.2, 2.3), (0, -6, .9), 900, (1, .80, .52), 'back', spot_size=1.5, spot_blend=.8, shadow_soft_size=.12)
for i, a in enumerate(np.linspace(-4.2, 4.2, 7)): lamp(f'top{i}', 'SPOT', (a, Y0 - 1.1, 5.2), (a * .95, Y0 + 1.1, .3), 330, (.55, .70, 1), 'top', spot_size=.62, spot_blend=.55, shadow_soft_size=.06)
lamp('warm', 'SPOT', (0, Y0 + .9, 5.2), (0, Y0 - 2.5, 0), 520, (1, .78, .48), 'warm', spot_size=.95, spot_blend=.7, shadow_soft_size=.10)
lamp('front', 'SPOT', (-2.0, -Q['c'] - .6, 3.4), (0, Y0, 1.4), 2600, (1, .96, .90), 'front', spot_size=1.6, spot_blend=.3, shadow_soft_size=.03)          # the follow spot: the film cuts its circle out of this
lamp('fill', 'AREA', (-5, 0, 4.5), (0, Y0 + 1, .8), 60, (.30, .45, 1), 'fill', size=5)

OV = 1.15; w, h = [round(v * OV / 2) * 2 for v in Q['res']]; c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); col.objects.link(co); sc.camera = co; co.location = (0, -Q['c'], Q['z']); co.rotation_euler = (P / 2, 0, 0); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 12 / (Q['fh'] / 2 / Q['c'] * OV); c.shift_y = Q.get('sh', 0) / (Q['fh'] * OV) * (1 if h <= w * 9 else 1); c.clip_end = 100
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = int(SC * 100); y = sc.cycles; y.samples = SPP; y.use_adaptive_sampling = True; y.adaptive_threshold = .012; y.max_bounces = 8; y.diffuse_bounces = 4; y.glossy_bounces = 5; y.sample_clamp_indirect = 6; y.use_denoising = False; y.caustics_reflective = False; y.caustics_refractive = False; r.threads_mode = 'FIXED'; r.threads = 4
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes.get('Background'); bg.inputs[1].default_value = 0
vl = sc.view_layers[0]; LG = ['back', 'top', 'warm', 'fill', 'front'] + [f'n{i}' for i in range(6)]
for g in LG: vl.lightgroups.add(name=g)
vl.use_pass_z = True; vl.cycles.denoising_store_passes = True
r.film_transparent = False; f = r.image_settings
try: f.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '16'; r.filepath = OUT.replace('.npz', '.exr'); print('LETTERS', [(round(a[0], 3), round(a[1], 3)) for a in INFO], 'W', W); bpy.ops.render.render(write_still=True)
