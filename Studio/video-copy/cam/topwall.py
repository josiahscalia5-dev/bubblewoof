# topwall.py : the knitted wall above the owner's video in the camera turn (tall phones show 104 px more). Four wide pieces of wall, each made once, then moved along exactly with the wall:
#  154 = the real wall: the owner's own pictures 114..117 show it higher up (reg.npz), 168, 180, 190 = what other pictures of the turn show of it, and above that the same knitting goes on in
#  its own rhythm (one or more stitches further down along the stripe), without stars, comets and windows.
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam")
from cl import *
A=np.load(S+'/cam/topmove.npz');X0,X1,Y0,Y1=-200,700,-160,240;WW,HH=round((X1-X0)*K),round((Y1-Y0)*K);cy,cx=np.mgrid[0:HH,0:WW].astype(np.float32);cx=(cx+.5)/K+X0;cy=(cy+.5)/K+Y0
_inn={}
def inn(g):
    if g not in _inn: _inn[g]=cv2.imread(f'{S}/cam/inn/{g}.png').astype(np.float32)/255
    return _inn[g]
def H3(m): return np.vstack([m,[0,0,1]])
def move(g,k):
    """matrix: a place of the wall in picture g -> in picture k"""
    m=np.eye(3)
    for q in (range(g,k,-1) if k<g else range(g,k)): m=H3(A[f'{"back" if k<g else "fwd"}_{q}'])@m
    return m
def put(m,X,Y): return m[0,0]*X+m[0,1]*Y+m[0,2],m[1,0]*X+m[1,1]*Y+m[1,2]
def tex(P,X,Y,x0=0.,y0=0.,k=K,b=cv2.BORDER_REPLICATE): return cv2.remap(P,((X-x0)*k-.5).astype(np.float32),((Y-y0)*k-.5).astype(np.float32),cv2.INTER_LANCZOS4,borderMode=b).clip(0,1)
def real(k,reach=14):
    """what the pictures around k show of the wall, in the place it has in picture k; second value: where that is"""
    o=np.zeros((HH,WW,3),np.float32);w=np.zeros((HH,WW),np.float32)
    for j in sorted(range(max(154,k-reach),min(206,k+reach)+1),key=lambda j:abs(j-k)):
        X,Y=put(move(k,j),cx,cy);v=ss(2,9,X)*ss(2,9,480-X)*ss(1,6,Y);a=v*(1-w)
        if a.max()>0: o+=tex(inn(j),X,Y)*a[...,None];w+=a
    return o/np.maximum(w,1e-3)[...,None],w
