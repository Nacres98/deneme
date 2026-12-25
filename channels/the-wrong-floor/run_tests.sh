#!/bin/bash
# usage: run_tests.sh a b c d  -> set tests + sheet
cd "$(dirname "$0")"; P=/root/.venvs/bpy/bin/python
for j in "$@"; do $P test_set.py $j > tests/set_$j.log 2>&1 & done; wait
for j in "$@"; do grep -h -A9 Traceback tests/set_$j.log | tail -5; grep -H "^T " tests/set_$j.log; done
cd tests; python3 ../sheet.py m.jpg 4 440 $(for j in "$@"; do echo set_$j.png; done)
