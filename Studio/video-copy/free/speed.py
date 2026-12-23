import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np,json; from multiprocessing import Pool
cv2.setNumThreads(1)
def ride(k):
    m=cv2.imread(S+f"bw/nw/sn/{k:03d}.jpg")[0:864,0:1272].transpose(1,0,2)[:,72:792]; return cv2.warpAffine(m,np.float32([[1.5,0,0],[0,1.5*826.8/832,15.9]]),(480,832),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)
def pic(s,k): return ride(k) if s=="ride" else cv2.imread(S+f"wan/{s}/{k:03d}.png")
def one(a):
    s,k,d=a; g=[cv2.cvtColor(pic(s,q),cv2.COLOR_BGR2GRAY) for q in(k,k+d)]; f=cv2.DISOpticalFlow_create(2).calc(*g,None)/d
    Y,X=np.mgrid[30:330:6,15:465:6]; F=f[Y,X].reshape(-1,2); X=X.ravel().astype(float); Y=Y.ravel().astype(float); w=np.ones(len(X))
    for _ in range(12):      # zoom that fits the walls best, outliers count less
        A=np.zeros((2*len(X),3)); A[:len(X),0]=X; A[:len(X),1]=1; A[len(X):,0]=Y; A[len(X):,2]=1; b=np.r_[F[:,0],F[:,1]]; W=np.r_[w,w]; p=np.linalg.lstsq(A*W[:,None],b*W,rcond=None)[0]; r=np.hypot(F[:,0]-p[0]*X-p[1],F[:,1]-p[0]*Y-p[2]); w=1/np.sqrt(1+(r/(1+np.median(r)))**2)
    return s,k,p[0]
if __name__=="__main__":
    J=[("ride",k,1) for k in list(range(0,130,2))+list(range(140,215,2))]+[("tA",k,1) for k in range(1,57)]+[("tB",k,1) for k in range(1,65)]
    with Pool(4) as P: R=P.map(one,J,4)
    out={}
    for s,k,v in R: out.setdefault(s,{})[k]=v*(30 if s=="ride" else 16)
    json.dump(out,open(S+"wan/speed.json","w"))
    for s in out:
        q=sorted(out[s]); print(s,"zoom per second:"," ".join(f"{k}:{out[s][k]:.2f}" for k in q[::(4 if s=='ride' else 4)]))
