# extfix.py : the strip under the video while the big gold button passes under him (pictures 128-136)
import sys,shutil
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
import behind
from clean import disc,ride_back
import os
os.makedirs('ext_disc',exist_ok=True)
x,y=grid();T=None
def load(f):
    p=f'ext_disc/{f:03d}.png'
    if not os.path.exists(p): shutil.copy(f'ext/{f:03d}.png',p)          # the first version, kept
    return cv2.imread(p).astype(np.float32)/255
T130=None
for f in [int(v) for v in sys.argv[1:]] or range(128,137):
    E=load(f);D=np.zeros(x.shape,np.float32)
    if 131<=f<=134:
        if T130 is None: T130=cv2.imread('ext/130.png').astype(np.float32)/255                # picture 130 has the whole button
        bx,by=ride_back(f,x,y);t=samp(T130,bx,by,K,-MX,-MT);ins=disc(f,x,y);see=(y>800)&(y<844)&(ins>.99)
        g=[float(np.clip(E[...,ch][see].mean()/t[...,ch][see].mean(),.75,1.3)) for ch in range(3)] if see.sum()>500 else G_;G_=g
        t=t*np.array(g,np.float32);D=ins*ss(832,847,y);E=E*(1-D[...,None])+t.clip(0,1)*D[...,None]
    # the water beside and below it: filled in from what is just above
    y0=round((440+MT)*K);sq=E[y0:y0+CW].copy();hole=((y[y0:y0+CW]>846)&(D[y0:y0+CW]<.5)).astype(np.float32);hole=hole if hole.shape[0]==CW else np.pad(hole,((0,CW-hole.shape[0]),(0,0)),mode='edge')
    if sq.shape[0]<CW: sq=np.pad(sq,((0,CW-sq.shape[0]),(0,0),(0,0)),mode='edge')
    L=behind.lama(sq,cv2.dilate(hole,np.ones((3,3),np.uint8)),4)
    n=E.shape[0]-y0;b=lp(hole,1.5)[:n,:,None];E[y0:]=E[y0:]*(1-b)+L[:n]*b;save(f'ext/{f:03d}.png',E.clip(0,1))
