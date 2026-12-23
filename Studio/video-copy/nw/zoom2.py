# zoom2.py A B STEP X0 Y0 X1 Y1: growth and heading point of the drum wall between two pictures (box, without him and the river)
import sys; sys.path.insert(0,sys.argv[1]+"/bw/pylib")
import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1); a0,b0,st=map(int,sys.argv[2:5]); x0,y0,x1,y1=map(int,sys.argv[5:9])
G=lambda n:cv2.cvtColor(cv2.imread(f"n/{n:03d}.png"),cv2.COLOR_BGR2GRAY)
def pair(a):
    b=a+st; A,B=G(a),G(b); m=np.zeros(A.shape,np.uint8); m[y0:y1,x0:x1]=255; m[:70,:70]=0
    p=cv2.goodFeaturesToTrack(A,700,.01,5,mask=m); q,s,_=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(21,21),maxLevel=3); w,_,_=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(21,21),maxLevel=3)
    ok=(s.ravel()==1)&(np.abs(w-p).reshape(-1,2).max(1)<.7); M,inl=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=2.0)
    sc=np.hypot(M[0,0],M[1,0]); an=np.degrees(np.arctan2(M[1,0],M[0,0])); f=np.linalg.solve(np.eye(2)-M[:,:2],M[:,2])
    return a,b,round(float(sc),4),round(float(an),2),[round(float(v),1) for v in f],int(inl.sum()),int(ok.sum())
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(pair,range(a0,b0,st)): print(*r)
