# plane.py : the water of the new world (opening pictures 299..375) seen by a camera that pulls back: a flat plane. Fit per picture: X' = X/(1+k*Y), Y' = Y/(1+k*Y) round the vanishing point, plus a small shift. -> plane.npz
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
D='/tmp/claude-0/s/518830892029/scratchpad/';cv2.setNumThreads(1)
def P(n):return cv2.cvtColor(cv2.resize(cv2.imread(D+'open/up/%04d.png'%n),(480,848),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
def tracks(n):
    a,b=P(n),P(n+1);m=np.zeros(a.shape,np.uint8);m[560:846]=255;m[800:,300:]=0
    p=cv2.goodFeaturesToTrack(a,900,.004,5,mask=m)
    if p is None:return n,np.zeros((0,2)),np.zeros((0,2))
    k=dict(winSize=(25,25),maxLevel=3);q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,**k);r,s2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,**k)
    o=(s.ravel()>0)&(s2.ravel()>0)&(np.abs(r-p).max(2).ravel()<.8);return n,p[o,0],q[o,0]
with ThreadPoolExecutor(4) as ex:T=list(ex.map(tracks,range(299,398)))
np.savez(D+'swirl/tracks.npz',n=[t[0] for t in T],**{'p%d'%t[0]:t[1] for t in T},**{'q%d'%t[0]:t[2] for t in T})
def fit(p,q,F):                                   # k, tx, ty for a given vanishing point F
    X,Y=(p-F).T;U,V=(q-F).T;s=np.zeros(3);w=np.ones(len(X))
    for _ in range(15):
        g=1+s[0]*Y;ex=X/g+s[1]-U;ey=Y/g+s[2]-V;J=np.concatenate([np.stack([-X*Y/g**2,np.ones_like(X),0*X],1),np.stack([-Y*Y/g**2,0*X,np.ones_like(X)],1)]);e=np.concatenate([ex,ey]);W=np.concatenate([w,w])
        s=s-np.linalg.solve((J*W[:,None]).T@J+1e-9*np.eye(3),(J*W[:,None]).T@e);w=1/(1+(np.hypot(ex,ey)/1.)**2)
    return s,np.hypot(ex,ey)
best=None
for fx in (200,220,240,260):
    for fy in (420,450,480,510,540,570):
        c=0;tot=0
        for n,p,q in T[8:55]:
            if len(p)<40:continue
            s,e=fit(p,q,np.array([fx,fy]));c+=(e<.8).sum();tot+=len(p)
        if best is None or c>best[0]:best=(c,tot,fx,fy)
print('vanishing point',best[2:],'agree %.0f%%'%(100*best[0]/best[1]));F=np.array(best[2:],float);R=[]
for n,p,q in T:
    if len(p)<30:R.append([n,0,0,0,0,len(p)]);continue
    s,e=fit(p,q,F);R.append([n,*s,(e<1.).mean(),len(p)])
R=np.array(R);np.savez(D+'swirl/plane.npz',R=R,F=F)
print(' | '.join('%d: %.2f%% %+.1f %+.1f %.0f%%/%d'%(r[0],-r[1]*300*100,r[2],r[3],r[4]*100,r[5]) for r in R))
