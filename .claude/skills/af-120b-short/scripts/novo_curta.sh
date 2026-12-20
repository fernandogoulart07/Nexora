#!/bin/bash
# Cria a pasta de um curta novo a partir do modelo da skill.
# Uso: bash .claude/skills/af-120b-short/scripts/novo_curta.sh wNN-nome "NEXORA · Título" [NOME-DO-ARQUIVO] [TAG]
#   wNN-nome         pasta em out/nexora-cinco (o próximo número livre: ls out/nexora-cinco | grep '^w')
#   "NEXORA · ..."   título (vai no <title>, no ROTEIRO e no metadado do vídeo)
#   NOME-DO-ARQUIVO  nome do mp4 sem extensão (padrão: NEXORA-<Nome>-14s)
#   TAG              palavra em dourado na abertura e na assinatura (padrão: FEATURE)
set -e
SK="$(cd "$(dirname "$0")/.." && pwd)"; ROOT="$(git -C "$SK" rev-parse --show-toplevel)"; NC="$ROOT/out/nexora-cinco"
F="$1"; TITLE="${2:-NEXORA · Short}"
[ -z "$F" ] && { echo 'uso: novo_curta.sh wNN-nome "NEXORA · Título" [NOME] [TAG]'; exit 1; }
[ -e "$NC/$F" ] && { echo "já existe: $NC/$F"; exit 1; }
mkdir -p "$NC/$F/audio"
cp "$SK/template/film.html" "$SK/template/timeline.py" "$SK/template/music.py" "$SK/template/ROTEIRO.md" "$NC/$F/"
cp "$SK/template/gitignore" "$NC/$F/.gitignore"
python3 - "$NC/$F" "$F" "$TITLE" "${3:-}" "${4:-FEATURE}" <<'PY'
import os, re, sys, zlib
d, f, title, name, tag = sys.argv[1:]
word = re.sub(r'^w\d+-', '', f).replace('-', ' ').title().replace(' ', '-')
name = name or f'NEXORA-{word}-14s'
seed = zlib.crc32(f.encode()) % 9000 + 1000          # semente própria: bolhas e trilha diferentes das outras
rep = {'__TITULO__': title, '__PASTA__': f, '__NOME__': name, '__TAG__': tag, '__DUR__': '14,5', '__SEED__': str(seed)}
for fn in ('film.html', 'timeline.py', 'music.py', 'ROTEIRO.md'):
    p = os.path.join(d, fn); s = open(p).read()
    for k, v in rep.items(): s = s.replace(k, v)
    if fn == 'film.html': s = s.replace("tag: 'FEATURE'", f"tag: {tag!r}").replace("name: 'FEATURE'", f"name: {tag!r}")
    open(p, 'w').write(s)
print('nome do arquivo:', name, '· semente', seed)
PY
python3 "$NC/$F/timeline.py"
echo "pasta pronta: $NC/$F"
