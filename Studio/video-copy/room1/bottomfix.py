# bottomfix.py fit | part parts [pictures...] : the lower part of Room 1's tall pictures without smears and without mirror images (ext_b/ keeps the ones before it)
#  1. the video has a smeared patch at the lower right (x 310..478, y 806..848, a mark was rubbed out there), and below the video that was carried along. From picture 18 to 182 it is replaced by
#     the water of the other side of his wake, seven pictures earlier, fitted so that the wake's line goes on (bottomfit.npy, made by "fit").
#  2. the first pictures have no past: below the video his wake runs on along its own rays, larger, never mirrored.
import sys,shutil
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
import flow
from rl import *
x,y=grid();R=np.s_[round((790+MT)*K):];X,Y=x[R].astype(np.float64),y[R].astype(np.float64);LX,LY=(310,480),(806,848);LAGS=(7,-22)          # normally 7 pictures earlier; where the golden burst on the left (pictures 45-66) would show, 22 later
def old(f):
    os.makedirs('ext_b',exist_ok=True)
    if not os.path.exists(f'ext_b/{f:03d}.png'): shutil.copyfile(f'ext/{f:03d}.png',f'ext_b/{f:03d}.png')
    return cv2.imread(f'ext_b/{f:03d}.png').astype(np.float32)/255
def other(P,a,u,v):
    d=(u-240)*a;return samp(P,240-d/(1+(np.abs(d)/284.)**4)**.25,v,K,-MX,-MT,mode=cv2.INTER_LANCZOS4).clip(0,1)
def fit(LAG):
    """how much narrower or wider the other side has to be, so that it joins the video's own water all round the patch"""
    k=1.;v1,u1=np.mgrid[776:806:2,300:476:2].astype(np.float32);v2,u2=np.mgrid[806:846:2,276:308:2].astype(np.float32);A=np.arange(.60,1.62,.04);C=np.zeros((331,len(A)));bl=lambda q:cv2.GaussianBlur(q,(0,0),2.)
    for f in range(8,190):
        P,Q=bl(old(f)),bl(old(min(max(f-LAG,0),330)));o1,o2=samp(P,u1,v1,K,-MX,-MT),samp(P,u2,v2,K,-MX,-MT)
        for i,a in enumerate(A): C[f,i]=np.abs(o1-other(Q,a,u1,v1)).mean()+.6*np.abs(o2-other(Q,a,u2,v2)).mean()
    D=C.copy();B=np.zeros(C.shape,int);n=len(A);pen=.012*np.abs(np.arange(n)[:,None]-np.arange(n)[None])**1.3          # the best way through all pictures, changing slowly
    for f in range(9,190): q=D[f-1][None]+pen;B[f]=q.argmin(1);D[f]=C[f]+q.min(1)
    w=np.zeros(331);i=D[189].argmin()
    for f in range(189,7,-1): w[f]=A[i];i=B[f][i] if f>8 else i
    w[:8]=w[8];w[190:]=w[189];w=np.convolve(np.pad(w,8,mode='edge'),np.hanning(19)[1:-1]/np.hanning(19)[1:-1].sum(),'valid');print('lag',LAG,w[8:190:8].round(2),'error',np.array([C[f,np.abs(A-w[f]).argmin()] for f in range(8,190,8)]).round(3));return w
def rays(P):
    """his wake once more, larger, from the point under him where all its rays begin"""
    z,ay=.545,647.;Q=samp(P,240+(X-240)*z,ay+(Y-ay)*z,K,-MX,-MT,mode=cv2.INTER_LANCZOS4).clip(0,1);n=np.s_[:round(50*K)];w=ss(800,846,Y).astype(np.float32);w=np.maximum(w,ss(LX[0]-14,LX[0]+2,X)*ss(LY[0]-12,LY[0],Y)).astype(np.float32)
    k=(1-ss(LX[0]-14,LX[0]+2,X))[n].astype(np.float32);d=((P[R]-Q)[n]*k[...,None]).sum(0)/np.maximum(k.sum(0),1e-3)[:,None];h=(k.sum(0)>5).astype(np.float32);G=lambda a:cv2.GaussianBlur(a,(0,0),sigmaX=70,sigmaY=.1)
    d=G((d*h[:,None])[None])[0]/np.maximum(G(h[None])[0],1e-3)[:,None];Q=(Q+d.clip(-.08,.08)[None]*(1-.6*ss(846,1000,Y))[...,None]).clip(0,1);return Q,w[...,None]
def fix(f):
    P=old(f);o=P.copy();A=P[R];b=ss(8,18,f)*(1-ss(172,183,f))
    if b>0:
        F=np.load('bottomfit.npy');g=ss(45,51,f)*(1-ss(74,80,f));Q=0.
        for i,q in ((0,1-g),(1,g)):
            if q>0: Q=Q+other(old(max(f-LAGS[i],0)),F[i,f],X,Y)*q
        e=240+70*(Y-283)/523;w=ss(-14,4+.16*np.maximum(Y-806,0),X-e)*ss(-12,2,Y-LY[0]);A=A*(1-(w*b)[...,None])+Q*(w*b)[...,None]
    k=ss(18,30,f)
    if k<1:
        P1=P.copy();P1[R]=A
        for i in (0,1): Q,v=rays(P1);B=P1[R]*(1-v)+Q*v;P1[R]=B                       # twice: the first time cleans the rubbed-out patch, so that it is not copied downward
        A=A*k+B*(1-k)
    o[R]=A;return o.clip(0,1).astype(np.float32),float(b)
if __name__=='__main__':
    if sys.argv[1]=='fit': np.save('bottomfit.npy',np.stack([fit(l) for l in LAGS]));sys.exit()
    a,n=int(sys.argv[1]),int(sys.argv[2]);F=[int(v) for v in sys.argv[3:]] or range(331)
    for f in F:
        if f%n==a: o,b=fix(f);save(f'ext/{f:03d}.png',o);print(f,round(float(b)*100,1),'%',flush=True)
