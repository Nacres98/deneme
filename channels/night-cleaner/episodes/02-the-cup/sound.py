"""Stereo mix: dialogue with a room per place, ambience, foley, score cues ducked under speech."""
import subprocess,numpy as np
from pathlib import Path
from scipy.signal import butter,sosfilt,fftconvolve
import cut
R=Path(__file__).resolve().parents[2]; B=R/'build/hf2'; B1=R/'build/hf'; O=R/'build/ep02'; O.mkdir(exist_ok=True,parents=True); SR=48000
S,T=cut.build(); X={s['k']:s for s in S}; N=int(T*SR)+SR*3; rng=np.random.RandomState(2)
def load(p,mono=False):
    r=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout; a=np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64); return a.mean(1,keepdims=True).repeat(2,1) if mono else a
def filt(a,lo=None,hi=None):
    if lo: a=sosfilt(butter(2,lo,'high',fs=SR,output='sos'),a,axis=0)
    if hi: a=sosfilt(butter(2,hi,'low',fs=SR,output='sos'),a,axis=0)
    return a
def rms(a): 
    m=np.abs(a).max(1); q=a[m>m.max()*.06]; return np.sqrt((q**2).mean())+1e-9
def fade(a,i=.01,o=.05):
    a=a.copy(); n=min(len(a),int(i*SR)); a[:n]*=np.linspace(0,1,n)[:,None]; n=min(len(a),int(o*SR)); a[-n:]*=np.linspace(1,0,n)[:,None]; return a
def ir(sec,pre,hi):
    n=int(sec*SR); e=rng.normal(0,1,(n,2))*np.exp(-6.9*np.arange(n)/n)[:,None]; e=filt(e,250,hi); e=np.vstack([np.zeros((int(pre*SR),2)),e]); return e/np.sqrt((e**2).sum(0))
ROOM=dict(sec=(ir(.5,.008,4200),.16),closet=(ir(.6,.01,4800),.15),mem=(ir(1.9,.03,3800),.34),locker=(ir(2.0,.025,3600),.28),stair=(ir(1.5,.018,4200),.30),lobby=(ir(2.1,.03,3600),.26),hall=(ir(2.4,.03,3800),.24),board=(ir(.55,.01,5000),.15),tv=(ir(1.8,.03,3500),.28))
bus={k:np.zeros((N,2)) for k in('dlg','fx','amb','mus')}
def add(b,a,t,g=0,pan=0):
    s=int(round(t*SR)); 
    if s<0: a=a[-s:]; s=0
    a=a[:N-s]*10**(g/20); p=np.array([1-max(0,pan)*.6,1+min(0,pan)*.6]); bus[b][s:s+len(a)]+=a*p
LV={'h2_0':-18.5,'l08_0':-24,'m5_0':-20.5,'m7_0':-21.5}; PAN={'h1':-.25,'h2':.15,'c1':.2,'c2':.2,'m2':-.15,'h6':.15,'h8':-.25,'l08':.35}
def FX(f): return B1/f'au/{f}.mp3' if f.startswith('fx_') else next(q for q in(B/f'fx/{f}_0.mp3',B1/f'fx/{f}_0.mp3') if q.exists())
def snap(x,p,w=.05):   # move a cut to the quietest point near it
    i=int(p*SR); d=int(w*SR); a,b=max(0,i-d),min(len(x)-240,i+d)
    if b<=a: return i
    e=[np.abs(x[j:j+240]).mean() for j in range(a,b,120)]; return a+120*int(np.argmin(e))
