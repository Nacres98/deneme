import subprocess,json,concurrent.futures as cf
S=dict(pour=('Coffee pouring in a thin stream onto a hard marble floor, close, small wet splashes, dry room, clean recording, no hiss',3),
cloth=('Heavy velvet cloth sliding down and landing softly on a marble floor, large quiet hall, clean, no hiss',3),
steps=('Slow leather dress shoes walking away on marble floor in a quiet office, six steps, clean, no hiss',3.5),
paper=('One sheet of thick paper unfolded gently in the hands, close, soft, clean, no hiss',1.5),
handle=('Metal lever door handle slowly pressed down, small creak then one firm latch click, close, quiet room, clean, no hiss',2),
hit=('Single deep soft cinematic low drum hit with short dark tail, no melody, clean',2.5),
cup=('Hot coffee poured from a thermos into a ceramic mug, short and cosy, close, clean, no hiss',2))
def g(k):
    t,d=S[k]; r=subprocess.run(['curl','-s','-m','90','-w','%{http_code}','-o',f'au/fx_{k}.mp3','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.6))],capture_output=True,text=True); return k,r.stdout
with cf.ThreadPoolExecutor(3) as e: print(list(e.map(g,S)))
