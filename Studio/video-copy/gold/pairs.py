# pairs.py out.jpg columns before after pictures... : the whole tall picture (x -48..528, y -104..848) before (above) and after (below)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/r2/stage/';C=int(sys.argv[2]);R=[];k=.42
for f in map(int,sys.argv[5:]):
    q=[]
    for s in sys.argv[3:5]:
        o=cv2.imread(D+s+f'/{f:03d}.jpg');M=cv2.resize(cv2.transpose(o[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA);q.append(cv2.resize(np.vstack([o[880:984,600:1176],M]),None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
    a=np.vstack(q);cv2.putText(a,str(f),(6,22),0,.7,(255,255,255),2);R.append(a)
while len(R)%C:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+C]) for i in range(0,len(R),C)]),[1,88])
