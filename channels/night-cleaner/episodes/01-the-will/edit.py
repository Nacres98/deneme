"""Episode 1 edit: python3 episodes/01-the-will/edit.py (run in channels/night-cleaner). Clips and sounds in build/hf."""
import subprocess, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=Path(__file__).resolve().parents[2]; B=R/'build/hf'; O=R/'build/ep01'; O.mkdir(parents=True,exist_ok=True); FT=R.parents[1]/'assets/fonts'
W,H,FPS,SR=1080,1920,24,44100
# id, clip, in, out, extra video filter, label, captions[(from,to,text)], sounds[(file,at,gain dB)]
S=[
(1,'v_grok',0,2.7,'','DAY 1 OF 10',[(1.0,2.6,'Clean it.')],[('au/01.mp3',1.05,0),('au/fx_pour.mp3',0,8)]),
(2,'v02',0,3.9,'','DAY 1 OF 10',[(.25,1.1,"Don't react."),(1.5,3.3,'You own this building.')],[('au/02.mp3',0,0),('au/fx_hit.mp3',2.65,-4)]),
(3,'v03',.3,2.7,'reverse,','',[],[('au/fx_hit.mp3',0,-9)]),
(4,'v04',.2,4.2,'','',[(.6,2.9,'Two sugars, like always.')],[('au/04.mp3',-.2,0),('au/fx_cup.mp3',0,8)]),
(5,'v05f',.1,3.5,'','THE NEXT NIGHT',[(.5,1.7,'...Artie?')],[('au/05.mp3',-.1,0)]),
(6,'v06b',0,3.5,'crop=iw*0.89:ih*0.89:0:ih*0.06,','THE NEXT MORNING',[(.2,1.7,'Billionaire Arthur Vale'),(1.7,3.4,'was found dead last night.')],[('au/06.mp3',.2,-2)]),
(7,'v07',.15,4.75,'','THE NEXT MORNING',[(1.75,3.05,"That's not a billionaire."),(3.05,4.6,"That's my friend.")],[('au/07.mp3',1.75,0),('au/fx_cloth.mp3',.1,14),('au/fx_hit.mp3',.25,-6)]),
(8,'v08',.1,4.3,'','DAY 1 OF 10',[(.5,1.9,'You missed a spot.')],[('au/08.mp3',-.1,0),('au/fx_steps.mp3',1.9,4)]),
(9,'v09',.1,9.2,'','DAY 1 OF 10',[(.4,2.15,'He left you fifty-one percent.'),(2.2,3.4,'Two rules.'),(3.5,4.35,'Tell no one.'),(4.4,5.95,'And find out who killed him.'),(6.1,6.95,'Killed him?'),(7.0,8.8,'You have ten days.')],[('au/09a.mp3',-.1,0),('au/09b.mp3',6.0,0),('au/09c.mp3',6.9,0),('au/fx_hit.mp3',5.5,-9)]),
(10,'v10',.4,4.6,'','DAY 1 OF 10',[(.3,1.2,'Why me?'),(1.8,3.7,'Nobody looks at the cleaner.')],[('au/10a.mp3',-.4,0),('au/10b.mp3',1.5,0)]),
(11,'v11',0,3.3,'','DAY 1 OF 10',[],[('au/fx_paper.mp3',0,10),('au/fx_hit.mp3',.45,-5)]),
(12,'v12',0,3.6,'','DAY 1 OF 10',[],[('v12.mp4',0,2)]),
]
BIG={3:'TWO NIGHTS EARLIER'}; TAIL=1.1
def sh(*a): subprocess.run([str(x) for x in a],check=True)
def text(path,t,size,y,x=None,sp=0,col=(255,255,255),alpha=255,font='Montserrat.ttf',plate=False):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=ImageFont.truetype(str(FT/font),size)
    if 'Montserrat' in font: f.set_variation_by_axes([700])
    d=ImageDraw.Draw(im); ws=[d.textlength(c,font=f) for c in t] if sp else [d.textlength(t,font=f)]; tw=sum(ws)+sp*(len(ws)-1); x=(W-tw)/2 if x is None else x
    if plate: d.rounded_rectangle((x-20,y-8,x+tw+20,y+size*1.28),12,fill=(8,14,17,165))
    def draw(dr,c):
        q=x
        for ch,w in zip(t if sp else [t],ws): dr.text((q,y),ch,font=f,fill=c); q+=w+sp
    s=Image.new('RGBA',(W,H),(0,0,0,0)); draw(ImageDraw.Draw(s),(0,0,0,235)); s=s.filter(ImageFilter.GaussianBlur(7)); im=Image.alpha_composite(im,s); im=Image.alpha_composite(im,s)
    l=Image.new('RGBA',(W,H),(0,0,0,0)); draw(ImageDraw.Draw(l),col+(alpha,)); Image.alpha_composite(im,l).save(path)
