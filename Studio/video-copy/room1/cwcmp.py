# cwcmp.py out.jpg pictures... : hidden world: film | new | new with crisp buttons beside the owner's picture | difference
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
W='/tmp/claude-0/s/518830892029/scratchpad/r1/';R=[]
for f in map(int,sys.argv[2:]):
    a=cv2.imread(W+f'cw_film/{f:03d}.png');b=cv2.imread(W+f'cw/{f:03d}.png');m=cv2.imread(W+f'cw_film/{f:03d}_m.png')[...,0];n=cv2.imread(W+f'cw/{f:03d}_m.png')[...,0]
    d=np.abs(cv2.GaussianBlur(a.astype(np.float32),(0,0),2)-cv2.GaussianBlur(b.astype(np.float32),(0,0),2)).max(-1);d=np.repeat((d*4).clip(0,255)[...,None],3,2).astype(np.uint8);dm=np.repeat((cv2.absdiff(m,n).astype(np.float32)*4).clip(0,255)[...,None],3,2).astype(np.uint8)
    q=[cv2.resize(v[0:430],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA) for v in (a,b,d,dm)];cv2.putText(q[0],str(f),(5,20),0,.7,(255,255,255),2);R.append(np.vstack(q))
cv2.imwrite(sys.argv[1],np.hstack(R),[1,88])
