"""Where the head of Mandy is in her loops of the site: turn, nod, tilt, size and place, every frame, by the motion model of the kit.
NXV_MODELS=… python3 head.py OUT.json wave present …   → {pose: {fps, f: [[pitch, yaw, roll, scale, x, y] …]}} in pixels of the bust (1152 × 804)"""
import json, os, subprocess, sys
import cv2, numpy as np, onnxruntime as ort
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); M = os.environ['NXV_MODELS']; so = ort.SessionOptions(); so.intra_op_num_threads = 1; me = ort.InferenceSession(f'{M}/live_portrait_motion_extractor.onnx', so, providers=['CPUExecutionProvider'])
print([(o.name, o.shape) for o in me.get_outputs()], file=sys.stderr); L = json.load(open(ROOT + '/data/mandy_loops.json'))['loops']; out = {}
def deg(v): v = np.asarray(v).reshape(-1); e = np.exp(v - v.max()); e /= e.sum(); return float((e * np.arange(66)).sum() * 3 - 97.5) if len(v) == 66 else float(v[0])
for p in sys.argv[2:]:
    e = L[p]['bust']; w, h = e['w'], e['h']; f = f'{ROOT}/{e["avc"]}'; fps = eval(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; F = np.frombuffer(raw, np.uint8).reshape(-1, h * 2, w, 3); R = []
    for q in F:
        c, a = q[:h].astype(np.float32) / 255, q[h:, :, :1].astype(np.float32) / 255; ys, xs = np.where(a[:230, 380:760, 0] > .5); top = ys.min(); cx = 380 + np.median(xs[ys < top + 90]); side = 300; x0, y0 = cx - side / 2, top - 34
        im = c * a + .32 * (1 - a); A = np.float32([[256 / side, 0, -x0 * 256 / side], [0, 256 / side, -y0 * 256 / side]]); i = cv2.warpAffine(im, A, (256, 256), flags=cv2.INTER_AREA, borderValue=(.32, .32, .32)); o = dict(zip([z.name for z in me.get_outputs()], me.run(None, {me.get_inputs()[0].name: i.transpose(2, 0, 1)[None]})))
        t = o['translation' if 'translation' in o else 't'].reshape(-1); R.append([deg(o['pitch']), deg(o['yaw']), deg(o['roll']), float(np.asarray(o['scale']).reshape(-1)[0]) * side / 2, x0 + (t[0] + 1) * side / 2, y0 + (t[1] + 1) * side / 2])
    R = np.array(R); g = np.exp(-.5 * (np.arange(-4, 5) / 1.5) ** 2); g /= g.sum(); R = np.stack([np.convolve(np.pad(v, 4, 'edge'), g, 'valid') for v in R.T], 1); out[p] = dict(fps=fps, f=np.round(R, 3).tolist()); print(p, len(R), fps, R[::max(1, len(R) // 5)].round(1).tolist())
json.dump(out, open(sys.argv[1], 'w'))
