# fill.py part parts first last : the whirlpool without him: behind him comes the same water from the pictures before and after. -> clean/
from move import *
import os
os.makedirs('clean',exist_ok=True)
CO={}
import glob
for f in glob.glob('move_*.npz'):
    z=np.load(f)
    for n,c in zip(z['n'],z['co']):CO[int(n)]=c
def on(n,x,y):return shift(CO[n],x,y)
def back(n,x,y):                        # where it was in picture n-1
    c=CO[n-1];qx,qy=x.copy(),y.copy()
    for _ in range(5):
        a,b=shift(c,qx,qy);qx=qx+(x-a);qy=qy+(y-b)
    return qx,qy
IM={};MA={}
def im(n):
    if n not in IM:IM[n]=load(n)
    return IM[n]
def ma(n):
    if n not in MA:
        m=mask(n,10);m[15:65,10:62]=1;m[798:844,306:480]=1;MA[n]=m
    return MA[n]
def spread(D,k):
    # carry the values D (known where k) softly into the unknown part
    num,den=D*k[...,None],k.astype(np.float32);out=np.zeros_like(D);got=np.zeros(k.shape,np.float32)
    for s in (6,14,30,60,120):
        a=cv2.GaussianBlur(num,(0,0),s,borderType=cv2.BORDER_REPLICATE);b=cv2.GaussianBlur(den,(0,0),s,borderType=cv2.BORDER_REPLICATE)
        c=np.clip(b/.06,0,1);w=c*(1-got);out+=w[...,None]*a/np.maximum(b,1e-6)[...,None];got+=w
    return out/np.maximum(got,1e-6)[...,None]
LAST=(44,111)
def take(img,x,y,how,edge=0):             # values at a list of places (cv2 wants them as a sheet)
    k=1024;n=len(x);r=-(-n//k);X=np.zeros(r*k,np.float32);Y=X.copy();X[:n]=x;Y[:n]=y
    v=cv2.remap(img,X.reshape(r,k),Y.reshape(r,k),how,borderMode=cv2.BORDER_CONSTANT,borderValue=[edge]*4)
    return v.reshape((r*k,)+v.shape[2:])[:n]
def fill(n,far=12):
    I=im(n).astype(np.float32);M=mask(n,8);big=cv2.dilate(M,np.ones((41,41),np.uint8))
    ys,xs=np.nonzero(big);acc=np.zeros((len(ys),3),np.float32);wt=np.zeros(len(ys),np.float32);age=np.full(len(ys),99.,np.float32)
    for step in (back,on):
        x,y=xs.astype(np.float32),ys.astype(np.float32);todo=np.ones(len(ys),bool);m=n
        for k in range(1,far+1):
            nx=m-1 if step is back else m+1
            if not LAST[0]<=nx<=LAST[1] or min(m,nx) not in CO:break
            x,y=step(m,x,y);m=nx
            ok=todo&(x>2)&(x<W-3)&(y>2)&(y<H-3)
            if not ok.any():continue
            hid=take(ma(m).astype(np.float32),x,y,cv2.INTER_LINEAR,1)
            ok&=hid<.02
            if ok.any():
                v=take(im(m),x,y,cv2.INTER_LANCZOS4).astype(np.float32)
                w=np.where(ok,1./k**3,0).astype(np.float32);acc+=v*w[:,None];wt+=w;age=np.where(ok,np.minimum(age,k),age);todo&=~ok
    F=np.zeros((H,W,3),np.float32);K=np.zeros((H,W),np.float32);A=np.full((H,W),99.,np.float32)
    good=wt>0;F[ys[good],xs[good]]=acc[good]/wt[good][:,None];K[ys[good],xs[good]]=1;A[ys,xs]=age
    ring=(big>0)&(M==0)&(K>0);D=spread(np.where(ring[...,None],I-F,0),ring)
    F2=np.clip(F+D,0,255)
    hole=(M>0)&(K==0);out=I.copy();soft=cv2.GaussianBlur(cv2.erode(cv2.dilate(M,np.ones((5,5),np.uint8)),np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.6)[...,None]
    soft=np.where(K[...,None]>0,soft,0);out=I*(1-soft)+F2*soft
    if hole.any():out=cv2.inpaint(np.clip(out,0,255).astype(np.uint8),hole.astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)
    return np.clip(out+.5,0,255).astype(np.uint8),A,int(hole.sum()),float(np.abs(D[M>0]).mean()) if M.any() else 0
if __name__=='__main__':
    p,q,a,b=[int(v) for v in sys.argv[1:5]]
    for n in range(a+p,b,q):
        o,A,h,d=fill(n);cv2.imwrite(f'clean/{n:04d}.png',o);k=A[(mask(n,8)>0)&(A<99)]
        print(n,'from how far away: middle',np.median(k),'most',k.max() if len(k) else 0,'| empty',h,'| light corrected by',round(d,1),flush=True)
