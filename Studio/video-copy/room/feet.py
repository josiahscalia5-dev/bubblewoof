import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
r=[];n=6;src=sys.argv[2]
for f in [int(v) for v in sys.argv[3:]]:
    s=2.2;a=cv2.resize(cv2.imread(f'n/{f:03d}.png')[520:640,160:320],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    A=np.zeros((848,480),np.uint8);A[350:670,80:400]=cv2.resize(cv2.imread(f'{src}/{f:03d}.png',0),(320,320),interpolation=cv2.INTER_AREA);A=cv2.resize(A[520:640,160:320],None,fx=s,fy=s)
    e,_=cv2.findContours((A>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(a,e,-1,(0,255,0),1)
    cv2.putText(a,str(f),(4,20),0,.6,(255,255,255),2);r.append(a)
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,88])
