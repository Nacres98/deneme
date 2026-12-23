#!/bin/bash
# Renders every shot of the 3D version (resumable: existing frames are skipped).
cd "$(dirname "$0")"
for s in v1 v2 v3 b1 b2 b3 c1 c2 c3 d1 d2 d3; do
  /root/.venvs/bpy/bin/python scene3d.py $s --pct 50 --samples 14 2>&1 | grep -E "^\[|rror|Traceback"
done
echo ALLDONE
