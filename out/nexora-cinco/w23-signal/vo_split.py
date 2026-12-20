"""Separa a fala gravada (audio/vo_a) em duas frases com um silêncio no meio → audio/vo_b.wav + vo_b.json.
"Found one." cai na trava do token (ato 1); "Sending it to the community." termina antes do clique em SEND (ato 2).
Uso: python3 vo_split.py CORTE SILENCIO   (corte em segundos dentro da gravação; silêncio a inserir)"""
import json, os, subprocess, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(D, 'audio')
cut, gap = float(sys.argv[1]), float(sys.argv[2]); SR = 48000
src = os.path.join(A, 'vo_a.wav') if os.path.exists(os.path.join(A, 'vo_a.wav')) else os.path.join(A, 'vo_a.mp3')   # o .wav não vai para o git
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32); i = int(cut * SR)
fade = int(.01 * SR); a = x[:i].copy(); b = x[i:].copy(); a[-fade:] *= np.linspace(1, 0, fade); b[:fade] *= np.linspace(0, 1, fade)
y = np.concatenate([a, np.zeros(int(gap * SR), np.float32), b])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', os.path.join(A, 'vo_b.wav')], input=y.tobytes(), check=True)
J = json.load(open(os.path.join(A, 'vo_a.json')))
J['words'] = [[w, round(s + (gap if s >= cut else 0), 3), round(e + (gap if s >= cut else 0), 3)] for w, s, e in J['words']]
J['split'] = dict(cut=cut, gap=gap)
json.dump(J, open(os.path.join(A, 'vo_b.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', round(len(y) / SR, 3), 's', J['words'][1], J['words'][-1])
