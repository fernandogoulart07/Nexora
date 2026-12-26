# sh shot.sh spot 1.75,2.3 3.2,4.3 → the pictures, each group by its own browser, side by side in $NXV_WORK/spot-sheet.jpg (COLS=2)
N=$1; shift; rm -f $NXV_WORK/prev/$N-*; for g in "$@"; do timeout 110 node rec.js $N preview $g 2>&1 | grep -v Driver & done; wait; sh sheet.sh $N ${COLS:-2}
