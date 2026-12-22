# steadier version of the motion rules: fixed middle, all pictures solved together with smoothing over time
import sys
from importlib.machinery import SourceFileLoader
rl=SourceFileLoader('rl','rl.py').load_module();cv2,np=rl.cv2,rl.np
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def small(f): return cv2.cvtColor(cv2.resize(cv2.imread(f'n/{f:03d}.png'),(240,424),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
Y,X=np.mgrid[0:424,0:240].astype(np.float32);PX,PY=X*2+1,Y*2+1
hide=((PX>95)&(PX<385)&(PY>365)&(PY<665))|((PY>330)&(np.abs(PX-240)<.5*(PY-320)+16))|(PX<62)&(PY<58)
ga=small(max(a-1,0));O={}
for t in range(max(a,1),b):
    gb=small(t);R=D.calc(gb,ga,None);F=D.calc(ga,gb,None)
    bx=cv2.remap(F,X+R[...,0],Y+R[...,1],cv2.INTER_LINEAR,borderValue=(99,99))
    ok=(np.hypot(*(R+bx).transpose(2,0,1))<1.2)&~hide
    ok&=cv2.GaussianBlur(np.abs(cv2.Laplacian(gb,cv2.CV_32F,ksize=3)),(0,0),3)>1.2
    ys,xs=np.nonzero(ok);rr=np.hypot(xs*2-240,ys*2-320)
    if len(xs)>50:
        i=np.random.default_rng(t).choice(len(xs),min(len(xs),1500),replace=False,p=(rr+40)/(rr+40).sum());xs,ys=xs[i],ys[i]
    O[str(t)]=np.stack([PX[ys,xs],PY[ys,xs],R[ys,xs,0]*2,R[ys,xs,1]*2]).astype(np.float32);ga=gb
np.savez(out,**O)
