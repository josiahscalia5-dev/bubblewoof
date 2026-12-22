# tall2.py first last out start startpicture : the tall pictures of Room 1, final version.
# Like tall.py, but what is carried along stays free of the rainbow rings (they fly past much faster than the wall behind them) and of the still "AI" sign.
# Outside the video the rings are drawn with their own measured circle (ringc.npy) and their own colours (ringp.npy).
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
import tall
from tall import *
RC=np.load('ringc.npy');RP=np.load('ringp.npy');BG=np.load('badge.npy')
yn,xn=np.mgrid[0:1272,0:720].astype(np.float32);BM=(cv2.dilate(cv2.resize(np.where(BG>.028,1,0).astype(np.float32),(720,1272),interpolation=cv2.INTER_LINEAR),np.ones((3,3)))>.3).astype(np.uint8)
def unbadge(P):
    """the little sign stays in the video, but what is carried along must not take copies of it"""
    o=P.copy();y0,x0=round(MT*K),round(MX*K);r=np.s_[y0+20:y0+84,x0+20:x0+84];c=(P[r]*255).clip(0,255).astype(np.uint8);o[r]=cv2.inpaint(c,BM[20:84,20:84]*255,3,cv2.INPAINT_TELEA).astype(np.float32)/255;return o
def ring(t):
    """how much of each place is ring, and its colours"""
    a=np.zeros((CH,CW),np.float32);c=np.zeros((CH,CW,3),np.float32)
    for k,p,cx,cy,r in RC[RC[:,1]==t]:
        if r>1500 or r<95: continue
        u=np.hypot(x-cx,y-cy)/r;b=ss(.63,.73,u)*(1-ss(1.245,1.31,u));low=ss(120,330,y-cy);col=np.stack([np.interp(u,RP[:,0],RP[:,1+i]) for i in range(3)],-1).astype(np.float32)
        col=col+(1-col)*(low*ss(1.05,1.18,u)*.75)[...,None];b=b*(1-.12*low);b=b.astype(np.float32);c=c*(1-b[...,None])+col*b[...,None];a=np.maximum(a,b)
    return a,c/np.maximum(a,1e-3)[...,None]
SEAT=np.load('seat.npy');WB=np.interp(np.arange(331),(60,110,180,315,330),(4.5,14,30,30,4.5))          # how softly the video's lower border goes over into what is carried along: the faster the water, the softer
def nohim(P,t):
    """he is not part of what is carried along: the place where he sits takes the foam just below him"""
    m=cv2.remap(cv2.imread(f'mat/{t:03d}.png',0).astype(np.float32)/255,(x-HX)*1.6-.5,(y-HY)*1.6-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    m=lp(cv2.dilate((m>.03).astype(np.float32),E_(11)),3.)*(y<SEAT[t,1]+42);yb=SEAT[t,1]+34;r=samp(P,x,np.where(y<yb,yb+(yb-y)*.85,y),K,-MX,-MT);return P*(1-m[...,None])+r*m[...,None]
E_=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def step2(t,prev,E):
    if any(a<=t<=b for a,b in ((182,196),(214,228),(232,246),(254,268),(270,284),(287,301))): prev=nohim(prev,t-1)
    ra,rc=ring(t);wide=lp(cv2.dilate((ra>.01).astype(np.float32),E_(9)),4.) if ra.max()>.05 else np.zeros((CH,CW),np.float32);free=1-wide
    ww=water(t)
    def src(X,Y):
        ax,ay=flow.wall(t,X,Y);bx,by=flow.back(t,X,Y);return ax*(1-ww)+bx*ww,ay*(1-ww)+by*ww
    sx,sy=src(x,y);A=samp(prev,sx,sy,K,-MX,-MT);inside=(IN*free)[...,None];Em=E*inside+A*(1-inside)
    a8=sm(A@LUM);e8=sm(Em@LUM);q=lambda v:(v*255).clip(0,255).astype(np.uint8)
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(1);d=D.calc(q(e8),q(a8),None)
    Y,X=np.mgrid[0:CH//Q,0:CW//Q].astype(np.float32);m=cv2.remap(a8,X+d[...,0],Y+d[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    do=sm(DO);tex=lp(np.abs(e8-lp(e8,3)),4);fit=np.exp(-(lp(np.abs(m-e8),2)/.05)**2)*(1-ss(30,64,do))*(do>2)*(np.hypot(d[...,0],d[...,1])<16)*ss(.004,.02,tex)*(sm(free)>.97)
    f=fillflow(d,fit.astype(np.float32));lim=14.;f=f.clip(-lim,lim);have=lp(fit.astype(np.float32),60.);f=f*(have/(have+.004))[...,None]
    dx,dy=bg(f[...,0])*Q/K,bg(f[...,1])*Q/K;sx,sy=src(x+dx,y+dy);A=cv2.remap(prev,((sx+MX)*K-.5).astype(np.float32),((sy+MT)*K-.5).astype(np.float32),cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    near=(1-ss(0,26,DO))*(DO>1.5)*IN*(free>.98);G=sm((E-A)*near[...,None]);N_=sm(near);off=None
    for s in(70,24,9):
        n=lp(N_,s)+1e-5;o=lp(G,s)/n[...,None];k=(n/(n+.02))[...,None];off=o*k if off is None else off+(o-off)*k
    A=A+bg(off).clip(-.2,.2)*np.exp(-DI/70.)[...,None];A=A.clip(0,1)
    k=(ss(0,4.5,DO)*IN*(1-(1-ss(0,WB[t],848-y))*(y>560)))[...,None];state=(E*k+A*(1-k)) if ra.max()<=.05 else (E*k*free[...,None]+A*(1-k*free[...,None]))
    if ra.max()>.05:                                                          # the ring's own light in this picture
        m=(IN>0)&(ra>.8)&(y<330);g=np.ones(3,np.float32) if m.sum()<400 else (E[m].mean(0)/(rc[m].mean(0)+1e-3)).clip(.8,1.25).astype(np.float32);q=(ss(640,800,y)*ra)[...,None];up=(ra*(1-ss(640,800,y)))[...,None]
        A=A*(1-up)+(rc*g).clip(0,1)*up;A=1-(1-A)*(1-(rc*g).clip(0,1)*q*.72)          # above the water the ring itself, below only its light on the foam
    return (E*k+A*(1-k)).clip(0,1),state.clip(0,1)
if __name__=='__main__':
    a,b,out,s,sp=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),sys.argv[5];os.makedirs(out,exist_ok=True);t0=time.time()
    P=cv2.imread(sp).astype(np.float32)/255
    if s==0: k=(ss(0,3.,DO)*IN)[...,None];P=canvas0(0)*k+P*(1-k)
    st=unbadge(P)
    for t in range(s,b):
        if t>s: P,st=step2(t,st,canvas0(t));st=unbadge(st)
        if t>=a: save(f'{out}/{t:03d}.png',P)
    print('done',a,b,round(time.time()-t0),'s',flush=True)
