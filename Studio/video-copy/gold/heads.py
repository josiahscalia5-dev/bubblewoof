# heads.py out.jpg columns folder pictures... : the strip above the video with the upper part of the video (red mark = where the video begins)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/r2/stage/'+sys.argv[3]+'/';C=int(sys.argv[2]);R=[];k=.56
for f in map(int,sys.argv[4:]):
    o=cv2.imread(D+f'{f:03d}.jpg');M=cv2.resize(cv2.transpose(o[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA);a=np.vstack([o[880:984,600:1176],M[:300]]);cv2.line(a,(0,104),(8,104),(0,0,255),2);cv2.putText(a,str(f),(12,26),0,.9,(255,255,255),2);R.append(cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
while len(R)%C:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+C]) for i in range(0,len(R),C)]),[1,88])
