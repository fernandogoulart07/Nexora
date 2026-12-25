#!/bin/bash
# all the pieces of the site, three at a time: NXV_WORK=… bash record.sh [names]
cd "$(dirname "$0")"; printf '%s\n' ${@:-intro wal top rad dev rej out scan term files c008 c011 c012 c007 fm road phone} | xargs -P 3 -I{} sh -c 'node site.js rec {} > "$NXV_WORK/rec_{}.log" 2>&1; tail -1 "$NXV_WORK/rec_{}.log"'
