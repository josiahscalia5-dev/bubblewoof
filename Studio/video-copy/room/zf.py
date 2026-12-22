# zf.py out ox scale cols frames... : full-size crop around him in the steered picture
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from fin import *
ox=float(sys.argv[2]);s=float(sys.argv[3]);n=int(sys.argv[4]);r=[]
for f in [int(v) for v in sys.argv[5:]]:
    o,W=view(f,ox);x0=int(round(240+ox*(1 if abs(ox)>1 else 0)))
    c=o[104+360:104+680,max(0,x0+48-190):x0+48+190] if False else o[104+340:104+700,48:528]
    c=(cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8).copy();cv2.putText(c,str(f),(6,24),0,.8,(255,255,255),2);r.append(c)
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,90])
