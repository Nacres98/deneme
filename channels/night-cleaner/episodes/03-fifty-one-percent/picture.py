"""python3 picture.py shots | final"""
import sys,subprocess,numpy as np,cv2
from multiprocessing import Pool
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cut
R=Path(__file__).resolve().parents[2]; B=R/'build/hf3'; O=R/'build/ep03'; O.mkdir(parents=True,exist_ok=True); FT=R.parents[1]/'assets/fonts'
W,H,FPS=1080,1920,24; cv2.setNumThreads(1)
def writer(p,crf,preset='veryfast',extra=()): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*extra,'-c:v','libx264','-preset',preset,'-crf',str(crf),'-pix_fmt','yuv420p',str(p)],stdin=subprocess.PIPE)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def shot(s):
    c=cv2.VideoCapture(str(B/f"{s['clip']}.mp4")); F=[]
    while 1:
        ok,f=c.read()
        if not ok: break
        F.append(f)
    h,w=F[0].shape[:2]; dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gy,gx=np.mgrid[0:h,0:w].astype(np.float32); cache={}
    def at(tc):
        x=min(max(tc*FPS,0),len(F)-1.001); i=int(x); a=x-i
        if a<.06: return F[i]
        if a>.94: return F[i+1]
        if i not in cache:
            cache.clear(); g0,g1=[cv2.cvtColor(F[j],cv2.COLOR_BGR2GRAY) for j in(i,i+1)]; cache[i]=(dis.calc(g0,g1,None),dis.calc(g1,g0,None))
        f01,f10=cache[i]
        p=cv2.remap(F[i],gx-a*f01[...,0],gy-a*f01[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=cv2.remap(F[i+1],gx-(1-a)*f10[...,0],gy-(1-a)*f10[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(p,1-a,q,a,0)
    wr=writer(O/f"{s['k']}.mp4",11)
    for n in range(s['n']):
        t=n/FPS; A=s['A']; k=max(i for i,a in enumerate(A) if a[0]<=t+1e-6); a=A[k]; b=A[min(k+1,len(A)-1)]
        if b[2]=='j' or b[0]<=a[0]: tc=a[1]+(t-a[0])
        else: tc=a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])
        f=at(tc); z=[q for q in s['Z'] if q[0]<=t+1e-6][-1]; Zm=z[1]*(1+.012*(t-z[0]))
        cw=min(w,h*9/16)/Zm; ch=cw*16/9; x0=min(max(z[2]*w-cw/2,0),w-cw); y0=min(max(z[3]*h-ch/2,0),h-ch)
        if z[1]==1.0: y0=(h-ch)*.45; x0=(w-cw)/2
        M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        bl=cv2.GaussianBlur(f,(0,0),1.6); f=cv2.addWeighted(f,1.45,bl,-.45,0); wr.stdin.write(f.tobytes())
    wr.stdin.close(); wr.wait(); return s['k'],s['n']
def text(t,size,y,x=None,sp=0,col=(255,255,255),alpha=255,font='Montserrat.ttf',plate=False,blur=7):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=ImageFont.truetype(str(FT/font),size)
    if 'Mont' in font: f.set_variation_by_axes([700])
    d=ImageDraw.Draw(im); ws=[d.textlength(c,font=f) for c in t] if sp else [d.textlength(t,font=f)]; tw=sum(ws)+sp*(len(ws)-1); x=(W-tw)/2 if x is None else x
    if plate: d.rounded_rectangle((x-20,y-8,x+tw+20,y+size*1.28),12,fill=(8,14,17,150))
    def dr(D,c):
        q=x
        for ch,w in zip(t if sp else [t],ws): D.text((q,y),ch,font=f,fill=c); q+=w+sp
    s=Image.new('RGBA',(W,H),(0,0,0,0)); dr(ImageDraw.Draw(s),(0,0,0,235)); s=s.filter(ImageFilter.GaussianBlur(blur)); im=Image.alpha_composite(Image.alpha_composite(im,s),s)
    l=Image.new('RGBA',(W,H),(0,0,0,0)); dr(ImageDraw.Draw(l),col+(alpha,)); a=np.asarray(Image.alpha_composite(im,l)).astype(np.float32)
    ys=np.where(a[...,3].any(1))[0]; y0,y1=ys[0],ys[-1]+1; return y0,y1,a[y0:y1,:,2::-1],a[y0:y1,:,3:]/255
def put(f,T,op=1.0):
    y0,y1,c,a=T; a=a*op; f[y0:y1]=(f[y0:y1]*(1-a)+c*a).astype(np.uint8); return f
def zoom(f,z,cx=.5,cy=.5,blur=0):
    M=np.float32([[z,0,W*cx*(1-z)],[0,z,H*cy*(1-z)]]); o=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if blur>0:
        acc=o.astype(np.float32)
        for i in range(1,6):
            zz=1+blur*i/5; M=np.float32([[zz,0,W*cx*(1-zz)],[0,zz,H*cy*(1-zz)]]); acc+=cv2.warpAffine(o,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        o=(acc/6).astype(np.uint8)
    return o
def mix(a,b,x): return cv2.addWeighted(a,1-x,b,x,0)
def final():
    S,T=cut.build(); caps=[cv2.VideoCapture(str(O/f"{s['k']}.mp4")) for s in S]; GOLD=(246,214,150); BS='BigShoulders-Bold.ttf'
    lab={s['lab']:text(s['lab'],40,118,x=72,sp=3,col=GOLD,font=BS,plate=True) for s in S if s['lab']}; cp={c[2]:text(c[2],54,1390) for s in S for c in s['C']}
    l1=text('ODD DOOR STUDIOS',112,1330,sp=12,col=(255,236,196),font=BS,blur=12); l2=text('EVERY DOOR HIDES A STORY',44,1475,sp=9,col=(255,236,196),font=BS)
    wm=text('ODD DOOR STUDIOS',26,1660,sp=4,alpha=140,font=BS); e1=text('NOBODY LOOKS AT THE CLEANER',74,850,sp=5,col=GOLD,font=BS); e2=text('EPISODE 4 IS NEXT',46,965,sp=6,col=(215,222,224),font=BS)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.30*np.clip(np.hypot((xx-W/2)/W*1.15,(yy-H*.47)/H*1.05)-.38,0,1)*1.6)[...,None].astype(np.float32)
    rng=np.random.RandomState(5); G=[cv2.resize(rng.normal(0,1.7,(H//2,W//2)).astype(np.float32),(W,H))[...,None] for _ in range(6)]
    warm={'stair':(1.0,1,1.0),'cart':(.985,1,1.015),'name':(1.02,1,.985)}
    line=(1-.16*((yy%6)<2))[...,None].astype(np.float32)
    HIT=next(a[0] for a in S[0]['A'] if abs(a[1]-5.36)<1e-6)
    N=round(T*FPS); wr=writer(O/'pic.mp4',16,'fast'); 
    for n in range(N):
        t=n/FPS; act=[i for i,s in enumerate(S) if round(s['t0']*FPS)<=n<round(s['t0']*FPS)+s['n']]; fr=[]
        for i in act:
            ok,f=caps[i].read(); fr.append(f)
        if not act: 
            f=np.zeros((H,W,3),np.uint8); q=t-(T-cut.TAIL)
            if q>.3: put(f,e1,ease((q-.3)/.25)); put(f,e2,ease((q-.5)/.25))
            wr.stdin.write(f.tobytes()); continue
        for j,i in enumerate(act):
            s=S[i]
            if s['k'] in warm: fr[j]=np.clip(fr[j]*np.float32(warm[s['k']]),0,255).astype(np.uint8)
        i=act[-1]; s=S[i]; u=t-s['t0']; k,d=s['tr']; f=fr[-1]
        if len(act)==2:
            x=(u+.5/FPS)/d; a=fr[0]
            if k=='dissolve': f=mix(a,f,ease(x))
            elif k=='light':
                L=np.full_like(f,(170,225,255)); f=mix(a,L,ease(x*2)) if x<.5 else mix(L,f,ease(x*2-1))
            elif k in('zoom','zoom2','into'):
                cx,cy=dict(zoom=(.42,.24),zoom2=(.42,.80),into=(.88,.45))[k]
                if x<.5: e=(x*2)**2; f=zoom(a,1+e*(1.6 if k!='into' else 2.6),cx,cy,.25*e)
                else: e=(2-2*x)**2; f=zoom(f,1+.35*e,.5,.5,.2*e)
                if k=='zoom': g=max(0,1-abs(x-.5)*2.6); f=mix(f,np.full_like(f,(150,215,255)),.75*g)
                if k=='into': g=max(0,1-abs(x-.5)*3); f=(f*(1-.9*g)).astype(np.uint8)
            elif k=='tape':   # the warm memory turns into the cold recording, then we pull back out of the monitor
                g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32); cold=np.clip(g*np.float32((1.12,1.0,.86))*line,0,255); e=ease(x*2.2)
                a=(a*(1-e)+cold*e).astype(np.uint8)
                if .30<x<.62: a=np.roll(a,int(26*np.sin(n*7.1)),1); a[(n*137)%(H-160):][:90]=np.roll(a[(n*137)%(H-160):][:90],60,1)
                y=ease((x-.5)/.5); f=mix(zoom(a,1.0),zoom(f,1+1.35*(1-y),.60,.52,.12*(1-y)),ease((x-.45)/.2))
            elif k=='whip':
                e=ease(x); sh=int(H*e); bl=int(20+240*np.sin(np.pi*min(1,x))); st=np.vstack([a,f])[sh:sh+H]; f=cv2.blur(st,(1,bl))
        # dips: previous shot fades in its last part, this one comes up
        nx=S[i+1] if i+1<len(S) else None
        if nx and nx['tr'][0] in('black','dip'):
            r=s['t0']+s['n']/FPS-t; h=nx['tr'][1]/2
            if r<h: f=(f*max(0,r/h)).astype(np.uint8)
        if k in('black','dip') and u<d/2: f=(f*ease((u+.02)/(d/2))).astype(np.uint8)
        if s['k']=='gone':   # lamps come back in steps
            f=np.clip(f*[.10,.55,.25,1][sum(u>=q for q in(.10,.17,.25))],0,255).astype(np.uint8)
        if s['k']=='room40' and u>1.0:   # somebody's shadow falls over the page from the top
            e=ease((u-1.0)/.9); edge=H*(1.15*e-.08); m=(1/(1+np.exp((yy-edge-.18*(xx-W/2))/60)))[...,None]; f=(f*(1-.62*m)).astype(np.uint8)
        if s['k']=='name' and u>s['n']/FPS-.5: f=(f*ease((s['n']/FPS-u)/.5)).astype(np.uint8)
        for tag,at in (('hook',HIT),):   # his fist hits the table
            if s['k']==tag and 0<=u-at<.35: am=9*np.exp(-(u-at)*9); f=zoom(f,1.02); f=np.roll(f,(int(am*np.sin(u*95)),int(am*np.cos(u*80))),(0,1))
        f=np.clip(f*vig+(G[n%6] if s['k']!='logo' else G[n%6]*.6),0,255).astype(np.uint8)
        if s['k']=='logo':
            op=ease((u-.35)/.35)*ease((2.3-u)/.25); put(f,l1,op); put(f,l2,ease((u-.6)/.35)*ease((2.3-u)/.25))
        else: put(f,wm)
        if s['lab'] and (len(act)==1 or u>d*.6): put(f,lab[s['lab']],1 if S[i-1]['lab']==s['lab'] else ease((u-.1)/.25))
        c=[c for c in s['C'] if c[0]<=u<c[1]]
        if c: put(f,cp[c[-1][2]],min(1,(u-c[-1][0])*14+.35))
        wr.stdin.write(f.tobytes())
    wr.stdin.close(); wr.wait(); print('frames',N,T)
if __name__=='__main__':
    if sys.argv[1]=='shots':
        S,_=cut.build(); K=sys.argv[2:]
        with Pool(4) as p: print(p.map(shot,[s for s in S if not K or s['k'] in K],chunksize=1))
    else: final()
