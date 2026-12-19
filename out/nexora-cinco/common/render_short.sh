#!/bin/bash
# Uso (de qualquer pasta): common/render_short.sh PASTA NOME "TÍTULO" [mux]   (mux = só junta de novo, sem renderizar)   · precisa do servidor: python3 -m http.server 8161 em out/nexora-cinco
# timeline.py → tl.json; music.py → audio/mix.wav; aqui: 3 partes em paralelo, junta e faz o mux (AAC 256k, faststart).
set -e
cd "$(dirname "$0")/.."
F=$1; NAME=$2; TITLE=$3
read FR DUR < <(python3 -c "import json;t=json.load(open('$F/tl.json'));print(t['frames'],t['duration'])")
export NODE_PATH=$(npm root -g)
mkdir -p $F/out
P=$(( (FR + 2) / 3 ))
if [ "$4" != "mux" ]; then
for i in 0 1 2; do
  a=$(( i * P )); b=$(( (i + 1) * P )); [ $b -gt $FR ] && b=$FR
  node common/render.js $F video $F/out/part$i.mp4 $a $b > $F/out/log$i.txt 2>&1 &
done
wait
printf "file 'part0.mp4'\nfile 'part1.mp4'\nfile 'part2.mp4'\n" > $F/out/parts.txt
fi
ffmpeg -v error -y -f concat -safe 0 -i $F/out/parts.txt -c copy $F/out/video.mp4
# com fala: legenda SRT (common/short_srt.py) entra como faixa separada; a fala também está gravada na imagem
SUB=(); SUBM=()
[ -f $F/audio/subs.srt ] && SUB=(-i $F/audio/subs.srt) && SUBM=(-map 2:s -c:s mov_text -metadata:s:s:0 language=eng)
ffmpeg -v error -y -i $F/out/video.mp4 -i $F/audio/mix.wav "${SUB[@]}" -map 0:v -map 1:a "${SUBM[@]}" -c:v copy -c:a aac -b:a 256k -ar 48000 -ac 2 \
  -metadata title="$TITLE" -metadata:s:a:0 language=eng -t $DUR -movflags +faststart $F/$NAME.mp4
echo pronto $F/$NAME.mp4
