# color.py : colours of the approved video -> colours of the game's pictures. One straight formula per channel mix (3x4), from places both have (outside the second arch), many pictures at once
from base import *
A=[];B=[];y,x=np.mgrid[0:H,0:W];x=(x+.5)/K+X0;y=(y+.5)/K+Y0
g=lambda m:cv2.GaussianBlur(m,(0,0),2.2)
for i in range(12,70,4):
    a=g(ext(i));b=g(ref(i));ok=((y<175)|(x>335))&(x>2)&(y>66)&(x<392)&~((x<110)&(y<110))
    if i>=54:ok=(x>2)&(y>66)&(x<392)&~((x<110)&(y<110))
    ok&=(a.max(2)<246)&(b.max(2)<246)
    s=np.random.RandomState(i).rand(H,W)<.12;ok&=s
    A.append(b[ok]);B.append(a[ok])
A=np.vstack(A);B=np.vstack(B);X=np.hstack([A,np.ones((len(A),1),np.float32)])
w=np.ones(len(X))
for _ in range(6):
    M=np.linalg.lstsq(X*w[:,None],B*w[:,None],rcond=None)[0];r=np.abs(X@M-B).max(1);w=1/np.maximum(1,r/2)**.5
print(len(X));print(np.round(M.T,4));print('left over: mean',np.round(np.abs(X@M-B).mean(0),2),'before',np.round(np.abs(A-B).mean(0),2),'95%',np.round(np.percentile(np.abs(X@M-B),95,axis=0),2))
np.save('color.npy',M.T.astype(np.float32))
