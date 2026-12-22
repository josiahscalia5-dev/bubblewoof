# him.py part parts [first last] : he (cut out of the owner's own pictures 64 and 98) goes on circling, smaller and smaller, into the light, and comes out on the other side. world/ -> out/
from move import *
import os
K=1.                                     # size of the pictures: 1 = the film's own, 1.5 = like the rooms
Y0=-104
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def sprite(n,box,k=1.):
    im=load(n).astype(np.float32);a=cv2.imread(f'mat/{n:04d}.png',0).astype(np.float32)/255;m=(a>.5).astype(np.uint8)
    q,l,st,_=cv2.connectedComponentsWithStats(m);big=np.isin(l,[i for i in range(1,q) if st[i,4]>400]);a=a*cv2.dilate(big.astype(np.uint8),np.ones((7,7),np.uint8))
    a=np.clip((a-.08)/.84,0,1)
    # the colour right at his edge: carried outward from inside, so that no old water sticks to him
    inn=cv2.erode((a>.97).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32);num=cv2.GaussianBlur(im*inn[...,None],(0,0),2.);den=cv2.GaussianBlur(inn,(0,0),2.)[...,None]
    f=np.where(den>.02,num/np.maximum(den,1e-4),im);w=np.clip(1-a,0,1)[...,None];w=np.where(a[...,None]>.985,0,np.maximum(w,.0));im=im*(1-w)+f*w
    x0,y0,x1,y1=box;return im[y0:y1,x0:x1],a[y0:y1,x0:x1]
# ---- his way ------------------------------------------------------------------------------------------------------------
# picture: middle x, y, size (1 = as in picture 64), direction of his hat in degrees (90 = up, counted against the clock)
C0=np.array([242.,345.])
T_=np.arange(60,100)
def keys(t,*kv):
    k,v=zip(*kv);k=np.array(k,float);v=np.array(v,float)
    # smooth curve through the points (monotone where they are)
    h=np.diff(k);d=np.diff(v)/h;m=np.zeros(len(k));m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(k)-1):m[i]=0 if d[i-1]*d[i]<=0 else (h[i-1]+h[i])*3/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    i=np.clip(np.searchsorted(k,t,'right')-1,0,len(k)-2);s=(t-k[i])/h[i];return (2*s**3-3*s*s+1)*v[i]+(s**3-2*s*s+s)*h[i]*m[i]+(3*s*s-2*s**3)*v[i+1]+(s**3-s*s)*h[i]*m[i+1]
def way(t):
    r=keys(t,(64,68),(65,78),(66,84),(67,91),(68,99),(70,104),(72,99),(75,86),(78,70),(81,54),(84,38),(87,21),(90,7),(92,0),(100,0))
    f=keys(t,(64,95),(65,123),(66,152),(67,180),(68,205),(69,229),(70,253),(72,301),(75,373),(78,446),(81,520),(84,595),(87,668),(90,735),(93,790),(100,900))
    size=keys(t,(64,1.),(65,.99),(66,.97),(67,.95),(68,.92),(70,.85),(72,.775),(75,.67),(78,.58),(81,.505),(84,.45),(87,.415),(89,.41),(91,.465),(92,.54),(93,.635),(94,.688),(95,.695),(96,.697),(97,.702),(98,.72),(100,.73))
    spin=keys(t,(64,193),(65,208),(66,228),(67,251),(68,276),(69,303),(70,331),(72,388),(75,473),(78,555),(81,632),(84,703),(87,765),(89,795),(91,810),(100,810))
    cx=keys(t,(64,242),(84,242),(91,236),(98,237),(100,237));cy=keys(t,(64,345),(82,346),(86,353),(90,366),(91,366),(92,358),(93,347),(94,341.6),(95,340.6),(96,339.6),(97,338.2),(98,337),(100,336));a=np.radians(f);return cx+np.cos(a)*r,cy-np.sin(a)*r,size,spin
A=None
def setup(k):
    global A,B,K;K=k
    a,m=sprite(64,(75,120,385,390));A=(a,m,np.array([235-75,281-120.]),193.)      # picture, cover, his middle in it, direction of his hat there
    b,m=sprite(98,(150,230,330,455));B=(b,m,np.array([237-150,337-230.]),90.)
