import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
W='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/';R=[]
for v in [int(q) for q in sys.argv[2:]]:                  # v = picture of the ride
    f=v+12;E=cv2.resize(cv2.imread(W+f'ext/{f:03d}.png'),(576,1120),interpolation=cv2.INTER_AREA)[404:1120];g=cv2.imread(W+f'cw/{f:03d}.png');m=cv2.imread(W+f'cw/{f:03d}_m.png');
    if not R:print(g.shape,m.shape)
    m=cv2.resize(m,(576,716),interpolation=cv2.INTER_LINEAR);s=np.s_[110:420,0:330];r=E.astype(np.float32);r=r*.6+np.dstack([m[...,0]*0,m[...,0]*0,m[...,0]]).astype(np.float32)*.7
    a=E[s].copy();cv2.putText(a,str(v),(6,24),0,.8,(255,255,255),2);R.append(np.vstack([a,g[s],r[s].clip(0,255).astype(np.uint8),cv2.cvtColor(m[...,0],cv2.COLOR_GRAY2BGR)[s]]))
cv2.imwrite(sys.argv[1],np.hstack(R),[1,88])
