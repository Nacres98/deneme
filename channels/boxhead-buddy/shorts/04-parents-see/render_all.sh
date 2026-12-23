#!/bin/bash
# Renders every shot of the 3D version (resumable: existing frames are skipped).
cd "$(dirname "$0")"
for s in p1 i1 p2 i2 p3 i3a i3b i3c i3d i3e p4 i4; do
  /root/.venvs/bpy/bin/python scene3d.py $s --pct 50 --samples 14 2>&1 | grep -E "^\[|rror|Traceback"
done
echo ALLDONE
