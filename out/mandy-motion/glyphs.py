"""Contornos das fontes (OFL) para o canvas, em 3 larguras (62, 100, 125): as letras esticam na batida. Fonte sem eixo de largura = escala horizontal.
Uso: python3 glyphs.py saida.json forte.ttf[:eixos] leve.ttf[:eixos] reserva.ttf   ex.: glyphs.py data/alt.glyphs.json Kanit-Black.ttf Kanit-Medium.ttf Archivo.ttf"""
import io, json, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import uharfbuzz as hb
CH = sorted(set(" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789$.,'’!?+-–—/&:;()%×→·…#@_~≈"))
def ld(a):
    p, _, v = a.partition(':'); f = TTFont(p); return instantiateVariableFont(f, {k: float(x) for k, x in (q.split('=') for q in v.split(','))}) if v else f
def draw(f, c):
    gs, cm, u = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
    if ord(c) not in cm: return None
    p = DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(p); ops, pts = [], []
    for op, a in p.value:
        if op == 'qCurveTo':
            for i in range(len(a) - 1):
                q = a[i]; e = a[i + 1] if i == len(a) - 2 else ((a[i][0] + a[i + 1][0]) / 2, (a[i][1] + a[i + 1][1]) / 2); ops.append('Q'); pts += [*q, *e]
        elif op == 'moveTo': ops.append('M'); pts += a[0]
        elif op == 'lineTo': ops.append('L'); pts += a[0]
        elif op == 'curveTo': ops.append('C'); [pts.extend(x) for x in a]
        else: ops.append('Z')
    return ''.join(ops), [x / u for x in pts], gs[cm[ord(c)]].width / u
SX = (.8, 1., 1.13); out = {}; rs = ld(sys.argv[4] + ':wdth=100,wght=800')
for wg, a in ((900, sys.argv[2]), (600, sys.argv[3])):
    f = ld(a); G, K, falt = {}, {}, []; b = io.BytesIO(); f.save(b); font = hb.Font(hb.Face(b.getvalue())); u = f['head'].unitsPerEm
    for c in CH:
        g = draw(f, c)
        if not g: falt.append(c); g = draw(rs, c)
        G[c] = {'o': g[0], 'd': [[round(x * (s if i % 2 == 0 else 1), 4) for i, x in enumerate(g[1])] for s in SX], 'a': [round(g[2] * s, 4) for s in SX]}
    for x in CH:
        for y in CH:
            if ' ' in x + y or x in falt or y in falt: continue
            bf = hb.Buffer(); bf.add_str(x + y); bf.guess_segment_properties(); hb.shape(font, bf, {'kern': True, 'liga': False}); k = bf.glyph_positions[0].x_advance / u - G[x]['a'][1]
            if abs(k) > .002: K[x + y] = [round(k * s, 4) for s in SX]
    xs = draw(f, 'x'); hs = draw(f, 'H'); out[wg] = {'g': G, 'k': K, 'cap': max(hs[1][1::2]), 'xh': max(xs[1][1::2])}; print(wg, len(G), 'da reserva:', ''.join(falt), 'maiúscula', out[wg]['cap'], 'minúscula', out[wg]['xh'])
json.dump(out, open(sys.argv[1], 'w'), separators=(',', ':'), ensure_ascii=False)
