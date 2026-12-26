#!/bin/bash
# queue.sh JOB … : the pictures of light, one after the other.  set:NAME:SPP  |  m:NAME:FOLDER:CX:CY:WIDTH:ASPECT:RESX:SPP       S = work folder, PY = python with bpy
O=$(cd $(dirname $0) && pwd); . $S/env.sh
for j in "$@"; do IFS=: read k n a b c d e f g <<< "$j"; out=$S/nxo/$([ $k = set ] && echo set || echo m)_$n; [ -s $out.npz ] && continue
  if [ $k = set ]; then $PY -W ignore $O/set.py $n $S/film/$n.exr 1 $a > $S/film/$n.log 2>&1; $PY $O/light.py $S/film/$n.exr $out.npz >> $S/film/$n.log 2>&1; rm -f $S/film/$n.exr
  else cd $S/$a; $PY -W ignore $O/mandy.py $S/film/m$n.exr $b $c $d $e $f $g > $S/film/m$n.log 2>&1; $PY $O/light.py $S/film/m$n.exr $out.npz >> $S/film/m$n.log 2>&1; rm -f $S/film/m$n.exr; fi; echo "$j $(date +%T)" >> $S/queue.log; done
