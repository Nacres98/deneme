#!/bin/bash
# Waits for the running render parts to end, then reports how many frames exist.
cd "$(dirname "$0")"; while pgrep -f "render.py mh_bored.*part" >/dev/null; do sleep 10; done; find build/frames2/mh_* -name '*.png' | wc -l; grep -h "FAILED\|Error" build/r?.log
