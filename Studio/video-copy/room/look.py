import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from clean import *
out=sys.argv[1];r=[]
for f in [int(v) for v in sys.argv[2:]]:
    p=clean(f);c=[]
    for ox in(None,-80,80):
        o,W=compose(f,ox or 0.,0.,p)
        if ox is None: o=W
        c.append(o[104+330:104+968,48:528])
    r.append(np.hstack(c))
h=[cv2.resize(v,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA) for v in r]
cv2.imwrite(out,(np.hstack(h).clip(0,1)*255).astype(np.uint8),[1,90])
