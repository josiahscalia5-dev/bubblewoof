# ride.py: the whole ride in one video, 30 pictures a second. The blue world comes to him as a ring of light. Everything on the picture comes from the owner's film.
exec(open("magic.py").read())
FPS=30
# ---------- way through the worlds (1/size of the ring of bulbs, see geo.py) ----------
N0=20; Q20=float(Qf(N0)); IN=1/300.                                   # World 1's walls come from film picture 20; the next stretch begins when a ring is 300 large
GA=Q20; OB=GA-IN                                                    # ring A; where the second stretch of World 1 begins
V1,V2x=72e-6,92e-6                                                  # speed per picture in World 1 and in the blue world
TC=int(round((2*OB+.0017)/V1))                                         # picture at which the ring of light is 300 large = the blue world's own pictures begin
GC=.0096; OC2=GC-IN                                                 # ring C in the blue world; where the second stretch of the blue world begins
RW=lambda k:300*np.exp(.078*(k-TC)); TS=TC-int(np.log(300/24)/.078)      # size of the ring of light; it starts at TS far away
sp=lambda k:V1+(V2x-V1)*float(smooth((k-TC+10)/25))
XX=np.concatenate([[0],np.cumsum([sp(k) for k in range(0,900)])]); X=lambda k:float(np.interp(k,np.arange(len(XX)),XX))
X2=lambda k:X(k)-X(TC)                                              # way inside the blue world
cen=lambda k:VP1+(VP2-VP1)*smooth((k-TC+42)/38)                       # heading point
# ---------- World 1 ----------
@functools.lru_cache(4)
def src1(him=True):
    P=nohim(nocoin(N0),VP1,low=rainbow()); return wide(P)
def ring1(q,c): x,y,r=opening(N0); k=Q20/q; return c[0]+(x-VP1[0])*k,c[1]+(y-VP1[1])*k,r*k
def depth1(q,c):
    """how far away everything is in World 1 (size a ring would have there), with its own ring at 1/size q"""
    ox,oy,r=ring1(q,c); dx,dy=xx-c[0],yy-c[1]; zw,zr=z_wall(dx,dy),z_river(dx,dy); d=np.hypot(xx-ox,yy-oy); band=(d>=r)&(d<r*1.285)&(zr<1/q); return np.maximum(np.where(band,1/q,np.maximum(zw,zr)),1.),d,r,zr
def W1(D,c):
    """World 1 without him, D further on than film picture 20 (D<0: seen from further back)"""
    q=Q20-D
    if q<=1.02e-3: q=1.02e-3; D=Q20-q
    z,d,r,zr=depth1(q,c); dx,dy=xx-c[0],yy-c[1]; g=1/np.maximum(1+D*z,.28); sx,sy=VP1[0]+dx*g,VP1[1]+dy*g; x0,y0,r0=opening(N0); m=(d<r)&(zr<1/q); R=np.hypot(sx-x0,sy-y0); k=np.where(m&(R>r0*.985),r0*.985/np.maximum(R,1),1); sx,sy=x0+(sx-x0)*k,y0+(sy-y0)*k; return grab(src1(),np.clip(sx+EXT,0,W+2*EXT-1),sy)
