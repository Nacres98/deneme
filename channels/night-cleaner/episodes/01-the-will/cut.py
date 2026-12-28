"""Episode 1, second cut. Shots as small programs; shared by picture.py and sound.py.
('g',dur,c)=play clip to time c in dur s; ('p',voice,a0,a1,c0,c1,speed,bus,caption)=spoken phrase, clip c0..c1 follows voice a0..a1;
('j',c)=jump to clip time c; ('z',zoom,cx,cy)=crop (centre 0..1); ('v',voice,a0,a1,at,speed,bus,caption)=voice over at +at s, no lips."""
SHOTS=[
('hook','v_hook','stair','',[('j',.42),('z',1.0,.5,.45),('g',.15,.59),('p','h9a_0',.08,1.44,.59,1.30,1.2,'He left you'),('g',.08,1.40),('p','h9a_0',2.42,4.35,1.40,2.57,1.18,'fifty-one percent.'),('g',.28,2.85),
   ('j',3.88),('z',1.28,.36,.40),('g',.15,4.03),('p','h9a_0',5.32,6.58,4.03,4.75,1.15,'Of everything.'),('g',.12,4.9),
   ('j',5.36),('z',1.34,.80,.47),('g',.15,5.51),('p','h9b_0',.1,.52,5.51,5.93,1.0,'Me?'),('g',.3,6.45),('p','h9b_0',1.70,3.0,6.45,7.55,1.05,"I'm just the cleaner."),('g',.42,7.95)]),
('logo','v_logo',None,'',[('j',0),('g',.9,.9),('g',1.6,3.95)]),
('tower','v03','','',[('j',2.95),('g',2.3,.35)]),
('desk','v04','lobby','',[('j',.75),('g',.35,1.11),('p','l04_2',.07,.88,1.11,1.88,1.0,'Two sugars...'),('g',.2,2.05),('p','l04_2',1.09,1.93,2.05,2.75,1.0,'like always.'),('v','l04b_1',.1,1.45,.05,1.0,''),('g',1.7,4.6)]),
('empty','v05f','lobby','THE NEXT NIGHT',[('j',.1),('g',1.0,.83),('p','l05_2',.12,.8,.83,1.29,1.0,'Artie?'),('g',1.5,3.4)]),
('hall','v06b','tv','THE NEXT MORNING',[('j',0),('z',1.13,.44,.45),('v','l06_1',.05,2.55,.35,1.0,'Billionaire Arthur Vale|was found dead last night.'),('g',3.3,3.75)]),
('cloth','v07','','THE NEXT MORNING',[('j',.1),('g',2.1,2.5)]),
('cry','v_cry','hall','THE NEXT MORNING',[('j',.55),('g',.4,.94),('p','l07a_2',.14,1.31,.94,2.32,.95,"That's not a billionaire."),('g',.62,3.34),('p','l07b_2',.07,.53,3.34,3.87,.9,"That's my friend."),('g',.1,3.99),('p','l07b_2',.61,1.04,3.99,4.42,.9,"That's my friend."),('g',.55,4.95)]),
('pour','v_grok','board','DAY 1 OF 10',[('j',0),('v','h01_2',.1,.75,1.25,.95,'Clean it.'),('g',2.7,2.9)]),
('whisper','v02','board','DAY 1 OF 10',[('j',.05),('z',1.12,.55,.45),('g',.2,.25),('p','l02a_1',.13,1.42,.25,.92,1.2,"Don't react."),('g',.35,1.52),('z',1.12,.55,.45),('p','l02b_1',.12,1.19,1.52,2.0,1.15,'You own'),('g',.12,2.05),('p','l02b_1',1.60,2.58,2.05,2.76,1.12,'this building.'),('g',1.0,4.0)]),
('spot','v08','board','DAY 1 OF 10',[('j',.3),('g',.25,.55),('p','l08_0',.08,1.37,.55,1.79,1.0,'You missed a spot.'),('g',1.75,4.3)]),
('rules','v09','stair','DAY 1 OF 10',[('j',2.45),('g',.24,2.69),('p','l9b_0',.08,1.57,2.69,3.38,1.25,'Two rules.'),('g',.18,3.63),('p','l9c_2',.09,2.05,3.63,4.35,1.35,'Tell no one.'),('g',.2,4.55),
   ('z',1.42,.42,.36),('p','l9d_1',.11,1.48,4.55,5.22,1.18,'And find out'),('g',.1,5.25),('p','l9d_1',1.67,2.42,5.25,5.72,1.1,'who killed him.'),('g',.2,5.95),
   ('z',1.5,.78,.46),('v','l9e_0',.08,.36,.0,1.0,''),('g',.3,6.23),('p','l9e_0',.78,1.55,6.23,6.93,1.0,'Killed him?'),('g',.35,7.2),
   ('z',1.0,.5,.45),('g',.12,7.37),('p','l9f_2',.06,1.71,7.37,8.59,1.12,'You have ten days.'),('g',.35,8.95)]),
('envelope','v10','stair','DAY 1 OF 10',[('j',.62),('g',.2,.84),('p','l10a_2',.15,.75,.84,1.15,1.1,'Why me?'),('g',.12,1.18),('p','l10a_2',1.09,1.69,1.18,1.51,1.1,'Why me?'),('g',.3,2.03),('p','l10b_0',.08,1.32,2.03,3.0,1.1,'Nobody looks'),('g',.2,3.1),('p','l10b_0',1.69,2.98,3.1,3.89,1.1,'at the cleaner.'),('g',.6,4.7)]),
('letter','v11','','DAY 1 OF 10',[('j',.1),('g',2.9,3.4)]),
('door','v12','','DAY 1 OF 10',[('j',.1),('g',.7,.5),('g',2.4,3.7)]),
]
# transition INTO a shot: name, seconds of overlap
TR=dict(logo=('dip',.24),tower=('light',.5),desk=('zoom',.36),empty=('dissolve',.95),hall=('black',.4),cloth=('into',.34),pour=('whip',.26),rules=('black',.3),letter=('zoom2',.32))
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
        t0=t-(round(ov[1]*FPS)/FPS if ov[0] in('dissolve','light','zoom','zoom2','whip','into') else 0)
        out.append(dict(k=k,clip=clip,bus=bus,lab=lab,A=A,Z=(Z if Z and Z[0][0]==0 else [(0,1.0,.5,.45)]+Z),V=V,C=C,n=nf,t0=t0,tr=ov)); t=t0+nf/FPS
    return out,t+TAIL
if __name__=='__main__':
    S,T=build(); print(*[f"{s['k']} {s['t0']:.2f} +{s['n']/FPS:.2f}" for s in S],round(T,2),sep='\n')
