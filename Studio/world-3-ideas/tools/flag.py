# flag.py : the red and white sock of the owner's opening film as a flag (cuff at the pole on the left, toe flying to the right)
import numpy as np,cv2
cv2.setNumThreads(1)
S='/tmp/claude-0/s/248242175845/scratchpad/';a=cv2.imread(S+'ref/sock_look.png');h,w=a.shape[:2]
P=np.array([(300,122),(400,72),(520,42),(640,70),(700,108),(690,190),(640,212),(600,268),(570,320),(528,420),(512,500),(484,640),(440,750),(398,815),(330,882),(262,898),(175,866),(112,806),(76,722),(68,655),(86,590),(124,480),(156,350),(180,262),(222,196)],np.int32)
m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[P],255);m=cv2.GaussianBlur(m,(0,0),3)
r=np.dstack([a,m]).astype(np.float32);r[...,:3]*=r[...,3:]/255
A=cv2.getRotationMatrix2D((370,480),107.5,1.0);A[0,2]+=560-370;A[1,2]+=360-480;q=cv2.warpAffine(r,A,(1120,720),flags=cv2.INTER_AREA)
Y,X=np.mgrid[0:720,0:1120].astype(np.float32);t=(X-120)/880;q=cv2.remap(q,X,Y+34*np.sin(t*5.2)*np.clip(t,0,1),cv2.INTER_LINEAR);s=1+.16*np.cos(t*5.2)*np.clip(t*2,0,1);q[...,:3]*=s[...,None]
ys,xs=np.where(q[...,3]>20);q=q[ys.min():ys.max()+1,xs.min():xs.max()+1];q=cv2.resize(q,(360,int(360*q.shape[0]/q.shape[1])),interpolation=cv2.INTER_AREA);q[...,:3]=q[...,:3]/np.maximum(q[...,3:]/255,.02);cv2.imwrite(S+'paint/refs/flag.png',q.clip(0,255).astype(np.uint8))
al=q[...,3:]/255;cv2.imwrite(S+'paint/refs/flag_look.png',(q[...,:3]*al+np.array([110,50,45])*(1-al)).clip(0,255).astype(np.uint8));print(q.shape)
