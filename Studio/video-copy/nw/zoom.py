# zoom.py: how the ring band (upper part, above the river) grows from picture to picture: scale and the point it grows from
import sys,json; sys.path.insert(0,sys.argv[1]+"/bw/pylib")
import numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
G=lambda n:cv2.cvtColor(cv2.imread(f"n/{n:03d}.png"),cv2.COLOR_BGR2GRAY)
yy,xx=np.mgrid[0:848,0:480]
gu=[(0,288,283,139),(20,286,281,146),(40,284,283,170),(52,275,283,190),(66,264,286,228)]
def ringat(n): return [np.interp(n,[g[0] for g in gu],[g[k] for g in gu]) for k in(1,2,3)]
def pair(a,b,lo,hi):
    cx,cy,r=ringat(a); d=np.hypot(xx-cx,yy-cy); m=((d>r*lo)&(d<r*hi)&(yy<cy+r*.25)).astype(np.uint8)*255; m[:90,:70]=0
    A,B=G(a),G(b); p=cv2.goodFeaturesToTrack(A,400,.01,5,mask=m); q,s,_=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(21,21),maxLevel=3); w,s2,_=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(21,21),maxLevel=3)
    ok=(s.ravel()==1)&(np.abs(w-p).reshape(-1,2).max(1)<.7); M,inl=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=1.2)
    sc=np.hypot(M[0,0],M[1,0]); an=np.degrees(np.arctan2(M[1,0],M[0,0])); f=np.linalg.solve(np.eye(2)-M[:,:2],M[:,2]) if abs(sc-1)>.004 else (np.nan,np.nan)
    return a,b,round(sc,4),round(an,2),[round(float(v),1) for v in f],int(inl.sum()),int(ok.sum()),M.tolist()
jobs=[(a,a+4) for a in range(0,64,4)]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda j:pair(*j,.88,1.16),jobs))
s=1
for r in R: s*=r[2]; print(*r[:7],"size since 0: %.3f"%s)
json.dump(R,open("zoom.json","w"))
print("whole wall outside the ring")
with ThreadPoolExecutor(4) as ex: Q=list(ex.map(lambda j:pair(*j,1.2,2.2),jobs[:11]))
for r in Q: print(*r[:7])
