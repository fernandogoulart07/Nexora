"""Monta o vídeo da demonstração: quadros do screencast (tempo real) + música NEXORA FM do site + voz gravada nos instantes
reais, com a música abaixando enquanto a Mandy fala (0,55 → 0,2, como no site). Uso: python3 mix.py PASTA SAIDA.mp4"""
import json, os, subprocess, sys
import numpy as np
D, OUT = sys.argv[1], sys.argv[2]
E = json.load(open(os.path.join(D, 'events.json')))
fr = E['frames']; ts0 = fr[0]['ts']; end_ts = fr[-1]['ts'] + 1.2
dur = end_ts - ts0
# vídeo: cada quadro dura até o próximo
lst = os.path.join(D, 'frames.txt')
with open(lst, 'w') as f:
    for a, b in zip(fr, fr[1:] + [{'fn': fr[-1]['fn'], 'ts': end_ts}]):
        f.write(f"file '{a['fn']}'\nduration {max(0.001, b['ts'] - a['ts']):.4f}\n")
    f.write(f"file '{fr[-1]['fn']}'\n")
SR = 48000; N = int(dur * SR) + SR
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
voice = np.zeros((N, 2), np.float32); env = np.ones(N, np.float32); seen = set()
# fim real de cada fala: a próxima parada do mesmo arquivo (a fala foi cortada) ou o fim do arquivo
stops = [(v['t'] / 1000 - ts0, v['u']) for v in E['vo'] if v.get('stop')]
for v in E['vo']:
    if v.get('stop'): continue
    u = v['u'].split('127.0.0.1:8765/')[-1]; t = v['t'] / 1000 - ts0
    if (u, round(t, 1)) in seen or t < 0: continue
    seen.add((u, round(t, 1)))
    a = load(os.path.join(ROOT, u)) * 0.565
    cut = [st for st, su in stops if su == v['u'] and st > t]
    if cut and (cut[0] - t) * SR < len(a):
        n = int((cut[0] - t) * SR); fade = min(n, int(.03 * SR)); a = a[:n]; a[n - fade:] *= np.linspace(1, 0, fade)[:, None]
    i = int(t * SR); j = min(N, i + len(a)); voice[i:j] += a[:j - i]
    # abaixa a música: rampa de 0,25 s, volta 0,6 s depois da fala
    r = int(.25 * SR); k = min(N, j + int(.6 * SR))
    env[i:k] = np.minimum(env[i:k], .2 / .55)
    env[max(0, i - r):i] = np.minimum(env[max(0, i - r):i], np.linspace(1, .2 / .55, i - max(0, i - r)))
    env[k:k + r] = np.minimum(env[k:k + r], np.linspace(.2 / .55, 1, len(env[k:k + r])))
    print(f"{t:6.2f}s  {v['d']:.2f}s  {u}")
mus_f = os.path.join(D, 'music.f32')
if not os.path.exists(mus_f):
    subprocess.run(['node', os.path.join(ROOT, 'out/nexora-cinco/w80-radio/render_station.js'), 'NEXORA FM', str(int(dur) + 3), mus_f], check=True)
m = np.fromfile(mus_f, np.float32).reshape(-1, 2)[:N]
mus = np.zeros((N, 2), np.float32); mus[:len(m)] = m
# entra devagar no começo e sai no fim
fi = int(1.0 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(1.5 * SR); e0 = int(dur * SR); mus[e0 - fo:e0] *= np.linspace(1, 0, fo)[:, None]; mus[e0:] = 0
mix = mus * 0.5 * env[:, None] + voice  # música 6 dB abaixo do site, para a fala ficar clara no vídeo
mix = np.tanh(mix * 1.0) * .98
mix = mix[:int(dur * SR)]
wav = os.path.join(D, 'mix.f32'); mix.astype(np.float32).tofile(wav)
print('pico', float(np.abs(mix).max()), 'rms', float(np.sqrt((mix ** 2).mean())))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', wav,
                '-vf', 'scale=1920:1080:flags=lanczos,fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19',
                '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', OUT], check=True)
print('ok', OUT, f'{dur:.1f}s')
