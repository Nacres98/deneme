"""Episode 3. Same shot language as episode 1 (see 01-the-will/cut.py); a caption may be split with | inside one phrase."""
SHOTS=[
('hook','v01','board','',[('j',0),('p','v1_0',.07,2.80,.02,2.92,1.0,'Someone owns fifty-one percent|of my company.'),('z',1.5,.12,.42),('g',1.0,3.90),('z',1.12,.62,.42),('p','v1_0',3.12,3.89,3.93,4.62,1.0,'Find them.'),('g',.5,5.36),('g',.4,5.62)]),
('logo','v_logo',None,'',[('j',0),('g',.9,.9),('g',1.6,3.95)]),
('dark','v03r','locker','DAY 2 OF 10',[('j',.3),('g',3.0,3.98)]),
('gone','v04','locker','DAY 2 OF 10',[('j',.08),('g',.35,.48),('p','m4_2',.10,.53,.48,.87,.95,'The cup...'),('g',.35,1.18),('p','m4_2',1.63,2.51,1.18,1.86,1.0,"it's gone."),('g',1.05,3.3)]),
('stair','v05','stair','DAY 3 OF 10',[('j',0),('g',.14,.14),('p','h5_0',.16,1.17,.14,.93,1.1,'Stay hidden.'),('g',.3,1.62),('p','h5_0',1.89,3.05,1.62,2.68,1.0,'After day ten,'),('g',.12,2.93),('p','h5_0',3.51,5.21,2.93,4.36,1.08,'your shares go to Victor.'),('g',.5,4.9)]),
('cart','v06','board','DAY 3 OF 10',[('j',0),('z',1.2,.42,.74),('v','m6_0',.16,1.70,.55,1.0,'Nobody looks at the cleaner.'),('g',2.75,3.3)]),
('sale','v07','board','DAY 3 OF 10',[('j',.12),('g',.55,.88),('p','v7_0',.08,1.04,.88,1.38,1.05,'We sell'),('g',.1,1.40),('p','v7_0',1.41,2.28,1.40,2.33,1.0,'in one week.'),('g',.45,3.2),('z',1.3,.22,.56),('p','c7_0',.14,1.51,3.2,4.6,.95,'Father would hate this.'),('g',.65,5.5)]),
('find','v08','board','DAY 3 OF 10',[('j',.03),('g',.06,.09),('p','v8_0',.18,1.07,.09,.96,1.0,'Find them!'),('g',1.35,2.95)]),
('read','v09','board','DAY 3 OF 10',[('j',.35),('g',1.05,1.56),('p','m9_0',.10,1.61,1.56,3.05,1.0,'Who is buying us?'),('g',.6,3.95)]),
('room40','v10','board','DAY 3 OF 10',[('j',0),('g',2.3,1.5)]),
('caught','v11','board','DAY 3 OF 10',[('j',.25),('g',.25,.54),('p','v11_1',.17,.84,.54,.90,1.0,'You.'),('g',.4,1.47),('p','v11_1',1.63,2.51,1.47,2.14,1.0,"What's your name?"),('g',.65,3.02),('z',1.38,.20,.50),('p','m11_0',.10,.62,3.02,3.36,.95,'Mia...'),('g',.35,3.46),('p','m11_0',1.37,2.05,3.46,3.96,.95,'Torres.'),('g',.45,4.9)]),
('name','v12','board','DAY 3 OF 10',[('j',.15),('g',.55,.92),('p','v12_1',.08,.89,.92,1.66,.95,'Torres...'),('g',1.2,2.85)]),
]
# transition INTO a shot: name, seconds of overlap
TR=dict(logo=('dip',.24),dark=('black',.34),stair=('dissolve',.45),cart=('light',.5),sale=('whip',.24),read=('dissolve',.55),room40=('zoom2',.34))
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