# ---------- the blue world ----------
D2m=lambda D:float(np.interp(D,V2(mm),mm))
CPOLY=np.zeros((H,W),np.uint8); cv2.fillPoly(CPOLY,[np.array([(196,445),(196,335),(300,296),(420,280),(420,335),(320,420)])],1)
@functools.lru_cache(6)
def nogold(m4):
    """blue world, film picture m4/4, without him and without the row of coins: the water from a little further left takes their place"""
    P,C=film(int(round(m4*2500))); P=wipe(P,C[...,3]/255)
    if m4/4>139: return P
    b,g,r=P[...,0],P[...,1],P[...,2]; G=((r>b+18)&(g>b)&(r>84)&(CPOLY>0)).astype(np.uint8); G=cv2.morphologyEx(G,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); G=cv2.dilate(G,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    if not G.any(): return P
    G=cv2.GaussianBlur(G.astype(np.float32),(0,0),1.6); z=np.maximum(yy-VP2[1],6); s=.42*z+10; a,b2=grab(P,xx-s,yy+s*.10),grab(P,xx+s,yy-s*.16); la=(a[...,2]>a[...,0]+10)[...,None]; lb=(b2[...,2]>b2[...,0]+10)[...,None]; F=np.where(la&~lb,b2,np.where(lb&~la,a,(a+b2)/2)); return lerp(P,F.astype(np.float32),np.clip(G*1.25,0,1)[...,None])
def W2(D,c,last=123):
    """the blue world without him, D further on than film picture 78"""
    m=min(max(78.,D2m(D)),float(last)); m=round(m*4)/4; P=nogold(int(round(m*4))); e=D-float(V2(m)); dx,dy=xx-c[0],yy-c[1]
    if abs(e)<2e-6 and abs(c[0]-VP2[0])<.05: return P
    z=z1(dx,dy); g=1/np.maximum(1+e*z,.28); return grab(wide(P,max(1.,16*float(smooth(-e/4e-4)))),np.clip(VP2[0]+dx*g+EXT,0,W+2*EXT-1),VP2[1]+dy*g)
# ---------- the ring of bulbs by itself (for the blue world), unrolled once: angle x distance; water jets and socks in front of it are taken out ----------
NA,NR=1440,64; RI,RO=.985,1.30
def _ring():
    n=56; P=pic(n); x,y,r=opening(n); a=np.radians(np.arange(NA)*.25-270)[None]; q=(RI+(RO-RI)*np.arange(NR)/(NR-1))[:,None]*r; I=cv2.remap(P,(x+np.cos(a)*q).astype(np.float32),(y+np.sin(a)*q).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); s=80
    lo,hi=int((-196+270)*4),int((16+270)*4); J=I.copy()
    for i in range(NA):
        cand=[j for j in(i-2*s,i-s,i,i+s,i+2*s) if lo<=j<hi]
        if len(cand)<3: cand=[lo+s+(i-lo)%s,lo+2*s+(i-lo)%s,lo+3*s+(i-lo)%s]
        J[:,i]=np.median(I[:,cand],axis=1)
    return J
RING=_ring()
def ringpic(q,c):
    """ring of bulbs at 1/size q in the blue world: picture and cover"""
    x0,y0,r0=opening(56); k=Qf(56)/q; ox,oy,r=c[0]+(x0-VP1[0])*k,c[1]+(y0-VP1[1])*k,r0*k; dx,dy=xx-ox,yy-oy; d=np.hypot(dx,dy); a=(np.degrees(np.arctan2(dy,dx))+270)%360*4; v=(d/r-RI)/(RO-RI)*(NR-1); R=cv2.remap(np.concatenate([RING,RING[:,:4]],1),a.astype(np.float32),np.clip(v,0,NR-1).astype(np.float32),cv2.INTER_LINEAR)
    b,g,rr=R[...,0],R[...,1],R[...,2]; warm=np.maximum(smooth((rr-b-6)/40),smooth((np.minimum(rr,g)-196)/36)); T=np.dstack([b*.90+8,g*.84+4,rr*.62]); R=lerp(T,R,warm[...,None]); cov=np.clip(d-r+.5,0,1)*np.clip(r*1.285-d+.5,0,1)*smooth((1/q-z_river(xx-c[0],yy-c[1]))/ (.03/q)); return R,cov,np.clip(r-d+.5,0,1),(ox,oy,r)
def blueworld(D,c):
    """blue world with ring C in it and, inside the ring, the next stretch of the blue world"""
    q=GC-D
    if q<=1.05e-3: return W2(D-OC2,c,168)
    P=W2(D,c); R,cov,ins,o=ringpic(q,c); nxt=W2(D-OC2,c,168); zr=z_river(xx-c[0],yy-c[1]); zw=z_wall(xx-c[0],yy-c[1]); riv=smooth((zr-zw)/ (.06*np.maximum(zw,1))); beyond=1-smooth((np.log(np.maximum(zr,1)*q)+.05)/.10); m=lerp(ins,beyond,riv); P=lerp(P,nxt,m[...,None])
    sh=np.exp(-((np.hypot(xx-o[0],yy-o[1])-o[2]*1.31)/(o[2]*.05))**2)*(1-riv)*.35; P=P*(1-sh[...,None]); return lerp(P,R,(cov*(1-riv))[...,None])
# ---------- the water near him and he himself: always the film's own pictures, a little faster than in the film ----------
RATE=1.25
def play(u,segs,F=6):
    """which film pictures (with weights) after u film pictures of this list of pieces; the last piece list repeats"""
    s=0.; i=0; n=len(segs)
    while True:
        a,b=segs[min(i,n-1) if i<n else 1+(i-1)%(n-1)]; L=b-a
        if u<s+L-F:
            x=a+u-s
            if i>0 and u-s<F: pa,pb=segs[i-1 if i-1<n else 1+(i-2)%(n-1)]; w=float(smooth((u-s)/F)); return [(pb-F+u-s,1-w),(x,w)]
            return [(x,1.)]
        s+=L-F; i+=1
K2=TC-9; S2=84; SEG1=[(0,42),(8,42)]; SEG2=[(S2,138),(148,163),(100,138)]
rnd=lambda x:round(x*4)/4
def between_n(f,x): a=int(np.floor(x+1e-6)); w=x-a; return f(a) if w<.01 else between(f(a),f(a+1),w)
def blue(P):
    """the last rainbow traces and golden reflections in the blue world's water turn blue as well"""
    if not hasattr(blue,"t"):
        a=np.concatenate([pic(n)[560:840].reshape(-1,3)[(cutmask(n)[560:840]<.01).ravel()] for n in(126,130,134,138)]); L=a.mean(1); e=np.arange(0,257,8); blue.t=np.array([np.interp(np.arange(256),e[:-1]+4,[a[(L>=e[i])&(L<e[i+1]),c].mean() if ((L>=e[i])&(L<e[i+1])).sum()>30 else np.nan for i in range(32)]) for c in range(3)]).T; 
        for c in range(3): t=blue.t[:,c]; ok=~np.isnan(t); blue.t[:,c]=np.interp(np.arange(256),np.flatnonzero(ok),t[ok])
    L=P.mean(2); T=np.dstack([np.interp(L,np.arange(256),blue.t[:,c]) for c in range(3)]); w=smooth((np.abs(P-T).max(2)-22)/30); return lerp(P,T,cv2.GaussianBlur(w,(0,0),2.)[...,None])
def near(which,k):
    q=play(k*RATE,SEG1) if which==1 else play(max(0,k-K2)*RATE,SEG2); q=[(rnd(x),w) for x,w in q]; f=nocoin if which==1 else (lambda n:blue(pic(n))); Ps=[between_n(f,x) for x,_ in q]; Hs=[film(int(round(x*1e4)))[1] for x,_ in q]
    if len(q)==1: return Ps[0],Hs[0]
    w=q[1][1]; C=blendhim(Hs[0],Hs[1],w,w); return between(Ps[0],Ps[1],w),np.dstack([C[...,:3]*255/np.maximum(C[...,3:],1),C[...,3]])
NEAR=(smooth((yy-398)/84)).astype(np.float32)[...,None]
# ---------- light ----------
def star(n):
    r=np.arange(n)-(n-1)/2; x,y=np.meshgrid(r,r); s=n/2; d=np.hypot(x,y)/s; a=np.exp(-(d/.10)**2)+.55*np.exp(-(d/.28)**2)*.6+.9*np.exp(-np.abs(x)/s/.035-np.abs(y)/s/.30)+.9*np.exp(-np.abs(y)/s/.035-np.abs(x)/s/.30); return (np.clip(a,0,1)*np.clip((1-d)/.25,0,1)).astype(np.float32)
STARS={n:star(n) for n in(9,13,19,27,39,55,79)}
class Sparks:
    """little lights: born at a time and place, fly, twinkle, go out"""
    def __init__(s): s.p=[]
    def add(s,t0,x,y,vx,vy,life,size,col,ax=0.,ay=0.,tw=0.): s.p.append((t0,x,y,vx,vy,life,size,col,ax,ay,tw))
    def draw(s,P,k,layer=None):
        A=np.zeros((H,W,3),np.float32); any_=False
        for t0,x,y,vx,vy,life,size,col,ax,ay,tw in s.p:
            a=k-t0
            if a<0 or a>=life: continue
            u=a/life; X_=x+vx*a+ax*a*a/2; Y_=y+vy*a+ay*a*a/2; b=min(1,a/2+.35)*(1-u)**.8*(.72+.28*np.sin(a*1.9+tw)); n=min(STARS,key=lambda q:abs(q-size*(1-.35*u))); S_=STARS[n]; x0,y0=int(round(X_))-n//2,int(round(Y_))-n//2; xa,xb,ya,yb=max(0,x0),min(W,x0+n),max(0,y0),min(H,y0+n)
            if xa<xb and ya<yb: A[ya:yb,xa:xb]+=S_[ya-y0:yb-y0,xa-x0:xb-x0,None]*np.array(col,np.float32)*b; any_=True
        return screen(P,A) if any_ else P
def lightline(P,z,rw,core,halo,s=1.,wc=.030,wh=.16):
    """the ring of light itself: a bright line where the walls and the water are exactly rw away, with a soft glow"""
    L=np.log(np.maximum(z,1)/rw); a=np.exp(-(L/wc)**2)*1.0+.55*np.exp(-np.abs(L)/(wc*2.2)); b=np.exp(-np.abs(L)/wh); return screen(P,s*(a[...,None]*np.array(core,np.float32)+.50*b[...,None]*np.array(halo,np.float32)))
SP=Sparks(); _r=np.random.RandomState(5)
def contour(rw,c,th):
    """a point of the ring of light in the direction th: on the wall or on the water"""
    ca,sa=np.cos(th),np.sin(th); zw=float(z_wall(np.float32(ca*100),np.float32(sa*100)))/100; zr=float(z_river(ca*100,sa*100))/100; d=rw/max(zw,zr,1e-3); return c[0]+ca*d,c[1]+sa*d
CY,WH,GOLD,PINK=(255,225,120),(255,255,250),(120,215,255),(235,170,255)
for k in range(TS+4,TC+22):                                           # sparkles that the ring of light throws off
    rw=RW(k); c=cen(k)
    for i in range(int(3+min(9,rw/60))):
        th=_r.uniform(0,2*np.pi); x,y=contour(rw,c,th); 
        if -30<x<W+30 and -30<y<H+30: s=rw*.05*_r.uniform(.5,1.5); dx,dy=x-c[0],y-c[1]; d=np.hypot(dx,dy)+1; SP.add(k,x+_r.normal(0,3),y+_r.normal(0,3),dx/d*s,dy/d*s,_r.uniform(8,20),float(np.clip(rw*.10*_r.uniform(.6,1.5),9,60)),[CY,WH,WH,PINK][_r.randint(4)],dx/d*s*.06,dy/d*s*.06+.12,_r.uniform(0,6))
KH=int(round(TC+np.log(560/300)/.078))                                  # the ring of light reaches him
for i in range(95):
    th=_r.uniform(0,2*np.pi); v=_r.uniform(2.5,12); SP.add(KH+_r.randint(-2,4),238+np.cos(th)*_r.uniform(40,100),520+np.sin(th)*_r.uniform(50,120),np.cos(th)*v,np.sin(th)*v-2.2,_r.uniform(12,30),_r.choice([13,19,27,39,55],p=[.25,.3,.25,.15,.05]),[CY,WH,GOLD,PINK][_r.randint(4)],0,.28,_r.uniform(0,6))
STREAK=[(_r.uniform(0,2*np.pi),_r.uniform(0,40),_r.uniform(.8,1.4),_r.randint(3)) for _ in range(46)]
def streaks(P,k,c,s):
    """drops that rush past: they make the speed visible"""
    if s<=.02: return P
    A=np.zeros((H,W,3),np.uint8)
    for th,ph,v,i in STREAK:
        u=((k*v+ph)%40)/40; r0=50*np.exp(2.75*u); r1=r0*1.075; ca,sa=np.cos(th),np.sin(th); f=min(1,u*2.2); col=[(255,240,215),(255,255,255),(255,225,170)][i]; cv2.line(A,(int((c[0]+ca*r0)*8),int((c[1]+sa*r0)*8)),(int((c[0]+ca*r1)*8),int((c[1]+sa*r1)*8)),[q*f for q in col],1 if u<.72 else 2,cv2.LINE_AA,3)
    return screen(P,cv2.GaussianBlur(A.astype(np.float32),(0,0),.8)*s)
COIN_=[cv2.imread(f"coin/{i:02d}.png",cv2.IMREAD_UNCHANGED).astype(np.float32) for i in range(1,15)]; COIN_=[np.dstack([c[...,:3]*c[...,3:]/255,c[...,3]]) for c in COIN_]
COINS=[]                                                            # (picture at which he takes it, height)
def coins(P,k,c):
    """gold coins on his way: they come nearer with the river, turn, and he takes them"""
    for kc,h in COINS:
        if not(0<kc-k<75): continue
        way=X(kc)-X(k) if kc<900 else 9; z=1/(1/560.+way*1.0); f=z/560; x=c[0]+(238+path(kc)[0]-c[0])*f; y=c[1]+(545-h-c[1])*f; s=1.28*f; a=min(1,(75-(kc-k))/14)
        if s<.05: continue
        S_=COIN_[int((k*.55+kc*.21)%14)]; n=max(5,int(112*s)); T=cv2.resize(S_,(n,n),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); x0,y0=x-n/2,y-n/2; M=np.float32([[1,0,x0-int(np.floor(x0))],[0,1,y0-int(np.floor(y0))]]); T=cv2.warpAffine(T,M,(n+1,n+1)); x0,y0=int(np.floor(x0)),int(np.floor(y0)); xa,xb,ya,yb=max(0,x0),min(W,x0+n+1),max(0,y0),min(H,y0+n+1)
        if xa<xb and ya<yb: Q_=T[ya-y0:yb-y0,xa-x0:xb-x0]*a; P[ya:yb,xa:xb]=P[ya:yb,xa:xb]*(1-Q_[...,3:]/255)+Q_[...,:3]
    return P
def take(kc,h):
    """a coin on his way, with the golden sparkle when he takes it"""
    COINS.append((kc,h))
    for i in range(16): th=_r.uniform(0,2*np.pi); v=_r.uniform(2,8); SP.add(kc+_r.randint(0,2),238+path(kc)[0]+np.cos(th)*24,520-h+np.sin(th)*22,np.cos(th)*v,np.sin(th)*v-1.8,_r.uniform(9,20),_r.choice([13,19,27,39]),[GOLD,(170,240,255),WH][_r.randint(3)],0,.22,_r.uniform(0,6))
# ---------- how he moves ----------
def path(k):
    f=lambda u:np.interp(u,[-50,0,10,30,52,74,96,120,146,172,196,214,240,400],[0,0,8,40,-34,30,-36,10,38,-34,36,-24,0,0]); j=np.arange(-14,15); g=np.exp(-(j/6.)**2/2); g/=g.sum(); x=sum(f(k+a)*b for a,b in zip(j,g)); v=sum((f(k+a+1)-f(k+a-1))/2*b for a,b in zip(j,g)); u=(k-KH)/6; hop=-20*np.exp(-u*u/2)+7*np.exp(-((k-KH-12)/5)**2/2); return x,3.2*np.sin(k*2*np.pi/22)+hop,float(np.clip(v*2.6,-9,9))
for kc in(24,43,62,81,TC+26,TC+45,TC+64,TC+83): take(kc,0)
# ---------- one picture ----------
def world1side(k):
    c=cen(k); D=X(k); i=0
    while i<2 and Q20-(D-i*OB)<=1.05e-3: i+=1
    D-=i*OB; q=max(Q20-D,1.02e-3)
    P=W1(D,c)
    if i<2:
        z,d,r,zr=depth1(q,c); nxt=W1(D-OB,c)
        if i==0: q3=Q20-(D-OB); _,d3,r3,zr3=depth1(q3,c); zw=z_wall(xx-c[0],yy-c[1]); far=W1(D-2*OB,c); riv=smooth((zr3-zw)/(.06*np.maximum(zw,1))); m=lerp(np.clip(r3-d3+.5,0,1),1-smooth((np.log(np.maximum(zr3,1)*q3)+.05)/.10),riv); nxt=lerp(nxt,far,m[...,None])
        zw=z_wall(xx-c[0],yy-c[1]); riv=smooth((zr-zw)/(.06*np.maximum(zw,1))); beyond=1-smooth((np.log(np.maximum(zr,1)*q)+.05)/.10); m=lerp(np.clip(r-d+.5,0,1),beyond,riv); P=lerp(P,nxt,m[...,None])
    N,hm=near(1,k); return lerp(P,N,NEAR),hm
def world2side(k): c=cen(k); P=blueworld(X2(k),c); N,hm=near(2,k); return lerp(P,N,NEAR),hm
def frame(k):
    c=cen(k); rw=RW(k)
    if k<TS: P,hm=world1side(k); C=pre(crisp(hm))
    elif rw>1500: P,hm=world2side(k); C=pre(crisp(hm))
    else:
        A,ha=world1side(k); B,hb=world2side(k); q1=max(Q20-(X(k)-2*OB),1.02e-3); z,_,_,_=depth1(q1,c); L=(cv2.GaussianBlur(A.mean(2),(0,0),2)-cv2.GaussianBlur(A.mean(2),(0,0),20))/255; l=np.log(z/rw)+.10*L; lit=.62*np.exp(-np.clip(l,0,9)/.42); g=A.mean(2,keepdims=True); A=lerp(A,np.clip(g*np.array([1.45,1.06,.45],np.float32)+np.array([26,14,0],np.float32),0,255),lit[...,None])
        P=lerp(A,B,1-smooth((l+.03)/.06)[...,None]); hh=np.maximum(z_river(0,np.arange(H)-c[1]),60)[:,None]; w=1-smooth((np.log(hh/rw)+.10)/.28); w=np.clip(w,0,1).astype(np.float32); C=blendhim(crisp(ha),crisp(hb),w,float(smooth((np.log(rw)-np.log(330))/(np.log(760)-np.log(330)))))
        P=lightline(P,z*np.exp(.10*L),rw,(255,250,225),(255,190,60),s=float(smooth((k-TS+4)/8)*(1-.25*smooth((rw-500)/700))))
    if TS-14<=k<=TS+12:                                                # far away the ring of blue light turns on
        s=float(smooth((k-TS+14)/12)*(1-smooth((k-TS)/12))); r=15+10*s; x,y=c[0]+AX*r,c[1]+AY*r-4; d=np.hypot(xx-x,yy-y); P=screen(P,(s*(np.exp(-((d-r)/3.2)**2)+.75*np.exp(-d/(20+16*s))))[...,None]*np.array([255,235,150],np.float32))
    a=C[...,3:]/255; s=float(np.exp(-((np.log(rw/560))/.22)**2)) if 200<rw<=1500 else 0
    if s>.01:                                                          # its light on him
        e=np.clip(cv2.GaussianBlur(a[...,0],(0,0),7),0,1); edge=(a[...,0]*(1-e)*2.2)[...,None]; C=np.dstack([screen(C[...,:3],s*edge*np.array([255,225,130],np.float32)*a),C[...,3:]]); P=screen(P,s*(e*(1-a[...,0])*1.2)[...,None]*np.array([255,225,130],np.float32))
    P=streaks(steer(P,k),k,c,.20+.30*float(smooth((k-TC)/20))); P=coins(P.copy(),k,c); P=over(P,np.clip(steer(C,k),0,255)); P=SP.draw(P,k); return stamp(P)
if __name__=="__main__" and len(sys.argv)>2:
    out=sys.argv[1]; import os; os.makedirs(out,exist_ok=True); cv2.setNumThreads(1)
    ks=[int(v) for v in sys.argv[2].split(",") if v] if "," in sys.argv[2] else list(range(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 1))
    from multiprocessing import Pool
    src1(); blue(pic(100))
    def one(k): cv2.imwrite(f"{out}/{k:03d}.png",np.clip(frame(k),0,255).round().astype(np.uint8)); return k
    with Pool(int(os.environ.get("P","4"))) as p: list(p.imap_unordered(one,ks,chunksize=max(1,min(6,len(ks)//12))))
