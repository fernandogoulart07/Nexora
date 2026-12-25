#!/bin/sh
# Her pictures take half an hour to make (faces.py, shot.js). They are kept here as small films, the picture on top and its cut-out below.
#   NXV_WORK=… sh masters.sh pack | unpack      (the paper pieces, the shadow on the glass and the pictures of the site are in masters/ as they are)
cd "$(dirname "$0")" && mkdir -p masters "$NXV_WORK/clips"
if [ "$1" = pack ]; then
  for c in open match; do ffmpeg -v error -y -framerate 30 -i "$NXV_WORK/clips/$c/%04d.webp" -filter_complex "[0:v]format=rgba,split[a][b];[b]alphaextract,format=gray,format=rgb24[m];[a]premultiply=inplace=1,format=rgb24[p];[p][m]vstack,scale=out_color_matrix=bt709:out_range=pc,format=yuv444p" -c:v libx264 -preset slow -crf 14 -color_range pc -colorspace bt709 "masters/$c.mp4"; done
  ffmpeg -v error -y -framerate 30 -i "$NXV_WORK/clips/match-flame/%04d.webp" -vf "scale=out_color_matrix=bt709:out_range=pc,format=yuv444p" -c:v libx264 -crf 12 -color_range pc -colorspace bt709 masters/match-flame.mp4
  for d in clips/turn paper office; do mkdir -p "masters/$(basename $d)"; cp "$NXV_WORK/$d"/*.webp "masters/$(basename $d)/" 2>/dev/null; done
  for f in home home-h lady with empty; do ffmpeg -v error -y -i "$NXV_WORK/office/$f.png" -q:v 2 "masters/office/$f.jpg"; done
else
  for c in open match; do mkdir -p "$NXV_WORK/clips/$c"; ffmpeg -v error -y -i "masters/$c.mp4" -filter_complex "[0:v]scale=in_color_matrix=bt709:in_range=pc,format=rgb24,split[a][b];[a]crop=iw:ih/2:0:0[p];[b]crop=iw:ih/2:0:ih/2,format=gray[m];[p][m]alphamerge,unpremultiply=inplace=1,format=rgba" -start_number 0 -c:v libwebp -quality 95 "$NXV_WORK/clips/$c/%04d.webp"; done
  mkdir -p "$NXV_WORK/clips/match-flame" "$NXV_WORK/clips/turn" "$NXV_WORK/paper" "$NXV_WORK/office"; ffmpeg -v error -y -i masters/match-flame.mp4 -start_number 0 -c:v libwebp -quality 95 "$NXV_WORK/clips/match-flame/%04d.webp"; cp masters/turn/* "$NXV_WORK/clips/turn/"; cp masters/paper/* "$NXV_WORK/paper/"
  for f in home home-h lady with empty; do ffmpeg -v error -y -i "masters/office/$f.jpg" "$NXV_WORK/office/$f.png"; done
fi
