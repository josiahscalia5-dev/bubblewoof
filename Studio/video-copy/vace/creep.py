# creep.py : how the camera creeps in the girl's film, pictures 1..60: movement of picture n against picture 41 in the lower part (basket, floor) and in the upper part (wall) -> creep.npy (n, side, a b tx c d ty : point of n -> point of 41)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
def pts(a,b,y0,y1):                               # points of a found again in b
    ga,gb=[cv2.cvtColor(v,cv2.COLOR_BGR2GRAY) for v in (a,b)];m=np.zeros_like(ga);m[y0:y1]=255
    if y1>800:m[800:848,330:480]=0
    p=cv2.goodFeaturesToTrack(ga,900,.004,5,mask=m);q,s,_=cv2.calcOpticalFlowPyrLK(ga,gb,p,None,winSize=(25,25),maxLevel=4);r,s2,_=cv2.calcOpticalFlowPyrLK(gb,ga,q,None,winSize=(25,25),maxLevel=4)
    k=(s[:,0]>0)&(s2[:,0]>0)&(np.linalg.norm(p-r,axis=2)[:,0]<.5);return p[k,0],q[k,0]
o=[];ref=small(41)
for side,(y0,y1) in (('low',(690,846)),('top',(0,150))):
    for n in range(1,61):
        p,q=pts(small(n),ref,y0,y1);A,inl=cv2.estimateAffinePartial2D(p,q,method=cv2.RANSAC,ransacReprojThreshold=1.2,maxIters=5000);e=np.linalg.norm(p@A[:,:2].T+A[:,2]-q,axis=1)[inl[:,0]>0]
        o.append((n,0 if side=='low' else 1,*A.ravel()));s=np.hypot(A[0,0],A[1,0])
        if n in (1,5,10,15,20,25,30,35,38,41,44,46,48,50,55,60):c=np.array([240.,848 if side=='low' else 0]);print(side,n,'points',len(p),'fit',int(inl.sum()),'scale %.4f'%s,'point',(A[:,:2]@c+A[:,2]).round(2)-c,'err %.2f'%e.mean())
np.save('creep.npy',np.array(o))
