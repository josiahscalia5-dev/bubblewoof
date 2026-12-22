# extend.py part parts [first last] : the strips above (156 rows) and below (252) the opening film, pictures 257..334, 720 wide, taken from the owner's own film:
#   inside the golden ring the whirlpool flows on along its measured way (flow.npz), outside it the new world is there already, as the film shows it a moment later (plane.npz; above: the same picture, larger).
#   The ring itself comes in from outside: radius 5040/(n-286). -> swirl/top/NNNN.png, swirl/low/NNNN.png       look: extend.py look out.jpg pictures...
import sys,os;S='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,S+'pylib')
import cv2,numpy as np,functools
cv2.setNumThreads(1);K=1.5;W,H=720,1272;C=np.array([240.,424.])
ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
@functools.lru_cache(48)
def film(n):                                      # the owner's picture; as a source the two small marks are filled with what is round them
    p=cv2.imread(S+'open/up/%04d.png'%n)
    for x0,y0,x1,y1 in((468,1200,706,1266),(4,4,84,84)):
        q=p[y0:y1,x0:x1];g=q.astype(np.float32).min(2) if y0>500 else q.astype(np.float32).mean(2);m=(np.abs(g-cv2.medianBlur(q,21).astype(np.float32).min(2) if y0>500 else g-cv2.medianBlur(q,21).astype(np.float32).mean(2))>7).astype(np.uint8);m=cv2.dilate(m,np.ones((5,5),np.uint8))
        p[y0:y1,x0:x1]=cv2.inpaint(q,m*255,5,cv2.INPAINT_TELEA)
    return p
ring=lambda n:5040./max(n-286.,.5)
f=np.load(S+'swirl/flow.npz')['R'];N=f[:,0];ok=(N>=262)&(N<=298)
fit=lambda i,d:np.poly1d(np.polyfit(N[ok]-280,f[ok,i],d))
A,T=fit(1,2),fit(2,1);TX,TY=fit(3,1),fit(4,0)
def swirl(p,n):                                   # where a drop of the whirlpool is one picture later
    a,w=A(np.clip(n,258,300)-280),T(np.clip(n,258,300)-280);x,y=p[...,0]-C[0],p[...,1]-C[1];return np.stack([C[0]+(1+a)*x-w*y+TX(n-280),C[1]+(1+a)*y+w*x+TY(0)],-1)
z=np.load(S+'swirl/plane.npz');PR,F=z['R'],z['F'];PN=PR[:,0];g=(PN>=302)&(PN<=349)
def par(n):
    if n<303:n=303
    return [np.interp(n,PN[g],cv2.GaussianBlur(PR[g,i].astype(np.float32)[None],(0,0),1.2)[0]) for i in(1,2,3)]
def plane(p,n):                                   # where a point of the new world's water is one picture later
    k,tx,ty=par(n);x,y=p[...,0]-F[0],p[...,1]-F[1];d=1+k*y;return np.stack([F[0]+x/d+tx,F[1]+y/d+ty],-1)
