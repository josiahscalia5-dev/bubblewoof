# fin.py out frames... : clean / steered left / steered right from the finished layers in cw/
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from clean import *
import clean as C_
def parts(f):
    P=cv2.imread(f'cw/{f:03d}.png').astype(np.float32)/255;m=cv2.imread(f'cw/{f:03d}_m.png').astype(np.float32)/255
    return None,him(f),P,m[...,0],m[...,1]
def view(f,ox,oy=0.):
    O,A,P,M,S_=parts(f);old=C_.shape;C_.shape=lambda g:(S_,)+tuple(old(g)[1:])
    try: L=layers(f,(O,A,P,M));o,W=compose(f,ox,oy,L=L)
    finally: C_.shape=old
    return o,W
if __name__=='__main__':
    r=[];s=float(sys.argv[2])
    for f in [int(v) for v in sys.argv[3:]]:
        c=[]
        for ox in(None,-80,80):
            o,W=view(f,ox or 0.);o=W if ox is None else o;c.append(cv2.resize(o[104+320:104+968,48:528],None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
        c=(np.hstack(c).clip(0,1)*255).astype(np.uint8).copy();cv2.putText(c,str(f),(6,24),0,.8,(255,255,255),2);r.append(cv2.copyMakeBorder(c,0,4,0,4,cv2.BORDER_CONSTANT))
    if len(r)%2: r.append(r[-1]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]),[1,88])
