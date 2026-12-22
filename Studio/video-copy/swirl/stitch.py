# stitch.py part parts [first last] : the water below the opening film, pictures 293..349: what the pulling-back camera shows a moment later, joined like a panorama: every later picture is lined up with what is there already.
#   -> swirl/low/NNNN.png (720x252, whirlpool and golden ring laid over it by extend.py), swirl/low/NNNN.mask.png (255 = seen in the film; 0 = never seen, for the painter)
import sys,os;S='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,S+'swirl')
from extend import *
Y0=580.                                           # the canvas: film rows 580..1016
@functools.lru_cache(48)
def raw(n):return cv2.imread(S+'open/up/%04d.png'%n)      # untouched: the marks are left out by nomark()
gray=lambda a:cv2.cvtColor(a.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
def res(cv,ok,W,m):                               # how far W lies beside the canvas: affine, robust, from dense flow where both are known
    k=(ok>.9)&(m>.9)
    if k.sum()<9000:return None
    a,b=gray(cv),gray(W);b=np.where(k,b,a).astype(np.uint8);d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(1);f=d.calc(a,b,None);h=d.calc(b,a,None)
    y,x=np.mgrid[0:a.shape[0],0:W.shape[1]].astype(np.float32);e=f+cv2.remap(h,x+f[...,0],y+f[...,1],cv2.INTER_LINEAR);g=cv2.GaussianBlur(cv2.magnitude(cv2.Sobel(a,cv2.CV_32F,1,0),cv2.Sobel(a,cv2.CV_32F,0,1)),(0,0),2)
    k=cv2.erode(k.astype(np.uint8),np.ones((9,9),np.uint8))>0;k&=(np.hypot(e[...,0],e[...,1])<1.)&(g>18)&(np.hypot(f[...,0],f[...,1])<16)
    if k.sum()<1500:return None
    X,Y=(x[k]-360)/360,(y[k]-300)/300;U=f[k];near=.25+.75*ss(-.6,.5,Y);w=near.copy();A=np.stack([X,Y,np.ones_like(X)],1)
    for _ in range(12):
        c=np.linalg.solve((A*w[:,None]).T@A+np.diag([60.,60.,.1]),(A*w[:,None]).T@U);r=np.hypot(*(U-A@c).T);w=near/(1+(r/1.2)**2)
    o=np.stack([(x-360)/360,(y-300)/300,np.ones_like(x)],-1)@c;return o
def water(n):
    h=round((1016-Y0)*K);y,x=np.mgrid[0:h,0:720].astype(np.float64);p=np.stack([(x+.5)/K,(y+.5)/K+Y0],-1);far=lambda q,m:ss(ring(m)+40,ring(m)+80,np.hypot(*(q-C).transpose(2,0,1)))
    cv=np.zeros((h,720,3),np.float32);ok=np.zeros((h,720),np.float32);H0=round((848-Y0)*K)
    if n>=300:cv[:H0]=raw(n)[-H0:];ok[:H0]=(nomark(p)*far(p,n))[:H0].astype(np.float32)
    J=[1,2,3,4,6,8,10,12,14,16,18,20,23,26,30,35];q=p;j0=0;off=np.zeros(p.shape)       # off: what the lining-up of the steps before found (canvas pixels)
    for j in J:
        if n+j>349:break
        for i in range(j0,j):q=plane(q,n+i)
        j0=j
        if n+j<302:continue
        def warp(o):
            u=p+o/K
            for i in range(j):u=plane(u,n+i)
            m=edge(u,s=10.)*nomark(u)*far(u,n+j);return take(raw(n+j),u),m.astype(np.float32)
        W,m=warp(off);r=res(cv,ok,W,m)
        if r is not None:off=off+r;W,m=warp(off)
        new=(m*(1-ok))[...,None]
        t=ok[...,None]+new;cv=np.where(t>1e-3,(cv*ok[...,None]+W*new)/np.maximum(t,1e-3),0).astype(np.float32);ok=np.minimum(t[...,0],1.)
        if ok[H0:].min()>.98:break
    return cv[H0:],ok[H0:]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);x,y=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (293,349)
    for n in range(x+a,y+1,b):
        o,m=water(n);cv2.imwrite(S+f'swirl/low/{n:04d}.water.png',(o.clip(0,255)+.5).astype(np.uint8));cv2.imwrite(S+f'swirl/low/{n:04d}.mask.png',(m*255+.5).astype(np.uint8))
