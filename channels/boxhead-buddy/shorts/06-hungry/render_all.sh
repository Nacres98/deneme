#!/bin/bash
# Renders every shot of #06 (resumable: existing frames are skipped).
cd "$(dirname "$0")"
for s in m1 m2 d1 d2 g1 g2 g3; do
  /root/.venvs/bpy/bin/python scene3d.py $s --pct 50 --samples 14 2>&1 | grep --line-buffered -E "^\[|rror|Traceback"
done
echo ALLDONE
