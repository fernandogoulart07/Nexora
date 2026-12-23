#!/bin/bash
# Junta a imagem ($NXV_WORK/<idioma>.mp4) com uma trilha: som.sh en aaa → NEXORA-Survive-The-Filter-en-aaa.mp4
ffmpeg -v error -y -i $NXV_WORK/$1.mp4 -i $NXV_WORK/mix-$2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$(dirname $0)/NEXORA-Survive-The-Filter-$1-$2.mp4"
