# comp.py part parts [pictures...] : the finished camera turn out/NNN.png (864x1680), NNN = 154..207 (whirlpool numbers); 154 follows on the whirlpool's last picture (153), after 207 comes room 1's file (its picture 12)
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam")
from cl import *
CH,CW,MX,MT=1680,864,48,104;yy,xx=np.mgrid[0:CH,0:CW].astype(np.float32);xx=(xx+.5)/K-MX;yy=(yy+.5)/K-MT;R1=S+'/r1/'
WG,WT=np.load('way.npy');M=np.load('wallmove.npz');DX=np.array([(M[f'back_{g}']@np.array([240,330,1.]))[0]-240 for g in range(154,207)]);CU=lambda g:DX[:max(int(g)-153,0)].sum()
rd=lambda p:cv2.imread(p).astype(np.float32)/255
def at(P,X,Y,x0=-MX,y0=-MT,k=K,b=cv2.BORDER_REPLICATE,m=cv2.INTER_CUBIC): return cv2.remap(P,((X-x0)*k-.5).astype(np.float32),((Y-y0)*k-.5).astype(np.float32),m,borderMode=b)
# ---- room 1's first pictures behind him, coming in with the camera
SH={199:45,200:33,201:22.5,202:14,203:7.5,204:3,205:.8,206:0,207:0}
def shift(g): return SH[g] if g>=199 else 58+(CU(198)-CU(g))*1.08
XB={186:620,187:560,188:500,189:440,190:380,191:315,192:255,193:200,194:155,195:120,196:90,197:66,198:45,199:20,200:-15,201:-60,202:-110}
def room(p,clean=True):
    E=rd(R1+f'ext/{p:03d}.png')
    if not clean: return E
    a=cv2.imread(R1+f'mat/{p:03d}.png',0).astype(np.float32)/255;a=cv2.dilate(a,np.ones((11,11)));a=lp(a,3.);m=at(a,xx,yy,80,380,1.6,cv2.BORDER_CONSTANT,cv2.INTER_LINEAR)[...,None];c=at(rd(R1+f'cw/{p:03d}.png'),xx,yy,-48,300,1.);return E*(1-m)+c*m
def stat(P,m): w=m/m.sum();u=(P*w[...,None]).sum((0,1));return u,np.sqrt((((P-u)**2)*w[...,None]).sum((0,1)))
WALL=((yy<330)&(yy>-90)).astype(np.float32);WATER=((yy>520)&(yy<1000)).astype(np.float32);_r=room(0);RW,RT=stat(_r,WALL),stat(_r,WATER*(np.abs(xx-240)>150))
def grade(P,g):
    """the whirlpool's light goes over into room 1's"""
    k=ss(176,196,g)*.75
    if k<=0: return P
    o=[]
    for m,(u1,s1) in ((WALL,RW),(WATER*(np.abs(xx-240)>150),RT)): u,s=stat(P,m);o.append((P-u)*(1+((s1/s).clip(.8,1.25)-1)*k)+u+(u1-u)*k)
    w=ss(400,520,yy)[...,None];return (o[0]*(1-w)+o[1]*w).clip(0,1)
def back(g):
    if g<=201: A=grade(rd(f'ext/{min(g,206)}.png'),g)
    if g<187: return A
    s=shift(g);p=max(0,g-196);X=xx-s*np.maximum(0,1-np.maximum(yy-283,0)/401.);R=at(room(p),X,yy) if s>.05 else room(p)
    if g>=202: return R.clip(0,1)
    d=np.maximum(yy-655,0);b=XB[g]-1.1*d;q=45+.14*d                    # in the water the border lies along the left arm of his wave, not upright
    w=ss(b-q,b+q,xx)[...,None];return (A*(1-w)+R*w).clip(0,1)
