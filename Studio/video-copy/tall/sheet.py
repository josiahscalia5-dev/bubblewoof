# sheet.py out.jpg scale columns pictures... : finished tall pictures (film/) side by side, the seams marked with small ticks at the edge
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
z=float(sys.argv[2]);k=int(sys.argv[3]);R=[]
for n in map(int,sys.argv[4:]):
    a=cv2.imread('/tmp/claude-0/s/518830892029/scratchpad/tall/film/%04d.png'%n);a=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_AREA);h,w=a.shape[:2]
    for y in (156,1428):cv2.line(a,(0,int(y*z)),(5,int(y*z)),(0,255,0),1);cv2.line(a,(w-6,int(y*z)),(w-1,int(y*z)),(0,255,0),1)
    cv2.putText(a,str(n),(6,22),0,.7,(0,0,0),4);cv2.putText(a,str(n),(6,22),0,.7,(255,255,255),2);R.append(a)
while len(R)%k:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]),[1,92])
