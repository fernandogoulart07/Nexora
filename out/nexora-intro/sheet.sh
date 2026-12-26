# sh sheet.sh one 2 → $NXV_WORK/one-sheet.jpg: the previews side by side, 2 per row
cd $NXV_WORK/prev && n=$(ls $1-*.jpg | wc -l) && ffmpeg -v error -y -pattern_type glob -i "$1-*.jpg" -vf "scale=$((1920/$2)):-1,tile=$2x$((($n+$2-1)/$2))" -frames:v 1 ../$1-sheet.jpg
