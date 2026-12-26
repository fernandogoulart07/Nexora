#!/bin/bash
# What the film is cut from, all of it already in the repository → $NXV_WORK:
#   her, from the clips of the desk of the site (assets/noir/c-*.avc.mp4: colour on top, mask below, 30 a second) → clips/<name>/0001.png …
#   the neon sign, from the film before this one (../parichka-verdict-video, its last four seconds) → clips/sign/0001.jpg …
set -e; R="$(cd "$(dirname "$0")/../.." && pwd)"; W="$NXV_WORK"
for n in loupe hat; do mkdir -p "$W/clips/$n"; ffmpeg -v error -y -i "$R"/assets/noir/c-$n.avc.*.mp4 -filter_complex "[0]crop=720:690:0:0[c];[0]crop=720:690:0:690,format=gray[a];[c][a]alphamerge" "$W/clips/$n/%04d.png"; done
mkdir -p "$W/clips/sign"; ffmpeg -v error -y -ss 35 -i "$R/out/parichka-verdict-video/NEXORA-Case-012-Verdict-en.mp4" -t 3.7 -vf crop=1920:760:0:0 -q:v 2 "$W/clips/sign/%04d.jpg"
cp "$R"/assets/noir/o-paper.*.webp "$W/paper.webp"; ls "$W/clips/loupe" | wc -l; ls "$W/clips/hat" | wc -l; ls "$W/clips/sign" | wc -l
