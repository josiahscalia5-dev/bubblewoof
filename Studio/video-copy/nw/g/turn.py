# turn.py part parts [pictures...] : the camera turn from picture 181 on, NEW for the rainbow world: the film's golden arch of light bulbs is the doorway; behind it lies the new first world. The camera swings through it until it is behind him.
#   n = 154..180 stay as they are (tn/001..027.png); 181..205 are drawn here; 206..215 are the ride's own first pictures (tt/last, sharpened tt/up), with KLING's marks. -> tt/out/NNN.png (864x1680)
import sys,os; SC="/tmp/claude-0/s/518830892029/scratchpad/"; W=SC+"bw/"; T=SC+"nw/tt/"; sys.path.insert(0,W+"cam"); sys.path.insert(0,W+"bridge"); sys.path.insert(0,SC+"nw/g"); os.chdir(W+"cam")
_c=open("comp.py").read().split("\nif __name__")[0]                    # the first turn's own tools: xx,yy (film px), K, at, ss, lp, rd, like, tint, stat, parts, noi (without the old room 1, which is not needed here)
for a,b in((";_r=room(0);RW,RT=stat(_r,WALL),stat(_r,WATER*(np.abs(xx-240)>150))",""),("_a=at(cv2.imread(R1+'mat/005.png',0)","#_a=at(")): assert _c.count(a)==1,a[:40]; _c=_c.replace(a,b)
exec(_c)
from tway import s,old,N0,N9,N1
from morph import morph
sys.path.insert(0,SC+"nw"); _d=os.getcwd(); os.chdir(SC+"nw"); import geo; os.chdir(_d)
CUTX=360.; VP=np.array([331.,265.]); V1=72e-6; LIFE=6; FAR=.75                  # film px at which the new world begins in picture 184; its heading point; its speed; so many pictures before the rest its water begins to run; FAR: it is farther away than the wall, so it goes past more slowly
A=np.load(T+"arch.npz"); AL,AR=[np.interp(yy[:,0],A["y"],A[k])[:,None].astype(np.float32) for k in("left","right")]; ARCH=cv2.imread(T+"arch.png",-1).astype(np.float32)/255; ARCH[...,:3]*=ARCH[...,3:]
GLOW=cv2.GaussianBlur(ARCH[...,:3]*(ss(.75,.98,ARCH[...,:3].min(2))[...,None]),(0,0),26)*3.2
F184=rd("ext/184.png")
def sheet(i,clean=False):
    """the ride at the turn's last pictures: sharpened middle, plain edges above and below"""
    B=cv2.resize(rd(T+f"last/{i}{'c' if clean else ''}.png"),(864,1680),interpolation=cv2.INTER_CUBIC); U=rd(T+f"up/{(100 if clean else 0)+i:03d}.png"); w=np.clip(np.minimum(np.arange(1272),1271-np.arange(1272))/10.,0,1)[:,None,None]; B[156:1428]=B[156:1428]*(1-w)+U*w; return B.clip(0,1)
cover=lambda i:at(rd(T+f"last/{i}a.png")[...,:1],xx,yy,-MX,-MT,1.,cv2.BORDER_CONSTANT,cv2.INTER_LINEAR)
MAIN,CLEAN=sheet(0),sheet(0,True); C0=cover(0); _m=lp(cv2.dilate(C0,np.ones((19,19))),3.)[...,None]; NOHIM=MAIN*(1-_m)+CLEAN*_m          # with his wave, without him
def premul(P,a): return np.dstack([P*a[...,None],a])
REAL0=premul(MAIN,C0)
REAL=[stat(MAIN,m*(C0>.97)) for m in parts(MAIN,(C0>.97).astype(np.float32))]
# ---------- him ----------
_f=cv2.imread(T+"fig/206.png",-1)[...,3].astype(np.float32)/255; _o=like(at(np.dstack([_f]*4),xx,yy,0,250,K,cv2.BORDER_CONSTANT),1.)[...,3]
def box(a): y,x=np.nonzero(a>.5); return x.min()/K-MX,y.min()/K-MT,(x.max()+1)/K-MX,(y.max()+1)/K-MT
BO,BN=box(_o),box(C0); SIG=((BN[3]-BN[1])/(BO[3]-BO[1])+(BN[2]-BN[0])/(BO[2]-BO[0]))/2; XO,XN=(BO[0]+BO[2])/2,(BN[0]+BN[2])/2
def place(n):
    """his size and where he sits: scale, x, bottom in the old drawing, bottom now"""
    q=old(n); e=ss(181,199,q); b=base(q); return 1+(SIG-1)*e, 240+(XN-240)*e, b, b+(BN[3]-BO[3]+684-684.)*e
