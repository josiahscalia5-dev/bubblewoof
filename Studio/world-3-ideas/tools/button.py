# button.py : one gold button lying on the water, cut out of the owner's own World 1 (picture 18 of the approved video)
import numpy as np,cv2
S='/tmp/claude-0/s/248242175845/scratchpad/';a=cv2.imread(S+'ref/w18.png').astype(np.float32);x0,y0,x1,y1=236,872,428,1004;c=a[y0:y1,x0:x1];h,w=c.shape[:2]
k=np.clip((c[...,2]-c[...,0]-70)/50,0,1)*np.clip((c[...,2]-120)/40,0,1);m=(k>.5).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,21)))
n,l,st,_=cv2.connectedComponentsWithStats(m);i=1+np.argmax(st[1:,4]);m=(l==i).astype(np.uint8);hull=cv2.convexHull(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0]);m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[hull],1)
al=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.1);ys,xs=np.where(al>.02);q=np.dstack([c,al*255])[ys.min():ys.max()+1,xs.min():xs.max()+1];cv2.imwrite(S+'paint/refs/button.png',q.clip(0,255).astype(np.uint8))
z=q[...,3:]/255;v=q[...,:3]*z+np.array([80,34,26])*(1-z);cv2.imwrite(S+'paint/refs/button_look.png',cv2.resize(np.hstack([c[ys.min():ys.max()+1,xs.min():xs.max()+1],v]),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8));print(q.shape)
