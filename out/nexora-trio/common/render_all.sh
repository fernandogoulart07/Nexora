#!/bin/bash
# Uso: common/render_all.sh PASTA_DO_FILME
# Renderiza todos os quadros em 3 partes paralelas, junta e faz o mux com a mixagem e as legendas (SRT em inglês).
set -e
cd "$(dirname "$0")/.."
F=$1
read FR DUR NAME TITLE < <(python3 -c "
import json,importlib.util,sys
sp=importlib.util.spec_from_file_location('s','$F/script.py');S=importlib.util.module_from_spec(sp);sp.loader.exec_module(S)
print(S.FRAMES, S.DURATION, S.NAME, getattr(S,'TITLE','NEXORA').replace(' ','_'))")
export NODE_PATH=$(npm root -g)
mkdir -p $F/out
P=$(( (FR + 2) / 3 ))
for i in 0 1 2; do
  a=$(( i * P )); b=$(( (i + 1) * P )); [ $b -gt $FR ] && b=$FR
  node common/render.js $F video $F/out/part$i.mp4 $a $b > $F/out/log$i.txt 2>&1 &
done
wait
printf "file 'part0.mp4'\nfile 'part1.mp4'\nfile 'part2.mp4'\n" > $F/out/parts.txt
ffmpeg -v error -y -f concat -safe 0 -i $F/out/parts.txt -c copy $F/out/video.mp4
ffmpeg -v error -y -i $F/out/video.mp4 -i $F/audio/mix.wav -i $F/$NAME.en.srt \
  -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 \
  -c:s mov_text -metadata:s:s:0 language=eng -metadata:s:s:0 title="English" -disposition:s:0 0 \
  -metadata:s:a:0 language=eng -metadata title="${TITLE//_/ }" \
  -t $DUR -movflags +faststart $F/$NAME.mp4
echo pronto $F/$NAME.mp4
