"""Mede início/fim reais da fala (RMS) e o volume de cada take."""
import json, subprocess, sys, glob, os
import numpy as np
def load(p):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout
    return np.frombuffer(raw, np.float32)
for p in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else 'audio/takes/*.mp3')):
    x = load(p); hop=480
    r = np.sqrt(np.convolve(x**2, np.ones(hop)/hop, 'same'))[::hop]
    db = 20*np.log10(r+1e-9); thr = db.max()-38
    on = np.argmax(db>thr)*hop/48000; off = (len(db)-np.argmax(db[::-1]>thr))*hop/48000
    j = json.load(open(p[:-4]+'.json')); n=len(j['text'].split())
    w=j['words']
    print(f"{os.path.basename(p)}: total {len(x)/48000:.2f}s fala {on:.2f}-{off:.2f} ({off-on:.2f}s, {60*n/(off-on):.0f} ppm) pico {20*np.log10(np.abs(x).max()):.1f} dBFS rms {20*np.log10(np.sqrt((x**2).mean())):.1f}  align {w[0][1]:.2f}-{w[-1][2]:.2f}")
