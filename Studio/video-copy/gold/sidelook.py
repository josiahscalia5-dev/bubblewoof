# sidelook.py out.jpg folder pictures... : left (x -48..90) and right (390..528) side of the tall picture, y -104..848
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/r2/stage/'+sys.argv[2]+'/';R=[]
for f in map(int,sys.argv[3:]):
    o=cv2.imread(D+f'{f:03d}.jpg');a=np.vstack([o[880:984,600:1176],cv2.resize(cv2.transpose(o[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA)]);a=np.hstack([a[:,:138],np.zeros((a.shape[0],3,3),np.uint8),a[:,-138:]]).copy()
    for x in (48,138+3+90):cv2.line(a,(x,0),(x,8),(0,0,255),2)
    cv2.putText(a,str(f),(4,26),0,.8,(255,255,255),2);R.append(a);R.append(np.zeros((a.shape[0],8,3),np.uint8))
a=np.hstack(R);k=min(1,1900/a.shape[1]);cv2.imwrite(sys.argv[1],cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),[1,90])
