#!/bin/bash
# Renderiza os 1.740 quadros em 3 partes paralelas, junta, e mixa com o áudio e as legendas.
set -e
cd "$(dirname "$0")"
export NODE_PATH=$(npm root -g)
mkdir -p out
node render.js video out/part0.mp4 0 580 > out/log0.txt 2>&1 &
node render.js video out/part1.mp4 580 1160 > out/log1.txt 2>&1 &
node render.js video out/part2.mp4 1160 1740 > out/log2.txt 2>&1 &
wait
printf "file 'part0.mp4'\nfile 'part1.mp4'\nfile 'part2.mp4'\n" > out/parts.txt
ffmpeg -v error -y -f concat -safe 0 -i out/parts.txt -c copy out/video.mp4
ffmpeg -v error -y -i out/video.mp4 -i audio/mix.wav -i NEXORA-Mandy-Elysium-EN.srt \
  -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 \
  -c:s mov_text -metadata:s:s:0 language=eng -metadata:s:s:0 title="English" -disposition:s:0 0 \
  -metadata:s:a:0 language=eng -metadata title="NEXORA · Mandy · Elysium snapshot (Dec 08, 2026)" \
  -t 58 -movflags +faststart NEXORA-Mandy-Elysium-58s.mp4
echo pronto
