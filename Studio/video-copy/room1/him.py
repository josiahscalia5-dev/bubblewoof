# him.py frames... : clean cut-outs (only him: no button, no slide, no rainbow) and his pose
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
E=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))
yb,xb=np.mgrid[0:320,0:320].astype(np.float32);xb+=HX+.5;yb+=HY+.5
def biggest(b,seed=None):
    n,l,s,c=cv2.connectedComponentsWithStats(b.astype(np.uint8),connectivity=4)
    if n<2: return b
    a=s[1:,4].astype(float)
    return l==1+a.argmax()
def one(f):
    im=raw(f)[HY:HY+320,HX:HX+320];B,Gc,R=im[...,0],im[...,1],im[...,2];mg=np.minimum(R,B)-Gc
    m=cv2.resize(matte(f),(320,320),interpolation=cv2.INTER_AREA)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);H,S,V=hsv[...,0],hsv[...,1],hsv[...,2]
    hat=(mg>.09)&(H>255)&(H<318)&(m>.5);hat=biggest(cv2.morphologyEx(hat.astype(np.uint8),cv2.MORPH_OPEN,E(3))>0)
    hat=cv2.morphologyEx(hat.astype(np.uint8),cv2.MORPH_CLOSE,E(9))>0
    pink=(R-Gc>.16)&((H>322)|(H<17))&(m>.5)&(S>.2)
    hc=np.array([xb[hat].mean(),yb[hat].mean()])
    d=np.hypot(xb-hc[0],yb-hc[1]);pink&=(d<165)&(d>20);pink=cv2.morphologyEx(pink.astype(np.uint8),cv2.MORPH_OPEN,E(2))>0
    return im,m,mg,hat,pink,hc,H,S,V
def axis(hat,pink,hc):                                      # his own up direction, from hat to body
    bc=np.array([np.median(xb[pink]),np.median(yb[pink])]);u=hc-bc;return bc,u/np.hypot(*u)
def run(f,tilt=None,body=None):
    im,m,mg,hat,pink,hc,H,S,V=one(f);bc,u=axis(hat,pink,hc)
    if tilt is not None: u=np.array([np.sin(tilt),-np.cos(tilt)]);bc=body
    s=np.array([-u[1],u[0]]);al=(xb-bc[0])*(-u[0])+(yb-bc[1])*(-u[1]);ac=(xb-bc[0])*s[0]+(yb-bc[1])*s[1]    # down along him, across him
    R,Gc,B=im[...,2],im[...,1],im[...,0]
    core=hat|(pink&(al<50))
    pads=(m>.5)&(np.minimum(np.minimum(R,Gc),B)>.6)&(R>=Gc-.0)&(np.abs(ac)>28)&(np.abs(ac)<98)&(al>-30)&(al<74)
    near=cv2.dilate(core.astype(np.uint8),E(10))>0;pads&=near
    k=(core|pads).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,E(7))>0;k=biggest(k)
    h=cv2.floodFill(np.pad(k,1).astype(np.uint8),None,(0,0),2)[1][1:-1,1:-1]!=2                 # fill holes
    zone=cv2.dilate(h.astype(np.uint8),E(3))>0;padz=cv2.dilate((pads&h).astype(np.uint8),E(7))>0
    ok=(zone|padz)&(al<np.where(np.abs(ac)>30,74,58))
    g=cv2.GaussianBlur(ok.astype(np.float32),(0,0),1.2);full=cv2.resize(g,(512,512),interpolation=cv2.INTER_LINEAR)
    return matte(f)*full,dict(f=f,tilt=float(np.arctan2(u[0],-u[1])),hat=hc,body=bc)
if __name__=='__main__':
    out=sys.argv[1];P=[]
    for f in [int(v) for v in sys.argv[2:]]:
        try:
            a,p=run(f);save(f'him/{f:03d}.png',a);P.append([f,p['tilt'],*p['hat'],*p['body']])
        except Exception as e: print('no result',f,repr(e)[:90])
    np.save(out,np.array(P))
