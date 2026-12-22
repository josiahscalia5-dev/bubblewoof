# zoomo.py out cols folder pictures... : outline at 50% green, 10% yellow, small
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
r=[];n=int(sys.argv[2]);src=sys.argv[3]
for f in [int(v) for v in sys.argv[4:]]:
    s=.56;a=cv2.resize(cv2.imread(f'n/{f:03d}.png')[370:680,90:390],None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    A=np.zeros((848,480),np.uint8);A[350:670,80:400]=cv2.resize(cv2.imread(f'{src}/{f:03d}.png',0),(320,320),interpolation=cv2.INTER_AREA);A=cv2.resize(A[370:680,90:390],None,fx=s,fy=s)
    for t,c in((26,(0,255,255)),(127,(0,255,0))):
        e,_=cv2.findContours((A>t).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(a,e,-1,c,1)
    cv2.putText(a,str(f),(4,16),0,.55,(255,255,255),2);r.append(a)
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,86])
