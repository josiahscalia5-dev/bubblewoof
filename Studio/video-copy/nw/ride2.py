# ride2.py: second half of the ride: boost through the coins, leap, SMASH through the golden swirl, purple world (calm -> turning -> spin), round door.
exec(open("ride.py").read().split('if __name__=="__main__"')[0])
import os
STEP=None
# ---------- small helpers ----------
def rblur(P,c,a,n=6,mask=None):
    """speed blur: everything is drawn out towards the heading point c, more at the rim"""
    if a<.004: return P
    o=np.zeros_like(P)
    for i in range(n): s=1-a*(i/(n-1)); o+=cv2.remap(P,(c[0]+(xx-c[0])*s).astype(np.float32),(c[1]+(yy-c[1])*s).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    o/=n; return o if mask is None else lerp(P,o,mask)
def rblurat(P,c,a,n=10):
    o=np.zeros_like(P)
    for i in range(n): s=1+a*(i/(n-1)-.5); o+=cv2.remap(P,(c[0]+(xx-c[0])*s).astype(np.float32),(c[1]+(yy-c[1])*s).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    return o/n
def spl(k,pts):
    """smooth curve through (picture, value) points"""
    x=np.array([p[0] for p in pts],float); y=np.array([p[1] for p in pts],float)
    if k<=x[0]: return float(y[0])
    if k>=x[-1]: return float(y[-1])
    d=np.diff(y)/np.diff(x); m=np.zeros(len(x))
    for i in range(1,len(x)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    m[0],m[-1]=d[0],d[-1]; i=int(np.searchsorted(x,k)-1); h=x[i+1]-x[i]; u=(k-x[i])/h; return float((2*u**3-3*u**2+1)*y[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*y[i+1]+(u**3-u**2)*h*m[i+1])
# ---------- the coins of the film come out of the golden swirl, right up to him ----------
KD=231                                                              # boost
_nogold=nogold
@functools.lru_cache(6)
def nogold(m4):
    m=m4/4
    if m<=116: return _nogold(m4)
    P,C=film(int(round(m*1e4))); P=wipe(P,C[...,3]/255)
    if m>=131: return P
    f=316+(m-116)/15*150; w=1-smooth((yy-f+16)/16); w=np.maximum(w,smooth((np.abs(xx-250)-190)/20))     # far coins first
    return lerp(_nogold(m4),P,w[...,None])
# ---------- timeline ----------
M1=164.                                                             # last film picture of the golden swirl; from here on its walls are moved on by geometry
DISC={int(k):v for k,v in json.load(open("disc.json")).items()}; _dk=sorted(DISC)
def disc(m):
    j=np.arange(-3,4); g=np.exp(-(j/1.6)**2/2); g/=g.sum(); f=lambda i:sum(np.interp(m+a,_dk,[DISC[q][i] for q in _dk])*b for a,b in zip(j,g)); return f(0),f(1),f(2)
Rm1=disc(M1)[2]; Cg=np.array(disc(M1)[:2])                          # its size and middle there
mk=lambda k:spl(k,[(KD,139),(KD+7,147.5),(KD+13,157),(KD+17,M1)]); KZ=KD+17
RI1=222.; KI=KZ+7; KB=KI+3                                           # KI: he hits the swirl when it is 222 large; KB: it bursts
SLOW=17; KR=KB+SLOW                                                 # slow motion until KR, then the rush through the ring
Vz=(1/Rm1-1/RI1)/(KI-KZ)
def _cam():
    q=[1/Rm1]; v=[]
    for k in range(KZ,900):
        if k<KI: s=Vz
        elif k<KB: s=50e-6
        elif k<KR: s=44e-6
        else: u=k-KR; s=44e-6+(430e-6-44e-6)*float(smooth(u/9)) if u<16 else 150e-6+(430e-6-150e-6)*(1-float(smooth((u-16)/22)))
        v.append(s); q.append(q[-1]-s)
    return np.array(q)
_Q=_cam(); qg=lambda k:float(np.interp(k,np.arange(KZ,KZ+len(_Q)),_Q))      # 1/size of the opening of the steel ring; below 0: we are through
KT=next(k for k in range(KR,900) if qg(k)<=2e-4)                            # through
_t=[0.]
for k in range(KB,900): u=k-KB; _t.append(_t[-1]+(spl(u,[(0,1.),(2,.9),(5,.32),(7,.17),(SLOW-3,.17),(SLOW+3,.6),(SLOW+9,1.25),(SLOW+40,1.25)])))
tau=lambda k:float(np.interp(k,np.arange(KB,KB+len(_t)),_t)) if k>=KB else 0.
# he: size on the picture and height over the water
SH=[(KD,1.),(KD+4,.97),(KD+9,.72),(KD+15,.50),(KD+20,.40),(KI,.345),(KB,.342),(KR,.315),(KR+7,.33),(KT+2,.44),(KT+9,.72),(KT+16,.95),(KT+20,1.)]
sh=lambda k:spl(k,SH)
LH=[(KZ-2,0),(KZ+1,60),(KI-1,186),(KI,196),(KB,200),(KB+7,206),(KR,196),(KR+6,130),(KT,18),(KT+2,0)]
lift=lambda k:spl(k,LH) if k>KZ-2 else 0.
KL=KT+2                                                              # he lands
if __name__=="__main__": print("KD",KD,"KZ",KZ,"KI",KI,"KB",KB,"KR",KR,"KT",KT,"tau(KR)",round(tau(KR),1),"tau(KT)",round(tau(KT),1))
# ---------- he with the foam around him, small ----------
FOAM=np.clip(1-smooth((np.hypot((xx-238)/132,(yy-648)/62)-.55)/.45),0,1)*smooth((yy-585)/40)
def himat(P,hm,s,base_x,base_y,deg=0.,foam=1.):
    """cut-out of him (with the foam at his bottom) at size s; his bottom middle comes to base_x, base_y"""
    C=crisp(hm); a=np.maximum(C[...,3]/255,FOAM*.92*foam); C2=np.dstack([lerp(P,C[...,:3],(C[...,3:]/255))*a[...,None],a*255]); return place(C2,base_x,base_y,s,deg,mid=(238.,640.))
# ---------- water without him ----------
def water0(P,vp,mask=None,gain=.8,col=False):
    if col: F=np.dstack([tiles(P[...,i],vp) for i in range(3)])
    else: F=lowfill(P)+gain*tiles(detail(P),vp)[...,None]
    F=rblurat(F.astype(np.float32),vp,.16); return lerp(P,F,(BIG if mask is None else mask)[...,None]).astype(np.float32)
sil=lambda hm:cv2.GaussianBlur(cv2.dilate((hm[...,3]>20).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))).astype(np.float32),(0,0),2.)
VPg=np.array([239.,287.])
def dash(k):
    """k from KD to KZ: film pictures 139..164, he shoots ahead through the coins"""
    m=mk(k); P,C=film(int(round(rnd(m)*1e4))); P=water0(P,VPg,np.maximum(sil(C),0)); N,hN=near(2,k); N=water0(N,VPg); B=lerp(P,N,NEAR); return B,C,hN
# ---------- the golden swirl's walls (film picture 164) without coins ----------
def zgold(dx,dy,r):
    """distance of everything on the golden side, as 1/z units of the opening (its steel ring = r)"""
    d=np.hypot(dx,dy); w=r*(1+.35*np.maximum(d/r-1.47,0)); return np.maximum(w,np.where(np.abs(dx)<1.30*np.maximum(dy,0)+4,1.96*dy,0)),d
def _clean():
    P0=pic(int(M1)); x0,y0,r0=disc(M1)
    def al(n): x1,y1,r1=disc(n) if n<170 else DISC[170]; D=1/r1-1/r0; z,d=zgold(xx-x0,yy-y0,r0); g=np.where(d<1.47*r0,r1/r0,1/np.maximum(1+D*z,.3)); return grab(pic(n),x1+(xx-x0)*g,y1+(yy-y0)*g)
    A,B=al(170),al(166); R_=lerp(B,A,smooth((xx-402)/12)[...,None]); P=P0
    for cx,cy,R,Q_ in((61,361,46,A),(427,366,46,R_)):
        d=np.hypot(xx-cx,(yy-cy)*.92); an=(d>R+4)&(d<R+30); G=[np.polyfit(Q_[...,c][an],P0[...,c][an],1) for c in range(3)]; Q2=np.dstack([Q_[...,c]*max(.5,G[c][0])+P0[...,c][an].mean()-max(.5,G[c][0])*Q_[...,c][an].mean() for c in range(3)]); P=lerp(P,Q2,(1-smooth((d-R)/9))[...,None])
    dx,dy=xx-x0,yy-y0; T=[]
    for q in(118,-118): a=np.radians(q); ca,sa=np.cos(a),np.sin(a); T.append(grab(P0,x0+dx*ca-dy*sa,y0+dx*sa+dy*ca))                 # the swirl is round: a turned piece of it closes the two small gaps
    T=lerp(T[0],T[1],smooth((dx+40)/80)[...,None]); w=np.zeros((H,W),np.float32); d=np.hypot(dx,dy)
    for cx,cy,R in((163,339,31),(322,342,30)): w=np.maximum(w,1-smooth((np.hypot(xx-cx,yy-cy)-R)/8))
    w=w*(1-smooth((d-r0+6)/6)); out=lerp(P,T,w[...,None])
    full=lerp(out,T,(smooth((yy-(y0+.30*r0))/(.14*r0))*(1-smooth((d-r0+3)/3)))[...,None])                                       # whole round swirl (for the pieces of glass)
    return out,full
WALL,SWIRL=[a.astype(np.float32) for a in _clean()]
