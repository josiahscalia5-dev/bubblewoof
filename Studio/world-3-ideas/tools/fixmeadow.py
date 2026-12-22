# fixmeadow.py : takes the painted toy's second button and the sun's face out of the meadow picture
import numpy as np,cv2
cv2.setNumThreads(2)
S='/tmp/claude-0/s/248242175845/scratchpad/paint/';w=cv2.imread(S+'out/meadow_a_up.png').astype(np.float32);H,W=w.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32)
# sun: middle and radius of the round yellow disc without its rays
cx,cy,r=545,206,103;d=np.hypot(X-cx,Y-cy)/r;g=np.array([62,205,253],np.float32)*(1.03-.16*np.clip(d,0,1)[...,None]**2)+np.array([40,30,2],np.float32)*np.exp(-(((X-cx+34)/60)**2+((Y-cy+42)/48)**2))[...,None]
m=np.clip((.93-d)/.10,0,1)[...,None];w=w*(1-m)+g*m
# painted toy right of the hat: clean water from a little further right, soft edge
x0,x1,y0,y1,sh=668,722,1048,1212,46;m=np.zeros((H,W),np.float32);m[y0:y1,x0:x1]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None];w=w*(1-m)+np.roll(w,-sh,axis=1)*m
cv2.imwrite(S+'out/meadow_b_up.png',w.clip(0,255).astype(np.uint8))