def put(S,x,y,size,turn,W_,H_):
    im,a,mid,d=S;w=np.radians(turn-d);c,s=np.cos(w)*size*K,np.sin(w)*size*K
    M=np.array([[c,s,0],[-s,c,0]]);M[:,2]=np.array([x*K,(y-Y0)*K])-M[:,:2]@mid
    how=cv2.INTER_AREA if False else cv2.INTER_LINEAR
    if size*K<.62:                       # much smaller: soften first, or his wool sparkles
        g=.42/(size*K);im=cv2.GaussianBlur(im,(0,0),g);a=cv2.GaussianBlur(a,(0,0),g)
    return cv2.warpAffine(im*a[...,None],M,(W_,H_),flags=how,borderValue=0),cv2.warpAffine(a,M,(W_,H_),flags=how,borderValue=0)
def shine(out,n):
    # where the light opens he is nearly lost in it for a moment
    H_,W_=out.shape[:2];yy,xx=np.mgrid[0:H_,0:W_].astype(np.float32);f=float(ss(88.6,91.7,n)*(1-ss(92.,95.4,n)))
    if f>0:
        g=np.exp(-(((xx-236*K)**2+(yy-(366-Y0)*K)**2)/(2*(62*K)**2))**1.4)*f*.9;out=out+(np.array([216,246,255],np.float32)-out)*g[...,None]
    return np.clip(out+.5,0,255).astype(np.uint8)
def own(n,bg):
    # pictures 94-97: the film's own, only without the ball (late.py)
    o=bg.astype(np.float32);l=cv2.imread(f'late/{n:04d}.png').astype(np.float32);m=mask(n,16).astype(np.float32);m=np.clip(cv2.GaussianBlur(m,(0,0),5)*1.6-.2,0,1);m[:10]=0;m[-10:]=0
    o[-Y0:-Y0+H]=o[-Y0:-Y0+H]*(1-m[...,None])+l*m[...,None];return shine(o,n)
def frame(n,bg):
    if 94<=n<=97 and K==1:return own(n,bg)
    H_,W_=bg.shape[:2];out=bg.astype(np.float32);t0=float(n);N=6;P=np.zeros((H_,W_,3),np.float32);Q=np.zeros((H_,W_),np.float32)
    # half a picture's time of movement, like a real camera
    mixB=float(ss(91.35,92.45,t0))
    for i in range(N):
        t=t0+(i/(N-1)-.5)*.2;x,y,z,w=way(t)
        for S,q in ((A,1-mixB),(B,mixB)):
            if q<=0:continue
            k=z if S is A else z/.72;p,a=put(S,x,y,k,w,W_,H_);P+=p*q/N;Q+=a*q/N
    # the light of the whirlpool on him: a bright rim towards the middle, stronger the nearer he gets
    x,y,z,w=way(t0);near=float(ss(66,88,t0));deep=float(ss(70,86,t0)*(1-ss(92,96,t0)))
    fur=P/np.maximum(Q,1e-3)[...,None]
    edge=np.clip(Q-cv2.GaussianBlur(Q,(0,0),(3.2+2*z)*K),0,1)*2.2
    yy,xx=np.mgrid[0:H_,0:W_].astype(np.float32);dx,dy=C0[0]*K-xx,(C0[1]-Y0)*K-yy;d=np.hypot(dx,dy)+1e-3
    gy,gx=np.gradient(cv2.GaussianBlur(Q,(0,0),(4+3*z)*K));toward=np.clip(-(gx*dx+gy*dy)/d*14*K,0,1)
    rim=np.clip(edge*(.35+toward),0,1)*(.25+.55*near)*(1-ss(93,97,t0))
    fur=fur+(np.array([238,214,255],np.float32)-fur)*rim[...,None]
    fur=fur+(np.array([206,120,236],np.float32)-fur)*(.13*deep)
    # a soft shine around him, as in the owner's pictures
    glow=np.clip(cv2.GaussianBlur(Q,(0,0),(7*z+3)*K)-Q*.0,0,1)*(1-Q)*(.16+.22*near)*(1-ss(92,95,t0))
    out=out+(np.array([250,205,255],np.float32)-out)*glow[...,None]
    out=out*(1-Q[...,None])+fur*Q[...,None]
    return shine(out,n)
if __name__=='__main__':
    p,q=int(sys.argv[1]),int(sys.argv[2]);a,b=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (66,98);setup(1.);os.makedirs('out',exist_ok=True);SRC=os.environ.get('SRC','sheet')
    for n in range(a+p,b,q):cv2.imwrite(f'out/{n:04d}.png',frame(n,cv2.imread(f'{SRC}/{n:04d}.png')))
