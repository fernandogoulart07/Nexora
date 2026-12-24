#!/bin/sh
# sheet.sh FILM beats… → prev/sheet_FILM.jpg
cd "$(dirname "$0")"; f=$1; shift; NXV_WORK=${NXV_WORK:-/tmp/claude-0/s/001448646692/scratchpad/hw} timeout 110 node rec.js preview $f $(echo "$@" | tr ' ' ','); l=""; for b in "$@"; do l="$l prev/${f}_b$b.jpg"; done; montage $l -tile 2x -geometry 960x540+4+4 -background '#333' prev/sheet_$f.jpg
