# make.py part parts : the finished layers of every picture -> cw/NNN.png (clean world patch), cw/NNN_m.png (masks)
import sys,time
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from clean import *
import behind
def hard(f): return f<=40 or 100<=f<=133 or 146<=f<=284 or 300<=f<=316 or 322<=f<=345
YW=np.array([(18,390),(20,394),(22,398),(24,406),(26,422),(28,443),(29,452),(30,461),(31,476),(32,497),(33,523),(34,550),(35,590),(36,650)],float)  # where the slide starts, in the wide water
def entry(f,O,W,A):
    """the far slide behind his hat, continued along its own straight lines towards the far point"""
    if not 18<=f<=36: return W
    hid=cv2.dilate((A>.03).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));see=1-cv2.GaussianBlur(hid,(0,0),2.);out=np.zeros_like(W);acc=np.zeros(A.shape,np.float32)
    for k in np.linspace(.985,.30,40):
        X=(VP[0]+(xx-VP[0])*k-PX0-.5).astype(np.float32);Y=(VP[1]+(yy-VP[1])*k-PY0-.5).astype(np.float32)
        g=cv2.remap(see,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);g=(g**3*.45)*(1-acc);out+=cv2.remap(O,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*g[...,None];acc+=g
    out/=acc[...,None]+1e-4;yw=float(np.interp(f,YW[:,0],YW[:,1]));up=(1-ss(yw-9,yw+3,yy))*ss(.5,.9,acc)
    b=cv2.GaussianBlur(cv2.dilate(hid,np.ones((3,3))),(0,0),1.6)*up
    return W*(1-b[...,None])+out*b[...,None],up
def make(f):
    O,A,P,M=clean(f);S,_,_,_=shape(f)
    if hard(f):
        W=O*(1-M[...,None])+P*M[...,None];g=9;hole=cv2.dilate((A>.05).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*g+1,2*g+1)))
        y0,x0=behind.BY-PY0,behind.BX-PX0;c=slice(y0,y0+behind.BS),slice(x0,x0+behind.BS)
        if 18<=f<=36: W,up=entry(f,O,W,A);hole=hole*(up<.5)
        L=W.copy();L[c]=behind.lama(W[c],hole[c]);b=cv2.GaussianBlur(hole,(0,0),2.)[...,None]
        if 18<=f<=36: L=W*(1-b)+L*b;a=cv2.GaussianBlur(cv2.dilate((A>.03).astype(np.float32),np.ones((17,17),np.uint8)),(0,0),2.)[...,None];P=P*(1-a)+L*a;M=np.maximum(M,a[...,0])
        else: P=P*(1-b)+L*b
        M=np.maximum(M,cv2.GaussianBlur(cv2.dilate(hole,np.ones((5,5),np.uint8)),(0,0),1.5))
    return P.clip(0,1),M.clip(0,1),S.clip(0,1)
if __name__=='__main__':
    i,n=int(sys.argv[1]),int(sys.argv[2]);fs=[int(v) for v in sys.argv[3:]] or list(range(361))
    lo,hi=len(fs)*i//n,len(fs)*(i+1)//n
    for f in fs[lo:hi]:
        t=time.time();P,M,S=make(f);save(f'cw/{f:03d}.png',P);save(f'cw/{f:03d}_m.png',np.dstack([M,S,M*0]));print(f,round(time.time()-t,1),flush=True)
