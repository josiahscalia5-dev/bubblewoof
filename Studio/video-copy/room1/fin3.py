# fin3.py [pictures...] : last touch on the tall pictures while a rainbow ring flies past (ext_f2/ keeps the ones before it):
#  above the video the ring takes on exactly the colours it has at the video's upper border; its neon stars go on through the ring;
#  below the video only the light of the ring goes on for a little, not a second ring.
import sys,shutil
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
import flow
from rl import *
RC=np.load('ringc.npy');x,y=grid();R0=round(MT*K);R1=round((848+MT)*K)
TOP=((184,190),(217,223),(235,240),(258,262),(274,278),(291,295));CL={0:(185,190),1:(217,223),2:(235,241),3:(258,263),4:(274,279),5:(290,296)}
def src(f):
    if not os.path.exists(f'ext_f2/{f:03d}.png'): shutil.copyfile(f'ext/{f:03d}.png',f'ext_f2/{f:03d}.png')
    return cv2.imread(f'ext_f2/{f:03d}.png').astype(np.float32)/255
def star(P,f):
    """the neon star over the first ring: from picture 189, where nothing hides it, back in time with the wall"""
    if not 184<=f<=188: return P
    A=src(189);X,Y=x.astype(np.float64).copy(),y.astype(np.float64).copy()
    for t in range(f+1,190):                                  # where this place of the wall is in picture t
        u,v=X.copy(),Y.copy()
        for _ in range(6): a,b=flow.wall(t,u,v);u+=X-a;v+=Y-b
        X,Y=u,v
    a=samp(A,X,Y,K,-MX,-MT);L=a.max(-1);n=ss(.80,.97,L)*ss(.25,.5,a[...,2]-a[...,0])*(y<14)*(x>150);h=lp(n.astype(np.float32),7.)*.55;n=np.maximum(n,0)[...,None]
    P=1-(1-P)*(1-np.array([.10,.55,.80],np.float32)*h[...,None]);return P*(1-n)+a*n
def top(P,f):
    if not any(a<=f<=b for a,b in TOP): return P
    i=P[R0+2:R0+8].mean(0);o=P[R0-7:R0-1].mean(0);d=(i-o).astype(np.float32)
    d=np.dstack([cv2.GaussianBlur(d[None,:,c],(0,0),sigmaX=9,sigmaY=.1) for c in range(3)])[0]
    w=np.exp(-np.maximum(-y,0)/46.)*(1-ss(-3.,.5,y));return (P+d[None]*w[...,None]).clip(0,1)
def bottom(P,f):
    for k,p,cx,cy,r in RC[np.abs(RC[:,1]-f)<=1]:
        ta,tb=CL[int(k)]
        if not ta<f<tb: continue
        a,b=src(ta),src(tb);u=(f-ta)/(tb-ta);N=a*(1-u)+b*u;q=np.s_[R1-120:];L=lp(N[q],30.)-lp(P[q],30.);o=P.copy();o[q]=(P[q]+L*ss(-6,84,y[q]-848)[...,None]).clip(0,1);return o
    return P
def seam(P):
    """the few rows where the strips meet the video: straight from the last good row above to the first good row below, no thin line"""
    for r0,r1 in ((R0-6,R0+5),(R1-8,R1+4)):
        u,d=P[r0-1:r0+1].mean(0),P[r1:r1+2].mean(0);t=((np.arange(r0+1,r1)-r0)/(r1-r0))[:,None,None].astype(np.float32);P[r0+1:r1]=u*(1-t)+d*t
    return P
if __name__=='__main__':
    F=[int(v) for v in sys.argv[1:]] or sorted({f for a,b in TOP for f in range(a,b+1)}|{f for a,b in CL.values() for f in range(a,b+1)})
    for f in F:
        P=src(f);P=star(P,f);P=top(P,f);P=bottom(P,f);P=seam(P);save(f'ext/{f:03d}.png',P)
