import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from low import *
r=film.take('lowA');print(r.shape,r.dtype)
R=[]
for f in (130,131,132,133,134,135,136,137):
    v=r[f-124].copy();v=cv2.resize(v,None,fx=1.1,fy=1.1,interpolation=cv2.INTER_CUBIC);cv2.putText(v,str(f),(6,24),0,.8,(255,255,255),2);R.append(v)
cv2.imwrite('w1.jpg',np.vstack([np.hstack(R[:4]),np.hstack(R[4:])]).clip(0,255).astype(np.uint8),[1,92])
