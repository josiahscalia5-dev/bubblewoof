import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/'
R=[]
for f in [int(v) for v in sys.argv[2:]]:
    a=cv2.imread(D+f'bw/r2/n/{f:03d}.png')
    for v in range(0,481,60):cv2.line(a,(v,0),(v,847),(255,255,255) if v%240==0 else (120,120,120),1)
    for v in range(0,848,60):cv2.line(a,(0,v),(479,v),(255,255,255) if v%240==0 else (120,120,120),1)
    a=a[:660];cv2.putText(a,str(f),(6,30),0,1,(0,255,255),2);R.append(a)
while len(R)%6:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[k:k+6]) for k in range(0,len(R),6)]),[1,85])