# ---- him
RF=np.array([400,412.7,465,552,563,591,620,654,700.7,730]);RR=np.array([404,416.9,470,556,563,580,612,649,688.8,718]);RWD=np.array([1,1,1.02,1.,1.,1.,.98,.965,.95,.95])          # heights in the drawn figure -> in room 1's picture 5, and widths
def like(F,u):
    """the drawn figure gets the exact outline of him in room 1 (u 0..1)"""
    if u<=0: return F
    v=np.interp(yy[:,0],RR,RF);v=yy[:,0]*(1-u)+v*u;w=1+(np.interp(yy[:,0],RR,RWD)-1)*u;return at(F,240+(xx-240)/w[:,None].astype(np.float32),np.repeat(v[:,None].astype(np.float32),CW,1),b=cv2.BORDER_CONSTANT)
def figure(g):
    f=cv2.imread(f'fig/{g}.png',-1).astype(np.float32)/255;a=f[...,3:];return np.dstack([f[...,:3]*a,a])            # premultiplied, 720x720 for x 0..480, y 250..730
SP=cv2.imread(S+'/turn/tex/spriteA.png',-1).astype(np.float32)/255;SP[...,:3]*=SP[...,3:]
def him_on(g):
    F=at(figure(g),xx,yy,0,250,K,cv2.BORDER_CONSTANT);k={154:1.,155:.75,156:.42,157:.14}.get(g,0)
    if k: F=F*(1-k)+at(SP,xx,yy,36,262,922/410.,cv2.BORDER_CONSTANT,cv2.INTER_AREA if False else cv2.INTER_CUBIC)*k
    return tint(like(F,ss(184,199,g)),ss(172,197,g)).clip(0,1)
def parts(C,A):
    """hat and fur (soft masks) of an unmultiplied picture of him"""
    b,gr,r=C[...,0],C[...,1],C[...,2];gold=ss(.12,.25,gr-b);pink=ss(.12,.25,r-b)*(1-gold);return (1-ss(.12,.25,r-b))*(1-gold)*(1-ss(560,572,yy))*A,pink*A
_a=at(cv2.imread(R1+'mat/005.png',0).astype(np.float32)/255,xx,yy,80,380,1.6,cv2.BORDER_CONSTANT,cv2.INTER_LINEAR);_e=room(5,False);REAL=[stat(_e,m*(_a>.97)) for m in parts(_e,(_a>.97).astype(np.float32))]
def tint(F,u):
    """his colours go over into those of room 1"""
    if u<=0: return F
    A=F[...,3];C=F[...,:3]/np.maximum(A,1e-3)[...,None];o=C.copy()
    for m,(u1,s1) in zip(parts(C,(A>.02).astype(np.float32)),REAL):
        q,v=stat(C,m*(A>.97));o+=((C-q)*(s1/v).clip(.75,1.4)+u1-C)*(m*u)[...,None]
    return np.dstack([o.clip(0,1)*A[...,None],A])
def base(g): q=ss(165,199,g);return 612+(684-612)*q
def ground(P,F,g):
    """his mirror image and the shade where he touches the water"""
    b=base(g)+4;t=np.maximum(yy-b,0);wob=2.2*np.sin(yy*.55+g*.9)*ss(0,30,t)+1.4*np.sin(yy*.23-g*.6);m=at(F,xx+wob,b-t*1.05);k=.34*np.exp(-t/42)*(yy>b-1)*(1-ss(186,196,g));m=cv2.GaussianBlur(m,(0,0),1.6)
    P=P*(1-m[...,3:]*k[...,None])+m[...,:3]*k[...,None];w=.5*F[...,3].max(0)
    e=np.exp(-(((xx-240)/112)**2+((yy-b+2)/17)**2)**1.2);return P*(1-(.38*e*(1-.6*ss(190,200,g)))[...,None])
def _noise(q,_r=np.random.default_rng(11)):
    n=np.tile(_r.random((256,512)).astype(np.float32),(3,3));n=cv2.GaussianBlur(n,(0,0),q)[256:512,512:1024];n=(n-n.mean())/n.std();return cv2.resize(n,(1024,512),interpolation=cv2.INTER_CUBIC)
