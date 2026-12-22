# strip.py out.jpg top|low scale columns pictures... : only the strip and some of the film next to it (720 wide)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
side=sys.argv[2];z=float(sys.argv[3]);k=int(sys.argv[4]);R=[]
for n in map(int,sys.argv[5:]):
    a=cv2.imread('/tmp/claude-0/s/518830892029/scratchpad/tall/film/%04d.png'%n);a=a[:330] if side=='top' else a[1300:]
    a=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_AREA);h,w=a.shape[:2];y=int((156 if side=='top' else 128)*z)
    cv2.line(a,(0,y),(6,y),(0,255,0),1);cv2.line(a,(w-7,y),(w-1,y),(0,255,0),1);a=cv2.copyMakeBorder(a,0,3,0,3,cv2.BORDER_CONSTANT)
    cv2.putText(a,str(n),(6,22),0,.7,(0,0,0),4);cv2.putText(a,str(n),(6,22),0,.7,(255,255,255),2);R.append(a)
while len(R)%k:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]),[1,93])
