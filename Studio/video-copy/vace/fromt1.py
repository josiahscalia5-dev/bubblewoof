# fromt1.py : the first big piece T1 (pictures 41..121) -> strip/top, with the colours matched to the film along the seam (as chain.py does it)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
o=np.load('T1.npy');top=cv2.imread(D+'sd/t/top.png')[:TOP]
for i in range(81):
    n=41+i;v,_=canvas(n);p=o[i].astype(np.float32);d=v[TOP:176].astype(np.float32)-p[TOP:176];w=np.linspace(1,0,len(d));e=(d*w[:,None,None]).sum(0)/w.sum();e=cv2.GaussianBlur(e[None],(0,0),40)[0]
    s=(p[:TOP]+e[None]*np.linspace(.35,1,TOP)[:,None,None]).clip(0,255).astype(np.uint8);cv2.imwrite(f'strip/top/{n:04d}.png',top if n<=45 else s)
    if i in (0,5,20,50,80):print(n,e.mean(0).round(1),np.abs(e).max().round(1))
