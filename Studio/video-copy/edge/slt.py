import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib');sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/edge')
out=sys.argv[1];P=[int(v) for v in sys.argv[2:]];sys.argv=['x','0','1']
import slide,cv2,numpy as np
R=[]
for v in P:
    C,M,Z,E=slide.do(v+12);s=np.s_[110:420,0:330];r=(E*.6);r[...,2]+=M[...,0]/255.*.6;r[...,1]+=Z*.5
    a=(E[s]*255).clip(0,255).astype(np.uint8).copy();cv2.putText(a,str(v),(6,24),0,.8,(255,255,255),2);a=a.astype(np.float32)/255;R.append(np.vstack([a,C[s],r[s]]).clip(0,1))
cv2.imwrite(out,(np.hstack(R)*255).astype(np.uint8),[1,88])
