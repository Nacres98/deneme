"""Episode 2. Same shot language as episode 1 (see 01-the-will/cut.py)."""
SHOTS=[
('hook','v01','sec','',[('j',.10),('g',.12,.27),('p','h1_0',.07,.92,.27,1.12,1.08,'The poison'),('g',.08,1.21),('p','h1_0',1.22,2.70,1.21,2.28,1.15,'was in his cup.'),('v','h2_0',.05,.75,.12,1.0,''),('g',.95,3.18),
   ('z',1.2,.62,.45),('p','h2_0',1.56,2.68,3.18,4.62,.88,'I washed that cup.'),('g',.95,5.7)]),
('logo','v_logo',None,'',[('j',0),('g',.9,.9),('g',1.6,3.95)]),
('closet','v03','closet','DAY 1 OF 10',[('j',.02),('g',.3,.16),('p','c1_1',.05,.50,.16,.55,1.0,'Oh!'),('g',.2,.89),('p','c1_1',.55,1.33,.89,1.52,1.0,'There you are.'),('g',.15,1.64),('p','c1_1',1.97,3.27,1.64,2.97,1.0,'You must be exhausted.'),('g',.35,3.4),
   ('z',1.6,.22,.80),('g',1.05,4.6)]),
('tea','v04','closet','DAY 1 OF 10',[('j',.1),('g',.2,.29),('p','c2_0',.06,1.31,.29,1.81,.95,'He talked about you, you know.'),('g',.6,2.55),('p','m2_0',.09,.91,2.55,3.02,1.0,'He did?'),('g',.75,4.0),('z',1.32,.80,.26),('g',1.5,5.85)]),
('leave','v05','closet','DAY 1 OF 10',[('j',.05),('v','m5_0',.12,1.70,1.35,1.0,'Trust no one.'),('g',3.3,3.9)]),
('stair','v06','stair','DAY 2 OF 10',[('j',.1),('g',.15,.27),('p','h6_2',.06,1.68,.27,1.40,1.18,'It was in his drink.'),('g',.5,2.08),('p','h6_2',2.22,3.23,2.08,2.72,1.12,'Find the cup.'),('g',1.75,4.9)]),
('memory','v07','mem','',[('j',.0),('v','m7_0',.11,1.14,.55,1.0,'Two sugars...'),('v','m7_0',1.75,2.69,1.95,1.0,'like always.'),('g',3.4,3.55)]),
('tape','v08','sec','DAY 2 OF 10',[('j',.1),('g',.55,.51),('p','h8_0',.05,.98,.51,1.36,1.05,'On this tape,'),('g',.35,1.85),('p','h8_0',1.78,3.71,1.85,2.94,1.22,'there is only you.'),('g',.35,3.3),('z',1.55,.62,.52),('g',1.35,4.9)]),
('run','v09','locker','DAY 2 OF 10',[('j',.05),('g',2.0,2.95)]),
('locker','v10f','locker','DAY 2 OF 10',[('j',.25),('g',.6,.89),('p','m10_1',.05,1.11,.89,1.86,.95,"That's not mine."),('g',1.1,3.3)]),
('note','v11','locker','DAY 2 OF 10',[('j',.25),('v','l08_0',.06,1.39,.75,.95,''),('g',2.6,2.95)]),
('dark','v12','locker','DAY 2 OF 10',[('j',.05),('g',3.1,3.0)]),
]
# transition INTO a shot: name, seconds of overlap
TR=dict(logo=('dip',.24),closet=('black',.34),leave=('dissolve',.5),stair=('zoom2',.36),memory=('light',.6),tape=('tape',.6),run=('whip',.26),locker=('into',.34))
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
                _,f,a0,a1,c0,c1,sp,cap=s; d=(a1-a0)/sp; V.append((o,f,a0,a1,sp)); C.append((o-.03,o+d+.12,cap)); A.append((o+d,c1,'')); o+=d; c=c1
        nf=round(o*FPS); ov=TR.get(k,('cut',0))
        t0=t-(round(ov[1]*FPS)/FPS if ov[0] in('dissolve','light','zoom','zoom2','whip','into','tape') else 0)
        out.append(dict(k=k,clip=clip,bus=bus,lab=lab,A=A,Z=(Z if Z and Z[0][0]==0 else [(0,1.0,.5,.45)]+Z),V=V,C=C,n=nf,t0=t0,tr=ov)); t=t0+nf/FPS
    return out,t+TAIL
if __name__=='__main__':
    S,T=build(); print(*[f"{s['k']} {s['t0']:.2f} +{s['n']/FPS:.2f}" for s in S],round(T,2),sep='\n')
