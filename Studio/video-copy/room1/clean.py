# clean.py : the world without him, his trail and his wake, for every picture
import sys,os
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
import geo;G=geo.G
VP=np.array([240.,320.]);PX0,PY0,PW,PH=-48,300,576,716       # the patch: native x -48..528, y 300..1016, one pixel per video pixel
yy,xx=np.mgrid[0:PH,0:PW].astype(np.float32);xx+=PX0+.5;yy+=PY0+.5
LUM=np.array([.114,.587,.299],np.float32)
def patch(f):
    p=f'ext/{f:03d}.png'
    if not os.path.exists(p):
        import ext;save(p,ext.canvas(f))
    a=cv2.imread(p).astype(np.float32)/255
    a=cv2.GaussianBlur(a,(0,0),.5)
    return samp(a,xx,yy,K,-MX,-MT,cv2.INTER_LINEAR)
def him(f): return cv2.remap(hm(f),((xx-HX)*512/320.-.5),((yy-HY)*512/320.-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def hm(f): return cv2.imread(f'mat/{f:03d}.png',0).astype(np.float32)/255
def pull(img,w,aspect=2.5,levels=8,p=1.):
    """smooth fill: every point takes the colour of the nearest trusted places, wider sideways than up and down"""
    h0,w0=w.shape;w1=max(8,int(round(w0/aspect)));I=cv2.resize(img*w[...,None],(w1,h0),interpolation=cv2.INTER_AREA);A=cv2.resize(w,(w1,h0),interpolation=cv2.INTER_AREA)
    st=[(I,A)]
    for _ in range(levels):
        if min(I.shape[:2])<4: break
        I=cv2.pyrDown(I);A=cv2.pyrDown(A);st.append((I,A))
    I,A=st[-1];o=I/(A[...,None]+1e-4)
    for I,A in st[-2::-1]:
        o=cv2.pyrUp(o,dstsize=(I.shape[1],I.shape[0]));o=cv2.GaussianBlur(o,(0,0),1.2)
        a=(np.minimum(A*3.,1.)**p)[...,None];o=o*(1-a)+I/(A[...,None]+1e-4)*a
    return cv2.resize(o,(w0,h0),interpolation=cv2.INTER_CUBIC)
# --- the water as a flat sheet: across = angle from the trail's meeting point, down = distance (log)
NA,NR=420,380;AM=.95;R0,R1=30.,900.
aa=np.linspace(-AM,AM,NA).astype(np.float32);rr=np.exp(np.linspace(np.log(R0),np.log(R1),NR)).astype(np.float32)
def sheet_xy(f):
    ex,ey=G.apex[f];ax,ay=G.axis[f];rho=rr[:,None];l=aa[None]*rho
    return (ex+ax*rho+ay*l).astype(np.float32),(ey+ay*rho-ax*l).astype(np.float32)
def to_sheet(f,x,y):
    ex,ey=G.apex[f];ax,ay=G.axis[f];dx,dy=x-ex,y-ey;rho=np.maximum(dx*ax+dy*ay,1.);l=(dx*ay-dy*ax)/rho
    return ((l+AM)/(2*AM)*(NA-1)).astype(np.float32),((np.log(np.maximum(rho,R0*.5))-np.log(R0))/np.log(R1/R0)*(NR-1)).astype(np.float32),rho
def blur_dir(a,sa,sr): return cv2.GaussianBlur(a,(0,0),sigmaX=sa,sigmaY=sr)
KW=6.0e-4                                                   # how fast the water comes towards us (1/distance per picture)
SLOPE=.445                                                   # the slide's edge in the straight parts: sideways / distance below the far point
def sig(x): return 1/(1+np.exp(-x.clip(-30,30)))
SEAT=None
LEAN=None
def lean(f):
    global LEAN
    if LEAN is None: LEAN=np.load('lean.npy') if os.path.exists('lean.npy') else np.zeros(361)
    return float(LEAN[f])
def seat(f):                                                 # his lowest point in the picture (row), smoothed later
    global SEAT
    if SEAT is None: SEAT=np.load('seat.npy') if os.path.exists('seat.npy') else np.full((361,2),(238.,622.))
    return SEAT[f]
def lines_rel(f):                                            # pink and purple edge of the trail in the sheet (angles)
    a1,b1,a2,b2=G.L[f];ex,ey=G.apex[f];o=[]
    for a,b in((a1,b1),(a2,b2)):
        y=760.;c,_,_=to_sheet(f,a+b*(y-700),y);o.append(c/(NA-1)*2*AM-AM)
    return o
import outline
WK=np.array([(0,9,9),(140,9,9),(144,.35,.35),(158,.35,.35),(162,1.3,1.3),(172,1.3,1.3),(176,1.4,.5),(180,1.3,.35),(190,1.3,.35),(194,.9,.9),(196,.9,.9),(199,.35,1.3),(212,.35,1.3),
  (216,1.2,1.2),(222,1.2,1.2),(228,1.,1.),(232,.45,.45),(248,.45,.45),(251,.35,.35),(293,.35,.35),(297,9,9),(361,9,9)],float)
SPL=np.array([(0,0),(143,0),(146,1),(158,1),(163,.3),(172,.12),(178,.12),(212,.12),(217,.12),(228,0),(249,0),(252,1),(262,1),(268,.7),(292,.9),(297,.1),(300,0),(361,0)],float)
def spray(f): return float(np.interp(f,SPL[:,0],SPL[:,1]))   # 0 = calm water, 1 = white spray all round
DISC=np.array([(124,236,585,105,18),(125,232,592,112,34),(126,232,606,122,44),(127,234,630,128,56),(128,236,660,142,70),(129,233,698,160,92),(130,232,734,184,112),(131,232,778,218,124),(132,235,838,252,128),(133,240,905,290,124),(134,240,1010,340,130)],float)
def ride_back(f,x,y):                                         # where a place on the lying button was in picture 130
    d=np.maximum(y-320.,1.);q=1/(1/d+3.92e-4*(f-130));return 236+(x-236)*q/d,320+q
def disc(f,x=None,y=None):                                    # the big gold button lying flat under him: 1 on it
    x=xx if x is None else x;y=yy if y is None else y
    if f<125 or f>134: return np.zeros_like(x)
    if f>130: x,y=ride_back(f,x,y);return (1-ss(.97,1.05,np.hypot((x-234)/183,(y-731)/115))).astype(np.float32)
    c=[float(np.interp(f,DISC[:,0],DISC[:,i])) for i in(1,2,3,4)];return 1-ss(.97,1.06,np.hypot((x-c[0])/c[2],(y-c[1])/c[3]))
def air(f): return float(np.interp(f,(124,126,133,134.5),(0,1,1,0))) if 124<f<134.5 else 0.
def wake_on(f): return float(np.interp(f,(130.2,131.2,133.4,134.2),(1,0,0,1))) if 130<f<134.2 else 1.   # is there anything of his to take out of the water
def trail_draw(f): return float(np.interp(f,(125.4,127.2,133.3,134.2),(1,0,0,1))) if 125<f<134.2 else 1.  # in the air he draws no rainbow
def dry(f): return float(np.interp(f,(226,229,249.5,251),(1,0,0,1)))            # on the steep drop there is no spray round him, only his rainbow
def straight(f): return f<148 or f>=284
def shape(f):
    """S = where the slide is (soft), W = how far his wake reaches on it"""
    y1=yy-VP[1];u=np.abs(xx-VP[0])/np.maximum(y1,1.)
    s=.47+(1.35-.47)*(1-ss(29,36,f)) if f<=36 else SLOPE
    if straight(f): S=(1-ss(s*.985-3/np.maximum(y1,30.),s*1.0+3/np.maximum(y1,30.),u))*(y1>2)
    else: S=outline.mask(f,xx,yy)
    wk=min(s,.47);W=(1-ss(wk*.86,wk*.97,u));eL,eR=(float(np.interp(f,WK[:,0],WK[:,i])) for i in(1,2))
    if min(eL,eR)<8:
        c,r,rho=to_sheet(f,xx,yy);a=c/(NA-1)*2*AM-AM;p,q=lines_rel(f);w=q-p
        V=ss(p-(eL+.22)*w,p-eL*w,a)*(1-ss(q+eR*w,q+(eR+.22)*w,a));W=V if not straight(f) or max(eL,eR)<2 else W*V
        if not straight(f): W=W*S
    g=disc(f);S1=S;S=S*(1-g)*trail_draw(f);W=W*(1-g)*wake_on(f)
    global S0
    S0=S1*(1-g);return S,W,u,s
def down(f):                                                 # distance past his seat, along the trail
    x0,y0=seat(f);ax,ay=G.axis[f];return (xx-x0)*ax+(yy-y0)*ay
def trail_core(f):                                           # 1 on the rainbow itself
    c,r,rho=to_sheet(f,xx,yy);a=c/(NA-1)*2*AM-AM;p,q=lines_rel(f);w=q-p
    d=down(f);return ss(p-.75*w,p-.42*w,a)*(1-ss(q+.42*w,q+.75*w,a))*ss(-26,-6,d)*(1-disc(f))*(wake_on(f) if f!=134 else 1.),a,rho
def bare(O,allow,sel=.05):
    """how much each place is plain water: dark compared with what is around it"""
    L=cv2.GaussianBlur(O@LUM,(0,0),2.);big=np.where(allow>.5,L,9.).astype(np.float32)
    m=cv2.erode(big,np.ones((25,61),np.uint8));ok=(m<5).astype(np.float32);m=np.where(m<5,m,0)
    ref=cv2.GaussianBlur(m,(0,0),14)/(cv2.GaussianBlur(ok,(0,0),14)+1e-4)
    return np.exp(-(np.maximum(L-ref-.015,0)/sel)**2)*allow
def detail(f,O,A):
    """glints and streaks of the real water in this picture, without the rainbow's colours"""
    sx,sy=sheet_xy(f);L=O@LUM;hid=(A>.02).astype(np.float32)
    mx,my=sx-PX0-.5,sy-PY0-.5
    l=cv2.remap(L,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);h=cv2.remap(hid,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=1.)
    ok=(cv2.GaussianBlur(h,(0,0),2)<.05).astype(np.float32)
    n=blur_dir(l*ok,2.6,11);d=blur_dir(ok,2.6,11)+1e-4
    return ((l-n/d)*ok).clip(-.10,.45),ok
DC={}
def det(f):
    f=min(max(f,0),360)
    if f not in DC:
        if len(DC)>40: DC.pop(next(iter(DC)))
        q=f'det/{f:03d}.npy'
        if os.path.exists(q): DC[f]=tuple(np.load(q).astype(np.float32))
        else:
            DC[f]=detail(f,patch(f),him(f));np.save(q[:-4]+f'.{os.getpid()}.npy',np.stack(DC[f]).astype(np.float16));os.replace(q[:-4]+f'.{os.getpid()}.npy',q)
    return DC[f]
OFF=50.                                                      # from the trail's meeting point back to the far point
def flow_detail(f):
    """the same glints carried on underneath him: they come out from under him a few pictures later"""
    out=np.zeros((NR,NA),np.float32);wt=np.zeros((NR,NA),np.float32);col=np.arange(NA,dtype=np.float32)[None].repeat(NR,0)
    rs=float(np.hypot(*(np.array(seat(f))-G.apex[f])))+16;d=rr+OFF
    need=np.maximum((1/d-1/(rs+OFF))/KW,0)                     # pictures until this row is out from under him
    for n in range(0,26):
        w=np.maximum(1-np.abs(need+.5-n),0) if n else (need<=0)*1.+ (need>0)*np.maximum(1-(need+.5),0)
        if w.max()<=0: continue
        g=f+n if f+n<=360 else 720-f-n
        D,ok=det(g);q=1/np.maximum(1/d-KW*n,1/2000.)-OFF
        ri=(np.log(np.maximum(q,R0*.6))-np.log(R0))/np.log(R1/R0)*(NR-1);m=ri.astype(np.float32)[:,None].repeat(NA,1)
        a=cv2.remap(D,col,m,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);b=cv2.remap(ok,col,m,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        w=(w[:,None]*b).astype(np.float32);out+=a*w;wt+=w
    c=np.maximum(wt,.6);return cv2.GaussianBlur(out/c,(0,0),sigmaX=1.2,sigmaY=3.)*(ss(35,120,d)*(.35+.65*ss(.55,1.02,d/(rs+OFF))))[:,None].astype(np.float32)*((need>0)[:,None]) + (out/c)*((need<=0)[:,None])
def clean(f):
    O=patch(f);A=him(f);S,W,u,s=shape(f);T,a,rho=trail_core(f);sy=seat(f)[1];sxx=seat(f)[0]
    Ag=cv2.dilate((A>.06).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
    ph=lean(f);cx_,cy_=xx-sxx+18*np.sin(-ph),yy-sy+18*np.cos(ph);near=1-ss(.85,1.2,np.hypot((cx_*np.cos(ph)+cy_*np.sin(ph))/140.,(cy_*np.cos(ph)-cx_*np.sin(ph))/66.))
    near=near*(1-air(f))*(1-disc(f))*dry(f)
    M=np.maximum(np.maximum(cv2.GaussianBlur(Ag,(0,0),2.5),T),np.maximum(near,W*ss(-60,-12,down(f))))
    # 1. plain water
    allow=(S0>.98)*(1-Ag)*(1-T)*(yy<1012);w=bare(O,(allow>.9).astype(np.float32),.05+.2*spray(f))
    base=pull(O,w)
    # 2. its glints
    D=flow_detail(f);cx,cy,_=to_sheet(f,xx,yy);d=cv2.remap(D,cx,cy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    P=base+d[...,None]*np.array([1.,.97,.88],np.float32)
    # 3. the slide's rim and what is beside it: carried along the direction of travel across the short gap
    if f>30:
        B=rim(f,O,M,u) if straight(f) else pull(O,((1-M)**2*(1-S)**2).astype(np.float32),aspect=1.3)
        P=P*S0[...,None]+B*(1-S0[...,None])
    # 4. outside him and his rainbow the wake only ever adds light, so nothing dark can travel with it
    free=((1-cv2.GaussianBlur(Ag,(0,0),2.5))*(1-T))[...,None];P=P*(1-free)+np.minimum(P,O)*free
    return O,A,P.clip(0,1),M.clip(0,1)
def rim(f,O,M,u):
    r=np.hypot(xx-VP[0],yy-VP[1]);out=np.zeros_like(O);tot=np.zeros(r.shape,np.float32)
    for k in(.80,.86,.92,1.08,1.16,1.25,1.35):                 # nearest visible places on the same line from the far point
        X=VP[0]+(xx-VP[0])*k-PX0-.5;Y=VP[1]+(yy-VP[1])*k-PY0-.5;X=X.astype(np.float32);Y=Y.astype(np.float32)
        g=cv2.remap(1-M,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);g=(g**2*np.exp(-abs(np.log(k))*14)).astype(np.float32)
        out+=cv2.remap(O,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*g[...,None];tot+=g
    good=ss(.0,.05,tot)[...,None];return out/(tot[...,None]+1e-5)*good+pull(O,(1-M)**2)*(1-good)
# --- the game's own way of putting the layers together, for looking at the result here
Y2,X2=np.mgrid[0:1120,0:576].astype(np.float32);X2+=-48+.5;Y2+=-104+.5
def full(a): b=np.zeros((1120,576)+a.shape[2:],np.float32);b[PY0+104:PY0+104+PH]=a;return b
def at_(img,X,Y,mode=cv2.BORDER_CONSTANT): return cv2.remap(img,(X+48-.5).astype(np.float32),(Y+104-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=mode)
def layers(f,parts=None):
    O=cv2.imread(f'ext/{f:03d}.png').astype(np.float32)/255;O=samp(cv2.GaussianBlur(O,(0,0),.5),X2,Y2,K,-MX,-MT,cv2.INTER_LINEAR)
    _,A,P,M=parts or clean(f);P,M,A=full(P),full(M),full(A);W=O*(1-M[...,None])+P*M[...,None]
    x0,y0=seat(f);ax,ay=G.axis[f];d=(X2-x0)*ax+(Y2-y0)*ay;body=(A<=.004)
    at=(1-((O+.02)/(W+.02)).min(-1)).clip(0,1);T=(O-W*(1-at[...,None])).clip(0,1)
    dom=ss(-46,-22,d);A2=np.where(body,0,np.maximum(A,at*dom));dom=dom*body;T=T*dom[...,None];at=at*dom
    return O,W,A2,T,at,d
def compose(f,ox=0.,oy=0.,parts=None,cam=.34,L=None):
    O,W,A,T,at,d=L or layers(f,parts);ph=lean(f);sx,sy=np.cos(ph),np.sin(ph);ux,uy=np.sin(ph),-np.cos(ph)
    y1=Y2-320;q=np.minimum(np.maximum(y1,.9*np.hypot(X2-240,y1))/303,1.75);c=cam*ox*sx
    wx=X2+c*q;o=at_(W,wx,Y2,cv2.BORDER_REPLICATE)
    x0,y0=seat(f);ax,ay=G.axis[f];dd=(wx-x0)*ax+(Y2-y0)*ay;k=ox*(1+np.maximum(dd-36,0)/303)
    X=wx-k*sx;Y=Y2-k*sy                                      # where this place of the trail was in the video
    ex,ey=G.apex[f];lam=np.ones_like(X)                      # past the picture's side the rainbow carries on along itself
    lam=np.where(X>524,(524-ex)/np.maximum(X-ex,1),np.where(X<-44,(-44-ex)/np.minimum(X-ex,-1),1.));lam=np.minimum(lam,np.where(Y>1010,(1010-ey)/np.maximum(Y-ey,1),1.));X,Y=ex+(X-ex)*lam,ey+(Y-ey)*lam
    S=full(shape(f)[0]);cl=at_(cv2.GaussianBlur(S,(0,0),3),wx,Y2)
    if f<=30: cl=cl*0+1
    cl=np.maximum(cl,trail_draw(f)*(1-ss(.9,1.25,np.hypot((wx-ox*sx-x0)/140,(Y2-ox*sy-y0+18)/66))))
    a=at_(at,X,Y)*cl;o=o*(1-a[...,None])+at_(T,X,Y)*cl[...,None]
    hx,hy=wx-ox*sx-oy*ux,Y2-ox*sy-oy*uy
    a=at_(A,hx,hy);H=np.minimum((O-W*(1-A[...,None])).clip(0,1),np.maximum(A,ss(-46,-22,d))[...,None])*(A>.004)[...,None];o=o*(1-a[...,None])+at_(H,hx,hy)
    return o.clip(0,1),W
