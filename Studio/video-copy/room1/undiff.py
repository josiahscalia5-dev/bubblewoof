import sys
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
from unpack2 import *
T=[]
for f in [int(v) for v in sys.argv[2:]]:
    o=cv2.imread(f'un/{f:03d}.png');E=outer(o);r=np.s_[round(MT*K):round(MT*K)+1272,round(MX*K):round(MX*K)+720];A=E[r];B=frame(f);d=np.abs(cv2.GaussianBlur(A,(0,0),2)-cv2.GaussianBlur(B,(0,0),2)).max(-1);T.append(np.vstack([cv2.resize(q,(240,424),interpolation=cv2.INTER_AREA) for q in (A,B,np.repeat((d*4).clip(0,1)[...,None],3,2))]))
cv2.imwrite(sys.argv[1],(np.hstack(T).clip(0,1)*255).astype(np.uint8),[1,88])
