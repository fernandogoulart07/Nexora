#!/bin/sh
# ./make.sh alt NEXORA-Mandy-on-Altcoinist-en → imagem + som → arquivo final
set -e; node rec.js video $1; ffmpeg -v error -y -i work/v_$1.mp4 -i audio/$1.mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -maxrate 20M -bufsize 30M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -aac_coder fast -b:a 256k -shortest -movflags +faststart $2.mp4; ls -la $2.mp4
