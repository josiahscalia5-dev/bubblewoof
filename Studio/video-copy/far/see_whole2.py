# reference against the ORIGINAL films, every 3rd picture, colours evened out per room: lists real changes of content
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
def ref(n):return cv2.resize(cv2.imread(S+f'hd/{n:04d}.jpg')[4:1276],(480,848),interpolation=cv2.INTER_AREA).astype(np.float32)
def orig(n,room):
    k=n if room==1 else n-317
    return cv2.imread(S+f'orig{room}/{k:04d}.png').astype(np.float32)
g=lambda v,s=2.2:cv2.GaussianBlur(v,(0,0),s)
def fit(ids,room):
    A=np.concatenate([g(orig(n,room))[::7,::7].reshape(-1,3) for n in ids]);B=np.concatenate([g(ref(n))[::7,::7].reshape(-1,3) for n in ids]);return np.linalg.lstsq(np.c_[A,np.ones(len(A))],B,rcond=None)[0]
M={1:fit(range(60,300,15),1),2:fit(range(370,670,15),2)}
for r in M:print('room',r,'colours',np.round(M[r].T,2).tolist())
def one(q):
    n,r=q;a=orig(n,r);a=(np.c_[a.reshape(-1,3),np.ones(480*848)]@M[r]).reshape(848,480,3).astype(np.float32);d=np.abs(g(a)-g(ref(n))).max(2)
    b=cv2.morphologyEx((d>16).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8));b[800:,395:]=0;k,_,s,_=cv2.connectedComponentsWithStats(b)
    bs=sorted([tuple(int(v) for v in z) for z in s[1:] if z[4]>250],key=lambda z:-z[4])[:3];return n,r,d.mean(),int(b.sum()),bs
ids=[(n,1) for n in range(54,320,2)]+[(n,2) for n in range(317,678,2)]
with ThreadPoolExecutor(4) as ex:R=list(ex.map(one,ids))
for n,r,m,a,bs in R:
    if a>1500:print(f'{n} room{r}: mean {m:.1f}, {a} px {bs}')
print('calm pictures:',sum(1 for q in R if q[3]<=1500),'of',len(R))
