# Mede o zoom da câmera de um clipe pela faixa prateada do moletom (a espessura da faixa = escala da imagem).
# python3 zoom_track.py CLIPE.mp4 SAIDA.json [quadro_ini quadro_fim]  (trecho em que ela fica parada, para achar o centro do zoom)
# Grava {"fps": 24, "z": [...], "c": [x, y]}: z = escala do quadro em relação ao 1º (z=1 no início) e c = ponto para onde a
# câmera aproxima. O montar.py usa isso para desfazer o zoom (a Mandy fica sempre do mesmo tamanho).
import sys, json, subprocess
import numpy as np
video, out = sys.argv[1], sys.argv[2]
a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (70, 150)
W, H = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                          '-of', 'csv=p=0', video]).decode().split(','))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-map', '0:v:0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
th, top, cx = [], [], []
for im in fr:
    im = im[:int(H * .77)].astype(int); r, g, bl = im[..., 0], im[..., 1], im[..., 2]
    s = (abs(r - bl) < 45) & (abs(r - g) < 30) & (r > 110)
    rows = np.where(s.sum(1) > 60)[0]
    runs = np.split(rows, np.where(np.diff(rows) > 3)[0] + 1); run = max(runs, key=len)
    t, bt = run[0], run[-1]; cols = np.where(s[t:bt + 1].sum(0) > (bt - t) * .5)[0]
    th.append(bt - t); top.append(t); cx.append((cols[0] + cols[-1]) / 2)
th, top, cx = map(lambda v: np.array(v, float), (th, top, cx))
med = np.array([np.median(th[max(0, i - 6):i + 7]) for i in range(len(th))])   # tira o ruído da postura
k = np.ones(9) / 9; z = np.convolve(np.pad(med, 4, mode='edge'), k, 'valid'); z = z / z[0]
best = None
for x in range(0, W, 4):
    for y in range(-200, H, 4):
        wy = y + (top[a:b] - y) / z[a:b]; wx = x + (cx[a:b] - x) / z[a:b]
        v = wy.var() + wx.var()
        if best is None or v < best[0]: best = (v, x, y)
json.dump({'fps': 24, 'z': [round(float(v), 4) for v in z], 'c': [best[1], best[2]]}, open(out, 'w'))
print(f'zoom máx {z.max():.3f}, centro {best[1:]}')
