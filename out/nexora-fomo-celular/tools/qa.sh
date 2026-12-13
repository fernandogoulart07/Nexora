#!/bin/bash
# QA: folha de quadros, transições e prévia no tamanho de um celular (390 px)
set -e
cd "$(dirname "$0")/../out"
V=${1:-final.mp4}
ffmpeg -v error -y -i "$V" -vf "select='not(mod(n\,45))',scale=480:-1,tile=4x4" -frames:v 1 qa_sheet.jpg
ffmpeg -v error -y -i "$V" -vf "select='between(n\,258\,282)*not(mod(n\,4))+between(n\,282\,316)*not(mod(n\,6))',scale=480:-1,tile=4x3" -frames:v 1 qa_transitions.jpg
ffmpeg -v error -y -ss 10.8 -i "$V" -frames:v 1 -vf scale=390:-1 qa_phone390.png
ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,nb_frames,bit_rate:format=duration -of compact "$V"
ffmpeg -hide_banner -i "$V" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -n 2
