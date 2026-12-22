import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from clean import *
out=sys.argv[1];r=[]
for f in [int(v) for v in sys.argv[2:]]:
    L=layers(f);c=[]
    for ox in(None,-80,80):
        o,W=compose(f,ox or 0.,0.,L=L)
        if ox is None: o=W
        c.append(cv2.resize(o[104+320:104+968,48:528],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
    c=(np.hstack(c).clip(0,1)*255).astype(np.uint8).copy();cv2.putText(c,str(f),(6,24),0,.8,(255,255,255),2);r.append(c)
r=[cv2.copyMakeBorder(v,0,4,0,4,cv2.BORDER_CONSTANT) for v in r]
if len(r)%2: r.append(r[-1]*0)
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]),[1,88])
