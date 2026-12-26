"""Where the frames of the face (face07.py, 1024 px) fall on the photograph (bust.npz, 4 px for each pixel of the site picture), and how much of them is used. folder: the one of the picture (its f07/shift.json says how far the face was moved for the kit)"""
import numpy as np, cv2, json, os
FX0, FS = 560 + 704 - 300, 600                                                                   # corner and side of the crop, px of bust.npz
class Map:
    def __init__(s, folder='.'): q = f'{folder}/f07/shift.json'; s.on = os.path.exists(q); s.dy = json.load(open(q))['dy'] if s.on else 57; s.x0, s.y0 = FX0, 304 - s.dy
    def oval(s, h, w): y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((x - 1264) / 214, (y - 605 + s.dy) / 262); return np.clip((1.04 - r) / .16, 0, 1) * s.on
    def lay(s, im, x0, y0, k, w, h):                                                              # a 1024 px frame into a picture w × h whose corner is (x0, y0) px of bust.npz, k px of it for one of those
        q = FS / 1024 * k; return cv2.warpAffine(im, np.array([[q, 0, (s.x0 - x0) * k + q / 2 - .5], [0, q, (s.y0 - y0) * k + q / 2 - .5]], np.float32), (w, h), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
