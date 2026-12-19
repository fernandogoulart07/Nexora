#!/bin/bash
# Renderiza o vídeo em N pedaços paralelos e junta (sem áudio): bash render_all.sh PASTA_TEMP saida.mp4
set -e; cd "$(dirname "$0")"; TMP=$1; OUT=$2; N=4
for k in $(seq 0 $((N-1))); do node render.js $k $N $TMP/c$k.mp4 & done; wait
: > $TMP/list.txt; for k in $(seq 0 $((N-1))); do echo "file '$TMP/c$k.mp4'" >> $TMP/list.txt; done
ffmpeg -y -v error -f concat -safe 0 -i $TMP/list.txt -c copy $OUT && echo "joined $OUT"
