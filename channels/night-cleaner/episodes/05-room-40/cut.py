"""Episode 5. Same shot language as episode 1 (see 01-the-will/cut.py); a caption may be split with | inside one phrase."""
D='DAY 4 OF 10'
SHOTS=[
('hook','v01','room','',[('j',.1),('g',.6,.87),('p','m1_2',.13,.83,.87,1.64,1.0,"That's me."),('g',.35,2.0),('z',1.5,.42,.36),('g',1.05,3.2),('z',1.0,.5,.45),('g',.2,3.55),('p','m1_2',1.58,3.15,3.55,5.27,1.0,'Someone is watching me.'),('g',.85,6.7)]),
('logo','v_logo',None,'',[('j',0),('g',.9,.9),('g',1.6,3.95)]),
('corr','v03r','corr',D,[('j',.1),('g',.45,.5),('p','m3_1',.21,2.47,.5,2.05,1.0,"This floor doesn't exist."),('g',2.05,4.0)]),
('room','v04','room',D,[('j',0),('g',3.8,3.95)]),
('warm','v05','room',D,[('j',.2),('g',.6,.82),('p','m5_1',.17,1.06,.82,1.78,1.0,'Still warm.'),('g',1.25,3.1),('p','m5_1',2.35,3.44,3.1,4.05,1.0,'Two sugars...'),('g',.35,4.5),('z',1.85,.42,.82),('g',1.05,5.75)]),
('screens','v06','room',D,[('j',0),('g',2.0,1.95),('j',3.4),('z',1.3,.6,.42),('g',.75,3.95)]),
('tape','v07','room',D,[('j',.2),('g',.8,1.2),('p','m7_1',.12,1.98,1.2,2.75,1.0,"Hale's tape was cut."),('g',.6,3.8)]),
('glove','v08','room',D,[('j',.2),('g',3.5,3.85)]),
('truth','v09','room',D,[('j',.2),('g',.7,.95),('p','m9_0',.11,1.30,.95,1.88,1.0,"It wasn't me."),('g',1.0,2.78),('p','m9_0',3.05,3.60,2.8,3.2,1.0,'Artie...'),('g',.35,3.22),('p','m9_0',4.37,5.40,3.22,4.12,1.0,"it wasn't me."),('g',1.2,5.75)]),
('ding','v10f','room',D,[('j',0),('g',3.1,3.6)]),
('hide','v11','room',D,[('j',0),('g',3.5,3.92)]),
('boots','v12','room',D,[('j',0),('z',1.12,.5,.62),('g',4.2,3.68)]),
('hello','v13','room',D,[('j',.2),('g',.55,.75),('p','m13_2',.07,.63,.75,1.3,1.0,'Hello?'),('g',1.0,2.7),('z',1.6,.6,.6),('g',1.3,3.95)]),
('photo','v14f','room',D,[('j',0),('v','m14_1',.05,.72,2.65,1.0,'Mom?'),('g',4.3,3.95)]),
]
# transition INTO a shot: name, seconds of overlap
TR=dict(logo=('dip',.24),corr=('black',.34),room=('into',.4),glove=('zoom2',.34),hello=('dissolve',.55),photo=('dissolve',.4))
FPS=24; TAIL=1.35
# user 2026-12-28: talk a little faster. Phrases move toward the clip's own lip speed, pauses between phrases shrink.
UP=1.22; CAP=1.5; GAP=.8
def quick(prog):
    ps=[i for i,s in enumerate(prog) if s[0]=='p']; out=[]; W=[(0,0)]; a=b=0.0
    for i,s in enumerate(prog):
        if s[0]=='p':
            _,f,a0,a1,c0,c1,sp,cap=s; d=(a1-a0)/sp; n=max(min(c1-c0,d/1.1),d/UP,(a1-a0)/CAP); a+=d; b+=n; s=('p',f,a0,a1,c0,c1,(a1-a0)/n,cap); W.append((a,b))
        elif s[0]=='g':
            g=s[1]*(GAP if ps and ps[0]<i<ps[-1] else 1); a+=s[1]; b+=g; s=('g',g,s[2]); W.append((a,b))
        out.append(s)
    return out,W
WARP={}
def warp(k,t):   # time in the first timing -> time in the quick one (for effects placed by hand)
    W=WARP[k]
    if t<=0: return t
    for (a,b),(c,d) in zip(W,W[1:]):
        if t<=c: return b+(d-b)*(t-a)/max(c-a,1e-6)
    return W[-1][1]+t-W[-1][0]
def build():
    out=[]; t=0.0
    for n,(k,clip,bus,lab,prog) in enumerate(SHOTS):
        prog,WARP[k]=quick(prog); A=[]; Z=[]; V=[]; C=[]; o=0.0; c=0.0
        for s in prog:
            if s[0]=='j': c=s[1]; A.append((o,c,'j'))
            elif s[0]=='z': Z.append((o,)+s[1:])
            elif s[0]=='g': o+=s[1]; c=s[2]; A.append((o,c,''))
            elif s[0]=='v':
                _,f,a0,a1,at,sp,cap=s; V.append((o+at,f,a0,a1,sp))
                q=[x for x in cap.split('|') if x]; d=(a1-a0)/sp
                for i,x in enumerate(q): C.append((o+at+d*i/len(q)-.03,o+at+d*(i+1)/len(q)+(.25 if i==len(q)-1 else -.03),x))
            else:
                _,f,a0,a1,c0,c1,sp,cap=s; d=(a1-a0)/sp; V.append((o,f,a0,a1,sp)); q=cap.split('|'); w=[len(x) for x in q]; e=[sum(w[:i])/sum(w) for i in range(len(q)+1)]; C+=[(o+d*e[i]-.03,o+d*e[i+1]+(.12 if i==len(q)-1 else -.03),x) for i,x in enumerate(q)]; A.append((o+d,c1,'')); o+=d; c=c1
        nf=round(o*FPS); ov=TR.get(k,('cut',0))
        t0=t-(round(ov[1]*FPS)/FPS if ov[0] in('dissolve','light','zoom','zoom2','whip','into','tape') else 0)
        out.append(dict(k=k,clip=clip,bus=bus,lab=lab,A=A,Z=(Z if Z and Z[0][0]==0 else [(0,1.0,.5,.45)]+Z),V=V,C=C,n=nf,t0=t0,tr=ov)); t=t0+nf/FPS
    return out,t+TAIL
if __name__=='__main__':
    S,T=build(); print(*[f"{s['k']} {s['t0']:.2f} +{s['n']/FPS:.2f}" for s in S],round(T,2),sep='\n')
