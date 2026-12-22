# make.py part parts : the finished layers of every picture -> cw/NNN.png (clean world patch), cw/NNN_m.png (masks)
import sys,time
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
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
# the gold buttons while they are partly behind his hat: picture, centre, radius (measured in the video)
BTN=[np.array([(107,240.5,379,30),(110,240.8,388.5,35.6),(112,241.3,396.5,40.3),(114,241.3,407,46),(116,241.4,421,53),(118,241,442,63),(119,240.5,457,70),(120,240,469,78),(121,240,491,88),(122,240,511,100)],float),
 np.array([(302,240.3,376,36),(304,239.5,391.5,43),(306,240.2,407.5,51),(308,239.3,430,63),(309,239,448,71),(310,238.8,466,80)],float),
 np.array([(326,240.7,380,33.5),(328,241.7,387,37.6),(330,240.5,397.8,43.5),(331,240,404,47.7),(332,241.3,409.5,51),(333,240.3,416,56.8),(334,239,430,63),(335,240,444,71)],float)]
def holes(f,P,b):
    for i,t in enumerate(BTN):
        if t[0,0]<=f<=t[-1,0]:
            cx,cy,r=[float(np.interp(f,t[:,0],t[:,j])) for j in(1,2,3)];m=np.zeros(xx.shape,np.float32);e=m.copy()
            for a in(-1,1):
                for c in(-1,1):
                    q=np.hypot(xx-cx-a*.19*r,yy-cy-c*(.19 if i<2 else .165)*r)/r;m=np.maximum(m,1-ss(.088-.7/r,.088+.7/r,q));e=np.maximum(e,1-ss(.085,.15,q))
            face=P[int(cy-PY0),int(cx-PX0)];v=ss(-.09,.09,(yy-cy+np.where(yy<cy,.19,-.19)*r)/r)[...,None]
            k=np.array([.96,.93,.84],np.float32) if i<2 else np.array([.25,.36,.42],np.float32)*(1-v)+np.array([.62,.80,.86],np.float32)*v
            P=P*(1-(e*.30*b)[...,None]);P=P*(1-(m*b)[...,None])+k*(m*b)[...,None]
    return P
def S0_(f): return outline.mask(f,xx,yy)
def make(f):
    O,A,P,M=clean(f);S,_,_,_=shape(f)
    if hard(f):
        W=O*(1-M[...,None])+P*M[...,None];g=9;hole=cv2.dilate((A>.05).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*g+1,2*g+1)))
        y0,x0=behind.BY-PY0,behind.BX-PX0;c=slice(y0,y0+behind.BS),slice(x0,x0+behind.BS)
        if 18<=f<=36: W,up=entry(f,O,W,A);hole=hole*(up<.5)
        if 214<=f<=250:                                       # over the crest: first what is far behind it, then the slide itself up to its crest
            s_=(S0_(f)>.03).astype(np.uint8);far=np.maximum(hole,cv2.dilate(s_,np.ones((7,7),np.uint8))*(yy<660));F=W.copy();F[c]=behind.lama(W[c],far[c]);k=S0_(f)[...,None];q=cv2.GaussianBlur(hole,(0,0),1.5)[...,None]
            W=W*(1-q)+(F*(1-k)+W*k)*q;hole=hole*(cv2.dilate(s_,np.ones((9,9),np.uint8))>0)
        L=W.copy();L[c]=behind.lama(W[c],hole[c]);b=cv2.GaussianBlur(hole,(0,0),2.)[...,None]
        if 18<=f<=36: L=W*(1-b)+L*b;a=cv2.GaussianBlur(cv2.dilate((A>.03).astype(np.float32),np.ones((17,17),np.uint8)),(0,0),2.)[...,None];P=P*(1-a)+L*a;M=np.maximum(M,a[...,0])
        elif 214<=f<=250: a=cv2.GaussianBlur(cv2.dilate((A>.03).astype(np.float32),np.ones((17,17),np.uint8)),(0,0),2.)[...,None];L=W*(1-b)+L*b;P=P*(1-a)+L*a;M=np.maximum(M,a[...,0])
        else: P=P*(1-b)+L*b
        P=holes(f,P,cv2.GaussianBlur(hole,(0,0),1.))
        M=np.maximum(M,cv2.GaussianBlur(cv2.dilate(hole,np.ones((5,5),np.uint8)),(0,0),1.5))
    return P.clip(0,1),M.clip(0,1),S.clip(0,1)
if __name__=='__main__':
    i,n=int(sys.argv[1]),int(sys.argv[2]);fs=[int(v) for v in sys.argv[3:]] or list(range(361))
    lo,hi=len(fs)*i//n,len(fs)*(i+1)//n
    for f in fs[lo:hi]:
        t=time.time();P,M,S=make(f);save(f'cw/{f:03d}.png',P);save(f'cw/{f:03d}_m.png',np.dstack([M,S,M*0]));print(f,round(time.time()-t,1),flush=True)
