#!/bin/bash
# sheet.sh <out.jpg> t1,t2,...: contact sheet of stills
d=$(mktemp -d); IFS=, read -ra a <<<"$2"; n=${#a[@]}; for k in 0 1 2; do q=(); for((i=k;i<n;i+=3)); do q+=("${a[i]}"); done; [ ${#q[@]} -gt 0 ] && node render.js still $d "$(IFS=,;echo "${q[*]}")" & done; wait
ffmpeg -nostdin -loglevel error -y -pattern_type glob -i "$d/*.jpg" -vf "scale=300:-1,tile=6x$(((n+5)/6))" -frames:v 1 -q:v 3 "$1"; rm -rf "$d"
