# phone.py out.jpg pictures... : finished pictures as the owner's phone shows them (720x1602: film x 48.. about 381 wide), before and after are not shown, only after
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from gold import *
want=[int(v) for v in sys.argv[2:]];R=[]
def tall(o):
    M=cv2.transpose(o[0:864,0:1272]);T=cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC);L=cv2.resize(o[880+8:1056,8:584],(864,252),interpolation=cv2.INTER_CUBIC);return np.vstack([T,M,L])
for f,o in frames(0,max(want)+1):
    if f in want:
        a=tall(fix(f,o))[33:33+1602,72:792];b=cv2.resize(a,(360,801),interpolation=cv2.INTER_AREA);cv2.putText(b,str(f),(6,24),0,.8,(255,255,255),2);R.append(b)
n=int(__import__('os').environ.get('N','6'))
while len(R)%n:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[k:k+n]) for k in range(0,len(R),n)]),[1,88])
