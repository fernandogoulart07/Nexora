"""light.py IN.exr OUT.npz: every light of the set on its own, cleaned (Open Image Denoise).   light.py look OUT.npz PIC.jpg 'dict(n0=1, back=.6)' …: the lights added up, as film sees them."""
import sys, numpy as np, OpenEXR, oidn, cv2
from concurrent.futures import ThreadPoolExecutor
def HDR(f):                                                                                                     # the Python package does not reach this switch: without it every light brighter than white is cut
    import ctypes, glob, os; L = ctypes.CDLL(sorted(glob.glob(os.path.dirname(oidn.__file__) + '/lib*/libOpenImageDenoise.so*'))[0]); q = (L.oidnSetFilterBool if hasattr(L, 'oidnSetFilterBool') else L.oidnSetFilter1b); q.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]; q.restype = None; q(f, b'hdr', True)
def load(p):
    f = OpenEXR.File(p); D = {}
    for q in f.parts:
        for k, c in q.channels.items(): D[k.replace('ViewLayer.', '').replace('Combined_', 'L_')] = c.pixels
    return D
def clean(D):
    h, w = D['Combined'].shape[:2]; F = lambda a: np.ascontiguousarray(a, np.float32); al = F(np.clip(D['Denoising Albedo'], 0, 1)); nk = [k for k in D if k.startswith('Denoising Normal')][0]; n = D[nk]; n = F(n if n.ndim == 3 else np.dstack([n, n * 0, n * 0])); O = {}; d = oidn.NewDevice(); oidn.CommitDevice(d)
    for k in [k for k in D if k.startswith('L_')]:
        c = F(D[k]); s = max(1e-6, float(c.max()) / 60 if float(np.percentile(c, 99.5)) * 60 < float(c.max()) else float(np.percentile(c, 99.5))); c = F(c / s); o = np.zeros_like(c); f = oidn.NewFilter(d, 'RT'); oidn.SetSharedFilterImage(f, 'color', c, oidn.FORMAT_FLOAT3, w, h); oidn.SetSharedFilterImage(f, 'albedo', al, oidn.FORMAT_FLOAT3, w, h)
        if n.shape[2] == 3 and D[nk].ndim == 3: oidn.SetSharedFilterImage(f, 'normal', n, oidn.FORMAT_FLOAT3, w, h)
        oidn.SetSharedFilterImage(f, 'output', o, oidn.FORMAT_FLOAT3, w, h); HDR(f); oidn.CommitFilter(f); oidn.ExecuteFilter(f); e = oidn.GetDeviceError(d)
        O[k[2:]] = np.maximum(o * s, 0).astype(np.float16)
    print('oidn', e); O['z'] = D['Depth.Z'].astype(np.float32); O['a'] = D['Combined'][..., 3].astype(np.float32); return O
def film(c, ex=1.):                                                                                              # a soft shoulder that lets very bright colours go to white, as film does
    c = np.maximum(c * ex, 0); M = np.array([[.84, .11, .05], [.06, .86, .08], [.05, .13, .82]], np.float32); c = c @ M.T; c = np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1); return np.clip(c, 0, 1) ** (1 / 2.2)
if __name__ == '__main__':
    if sys.argv[1] == 'look':
        Z = np.load(sys.argv[2]); P = []
        for e in sys.argv[4:]:
            W = eval(e); ex = W.pop('ex', 1.); b = W.pop('b', 0); c = sum(Z[k].astype(np.float32) * v for k, v in W.items())
            if b: c = cv2.GaussianBlur(c, (0, 0), b)
            g = sum(cv2.GaussianBlur(np.minimum(c, 40), (0, 0), s * c.shape[1] / 1920) * w for s, w in ((6, .05), (24, .035), (90, .025))); P.append((film(c * .92 + g, ex)[..., ::-1] * 255).astype(np.uint8))
        n = 1 if len(P) == 1 else 2; P += [P[0] * 0] * (-len(P) % n); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(P[i:i + n]) for i in range(0, len(P), n)]), [cv2.IMWRITE_JPEG_QUALITY, 93])
    else: np.savez(sys.argv[2], **clean(load(sys.argv[1])))
