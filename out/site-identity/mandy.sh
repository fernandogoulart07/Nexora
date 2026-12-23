#!/bin/bash
# Quadros da Mandy pré-renderizada do site a 60 qps, com transparência → $NXV_WORK/m60/<pose>/NNN.webp (~3 min)
cd "$(dirname $0)/../.."
go(){ mkdir -p $NXV_WORK/m60/$1; ffmpeg -v error -y -t 5.5 -i $(ls assets/mandy/$1-$2.*.avc.mp4) -filter_complex "[0:v]minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,format=rgb24,split[a][b];[a]crop=$3:$4:0:0[c];[b]crop=$3:$4:0:$4,format=gray[m];[c][m]alphamerge" -c:v libwebp -quality 93 -threads 1 $NXV_WORK/m60/$1/%03d.webp; }
go thinking bust 1152 804 & go present full 732 1100 & wait
