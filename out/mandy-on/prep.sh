# every loop the two films use, four at a time: ./prep.sh OUT
printf '%s\n' "fomo wave 4.2@0.7" "fomo thinking 5" "alt finger_up 4.6" "alt present 4.6" "fomo invite 5.6" "alt invite 5.6" "fomo point 3.4" | xargs -P 4 -I{} sh -c "python3 mandy.py {} $1"