# --- dialogue
for s in S:
    for (o,f,a0,a1,sp) in s['V']:
        full=load(B/f'v3/{f}.mp3',True); lvl=rms(full); x=full[max(0,int((a0-.02)*SR)):int((a1+.03)*SR)]
        if abs(sp-1)>.01:
            p=subprocess.run(['ffmpeg','-v','error','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-af',f'rubberband=tempo={sp}:formant=preserved:pitchq=quality:transients=smooth','-f','f64le','-'],input=x.tobytes(),capture_output=True,check=True).stdout; x=np.frombuffer(p,np.float64).reshape(-1,2)
        x=fade(x,.012,.035)*10**(LV.get(f,-19)/20)/lvl
        x=filt(x,85); pres=filt(x,2500,6500); x=x+.22*pres
        if s['bus']=='tv': x=np.tanh(filt(x,380,3600)*3)/2.4*1.15
        e=np.abs(x).max(); x=np.tanh(x/.42)*.42 if e>.42 else x
        w,g=ROOM.get(s['bus'],ROOM['board']); wet=fftconvolve(x,w,axes=0)*g; y=np.vstack([x,np.zeros((len(wet)-len(x),2))])+wet
        pan=next((v for k,v in sorted(PAN.items(),key=lambda q:-len(q[0])) if f.startswith(k)),0); add('dlg',y,s['t0']+o-.02,0,pan)
# --- ambience beds with crossfades
def bed(f,k0,k1,db,lo=60,hi=6000,ex=.35):
    a=filt(load(FX(f)),lo,hi); t0=X[k0]['t0']-ex; t1=X[k1]['t0']+X[k1]['n']/24+ex; n=int((t1-t0)*SR); c=int(.4*SR); a=a[int(.3*SR):-int(.3*SR)]; L=a.copy()
    while len(L)<n: L=np.vstack([L[:-c],L[-c:]*np.linspace(1,0,c)[:,None]+a[:c]*np.linspace(0,1,c)[:,None],a[c:]])
    L=L[:n]; add('amb',fade(L*10**(db/20)/rms(L),ex*1.5,ex*1.5),t0)
bed('amb_sec','hook','hook',-43,hi=2500); bed('amb_closet','closet','leave',-45,hi=3500); bed('amb_stair','stair','stair',-44); bed('amb_sec','tape','tape',-43,hi=2500); bed('amb_locker','run','dark',-42,hi=2500)
# --- foley and hits
OLD={}
for q in cut.SHOTS:
    c={}
    for v in q[4]:
        if v[0] in 'pv': i=c.get(v[1],0); OLD[v[1],i]=v[6] if v[0]=='p' else v[5]; c[v[1]]=i+1
def fx(f,k,at,db,lo=40,hi=9000,a=0,b=None,room=None,o=.08,pan=0,raw=False):
    x=filt(load(FX(f)),lo,hi); x=x[int(a*SR):None if b is None else int(b*SR)]; x=fade(x*10**(db/20)/rms(x),.006,o)
    if room: w,g=ROOM[room]; wet=fftconvolve(x,w,axes=0)*g; x=np.vstack([x,np.zeros((len(wet)-len(x),2))])+wet
    add('fx',x,X[k]['t0']+(at if raw else cut.warp(k,at)),0,pan)
