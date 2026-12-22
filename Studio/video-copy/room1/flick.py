# flick.py out.jpg first last [y0 y1 x0 x1] : the clean world picture after picture (a strip), and how much it jumps from one picture to the next (hole, and the water beside it)
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from calm import *
a,b=int(sys.argv[2]),int(sys.argv[3]);box=[int(v) for v in sys.argv[4:8]] if len(sys.argv)>7 else [330,660,110,370];y0,y1,x0,x1=box;r=[];p=None
for f in range(a,b):
    im=cv2.imread(f'cw/{f:03d}.png')
    if im is None: continue
    im=cv2.resize(im,(576,716),interpolation=cv2.INTER_AREA);c=im[y0-300:y1-300,x0+48:x1+48];g=c.astype(np.float32)/255@LUM
    A=him(f)[y0-300:y1-300,x0+48:x1+48]>.5
    if p is not None: d=np.abs(cv2.GaussianBlur(g-p,(0,0),2));print(f,'inside',round(float(d[A].mean())*100,2),'beside',round(float(d[~A].mean())*100,2),end=' | ')
    p=g;r.append(cv2.resize(c,None,fx=.7,fy=.7,interpolation=cv2.INTER_AREA))
n=9
while len(r)%n: r.append(r[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,88]);print()
