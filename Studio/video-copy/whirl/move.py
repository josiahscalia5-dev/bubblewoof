# move.py first last : how every bit of the whirlpool moves from picture n to n+1 (a smooth rule in angle and radius), measured where he is not. -> move.npz
from pol import *
from concurrent.futures import ProcessPoolExecutor
W,H=480,848;C=np.array([242.,343.])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=xx-C[0],yy-C[1];RHO=np.log(np.maximum(np.hypot(dx,dy),4)/10)/np.log(64);TH=np.arctan2(dy,dx)
KN=9
def base(rho,th):
    # hat functions over the radius x (1, cos, sin, cos2, sin2) over the angle
    u=np.clip(rho,0,1)*(KN-1);i=np.clip(np.floor(u).astype(int),0,KN-2);f=u-i;f=f*f*(3-2*f)
    R=np.zeros(u.shape+(KN,),np.float32);np.put_along_axis(R,i[...,None],(1-f)[...,None],-1);np.put_along_axis(R,i[...,None]+1,f[...,None],-1)
    A=np.stack([np.ones_like(th),np.cos(th),np.sin(th),np.cos(2*th),np.sin(2*th)],-1).astype(np.float32)
    return (R[...,None]*A[...,None,:]).reshape(u.shape+(KN*5,))
def shift(co,x,y):
    # where the bit that is at x,y in picture n is in picture n+1
    dx,dy=x-C[0],y-C[1];r=np.maximum(np.hypot(dx,dy),1.);th=np.arctan2(dy,dx);B=base(np.log(np.maximum(r,4)/10)/np.log(64),th)
    a=th+B@co[0];q=r*np.exp(B@co[1]);return (C[0]+np.cos(a)*q).astype(np.float32),(C[1]+np.sin(a)*q).astype(np.float32)
EXTRA={63:[[(118,215),(160,205),(175,240),(172,300),(150,330),(122,318),(108,270)]],67:[[(60,400),(190,410),(185,452),(150,488),(95,490),(58,455)]],70:[[(58,352),(98,336),(136,346),(156,392),(156,480),(60,492),(50,420)],[(0,515),(60,488),(140,478),(262,478),(255,530),(170,565),(110,614),(60,604),(0,590)]]}   # smears of the rope the cut-out does not know
def mask(n,grow=9):
    m=cv2.imread(f'mat/{n:04d}.png',0)
    if m is None:raise SystemExit(f'no mask {n}')
    # the cut-out misses bits of his hat and feet now and then: take the whole shape around all its pieces
    k,l,st,_=cv2.connectedComponentsWithStats((m>60).astype(np.uint8));o=np.zeros((H,W),np.uint8);big=[i for i in range(1,k) if st[i,4]>250]
    if big:
        pts=np.concatenate([cv2.findContours((l==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][0] for i in big]);
        if n<71:cv2.fillPoly(o,[cv2.convexHull(pts)],1)
        else:
            q=cv2.copyMakeBorder(np.isin(l,big).astype(np.uint8),40,40,40,40,cv2.BORDER_REPLICATE);o=cv2.morphologyEx(q,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))[40:-40,40:-40]
        for y in EXTRA.get(n,[]):cv2.fillPoly(o,[np.array(y,np.int32)],1)
    # what has the colours of his fur or his hat and touches the shape belongs to him too
    B_,G_,R_=[v.astype(np.int16) for v in cv2.split(cv2.GaussianBlur(load(n),(0,0),1.2))]
    c=((R_>66)&(R_<185)&(G_<74)&(B_>70)&(B_<215)&(R_-G_>42)&(B_-R_<95))|((R_>205)&(R_-B_>24)&(R_-G_>52));c=cv2.morphologyEx(c.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    c&=cv2.dilate(o,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(111,111)));k,l,st,_=cv2.connectedComponentsWithStats(c);near=cv2.dilate(o,np.ones((9,9),np.uint8))
    for i in range(1,k):
        if st[i,4]>120 and near[l==i].any():o[l==i]=1
    return cv2.dilate(o,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*grow+1,2*grow+1)))
