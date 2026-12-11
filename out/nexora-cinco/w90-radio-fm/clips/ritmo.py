# Mede o "tranco" dos clipes gerados por IA e grava a correção de tempo usada pelo montar.py.
#
#   python3 ritmo.py VIDEO SAIDA.json [--forca 1.0]
#
# Alguns clipes (g04, g05) saem do gerador com o movimento em rajadas: a cada 4 quadros (6 vezes por segundo) há um
# quadro que anda bem mais que os outros (até 1,5×), e a fase da rajada muda no meio do clipe. Isso dá a sensação de
# "engasgo" mesmo depois da interpolação para 120/240 qps.
#
# Aqui o movimento entre quadros vizinhos é medido (diferença média da imagem em tons de cinza), dividido pela média
# local exata de 2 ciclos (o que sobra é só o padrão de 4 quadros), e o padrão de cada fase é estimado numa janela
# gaussiana que anda pelo clipe. O peso de cada intervalo (w) diz quanto tempo ele deve ocupar: o intervalo que anda
# mais ganha mais tempo, então a velocidade na tela fica igual. Acelerações de verdade (batidas, pulos) são mais longas
# que 4 quadros e não são achatadas. O montar.py lê "ritmo" no edl.json e refaz o tempo de origem de cada quadro.
import json, subprocess, argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('video'); ap.add_argument('saida')
ap.add_argument('--forca', type=float, default=1.0, help='0 = sem correção, 1 = correção completa')
ap.add_argument('--sigma', type=float, default=10.0, help='largura da janela, em quadros')
A = ap.parse_args()

w0, h0 = 196, 292
fps = float(eval(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate',
                                          '-of', 'csv=p=0', A.video]).decode().strip()))
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', A.video, '-map', '0:v:0', '-vf', f'scale={w0}:{h0}', '-f', 'rawvideo',
                               '-pix_fmt', 'gray', '-'])
fr = np.frombuffer(raw, np.uint8).reshape(-1, h0, w0).astype(float)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))                          # movimento do intervalo i (quadro i → i+1)
n = len(d)

k9 = np.array([.5, 1, 1, 1, 1, 1, 1, 1, .5]) / 8                            # média exata de 2 ciclos de 4
loc = np.convolve(np.pad(d, 4, mode='edge'), k9, 'valid')
r = d / np.maximum(loc, 1e-3)

idx = np.arange(n); T = np.zeros((n, 4))
for i in range(n):
    g = np.exp(-.5 * ((idx - i) / A.sigma) ** 2) * (loc > .15)              # parte quase parada não conta
    for k in range(4):
        m = (idx % 4) == k
        T[i, k] = (g[m] * r[m]).sum() / max(g[m].sum(), 1e-6) if g[m].sum() > 1e-3 else 1
T /= T.mean(axis=1, keepdims=True)
w = np.clip(T[idx, idx % 4] ** A.forca, .55, 1.8)

ph = [round(float(T[i, :].argmax())) for i in range(0, n, 24)]
print(f'{A.video}: {n} intervalos, {fps:g} qps · fase da rajada a cada 1 s: {ph}')
print('peso por fase (média):', ' '.join(f'{w[(idx % 4) == k].mean():.2f}' for k in range(4)), f'· mín {w.min():.2f} máx {w.max():.2f}')
json.dump({'fps': fps, 'forca': A.forca, 'w': [round(float(x), 4) for x in w],
           'movimento': [round(float(x), 3) for x in d]}, open(A.saida, 'w'))
print('gravado', A.saida)