def him2(n):
    q=old(n); f=(W+f"cam/fig/{n}.png") if n<=N0 else T+f"fig/{n}.png"; f=cv2.imread(f,-1).astype(np.float32)/255; a=f[...,3:]; F=at(np.dstack([f[...,:3]*a,a]),xx,yy,0,250,K,cv2.BORDER_CONSTANT); F=tint(like(F,ss(184,199,q)),ss(172,197,q)).clip(0,1); sg,x,b0,b1=place(n)
    return at(F,240+(xx-x)/sg,b0+(yy-b1)/sg,b=cv2.BORDER_CONSTANT).clip(0,1)
def ground2(P,F,n):
    q=old(n); sg,x,_,b=place(n); b=b+4*sg; t=np.maximum(yy-b,0); wob=2.2*np.sin(yy*.55+q*.9)*ss(0,30,t)+1.4*np.sin(yy*.23-q*.6); m=at(F,xx+wob,b-t*1.05,b=cv2.BORDER_CONSTANT); go=1-ss(195,204,n); k=.34*np.exp(-t/42)*(yy>b-1)*(1-ss(186,196,q))*go; m=cv2.GaussianBlur(m,(0,0),1.6)
    P=P*(1-m[...,3:]*k[...,None])+m[...,:3]*k[...,None]; e=np.exp(-(((xx-x)/(112*sg))**2+((yy-b+2)/(17*sg))**2)**1.2); return P*(1-(.38*e*go)[...,None])
def foam2(O,F,n):
    """the water closes round him (as comp.foam, at his new place)"""
    q=old(n); k=ss(157,165,q)*(1-ss(194,202,n))
    if k<=0: return O
    _,_,_,b0=place(n); A=F[...,3]; h=CH-1-np.argmax(A[::-1]>.5,0); has=(A>.5).any(0)&(xx[0]>90)&(xx[0]<390); i=np.flatnonzero(has); yb=np.interp(np.arange(CW),i,h[i]/K-MT); yb=np.minimum(cv2.GaussianBlur(yb[None].astype(np.float32),(0,0),sigmaX=5,sigmaY=.1)[0],yb+1.5)
    mid=(xx[0][i[0]]+xx[0][i[-1]])/2; half=(xx[0][i[-1]]-xx[0][i[0]])/2; u=(xx-mid)/half; side=(1-ss(.93,1.10,np.abs(u)))*(1-ss(34,52,b0-yb))[None]; d=yy-yb[None]; D=CU(q)*.55
    n1,n2,n3=noi(0,(xx+D)*1.7,yy*3.1+q*1.9),noi(1,(xx+D)*1.5,yy*3.+q*1.1),noi(2,(xx+D)*1.2,yy*2.+q*.7)
    dip=ss(-5.5,1.5,d+1.6*n2)*.62*side; wat=cv2.GaussianBlur(O[np.minimum(np.arange(CH)+14,CH-1)],(0,0),2.)*.75+np.array([.98,.93,.80],np.float32)*.25; inside=dip*A; o=O*(1-(inside*k)[...,None])+wat*(inside*k)[...,None]
    line=np.exp(-((d-.6-1.0*n3)/1.9)**2)*(.55+.33*n2).clip(0,1); sp=np.exp(-((d-5-2.*n3)/(5.5+1.5*n3).clip(2,9))**2)*ss(.15,1.5,n1+.55*n2)*.62; f=((line*.72+sp)*side*k).clip(0,.85)[...,None]; return o*(1-f)+np.array([1.,.985,.95],np.float32)*f
CU_=CU; CU=lambda g:CU_(int(g))
# ---------- the two places ----------
def law(y):
    """how much of the swing a row takes part in: walls and banks all of it, the water under him nothing, nearer water goes the other way"""
    t=np.clip((y-400)/240.,0,1); h=1-(3-240/375.)*t*t+(2-240/375.)*t**3; return np.where(y<=400,1.,np.where(y<640,h,-(y-640)/375.)).astype(np.float32)
LAW=law(yy)
def blurx(P,w):
    w=int(round(w*K))|1; return P if w<3 else cv2.blur(P,(w,1),borderType=cv2.BORDER_REPLICATE)
def edgeof(v,a,b):
    """beyond a the picture is drawn out softly and never reaches its edge b (no mirror image: near things look long in a tunnel anyway)"""
    return np.where(v<a,a-(a-b)*(1-np.exp(-np.maximum(a-v,0)/(a-b))),v).astype(np.float32)
