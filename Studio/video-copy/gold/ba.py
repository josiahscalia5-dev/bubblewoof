# ba.py out.jpg columns pictures... : laundry room before (upper row) | after (lower row), tall pictures as on a phone, from the finished films (r2/stage/sn_first = before, sn = after)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/r2/stage/';C=int(sys.argv[2]);P=[int(v) for v in sys.argv[3:]];k=.42
def tall(o):
    M=cv2.transpose(o[0:864,0:1272]);T=cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC);L=cv2.resize(o[888:1056,8:584],(864,252),interpolation=cv2.INTER_CUBIC);a=np.vstack([T,M,L]);return cv2.resize(a[:,72:792],None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
R=[]
for f in P:
    a=np.vstack([tall(cv2.imread(D+f'{d}/{f:03d}.jpg'))[int(60*k):int(1500*k)] for d in ('sn_first','sn')]).copy();cv2.putText(a,str(f),(6,24),0,.8,(255,255,255),2);R.append(a)
while len(R)%C:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+C]) for i in range(0,len(R),C)]),[1,86])
