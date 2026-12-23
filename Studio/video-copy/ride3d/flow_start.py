# flow_start.py : picture 54 (2.25 s) of the owner's Google Flow film as the next start picture: the small ball under him painted out (free fill-in model LaMa), then sharpened by g/srov.py
import sys,os; S="/tmp/claude-0/s/518830892029/scratchpad/"; os.chdir(S+"nw"); _a=sys.argv; sys.argv=["x"]; exec(open("g/lama.py").read().split('if __name__=="__main__"')[0]); sys.argv=_a
import cv2,numpy as np
F=S+"v3/flow/"; P=cv2.imread(F+"n/054.png"); u=np.zeros(P.shape[:2],np.uint8); cv2.ellipse(u,(421,953),(25,23),0,0,360,255,-1); X,Y=180,432; Q=P.copy()
c=lama(P[Y:Y+848,X:X+480].astype(np.float32),u[Y:Y+848,X:X+480],336).clip(0,255); w=cv2.GaussianBlur(cv2.dilate(u,np.ones((5,5),np.uint8)).astype(np.float32)/255,(0,0),1.5)[Y:Y+848,X:X+480,None]
Q[Y:Y+848,X:X+480]=(P[Y:Y+848,X:X+480]*(1-w)+c*w).round().astype(np.uint8); os.makedirs(F+"f",exist_ok=True); cv2.imwrite(F+"f/054.png",Q)
z=lambda a:cv2.resize(a[880:1010,310:530],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); cv2.imwrite(F+"ball.jpg",np.hstack([z(P),z(Q)]),[1,92])
