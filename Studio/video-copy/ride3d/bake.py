# bake.py : the materials of the 3D ride, all tileable: tex/wave.png (slope x, slope y, height, light net of the water), tex/foam.png (bubbles, streaks, noise, fine drops), tex/steel.png (hole, rim light, brushed steel, slope), tex/neon.png (light streaks blue, pink, warm dots, soft clouds)
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
cv2.setNumThreads(2); T=S+"v3/tex/"; rng=np.random.default_rng(7)
def spec(n,f,seed=0):                               # tileable random field, f(kx,ky) = strength
    r=np.random.default_rng(seed); k=np.fft.fftfreq(n)*n; kx,ky=np.meshgrid(k,k); a=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*f(kx,ky)).real; return a/a.std()
def n01(a,lo=1,hi=99): p,q=np.percentile(a,[lo,hi]); return ((a-p)/(q-p)).clip(0,1)
def blur(a,s): m=int(4*s+2); return cv2.GaussianBlur(np.pad(a.astype(np.float32),m,mode="wrap"),(0,0),s)[m:-m,m:-m]
def wave():
    n=512; f=lambda kx,ky:np.exp(-((np.hypot(kx,ky*.8)-6)/3.4)**2)+.32*np.exp(-((np.hypot(kx,ky*.8)-15)/7)**2)       # v runs along the river
    h=spec(n,f,3); gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*n/40; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2*n/40
    # light net: light rays bent by the waves land closer together in thin bright lines
    m=5; N=n*m; hb=cv2.resize(np.pad(h,8,mode="wrap").astype(np.float32),None,fx=m,fy=m,interpolation=cv2.INTER_CUBIC)[8*m:-8*m,8*m:-8*m]; hx=(np.roll(hb,-1,1)-np.roll(hb,1,1))/2*m; hy=(np.roll(hb,-1,0)-np.roll(hb,1,0))/2*m
    yy,xx=np.mgrid[0:N,0:N].astype(np.float32); D=165.; px=(xx/m-hx*D/6)%n; py=(yy/m-hy*D/6)%n; c=np.zeros((n,n),np.float64)
    ix,iy=np.floor(px).astype(int),np.floor(py).astype(int); fx,fy=px-ix,py-iy
    for a,b,w in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)): c+=np.bincount((((iy+b)%n)*n+(ix+a)%n).ravel(),w.ravel(),n*n).reshape(n,n)
    c=blur(c/m/m,.55); c=(1-np.exp(-np.maximum(c-1.25,0)*.62)); c=c/np.percentile(c,99.6)
    s=np.abs(np.r_[gx.ravel(),gy.ravel()]); g=np.percentile(s,99.5); out=np.dstack([.5+.5*gx/g,.5+.5*gy/g,n01(h),c.clip(0,1)]); return out
def foam():
    n=512; img=np.zeros((n,n),np.float32); r=np.random.default_rng(5)
    yy,xx=np.mgrid[0:n,0:n].astype(np.float32)
    for R,cnt in ((26,70),(17,170),(11,420),(7,900),(4.5,1700)):                         # soap foam: many round bubbles, big ones first, lit from the top left
        for _ in range(cnt):
            x,y=r.uniform(0,n,2); q=R*r.uniform(.75,1.2); k=int(q+3); X,Y=np.meshgrid(np.arange(int(x)-k,int(x)+k+1),np.arange(int(y)-k,int(y)+k+1)); d=np.hypot(X-x,Y-y)/q; z=np.sqrt(np.maximum(0,1-d*d)); v=(.46+.34*z+.30*((-(X-x)*.5-(Y-y)*.75)/q)*np.minimum(1,d*1.4)).clip(0,1); a=np.clip((1-d)*q*.9,0,1)
            I,J=Y%n,X%n; img[I,J]=img[I,J]*(1-a)+v*a
    streak=spec(n,lambda kx,ky:np.exp(-(np.abs(kx)/26)**2)*np.exp(-(ky/3.2)**2)*(np.abs(kx)>1.5),11); streak=n01(streak,20,99.6)**1.5
    noise=spec(n,lambda kx,ky:1/np.maximum(1,np.hypot(kx,ky))**1.55*(np.hypot(kx,ky)<90),12); noise=n01(noise,.5,99.5)
    dots=np.zeros((n,n),np.float32)
    for _ in range(420): x,y=r.integers(0,n,2); q=r.uniform(.7,2.1); X,Y=np.meshgrid(np.arange(x-6,x+7),np.arange(y-6,y+7)); I,J=Y%n,X%n; dots[I,J]=np.maximum(dots[I,J],np.exp(-((X-x)**2+(Y-y)**2)/q**2)*r.uniform(.5,1))
    return np.dstack([img,streak,noise,dots])
