#!/bin/sh
# Masters de 120 qps dos clipes (base do montar.py): sh masters.sh PASTA_TRABALHO
W=${1:-/tmp/nxfm-work}; mkdir -p "$W"; cd "$(dirname "$0")"
for p in g01:g01_fones_curtindo_dancando.mp4 g02:g02_metal_original.mp4 g03:g03_aku_original.mp4; do
  n=${p%%:*}; f=${p#*:}
  [ -s "$W/${n}_120.mp4" ] || ffmpeg -v error -y -i "$f" -map 0:v:0 -an \
    -vf "minterpolate=fps=120:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:vsbmc=1:scd=none" \
    -c:v libx264 -crf 10 -preset veryfast -pix_fmt yuv420p "$W/${n}_120.mp4" &
done; wait
