"""c0/c1 (the hand over black) + m0/m1 (its outline) → cursor0.png, cursor1.png with transparency, the finger tip at the same point; NXV_WORK, after cursor.js"""
import cv2, numpy as np, json, os
W = os.environ['NXV_WORK'] + '/'; tips = json.load(open(W + 'tips.json')); H = 460; S = 2.6; out = []
for i in (0, 1):
    c = cv2.imread(f'{W}c{i}.png')[:, :, :3].astype(np.float32); m = cv2.imread(f'{W}m{i}.png')[:, :, :3].astype(np.float32).mean(2) / 255; m = (m > .5).astype(np.float32)
    # the edge of the outline is hard: soften it a little and pull the colour of the glove outwards
    k = np.ones((5, 5), np.uint8); a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.4); w = cv2.erode(m, k); col = np.where(w[..., None] > 0, c, 0); f = cv2.GaussianBlur(col, (0, 0), 6) / np.maximum(cv2.GaussianBlur(w, (0, 0), 6), 1e-4)[..., None]; col = np.where(w[..., None] > 0, c, f)
    # the arm fades out at its end
    yy = np.arange(1080)[:, None]; a = a * np.clip((1076 - yy) / 90, 0, 1); x, y = tips[0]; x0, y0 = int(x) - 260, int(y) - 60; M = np.float32([[1, 0, -x0], [0, 1, -y0]]); sz = (1300, 1080)
    P = cv2.warpAffine(np.dstack([col * a[..., None], a * 255]), M, sz, flags=cv2.INTER_LINEAR); q = (int(sz[0] / S), int(sz[1] / S)); P = cv2.resize(P, q, interpolation=cv2.INTER_AREA); al = P[..., 3:4] / 255; rgb = np.where(al > .004, P[..., :3] / np.maximum(al, .004), 0)
    cv2.imwrite(f'{os.path.dirname(os.path.abspath(__file__))}/cursor{i}.png', np.dstack([rgb.clip(0, 255), P[..., 3]]).astype(np.uint8)); out.append([(tips[0][0] - x0) / S, (tips[0][1] - y0) / S])
print(out, q)
