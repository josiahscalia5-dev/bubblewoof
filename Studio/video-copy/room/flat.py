# flat.py : on the straight stretches everything rushes past, so anything that stands still in the filled water is a mark he left. Find it.
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
A=[f for f in range(42,100)];C=[f for f in range(286,298)]+[f for f in range(318,326)]+[f for f in range(346,356)];B=list(range(136,144))
rd=lambda f:cv2.imread(f'cw/{f:03d}.png').astype(np.float32)/255
yy,xx=np.mgrid[0:716,0:576].astype(np.float32);xx+=-47.5;yy+=300.5
NA,NR=900,420;R0,R1=18.,860.
th=np.linspace(0,np.pi,NA,dtype=np.float32)[None];ra=np.exp(np.linspace(np.log(R0),np.log(R1),NR,dtype=np.float32))[:,None]
PX=(240+ra*np.cos(th)).astype(np.float32);PY=(320+ra*np.sin(th)).astype(np.float32)
def polar(a): return cv2.remap(a,PX+47.5,PY-300.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
R=np.hypot(xx-240,yy-320);TH=np.arctan2(yy-320,xx-240)
def back(p): return cv2.remap(p,(TH/np.pi*(NA-1)).astype(np.float32),((np.log(np.maximum(R,R0))-np.log(R0))/(np.log(R1)-np.log(R0))*(NR-1)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__':
    for n,L in (('A',A),('B',B),('C',C)):
        s=np.stack([rd(f) for f in L]);np.save(f'mean{n}.npy',s.mean(0));t=s.mean(0)
        d=t-cv2.GaussianBlur(t,(0,0),18)
        v=np.hstack([t,(d*4+.5).clip(0,1)]);cv2.imwrite(f'mean{n}.jpg',(v[:520]*255).astype(np.uint8),[1,90])
def marks(t,M,S,ap=(240.,320.),show=None):
    """what stands still in the average picture t and does not belong to the water: marks of his place, and frozen streaks"""
    px=(ap[0]+ra*np.cos(th)).astype(np.float32);py=(ap[1]+ra*np.sin(th)).astype(np.float32)
    r=np.hypot(xx-ap[0],yy-ap[1]);a=np.arctan2(yy-ap[1],xx-ap[0])
    q=cv2.remap(t,px+47.5,py-300.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);v=cv2.remap(np.ones_like(M),px+47.5,py-300.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    m=cv2.remap(M,px+47.5,py-300.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    # trust the real water most, his place a little
    w=(v*(.12+.88*(1-m)))[...,None];k=(0,0)
    n=lambda a,sr,sa:cv2.GaussianBlur(a,k,sigmaX=max(sa,.01),sigmaY=sr,borderType=cv2.BORDER_REPLICATE)
    I=lambda z:z if z.ndim==3 else z[...,None]
    # first the slope of the light along the way, then the picture without it
    base=n(q*v[...,None],46,.6)/I(n(v,46,.6)+1e-4)
    u=(-r+0).astype(np.float32)
    b=cv2.remap(base,(a/np.pi*(NA-1)).astype(np.float32),((np.log(np.maximum(r,R0))-np.log(R0))/(np.log(R1)-np.log(R0))*(NR-1)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return t-b,base
def edges(t):
    """angle of the slide's two edges in the average picture, at some distances"""
    pass