def steel():
    # 4 x 4 holes in one tile, every second row moved by half a hole; u runs round the drum, v along it
    n=1024; k=4; c=n/k; yy,xx=np.mgrid[0:n,0:n].astype(np.float32); r=np.random.default_rng(9); hole=np.zeros((n,n),np.float32); rim=np.zeros((n,n),np.float32); inner=np.zeros((n,n),np.float32); sl=np.zeros((n,n),np.float32)
    for j in range(k):
        for i in range(k):
            x0=(i+.5+.5*(j%2))*c; y0=(j+.5)*c; dx=(xx-x0+n/2)%n-n/2; dy=(yy-y0+n/2)%n-n/2; a,b=c*.315,c*.185
            d=(np.abs(dx/a)**2.35+np.abs(dy/b)**2.35)**(1/2.35); px=(d-1)*b                          # distance to the hole's edge in pixels
            hole=np.maximum(hole,np.clip(.5-px/3.4,0,1)); lip=np.exp(-((px-5)/6.5)**2); side=.62-.38*dy/np.maximum(np.hypot(dx,dy),1)       # the lower edge catches more light
            rim=np.maximum(rim,lip*(.35+.65*side)); inner=np.maximum(inner,np.clip(.5-px/3.4,0,1)*np.clip((dy/b+.55)/1.5,0,1)); sl+=np.exp(-((px-9)/12)**2)*(px>0)*np.sign(dy)*np.minimum(1,np.abs(dy)/b)
    br=spec(n,lambda kx,ky:np.exp(-(np.abs(kx)/7)**2)*np.exp(-(np.abs(ky)/150)**2)*(np.abs(ky)>3),21); fine=spec(n,lambda kx,ky:1/np.maximum(1,np.hypot(kx,ky))**1.3,22)
    b=n01(br*.75+fine*.5,.5,99.5); return np.dstack([hole,rim,b,.5+.5*(sl*.8).clip(-1,1)*(1-hole)+.0*inner]),inner
def neon():
    # long bent light streaks, as in the film: bright thin core, soft glow. u once round the drum (0..1), v along it
    w,h=512,1024; img=np.zeros((h,w,2),np.float32); r=np.random.default_rng(31); yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    def streak(ch,u0,v0,du,dv,bend,width,bright):
        m=420; t=np.linspace(0,1,m); u=u0+du*t+bend*np.sin(np.pi*t); v=v0+dv*t**1.25; fade=np.sin(np.pi*t)**.75
        lay=np.zeros((h,w),np.float32)
        for a,b,f in zip(u*w,v*h,fade):
            x,y=int(a),int(b); K=int(width*3)+2; X,Y=np.meshgrid(np.arange(x-K,x+K+1),np.arange(y-K,y+K+1)); g=np.exp(-(((X-a)**2+(Y-b)**2)/(width*(.35+.65*f))**2))*f; I,J=Y%h,X%w; lay[I,J]=np.maximum(lay[I,J],g)
        img[...,ch]=np.maximum(img[...,ch],lay*bright)
    for i in range(13): streak(i%2,r.uniform(0,1),r.uniform(0,1),r.uniform(.28,.62)*(1 if i%3 else -1),r.uniform(.10,.30),r.uniform(-.07,.07),r.uniform(1.6,3.4),r.uniform(.7,1))
    for i in range(20): streak(int(r.integers(2)),r.uniform(0,1),r.uniform(0,1),r.uniform(.10,.28)*(1 if i%2 else -1),r.uniform(.03,.12),r.uniform(-.03,.03),r.uniform(.8,1.5),r.uniform(.35,.8))
    glow=np.dstack([np.maximum.reduce([img[...,c],.42*blur(img[...,c],5),.30*blur(img[...,c],16)*2.2]) for c in (0,1)])
    dots=np.zeros((h,w),np.float32)
    for _ in range(34): x,y=r.integers(0,w),r.integers(0,h); q=r.uniform(1.6,3.2); X,Y=np.meshgrid(np.arange(x-14,x+15),np.arange(y-14,y+15)); d2=(X-x)**2+(Y-y)**2; I,J=Y%h,X%w; dots[I,J]=np.maximum(dots[I,J],(np.exp(-d2/q**2)+.28*np.exp(-d2/(3.4*q)**2))*r.uniform(.6,1))
    cl=np.fft.ifft2(np.fft.fft2(r.normal(size=(h,w)))*np.exp(-(np.hypot(np.fft.fftfreq(w)[None]*w,np.fft.fftfreq(h)[:,None]*h/2)/4)**2)).real
    return np.dstack([glow[...,0],glow[...,1],dots,n01(cl)])
def save(name,a): a=(a.clip(0,1)*255).round().astype(np.uint8); cv2.imwrite(T+name+".png",a[...,[2,1,0,3]]); print(name,a.shape,flush=True)
if __name__=="__main__":
    what=sys.argv[1:] or ["wave","foam","steel","neon"]
    if "wave" in what: save("wave",wave())
    if "foam" in what: save("foam",foam())
    if "steel" in what: a,i=steel(); save("steel",a); cv2.imwrite(T+"steel_in.png",(i*255).astype(np.uint8))
    if "neon" in what: save("neon",neon())
