# sv.py out cols frames : the slide's outline (S=.5) drawn on the picture
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from clean import *
r=[];n=int(sys.argv[2]);s=1.25
for f in [int(v) for v in sys.argv[3:]]:
    S=shape(f)[0];a=(cv2.resize(patch(f)[90:400,48:528],None,fx=s,fy=s)*255).clip(0,255).astype(np.uint8).copy()
    e,_=cv2.findContours((cv2.resize(S[90:400,48:528],None,fx=s,fy=s)>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(a,e,-1,(0,255,255),1);cv2.putText(a,str(f),(6,24),0,.8,(255,255,255),2);r.append(a)
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,84])