def newworld(n,wave):
    """the new world in picture n: swung aside by s, a little further back as long as the ride has not begun"""
    X=xx-FAR*s(n)*LAW; Y=yy; u=max(0,N9-n); k=-1.25*u*(1-u/(2*LIFE)) if u<LIFE else -1.25*LIFE/2; D=V1*k; P=CLEAN*(1-wave[...,None])+NOHIM*wave[...,None]
    dx,dy=X-VP[0],Y-VP[1]; g=1/np.maximum(1+D*geo.z1(dx,dy),.5); X=VP[0]+dx*g; Y=VP[1]+dy*g; X=edgeof(X,-6.,-46.); far=at(P,X,edgeof(Y,-40.,-102.))
    if n>=N9: return far
    a=ss(200.2,205.6,n)*(1-ss(955,1008,Y)); a=np.maximum(a,1-ss(455,545,yy))[...,None]; q=max(n,184); B=cv2.resize(rd(T+f"near/{q}.png"),(864,1680),interpolation=cv2.INTER_CUBIC); w=np.clip((1272-np.arange(1272))/10.,0,1)[:,None,None]; B[156:1428]=B[156:1428]*(1-w)+rd(T+f"up/{q}.png")*w; x=xx-FAR*s(n)*LAW; return far*a+at(B,np.where(x<-44,-88-x,np.where(x>524,1048-x,x)),yy)*(1-a)          # near him: the film's own flowing water
def line(n): return -188+528/408.*s(n)                                # left edge of the doorway (film px); it is nearer than the world behind it, so it goes past faster
def shot(n):
    if n>=N9:
        O=sheet(n-N9); return marks(O,1.)
    sn=s(n); q=old(n); o=rd(f"ext/{min(n,206)}.png"); v=(s(n-1)-sn)*.30
    if n<N0: B=o
    else: B=at(F184,xx+(408.-sn)*LAW,yy); nr=ss(490,590,yy)[...,None]; B=B*(1-nr)+o*nr
    # where the new world is seen: through the doorway; its water comes out of it to him and spreads round him
    c=line(n)-80; mid=(AL+AR)/2+c; foot=float(np.interp(415,yy[:,0],mid[:,0])); w1=noi(2,xx*1.1+n*3,yy*1.3)*1.0+noi(1,xx*1.6,yy*1.5+n*4)*.6
    xb=np.where(yy<415,mid,foot+(XN-foot)*np.clip((yy-415)/(640-415),0,1)); soft=np.where(yy<405,2.,2+np.clip(yy-405,0,200)*.30); m1=ss(-soft,soft,xx-xb+w1*soft*.5)
    yl=440+600*max(0.,(n-184)/6.)**1.2; m1=m1*(1-ss(yl-60,yl+60,yy+w1*16)); rad=-70+520*max(0.,n-185)/18.; r=np.sqrt(((xx-XN)/1.25)**2+((yy-636)*np.where(yy>636,.62,1.))**2); m2=(1-ss(rad-75,rad+75,r+w1*18))*ss(400,470,yy); m=1-(1-m1)*(1-m2); m=np.maximum(m,ss(201,205,n))[...,None]
    wv=(1-ss(-90+430*ss(193,205,n)-70,-90+430*ss(193,205,n)+70,np.hypot(xx-XN,(yy-600)*1.1))) if n>193 else np.zeros_like(xx); E=blurx(newworld(n,wv.astype(np.float32)),v); O=B*(1-m)+E*m
    G=blurx(at(ARCH,xx-c,yy,b=cv2.BORDER_CONSTANT),v*1.25); gl=at(GLOW,xx-c,yy,b=cv2.BORDER_CONSTANT)*(1-ss(380,470,yy))[...,None]; O=O*(1-G[...,3:])+G[...,:3]; O=1-(1-O.clip(0,1))*(1-(gl*.55).clip(0,1))
    F=him2(n); e=float(ss(198.6,205.2,n)); O=ground2(O,F,n)
    if e>0: F=morph(F,REAL0,e)
    O=foam2(O*(1-F[...,3:])+F[...,:3],F,n); return marks(O,float(ss(199.5,206,n)))
def marks(O,k):
    """KLING's two marks, as the game draws them on the glass"""
    if k<=0: return O.clip(0,1)
    for name in("ai","text"):
        q=np.load(SC+f"nw/g/mark_{name}.npz"); x,y,w,h=q["box"]; a=cv2.imread(SC+f"nw/g/mark_{name}.png",0).astype(np.float32)/255*float(q["top"])*k; m=at(a,xx,yy,float(x),float(y),3.,cv2.BORDER_CONSTANT,cv2.INTER_AREA if False else cv2.INTER_LINEAR)[...,None]; O=O*(1-m)+.98*m
    return O.clip(0,1)
if __name__=="__main__":
    os.makedirs(T+"out",exist_ok=True); a,m=int(sys.argv[1]),int(sys.argv[2])
    if a==0: print("scale",round(SIG,3),"old box",np.round(BO),"new box",np.round(BN),flush=True)
    for n in [int(v) for v in sys.argv[3:]] or range(181,N1):
        if n%m==a: cv2.imwrite(T+f"out/{n}.png",(shot(n)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]); print(n,flush=True)
