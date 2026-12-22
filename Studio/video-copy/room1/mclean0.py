import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
o=[];A=[]
for f in range(0,300):
    m=cv2.imread(f'matte/{f:03d}.png',0)
    if m is None: break
    m=cv2.resize(m,(320,320),interpolation=cv2.INTER_AREA)>127
    ys,xs=np.nonzero(m);n=raw(f)[HY:HY+320,HX:HX+320];b,g,r=n[...,0],n[...,1],n[...,2];gold=m&(r-b>.35)&(g-b>.12)
    o.append([f,xs.min()+HX,xs.max()+HX,ys.min()+HY,ys.max()+HY,m.sum(),gold.sum(),*(np.nonzero(m[:,c])[0].max()+HY if m[:,c].any() else 0 for c in (240-HX,))]);A.append(m)
o=np.array(o);np.set_printoptions(suppress=True,linewidth=200)
import numpy as np
def med(a,k): 
    p=np.pad(a.astype(float),(k,k),'edge');return np.median(np.stack([p[i:len(a)+i] for i in range(2*k+1)]),0)
for i,nm,th in((1,'left',4),(2,'right',4),(3,'top',3),(4,'bottom',4)):
    d=o[:,i]-med(o[:,i],7);print(nm,[(int(f),int(v)) for f,v in zip(o[:,0],d) if abs(v)>=th])
print('gold much',[(int(f),int(v)) for f,v in zip(o[:,0],o[:,6]) if v>330])
print(o[::20])
