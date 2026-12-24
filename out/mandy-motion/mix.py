"""Som final: audio/<v>.wav (trilha) + efeitos do próprio site no volume real, bem discretos → audio/<v>.mix.wav (−14 LUFS). Uso: python3 mix.py alt|dip|fomo"""
import json, re, subprocess, sys
import numpy as np
from scipy.io import wavfile
v = sys.argv[1]; sr, m = wavfile.read(f'audio/{v}.wav'); m = m.astype(np.float64) / 32768
def fx(n, t, g=1.):
    x = np.fromfile(f'audio/sfx/{n}.f32', np.float32).reshape(-1, 2); i = int(t * sr); k = min(len(x), len(m) - i); m[i:i + k] += x[:k] * g
if v == 'alt':
    for i in range(7): fx('tick', 24.25 + .5 * i)          # cada cartão
    for i in range(4): fx('token', 30.5 + i)               # cada confirmação
    fx('chime', 40)                                        # clique no botão
else:
    for n, t, *g in json.load(open(f'data/{v}.beat.json')).get('sfx', []): fx(n, t, *g)
wavfile.write(f'audio/{v}.pre.wav', sr, np.clip(m, -1, 1).astype(np.float32))
F = 'loudnorm=I=-14:TP=-1.2:LRA=9'; r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'audio/{v}.pre.wav', '-af', F + ':print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', r).group())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'audio/{v}.pre.wav', '-af', f"{F}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", '-ar', '48000', f'audio/{v}.mix.wav'])
print(j['input_i'], '->', [l.strip() for l in subprocess.run(['ffmpeg', '-hide_banner', '-i', f'audio/{v}.mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n')[-14:] if 'I:' in l or 'Peak:' in l])
