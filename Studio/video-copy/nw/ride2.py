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
tau=lambda k:.75+float(np.interp(k,np.arange(KB,KB+len(_t)),_t)) if k>=KB else float(np.interp(k,[KI,KI+1,KB],[0,.18,.75]))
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
def tilesc(D,vp,y0=706,lo=112,hi=372):
    """like tiles(), with all colours: his trail on the water goes on into the distance"""
    a,b=y0-vp[1],H-3-vp[1]; s=b/a; dy=np.maximum(yy-vp[1],8); u=np.log(dy/a)/np.log(s); th0=(lo-vp[0])/b; TH=(hi-vp[0])/b-th0; th=((xx-vp[0])/dy-th0)/TH; o=0; n=0
    for ou in(0,.5):
        f=(u+ou)%1; d2=a*s**f; wu=(1-np.abs(2*f-1))**2; g=np.abs((th+.13*ou*2)%2-1); o=o+grab(D,vp[0]+(th0+TH*np.clip(g,0,1))*d2,vp[1]+d2)*wu[...,None]; n=n+wu
    return o/n[...,None]
def water0(P,vp,mask=None,gain=.8,col=False):
    if col: F=tilesc(P,vp)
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
# ---------- the purple world seen from any distance (film picture 189 = place 0; D<0: from further back) ----------
VP3=np.array([193.2,300.1]); N3=189; A3=(.255,-.018); RIV3=1.75; ZG3=240.       # the steel ring is 240 large at place 0
def zpur(dx,dy): b=dx*A3[0]+dy*A3[1]; c=1-A3[0]**2-A3[1]**2; return np.maximum((-b+np.sqrt(b*b+c*(dx*dx+dy*dy)))/c,1.),RIV3*dy
SRC3=[None]
def src3():
    if SRC3[0] is None: SRC3[0]=water0(pic(N3),VP3,col=True)
    return SRC3[0]
def bank(dx,dy,z,P):
    """1 = river and foam (stand still), 0 = wall (turns)"""
    ph=np.degrees(np.arctan2(dy/z-A3[1],dx/z-A3[0])); up=np.abs(ph-90); foam=smooth((P.min(2)-108)/46); return np.maximum(1-smooth((up-50)/7),(1-smooth((up-73)/7))*foam)
def srcbank():
    if len(SRC3)<2: P=src3(); dx,dy=xx-VP3[0],yy-VP3[1]; zw,_=zpur(dx,dy); SRC3.append(cv2.GaussianBlur(bank(dx,dy,zw,cv2.GaussianBlur(P,(0,0),2)).astype(np.float32),(0,0),2.5))
    return SRC3[1]
