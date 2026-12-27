#!/bin/bash
# Rendered frames of beats on one sheet: sheet.sh out.jpg step width beat...
python3 - "$@" <<'P'
import sys,glob
from PIL import Image,ImageDraw
o,st,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
for b in sys.argv[4:]:
    for f in sorted(glob.glob(f"build/frames2/{b}/f*.png"))[::st]:
        i=Image.open(f).convert("RGB"); i=i.resize((w,i.height*w//i.width)); ImageDraw.Draw(i).text((4,4),b[3:]+f[-8:-4],fill="yellow"); L.append(i)
c=min(8,len(L)); h=L[0].height; S=Image.new("RGB",(c*w,-(-len(L)//c)*h)); [S.paste(i,(k%c*w,k//c*h)) for k,i in enumerate(L)]; S.save(o)
P
