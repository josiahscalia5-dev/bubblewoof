import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
W='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/';R=[];y0,y1,x0,x1=[int(v) for v in sys.argv[2].split(',')]
for v in [int(q) for q in sys.argv[3:]]:
    f=v+12;E=cv2.resize(cv2.imread(W+f'ext/{f:03d}.png'),(576,1120),interpolation=cv2.INTER_AREA)[404:1120];g=cv2.imread(W+f'cw/{f:03d}.png');m=cv2.imread(W+f'cw/{f:03d}_m.png');q=lambda a:cv2.resize(a[y0-300:y1-300,x0+48:x1+48],None,fx=1.05,fy=1.05,interpolation=cv2.INTER_CUBIC)
    a=q(E).copy();cv2.putText(a,str(v),(6,30),0,1,(255,255,255),2);R.append(np.vstack([a,q(g),q(cv2.cvtColor(m[...,0],cv2.COLOR_GRAY2BGR))]))
cv2.imwrite(sys.argv[1],np.hstack(R),[1,90])
