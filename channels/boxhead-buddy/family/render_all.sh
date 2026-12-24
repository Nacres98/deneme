#!/bin/bash
# Render the beats of the given videos (default: all) with 4 single-thread workers; finished frames are skipped, so it can be re-run.
cd "$(dirname "$0")"; mkdir -p build/lock; rm -rf build/lock/*
L=$(python3 -c "import plan,sys; print(*[i for s in (sys.argv[1:] or plan.VIDEOS) for i,_ in plan.shots(s)])" "$@")
work(){ for n in $L; do mkdir build/lock/$n 2>/dev/null || continue; /root/.venvs/bpy/bin/python render.py $n > build/$n.log 2>&1; echo "$(date +%T) $n $(ls build/frames/$n | wc -l)" >> build/done.txt; done; }
for w in 1 2 3 4; do work & done; wait
