#!/bin/bash
# Renders every shot of the 3D version (resumable: existing frames are skipped).
cd "$(dirname "$0")"
for s in y2000 y2026 y2050; do
  /root/.venvs/bpy/bin/python scene3d.py $s --pct 50 --samples 14 2>&1 | grep -E "^\[|rror|Traceback"
done
echo ALLDONE
