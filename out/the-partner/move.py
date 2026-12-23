"""What a person's face does while saying a line. Ditto (github.com/antgroup/ditto-talkinghead, Apache 2.0) listens to the recording and answers with
the motion of LivePortrait, the same handles face.py moves: lips, jaw, cheeks, brows and head, 25 times per second. Here it runs with numpy and
onnxruntime only. A line is played in several takes, like an actor does, and acting.py keeps the one it wants.
    python3 move.py HASH [mood] [takes]        → $NXV_WORK/move/HASH.mood.npz: e (takes, frames, 21, 3), r (takes, frames, 3: pitch yaw roll), t
    python3 move.py silence SECONDS mood takes → a face that only listens
Files in $NXV_MODELS/ditto: hubert.onnx, lmdm_v0.4_hubert.onnx, v0.4_hubert_cfg_trt.pkl (huggingface.co/digital-avatar/ditto-talkinghead)."""
import io, os, pickle, sys
import numpy as np, onnxruntime as ort
M, W = os.environ['NXV_MODELS'] + '/ditto', os.environ['NXV_WORK']; MOOD = ['angry', 'disgust', 'fear', 'happy', 'neutral', 'sad', 'surprise', 'contempt']


class U(pickle.Unpickler):                                   # only numbers may come out of this file
    def find_class(s, m, n):
        if m.split('.')[0] == 'numpy' and n in ('_reconstruct', 'ndarray', 'dtype', 'scalar', '_frombuffer'): return super().find_class(m, n)
        raise ValueError((m, n))


C = U(open(f'{M}/v0.4_hubert_cfg_trt.pkl', 'rb')).load()['default_kwargs']; CH = C['ch_info']; X0 = CH['x_s_info_lst'][0]
def S(n): so = ort.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('TH', 4)); return ort.InferenceSession(f'{M}/{n}.onnx', so, providers=['CPUExecutionProvider'])
def deg(p): p = np.exp(p - p.max(-1, keepdims=True)); return (p / p.sum(-1, keepdims=True) * np.arange(66)).sum(-1) * 3 - 97.5


def hear(x):
    """25 readings per second of the sound"""
    s = S('hubert'); n = int(np.ceil(len(x) / 640)); p = np.r_[np.zeros(6480 - 4480, np.float32), x, np.zeros(6480, np.float32)]; o = []
    for i in range(0, n, 5): e = s.run(None, {'input_values': p[i * 640:i * 640 + 6480][None].astype(np.float32)})[0]; o.append(e[-14:-4].reshape(5, 2, 1024).mean(1))
    return np.concatenate(o)[:n]


def play(a, mood, takes, seed=0, steps=50, L=80, ov=10):
    """a: what was heard · mood: one name, or names with weights 'contempt:.6,happy:.4'"""
    n = len(a); w = np.zeros(8, np.float32)
    for q in mood.split(','): k, _, v = q.partition(':'); w[MOOD.index(k)] = float(v or 1)
    w /= w.sum(); a = np.concatenate([a, np.repeat(a[-1:], max(0, L - n) + L, 0)]); cond = lambda i: np.concatenate([a[i:i + L], np.repeat(np.concatenate([w, CH['eye_open_lst'][0][0], CH['eye_ball_lst'][0][0], CH['sc']])[None], L, 0)], 1)[None].astype(np.float32)
    k0 = np.concatenate([X0[k].reshape(-1) - (k == 'scale') for k in ('scale', 'pitch', 'yaw', 'roll', 't', 'exp')])[None]; m = S('lmdm_v0.4_hubert'); f = np.cos((np.arange(1001) / 1000 + .008) / 1.008 * np.pi / 2) ** 2; ac = np.cumprod(1 - np.clip(1 - f[1:] / f[:-1], 0, .999)); T = np.linspace(-1, 999, steps + 1).astype(int)[::-1]
    dim = m.get_inputs()[1].shape[1]; k0 = np.pad(k0, ((0, 0), (0, dim - k0.shape[1]))).astype(np.float32) if k0.shape[1] < dim else k0.astype(np.float32); out = []
    for q in range(takes):
        r = np.random.default_rng(seed + q); seq = None; kc = k0; i = 0
        while seq is None or len(seq) < n:
            x = r.standard_normal((1, L, dim)).astype(np.float32); c = cond(i)
            for t, u in zip(T[:-1], T[1:]):
                e, x0 = m.run(None, {'x': x, 'cond_frame': kc, 'cond': c, 'time_cond': np.array([t], np.int64)})
                if u < 0: x = x0; break
                s = np.sqrt((1 - ac[t] / ac[u]) * (1 - ac[u]) / (1 - ac[t])); x = (x0 * np.sqrt(ac[u]) + np.sqrt(1 - ac[u] - s ** 2) * e + s * r.standard_normal(x.shape)).astype(np.float32)
            if seq is None: seq = x[0]
            else: al = np.arange(ov)[:, None] / ov; seq = np.concatenate([seq[:-ov], seq[-ov:] * (1 - al) + x[0, :ov] * al, x[0, ov:]])
            i += L - ov; kc = k0.copy(); kc[:, :202] = seq[-ov - 1][None, :202]
        lo, hi = C['v_min_max_for_clip'][:2]; s = np.clip(seq[:n], lo, hi); ang = [deg(s[:, 1 + 66 * j:67 + 66 * j]) - float(deg(X0[k])[0]) for j, k in enumerate(('pitch', 'yaw', 'roll'))]; out.append((s[:, 202:265].reshape(-1, 21, 3) - X0['exp'].reshape(1, 21, 3), np.stack(ang, 1), s[:, 199:202] - X0['t']))
    return [np.stack(v).astype(np.float32) for v in zip(*out)]


if __name__ == '__main__':
    os.makedirs(f'{W}/move', exist_ok=True); h, *r = sys.argv[1:]
    if h == 'silence': x = np.zeros(int(float(r[0]) * 16000), np.float32); x += np.random.default_rng(1).standard_normal(len(x)).astype(np.float32) * 1e-4; r = r[1:]; h = 'silence'
    else: from align import wav; x = wav(h)
    md = (r + ['neutral'])[0]; e, a, t = play(hear(x), md, int((r + ['', '3'])[1] if len(r) > 1 else 3)); np.savez(f'{W}/move/{h}.{md.replace(":", "_")}.npz', e=e, r=a, t=t); print(h, md, e.shape, 'head °', a.std(1).round(1).tolist(), 'lips', np.abs(e[:, :, [6, 12, 14, 17, 19, 20]]).max((1, 2, 3)).round(3).tolist())
