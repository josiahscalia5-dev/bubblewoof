# cam.py : how the camera moves from picture to picture in the opening films (shift, growth, turn; how many points agree) -> cam.npz  (row = 1..228 girl, 229..398 the film whirlpool.mp4)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open')
from join import *
def P(n):return cv2.imread(f'{S}/open/girl/{n:04d}.png' if n<=228 else f'{S}/open/film/{n-228:04d}.png')
def fit(n):
    a,b=P(n),P(n+1);g=[cv2.cvtColor(v,cv2.COLOR_BGR2GRAY) for v in (a,b)];m=np.full(g[0].shape,255,np.uint8);m[:70,:70]=0;m[795:,300:]=0
    p=cv2.goodFeaturesToTrack(g[0],1500,.003,6,mask=m);q,s,_=cv2.calcOpticalFlowPyrLK(g[0],g[1],p,None,winSize=(21,21),maxLevel=4);r,s2,_=cv2.calcOpticalFlowPyrLK(g[1],g[0],q,None,winSize=(21,21),maxLevel=4)
    k=(s.ravel()>0)&(s2.ravel()>0)&(np.abs(r-p).max(2).ravel()<.7);p,q=p[k],q[k]
    if len(p)<30:return n,np.eye(3),0,len(p)
    M,i=cv2.findHomography(p,q,cv2.RANSAC,1.5);A,j=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=1.5);return n,np.vstack([A,[0,0,1]]),int(j.sum()),len(p)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:R=list(ex.map(fit,range(1,398)))
    np.savez(S+'/open/cam.npz',n=np.array([r[0] for r in R]),A=np.array([r[1] for r in R]),k=np.array([r[2:] for r in R]))
    for n,A,k,m in R[:228:1]:
        s=np.hypot(A[0,0],A[1,0]);c=A@np.array([240,424,1.])
        if n<=178 and n%3==0 or 150<n<=180:print(f'{n}: {c[0]-240:+.1f} {c[1]-424:+.1f} {(s-1)*100:+.1f}% {np.degrees(np.arctan2(A[1,0],A[0,0])):+.1f} {k}/{m}',end=' | ')
