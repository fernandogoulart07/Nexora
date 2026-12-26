#!/bin/bash
# hero.sh WIDTH SPP : her close-up, every light on its own, eyes open and eyes shut → hero.npz, hero_shut.npz (2064 64: about twenty minutes; 688 22: a trial, one minute).   S = work folder, PY = python with bpy; run it in S/hd
O=$(cd $(dirname $0) && pwd); . $S/env.sh; W=${1:-2064}; N=${2:-64}
one() { $PY -W ignore $O/hero.py $1.exr $2 $N all $3 > $1.log 2>&1 && $PY $O/../light.py $1.exr $1.new.npz >> $1.log 2>&1 && mv $1.new.npz $1.npz; rm -f $1.exr; }
one hero "468 190 344 1.00290698 $W"; one hero_shut "473 167.5 170 .3529411765 $((W * 170 / 344))" shut
