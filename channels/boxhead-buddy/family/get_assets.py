"""Download CC0 textures (t) or glTF props (m) from polyhaven.com; run inside build/tex: python3 -I ../../get_assets.py t laminate_floor_02 ..."""
import json,sys,subprocess,os
from concurrent.futures import ThreadPoolExecutor
def c(u,o=None):
    a=["curl","-sf","-m","50","-A","asset-fetch/1.0",u]; 
    if o: os.makedirs(os.path.dirname(o),exist_ok=True); return subprocess.run(a+["-o",o]).returncode
    return json.loads(subprocess.run(a,capture_output=True).stdout)
J=[]
kind=sys.argv[1]
for n in sys.argv[2:]:
    assert n.replace("_","").replace("-","").isalnum(); f=c("https://api.polyhaven.com/files/"+n)
    if kind=="t":
        for k in ("Diffuse","nor_gl","Rough"):
            if k in f: J.append((f[k]["1k"]["jpg"]["url"],f"t/{n}/{k}.jpg"))
    else:
        if "gltf" not in f: print("no gltf",n,list(f)); continue
        g=f["gltf"]["1k"]["gltf"]; J.append((g["url"],f"m/{n}/{n}.gltf"))
        for p,v in g["include"].items():
            assert ".." not in p and not p.startswith("/"); J.append((v["url"],f"m/{n}/{p}"))
with ThreadPoolExecutor(6) as p: r=list(p.map(lambda j:c(*j),J))
print(kind,len(J),"failed",[j[1] for j,x in zip(J,r) if x])
