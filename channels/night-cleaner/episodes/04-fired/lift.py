"""Shot 11 made from the still: the counter goes 38, 39, 40 (seven-segment digits painted in the display's own perspective)."""
import cv2,numpy as np,subprocess,sys
a=cv2.imread('s11.png'); H,W=a.shape[:2]; k=W/608
q=np.float32([[184,270],[366,322],[372,411],[183,362]])*k          # display glass
im=a.astype(np.float32)
# clean glass: inpaint the lit digits
Q=np.float32([[187,275],[363,326],[369,405],[186,357]])*k; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(np.float32([[212,290],[338,326],[338,398],[212,364]])*k)],255)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); e=cv2.GaussianBlur(m,(0,0),7).astype(np.float32)[...,None]/255
v=np.clip((yy/k-(275+(xx/k-187)*.29))/80,0,1)[...,None]; u=np.clip((xx/k-187)/176,0,1)[...,None]
fill=np.float32([12,14,19])+np.float32([4,9,17])*(1-v)*.8+np.float32([9,11,14])*v*u+np.random.RandomState(1).normal(0,1.1,(H,W,1)); clean=np.clip(im*(1-e)+fill*e,0,255).astype(np.uint8)
SEG={'0':'abcdef','3':'abcdg','4':'bcfg','8':'abcdefg','9':'abcdfg'}
# digit cells measured on the still (corners: tl,tr,br,bl)
C=[np.float32([[224,300],[268,312],[268,376],[226,364]])*k,np.float32([[283,315],[325,326],[326,392],[284,380]])*k]
def seg(s):
    w,h,t=200,300,38; g=1
    P=dict(a=((t*.5+g,0),(w-t*.5-g,0)),d=((t*.5+g,h),(w-t*.5-g,h)),g=((t*.5+g,h/2),(w-t*.5-g,h/2)),f=((0,t*.5+g),(0,h/2-t*.5-g)),b=((w,t*.5+g),(w,h/2-t*.5-g)),e=((0,h/2+t*.5+g),(0,h-t*.5-g)),c=((w,h/2+t*.5+g),(w,h-t*.5-g)))
    im=np.zeros((h+80,w+80),np.uint8)
    for x in SEG[s]:
        p,r=[np.array(v)+40 for v in P[x]]; hz=x in 'adg'; d=np.array([t/2,0]) if hz else np.array([0,t/2]); n=d[::-1]
        cv2.fillPoly(im,[np.int32([p-d*0,p+d*.9+n,r-d*.9+n,r,r-d*.9-n,p+d*.9-n])],255)
    return im,w,h
def draw(num,on=1.0):
    L=np.zeros((H,W),np.float32)
    for ch,c in zip(num,C):
        g,w,h=seg(ch); M=cv2.getPerspectiveTransform(np.float32([[40,40],[40+w,40],[40+w,40+h],[40,40+h]]),c); L=np.maximum(L,cv2.warpPerspective(g,M,(W,H),flags=cv2.INTER_AREA).astype(np.float32)/255)
    gl=cv2.GaussianBlur(L,(0,0),14)*.8; o=clean.astype(np.float32); col=np.float32([44,152,255])
    dots=1-.12*((np.add.outer(np.arange(H)//3,np.arange(W)//3)%2)); o=o*(1-L[...,None]*on)+col*(L*dots)[...,None]*on; o+=np.float32([10,60,120])*gl[...,None]*on; return np.clip(o,0,255).astype(np.uint8)
mm=np.zeros((H,W),np.float32); cv2.ellipse(mm,tuple(int(v*k) for v in(280,105)),tuple(int(v*k) for v in(80,80)),0,0,360,1,-1); mm=cv2.GaussianBlur(mm,(0,0),40)[...,None]
soft=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),17),(W,H)); clean=(clean*(1-mm)+soft*mm).astype(np.uint8)   # no readable 40 on the ceiling before the display says it
S={n:draw(n) for n in('38','39')}; S['40']=a; S['off']=clean
if len(sys.argv)>1:
    cv2.imwrite('c.jpg',np.hstack([cv2.resize(S[n][int(200*k):int(460*k),int(100*k):int(430*k)],(600,473)) for n in('38','39','40')])); sys.exit()
fps=24; N=84; o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 24 -i - -c:v libx264 -crf 11 -pix_fmt yuv420p v11.mp4'.split(),stdin=subprocess.PIPE)
rng=np.random.RandomState(3)
for n in range(N):
    t=n/fps; s='38' if t<.70 else 'off' if t<.75 else '39' if t<1.55 else 'off' if t<1.72 else '40'
    f=S[s].astype(np.float32); z=1.02+.16*(t/3.5); cw=min(W,H*9/16)/z; ch=cw*16/9; cx,cy=.47*W,(.42-.05*t/3.5)*H
    sh=2.2*np.array([np.sin(t*31)+.5*np.sin(t*53),np.cos(t*37)])*(1 if t<1.55 else np.exp(-(t-1.55)*7)*3)   # the cabin rattles, then stops
    x0=np.clip(cx-cw/2+sh[0],0,W-cw); y0=np.clip(cy-ch/2+sh[1],0,H-ch); r=1080/cw
    f=cv2.warpAffine(f,np.float32([[r,0,-x0*r],[0,r,-y0*r]]),(1080,1920),flags=cv2.INTER_AREA if r<1 else cv2.INTER_CUBIC)
    f*=1-.05*(np.sin(t*23)>.93)*(t<1.6); o.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
o.stdin.close(); o.wait()
