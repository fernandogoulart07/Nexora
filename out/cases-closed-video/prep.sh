#!/bin/bash
# What the two films are cut from, all of it already in the repository → $NXV_WORK:
#   her, from the clips of the desk of the site (assets/noir/c-*.avc.mp4: colour on top, mask below, 30 a second) → clips/<name>/0001.png …
#   the neon sign, from an earlier film (../parichka-verdict-video, its last four seconds) → clips/sign/0001.jpg … ; takes.json: how many frames each has
set -e; R="$(cd "$(dirname "$0")/../.." && pwd)"; W="$NXV_WORK"; J="{"
for n in loupe hat read no point_l photo; do mkdir -p "$W/clips/$n"; ffmpeg -v error -y -i "$R"/assets/noir/c-$n.avc.*.mp4 -filter_complex "[0]crop=720:690:0:0[c];[0]crop=720:690:0:690,format=gray[a];[c][a]alphamerge" "$W/clips/$n/%04d.png"; J="$J\"$n\":[30,$(ls "$W/clips/$n" | wc -l),\"png\"],"; done
mkdir -p "$W/clips/sign"; ffmpeg -v error -y -ss 35 -i "$R/out/parichka-verdict-video/NEXORA-Case-012-Verdict-en.mp4" -t 3.7 -vf crop=1920:760:0:0 -q:v 2 "$W/clips/sign/%04d.jpg"
echo "$J\"sign\":[60,$(ls "$W/clips/sign" | wc -l),\"jpg\"]}" > "$W/takes.json"; cp "$R"/assets/noir/o-paper.*.webp "$W/paper.webp"; cat "$W/takes.json"
