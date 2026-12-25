"""Pictures for the film from what the site already has. python3 pics.py dance NAME … → CLIPS/d-NAME/0000.webp (30 a second, with transparency); python3 pics.py lamp → SITE/lamp/0000.jpg (60 a second)"""
import json, os, subprocess, sys
import cv2, numpy as np
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../..'); W = os.environ['NXV_WORK']; cv2.setNumThreads(1)
if sys.argv[1] == 'lamp':
    os.makedirs(W + '/site/lamp', exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.6', '-i', R + '/out/mandy-intro/MANDY-FILES-Opening-1-The-Lamp.mp4', '-t', '8.6', '-vf', 'fps=60', '-q:v', '2', '-start_number', '0', W + '/site/lamp/%04d.jpg'], check=True)
else:
    L = json.load(open(R + '/data/fm_loops.json')); L = L.get('loops', L)
    for n in sys.argv[2:]:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/{L[n]["avc"]}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{R}/{L[n]["avc"]}'], capture_output=True, text=True).stdout.strip().split(',')
        w, H = int(p[0]), int(p[1]); h = H // 2; F = np.frombuffer(raw, np.uint8).reshape(-1, H, w, 3); os.makedirs(f'{W}/clips/d-{n}', exist_ok=True)
        for i, f in enumerate(F):
            f = f.astype(np.float32) / 255; a0 = f[h:, :, 0]; a = np.clip((a0 - .02) / .96, 0, 1); q = cv2.blur(a, (3, 3)); a = np.clip((a * .4 + q * .6 - .14) / .8, 0, 1); c = np.minimum(f[:h] / np.maximum(a0, .02)[..., None], 1); c = np.where(a[..., None] > .01, c, 0)
            cv2.imwrite(f'{W}/clips/d-{n}/{i:04d}.webp', (np.dstack([c, a]) * 255).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 93])
        print(n, len(F), w, h)
