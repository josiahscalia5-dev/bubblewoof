# lay.py OUT.jpg FOLDER SCALE k,k,k : main | clean | his cover, side by side, whole sheet
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); import cv2,numpy as np,os
S="/tmp/claude-0/s/518830892029/scratchpad/nw/"+sys.argv[2]+"/"; f=float(sys.argv[3]); o=[]
for k in [int(v) for v in sys.argv[4].split(",") if v]:
    A=cv2.imread(f"{S}{k:03d}.png"); C=cv2.imread(f"{S}{k:03d}c.png"); a=cv2.imread(f"{S}{k:03d}a.png",0)
    if C is None: o.append(A); continue
    cv2.rectangle(A,(48,104),(528,952),(255,255,255),1); cv2.putText(A,str(k),(60,140),0,1,(255,255,255),2); D=np.abs(A.astype(int)-C).max(2); V=C.copy(); V[a>127]=(V[a>127]*.6+np.array([0,90,0])).astype(np.uint8); o.append(np.hstack([A,C,np.dstack([np.clip(D*4,0,255).astype(np.uint8)]*3)]))
cv2.imwrite(sys.argv[1],cv2.resize(np.hstack(o),None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[1,86])