# ---- the real wall above picture 154, from the owner's pictures 114..117
RG=np.load(S+'/cam/reg.npz')
def lin(P,X,Y): return cv2.remap(P,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def masked(P,m,s): return lp(P*m[...,None],s)/np.maximum(lp(m,s),1e-3)[...,None]
def early(g):
    q=cv2.perspectiveTransform(np.dstack([cx,cy]).reshape(1,-1,2),RG[str(g)])[0].reshape(HH,WW,2);X,Y=q[...,0],q[...,1];P=cv2.imread(f'{S}/cam/up16/{g}.png').astype(np.float32)/255
    v=ss(2,10,X)*ss(2,10,478-X)*ss(2,8,Y)*(1-ss(150,165,Y))*(1-ss(17,20,X)*ss(16,19,Y)*(1-ss(55,58,X))*(1-ss(55,58,Y)));return tex(P,X,Y,k=2.25),v
def near(P,w,Q,v,s=16.,far=80.):
    """Q (seen where v) gets the light and the crispness of P (seen where w) where the two meet, and keeps its own further away"""
    m=((w>.98)&(v>.98)&((cx>44)|(cy>70))).astype(np.float32)
    if m.sum()<500: return Q
    d=masked(P-Q,m,s);k=lp(m,s)>.02;ys=np.where(k.any(0),np.argmax(k,0),0);yd=np.maximum(ys[None]-np.arange(HH)[:,None],0)/K;row=np.take_along_axis(d,np.minimum(ys,HH-1)[None,:,None],0);d=np.where(k[...,None],d,row)*np.exp(-yd/far)[...,None]
    hp=lambda a:a-lp(a,3.);r=np.sqrt(((hp(P)**2).mean(-1)*m).sum()/((hp(Q)**2).mean(-1)*m).sum());print('crispness',round(float(r),2));return (Q+hp(Q)*(min(r,1.5)-1)+lp(d,6.)).clip(0,1)
def piece154():
    o,w=real(154)
    for g in (116,115,117,114):
        q,v=early(g);q=near(o/np.maximum(w,1e-3)[...,None] if False else o,w,q,v);a=v*(1-w);o=o*(w/np.maximum(w+a,1e-3))[...,None]+q*(a/np.maximum(w+a,1e-3))[...,None];w=w+a
    src_=open(S+'/cam/fill.py').read().split("if __name__=='__main__':")[0];g={};exec(src_,g);i=round((-90-X0)*K);q=np.s_[:512,i:i+512]
    h=((cx>-32)&(cx<24)&(cy>-125)&(cy<-62)|(cx>-56)&(cx<-34)&(cy<0)).astype(np.float32);h=np.maximum(h,(w<.98)&(cx<100));r=g['lama'](g['sess'](),o[q],h[q]);f=np.maximum(lp(h,2.),h)[q][...,None];o=o.copy();o[q]=o[q]*(1-f)+r*f;w=w.copy();w[q]=np.maximum(w[q],h[q]);return o,w
# ---- the others: the knitting goes on in its own rhythm
def cap(x0,y0,x1,y1,r):
    d=np.array([x1-x0,y1-y0],np.float32);l=max(float(d@d),1e-6);t=(((cx-x0)*d[0]+(cy-y0)*d[1])/l).clip(0,1);return np.hypot(cx-x0-t*d[0],cy-y0-t*d[1])<r
def ell(x,y,a,b): return ((cx-x)/a)**2+((cy-y)/b)**2<1
OBJ={168:lambda:cap(222,98,338,-4,36)|ell(495,176,118,118)|(ell(230,205,60,62))|cap(532,5,532,5,20)|((cy>112)&(cx<560))|(cx<262)&(cy>0)|(cy>190),
     180:lambda:ell(-165,172,140,118)|cap(172,18,172,18,33)|cap(228,66,228,66,9)|cap(-110,25,-110,25,20)|cap(527,75,527,75,50)|ell(458,232,72,92)|((cx>545)&(cy>118))|cap(672,65,672,65,32)|cap(478,17,478,17,9)|cap(552,122,552,122,9)|(cy>232),
     190:lambda:cap(112,68,112,68,46)|cap(212,8,212,8,11)|cap(145,120,145,120,9)|ell(45,232,72,100)|((cx>140)&(cx<250)&(cy>132))|cap(260,92,260,92,32)|cap(363,20,363,20,30)|cap(303,135,303,135,24)|ell(505,240,190,150)|(cy>200)}
EDGE=lambda y:303-.262*y                                                                    # left edge of the golden arch in picture 180
def goon(k):
    """regions: where, step to the next stitch along the stripe, which places are tried one after the other (steps, sideways), copied with its own low tones or not"""
    o,w=real(k);bad=OBJ[k]();A1=ss(-3,3,cx-EDGE(cy)) if k==180 else None;one=np.ones((HH,WW),np.float32)
    if k==168:
        a=ss(327,353,cx);b=ss(534,546,cx);R=[(one*(1-a),(4,36.7),((2,111),(3,111),(1,111),(2,148),(3,148),(4,111)),0,0),(a*(1-b),(4,36.7),((2,0),(3,0),(1,0),(2,-37),(3,-37),(4,0)),0,0),(b,(2,40.7),((2,0),(3,0),(1,0),(4,0)),0,0)]
    elif k==180:
        a=ss(120,130,cx-cy*.02);b=ss(196,206,cx-cy*.02);p=ss(376,386,cx-(EDGE(cy)-303));q=ss(432,446,cx-(EDGE(cy)-303));L=1-A1
        R=[((1-a)*L,(-1.35,35.35),((3,0),(4,0),(2,0),(3,70),(4,70),(5,0),(1,0)),0,0),(a*(1-b)*L,(-1.4,34.),((3,0),(4,0),(5,0),(6,0),(2,0),(1,0)),0,0),(b*L,(-1.5,34.),((3,0),(3,-36),(4,-36),(3,-72),(4,-72),(5,-72),(2,-72),(3,-108),(4,-108),(5,-36),(6,-36),(6,-72)),0,0),
           (A1*(1-p),(-12.4,48.),((2,0),(4,0),(6,0)),1,1),(A1*p*(1-q),(-12.5,47.35),((2,0),(4,0),(3,0),(1,0)),0,1),(A1*q,(-12.,31.),((3,0),(3,-62),(4,-62),(3,60),(4,0),(3,-93),(5,0),(2,0),(1,0)),0,1)]
    else: R=[(one,None,((3,0),(2,0),(4,0),(5,0),(6,0),(7,0),(1,0),(8,0)),0,0)]
    at_=lambda P,X,Y:lin(P,(X-X0)*K-.5,(Y-Y0)*K-.5);out=np.zeros_like(o);sw=np.zeros((HH,WW),np.float32);known=np.zeros((HH,WW),np.float32)
    for m,v,cands,plain,side_b in R:
        b=bad.copy()
        if k==180: b|=(cx<EDGE(cy)-(3 if plain else -76)) if side_b else (cx>EDGE(cy)-5)                     # nothing of the arch on the wool beside it, and the other way round
        good=cv2.erode(((w>.98)&~b).astype(np.float32),np.ones((5,5)));soft=((lp(good,2.5)-.5)*2).clip(0,1)
        if v is None:
            C=(520.,290.)
            def src(n,sd=0):
                a=np.radians(-7.*n);x,y=cx-C[0],cy-C[1];return C[0]+x*np.cos(a)-y*np.sin(a),C[1]+x*np.sin(a)+y*np.cos(a)
        else: src=lambda n,sd=0:(cx+n*v[0]+sd,cy+n*v[1])
        L=masked(o,good,9.);D=o-L;gl=lp(good,9.);acc=np.zeros((HH,WW),np.float32);det=np.zeros_like(o);raw=np.zeros_like(o)
        for n,sd in cands:
            X,Y=src(n,sd);a=at_(soft,X,Y)*(1-acc);det+=at_(D,X,Y)*a[...,None];raw+=at_(o,X,Y)*a[...,None];acc+=a
        det/=np.maximum(acc,1e-3)[...,None];raw/=np.maximum(acc,1e-3)[...,None];low=np.zeros_like(o);lw=np.zeros((HH,WW),np.float32)
        for sd in dict.fromkeys(q for _,q in cands):                                   # the low tones: those of the wall where the stripe leaves the video, the same all the way up
            for t in np.arange(0,8,.125):
                X,Y=src(t,sd);a=((at_(gl,X,Y)>.45)&(lw==0)).astype(np.float32);low+=at_(L,X,Y)*a[...,None];lw+=a
        low=np.where((lw>0)[...,None],low,masked(low,lw,12.));low=lp(low,4.);N=raw if plain else low+det;out+=N*m[...,None];sw+=m;known=np.maximum(known,(acc>.5)*(m>.5))
    N=out/np.maximum(sw,1e-3)[...,None]
    if k==180:                                                           # the blue star at the border: its missing tip is one of its other tips
        x,y=cx-172,cy-20;r=np.hypot(x,y)<34;done=np.zeros((HH,WW),bool)
        for n in (1,-1,2,-2):
            a=np.radians(72*n);X,Y=172+x*np.cos(a)-y*np.sin(a),20+x*np.sin(a)+y*np.cos(a);q=r&~done&(at_(w,X,Y)>.98);f=(1-ss(26,34,np.hypot(x,y)))[...,None];c=at_(o,X,Y);cy_=np.clip((c[...,0]-c[...,2]-.12)/.2,0,1)[...,None]*f;N=np.where(q[...,None],N*(1-cy_)+c*cy_,N);done|=q
    u=ss(.5,1.,w)[...,None];return (o*u+N.clip(0,1)*(1-u)).clip(0,1),np.maximum(w,known)
PIECES=(154,168,180,190)
if __name__=='__main__' and sys.argv[1]=='pieces':
    os.makedirs('wall',exist_ok=True);k=int(sys.argv[2]);o,w=(piece154() if k==154 else goon(k));np.savez_compressed(f'wall/{k}.npz',o=(o*65535+.5).astype(np.uint16),w=(w*255).astype(np.uint8));V=(o*255).astype(np.uint8).copy()
    for x in range(-180,700,60): cv2.putText(V,str(x),(int((x-X0)*K),HH-8),0,.5,(0,255,255),1)
    cv2.line(V,(0,round(-Y0*K)),(12,round(-Y0*K)),(255,255,255),2);cv2.line(V,(0,round((-104-Y0)*K)),(12,round((-104-Y0)*K)),(255,255,255),2);cv2.imwrite(f'wall/{k}.jpg',tag(V,k,.9),[1,92])
# ---- every picture of the turn gets its strip from the pieces: 154 up to its place 530, then 168, from the pink wool on 180, further right 190
def strip(g,P,W_):
    Y,X=np.mgrid[0:CHT,0:864].astype(np.float32);X=(X+.5)/K-48;Y=(Y+.5)/K-104;c={k:put(move(g,k),X,Y) for k in PIECES if abs(k-g)<=(18 if k<190 else 20)};o=np.zeros((CHT,864,3),np.float32);t=np.zeros((CHT,864),np.float32)
    f={}
    if 154 in c: f[154]=1-ss(508,528,c[154][0])
    if 168 in c:
        a=(1-f[154]) if 154 in c else ss(262,276,c[168][0]);b=ss(-16,16,c[180][0]) if 180 in c else ss(630,660,c[168][0]);f[168]=a*(1-b)
    if 180 in c:
        a=ss(-16,16,c[180][0]) if 168 in c else 1;f[180]=a*(1-(ss(176,206,c[190][0]) if 190 in c else 0))
    if 190 in c: f[190]=ss(176,206,c[190][0])
    for k in f:
        q=((c[k][0]-X0)*K-.5).astype(np.float32),((c[k][1]-Y0)*K-.5).astype(np.float32);a=f[k]*(lin(W_[k],*q)>.5);o+=cv2.remap(P[k],q[0],q[1],cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE).clip(0,1)*a[...,None];t+=a
    return o/np.maximum(t,1e-3)[...,None],t
CHT=156+36
def fit(I,o,t):
    """the strip gets the light of the picture it belongs to where they meet (lamps, stars and comets do not count)"""
    a,b=I[156:192],o[156:192];m=(t[156:192]>.9)&(np.abs(a-b).max(-1)<.22)&(a.max(-1)<.9);m=cv2.erode(m.astype(np.float32),np.ones((3,3)));w=np.exp(-((np.arange(36)+.5)/K)/9)[:,None]*m
    d=((a-b)*w[...,None]).sum(0);n=w.sum(0);d=cv2.GaussianBlur(d[None],(0,0),sigmaX=26,sigmaY=.1)[0]/np.maximum(cv2.GaussianBlur(n[None].astype(np.float32),(0,0),sigmaX=26,sigmaY=.1)[0],.2)[:,None]
    y=((np.arange(CHT)+.5)/K-104)[:,None,None];s_=(o+d.clip(-.12,.12)[None]*np.exp(np.minimum(y,0)/70)).clip(0,1);J=I.copy();e=ss(0,5,y);J[:CHT]=s_*(1-e)+I[:CHT]*e;return J
if __name__=='__main__' and sys.argv[1]=='all':
    a,n=int(sys.argv[2]),int(sys.argv[3]);P,W_={},{}
    for k in PIECES: z=np.load(f'wall/{k}.npz');P[k]=z['o'].astype(np.float32)/65535;W_[k]=z['w'].astype(np.float32)/255
    os.makedirs('ext_t',exist_ok=True)
    for g in [int(v) for v in sys.argv[4:]] or range(154,207):
        if g%n!=a: continue
        if not os.path.exists(f'ext_t/{g}.png'): os.link(f'ext/{g}.png',f'ext_t/{g}.png')                  # the picture as it was before
        I=cv2.imread(f'ext_t/{g}.png').astype(np.float32)/255;o,t=strip(g,P,W_);J=fit(I,o,t);h=1-t[:156].clip(0,1);J[:156]=J[:156]*(1-h[...,None])+I[:156]*h[...,None]
        f=f'ext/{g}.{os.getpid()}.png';cv2.imwrite(f,(J*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]);os.replace(f,f'ext/{g}.png');print(g,'known',round(float((t[:156]>.9).mean()),3),flush=True)
if __name__=='__main__' and sys.argv[1]=='look':
    r=[]
    for k in (168,180,190):
        o,w=real(k);V=(o*(w>.5)[...,None]*255).astype(np.uint8).copy()
        for x in range(-180,700,60): cv2.putText(V,str(x),(int((x-X0)*K),HH-8),0,.5,(0,255,255),1);cv2.line(V,(int((x-X0)*K),HH-25),(int((x-X0)*K),HH),(0,255,255),1)
        for y in range(-150,240,30): cv2.putText(V,str(y),(2,int((y-Y0)*K)+5),0,.5,(0,255,255),1)
        r.append(tag(V,k,.9))
    sheet('/tmp/claude-0/s/058206007938/scratchpad/bw/bw/walls.jpg',r,1)
