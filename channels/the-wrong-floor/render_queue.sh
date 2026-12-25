#!/bin/bash
# Final frames for several episodes, one worker per core: ./render_queue.sh <worker 0-3> <pid to wait for, or 0> <episode folder>...
k=$1; p=$2; shift 2; cd "$(dirname "$0")"
while [ "$p" != 0 ] && kill -0 "$p" 2>/dev/null; do sleep 10; done
for e in "$@"; do mkdir -p episodes/$e/build/logs; (cd episodes/$e && nice -n 15 /root/.venvs/bpy/bin/python shots.py all --part $k/4 --pct 50 --samples 6 > build/logs/f$k.log 2>&1); done
