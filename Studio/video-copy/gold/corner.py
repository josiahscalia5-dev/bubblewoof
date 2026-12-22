import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/r2/stage/';L=[]
own='/tmp/claude-0/s/518830892029/scratchpad/r2/n/%03d.png'
for f in map(int,sys.argv[2:]):
    q=[]
    for s in ('sn_gold','sn'):
        o=cv2.imread(D+s+f'/{f:03d}.jpg');a=np.vstack([cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC),cv2.transpose(o[0:864,0:1272])])[60:460,0:460].copy();q.append(a)
    n=cv2.imread(own%f);h,w=n.shape[:2];k=w/480;n=cv2.resize(n[:int((460-156)/1.5*k)+1,:int((460-72)/1.5*k)+1],(388,304));e=np.zeros((400,460,3),np.uint8);e[96:400,72:460]=n;q.append(e)
    a=np.vstack(q);cv2.putText(a,str(f),(5,28),0,.9,(255,255,255),2);L.append(a)
cv2.imwrite(sys.argv[1],np.hstack(L),[1,90])
