# fit2.py: World 2, pictures 140..168: heading point, speed (from the steel ring's own plane) and how far out the drum's wall is
from geo import *
cv2.setNumThreads(1)
G=lambda n:cv2.cvtColor(cv2.imread(f"c/{n:03d}.png"),cv2.COLOR_BGR2GRAY)
from concurrent.futures import ThreadPoolExecutor
def tr(a,b):
    A,B=G(a),G(b); m=np.full((H,W),0,np.uint8); m[70:330,:]=255; m[:80,:80]=0; p=cv2.goodFeaturesToTrack(A,1500,.004,4,mask=m); q,s,_=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(17,17),maxLevel=3); w,_,_=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(17,17),maxLevel=3)
    ok=(s.ravel()==1)&(np.abs(w-p).reshape(-1,2).max(1)<.5); return p[ok].reshape(-1,2),q[ok].reshape(-1,2)
def one(a):
    p,q=tr(a,a+2); v=q-p; best=None
    # heading point: all lines of movement meet there (robust)
    vp=np.array([240.,287.]); L=np.hypot(*v.T); ok=L>1.
    for it in range(30):
        n=np.c_[-v[:,1],v[:,0]]/np.maximum(L,1e-3)[:,None]; e=((p-vp)*n).sum(1); w=ok/(1+(e/2)**2); A=(n*w[:,None]).T@n; b=(n*w[:,None]*(p*n).sum(1)[:,None]).sum(0); vp=np.linalg.solve(A,b)
    d=np.hypot(*(p-vp).T); d2=np.hypot(*(q-vp).T); D=1/d-1/d2   # for things at a fixed distance from the axis: D = speed / (their distance from the axis)
    g=(d2/d-1); return a,vp,d,g,p
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,range(140,168,2)))
for a,vp,d,g,p in R:
    o=[]
    for lo,hi in((60,90),(90,115),(115,140),(140,165),(165,190),(190,215),(215,240),(240,270),(270,300)):
        k=(d>lo)&(d<hi)&(p[:,1]<vp[1]+20); o.append("%5.2f(%3d)"%(np.median(g[k])*100,k.sum()) if k.sum()>4 else "   -      ")
    print(a,"heading",vp.round(1),"growth in % per 2 pictures by distance 60,90,115,140,165,190,215,240,270:"," ".join(o))
