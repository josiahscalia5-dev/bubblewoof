# cmp.py OUT.jpg k,k,k : approved drawing | the same part of the large sheet | difference x4 ; and in numbers, outside his place
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); import cv2,numpy as np,os
S="/tmp/claude-0/s/518830892029/scratchpad/nw/"; rows=[]
for k in [int(v) for v in sys.argv[2].split(",") if v]:
    A=cv2.imread(f"{S}bs/{k:03d}.png").astype(np.float32); B=cv2.imread(f"{S}bt/{k:03d}.png").astype(np.float32)[104:952,48:528]; D=np.abs(A-B).max(2); m=D[:380]; w=D[700:]; print(k,"walls mean %.2f  over 12: %.2f%%   water below him mean %.2f over 12: %.2f%%"%(m.mean(),(m>12).mean()*100,w.mean(),(w>12).mean()*100)); rows.append(np.vstack([A,B,np.repeat((D*4)[...,None],3,2)]))
cv2.imwrite(sys.argv[1],cv2.resize(np.hstack(rows).clip(0,255).astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA),[1,85])
