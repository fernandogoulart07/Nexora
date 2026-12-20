"""Verificação do master: formato, quadros, decodificação completa, áudio, legendas, faststart e quadros-chave.
Uso: python3 common/verify.py PASTA_DO_FILME t1,t2,... (quadros-chave)"""
import json, os, re, struct, subprocess, sys

FD = os.path.abspath(sys.argv[1]); TLJ = json.load(open(os.path.join(FD, 'tl.json')))
import glob; f = max(glob.glob(os.path.join(FD, 'NEXORA-*.mp4')), key=os.path.getmtime)
D = FD
HAS_SRT = os.path.exists(os.path.join(FD, 'audio', 'subs.srt'))   # curta com fala → 1 faixa de legenda; sem fala → nenhuma
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout)
v = next(s for s in pr['streams'] if s['codec_type'] == 'video')
a = next(s for s in pr['streams'] if s['codec_type'] == 'audio')
subs = [s for s in pr['streams'] if s['codec_type'] == 'subtitle']
nf = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                     '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip()
dec = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:v', '-map', '0:a', '-f', 'null', '-'], capture_output=True, text=True).stderr.strip()
err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
summ = err[err.rindex('Summary:'):]
I = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1)); TP = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1))
# átomos de topo (faststart = moov antes de mdat)
atoms = []
with open(f, 'rb') as fh:
    while True:
        h = fh.read(8)
        if len(h) < 8: break
        size, typ = struct.unpack('>I4s', h)
        if size == 1: size = struct.unpack('>Q', fh.read(8))[0]; fh.seek(size - 16, 1)
        else: fh.seek(size - 8, 1)
        atoms.append(typ.decode('latin1'))
rows = [
    ('arquivo', os.path.basename(f), True),
    ('duração', pr['format']['duration'] + ' s', abs(float(pr['format']['duration']) - TLJ['duration']) < 0.05),
    ('quadros', nf, nf == str(TLJ['frames'])),
    ('vídeo', f"{v['codec_name']} {v['profile']} {v['width']}x{v['height']} {v['r_frame_rate']} {v['pix_fmt']}",
     v['codec_name'] == 'h264' and v['width'] == 1920 and v['height'] == 1080 and v['r_frame_rate'] == '30/1' and v['pix_fmt'] == 'yuv420p'),
    ('CFR', f"avg {v['avg_frame_rate']}", v['avg_frame_rate'] == '30/1'),
    ('cor', f"{v.get('color_primaries')}/{v.get('color_transfer')}/{v.get('color_space')} {v.get('color_range')}",
     v.get('color_primaries') == 'bt709' and v.get('color_transfer') == 'bt709' and v.get('color_space') == 'bt709'),
    ('áudio', f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch {int(a.get('bit_rate', 0)) // 1000} kb/s",
     a['codec_name'] == 'aac' and a['sample_rate'] == '48000' and a['channels'] == 2),
    ('loudness', f'{I} LUFS integrados, {TP} dBTP', -16 <= I <= -14 and TP <= -1.0),
    ('legendas embutidas', f"{len(subs)} faixa(s) {subs[0]['codec_name'] if subs else ''} {subs[0].get('tags', {}).get('language', '') if subs else ''}"
     + ('' if HAS_SRT else ' (sem fala: nenhuma esperada)'), len(subs) == (1 if HAS_SRT else 0)),
    ('faststart', ' → '.join(atoms), atoms.index('moov') < atoms.index('mdat')),
    ('decodificação completa', 'sem erros' if not dec else dec[:200], not dec),
]
for k, val, ok in rows:
    print(f"{'OK ' if ok else 'FALHA'} {k:24s} {val}")
os.makedirs(os.path.join(D, 'verify'), exist_ok=True)
for t in [float(x) for x in sys.argv[2].split(',')]:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f, '-frames:v', '1', '-q:v', '3',
                    os.path.join(D, 'verify', f'k_{t:05.2f}.jpg')])
print('quadros-chave em verify/')
