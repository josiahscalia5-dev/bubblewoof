# movie.py 1|2 part parts first last : moving test. The owner's own films of World 1 and World 2 with the turning drum as walls -> mach/f1/NNN.jpg, mach/f2/NNN.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/248242175845/scratchpad/paint/tools')
import os,time,numpy as np,cv2
from machine import STEEL,ss,noise1
cv2.setNumThreads(1);S='/tmp/claude-0/s/248242175845/scratchpad/';P=S+'paint/mach/';W,H=480,848
Y,X=np.mgrid[0:H,0:W].astype(np.float32);bl=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s);G3=np.array([.114,.587,.299],np.float32)
class Drum:
    def __init__(s,vx,vy,f,ay,kind,N=30,hole=.20,seam=1.25,band=.62,pad=(2.35,.80),fog=5.5,rib=1.25):
        s.k=STEEL[kind];dx=(X+.5-vx)/W/f;dy=(vy-Y-.5)/W/f;q=np.maximum(dx*dx+dy*dy,1e-7);t=(ay*dy+np.sqrt(ay*ay*dy*dy+q*(1-ay*ay)))/q;s.t=t;s.th=np.arctan2(dy*t-ay,dx*t);s.px=f/np.maximum(t,1e-3)**2*W
        th=s.th;s.A=.5+.23*np.cos(2*th+.9)+.16*np.cos(5*th-.6)+.09*np.cos(11*th+2.1);s.fo=(1-np.exp(-np.maximum(t-.6,0)/fog))[...,None];s.N,s.hole,s.seam,s.band,s.pad,s.rib=N,hole,seam,band,pad,rib
    def lum(s,go,turn,dz=0.):                              # (fine rings and scratches fade out when the drum drives so fast that they would seem to run backwards)
        #  brightness of the steel, cover of the holes, light on their rims
        z=s.t+go;u=(s.th+turn)%(2*np.pi);px=s.px;n1=noise1(z,3.1,1);n2=noise1(z,13.,2);q2=np.clip(1.25-dz*13*1.7,0,1);q3=np.clip(1.3-dz/.115*2.2,0,1);L=s.A*(.55+.55*n1)+(n2-.5)*ss(3,14,px/13)*.5*.34*q2
        a=2*np.pi/s.N;sz=a*.92;iz=np.round(z/sz);o=(iz%2)*.5;iu=np.round(u/a-o);du=(u/a-o-iu)*a;dv=z-iz*sz;r=np.hypot(du,dv);R=a*s.hole;aa=np.maximum(1.0/np.maximum(px,1e-3),.004);g=(z/s.seam)%1.;zone=ss(.03,.05,g)*ss(s.band+.02,s.band,g);vis=ss(2.2,7,px*sz)*(np.floor((iz*sz/s.seam)%1./s.band+1e-6)<1)*zone
        L=L+(1-zone)*(.16*np.cos((g-s.band)*s.seam*2*np.pi/.115)*ss(3,9,px*.115)*q3+.06);M=np.zeros_like(z);Q=np.zeros_like(z);sh=np.zeros_like(z);l=s.rib;zz=(z/l+.5)%1.;hw=.155*np.sqrt(np.clip(1-((zz-.5)/.44)**8,0,1))
        for c in s.pad:
            d=(u-c+np.pi)%(2*np.pi)-np.pi;m=ss(hw+.012,hw-.012,np.abs(d))*(hw>.02);M=np.maximum(M,m);Q=np.where(m>.01,d/.155,Q);sh=np.maximum(sh,np.exp(-((d-.23)/.075)**2))
        ho=ss(R+aa,R-aa,r)*vis*(1-M);rim=ss(R*1.42+aa,R*1.18,r)*ss(R*.92,R*1.05,r)*vis*(1-M)*(.30+.75*np.clip((-du*.717-dv*.7)/np.maximum(r,1e-4),0,1))
        L=L*(1-M)+M*(.50+.55*np.exp(-((Q+.35)/.28)**2)-.42*ss(.25,1.,Q)+.10*(n2-.5)*q2);L=L*(1-.45*sh*(1-M));zz=(z/s.seam)%1.;zz=np.minimum(zz,1-zz)*s.seam;w=ss(2,6,px*.03);L=L-.45*np.exp(-(zz/.013)**2)*w+.34*np.exp(-((zz-.034)/.014)**2)*w;return np.clip(L,0,1.15),ho,rim
    def pic(s,go,turn,dz,n=5,shutter=.55):           # n moments inside one picture = motion blur
        v=[s.lum(go+dz*shutter*((i+.5)/n-.5),turn,dz) for i in range(n)];L=sum(q[0] for q in v)[...,None]/n;ho=sum(q[1] for q in v)[...,None]/n;rim=np.clip(sum(q[2] for q in v)[...,None]/n,0,1);D,M,G,w,h,f=(np.array(s.k[i],np.float32) for i in 'dmlwhf')
        p=np.where(L<.5,D+(M-D)*L*2,M+(G-M)*(np.clip(L,.5,1.1)-.5)*2);p=p+rim*(w-p)*.85;p=p*(1-ho)+h*ho;return p*(1-s.fo)+f*s.fo,ho
