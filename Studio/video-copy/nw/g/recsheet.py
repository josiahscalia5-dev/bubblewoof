# recsheet.py OUT.jpg folder first last step cols width : contact sheet of a recording, seconds written on it
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); import cv2,numpy as np
out,d=sys.argv[1:3]; a,b,s,c,w=map(int,sys.argv[3:8]); o=[]
for n in range(a,b,s):
    q=cv2.imread(f"{d}/{n:05d}.jpg"); 
    if q is None: break
    q=cv2.resize(q,(w,round(w*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(q,f"{n/60:.1f}",(5,q.shape[0]-8),0,.55,(0,0,0),4); cv2.putText(q,f"{n/60:.1f}",(5,q.shape[0]-8),0,.55,(255,255,255),1); o.append(q)
while len(o)%c: o.append(np.zeros_like(o[0]))
cv2.imwrite(out,np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]),[1,88])
