#!/bin/bash
# Renders every shot of the 3D version (resumable: existing frames are skipped).
cd "$(dirname "$0")"
for s in s1 s2a s2b s3a s3b s4 s5 s6; do
  /root/.venvs/bpy/bin/python scene3d.py $s --pct 50 --samples 14 2>&1 | grep -E "^\[|rror|Traceback"
done
echo ALLDONE
