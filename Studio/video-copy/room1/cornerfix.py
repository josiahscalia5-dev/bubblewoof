# cornerfix.py test | run : the lower right corner of Room 1's tall pictures 14..50 (his wave leaves the video flat there and was stretched sideways): his own wave goes on along its rays, larger. Originals in ext_k/.
import sys,shutil
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
x,y=grid();R=np.s_[round((770+MT)*K):,round((300+MX)*K):];X,Y=x[R].astype(np.float32),y[R].astype(np.float32);T='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/'
def crest(f):
    """where his wave's outer line leaves the video on the right (its height at x 440 and how steep it is there), from the video itself"""
    return np.interp(f,(12,18,24,30,38,48),(742,748,760,772,778,790)),1.0
def fix(f,P):
    k=float(ss(12,17,f)*(1-ss(43,51,f)))
    if k<=0: return P
    z,ax,ay=.56,240.,640.;Q=samp(P,ax+(X-ax)*z,ay+(Y-ay)*z,K,-MX,-MT,mode=cv2.INTER_LANCZOS4).clip(0,1);A=P[R]
    c,s=crest(f);line=c+(X-440)*s                                             # below his wave's outer line only
    w=ss(-6,34,X-372-.10*(Y-848))*ss(4,34,Y-line)*ss(-8,10,Y-846+42*ss(392,436,X))                 # the rubbed-out patch of the video (x 310..478, y 806..848) belongs to it at the right
    lo=lambda a:cv2.GaussianBlur(a,(0,0),26*K);e=(w>.02)&(w<.98);q=(w*(1-w)*4).astype(np.float32)
    d=lo((A-Q)*q[...,None])/np.maximum(lo(q),1e-3)[...,None];Q=(Q+d.clip(-.10,.10)*.8).clip(0,1)
    w=(w*k)[...,None];o=P.copy();o[R]=A*(1-w)+Q*w;return o.astype(np.float32)
if __name__=='__main__':
    test=sys.argv[1]=='test';F=[20,24,28,32,36,40,44,48] if test else range(13,51);r=[]
    for f in F:
        n=f'ext/{f:03d}.png';b=f'ext_k/{f:03d}.png'
        if not test:
            os.makedirs('ext_k',exist_ok=True)
            if not os.path.exists(b): shutil.copyfile(n,b)
        P=cv2.imread(b if os.path.exists(b) else n).astype(np.float32)/255;o=fix(f,P)
        if test: r.append(np.vstack([(a[round((600+MT)*K):,round((200+MX)*K):]*255).astype(np.uint8) for a in (P,o)]))
        else: save(n,o)
    if test: cv2.imwrite(T+'t.jpg',cv2.resize(np.hstack(r),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
