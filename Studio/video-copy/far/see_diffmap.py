# where does the reference differ from the original (light blur, local colours evened out)?
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
def L(p):return cv2.resize(cv2.imread(p),(480,848),interpolation=cv2.INTER_AREA).astype(np.float32)
# colours: one straight line per channel, measured on pictures 60..150 away from him
A=np.concatenate([L(S+f'orig1/{i:04d}.png')[60:300].reshape(-1,3)[::37] for i in range(60,150,10)]);B=np.concatenate([L(S+f'full/{i:04d}.png')[60:300].reshape(-1,3)[::37] for i in range(60,150,10)])
fit=[np.polyfit(A[:,c],B[:,c],1) for c in range(3)];print('reference = a*original+b, BGR:',[tuple(np.round(f,3)) for f in fit])
X=np.c_[A,np.ones(len(A))];M=np.linalg.lstsq(X,B,rcond=None)[0];print('3x3 fit, rest',np.abs(X@M-B).mean(),'before',np.abs(A-B).mean());print(np.round(M.T,3))
def one(i):
    a=L(S+f'orig1/{i:04d}.png');b=L(S+f'full/{i:04d}.png');a=np.c_[a.reshape(-1,3),np.ones(480*848)].dot(M).reshape(848,480,3).astype(np.float32)
    g=lambda v:cv2.GaussianBlur(v,(0,0),2.0);return np.abs(g(a)-g(b)).max(2)
ids=list(range(0,60));
with ThreadPoolExecutor(4) as ex:D=np.stack(list(ex.map(one,ids)))
np.save(S+'dmap.npy',D.astype(np.float16));np.save(S+'colfit.npy',M)
for i in ids:
    m=D[i]>22;m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,_,s,_=cv2.connectedComponentsWithStats(m);bs=[tuple(int(v) for v in q) for q in s[1:] if q[4]>150];print(i,'changed area',int(m.sum()),'boxes x,y,w,h,area:',sorted(bs,key=lambda q:-q[4])[:4])
sh=np.hstack([np.vstack([cv2.applyColorMap(np.clip(D[i][90:420]*5,0,255).astype(np.uint8),cv2.COLORMAP_MAGMA) for i in c]) for c in ((0,12,24),(30,36,40),(44,48,52),(53,54,56))]);cv2.imwrite(S+'dmap.jpg',sh);print(sh.shape)
