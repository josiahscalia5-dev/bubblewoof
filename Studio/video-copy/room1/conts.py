import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
r=[];src=sys.argv[2]
for f in [int(v) for v in sys.argv[3:]]:
    a=cv2.imread(f'n/{f:03d}.png')[330:680,70:410].copy();A=np.zeros((848,480),np.uint8);A[350:670,80:400]=cv2.resize(cv2.imread(f'{src}/{f:03d}.png',0),(320,320),interpolation=cv2.INTER_AREA)
    e,_=cv2.findContours((A[330:680,70:410]>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(a,e,-1,(0,255,0),1)
    cv2.putText(a,str(f),(8,26),0,.8,(255,255,255),2);r.append(cv2.resize(a,(170,175),interpolation=cv2.INTER_AREA))
while len(r)%11: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+11]) for i in range(0,len(r),11)]),[1,86])