def way(maps,k):                                      # how far the drum has driven at every picture (the film's own speed)
    v=np.load(maps)[:,0];v=np.convolve(np.pad(v,4,mode='edge'),np.ones(9)/9,'valid')*1e-4*W*k;return np.cumsum(v),v
LIGHT=((X<62)&(Y<56)).astype(np.float32)
def one1(n,D,go,dz,turn):
    a=cv2.imread(S+f'w3/m/r1/{n:03d}.png').astype(np.float32);m=cv2.imread(P+f'm1/{n:03d}.png',0).astype(np.float32)/255;d,ho=D.pic(go[n]*.55,turn,dz[n]*.55)
    zb=D.t+go[n];e=.02+.13*np.sin(zb*3.3+.5)+.07*np.sin(zb*7.7+1);el=np.where(np.cos(D.th)<0,np.pi-D.th,D.th);el=(el+np.pi)%(2*np.pi)-np.pi;bk=ss(e+.03,e-.015,el);edge=np.clip(bl(bk,4.5),0,1)*(1-bk);d=d*(1-.75*edge[...,None]);roll=np.exp(-((el-(e-.05))/.035)**2)*bk
    kn=a*(1-.30*ss(e-.02,e+.02,el)[...,None])+roll[...,None]*np.array([38,22,34],np.float32);d=d*(1-bk[...,None])+kn*bk[...,None]
    lit=a*(np.clip(1-m,0,1)*(Y<470)*ss(330,520,a.sum(2)))[...,None];gl=bl(lit,6.2)*.55+bl(lit,20)*.50;d=d+gl*(1-d/330.)*(1-ho*.6)*(1-bk)[...,None];o=a*(1-m[...,None])+d*m[...,None];return a,o
def obj2(a):
    b,g,r=a[...,0],a[...,1],a[...,2];warm=ss(-62,-28,bl(r-g,.7));dark=ss(0,1,(bl(g,26)-bl(g,.8)-26)/20)*ss(-100,-70,bl(r-g,.8));bright=ss(16,42,bl(g,.7)-bl(g,18));x,y=(X+.5)/W,(Y+.5)/H
    sl=ss(0,.012,(y-.392))*ss(.012,-.012,np.abs(x-.5)-(.012+(y-.392)*.93));return np.clip(bl(np.maximum.reduce([warm,dark,bright*.9,sl]),1.1)*1.25,0,1)
def one2(n,D,go,dz,turn):
    a=cv2.imread(S+f'w3/m/r2/{n:03d}.png').astype(np.float32);d,ho=D.pic(go[n]*.75,turn,dz[n]*.75);ob=obj2(a);s=(120,212);bg=cv2.inpaint(cv2.resize(a,s,interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8),(cv2.resize(np.maximum(ob,LIGHT),s,interpolation=cv2.INTER_AREA)>.12).astype(np.uint8),4,cv2.INPAINT_TELEA);bg=bl(cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC),6)
    free=cv2.morphologyEx(1-ob[:70,:80],cv2.MORPH_CLOSE,np.ones((13,13),np.uint8))*LIGHT[:70,:80];w=.86*(1-ob);w[:70,:80]=np.maximum(w[:70,:80],bl(free,1.5));w=w[...,None];l=(d@G3)[...,None];q=np.clip(bg*(.30+.78*l/118.),0,255)*.55+d*.45*(bg@G3)[...,None]/105.;return a,a*(1-w)+q*w
if __name__=='__main__':
    world,part,parts,first,last=map(int,sys.argv[1:6]);only=[int(v) for v in sys.argv[6:]];t0=time.time();os.makedirs(P+f'f{world}',exist_ok=True)
    if world==1:D=Drum(239,346,1.,.33,'wash',N=24,hole=.19);go,dz=way('/home/user/bubblewoof/Studio/video-copy/room1/maps.npy',1.);f=one1;sp=.0050
    else:D=Drum(240,317,.95,.06,'rinse',N=26,hole=.22,pad=(1.75,0.,-2.2),fog=3.2);go,dz=way('/home/user/bubblewoof/Studio/video-copy/room/maps.npy',.62);f=one2;sp=-.0050
    L=only or [n for n in range(first,last+1) if n%parts==part]
    for n in L:
        a,o=f(n,D,go,dz,n*sp);cv2.imwrite(P+f'f{world}/{n:03d}.jpg',o.clip(0,255).astype(np.uint8),[1,96])
    print('done',world,part,len(L),'pictures %.1f s each'%((time.time()-t0)/max(len(L),1)))
