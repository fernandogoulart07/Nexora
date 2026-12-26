#!/bin/bash
# prep.sh b04 FOLDER : everything a picture needs before it can be lit (about 8 minutes)
O=$(cd $(dirname $0) && pwd); mkdir -p $2 && cd $2; for i in 0 1 2; do python3 $O/photo.py up $1 $i 3 & done; wait; python3 $O/photo.py join $1 && python3 $O/photo.py normals full top head && python3 $O/geo.py && python3 $O/strands.py && echo ready