def pcm(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout; return np.frombuffer(r,np.float32).copy()
GOLD=(246,214,150); N=[round((s[3]-s[2])*FPS) for s in S]; T=[sum(N[:i])/FPS for i in range(len(N)+1)]; total=T[-1]+TAIL
mix=np.zeros(int(total*SR)+SR); parts=[]; procs=[]
for (n,c,a,b,vf,lab,caps,snd),t0,nf in zip(S,T,N):
    ov=[]; 
    if lab: p=O/f'l{n}.png'; text(p,lab,40,118,x=72,sp=3,plate=True,col=GOLD,font='BigShoulders-Bold.ttf'); ov.append((p,0,99))
    if n in BIG: p=O/f'b{n}.png'; text(p,BIG[n],92,820,sp=8,col=GOLD,font='BigShoulders-Bold.ttf'); ov.append((p,.15,99))
    p=O/'wm.png'; text(p,'ODD DOOR STUDIOS',26,1660,sp=4,alpha=150,font='BigShoulders-Bold.ttf'); ov.append((p,0,99))
    for k,(x,y,t) in enumerate(caps): p=O/f'c{n}_{k}.png'; text(p,t,50,1400); ov.append((p,x,y))
    cmd=['ffmpeg','-v','error','-y','-threads','2','-ss',a,'-to',b,'-i',B/f'{c}.mp4']
    for p,_,_ in ov: cmd+=['-i',p]
    fc=f'[0:v]{vf}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.45:5:5:0,setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=1[v0]'
    for i,(p,x,y) in enumerate(ov): fc+=f";[v{i}][{i+1}:v]overlay=enable='between(t,{x},{y})'[v{i+1}]"
    out=O/f's{n:02d}.mp4'; parts.append(out); cmd+=['-filter_complex',fc,'-map',f'[v{len(ov)}]','-frames:v',nf,'-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-video_track_timescale','12288',out]
    procs.append(subprocess.Popen([str(x) for x in cmd]))
    if len(procs)==3: [q.wait() for q in procs]; procs=[]
    for f,at,g in snd:
        w=pcm(B/f); s=int(round((t0+at)*SR)); cut=max(0,int(round(-at*SR))) if at<0 else 0; w=w[cut:]; s+=cut
        lim=int((T[S.index(next(z for z in S if z[0]==n))+1])*SR)-s
        if 'fx_hit' not in f: w=w[:max(0,lim)]
        k=min(len(w),int(.012*SR)); w[:k]*=np.linspace(0,1,k); k=min(len(w),int(.06*SR)); w[-k:]*=np.linspace(1,0,k)
        v=w*10**(g/20)
        if '/0' in f or '/1' in f: v*=.075/max(1e-6,np.sqrt(np.mean(w[np.abs(w)>.02]**2)))*1.6 if (np.abs(w)>.02).any() else 1
        v=v[:len(mix)-s]; mix[s:s+len(v)]+=v
[q.wait() for q in procs]
p=O/'end.png'; text(p,'TO BE CONTINUED',84,880,sp=8,col=GOLD,font='BigShoulders-Bold.ttf')
sh('ffmpeg','-v','error','-y','-f','lavfi','-i',f'color=black:s={W}x{H}:r={FPS}:d={TAIL}','-i',p,'-filter_complex',"[0:v][1:v]overlay=enable='gte(t,0.25)'",'-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-video_track_timescale','12288',O/'send.mp4'); parts.append(O/'send.mp4')
(O/'l.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
mix=mix[:int(total*SR)]
# very quiet, dark room tone (below 180 Hz, no hiss) so the gaps are not dead silent
r=np.random.RandomState(3).normal(0,1,len(mix)); F=np.fft.rfft(r); q=np.fft.rfftfreq(len(r),1/SR); F*=1/(1+(q/90)**4); r=np.fft.irfft(F,len(r)); r*=.0035/r.std(); r[int(T[-1]*SR):]=0; mix+=r
(O/'m.f32').write_bytes(mix.astype('<f4').tobytes())
GAIN='5.8'
sh('ffmpeg','-v','error','-y','-f','f32le','-ar',SR,'-ac','1','-i',O/'m.f32','-af','highpass=f=45,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160,acompressor=threshold=-16dB:ratio=3:attack=4:release=120:makeup=2.4,alimiter=limit=0.9:level=false,volume='+GAIN+'dB,alimiter=limit=0.84:level=false,aresample=48000','-ac','2',O/'m.wav')
sh('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',O/'l.txt','-i',O/'m.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',f'{total:.3f}',O/'ep01.mp4')
print([round(t,2) for t in T],round(total,2))
