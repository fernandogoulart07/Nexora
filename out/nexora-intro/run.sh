# sh run.sh one 12 → the film in 12 pieces, 4 at the same time ($NXV_WORK/pv-one); then: node rec.js one join
rm -rf $NXV_WORK/pv-$1; seq 0 $((${2:-12}-1)) | xargs -P 4 -I{} sh -c "node rec.js $1 part {}/${2:-12} > $NXV_WORK/$1-{}.log 2>&1"; ls $NXV_WORK/pv-$1 | wc -l
