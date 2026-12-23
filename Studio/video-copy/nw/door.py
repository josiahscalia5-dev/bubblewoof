# door.py: the ring of light bulbs as a door into the blue world. Everything comes from the owner's film; only the way the parts meet is new.
from geo import *
import functools
Z=json.load(open("zoom.json")); SP=json.load(open("speed.json"))
smooth=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
lerp=lambda a,b,w:a+(b-a)*w
# ---------- pictures ----------
@functools.lru_cache(40)
def pic(n): return cv2.imread(f"n/{int(n):03d}.png").astype(np.float32)
@functools.lru_cache(40)
def cutmask(n):
    a=cv2.imread(f"m/{int(n):03d}.png",0).astype(np.float32)/255; a=np.clip((a-.1)/.8,0,1); c,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8),4)
    k=1+int(np.argmax(st[1:,4])); near=cv2.dilate((l==k).astype(np.uint8),np.ones((5,5),np.uint8)); return a*near
def grab(img,mx,my,border=cv2.BORDER_REFLECT_101): return cv2.remap(img,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=border)
dis=lambda:cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
g8=lambda a:cv2.cvtColor(np.clip(a,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
def between(A,B,w,fa=None,fb=None):
    """a picture between two pictures: both slide towards each other while one fades into the other"""
    if w<=0: return A
    if w>=1: return B
    if fa is None: d=dis(); ga,gb=g8(A[...,:3]),g8(B[...,:3]); fa=d.calc(ga,gb,None); fb=d.calc(gb,ga,None)
    a=grab(A,xx-w*fa[...,0],yy-w*fa[...,1]); b=grab(B,xx-(1-w)*fb[...,0],yy-(1-w)*fb[...,1]); return lerp(a,b,w)
@functools.lru_cache(6)
def film(m10000):
    """film picture at any moment (also between two pictures), without him: (picture with him, picture without him, his cut-out colour+alpha)"""
    m=m10000/1e4; a=int(np.floor(m)); w=m-a; A=pic(a)
    if w<.004: return A,wipe(A,cutmask(a)),np.dstack([A,cutmask(a)*255])
    B=pic(a+1); d=dis(); fa=d.calc(g8(A),g8(B),None); fb=d.calc(g8(B),g8(A),None)
    P=between(A,B,w,fa,fb); C=between(np.dstack([A,cutmask(a)*255]),np.dstack([B,cutmask(a+1)*255]),w,fa,fb); C[...,3]=np.clip(C[...,3],0,255)
    return P,wipe(P,C[...,3]/255),C
def wipe(P,al):
    """water in his place, mirrored in from left and right of him"""
    R=cv2.dilate((al>.04).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))); mx=xx.copy(); mx2=xx.copy(); w=np.zeros((H,W),np.float32)
    for y in np.flatnonzero(R.any(1)):
        q=np.flatnonzero(R[y]); a,b=q[0]-1,q[-1]+1; x=np.arange(a+1,b); mx[y,x]=2*a-x; mx2[y,x]=2*b-x; w[y,x]=smooth((x-a)/(b-a))
    L=grab(P,np.abs(mx),yy); r=grab(P,(W-1)-np.abs(W-1-mx2),yy); F=lerp(L,r,w[...,None]); s=cv2.GaussianBlur(R.astype(np.float32),(0,0),2.5)[...,None]; s=np.maximum(s,(cv2.erode(R,np.ones((3,3),np.uint8)))[...,None]); return lerp(P,F,s)