H=X['hook']; P=lambda k,f,i=0: [v for v in X[k]['V'] if v[1]==f][i][0]; end_=lambda k:X[k]['n']/24
fx('boom2','hook',P('hook','h1_0',1)+.95,-18,raw=True); fx('breath','hook',end_('hook')-.95,-31,hi=6000,raw=True,b=.9); fx('riser','hook',end_('hook')-2.05,-25,raw=True,a=1.1)
fx('logo','logo',-.05,-17,o=.6); fx('whoosh','logo',1.75,-23,hi=5000)
fx('door_open','closet',-.42,-17,room='closet',hi=6000,raw=True); fx('gasp','closet',-.02,-33,raw=True,o=.1)
z=X['closet']['Z'][-1][0]; fx('fx_paper','closet',z+.1,-30,hi=6000,raw=True,b=.8); fx('boom2','closet',z,-23,raw=True)
z=X['tea']['Z'][-1][0]; fx('boom2','tea',z+.05,-19,raw=True)
fx('cup_shelf','leave',.15,-25,room='closet'); fx('heels','leave',.1,-29,hi=4500,raw=True,pan=.35,o=.6); fx('fx_paper','leave',1.0,-33,hi=5500,b=1.0)
fx('whoosh','stair',-.12,-23,hi=4500); fx('boom2','stair',P('stair','h6_2',1)+.75,-18,raw=True); fx('heart','stair',P('stair','h6_2',1)+.8,-24,raw=True,b=1.9,o=.4)
fx('water','memory',.05,-30,lo=120,hi=3200,b=3.1,room='mem',o=.7); fx('cupdown','memory',.0,-36,hi=5000)
fx('tapeoff','tape',-.02,-25,hi=5000,raw=True); fx('boom2','tape',P('tape','h8_0',1)+1.2,-17,raw=True); fx('gasp','tape',X['tape']['Z'][-1][0]+.1,-32,raw=True,o=.1)
fx('whoosh','run',-.1,-21,hi=5000); fx('run','run',.0,-23,hi=5500,raw=True,b=1.2,room='locker'); fx('breath2','run',.3,-31,hi=5000,raw=True,b=1.7,o=.3)
fx('locker','locker',-.3,-22,hi=6000,raw=True,room='locker'); fx('heart','locker',P('locker','m10_1')+1.1,-23,raw=True,b=1.6,o=.4)
fx('fx_paper','note',.05,-27,hi=6000,b=.9); fx('boom2','note',.12,-16)
for q in(.95,1.75): fx('lampoff','dark',q,-17+(q>1)*1.5,raw=True,b=1.5,o=.5,pan=.15)
fx('lampoff','dark',2.62,-13,raw=True); fx('boom','dark',2.62,-16,raw=True,o=.8); fx('gasp2','dark',2.05,-24,raw=True,hi=7000,b=.55); fx('riser','dark',2.62-3.0,-23,raw=True)
# --- score cues
def cue(f,t0,t1,db,a=0,i=.6,o=.8,lo=90,hi=7000):
    x=filt(load(FX(f)),lo,hi)[int(a*SR):]; n=int((t1-t0)*SR); x=x[:n]; add('mus',fade(x*10**(db/20)/rms(x),i,o),t0)
t=lambda k,d=0:X[k]['t0']+d
cue('sc_open',0,t('logo',.1),-23,a=.6,i=.1,o=.25)
cue('sc_kind',t('closet',.2),t('leave',2.9),-23,i=.5,o=.8)
cue('sc_myst2',t('stair',-.1),t('memory',.3),-24,a=.3,i=.4,o=.5)
cue('sc_mem',t('memory',.05),t('tape',.25),-21,i=.3,o=.12)
cue('sc_tens2',t('tape',.2),t('run',.1),-24,a=2,i=.3,o=.3)
cue('sc_hunt',t('run',-.05),t('note',.12),-23,i=.15,o=.1)
cue('sc_end',t('note',.3),t('dark',2.6),-22,a=1.5,i=.4,o=.03)
# --- duck score and ambience under speech
e=np.abs(bus['dlg']).max(1); st=480; e=e[:len(e)//st*st].reshape(-1,st).max(1); g=np.zeros(len(e)); v=0
for i,x in enumerate(e): tgt=1.0 if x>.02 else 0.0; v+=(tgt-v)*(.35 if tgt>v else .035); g[i]=v
d=np.interp(np.arange(N),np.arange(len(g))*st,g)[:,None]; bus['mus']*=10**(-6.5*d/20); bus['amb']*=10**(-3*d/20)
bus['fx']*=10**(-5/20); bus['mus']*=10**(1.0/20)
end=int(T*SR)
for k,b in bus.items(): print(k,round(20*np.log10(rms(b[:end])),1),round(20*np.log10(np.abs(b).max()+1e-9),1))
def save(names,p,gain):
    m=sum(bus[k] for k in names)[:end]; m=fade(m,.005,.25)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','2','-i','-','-af',f'acompressor=threshold=-19dB:ratio=2.2:attack=12:release=180:makeup=1.6,volume={gain}dB,alimiter=limit=0.86:attack=4:release=70:level=false',str(p)],input=m.tobytes(),check=True)
import sys; G=float(sys.argv[1]) if len(sys.argv)>1 else 3
save(('dlg','fx','amb','mus'),O/'mix.wav',G); save(('dlg','fx','amb'),O/'mix_nomusic.wav',G); save(('dlg',),O/'dlg.wav',G)
