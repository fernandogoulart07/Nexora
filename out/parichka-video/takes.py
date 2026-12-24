"""The living face of Mandy for this film: only the seconds that are used, out of the takes of the kit (../mandy-kit/acting.py; same seeds, same faces).
    KIT=…/out/mandy-kit python3 takes.py lines · gen [i n] (STEP=1: every frame) · tex [i n] · check"""
import builtins, json, os, sys
import numpy as np
K = os.environ.get('KIT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mandy-kit'); sys.path[:0] = [K]
import acting; W = os.environ['NXV_WORK']
BF = 'amx_bf16' in open('/proc/cpuinfo').read(); STEP = int(os.environ.get('STEP', 1 if BF else 2))       # without the AMX units a face takes 5 s: every second one is made and face.tex moves the others half way


def fast():
    """the models at full precision on a processor that has no bf16: there it is only emulated, four times slower"""
    import face
    if BF or not os.environ.get('NXV_OV'): return
    class OV(face.OV):
        def __init__(s, n, t=None):
            sys.path.append(os.environ['NXV_OV']); import openvino as ov; s.c = ov.Core().compile_model(f'{face.f18.M}/{n}.onnx', 'CPU', {'INFERENCE_PRECISION_HINT': 'f32', 'INFERENCE_NUM_THREADS': t or int(os.environ.get('TH', 4)), 'ENABLE_CPU_PINNING': False}); s.r = s.c.create_infer_request(); s.i = [type('I', (), {'name': x.get_any_name(), 'shape': list(x.partial_shape)}) for x in s.c.inputs]
    face.S = face.f18.S = OV


USE = {'k1': (1.97, 4.86), 'r3': (65.54, 68.0)}                                 # "Here's what I found." through the glass · the wink
FINE = {'k1': (3.2, 4.6), 'r3': (66.3, 67.0)}                                    # where the lips and the lids are quick; elsewhere half as many are made
FR = [(s, f) for s, (a, b) in USE.items() for f in range(int((a - acting.SHOTS[s]['a']) * 60), min(int(round((acting.SHOTS[s]['b'] - acting.SHOTS[s]['a']) * 60)), int((b - acting.SHOTS[s]['a']) * 60)) + 1)]
ENDS = [f(q for q in FR if q[0] == s) for s in USE for f in (min, max)]; cmd = sys.argv[1]; i, n = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
if cmd == 'lines':
    from perform import take
    for s in USE:
        for q in acting.SHOTS[s].get('say', []): take(acting.VO[q[0]][0], q[1], q[2])
        take('silence', *acting.SHOTS[s].get('idle', ('neutral', 0)))
if cmd == 'gen':
    fast(); from face import Face, Image; from perform import play, frame; L = {}
    for s, f in [q for q in FR if q[1] % (STEP if FINE[q[0]][0] <= acting.SHOTS[q[0]]['a'] + q[1] / 60 <= FINE[q[0]][1] else 2 * STEP) == 0 or q in ENDS][i::n]:
        os.makedirs(f'{W}/raw/{s}', exist_ok=True); p = f'{W}/raw/{s}/{f:04d}.png'
        if os.path.exists(p): continue
        if s not in L: L.clear(); L[s] = (Face(acting.SHOTS[s]['rig']), play(acting.SHOTS[s], acting.VO))
        im = L[s][0].frame(frame(L[s][1], f)); np.save(p[:-4] + '.npy', L[s][0].pts.astype(np.float32)); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(p + '.tmp', 'PNG', compress_level=2); os.rename(p + '.tmp', p)
if cmd == 'tex':
    import face
    for s in USE:
        F = [f for q, f in FR if q == s]; N = int(round((acting.SHOTS[s]['b'] - acting.SHOTS[s]['a']) * 60)) + 1; me = (i * N // n, (i + 1) * N // n); part = F[i * len(F) // n:(i + 1) * len(F) // n]
        face.range = lambda *a, me=me, part=part: part if a == me else builtins.range(*a)                                              # face.tex walks over a whole take: here only over ours
        face.tex(s, acting.SHOTS[s]['rig'], N, i, n)
if cmd == 'check':                                                                 # the hat, the hair and the lashes follow the numbers saved in the kit: are these the same faces?
    I = json.load(open(f'{K}/iris.json'))
    for s in USE: F = [f for q, f in FR if q == s and os.path.exists(f'{W}/raw/{s}/{f:04d}.npy')]; P = np.stack([np.load(f'{W}/raw/{s}/{f:04d}.npy')[197] / 1024 for f in F]); R = np.array([[I[s][f][0], I[s][f][1], I[s][f][2]] for f in F]); print(s, len(F), 'frames; pupil against the kit, px of 1024: x', np.abs(P[:, 0] + .075 * R[:, 2] - R[:, 0]).mean() * 1024, 'y', np.abs(1 - P[:, 1] + .093 * R[:, 2] - R[:, 1]).mean() * 1024)