def fit(n,back=False):
    m=n-1 if back else n+1
    a,b=load(n),load(m);ma,mb=mask(n),mask(m)
    ga,gb=[cv2.createCLAHE(3,(6,10)).apply(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY)) for q in (a,b)]
    # the still signs in the picture (AI, KlingAI) do not move with the water
    still=np.zeros((H,W),np.uint8);still[15:65,10:62]=1;still[800:842,310:478]=1
    co=np.zeros((2,KN*5),np.float64);s=-1 if back else 1
    # first guess: one turn and one growth for all, tried out
    best=(1e9,)
    sub=(slice(None,None,4),slice(None,None,4));fa=ga[sub].astype(np.float32);ok=(ma[sub]==0)&(still[sub]==0)&(RHO[sub]>.25)
    gbs=cv2.GaussianBlur(gb,(0,0),2.5);gas=cv2.GaussianBlur(ga,(0,0),2.5)[sub].astype(np.float32)
    for t in np.radians(np.arange(-13,3.1,1.)):
        for g in np.arange(-.02,.19,.02):
            q=co.copy();q[0,::5]=t*s;q[1,::5]=g*s;x,y=shift(q,xx[sub],yy[sub])
            v=cv2.remap(gbs,x,y,cv2.INTER_LINEAR,borderValue=0).astype(np.float32);k=ok&(x>2)&(x<W-3)&(y>2)&(y<H-3)
            e=np.abs(v-gas)[k].mean() if k.sum()>4000 else 1e9
            if e<best[0]:best=(e,q)
    e0,co=best;dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    B=base(RHO,TH);log=[e0]
    for it in range(4):
        x,y=shift(co,xx,yy);w=cv2.remap(gb,x,y,cv2.INTER_LINEAR,borderValue=0);mw=cv2.remap(mb,x,y,cv2.INTER_NEAREST,borderValue=1)|cv2.remap(still,x,y,cv2.INTER_NEAREST,borderValue=1)
        fl=dis.calc(ga,w,None)
        # the flow says: ga(p) = w(p+fl) = gb(shift(p+fl))
        x2,y2=shift(co,xx+fl[...,0],yy+fl[...,1])
        dx,dy=x2-C[0],y2-C[1];dt=np.arctan2(dy,dx)-TH;dt=(dt+np.pi)%(2*np.pi)-np.pi;dr=np.log(np.maximum(np.hypot(dx,dy),1)/np.maximum(np.hypot(xx-C[0],yy-C[1]),1))
        bad=cv2.dilate((ma|mw|still),np.ones((9,9),np.uint8))>0
        tex=cv2.GaussianBlur(np.abs(cv2.Laplacian(ga,cv2.CV_32F)),(0,0),4)
        k=~bad&(tex>4)&(RHO>.1)&(x2>4)&(x2<W-4)&(y2>4)&(y2<H-4);idx=np.flatnonzero(k.ravel())[::23]
        X=B.reshape(-1,KN*5)[idx].astype(np.float64);Y=np.stack([dt.ravel()[idx],dr.ravel()[idx]],1).astype(np.float64);rr=np.hypot(xx-C[0],yy-C[1]).ravel()[idx];ww=np.sqrt(rr/60)
        reg=np.diag(np.tile([.02,1,1,2,2],KN))*8
        # neighbouring radii move alike
        D=np.zeros((KN*5,)*2)
        for i in range(KN-1):
            for j in range(5):
                a_,b_=i*5+j,(i+1)*5+j;D[a_,a_]+=1;D[b_,b_]+=1;D[a_,b_]-=1;D[b_,a_]-=1
        w8=np.ones(len(idx))
        for _ in range(8):
            Wt=(w8*ww)[:,None];A=X.T@(X*Wt)+reg+D*30;sol=np.linalg.solve(A,X.T@(Y*Wt))
            e=np.hypot(*(Y-X@sol).T)*rr;w8=1/(1+(e/2.)**2)
        co=sol.T;log.append(float(np.median(e)))
    x,y=shift(co,xx,yy);w=cv2.remap(b,x,y,cv2.INTER_LINEAR,borderValue=0);k=(ma==0)&(cv2.remap(mb,x,y,cv2.INTER_NEAREST,borderValue=1)==0)&(x>3)&(x<W-4)&(y>3)&(y<H-4)&(still==0)
    return n,co,log,float(np.abs(w.astype(np.float32)-a)[k].mean()),float(np.abs(b.astype(np.float32)-a)[k].mean())
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);out={}
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv)>3 else 2) as ex:
        for n,co,log,e1,e0 in ex.map(fit,range(a,b)):
            out[n]=co;print(n,'turn at r=60,150,300:',*[f'{np.degrees((base(np.array(np.log(r/10)/np.log(64)),np.array(0.))*np.tile([1,0,0,0,0],KN))@co[0]):+.1f}' for r in (60,150,300)],'grow',*[f'{np.exp((base(np.array(np.log(r/10)/np.log(64)),np.array(0.))*np.tile([1,0,0,0,0],KN))@co[1]):.3f}' for r in (60,150,300)],'flow rest',[round(q,2) for q in log],'difference',round(e1,1),'without moving',round(e0,1),flush=True)
    np.savez(f'move_{a}_{b}.npz',n=np.array(list(out)),co=np.array(list(out.values())))
