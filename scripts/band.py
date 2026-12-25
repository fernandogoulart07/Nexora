"""A banda no site (25/12/2026): a música dos filmes, tocada por instrumentos gravados (out/mandy-files-music), no lugar da JAZZ LOUNGE gerada no navegador e na página MANDY FILES.
O dono: "a musica do site tambem eu queria colcoar essa do video que é mais completa e menos repetitiva". Chave 'banda'. Desligada, voltam as duas músicas de antes.
Os arquivos (assets/band/, um por trecho) só são baixados enquanto alguém ouve; o tocador é o band.js. Aplicado antes do bloco do MANDY FILES (que usa nxBdStation, se existir)."""
import json
from pathlib import Path

import features

ROOT = Path(__file__).resolve().parents[1]
STATION = '''{ const i = NXR.st.findIndex(x => x.n === "JAZZ LOUNGE"); i >= 0 && (NXR.st[i] = nxBdStation({n: "JAZZ LOUNGE"}, NXR.st[i])); }'''


def apply(html):
    d = json.loads((ROOT / 'data/band.json').read_text())
    for k, f in d['f'].items():
        for p in f.values():
            if not (ROOT / p).exists():
                raise SystemExit(f'band: falta {p} (python3 out/mandy-files-music/suite.py encode)')
            f[p.rsplit('.', 1)[1]] = '/' + p
    js = (ROOT / 'scripts/band.js').read_text()
    js = js.replace('/*BAND*/', json.dumps(d, separators=(',', ':'))).replace('/*STATION*/', STATION)
    return features.once_any(html, [('function P(e,t,n=!0,a){', js + '\nfunction P(e,t,n=!0,a){')], 'band')
