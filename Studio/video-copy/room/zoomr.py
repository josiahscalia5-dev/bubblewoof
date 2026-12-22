# zoomr.py out cols pictures... : the cut-out in use (matte_r if there, else matte), outline at 50% green and at 10% yellow
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
r=[];n=int(sys.argv[2])
for f in [int(v) for v in sys.argv[3:]]:
    p=f'matte_r/{f:03d}.png' if os.path.exists(f'matte_r/{f:03d}.png') else f'matte/{f:03d}.png'
    s=1.35;a=cv2.resize(cv2.imread(f'n/{f:03d}.png')[380:660,110:370],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    A=np.zeros((848,480),np.uint8);A[350:670,80:400]=cv2.resize(cv2.imread(p,0),(320,320),interpolation=cv2.INTER_AREA);A=cv2.resize(A[380:660,110:370],None,fx=s,fy=s)
    for t,c in((26,(0,255,255)),(127,(0,255,0))):
        e,_=cv2.findContours((A>t).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(a,e,-1,c,1)
    cv2.putText(a,str(f)+('' if 'matte_r' in p else ' o'),(6,24),0,.8,(255,255,255),2);r.append(a)
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,86])
