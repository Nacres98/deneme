#!/bin/bash
# stills.sh <fraction> shots...  : one still per shot on 4 workers, then a sheet
cd "$(dirname "$0")/episodes/${EP:-01-thirteen-and-a-half}"; Q=$1; shift
for k in 0 1 2 3; do /root/.venvs/bpy/bin/python shots.py "$@" --still $Q --part $k/4 --pct ${PCT:-33} --samples ${SMP:-8} > build_${k}.log 2>&1 & done; wait
grep -h -A9 '^SHOT\|^Traceback' build_?.log | tail -40; grep -h tot build_?.log | awk '{u+=$4;t+=$6;n++}END{print n,"upd",u/n,"tot",t/n}'; rm -f build_?.log
python3 ../../sheet.py build/sheet.jpg ${COLS:-6} ${CW:-300} $(for s in "$@"; do for f in ${Q//,/ }; do echo build/stills/${s}_$f.png; done; done)
