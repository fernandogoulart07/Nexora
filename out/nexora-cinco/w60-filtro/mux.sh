#!/bin/bash
# Junta as partes gravadas pelo rec.js (mesmos parâmetros de codificação, sem recodificar) com a mixagem (audio/mix_<idioma>.wav, NXLANG=pt|en).
# Uso: ./mux.sh SAIDA.mp4 parte1.mp4 parte2.mp4 ...
set -e
OUT=$1; shift
L=$(mktemp); for f in "$@"; do echo "file '$(readlink -f "$f")'" >> "$L"; done
ffmpeg -v error -y -f concat -safe 0 -i "$L" -i "${MIX:-$(dirname "$0")/audio/mix_${NXLANG:-pt}.wav}" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 \
  -movflags +faststart -shortest "$OUT"
rm -f "$L"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,nb_frames -of compact "$OUT"
