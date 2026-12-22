# pop.py : how much of each picture cannot be explained by movement (flash, dissolve, replaced scenery).
# For each pair of neighbouring pictures: DIS optical flow both ways, warp, rest = |a - warp(b)|. Only the scenery above the water (y<300 of 848), him left out.
import sys
sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
S='/tmp/claude-0/s/518830892029/scratchpad/ref/'
kind,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
pat=S+('orig1/%04d.png' if kind=='orig' else 'full/%04d.png') if kind in('orig','ref') else kind
def L(i):
    m=cv2.imread(pat%i);return cv2.resize(m,(480,848),interpolation=cv2.INTER_AREA)[:320]
def rest(i):
    A,B=L(i),L(i+1);ga,gb=cv2.cvtColor(A,6),cv2.cvtColor(B,6)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f=d.calc(ga,gb,None);h,w=ga.shape;y,x=np.mgrid[0:h,0:w].astype(np.float32)
    W=cv2.remap(B,x+f[...,0],y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    r=np.abs(A.astype(np.float32)-W).max(2);r[(x+f[...,0]<0)|(x+f[...,0]>w-1)|(y+f[...,1]<0)|(y+f[...,1]>h-1)]=0
    r=cv2.blur(r,(9,9));return r
with ThreadPoolExecutor(4) as ex:R=np.stack(list(ex.map(rest,range(a,b))))
np.save(S+f'pop_{"x" if kind not in("orig","ref") else kind}.npy',R.astype(np.float16))
for k in range(len(R)):
    r=R[k];iy,ix=np.unravel_index(r.argmax(),r.shape)
    print(f'{a+k:3d}: mean {r.mean():5.2f} p99 {np.percentile(r,99):5.1f} max {r.max():5.1f} at {ix},{iy}',end='   ' if k%2==0 else '\n')
print()
