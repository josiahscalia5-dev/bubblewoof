# maps.py a b out : for each picture t, a smooth rule that says where every point was one picture earlier.
#  p' = c + rot(rho)*(p-c)/(1+k(dir)*r) + s ,  k(dir)=k0+k1*sin+k2*cos+k3*sin^2   (sin>0 = down)
import sys
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
cv2.setNumThreads(1)
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def small(f):
    return cv2.cvtColor(cv2.resize(cv2.imread(f'n/{f:03d}.png'),(240,424),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
Y,X=np.mgrid[0:424,0:240].astype(np.float32);PX,PY=X*2+.5,Y*2+.5
def model(v,x,y):
    cx,cy,k0,k1,k2,k3,sx,sy,ro=v
    qx,qy=x-cx,y-cy;r=np.hypot(qx,qy)+1e-3;s,c=qy/r,qx/r
    k=np.maximum((k0+k1*s+k2*c+k3*s*s)*1e-4,-6e-4)
    g=1/np.maximum(1+k*r,.35)
    return cx+(qx-ro*1e-2*qy)*g+sx,cy+(qy+ro*1e-2*qx)*g+sy
prior=np.array([240,320,3.,0,0,0,0,0,0],float);w0=1/np.array([25,25,3.,1.5,1.,1.5,6.,6.,1.])**2
def fit(x,y,u,v,w,start,anchor):
    p=start.copy();lam=1.
    def cost(p,sig):
        mx,my=model(p,x,y);ex,ey=mx-u,my-v;e2=(ex*ex+ey*ey)/sig**2
        return ex,ey,w/(1+e2),(w*np.log1p(e2)).sum()/len(x)+((p-anchor)**2*w0).sum()*reg
    reg=.006
    h=np.array([.5,.5,.05,.05,.05,.05,.1,.1,.02])
    for sig in(6.,3.,2.):
        for it in range(8):
            ex,ey,ww,c0=cost(p,sig)
            J=[]
            for i in range(9):
                q=p.copy();q[i]+=h[i];mx,my=model(q,x,y);nx,ny=model(p,x,y);J.append(np.concatenate([(mx-nx)/h[i],(my-ny)/h[i]]))
            J=np.array(J);W2=np.concatenate([ww,ww])/sig**2/len(x);e=np.concatenate([ex,ey])
            A=(J*W2)@J.T+np.diag(w0*reg);g=(J*W2)@e+(p-anchor)*w0*reg
            for _ in range(4):
                d=np.linalg.solve(A+np.diag(np.diag(A)*lam*1e-2),-g);q=p+d
                if cost(q,sig)[3]<c0: p=q;lam=max(lam*.4,1e-3);ok=1;break
                lam*=4
            else: break
            if np.abs(d/h).max()<.05: break
    ex,ey,ww,_=cost(p,2.);return p,float(np.median(np.hypot(ex,ey))),float((np.hypot(ex,ey)<3).mean())
hide=((PX>95)&(PX<385)&(PY>365)&(PY<665))|((PY>330)&(np.abs(PX-240)<.5*(PY-320)+16))|(PX<62)&(PY<58)
P=[];prev=prior.copy();ga=small(max(a-1,0))
for t in range(max(a,1),b):
    gb=small(t);R=D.calc(gb,ga,None);F=D.calc(ga,gb,None)       # backwards, forwards
    bx=cv2.remap(F,X+R[...,0],Y+R[...,1],cv2.INTER_LINEAR,borderValue=(99,99))
    ok=(np.hypot(*(R+bx).transpose(2,0,1))<1.2)&~hide
    gx=cv2.GaussianBlur(np.abs(cv2.Laplacian(gb,cv2.CV_32F,ksize=3)),(0,0),3)
    ok&=gx>1.2
    ys,xs=np.nonzero(ok);n=len(xs)
    if n>200:
        rr=np.hypot(xs*2-240,ys*2-320);i=np.random.default_rng(t).choice(n,min(n,2500),replace=False,p=(rr+40)/(rr+40).sum())
        xs,ys=xs[i],ys[i];x,y=PX[ys,xs],PY[ys,xs]
        anchor=.7*prev+.3*prior
        q,med,inl=fit(x,y,x+R[ys,xs,0]*2,y+R[ys,xs,1]*2,np.ones(len(x)),prev,anchor)
        prev=q
    else: q,med,inl=prev.copy(),99,0
    P.append(np.concatenate([[t],q,[med,inl,n]]));ga=gb
np.save(out,np.array(P))
