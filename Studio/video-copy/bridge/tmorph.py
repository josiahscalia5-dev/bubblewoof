import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/bridge')
from swing import *
import morph as mo
R=[]
for n in (209,211,213):
    F=him2(n);Q=real(n-P0)
    for P in (F,Q):
        m=mo.marks(P[430:1260,130:734]);v=((P[...,:3]+np.array([.6,.5,.2],np.float32)*(1-P[...,3:]))*255).clip(0,255).astype(np.uint8)[430:1260,130:734].copy()
        for i,(x,y) in enumerate(m):cv2.circle(v,(int(x),int(y)),4,(0,255,255),-1);cv2.putText(v,str(i),(int(x)+5,int(y)-3),0,.45,(255,255,255),1)
        R.append(v)
cv2.imwrite(B+'d.jpg',np.hstack(R),[1,85])
