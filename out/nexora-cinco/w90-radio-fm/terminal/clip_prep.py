# Prepara quadros de uma animação da Mandy para o terminal NEXORA FM (teste dos clipes que o dono manda).
# python3 clip_prep.py VIDEO PASTA ESCALA QUADRO...  → PASTA/NNN.webp (sem fundo, já na escala) e imprime ml/mt/mh
# O fundo sai com IA (rembg, modelo isnet-general-use: pip install "rembg[cpu]"). A posição usa o 1º quadro do clipe
# (topo da cabeça em y=96 e centro da cabeça em x=520 no terminal), igual para todos os quadros: a câmera do clipe é parada.
import sys, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
video, out, K, frames = sys.argv[1], sys.argv[2], float(sys.argv[3]), [int(x) for x in sys.argv[4:]]
os.makedirs(out, exist_ok=True); S = new_session('isnet-general-use'); tmp = tempfile.mkdtemp()
def frame(n):
    f = f'{tmp}/{n:03d}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'select=eq(n\\,{n})', '-frames:v', '1', f], check=True)
    im = Image.open(f).convert('RGB'); return im, remove(im, session=S, only_mask=True).convert('L')
im0, a0 = frame(0); A = np.asarray(a0) > 128
top = int(np.where(A.sum(1) > 3)[0][0]); hc = np.where(A[top:top + 150].any(0))[0]; hx = (hc[0] + hc[-1]) / 2
print(f'ml={round(520 - hx * K)} mt={round(96 - top * K)} mh={round(im0.height * K)}')
for n in frames:
    im, a = frame(n)
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))  # encolhe 1 px e suaviza a borda
    W, H = round(im.width * K), round(im.height * K)
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)); im.putalpha(a.resize((W, H), Image.LANCZOS))
    im.save(f'{out}/{n:03d}.webp', quality=90, method=5)
