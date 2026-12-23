import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np
Q=cv2.imread(S+"wan/mid.png").astype(np.float32); m=np.zeros(Q.shape[:2],np.uint8)
q=[(664,340),(682,292),(706,258),(727,246),(745,300),(758,370),(758,430),(746,482),(724,535),(704,552),(684,530),(660,492),(655,440),(658,385)]
cv2.fillPoly(m,[np.int32([[x/2.4+250,y/2.4+300] for x,y in q])],255); w=cv2.GaussianBlur(m,(0,0),2.2).astype(np.float32)[...,None]/255
g=cv2.GaussianBlur(cv2.cvtColor(Q.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.0)[...,None]/255
y=np.arange(Q.shape[0],dtype=np.float32)[:,None,None]; k=np.clip((y-405)/115,0,1); tint=(1-k)*np.float32([205,132,82])+k*np.float32([190,104,120])      # blue above, purple below, like the tunnel next to it
R=Q*(1-w)+w*tint*(.62+.45*g); cv2.imwrite(S+"wan/mid.png",R.clip(0,255).round().astype(np.uint8))
z=lambda a:cv2.resize(a[190:560,150:700],None,fx=1.7,fy=1.7,interpolation=cv2.INTER_CUBIC); cv2.imwrite(S+"wan/mid_look.jpg",np.hstack([z(cv2.imread(S+"f2/n/012.png").astype(np.float32)),z(R)]).clip(0,255).astype(np.uint8),[1,92])
