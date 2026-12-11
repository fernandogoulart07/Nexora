#!/bin/sh
# Masters de interpolação dos clipes (base do montar.py): sh masters.sh PASTA_TRABALHO
# O montar.py gera sozinho os que faltam (120 ou 240 qps, conforme "master_fps" no edl.json, e os masters dos loops);
# este script só os gera antes, sem montar nada.
W=${1:-/tmp/nxfm-work}; mkdir -p "$W"; cd "$(dirname "$0")"
python3 montar.py edl.json "$W/_saida" --work "$W" --so-masters && rmdir "$W/_saida" 2>/dev/null; true
