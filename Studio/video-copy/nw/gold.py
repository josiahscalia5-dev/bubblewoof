# gold.py: how the steel ring around the golden swirl grows (pictures 124..174): tracked on the steel and the drum just outside the swirl
from geo import *
cv2.setNumThreads(1)
G=lambda n:cv2.cvtColor(cv2.imread(f"c/{n:03d}.png"),cv2.COLOR_BGR2GRAY)
key={124:(278,272,58),130:(273,274,67),140:(256,274,93),149:(250,284,110),156:(242,284,120),160:(241,285,134),164:(241,287,145),167:(240,288,157),172:(238,288,172)}
ks=sorted(key); at=lambda n:[np.interp(n,ks,[key[k][i] for k in ks]) for i in(0,1,2)]
def pair(a,b):
    x,y,r=at(a); d=np.hypot(xx-x,yy-y); m=((d>r*1.05)&(d<r*1.75)&(yy<y+r*.35)).astype(np.uint8)*255
    A,B=G(a),G(b); p=cv2.goodFeaturesToTrack(A,500,.006,4,mask=m); q,s,_=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(21,21),maxLevel=3); w,_,_=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(21,21),maxLevel=3)
    ok=(s.ravel()==1)&(np.abs(w-p).reshape(-1,2).max(1)<.8); M,inl=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=1.5); sc=np.hypot(M[0,0],M[1,0]); f=np.linalg.solve(np.eye(2)-M[:,:2],M[:,2]); return a,b,round(float(sc),4),[round(float(v),1) for v in f],int(inl.sum()),int(ok.sum()),M.tolist()
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda a:pair(a,a+2),range(124,174,2)))
s=1
for r in R: s*=r[2]; print(*r[:6],"size since 124: %.3f"%s)
json.dump(R,open("gold.json","w"))
