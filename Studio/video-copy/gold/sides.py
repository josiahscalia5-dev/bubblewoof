import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1/'
side,out=sys.argv[1:3];R=[]
for f in map(int,sys.argv[3:]):
    a=cv2.imread(D+f'ext/{f:03d}.png')[:1500];a=a[:,:150] if side=='l' else a[:,-150:];a=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);x=36 if side=='l' else 75-36;a[:12,x-1:x+1]=(0,255,0);a[-12:,x-1:x+1]=(0,255,0);cv2.putText(a,str(f),(2,26),0,.5,(0,255,255),1,cv2.LINE_AA);R.append(a)
n=32
while len(R)%n:R.append(R[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(R[k:k+n]) for k in range(0,len(R),n)]),[1,88])