NOI=[_noise(q) for q in (1.2,2.6,6.)]
def noi(i,X,Y): return cv2.remap(NOI[i],np.mod(X,1023.).astype(np.float32),np.mod(Y,511.).astype(np.float32),cv2.INTER_LINEAR)
def foam(O,F,g):
    """the water closes round him: his lowest edge dips in a little, with a broken line of foam along it"""
    k=ss(157,165,g)*(1-ss(191,198,g))
    if k<=0: return O
    A=F[...,3];h=CH-1-np.argmax(A[::-1]>.5,0);has=(A>.5).any(0)&(xx[0]>90)&(xx[0]<390);i=np.flatnonzero(has);yb=np.interp(np.arange(CW),i,h[i]/K-MT);yb=np.minimum(cv2.GaussianBlur(yb[None].astype(np.float32),(0,0),sigmaX=5,sigmaY=.1)[0],yb+1.5)
    mid=(xx[0][i[0]]+xx[0][i[-1]])/2;half=(xx[0][i[-1]]-xx[0][i[0]])/2;u=(xx-mid)/half;side=(1-ss(.93,1.10,np.abs(u)))*(1-ss(34,52,base(g)-yb))[None];d=yy-yb[None];D=CU(g)*.55
    n1,n2,n3=noi(0,(xx+D)*1.7,yy*3.1+g*1.9),noi(1,(xx+D)*1.5,yy*3.+g*1.1),noi(2,(xx+D)*1.2,yy*2.+g*.7)
    dip=ss(-5.5,1.5,d+1.6*n2)*.62*side;W_=P0_=O;wat=cv2.GaussianBlur(O[np.minimum(np.arange(CH)+14,CH-1)],(0,0),2.)*.75+np.array([.98,.93,.80],np.float32)*.25;inside=dip*A;o=O*(1-(inside*k)[...,None])+wat*(inside*k)[...,None]
    line=np.exp(-((d-.6-1.0*n3)/1.9)**2)*(.55+.33*n2).clip(0,1);sp=np.exp(-((d-5-2.*n3)/(5.5+1.5*n3).clip(2,9))**2)*ss(.15,1.5,n1+.55*n2)*.62;f=((line*.72+sp)*side*k).clip(0,.85)[...,None];return o*(1-f)+np.array([1.,.985,.95],np.float32)*f
def real(p):
    """he himself, cut out of room 1's picture p (premultiplied)"""
    a=at(cv2.imread(R1+f'mat/{p:03d}.png',0).astype(np.float32)/255,xx,yy,80,380,1.6,cv2.BORDER_CONSTANT,cv2.INTER_LINEAR)[...,None];return np.dstack([rd(R1+f'ext/{p:03d}.png')*a,a])
def shot(g):
    if g>=206: return room(g-196,False)
    P=back(g);F=him_on(g);e=ss(200.5,205.5,g);P=ground(P,F,g)
    if e>0: F=F*(1-e)+real(g-196)*e                              # only he goes over into his real self; the world behind him is one picture all the time
    O=foam(P*(1-F[...,3:])+F[...,:3],F,g)
    k={154:.8,155:.55,156:.3,157:.12}.get(g,0)
    if k:                                                        # the two small signs go out softly
        n=cv2.resize(nat(g),(720,1272),interpolation=cv2.INTER_CUBIC);c=np.zeros((848,480),np.float32);c[804:842,312:468]=1;c[12:58,2:64]=1;c=cv2.resize(lp(c,1.5),(720,1272))[...,None]*k;O[156:1428,72:792]=O[156:1428,72:792]*(1-c)+n*c
    return O.clip(0,1)
if __name__=='__main__':
    os.makedirs('out',exist_ok=True);a,n=int(sys.argv[1]),int(sys.argv[2])
    for g in [int(v) for v in sys.argv[3:]] or range(154,218):
        if g%n==a: cv2.imwrite(f'out/{g}.png',(shot(g)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]);print(g,flush=True)
