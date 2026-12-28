"""Free local repairs. 10: the doorway stays empty (a strange figure appeared). 14: the photo is a still print, not a moving picture."""
import cv2,numpy as np,subprocess,sys
def rd(p):
    c=cv2.VideoCapture(p); F=[]
    while 1:
        ok,f=c.read()
        if not ok: return F
        F.append(f)
def wr(p,F):
    h,w=F[0].shape[:2]; o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {w}x{h} -r 24 -i - -c:v libx264 -crf 11 -pix_fmt yuv420p {p}'.split(),stdin=subprocess.PIPE)
    for f in F: o.stdin.write(f.tobytes())
    o.stdin.close(); o.wait()
F=rd('v10.mp4'); h,w=F[0].shape[:2]; s=np.array([w,h])
if 'door' in sys.argv:
    # camera shift between frame 0 and later ones, measured on the wall and screens
    g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]; m=np.zeros((h,w),np.uint8); m[:int(.62*h),:int(.40*w)]=255; m[int(.05*h):int(.28*h),:]=255
    p0=cv2.goodFeaturesToTrack(g[0],300,.01,8,mask=m); H=[np.eye(3)[:2]]
    for i in range(1,len(F)):
        q,st,_=cv2.calcOpticalFlowPyrLK(g[0],g[i],p0,None,winSize=(31,31),maxLevel=4); k=st[:,0]==1; M,_=cv2.estimateAffinePartial2D(p0[k],q[k],ransacReprojThreshold=2); H.append(M)
    print('move at end',H[-1].round(3).tolist())
    R=np.zeros((h,w),np.float32); cv2.fillPoly(R,[np.int32(np.float32([[.70,.205],[.90,.205],[.90,.80],[.73,.79],[.722,.70],[.722,.50]])*s)],1); R=cv2.GaussianBlur(R,(0,0),5)
    O=[]
    for i,f in enumerate(F):
        a=cv2.warpAffine(F[0],H[i],(w,h),borderMode=cv2.BORDER_REPLICATE).astype(np.float32); k=cv2.warpAffine(R,H[i],(w,h))[...,None]*np.clip((i-14)/6,0,1)
        # soft wide shadow comes closer in the corridor light
        e=np.clip((i/24-1.6)/1.6,0,1); a*=1-.38*e; O.append(np.clip(f*(1-k)+a*k,0,255).astype(np.uint8))
    wr('v10f.mp4',O); cv2.imwrite('c.jpg',np.hstack([cv2.resize(O[i],(260,456)) for i in(10,16,20,26,32,40,60,95)]))
if 'photo' in sys.argv:
    F=rd('v14.mp4'); h,w=F[0].shape[:2]; g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]; S=cv2.imread('s14b.png'); k=w/S.shape[1]; k2=h/S.shape[0]; print(w,h,S.shape)
    q0=np.float32([[152,478],[608,560],[515,868],[8,750]])*np.float32([w/640,h/1138])   # photo corners on the still
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(q0)],255); m=cv2.erode(m,np.ones((9,9)))
    pts=cv2.goodFeaturesToTrack(g[0],400,.005,6,mask=m); H=np.eye(3); p=pts.copy(); o=pts.copy(); Hs=[H]
    for i in range(1,len(F)):
        q,st,_=cv2.calcOpticalFlowPyrLK(g[i-1],g[i],p,None,winSize=(25,25)); u=st[:,0]==1; p,o=q[u],o[u]; M,_=cv2.findHomography(o,p,cv2.RANSAC,2.5); Hs.append(M)
    print('points left',len(p))
    A=np.diag([k,k2,1.0]); E=np.zeros(S.shape[:2],np.float32); cv2.fillPoly(E,[np.int32(q0/np.float32([k,k2]))],1); E=cv2.GaussianBlur(cv2.erode(E,np.ones((13,13))),(0,0),4)
    O=[]
    for i,f in enumerate(F):
        M=Hs[i]@A; a=cv2.warpPerspective(S,M,(w,h),flags=cv2.INTER_AREA).astype(np.float32); e=cv2.warpPerspective(E,M,(w,h))[...,None]
        # keep the light changes of the clip (mug shadow): low-frequency ratio
        lf=cv2.GaussianBlur(f.astype(np.float32),(0,0),45); la=cv2.GaussianBlur(a*e+f*(1-e),(0,0),45); r=np.clip(lf/np.maximum(la,8),.7,1.3); O.append(np.clip(f*(1-e)+a*r*e,0,255).astype(np.uint8))
    wr('v14f.mp4',O); cv2.imwrite('d.jpg',np.hstack([cv2.resize(O[i],(400,702)) for i in(0,20,45,70,95)]))
