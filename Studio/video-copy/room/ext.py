# ext.py frames... : the picture on the bigger canvas. Around the video, what just left it, joined without seams.
import sys,os
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from importlib.machinery import SourceFileLoader
rl=SourceFileLoader('rl','rl.py').load_module();cv2,np=rl.cv2,rl.np
from rl import *
geo=SourceFileLoader('geo','geo.py').load_module();G=geo.G
M=np.load('maps.npy');EK=np.load('edgek.npy');C=(240.,320.);NB=EK.shape[1]
def fr(f):
    p=f'fr/{f:03d}.png'
    if os.path.exists(p): return cv2.imread(p).astype(np.float32)/255
    a=frame(f);save(p,a);return a
def ulim(t): return 1.35 if t<33 else .47
def water_w(t,x,y):                        # 1 on the water, 0 beside it (only used outside the video)
    ax,ay=G.axis[t];vx,vy=(240,316) if not 172<t<224 else G.apex[t]-136*np.array([ax,ay])
    dx,dy=x-vx,y-vy;al=np.maximum(dx*ax+dy*ay,1.);u=np.abs(-dx*ay+dy*ax)/al
    l=ulim(t);return (1-ss(l,l*1.13,u))*ss(150,230,al)
def back(t,x,y):                           # one picture earlier: walls and laundry
    tt=max(t,1);qx,qy=x-C[0],y-C[1];r=np.hypot(qx,qy)+1e-3
    b=(np.arctan2(qx,-qy)+np.pi)/(2*np.pi)*NB-.5;i=np.floor(b).astype(int);f=b-i
    e=EK[tt];k=e[i%NB]*(1-f)+e[(i+1)%NB]*f
    sx,sy,ro=M[tt,4],M[tt,5],M[tt,6]*1e-2;g=1/(1+k*1e-4*r)
    return C[0]+(qx-ro*qy)*g+sx,C[1]+(qy+ro*qx)*g+sy
def mid(t):                                 # the rainbow's middle, as an angle from the point its edges meet
    a1,b1,a2,b2=G.L[t];ex,ey=G.apex[t];ax,ay=G.axis[t];dx=(a1+a2)/2+(b1+b2)/2*60-ex;dy=760-ey
    return (dx*ay-dy*ax)/(dx*ax+dy*ay)
def backw(t,x,y):                          # one picture earlier: water, along its own streaks, bending with the rainbow
    u=max(t-1,0);ex,ey=G.apex[t];ax,ay=G.axis[t];dx,dy=x-ex,y-ey;rho=np.maximum(dx*ax+dy*ay,20.);l=(dx*ay-dy*ax)/rho
    d=rho+50;p=np.maximum(1/(1/d+6.0e-4)-50,8);l=l+(mid(u)-mid(t))*(1-ss(.35,.8,np.abs(l-mid(t))))
    ex,ey=G.apex[u];ax,ay=G.axis[u]
    return ex+ax*p+ay*l*p,ey+ay*p-ax*l*p
def inside(x,y,m=1.): return np.minimum(np.minimum(x-m,W-m-x),np.minimum(y-m,H-m-y))
Q=4
def small(a): return cv2.resize(a.astype(np.float32),(CW//Q,CH//Q),interpolation=cv2.INTER_AREA)
def big(a): return cv2.resize(a,(CW,CH),interpolation=cv2.INTER_CUBIC)
def canvas(t):
    x,y=grid();cur=fr(t);E=samp(cur,x,y,K);bot=H-3.
    real=(inside(x,y,.3)>0)&(y<bot);known=real.copy();sx,sy=x.copy(),y.copy();ww=water_w(t,x,y)
    ex,ey=G.apex[t];ax,ay=G.axis[t]
    dist=lambda b:cv2.distanceTransform(b.astype(np.uint8),cv2.DIST_L2,5)/K
    for k in range(1,8):
        if known.all(): break
        s=t-k+1;bx,by=back(s,sx,sy);wx,wy=backw(max(s,0),sx,sy);sx=bx*(1-ww)+wx*ww;sy=by*(1-ww)+wy*ww
        src=samp(fr(max(t-k,0)),sx,sy,K);ok=inside(sx,sy,2.)>0
        ok&=~((sx>8)&(sx<62)&(sy>8)&(sy<60))              # never copy the small badge
        if k==7: ok[:]=True
        new=ok&~known
        if not new.any(): continue
        if k==1:                                          # water: carry the streaks straight on past the edge first
            lam=(bot-ey)/np.maximum(y-ey,1.);lam=np.where(y>=bot,lam*lam,0);rx,ry=ex+(x-ex)*lam,ey+(y-ey)*lam
            wr=(1-ss(0,50,y-bot))*(y>=bot)*(1-ss(222,236,np.abs(rx-240)))*(ry>640);refl=samp(cur,rx,ry,K)
        di=dist(known);near=(1-ss(0,16 if k==1 else 34,di))*known*ok
        D=small((E-src)*near[...,None]);N=small(near);off=None
        for sg in(90,32,12,5):
            n=lp(N,sg*1.0)+1e-5;o=lp(D,sg*1.0)/n[...,None];q=(n/(n+.02))[...,None];off=o if off is None else off+(o-off)*q
        fixed=src+big(off)
        if k==1: fixed=fixed*(1-wr[...,None])+refl*wr[...,None]
        a=(1-ss(0,1,di/np.where(real,5,26)))*known*ok
        if k==1: a=a*np.where((y>bot-40)&(y<bot),ss(222,236,np.abs(x-240)),1)    # keep the video's own last rows where the water carries on
        a=np.where(new,1,a)[...,None]
        E=E*(1-a)+fixed*a;known|=new
    return E.clip(0,1)
if __name__=='__main__':
    import time
    todo=[int(v) for v in sys.argv[1:]]
    for f in todo:
        while not(os.path.exists(f'up/{f:03d}.png') and os.path.exists(f'matte/{f:03d}.png')): time.sleep(5)
        if os.path.exists(f'ext/{f:03d}.png'): continue
        time.sleep(.3);save(f'ext/{f:03d}.png',canvas(f));print(f,flush=True)
