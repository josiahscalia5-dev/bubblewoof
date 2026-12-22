# stillset.py seed : the chosen painted strip below the girl's video (still.py) -> strip/still_low.png (480 x 168), colour fitted to the video along the seam; sheet stillset.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
o=take('still'+sys.argv[1],5).astype(np.float32);print(o.shape,'movement between first and last',np.abs(o[1:].astype(np.float32)-o[4]).mean((1,2,3)).round(1))
R=[];S=[]
for i,n in enumerate(range(33,42)):
    v=small(n).astype(np.float32);p=o[i];d=v[-72:]-p[128:200];w=np.linspace(0,1,72)[:,None,None];e=(d*w).sum(0)/w.sum();e=cv2.GaussianBlur(e[None],(0,0),40)[0];s=p[-168:]+e[None]*np.linspace(1,.35,168)[:,None,None];S.append(s.clip(0,255))
k=8;s=S[k].astype(np.uint8);cv2.imwrite(D+'vace/strip/still_low.png',s)
for n in (1,20,41,45):R.append(np.vstack([small(n)[560:],s]))
cv2.imwrite('stillset.jpg',np.hstack(R),[1,92])
