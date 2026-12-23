# wash1.py painted.png sock-picture.png out.png : World 1: the painted foam banks, blanket, shirt and water (w1_31) stand inside the exactly drawn drum (place_wash); the giant sock of the first try (a2_f1) bends over the water as a slim round gate, its ends in the foam
from base import *
cv2.setNumThreads(2)
OUT=np.array([(145,329),(149,319),(154,309),(159,300),(165,291),(171,281.6),(180,269),(190,260.6),(200,254.4),(210,250.4),(220,247),(230,245.4),(240,244.8),(250,245.6),(260,247.4),(270,251),(280,256),(290,263),(300,272.4),(311,287),(317,297),(323,309),(328,322),(332,334),(335,344)],np.float32)
INN=np.array([(206,335),(209,324),(211,317),(215,310),(219,305),(226,300.4),(234,299),(242,299.4),(250,302.4),(257,308),(261,313),(266,321),(270,328),(273,340),(275,348)],np.float32)
def along(P,t):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];d/=d[-1];return np.interp(t,d,P[:,0]).astype(np.float32),np.interp(t,d,P[:,1]).astype(np.float32)
def sock(p,src,cx=.5,cy=.482,ri=(.205,.262),ro=(.310,.372)):          # middle of the feet, inner and outer half axes (all in parts of the width, cy of the height)
    dx=x-cx;dy=(cy-y)*H/W;r=np.hypot(dx,dy);c,s_=dx/np.maximum(r,1e-6),dy/np.maximum(r,1e-6);a0=1/np.sqrt((c/ri[0])**2+(s_/ri[1])**2);a1=1/np.sqrt((c/ro[0])**2+(s_/ro[1])**2);q=(r-a0)/(a1-a0);t=np.clip(1-np.arctan2(dy,dx)/np.pi,0,1);ok=(dy>-.03)
    q2=np.clip(q,.02,.98);ox,oy=along(OUT,.02+.96*t);ix,iy=along(INN,.02+.96*t);im=cv2.remap(src,ix+(ox-ix)*q2-.5,iy+(oy-iy)*q2-.5,cv2.INTER_CUBIC);e=.0022/(a1-a0);al=(ss(-e,e,q)*ss(1+e,1-e,q)*ok)[...,None]
    rnd=(1-.42*np.clip((q-.62)/.38,0,1)**2*0-.38*np.clip((.30-q)/.30,0,1)**1.5)[...,None]                   # rounder: the inner side lies in shade
    sh=(cv2.GaussianBlur(al[...,0],(0,0),26)*.30)[...,None];p=p*(1-sh*(1-al));return p*(1-al)+im*rnd*al
def foam_front(p,w):
    pts=np.array([(-.02,.392),(.06,.394),(.12,.401),(.20,.412),(.27,.424),(.33,.447),(.375,.474),(.40,.492),(.43,.500),(.57,.500),(.60,.488),(.64,.468),(.70,.437),(.78,.414),(.86,.402),(.93,.396),(1.02,.392)]);line=np.interp(np.arange(W)/W,pts[:,0],pts[:,1]).astype(np.float32);line=cv2.GaussianBlur(line[None],(0,0),9)
    m=ss(-.0035,.0035,y-line);bl=cv2.GaussianBlur(w,(0,0),2);foamy=np.clip((bl.min(2)-150)/60,0,1);b,g,r_=cv2.split(bl);cloth=np.clip((np.minimum(b,r_)-g-12)/20,0,1)+np.clip((b-r_-25)/25,0,1)*(x>.7)+np.clip((w.max(2)-w.min(2)<30)*(x>.7),0,1);m=m*np.maximum(ss(.012,.045,y-line),np.clip(np.maximum(foamy,cloth),0,1))
    sh=cv2.GaussianBlur(m,(0,0),30)[...,None]*.25;p=p*(1-sh*(1-m[...,None]));return p*(1-m[...,None])+w*m[...,None]
if __name__=='__main__':
    w=cv2.resize(cv2.imread(sys.argv[1]),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32);p=cv2.imread(S+'paint/refs/place_wash.png').astype(np.float32);p=sock(p,cv2.imread(sys.argv[2]).astype(np.float32));p=foam_front(p,w)
    p=him(p);cv2.imwrite(sys.argv[3],p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/wash1.jpg',cv2.resize(p.clip(0,255).astype(np.uint8),(720,1280),interpolation=cv2.INTER_AREA),[1,92]);print('ok')