def W3(D,c,A=0.,P=None):
    """D further on than film picture 189, the drum turned by A (radians, minus = over the top to the left)"""
    own=P is None; P=src3() if own else P; dx,dy=xx-c[0],yy-c[1]; zw,zr=zpur(dx,dy); g=1/np.maximum(1+D*np.maximum(zw,zr),.24); sx,sy=VP3[0]+dx*g,VP3[1]+dy*g; B=grab(P,sx,sy)
    if abs(A)<1e-4 or not own: return B
    z0=zw/np.maximum(1+D*zw,.24); ph=np.arctan2(dy/zw-A3[1],dx/zw-A3[0])-A; ph=(ph+np.pi/2)%(2*np.pi)-np.pi/2; lo,hi=np.radians(12),np.radians(168); f1=np.where(ph>lo,2*lo-ph,ph); f2=np.where(ph<hi,2*hi-ph,ph); w=smooth((np.degrees(ph)-80)/20)
    look=lambda f:grab(P,VP3[0]+z0*(np.cos(f)+A3[0]),VP3[1]+z0*(np.sin(f)+A3[1])); f1=np.where(ph>hi,ph,f1); f2=np.where(ph<lo,ph,f2); R=lerp(look(f1),look(f2),w[...,None])
    m=cv2.remap(srcbank(),sx.astype(np.float32),sy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return lerp(R,B,np.maximum(m,smooth((zr/zw-1)/.06))[...,None])
Dp=lambda k:1/ZG3-qg(k)
IN3=1/235.; GL1=.0108; LS=.0100-IN3                                   # first ring of light; way from one ring to the next
KG=[next(k for k in range(KR,900) if Dp(k)>=GL1+i*LS) for i in range(3)]        # pictures at which he goes through the three rings of light
K4=KG[2]                                                             # behind the third ring the film's own spinning drum begins
_rate=[0.]
for k in range(KR,K4+400): _rate.append(_rate[-1]+np.radians(spl(k,[(KT+6,0.),(KG[0]+4,.35),(KG[0]+20,1.3),(KG[1],3.0),(KG[1]+18,5.0),(K4,6.6),(K4+60,6.6)])) if k>KT+6 else 0.)
turnA=lambda k:-float(np.interp(k,np.arange(KR,KR+len(_rate)),_rate))
if __name__=="__main__": print("rings of light",KG)
# the film's spin: pictures 206.. slowly inside the third ring, then on, two times round again, then the round door
def _spin():
    n=[]; x=206.
    for k in range(KG[1],K4+400): n.append(x); x+=spl(k,[(KG[1],.35),(K4-8,.65),(K4+4,1.),(K4+30,1.)])
    return n
_ns=_spin(); LOOPS=[(239,224),(238,222),(239,224)]; F4=8
def film4(k):
    """which film pictures (with weights) in the spinning world and at the round door"""
    x=_ns[min(k-KG[1],len(_ns)-1)]
    for a,b in LOOPS:
        if x<=a-F4: return [(x,1.)]
        if x<a: w=float(smooth((x-a+F4)/F4)); return [(x,1-w),(x-(a-b),w)]
        x-=a-b
    return [(min(x,360.),1.)]
KEND=next(k for k in range(K4,K4+399) if film4(k)[0][0]>=360)
if __name__=="__main__": print("film picture at the third ring",round(_ns[K4-KG[1]],1),"last picture",KEND,"=",round((KEND+1)/30,1),"s")
def ringlight(P,z,q,A,ph,s):
    """a ring of golden and violet light on the drum's wall"""
    if s<=0 or q<=9e-4: return P
    L=np.log(np.maximum(z,1)*q); b=np.clip(.5+.75*np.cos(ph-A*1.35+.9),0,1)[...,None]; w=.62+.38*np.cos(3*(ph-A*1.8))*np.cos(5*ph+1.); a=(np.exp(-(L/.016)**2)*.95+.40*np.exp(-np.abs(L+.045)/.020)*w)[...,None]; h=np.exp(-np.abs(L)/.13)[...,None]; gold,vio=np.array([95,195,255],np.float32),np.array([255,120,190],np.float32); return screen(P,s*(a*(gold*b+vio*(1-b)+30)+.40*h*(np.array([30,120,235],np.float32)*b+np.array([235,60,150],np.float32)*(1-b))))
def purplewalls(k,c):
    """walls, far river, rings of light. No him"""
    D=Dp(k); A=turnA(k); dx,dy=xx-c[0],yy-c[1]; zw,zr=zpur(dx,dy); z=np.maximum(zw,zr); ph=np.arctan2(dy/zw-A3[1],dx/zw-A3[0]); on=float(smooth((k-KR-5)/9))
    if on<=0: return W3(D,c)
    i=0
    while i<3 and D-i*LS>=(GL1 if i==0 else GL1)-1.05e-3: i+=1
    def stretch(i):
        if i<3: return W3(D-(0 if i==0 else (GL1-IN3)+(i-1)*LS),c,A)
        o=[(water0(between_n(pic,rnd(x)),VP3,col=True),w) for x,w in film4(max(k,KG[1]))]; F=o[0][0] if len(o)==1 else lerp(o[0][0],o[1][0],o[1][1]); return W3(min(0.,D-(GL1+2*LS)+1/255.),c,0.,F)
    if i>=3: return stretch(3)
    P=stretch(i); q=GL1+i*LS-D; N=stretch(i+1)
    if i==0 and on>=1: q2=q+LS; N2=stretch(2); m=smooth((-np.log(z*q2))/.03); N=ringlight(lerp(N,N2,m[...,None]),zw,q2,A,ph,.8*float(smooth((k-KT-6)/14)))
    elif i==1: q2=q+LS; N2=stretch(3); m=smooth((-np.log(z*q2))/.03)*float(smooth((k-KG[0]-4)/12)); N=ringlight(lerp(N,N2,m[...,None]),zw,q2,A,ph,.8)
    m=smooth((-np.log(z*q))/.03)*on; P=lerp(P,N,m[...,None]); return ringlight(P,zw,q,A,ph,on)
# ---------- golden side with the steel ring at size r ----------
WALLW=water0(WALL,VPg)
def goldside(r,c,full=False):
    x0,y0,r0=disc(M1); dx,dy=xx-c[0],yy-c[1]; z,d=zgold(dx,dy,r); D=1/r0-1/r; riv=(np.abs(dx)<1.30*np.maximum(dy,0)+4)&(1.96*dy>r); g=np.where((d<1.47*r)&~riv,r0/r,1/np.maximum(1+D*z,.12)); return grab(WALLW,x0+dx*g,y0+dy*g),d
def tintp(P,w):
    """the light changes from gold to the violet of the next world"""
    if w<=0: return P
    g=P.mean(2,keepdims=True); return lerp(P,np.clip(g*np.array([1.16,.70,.98],np.float32)+np.array([20,0,12],np.float32),0,255)*.72+P*.12,w)
# ---------- pieces of golden glass ----------
FOC=600.; TS_=3.; _x0,_y0,_r0=disc(M1); TEXN=int(2*1.03*_r0*TS_)
_M=np.float32([[1/TS_,0,_x0-1.03*_r0],[0,1/TS_,_y0-1.03*_r0]]); TEX=cv2.warpAffine(SWIRL,_M,(TEXN,TEXN),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); TEX=np.clip(TEX+.9*(TEX-cv2.GaussianBlur(TEX,(0,0),3.2)),0,255).astype(np.uint8); U2T=lambda p:(np.asarray(p)+1.03)*_r0*TS_      # place on the swirl (radius 1) -> place in TEX
def _pieces():
    """glass really breaks like this: long cracks from the middle to the rim, short crooked ones across"""
    rs=np.random.RandomState(21); NS=30; RR=np.array([.0,.085,.20,.36,.56,.79,1.]); gap=np.diff(RR); d=rs.uniform(.55,1.55,NS); th=np.cumsum(d)/d.sum()*2*np.pi; V=[]
    for j,q in enumerate(RR):
        if j in(0,6): rr=np.full(NS,q); tt=th.copy()
        else: rr=q+rs.uniform(-.42,.42,NS)*min(gap[j-1],gap[j]); tt=th+rs.uniform(-.07,.07,NS)*min(1,.35/q+.3)
        V.append(np.stack([rr*np.cos(tt),rr*np.sin(tt)],1))
    o=[]; v=lambda j,i:V[j][i%NS]; ang=lambda i:th[i%NS]+(2*np.pi if i>=NS else 0)
    for i in range(0,NS,3): o.append([np.zeros(2),v(1,i),v(1,i+1),v(1,i+2),v(1,i+3)])
    for i in range(0,NS,2): o+= [[v(1,i),v(2,i),v(2,i+1),v(1,i+1)],[v(1,i+1),v(2,i+1),v(2,i+2),v(1,i+2)]] if rs.rand()<.5 else [[v(1,i),v(2,i),v(2,i+1),v(2,i+2),v(1,i+2),v(1,i+1)]]
    done=set()
    for j in(2,3,4,5):
        for i in range(NS):
            if(j,i) in done: continue
            a,b,c,e=v(j,i),v(j+1,i),v(j+1,i+1),v(j,i+1); u=rs.rand()
            if j<5 and j<4 and u<.24 and (j+1,i) not in done: done.add((j+1,i)); f,h=v(j+2,i),v(j+2,i+1); o+= [[a,b,f],[a,f,h,c,e]] if rs.rand()<.55 else [[a,b,f,h,c,e]]                 # long sliver over two rings
            elif j==5:
                am=(ang(i)+ang(i+1))/2+rs.uniform(-.05,.05); m=np.array([np.cos(am),np.sin(am)]); n=lerp(a,e,rs.uniform(.25,.75))
                o+= [[a,b,m,n],[n,m,c,e]] if u<.45 else [[a,b,m],[a,m,c,e]] if u<.75 else [[a,b,m,c,e]]
            elif u<.62: o+= [[a,b,c],[a,c,e]] if rs.rand()<.5 else [[a,b,e],[b,c,e]]
            elif u<.80: p=(a+b+c+e)/4+rs.normal(0,.02,2); o+= [[a,b,p],[b,c,p],[c,e,p],[e,a,p]] if j>2 else [[a,b,c,e]]
            else: o.append([a,b,c,e])
    P=[]
    for p in o:
        p=np.array(p); c=p.mean(0); q=np.hypot(*c)
        if c[1]>.82: continue
        ax=rs.normal(0,1,3); ax[2]*=.35; ax/=np.linalg.norm(ax); u=c/max(q,.02) if q>.03 else np.array([np.cos(len(P)*2.4),np.sin(len(P)*2.4)]); tg=np.array([u[1],-u[0]]); low=c[1]>.26; fr=rs.rand()<(.85 if low else .60)
        sp_=.030+.062*(1-q)**1.2+rs.uniform(0,.034); vel=u*sp_+tg*(.012+rs.normal(0,.012)); vz=-(.020+.085*rs.rand()**1.3)*(1.15-.5*q)*(1.9 if low else 1) if fr else (.02+.10*rs.rand())
        P.append(dict(p=p-c,c=c,v=np.array([vel[0],vel[1],vz]),ax=ax,w=rs.uniform(.05,.24)*(1.35-.6*q),t0=1.7*q+rs.uniform(0,.4),th=.022,tex=True,l=rs.uniform(.86,1.1),fl=.40+rs.uniform(-.05,.09)))
    for i in range(380):                                               # little splinters
        q=rs.rand()**.6; a=rs.uniform(0,2*np.pi); c=np.array([np.cos(a),np.sin(a)])*q
        if c[1]>.5: continue
        n=3 if rs.rand()<.75 else 4; an=np.sort(rs.uniform(0,2*np.pi,n)); sz=rs.uniform(.009,.036); p=np.stack([np.cos(an),np.sin(an)*rs.uniform(.35,1)],1)*sz; ax=rs.normal(0,1,3); ax/=np.linalg.norm(ax); u=c/max(q,.02); fr=rs.rand()<.62
        P.append(dict(p=p,c=c,v=np.array([*(u*(.028+.15*rs.rand()**1.6)+rs.normal(0,.016,2)),-(.02+.17*rs.rand()**1.4) if fr else .02+.16*rs.rand()]),ax=ax,w=rs.uniform(.12,.6),t0=1.5*q+rs.uniform(0,1.),th=.004,tex=False,l=rs.uniform(.8,1.15),fl=.44,col=np.array([(70,190,255),(120,220,255),(190,240,255),(40,150,250)][rs.randint(4)],float)))
    return P
PIECES=_pieces()
def rotm(ax,a): x,y,z=ax; c,s=np.cos(a),np.sin(a); C=1-c; return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
LGT=np.array([-.45,-.70,-.55]); LGT/=np.linalg.norm(LGT); HLF=LGT+np.array([0,0,-1.]); HLF/=np.linalg.norm(HLF)
SS=2
def glass(tq,c,qh,k,flare=None,ex=.30):
    """all pieces at picture k (tq gives time after the burst and 1/size of the ring). Three layers (behind him, between him and the ring, on our side), ready multiplied"""
    L=[np.zeros((H*SS,W*SS,4),np.float32) for _ in range(3)]; items=[]; tq3=[tq(k-ex),tq(k),tq(k+ex)] if ex>0 else [tq(k)]*3; blur=ex>0
    def where(s,t,q):
        a=max(0.,t-s["t0"]); y=s["c"][1]+s["v"][1]*a+.0011*a*a; y=y if a==0 else y+(min(y,s["fl"])-y)*min(1,a/2.5); return np.array([s["c"][0]+s["v"][0]*a,y,FOC*q+s["v"][2]*a]),a
    for s in PIECES: pos,a=where(s,*tq3[1]); items.append((pos[2],pos,a,s))
    items.sort(key=lambda e:-e[0]); f=lambda X:np.stack([(c[0]+X[:,0]*FOC/X[:,2]),(c[1]+X[:,1]*FOC/X[:,2])],1)*SS
    for Z,pos,a,s in items:
        if Z<.42 or (a==0 and not s["tex"]): continue
        n_=1
        if blur:
            pa,aa=where(s,*tq3[0]); pb,ab=where(s,*tq3[2])
            if min(pa[2],pb[2])<.25: continue
            mv=np.hypot(*((pb[:2]/pb[2]-pa[:2]/pa[2])*FOC*SS))+abs(1/pb[2]-1/pa[2])*FOC*SS*np.abs(s["p"]).max()+abs(ab-aa)*s["w"]*np.abs(s["p"]).max()*FOC/Z*SS; n_=int(np.clip(np.ceil(mv/7),1,18))
        big=np.abs(s["p"]).max()*FOC/Z*SS
        if pos[0]*FOC/Z*SS+c[0]*SS<-2*big or pos[0]*FOC/Z*SS+c[0]*SS>W*SS+2*big or pos[1]*FOC/Z*SS+c[1]*SS<-2*big or pos[1]*FOC/Z*SS+c[1]*SS>H*SS+2*big: continue
        k_=0 if (s["v"][2]>0 and Z>FOC*qh) else 1 if s["v"][2]>0 else 2; fade=float(np.clip((Z-.42)/.45,0,1)); states=[]
        for i in range(n_):
            u=0 if n_==1 else (i/(n_-1)-.5)*2; t_,q_=(tq3[1] if n_==1 else [tq3[1][m]+(tq3[2][m]-tq3[1][m])*u if u>0 else tq3[1][m]+(tq3[1][m]-tq3[0][m])*u for m in(0,1)]); p_,a_=where(s,t_,q_); R=rotm(s["ax"],s["w"]*a_); P3=np.c_[s["p"],np.zeros(len(s["p"]))]@R.T+p_
            if P3[:,2].min()<.2: continue
            n=R[:,2]; side=1. if n[2]>0 else -1.; states.append((R,P3,n,side,p_,f(P3),f(P3+n*s["th"]*side)))
        if not states: continue
        A_=np.concatenate([np.concatenate([x[5],x[6]]) for x in states]); x0,y0=np.floor(A_.min(0)).astype(int)-2; x1,y1=np.ceil(A_.max(0)).astype(int)+3; x0,y0,x1,y1=max(0,x0),max(0,y0),min(W*SS,x1),min(H*SS,y1)
        if x1-x0<2 or y1-y0<2: continue
        w,h=x1-x0,y1-y0; o=np.array([x0,y0]); fp=lambda X:np.round((X-o)*8).astype(np.int32); acc=np.zeros((h,w,4),np.float32) if len(states)>1 else None
        for R,P3,n,side,p_,F,Bk in states:
            face=abs(n[2]); nn=n*(-side); spec=max(0.,float(nn@HLF))**26; m=np.zeros((h,w),np.uint8); o4=np.zeros((h,w,4),np.float32)
            if s["tex"]:
                hull=cv2.convexHull(np.concatenate([fp(F),fp(Bk)])); cv2.fillConvexPoly(m,hull,255,cv2.LINE_8,3); e=(m>0).astype(np.float32)[...,None]; edge=np.array([120,215,255.])*(.60+.5*abs(float(n@LGT))); o4=e*np.array([*np.clip(edge,0,255),255.],np.float32)
                m[:]=0; cv2.fillPoly(m,[fp(F)],255,cv2.LINE_8,3); q4=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*np.abs(s["p"]).max()*1.05; X4=np.c_[q4,np.zeros(4)]@R.T+p_
                if X4[:,2].min()<.10: continue
                M=cv2.getPerspectiveTransform(np.float32(U2T(q4+s["c"])),np.float32(f(X4)-o)); T=cv2.warpPerspective(TEX,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
                br=lerp(1.,s["l"]*(.44+.62*face),min(1,a/1.2)); T=T*np.array([br**2.0,br**1.3,br**.75],np.float32) if br<1 else T*br; T=T+(255-T)*min(.9,spec*1.1)
                if a>0: X=np.linspace(0,1,w,dtype=np.float32)[None]; Y=np.linspace(0,1,h,dtype=np.float32)[:,None]; g=np.clip(1-np.abs((X*.8+Y*.6)-((a*.05+s["l"]*3)%1.6))/.16,0,1)*.34*face; T=T+(255-T)*g[...,None]             # light runs over the glass
                gl=.80 if a>0 else 1.; gl=lerp(1.,gl,min(1,a/1.5)); e=(m>0).astype(np.float32)[...,None]; o4=o4*(1-e)+e*np.dstack([np.clip(T,0,255)*gl,np.full((h,w),255.*gl,np.float32)])
                if a>0: m[:]=0; cv2.polylines(m,[fp(F)],True,255,1 if max(w,h)<150 else 2 if max(w,h)<420 else 3,cv2.LINE_AA,3); e=(m/255.*.9).astype(np.float32)[...,None]; o4=o4*(1-e)+e*np.array([215,248,255,255.],np.float32)
            else:
                cv2.fillPoly(m,[fp(F)],255,cv2.LINE_8,3); br=min(1.1,.45+.75*face); e=(m>0).astype(np.float32)[...,None]; C_=np.clip(s["col"]*np.array([br**1.8,br**1.2,br**.7])*s["l"]+255*spec*1.2,0,255); o4=e*np.array([*C_,255.],np.float32)
            if acc is None: acc=o4
            else: acc+=o4/len(states)
        acc*=fade; layer=L[k_][y0:y1,x0:x1]; layer[:]=layer*(1-acc[...,3:]/255)+acc
        if flare is not None and spec>(.55 if s["tex"] else .8): flare.append(((F.mean(0))/SS,spec*fade*(1 if s["tex"] else .7),max(w,h)/SS if s["tex"] else 12))
    return [cv2.resize(l,(W,H),interpolation=cv2.INTER_AREA) for l in L]
# ---------- cracks: they run from the middle to the rim before it bursts ----------
def _cracks():
    E={}
    for s in PIECES:
        if not s["tex"]: continue
        q=s["p"]+s["c"]
        for a,b in zip(q,np.roll(q,-1,0)):
            key=tuple(sorted([tuple(np.round(a,3)),tuple(np.round(b,3))])); E[key]=(a,b)
    return [e for e in E.values() if min(np.hypot(*e[0]),np.hypot(*e[1]))<.985]
CRACKS=_cracks()
_cr=np.random.RandomState(4).rand(len(CRACKS))
def cracks(P,r,c,rho,s,m,vis=1.):
    if s<=0 or rho<=0: return P
    A=np.zeros((H*3,W*3),np.uint8)
    for (a,b),z_ in zip(CRACKS,_cr):
        da,db=np.hypot(*a),np.hypot(*b); rad=abs(db-da)>.6*np.hypot(*(b-a))
        if db<da: a,b,da,db=b,a,db,da
        if da>rho or (not rad and (z_>vis or da>rho-.12)): continue
        if db>rho: b=a+(b-a)*(rho-da)/max(db-da,1e-3) if db-da>.02 else b
        m_=(a+b)/2+np.array([-(b-a)[1],(b-a)[0]])*(z_-.5)*.16; pt=np.array([[(c[0]+v[0]*r)*24,(c[1]+v[1]*r)*24] for v in(a,m_,b)]).round().astype(np.int32); cv2.polylines(A,[pt],False,255 if rad else 205,3 if da<.3 else 2 if (da<.6 and rad) else 1,cv2.LINE_AA,3)
    L=cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255*m; g=np.clip(cv2.GaussianBlur(L,(0,0),3.4)*2.6,0,1)*m; P=P*(1-.42*g[...,None]*s)+np.array([240,70,190],np.float32)*(.42*g[...,None]*s); return screen(P,np.clip(L*1.55,0,1)[...,None]*np.array([255,240,255],np.float32)*s)
# ---------- light that streams out of the hole ----------
def rays(L,c,ln=.90,n=26):
    """L = bright picture (small size): every light spot is drawn out away from c"""
    h,w=L.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype(np.float32); cx,cy=c[0]*w/W,c[1]*h/H; o=np.zeros_like(L); tw=0
    for i in range(n): s=1-ln*i/n; v=(1-i/n)**1.5; o+=cv2.remap(L,(cx+(X-cx)*s).astype(np.float32),(cy+(Y-cy)*s).astype(np.float32),cv2.INTER_LINEAR)*v; tw+=v
    return o/tw
def shake(P,k):
    a=0.
    if k>=KI: a=9*np.exp(-(k-KI)/3.2)
    if KD<=k<KI: a=2.6*float(smooth((k-KD)/3)*(1-smooth((k-KD-4)/14)))+1.2
    if k>=KL: a=max(a,4*np.exp(-(k-KL)/3.))
    if a<.25: return P
    x,y=a*np.sin(k*2.9+.4),a*np.cos(k*3.7+1.); return cv2.warpAffine(P,np.float32([[1.02,0,x-W*.01],[0,1.02,y-H*.01]]) if a>1.5 else np.float32([[1,0,x],[0,1,y]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
# ---------- he, always from the film ----------
K3=KR+2                                                              # from here on the purple world's near water runs
SEG3=[(187,203),(286,308),(188,203),(287,308)]
def near3(k):
    q=play(max(0.,(k-K3))*RATE,SEG3); q=[(rnd(x),w) for x,w in q]; Ps=[between_n(pic,x) for x,_ in q]; Hs=[film(int(round(x*1e4)))[1] for x,_ in q]
    if len(q)==1: return Ps[0],Hs[0]
    w=q[1][1]; C=blendhim(Hs[0],Hs[1],w,w); return between(Ps[0],Ps[1],w),np.dstack([C[...,:3]*255/np.maximum(C[...,3:],1),C[...,3]])
unpre=lambda C:np.dstack([C[...,:3]*255/np.maximum(C[...,3:],1),C[...,3]])
def himpic(k):
    """film picture with him and his cut-out for the time he flies"""
    if k>=KB+6: return near3(k)
    a=mk(k) if k<=KZ else min(168.,M1+.35*(k-KZ)); A=film(int(round(rnd(a)*1e4)))
    if k<KD+13:
        N,hN=near(2,k); w=float(smooth((k-KD-5)/8)); 
        if w<=0: return N,hN
        return lerp(N,A[0],w),unpre(blendhim(hN,A[1],w,w))
    if k<=KB: return A
    B=near3(k); w=float(smooth((k-KB)/6)); return lerp(A[0],B[0],w),unpre(blendhim(A[1],B[1],w,w))
def nearblue(k):
    """blue near water without him while he is ahead: film pictures 139..169, then again"""
    N,_=near(2,k); w=float(smooth((k-KD)/6)); u=(mk(k) if k<=KZ else M1+1.35*(k-KZ))-139
    if w>0: q=play(u,[(139,169),(150,169)]); q=[(rnd(x),v) for x,v in q]; Ps=[between_n(pic,x) for x,_ in q]; F=Ps[0] if len(q)==1 else between(Ps[0],Ps[1],q[1][1]); N=lerp(N,F,w)
    return water0(N,VPg)
def nearpink(k,s):
    return water0(near3(k)[0],VP3,col=True)
turn=lambda k:-7*float(smooth((k-KZ)/7))+13*float(smooth((k-KI)/(KR-KI)))-6*float(smooth((k-KR-2)/14)) if k>KZ else -3*np.sin(np.clip((k-KD)/17,0,1)*np.pi)
def head(k): w=float(smooth((k-KR+4)/(KT-KR+22))); return VPg+(VP3-VPg)*w
def hepos(k,c):
    s=sh(k); x=c[0]+(238-c[0])*s if k>=KZ else VPg[0]+(238-VPg[0])*s; y0=287+13*float(smooth((k-KR)/20)); y=y0+(640-y0)*s-lift(k)*s; p=path(k); return x+p[0]*s,y+p[1]*s,s
S2=Sparks()
for i in range(230):                                                 # golden sparks of the burst (time runs like the pieces)
    a=_r.uniform(0,2*np.pi); v=6+40*_r.rand()**1.7; S2.add(.5+_r.uniform(0,1.2),239+np.cos(a)*8,287+np.sin(a)*8,np.cos(a)*v,np.sin(a)*v,_r.uniform(5,17),_r.choice([13,19,27,39,55],p=[.2,.3,.28,.17,.05]),[GOLD,(170,240,255),WH,(235,170,255)][_r.randint(4)],-np.cos(a)*v*.035,-np.sin(a)*v*.035+.35,_r.uniform(0,6))
for k in range(KD,KZ+3):                                               # golden and white drops behind him while he shoots ahead
    x,y,s=hepos(k,VPg)
    for i in range(9): SP.add(k,x+_r.normal(0,46)*s,y-10*s+_r.normal(0,8)*s,_r.normal(0,4.5),_r.uniform(-5,3),_r.uniform(7,15),_r.choice([9,13,19,27]),[WH,WH,GOLD,(255,235,170)][_r.randint(4)],_r.normal(0,.15),.75,_r.uniform(0,6))
for i in range(60): a=_r.uniform(np.pi*1.05,np.pi*1.95); v=_r.uniform(3,13); x,y,s=hepos(KZ-1,VPg); SP.add(KZ-1+_r.randint(0,2),x+_r.normal(0,14),y,np.cos(a)*v,np.sin(a)*v,_r.uniform(9,18),_r.choice([9,13,19,27]),[WH,WH,(255,235,170)][_r.randint(3)],0,.9,_r.uniform(0,6))
for i in range(120): a=_r.uniform(np.pi*1.0,np.pi*2.0); v=_r.uniform(4,19); x,y,s=hepos(KL,head(KL)); SP.add(KL+_r.randint(0,3),x+_r.normal(0,34),y,np.cos(a)*v,np.sin(a)*v,_r.uniform(12,26),_r.choice([9,13,19,27,39]),[WH,(245,205,255),GOLD,(210,170,255)][_r.randint(4)],0,.85,_r.uniform(0,6))
for i in range(26): a=i/26*2*np.pi; v=_r.uniform(7,11); SP.add(KD+_r.randint(0,2),238+np.cos(a)*60,560+np.sin(a)*50,np.cos(a)*v,np.sin(a)*v,_r.uniform(9,16),_r.choice([19,27,39]),[GOLD,(170,240,255),WH][_r.randint(3)],0,.1,_r.uniform(0,6))
def rim(C,s,col):
    a=C[...,3:]/255; e=np.clip(cv2.GaussianBlur(a[...,0],(0,0),4),0,1); edge=(a[...,0]*(1-e)*2.4)[...,None]; return np.dstack([screen(C[...,:3],s*edge*np.array(col,np.float32)*a),C[...,3:]])
def flashat(P,x,y,r,s,col=(200,240,255)):
    if s<=0: return P
    d=np.hypot(xx-x,yy-y)/r; a=np.exp(-(d*1.6)**2)+.45*np.exp(-d*1.5); th=np.arctan2(yy-y,xx-x); a=a+.55*np.exp(-d*1.1)*(np.abs(np.cos(th*3+.5))**14+np.abs(np.cos(th*4+1.9))**22); return screen(P,s*a[...,None]*np.array(col,np.float32))
def purple(k,c,s): return lerp(purplewalls(k,c),nearpink(k,s),NEAR)
def frame2(k):
    """k from KD on, until the steel ring is behind us"""
    c=head(k); hP,hC=himpic(k); hx,hy,hs=hepos(k,c)
    if k<KZ:
        m=mk(k); P,C=film(int(round(rnd(m)*1e4))); w=float(smooth((k-KD)/6)); w0=float(smooth((k-KD+1)/5)); N0_=near(2,k)[0]; P=lerp(P,water0(P,VPg,np.maximum(sil(C),0) if w<1 else np.maximum(sil(C),BIG)),w0) if k>KD+4 else water0(P,VPg,sil(C)); N=nearblue(k); N=lerp(N0_,N,w0) if w0<1 else N; P=steer(lerp(P,N,NEAR),k); P=rblur(P,VPg,.045*float(smooth((k-KD)/7))); P=streaks(P,k,VPg,.5+.45*float(smooth((k-KD)/6)))
        if k<KD+11: s=float(smooth((k-KD+1.2)/3.6))*np.exp(-max(0,k-KD-2)/3.); P=flashat(P,238,470,190,.85*s,(120,215,255))
        he=himat(hP,hC,hs,hx,hy,turn(k)+path(k)[2]); return SP.draw(shake(over(P,rim(he,.55*float(smooth((k-KD-4)/8)),(110,215,255))),k),k)
    q=qg(k); r=1/max(q,2.5e-4); G,d=goldside(r,c); dy=yy-c[1]; t=tau(k); near_=NEAR if k<KB else NEAR
    inside=np.clip(r-d+.5,0,1)*(1-smooth((1.96*dy/r-1)/.05)); G=lerp(G,nearblue(k),near_)
    if k<KI:                                                          # he leaps at the swirl
        P=rblur(G,c,.045,mask=smooth((d/r-.9)/.3)[...,None]); P=streaks(P,k,c,.95)
        for (cx,cy,R),ph in zip(((61,361,46),(163,339,29),(322,342,29),(427,366,46)),(3,1,2,5)): P=spin(P,k,cx,cy,R,ph,r,c)
        he=rim(himat(hP,hC,hs,hx,hy,turn(k),foam=1-float(smooth((k-KZ)/4))),.75,(110,215,255)); return SP.draw(shake(over(P,he),k),k)
    B=purple(k,c,hs); tw=float(smooth((k-KB)/9)); far=float(smooth((k-KR)/6)); wa=smooth((1.96*dy/r-1)/.10)*smooth((dy/np.maximum(np.abs(xx-c[0]),1)-.72)/.12); G=lerp(tintp(G,.80*tw),tintp(G,.30*tw),wa[...,None]); G=rblur(G,c,.10*far)
    TQ=lambda x:(tau(x),qg(x))
    if k<KB:                                                          # hit: the cracks run, violet light shines through
        i=k-KI; L=glass(TQ,c,1.,k,ex=0); P=lerp(G,B,inside[...,None])
        for l in L: P=over(P,l*inside[...,None])
        P=cracks(P,r,c,[.40,.80,1.05][i],1.,inside,[.25,.55,.8][i]); P=flashat(P,hx,hy-118*hs,[105,125,120][i],[1.,.85,.62][i],(215,238,255)); he=rim(himat(hP,hC,hs,hx,hy,turn(k),foam=0),1.,(255,235,255)); P=over(P,he); P=S2.draw(P,t); return SP.draw(shake(P,k),k)
    qh=1/(700*hs); fl=[]; Ls=glass(TQ,c,qh,k,fl); free=float(smooth((t-.8)/1.6)); B=rblur(B,c,.12*far*(1-float(smooth((k-KT-4)/10))))
    L_=(cv2.GaussianBlur(G.mean(2),(0,0),2)-cv2.GaussianBlur(G.mean(2),(0,0),18))/255; NZ=noise((xx-c[0])/r*7,(yy-c[1])/r*9,k*.35); lz=np.log(np.maximum(1.96*dy,1)/r)+.05*NZ+.22*L_; riv=smooth((lz+.035)/.07); inside=np.clip(r-d+.5,0,1)*(1-riv); m=inside[...,None]; P=lerp(G,B,m)
    if q>2.6e-4: e=(np.exp(-(lz/.035)**2)+.35*np.exp(-np.abs(lz)/.12))*(1-smooth((d/r-.98)/.08))*(dy>4); P=screen(P,(.80*e)[...,None]*np.array([240,215,255],np.float32))
    P=over(P,Ls[0]*m); ref=float(smooth((k-KB+1)/5)*(1-smooth((k-KR-6)/8))); y0_=c[1]+r/1.96
    if ref>0:
        full=over(over(P,Ls[1]*m),Ls[2]*lerp(m,np.float32(1.),free)); M_=grab(full,xx+3.5*noise(xx*.05,yy*.09,k*.4),np.maximum(y0_-(yy-y0_)*.80,0)); M_=cv2.GaussianBlur(M_,(0,0),2.2,sigmaY=9); wr=ref*.52*np.exp(-np.maximum(yy-y0_,0)/190)*smooth((yy-y0_-2)/16)*smooth((1.30*dy-np.abs(xx-c[0]))/30); P=lerp(P,np.maximum(P*.55+M_*.62,P*.8),wr[...,None])
    vis=np.clip(1-(Ls[1][...,3]+Ls[2][...,3])/255,0,1); hole=lerp(B,Ls[0][...,:3],Ls[0][...,3:]/255)*m*vis[...,None]; sm=cv2.resize(np.clip(hole-70,0,255),(W//4,H//4),interpolation=cv2.INTER_AREA); R_=cv2.resize(rays(sm,c),(W,H),interpolation=cv2.INTER_LINEAR); rs_=2.3*np.exp(-((k-KB-3)/11.)**2) if k>KB+3 else 2.3
    tintr=np.array([1.15,.80,1.10],np.float32); P=screen(P,R_*tintr*rs_*.6); P=flashat(P,c[0],c[1],170,.6*np.exp(-(k-KB)/1.5),(255,215,255)) if k<KB+6 else P; he=rim(himat(hP,hC,hs,hx,hy,turn(k),foam=float(smooth((k-KL+1)/3))),.85*(1-float(smooth((k-KT-2)/12))),(255,205,255)); P=over(P,he)
    P=over(P,Ls[1]*m); P=over(P,Ls[2]*lerp(m,np.float32(1.),free)); P=screen(P,R_*tintr*rs_*.55*(1-.75*np.exp(-(k-KB)/3.)*np.exp(-((xx-hx)**2+(yy-hy+118*hs)**2)/(90*hs)**2/2))[...,None])
    for (x,y),sp_,sz in fl: P=addstar(P,x,y,min(79,max(19,sz*1.1)),sp_)
    if k<KB+6: P=wave(P,c,40+95*(t-.6),1-(k-KB)/6)
    P=S2.draw(P,t); 
    if k>=KR: P=streaks(P,k,c,.95*far*(1-.6*float(smooth((k-KT-4)/14))))
    return SP.draw(shake(P,k),k)
def addstar(P,x,y,n,s):
    n=min(STARS,key=lambda q:abs(q-n)); S_=STARS[n]; x0,y0=int(round(x))-n//2,int(round(y))-n//2; xa,xb,ya,yb=max(0,x0),min(W,x0+n),max(0,y0),min(H,y0+n)
    if xa<xb and ya<yb: P[ya:yb,xa:xb]=screen(P[ya:yb,xa:xb],S_[ya-y0:yb-y0,xa-x0:xb-x0,None]*255*s)
    return P
def wave(P,c,R,s):
    """pressure wave: a ring that bends the picture a little"""
    if s<=0: return P
    dx,dy=xx-c[0],yy-c[1]; d=np.hypot(dx,dy)+1; a=np.exp(-((d-R)/24)**2); g=1-a*13*s/d; return screen(grab(P,c[0]+dx*g,c[1]+dy*g),(a*.28*s)[...,None]*np.array([255,225,255],np.float32))
def spin(P,k,cx,cy,R,ph,r,c):
    """the film's four flying coins as turning coins of the game"""
    x0,y0,r0=disc(M1); D=1/r0-1/r; z=float(zgold(np.float32([cx-x0]),np.float32([min(cy-y0,0)]),r0)[0][0]); g=1/max(1-D*z*1.15,.25); x,y,s=c[0]+(cx-x0)*g,c[1]+(cy-y0)*g,R*g/43
    S_=COIN_[int((k*.5+ph)%14)]; n=max(5,int(112*s)); T=cv2.resize(S_,(n,n),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); x0,y0=int(x-n/2),int(y-n/2); xa,xb,ya,yb=max(0,x0),min(W,x0+n),max(0,y0),min(H,y0+n)
    if xa<xb and ya<yb: P=P.copy(); Q_=T[ya-y0:yb-y0,xa-x0:xb-x0]; P[ya:yb,xa:xb]=P[ya:yb,xa:xb]*(1-Q_[...,3:]/255)+Q_[...,:3]
    return P

# ---------- purple world: he swims again ----------
_path1=path
def path(k):
    if k<KT+18: e=1-float(smooth((k-KD)/9)); return tuple(v*e for v in _path1(k)) if k>=KD else _path1(k)
    f=lambda u:np.interp(u,[0,KT+20,KG[0]+6,KG[0]+26,KG[1]+8,KG[1]+30,K4+14,K4+38,K4+62,K4+84,900],[0,0,24,-32,34,-30,26,-22,14,0,0]); j=np.arange(-14,15); g=np.exp(-(j/6.)**2/2); g/=g.sum(); x=sum(f(k+a)*b for a,b in zip(j,g)); v=sum((f(k+a+1)-f(k+a-1))/2*b for a,b in zip(j,g)); e=float(smooth((k-KT-18)/10)*(1-smooth((k-KEND+45)/30))); return x*e,3.2*np.sin(k*2*np.pi/22)*e,float(np.clip(v*2.6,-9,9))*e
COINS3=[]
def take3(kc,h=0):
    COINS3.append((kc,h)); x=path(kc)[0]
    for i in range(16): th=_r.uniform(0,2*np.pi); v=_r.uniform(2,8); SP.add(kc+_r.randint(0,2),238+x+np.cos(th)*24,520-h+np.sin(th)*22,np.cos(th)*v,np.sin(th)*v-1.8,_r.uniform(9,20),_r.choice([13,19,27,39]),[GOLD,(170,240,255),WH][_r.randint(3)],0,.22,_r.uniform(0,6))
for kc in(KG[0]+12,KG[0]+24,KG[1]+10,KG[1]+22): take3(kc)
def coins3(P,k,c):
    for kc,h in COINS3:
        if not(0<kc-k<46): continue
        f=1/(1+(Dp(kc)-Dp(k))*560); x=c[0]+(238+path(kc)[0]-c[0])*f; y=c[1]+(545-h-c[1])*f; s=1.28*f; a=min(1,(46-(kc-k))/10)
        if s<.05: continue
        S_=COIN_[int((k*.55+kc*.21)%14)]; n=max(5,int(112*s)); T=cv2.resize(S_,(n,n),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)*a; x0,y0=int(x-n/2),int(y-n/2); xa,xb,ya,yb=max(0,x0),min(W,x0+n),max(0,y0),min(H,y0+n)
        if xa<xb and ya<yb: Q_=T[ya-y0:yb-y0,xa-x0:xb-x0]; P[ya:yb,xa:xb]=P[ya:yb,xa:xb]*(1-Q_[...,3:]/255)+Q_[...,:3]
    return P
KP=next(k for k in range(KT,900) if sh(k)>=.999 and qg(k)<0)           # he is back at his place
def filmhim(k):
    q=[(rnd(x),w) for x,w in film4(k)]; Ps=[between_n(pic,x) for x,_ in q]; return Ps[0] if len(q)==1 else between(Ps[0],Ps[1],q[1][1])
def frame3(k):
    """k from KP on"""
    c=head(k); w4=float(smooth((k-K4+9)/9))
    if k>=K4:                                                       # the film's own spin and round door, he steers in it
        P=steer(filmhim(k),k); P=streaks(P,k,VP3,.55*(1-float(smooth((k-KEND+70)/30)))); return SP.draw(P,k)
    P=purplewalls(k,c); N,hm=near3(k); wn=float(smooth((k-KP)/9)); N=lerp(water0(N,VP3,col=True),N,wn) if wn<1 else N
    if w4>0: N4=filmhim(k); q=film4(k); h4=film(int(round(rnd(q[0][0])*1e4)))[1]; C=blendhim(crisp(hm),crisp(h4),w4,w4); N=between(N,N4,w4)
    else: C=pre(crisp(hm))
    P=lerp(P,N,NEAR); far=float(1-smooth((k-KT-10)/14)); P=rblur(P,c,.045*far+.018); P=streaks(steer(P,k),k,c,.62); P=coins3(P.copy(),k,c); P=over(P,np.clip(steer(C,k),0,255)); return SP.draw(shake(P,k),k)
_frame2=frame2
def frame2(k): return _frame2(k) if k<KP else frame3(k)
if __name__=="__main__": print("he is back at his place",KP)