# ---------- where the camera is ----------
sims=[np.eye(3)]                                                    # ring of picture 0 -> picture 4k
for r in Z: M=np.vstack([np.array(r[7]),[0,0,1]]); sims.append(M@sims[-1])
kn=np.arange(0,57,4); sc=np.array([np.hypot(s[0,0],s[1,0]) for s in sims[:15]]); inv40=np.linalg.inv(sims[10])
def cubic(xs,ys,x):
    m=np.gradient(ys,xs); i=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2); h=xs[i+1]-xs[i]; u=(x-xs[i])/h; return (2*u**3-3*u**2+1)*ys[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*ys[i+1]+(u**3-u**2)*h*m[i+1]
R0=139.; Qf=lambda n:cubic(kn,1/(R0*sc),n)                         # 1/size of the ring in film picture n
OC=np.array([283.7,288.7]); OR=150.5                                 # the opening of the ring in picture 40
oc=np.array([(s@inv40@np.array([*OC,1]))[:2] for s in sims[:15]]); orr=OR*sc/sc[10]
opening=lambda n:(cubic(kn,oc[:,0],n),cubic(kn,oc[:,1],n),cubic(kn,orr,n))
mm=np.arange(78,170); vv=np.interp(mm,[p[0]+2 for p in SP["w2"]],[p[1]*1e-6 for p in SP["w2"]]); V2=lambda m:np.interp(m,mm,np.concatenate([[0],np.cumsum((vv[1:]+vv[:-1])/2)]))
T0,TE=56,116; Q0=1/250.                                              # up to T0 the film's own ring, at TE the blue world is fully there
def m2(t):                                                           # which picture of the blue world
    if t<=T0: return 78+.17*t
    u=min(1,(t-T0)/(TE-T0)); m=78+.17*T0+(TE-T0)*(.17*u+.83*(u*u*u-u**4/2)); return m+max(0,t-TE)
E56=Qf(T0)-Q0+V2(m2(T0))
def E(t):                                                            # how much further back we still are than the blue world's own pictures
    if t<=T0: return Qf(t)-Q0+V2(m2(t))
    return E56*(1-min(1,(t-T0)/(TE-T0)))**2
Q=lambda t:Qf(t) if t<=T0 else E(t)+Q0-V2(m2(t))
vp=lambda t:VP1+(VP2-VP1)*smooth((t-T0)/(TE-T0))
# ---------- the river he swims in (rainbow), as long as we like ----------
LOOP,FADE=34,8
def river_parts(t):
    if t<=42 and t<LOOP: return [(t,1.)]
    k=int(t//LOOP); n=t-k*LOOP
    if n<=FADE and k>0: return [(n+LOOP,1-smooth(n/FADE)),(n,smooth(n/FADE))]
    return [(n,1.)]
P40=np.array([(-40,392),(0,384),(60,363),(103,355),(147,346),(200,352),(260,359),(330,369),(366,374),(388,372),(434,394),(480,416),(540,445),(540,900),(-40,900)],np.float32)
M40=np.zeros((H*2,(W+80)*2),np.uint8); cv2.fillPoly(M40,[np.round((P40+[40,0])*2).astype(np.int32)],255); M40=cv2.resize(M40,(W+80,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def move(q_src,q_dst,c_src,c_dst,weight=None):
    """where to look in a World 1 picture taken at ring distance q_src, to see it as from ring distance q_dst"""
    dx,dy=xx-c_dst[0],yy-c_dst[1]; z=z1(dx,dy); D=q_src-q_dst; D=D if weight is None else D*weight; g=1/np.maximum(1+D*z,.2); return c_src[0]+dx*g,c_src[1]+dy*g
def ringplane(t):
    if t<=T0: x,y,r=opening(t); return x,y,r
    x,y,r=opening(T0); k=Qf(T0)/Q(t); c=vp(t); return c[0]+(x-VP1[0])*k,c[1]+(y-VP1[1])*k,r*k
def world1(t):
    if t<=T0: return pic(int(round(t))) if abs(t-round(t))<1e-3 else film(int(t*1e4))[0]
    ox,oy,r=ringplane(t); c=vp(t); dx,dy=xx-c[0],yy-c[1]; z=z1(dx,dy); band=np.hypot(xx-ox,yy-oy)<r*OUT/.885; z=np.where(band,1/Q(t),z); g=1/(1+(Qf(T0)-Q(t))*z); return grab(pic(T0),VP1[0]+dx*g,VP1[1]+dy*g)
def rivermask(t):
    mx,my=move(1/(R0*sc[10]),Q(t),VP1,vp(t)); return cv2.remap(M40,(mx+40).astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def river(t):
    c=vp(t); w=1-smooth((yy-(c[1]+95))/170); out=[]
    for n,k in river_parts(t):
        P,clean,_=film(int(n*1e4)); mx,my=move(Qf(n),Q(t),VP1,c,w); out.append((grab(clean,mx,my),k))
    return out[0][0] if len(out)==1 else between(out[0][0],out[1][0],out[1][1])
def him1(t):
    q=river_parts(t); A=film(int(q[0][0]*1e4))[2]
    return A if len(q)==1 else blendhim(A,film(int(q[1][0]*1e4))[2],q[1][1])
def blendhim(A,B,w):
    if w<=0: return A
    if w>=1: return B
    f=[]
    for C in(A,B):
        a=C[...,3:]/255; L=cv2.cvtColor(np.clip(C[...,:3],0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)[...,None]; s=(L*a).sum()/a.sum(); d=np.sqrt((((L-s)**2)*a).sum()/a.sum()); f.append(np.clip(128+(L-s)/d*45*a,0,255).astype(np.uint8)[...,0] if False else np.clip((128+(L-s)/d*45)*a+20*(1-a),0,255).astype(np.uint8)[...,0])
    d=dis(); fa=d.calc(f[0],f[1],None); fb=d.calc(f[1],f[0],None); fa,fb=[cv2.GaussianBlur(v,(0,0),3) for v in(fa,fb)]
    pre=lambda C:np.dstack([C[...,:3]*C[...,3:]/255,C[...,3]]); o=between(pre(A),pre(B),w,fa,fb); al=np.clip(o[...,3:],1e-3,255); return np.dstack([o[...,:3]*255/al,np.clip(o[...,3],0,255)])
def world2(t):
    P,clean,C=film(int(round(m2(t)*1e4))); e=E(t); k=smooth((t-98)/14); src=lerp(clean,P,k)
    if e<1e-7: return src,C
    c=vp(t); dx,dy=xx-c[0],yy-c[1]; z=z1(dx,dy); g=1/np.maximum(1-e*z,.3); return grab(src,VP2[0]+dx*g,VP2[1]+dy*g),C
BUB=[(0,177.4,297.4,12.5),(20,167,293.5,13.5),(40,143,287,16.5),(56,107,277,21)]
def compose(t):
    if t>=TE+6: return pic(int(round(m2(t)))) if abs(m2(t)-round(m2(t)))<1e-3 else film(int(round(m2(t)*1e4)))[0]
    c=vp(t); ox,oy,r=ringplane(t); q=Q(t); w1=world1(t); w2,h2=world2(t); L2=river(t)
    d=np.hypot(xx-ox,yy-oy); inside=np.clip(r-d+.5,0,1); inside=cv2.GaussianBlur(inside,(0,0),.7)
    if t<=T0:                                                       # the soap bubble floats in front of the door
        b=[np.interp(t,[p[0] for p in BUB],[p[i] for p in BUB]) for i in(1,2,3)]; inside=inside*(1-np.clip(b[2]-np.hypot(xx-b[0],yy-b[1])+.5,0,1))
    base=lerp(w1,w2,inside[...,None])
    glow=cv2.GaussianBlur(w2*inside[...,None],(0,0),16)*(1-inside[...,None])*.22; base=255-(255-base)*(255-glow)/255     # blue light from the other world on the ring
    rm=rivermask(t); zr=np.maximum(z_river(xx-c[0],yy-c[1]),1); L=L2.mean(2); n=(cv2.GaussianBlur(L,(0,0),1.5)-cv2.GaussianBlur(L,(0,0),22))/255
    s=np.log(zr*q)-.17+n*.55; k=1-smooth((s+.2)/.4); riv=lerp(L2,w2,k[...,None]); base=lerp(base,riv,rm[...,None])
    h1=him1(t); w=smooth((t-74)/34); C=blendhim(h1,h2,w); a=C[...,3:]/255; return lerp(base,C[...,:3],a)
if __name__=="__main__":
    out=sys.argv[1]; import os; os.makedirs(out,exist_ok=True); cv2.setNumThreads(1)
    ts=[float(v) for v in sys.argv[2].split(",")] if "," in sys.argv[2] else list(range(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 1))
    from multiprocessing import Pool
    def one(t): cv2.imwrite(f"{out}/{int(round(t)):03d}.png",np.clip(compose(t),0,255).round().astype(np.uint8)); return t
    with Pool(int(os.environ.get("P","3"))) as p: list(p.imap_unordered(one,ts,chunksize=max(1,len(ts)//12)))
