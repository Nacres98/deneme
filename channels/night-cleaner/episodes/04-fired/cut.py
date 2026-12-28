"""Episode 4. Same shot language as episode 1 (see 01-the-will/cut.py); a caption may be split with | inside one phrase."""
SHOTS=[
('hook','v01','board','',[('j',.1),('z',1.32,.42,.56),('g',.95,1.1),('z',1.0,.5,.45),('g',.3,1.5),('p','v1_1',.20,.92,1.5,2.36,1.0,"You're fired."),('g',.4,2.95),('p','v1_1',1.65,3.0,2.98,4.16,1.0,'Get out of my building.'),('g',.85,5.2)]),
('logo','v_logo',None,'',[('j',0),('g',.9,.9),('g',1.6,3.95)]),
('torres','v03','board','DAY 3 OF 10',[('j',.1),('g',.4,.5),('p','v3_1',.07,.81,.5,1.09,1.0,'Torres.'),('g',.3,1.5),('p','v3_1',1.24,2.28,1.5,2.5,1.0,'Just like your mother.'),('g',.3,2.85)]),
('mother','v03m','board','DAY 3 OF 10',[('j',.35),('g',.3,.64),('p','m3_0',.11,1.34,.64,1.9,1.0,'You knew my mother?'),('g',.6,2.7)]),
('security','v04','board','DAY 3 OF 10',[('j',.1),('g',.9,1.02),('p','v4_1',.07,.80,1.02,1.75,1.0,'Security!'),('g',.35,2.15)]),
('lobby','v05','lobby','DAY 3 OF 10',[('j',0),('g',3.0,3.9)]),
('street','v06','street','DAY 3 OF 10',[('j',.2),('g',.8,1.04),('p','m6_0',.09,1.25,1.04,1.58,1.0,"It's my..."),('g',.15,1.67),('p','m6_0',1.50,2.11,1.67,2.2,1.0,'building.'),('g',.8,3.2)]),
('phone','v07','phone','DAY 3 OF 10',[('j',0),('v','h7_1',.05,1.71,.25,1.12,'No badge, no proof.'),('v','h7_1',2.40,3.33,1.95,1.1,'On day ten,'),('v','h7_1',4.06,5.48,3.0,1.1,'Victor wins.'),('g',4.45,3.95)]),
('umbrella','v08','street','DAY 3 OF 10',[('j',0),('g',.5,.54),('p','c8_1',.03,1.40,.54,1.87,1.0,'My brother was wrong.'),('g',.7,2.9)]),
('badge','v09','street','DAY 3 OF 10',[('j',0),('g',.1,.1),('p','c9_1',.05,.61,.1,.64,1.0,'Come back.'),('g',.45,1.42),('p','c9_1',1.59,2.67,1.42,2.56,1.0,'I want you close.'),('g',.15,2.8),('z',1.7,.42,.84),('g',.95,4.1)]),
('lift','v10','lift','DAY 4 OF 10',[('j',.1),('z',1.32,.62,.66),('g',.95,1.2),('p','m10_2',.11,2.02,1.22,3.1,1.0,'There are only|thirty-nine floors.'),('g',.35,3.55)]),
('count','v11','lift','DAY 4 OF 10',[('j',0),('g',2.75,2.75)]),
('light','v12r','lift','DAY 4 OF 10',[('j',.1),('g',2.9,3.7)]),
]
# transition INTO a shot: name, seconds of overlap
TR=dict(logo=('dip',.24),torres=('black',.34),lobby=('whip',.24),street=('dissolve',.55),lift=('zoom2',.34))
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
