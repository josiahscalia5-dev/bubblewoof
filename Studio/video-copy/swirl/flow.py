# flow.py : how the whirlpool (opening pictures 245..325) moves from picture to picture, outside the toy: growth and turn round the middle, by dense flow (DIS). -> flow.npz
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
D='/tmp/claude-0/s/518830892029/scratchpad/';cv2.setNumThreads(1)
def P(n):return cv2.resize(cv2.imread(D+'open/up/%04d.png'%n),(480,848),interpolation=cv2.INTER_AREA)
def fit(n):
    a,b=[cv2.createCLAHE(3,(6,10)).apply(cv2.cvtColor(P(q),cv2.COLOR_BGR2GRAY)) for q in(n,n+1)]
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(1);f=d.calc(a,b,None);r=d.calc(b,a,None)
    y,x=np.mgrid[0:848,0:480].astype(np.float32);bx=cv2.remap(r,x+f[...,0],y+f[...,1],cv2.INTER_LINEAR);ok=np.hypot(*(f+bx).transpose(2,0,1))<1.2
    g=cv2.magnitude(cv2.Sobel(a,cv2.CV_32F,1,0),cv2.Sobel(a,cv2.CV_32F,0,1));R=np.hypot(x-240,y-424);ok&=(R>200)&(g>40);ok[:70,:70]=0;ok[800:,300:]=0
    X,Y,U,V=x[ok]-240,y[ok]-424,f[...,0][ok],f[...,1][ok]
    if len(X)<500:return n,0,0,0,0,0,len(X)
    w=np.ones(len(X))
    for _ in range(12):                      # U = a*X - w*Y + tx, V = a*Y + w*X + ty, robust
        A=np.concatenate([np.stack([X,-Y,np.ones_like(X),0*X],1),np.stack([Y,X,0*X,np.ones_like(X)],1)]);t=np.concatenate([U,V]);W=np.concatenate([w,w])
        s=np.linalg.solve((A*W[:,None]).T@A,(A*W[:,None]).T@t);e=np.hypot(U-s[0]*X+s[1]*Y-s[2],V-s[0]*Y-s[1]*X-s[3]);w=1/(1+(e/1.5)**2)
    return n,*s,float((e<1.5).mean()),len(X)
with ThreadPoolExecutor(2) as ex:R=list(ex.map(fit,range(245,326)))
np.savez(D+'swirl/flow.npz',R=np.array(R))
for r in R:print('%d: grow %+.1f%% turn %+.1f shift %+.0f %+.0f agree %.0f%%'%(r[0],r[1]*100,np.degrees(r[2]),r[3],r[4],r[5]*100),end=' | ' if r[0]%3 else '\n')
