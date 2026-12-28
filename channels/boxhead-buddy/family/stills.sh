#!/bin/bash
# Low-res stills of several beats, 4 at a time, on one sheet: stills.sh out.jpg "beat t,t" "beat t" ...
O=$1; shift; PY_=/root/.venvs/bpy/bin/python; F=""
printf '%s\n' "$@" | xargs -P${P:-4} -L1 bash -c 'rm -rf build/stills/$0; '$PY_' render.py $0 --still $1 --samples ${S:-6} --pct ${PCT:-34} --look > build/st_$0.log 2>&1; grep -h -B4 Error build/st_$0.log'
python3 - "$O" "$@" <<'PY'
import sys
from PIL import Image,ImageDraw
L=[]
for a in sys.argv[2:]:
    n,ts=a.split()
    for t in ts.split(","):
        try: i=Image.open(f"build/stills/{n}/t{float(t):.2f}.png").convert("RGB"); ImageDraw.Draw(i).text((6,6),f"{n} {t}",fill="yellow"); L.append(i)
        except Exception as e: print(e)
w,h=L[0].size; c=min(int(__import__("os").environ.get("C",6)),len(L)); o=Image.new("RGB",(c*w,-(-len(L)//c)*h)); [o.paste(i,(k%c*w,k//c*h)) for k,i in enumerate(L)]; o.save(sys.argv[1])
PY