def wall(p,n):return C+(p-C)*.972                 # and of its walls
def take(im,p,oy=0.):return cv2.remap(im,(p[...,0]*K+K/2-.5).astype(np.float32),((p[...,1]-oy)*K+K/2-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
def edge(p,x0=0,x1=480,y0=0,y1=848,s=16.):return np.clip(np.minimum(np.minimum(p[...,0]-x0,x1-p[...,0]),np.minimum(p[...,1]-y0,y1-p[...,1]))/s,0,1)
def grid(side):
    h=156 if side=='top' else 252;y,x=np.mgrid[0:h,0:W].astype(np.float64);y0=-104. if side=='top' else 848.;return np.stack([(x+.5)/K,(y+.5)/K+y0],-1)
def layers(p,n,step,src,mask,J):                  # first come, first served, with soft borders
    L=[];q=p;left=np.ones(p.shape[:2]);out=np.zeros(p.shape[:2]+(3,));tot=np.zeros(p.shape[:2])
    for j in range(1,J+1):
        q=step(q,n+j-1);m=mask(q,n+j)*left
        if m.max()>0:out+=take(*src(n+j,q))*m[...,None];tot+=m;left=left*(1-mask(q,n+j))
        if left.max()<.01:break
    return out/np.maximum(tot,1e-3)[...,None],tot
def whirl(p,n):
    # At the seam every streak runs on along the water's way from the film's very edge. Farther out: the opposite side of the same whirlpool, 1/.70 as large; it turns and shrinks just as the film does, so it moves with it.
    low=p[0,0,1]>424;e=np.clip(n,258,300)-280;a,w=np.log1p(A(e)),T(e);q=p-C;r=np.hypot(q[...,0],q[...,1]);o=np.arctan2(q[...,1],q[...,0]);s=np.zeros(r.shape);y=lambda s:C[1]+r*np.exp(a*s)*np.sin(o+w*s)
    lo,hi=np.zeros(r.shape),np.full(r.shape,9.)                       # how many pictures until it crosses the film's edge
    Y=lambda s:np.where(np.abs(w*s)<1.35,y(s),0.);G=np.linspace(0,9,61);cross=np.full(r.shape,9.);past=np.zeros(r.shape,bool);was=y(0.)
    for g0,g1 in zip(G[:-1],G[1:]):
        v=y(g1);hit=((v<846.5) if low else (v>1.5))&~past;t=((was-846.5)/(was-v+1e-9) if low else (1.5-was)/(v-was+1e-9)).clip(0,1);cross=np.where(hit,g0+(g1-g0)*t,cross);past|=hit;was=v
    x=C[0]+r*np.exp(a*cross)*np.cos(o+w*cross);at=np.stack([x.clip(1.5,478.5),np.full(r.shape,846.5 if low else 1.5)],-1);near=take(film(n),at)
    opp=C-(p-C)*.70;e=ss(281,289,n);b=0
    for m,k in((n+6,1-e),(n,e)):
        if k>0:b=b+take(film(m),opp)*k
    d=(p[...,1]-848) if low else -p[...,1];k=(1-ss(4.,62.,d))[...,None];return near*k+b*(1-k),None
def nomark(q):                                    # 0 on the two small marks of the film
    o=1.
    for x0,y0,x1,y1 in((314,802,470,842),(4,4,56,56)):o=o*(1-edge(q,x0-6,x1+6,y0-6,y1+6,6.))
    return o
def world(p,n,side):
    far=lambda q,m:ss(ring(m)+36,ring(m)+80,np.hypot(*(q-C).transpose(2,0,1)))
    if side=='low' and os.path.exists(S+f'swirl/low/{n:04d}.water.png'):return cv2.imread(S+f'swirl/low/{n:04d}.water.png').astype(np.float32),None      # joined by stitch.py
    if side=='low':return layers(p,n,plane,lambda m,q:(film(m),q),lambda q,m:(edge(q)*nomark(q)*far(q,m) if 301<=m<=349 else np.zeros(q.shape[:2])),40)
    def src(m,q):
        t=cv2.imread(S+f'tall/up/top/{m:04d}.png');return np.vstack([t,film(m)]),q,-104.
    return layers(p,n,wall,src,lambda q,m:(edge(q,y0=-104)*nomark(q)*far(q,m) if 301<=m<=330 else np.zeros(q.shape[:2])),40)
@functools.lru_cache(4)
def light():                                      # the colours beside the golden ring, by distance from it: inside as in picture 300, outside as in picture 304 (film pixels)
    y,x=np.mgrid[0:H,0:W];r=np.hypot((x+.5)/K-C[0],(y+.5)/K-C[1]);d=np.arange(-150,121,3.);P=np.zeros((len(d),3))
    for i,v in enumerate(d):
        m=300 if v<0 else 304;R=ring(m);k=(np.abs(r-R-v)<2.)&(np.abs(x/K-C[0])<170)&((y/K>424) if v>=0 else True);P[i]=np.median(film(m)[k],0) if k.sum()>20 else np.nan
    for c in range(3):b=np.isnan(P[:,c]);P[b,c]=np.interp(d[b],d[~b],P[~b,c])
    return d,cv2.GaussianBlur(P.astype(np.float32),(1,0),0.1,sigmaY=1.2) if False else P
def compose(side,n):
    p=grid(side);r=np.hypot(*(p-C).transpose(2,0,1));R=ring(n) if n>286 else 1e9;out=None
    if r.min()<R+40 and n<300:a,_=whirl(p,n);out=a
    if n>=291 or side=='low' and n>=300:
        b,t=world(p,n,side);k=ss(R-10,R+10,r)[...,None] if n<300 else 1.;out=b if out is None else out*(1-k)+b*k
        if n<=303:
            d,P=light();v=r-R;h=np.where(v<0,np.exp(-(np.minimum(v+8,0)/52.)**2),np.exp(-(np.maximum(v-8,0)/50.)**2))*ss(291.5,295.5,n)
            out=out*(1-h[...,None])+np.stack([np.interp(v,d,P[:,c]) for c in range(3)],-1)*h[...,None]
    return out.clip(0,255)
def make(n):
    for side in('top','low'):
        if side=='top' and (n>300 or n<257):continue
        o=compose(side,n)
        if n<267 and side=='top' or n<262:        # the painter's strip (still the washer's drum) goes over into the whirlpool, as the film does
            s=S+f'vace/strip/{side}/{n:04d}.png';s=s if os.path.exists(s) else S+f'vace/strip/bad/{n:04d}.png'
            if side=='low' and not os.path.exists(s):s=S+f'vace/strip/bad/{n:04d}.png'
            a=cv2.resize(cv2.imread(s),(W,o.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32);k=ss(257,264,n) if side=='top' else ss(252.5,260,n);o=a*(1-k)+o*k
        os.makedirs(S+'swirl/'+side,exist_ok=True);cv2.imwrite(S+f'swirl/{side}/{n:04d}.png',(o+.5).astype(np.uint8))
if __name__=='__main__':
    if sys.argv[1]=='look':
        R=[]
        for n in map(int,sys.argv[3:]):
            f0=cv2.imread(S+'open/up/%04d.png'%n);t=S+f'swirl/top/{n:04d}.png';l=S+f'swirl/low/{n:04d}.png';t=t if os.path.exists(t) else S+f'tall/up/top/{n:04d}.png'
            a=np.vstack([cv2.imread(t) if os.path.exists(t) else np.zeros((156,W,3),np.uint8),f0,cv2.imread(l) if os.path.exists(l) else np.zeros((252,W,3),np.uint8)]);a=cv2.resize(a,(240,560),interpolation=cv2.INTER_AREA);cv2.putText(a,str(n),(6,22),0,.7,(255,255,255),2);R.append(a)
        k=12;R+=[np.zeros_like(R[0])]*(-len(R)%k);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]),[1,88])
    else:
        a,b=int(sys.argv[1]),int(sys.argv[2]);x,y=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (253,334)
        for n in range(x+a,y+1,b):make(n)
