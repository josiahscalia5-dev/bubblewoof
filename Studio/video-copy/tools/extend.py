# extend.py frame vy ctop cside cbot kmax   -> ext/<frame>.png : the frame plus what just left it on every side, joined without seams
import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
def run(f,vy,ct,cs,cb,km):
    x,y=grid();X,Y=x-VX,y-vy;r=np.hypot(X,Y)+1e-3
    up=ss(.35,.85,-Y/r);dn=ss(.35,.85,Y/r);c=cs+(ct-cs)*up+(cb-cs)*dn
    def inside(sx,sy,m=1): return np.minimum(np.minimum(sx-m,W-1-m-sx),np.minimum(sy-m,H-1-m-sy))
    def dist(b): return cv2.distanceTransform(b.astype(np.uint8),cv2.DIST_L2,5)/K
    def small(a): return cv2.resize(a.astype(np.float32),(CW//4,CH//4),interpolation=cv2.INTER_AREA)
    def big(a): return cv2.resize(a,(CW,CH),interpolation=cv2.INTER_CUBIC)
    cur=frame(f);E=samp(cur,x,y);real=inside(x,y,0)>0;known=real.copy()
    isdown=(y>H-3)
    YB=H-3-vy;real&=~isdown;known=real.copy();mm=np.zeros_like(y)
    for k in range(1,km+1):
        if known.all(): break
        last=k==km
        s=1/(1+k*c*r);sx,sy=VX+X*s,vy+Y*s
        src=samp(frame(f-k),sx,sy)
        ok=inside(sx,sy,2)>0
        mark=((sx>306)&(sx<474)&(sy>798)&(sy<846))|((sx>10)&(sx<60)&(sy>10)&(sy<58))
        if not last: ok&=~mark
        else: ok[:]=True
        new=ok&~known
        if not new.any(): continue
        if k==1:
            # water at the bottom: carry the streaks straight on past the edge, then hand over to the earlier moment
            yr=np.where(Y>1,YB*YB/np.maximum(Y,1),0);xr=VX+X*yr/np.maximum(Y,1)
            m=((xr>300)&(xr<480)&(yr+vy>796)&(yr+vy<842)).astype(np.float32)
            m=1-(cv2.GaussianBlur(m,(0,0),10)*1.6).clip(0,1)
            mm=m;wr=(1-ss(0,46,y-(H-3)))*isdown*m*(1-ss(W-14,W-2,np.abs(xr-VX)*2))
            refl=samp(cur,xr,yr+vy)
        di=dist(known);near=(1-ss(0,16 if k==1 else 34,di))*known*ok
        m2=((x>308)&(x<472)&(y>806)&(y<840));near=near*(~m2)
        D=small((E-src)*near[...,None]);N=small(near)
        off=None
        for sg in (90,32,12,5):
            n=lp(N,sg)+1e-5;o=lp(D,sg)/n[...,None];q=(n/(n+.02))[...,None]
            off=o if off is None else off+(o-off)*q
        fixed=src+big(off)
        if k==1: fixed=fixed*(1-wr[...,None])+refl*wr[...,None]
        wd=np.where(real,7,30)
        a=(1-ss(0,1,di/wd))*known*ok*(~m2)
        if k==1: a=a*np.where(y>H-14,1-mm,1)
        a=np.where(new,1,a)[...,None]
        E=E*(1-a)+fixed*a
        known|=new
    return E.clip(0,1)
if __name__=='__main__':
    f=int(sys.argv[1]);E=run(f,float(sys.argv[2]),*[float(v) for v in sys.argv[3:6]],int(sys.argv[6]))
    save(f'{S}/room2/ext/{f:03d}.png',E);print(f,E.shape)
