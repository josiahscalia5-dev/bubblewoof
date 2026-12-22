# ringtop.py fit | look out.jpg f... | prep : the laundry room's gold rings while they leave the picture. In the owner's video they are round and clean until they are out of it, but in the strip above the video (and in the narrow
#   strips left and right of it) they looked melted and stayed two or three pictures too long. Now the video's own ring goes on there: the last picture that shows it whole, made larger exactly as fast as it really grows
#   (1/radius falls evenly), with the lamps; behind it is calm water from the pictures just before and after.
#   fit  -> ringtop.json   how fast each ring grows and from which point (measured between the pictures where it is still whole)
#   prep -> ringtop.npz    finished strips, used by gold.py make (t<picture>: strip above 112x576, l/r<picture>: 72 columns left and right of the video, upper part)
#   Works on the finished film's pictures (r2/stage/sn). Order: gold.py make, new sn, ringtop.py fit, prep, gold.py make once more
import sys,os,json;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/';SN=D+os.environ.get('SN','r2/stage/sn')+'/';G_=D+'gold/';cv2.setNumThreads(1)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));lp=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
_c={}
def pic(f):
    """the whole tall picture at 1.5: x -48..528, y -104..848"""
    if f not in _c:
        if len(_c)>14:_c.pop(next(iter(_c)))
        o=cv2.imread(SN+f'{f:03d}.jpg').astype(np.float32)/255;_c[f]=np.vstack([cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC),cv2.transpose(o[0:864,0:1272])])
    return _c[f]
Y,X=np.mgrid[0:1428,0:864].astype(np.float32);X=(X+.5)/1.5-48;Y=(Y+.5)/1.5-104
def at(f,x,y,mode=cv2.BORDER_REFLECT_101):return cv2.remap(pic(f),((x+48)*1.5-.5).astype(np.float32),((y+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=mode)
# rings: last picture that shows the whole upper half with its outer lamps, inner radius there (rt1.py), first guess of the middle
RINGS=[(48,247),(63,220),(79,241),(94,219),(110,222),(126,238),(141,244),(157,241),(166,244),(171,207),(192,216),(215,244),(229,241),(241,209),(252,232),(299,237),(312,215),(326,224),(340,224),(354,219)]
def feat(a):b=lp(a,1.5);return np.dstack([b[...,2]-b[...,0],b.mean(-1)])
gold=lambda b:ss(.05,.35,b[...,2]-b[...,0])
def circle(f,r0,c0=(240,308)):
    """middle and radius of the gold band in picture f, seen along rays from its middle outward (upper part and sides)"""
    a=lp(pic(f),1.);cx,cy=c0;r=r0
    for n in range(4):
        A=np.deg2rad(np.arange(-118,119,4.));Rr=np.arange(r*.72,r*1.45,.5);x=cx+np.sin(A)[:,None]*Rr[None];y=cy-np.cos(A)[:,None]*Rr[None];v=gold(cv2.remap(a,((x+48)*1.5-.5).astype(np.float32),((y+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR));ok=(x>2)&(x<478)&(y>2);P=[]
        for k in range(len(A)):
            w=v[k]*ok[k]
            if w.sum()>14 and ok[k][w>.5].all() and w[-6:].max()<.5:m=(w*Rr).sum()/w.sum();P.append((cx+np.sin(A[k])*m,cy-np.cos(A[k])*m))
        P=np.array(P);w=np.ones(len(P))
        for _ in range(6):
            M=np.c_[2*P,np.ones(len(P))];b=(P**2).sum(1);z=np.linalg.lstsq(M*w[:,None],b*w,rcond=None)[0];q=np.sqrt(z[2]+z[0]**2+z[1]**2);e=np.hypot(P[:,0]-z[0],P[:,1]-z[1])-q;w=1/(1+(e/2.)**2)
        cx,cy,r=float(z[0]),float(z[1]),float(q)
    return cx,cy,r,len(P),float(np.sqrt((w*e*e).sum()/w.sum()))
def fit(ts,r0):
    """where the ring of picture ts lies in the pictures around: larger s, turned a, moved (middle of the ring to u,v)"""
    cx,cy,rb,n,e0=circle(ts-2,r0*.80);cx,cy,rb,n,e0=circle(ts-1,rb*1.12,(cx,cy)) if ts not in(192,) else (cx,cy,rb,n,e0);tc=ts-1 if ts not in(192,) else ts-2;q=2;T=[ts-3,ts-2,ts-1,ts+1,ts+2];x,y=X[::q,::q],Y[::q,::q]
    F={t:feat(pic(t)) for t in T+[ts]};wedge=lambda x,y:(np.abs(x-240)>np.maximum(45,.62*(y-300)+45))|(y<cy+20)
    # everything is seen from the clean circle in picture tc
    rr=np.hypot(x-cx,y-cy)/rb;Z=((rr>.86)&(rr<1.26)&(y>3)&(x>3)&(x<477)&(y<cy+.62*rb)&wedge(x,y)).astype(np.float32);S=cv2.resize(feat(pic(tc)),(x.shape[1],x.shape[0]),interpolation=cv2.INTER_AREA)
    def to(p,x,y):s,a,u,v=p;c_,s_=np.cos(a),np.sin(a);dx,dy=x-cx,y-cy;return u+s*(c_*dx-s_*dy),v+s*(s_*dx+c_*dy)
    def err(p,t):
        xs,ys=to(p,x,y);v=cv2.remap(F[t],((xs+48)*1.5-.5).astype(np.float32),((ys+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR);w=Z*((ys>2)&(xs>2)&(xs<478)&(ys<700)&wedge(xs,ys))
        return float((w[...,None]*np.minimum((v-S)**2,.09)).sum()/(w.sum()+1))+(.05 if w.sum()<350 else 0)
    o={tc:[1.,0.,cx,cy]};E={}
    for t in [t for t in (tc-1,tc-2,tc+1,tc+2,tc+3,tc+4) if t in T+[ts]]:
        n1=t+1 if t<tc else t-1;n2=n1+1 if t<tc else n1-1;a=o[n1]
        if n2 in o:b=o[n2];i=2/a[0]-1/b[0];p=[1/max(i,.1),2*a[1]-b[1],2*a[2]-b[2],2*a[3]-b[3]]
        else:p=[1/(1-.15*(t-n1))*a[0],0.,a[2],a[3]]
        b=err(p,t)
        for st in (1,.5,.25,.12,.06,.03):
            for _ in range(16):
                go=False
                for i in range(4):
                    for sg in (1,-1):
                        z=list(p);z[i]+=sg*st*(.06*p[0],.05,8.,8.)[i];e=err(z,t)
                        if e<b-1e-9:p,b,go=z,e,True
                if not go:break
        o[t]=p;E[t]=b
    return dict(ts=ts,tc=tc,c=[round(cx,2),round(cy,2)],rb=round(rb,2),n=n,fit=round(e0,2),at={str(t):[round(v,4) for v in o[t]] for t in sorted(o)},err={str(t):round(E[t],4) for t in E})
def place(R,t):
    """size, turn and middle of the ring in picture t (compared with the clean one in picture tc): measured, later carried on: 1/size falls evenly, the middle moves away from the point everything comes from"""
    A=R['at'];last=R.get('last',R['ts']+1)
    if str(t) in A and t<=last:return A[str(t)]
    a,b=A[str(last)],A[str(last-1)];c=A[str(last-2)];k=(1/b[0]-1/a[0])*.65+(1/c[0]-1/b[0])*.35;s=1/max(1/a[0]-k*(t-last),.02);m=(s-a[0])/max(a[0]-b[0],1e-3);return [s,a[1]+(a[1]-b[1])*(t-last)*.7,a[2]+(a[2]-b[2])*m,a[3]+(a[3]-b[3])*m]
if __name__=='__main__' and sys.argv[1]=='fit':
    from multiprocessing import Pool
    only=[int(v) for v in sys.argv[2:]]
    with Pool(int(os.environ.get('PARTS','3'))) as P:o=P.starmap(fit,[r for r in RINGS if not only or r[0] in only],chunksize=1)
    PLAIN=dict(ts=203,tc=203,c=[326.4,333.3],rb=251.5,side=203,last=204,at={'201':[191.7/251.5,0.,326.,336.],'202':[217.4/251.5,0.,326.1,335.6],'203':[1.,0.,326.4,333.3],'204':[298.4/251.5,0.,329.,329.5]},err={},n=31,fit=1.)      # the ring without lamps in the bend: measured with circle()
    for R in o:R['last']=R['ts']+2 if R['err'].get(str(R['ts']+2),R['err'].get(R['ts']+2,1))<.0475 else R['ts']+1
    if not only:o.append(PLAIN)
    old=[r for r in json.load(open(G_+'ringtop.json'))] if only else [];json.dump(sorted(o+[r for r in old if r['ts'] not in only],key=lambda r:r['ts']),open(G_+'ringtop.json','w'))
    for R in o:print(R['ts'],'middle',R['c'],'radius',R['rb'],'rays',R['n'],'off by',R['fit'],'| size',' '.join(f'{t}:{v[0]:.3f}({v[1]*57.3:+.1f} {v[2]:.0f},{v[3]:.0f})e{R["err"].get(t,R["err"].get(int(t),0))}' for t,v in R['at'].items()),'| then',' '.join('%d:%.0f'%(t,R['rb']*place(R,t)[0]) for t in range(R['ts']+2,R['ts']+6)))
# ---- painting
OUT=(X<0)|(X>480)|(Y<0)                                             # everything outside the owner's video
DI=np.maximum(np.maximum(-X,X-480),-Y)                              # how far outside
TOPIC={}
_w={}
def water(f):
    """the picture without the small "AI" sign that stands still in the video: it must not appear a second time in the strips"""
    if f not in _w:
        if len(_w)>6:_w.pop(next(iter(_w)))
        a=pic(f).copy();r=np.s_[round(118*1.5):round(158*1.5),round(61*1.5):round(102*1.5)];b=lp(a[r],1.2);n,m=b.shape[:2]
        k=np.zeros((n,m),np.float32);k[5:-5,5:-5]=1;k=lp(k,2.5)[...,None];u=np.linspace(0,1,m)[None,:,None];v=np.linspace(0,1,n)[:,None,None]      # filled from its four borders, the near one counts most
        num=0;den=0
        for z,d in ((b[:,:1],u),(b[:,-1:],1-u),(b[:1],v),(b[-1:],1-v)):q=1/(d+.03);num=num+np.broadcast_to(z,b.shape)*q;den=den+np.broadcast_to(q,(n,m,1))
        a[r]=a[r]*(1-k)+lp((num/den).astype(np.float32),2.)*k;_w[f]=a.astype(np.float32)
    return _w[f]
def warp(f,c,k):return cv2.remap(water(f),((c[0]+(X-c[0])*k+48)*1.5-.5).astype(np.float32),((c[1]+(Y-c[1])*k+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
INN=((DI<-2)&(DI>-46)).astype(np.float32)
def melted(a,W=None):
    """what is left of the old ring in the strips: gold, brown and red murk, greenish and white lamps, dark teal remains. Water, also its light ripples, always has more blue than green; W: the water's own colour near there"""
    b=lp(a,2.);g=b[...,0]-b[...,1];m=np.maximum(1-ss(-.01,.05,g),ss(-.22,-.02,b[...,2]-b[...,0]))
    if W is not None:w=np.maximum(W[...,0]-W[...,1],.08);m=np.maximum(m,(1-ss(.42*w,.72*w,g))*(1-ss(.70,.84,b.max(-1))))
    return m
EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
MX=(np.where(X<0,-X,np.where(X>480,960-X,X))+48)*1.5-.5;MY=(np.abs(Y)+104)*1.5-.5
def ripples(t):
    """the soft light lines of the water just inside the video, mirrored outward (nothing with a clear outline: no socks, bubbles, sign)"""
    O=water(t);h=lp(O,.9)-lp(O,5.);e=cv2.dilate(lp(np.abs(O-lp(O,2.5)).mean(-1),.8),EL(21));h=h*lp(1-ss(.022,.040,e),4.)[...,None];return cv2.remap(h,MX.astype(np.float32),MY.astype(np.float32),cv2.INTER_LINEAR).clip(-.06,.06)
def src(R,f):
    """picture f with how much of each place is ring (gold, dark rim, lamps) and not water"""
    k=(f,R['ts'])
    if k not in TOPIC:
        if len(TOPIC)>6:TOPIC.pop(next(iter(TOPIC)))
        s,a,u,v=place(R,f);b=lp(pic(f),.8);q=np.hypot(X-u,Y-v)/(R['rb']*s);m=ss(-.27,-.05,b[...,2]-b[...,0])*ss(.815,.865,q)*(1-ss(1.25,1.33,q))*(Y>1.5)*(X>1.5)*(X<478.5);TOPIC[k]=m.astype(np.float32)
    return pic(f),TOPIC[k]
def ringpart(R,t):
    """the ring of the owner's video in picture t: colour, how solid. Upper part from picture ts, the sides from ts-3 (there they are still inside the video), the lowest part is the upper one mirrored"""
    s,a,u,v=place(R,t);c_,s_=np.cos(a),np.sin(a);dx,dy=(X-u)/s,(Y-v)/s;x0,y0=c_*dx+s_*dy,-s_*dx+c_*dy;g=np.abs(np.rad2deg(np.arctan2(x0,-y0)));w_=[1-ss(48,56,g),ss(48,56,g)*(1-ss(118,127,g)),ss(118,127,g)];col=0;al=0
    for f,w,m in ((R['ts'],w_[0],1),(R.get('side',R['ts']-3),w_[1],1),(R.get('side',R['ts']-3),w_[2],-1)):
        if w.max()<=0:continue
        P,A=src(R,f);s2,a2,u2,v2=place(R,f);c2,s2_=np.cos(a2),np.sin(a2);yy=y0*m;xs=u2+s2*(c2*x0-s2_*yy);ys=v2+s2*(s2_*x0+c2*yy);mx,my=((xs+48)*1.5-.5).astype(np.float32),((ys+104)*1.5-.5).astype(np.float32);A=cv2.remap(A,mx,my,cv2.INTER_LINEAR);col=col+cv2.remap(P,mx,my,cv2.INTER_LINEAR)*(A*w)[...,None];al=al+A*w
    return col/np.maximum(al,1e-4)[...,None],np.clip(al,0,1)
def clean_after(R):
    """the first picture after the ring in which nothing of it is left in the strips"""
    b=None
    for t in range(R['ts']+4,min(R['ts']+(11 if R['ts'] not in (157,166,229,241) else 8 if R['ts']!=166 else 6),361)):
        z=melted(pic(t));e=float(z[(Y<0)].mean())+float(z[OUT&(Y>=0)&(Y<700)].mean())*.5+.0012*(t-R['ts'])
        if b is None or e<b[0]:b=(e,t)
    return b[1]
FARP=(240.,320.)
def flowk(a,b):
    """how much the water grows in one picture, seen inside the video"""
    c=FARP;A,B=lp(pic(a),1.5),lp(pic(b),1.5);m=((X>8)&(X<472)&(Y>8)&(Y<230)&(np.hypot(X-c[0],Y-c[1])>120)).astype(np.float32);q=np.s_[::3,::3];o=[]
    for k in np.arange(1.,1.09,.01):
        xs,ys=c[0]+(X-c[0])[q]*k,c[1]+(Y-c[1])[q]*k;v=cv2.remap(B,((xs+48)*1.5-.5).astype(np.float32),((ys+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR);w=m[q]*((ys>2)&(xs>2)&(xs<478));o.append(((np.minimum((v-A[q])**2,.05).sum(-1)*w).sum()/w.sum(),k))
    return float(min(o)[1])
def pull(img,w,levels=9):
    """calm fill: every place takes the colours of the nearest trusted places"""
    h0,w0=w.shape;w1,h1=w0//3,h0//3;I=cv2.resize(img*w[...,None],(w1,h1),interpolation=cv2.INTER_AREA);A=cv2.resize(w,(w1,h1),interpolation=cv2.INTER_AREA);st=[(I,A)]
    for _ in range(levels):
        if min(I.shape[:2])<4:break
        I=cv2.pyrDown(I);A=cv2.pyrDown(A);st.append((I,A))
    I,A=st[-1];o=I/(A[...,None]+1e-4)
    for I,A in st[-2::-1]:
        o=cv2.pyrUp(o,dstsize=(I.shape[1],I.shape[0]));o=cv2.GaussianBlur(o,(0,0),1.2);a=np.minimum(A*3.,1.)[...,None];o=o*(1-a)+I/(A[...,None]+1e-4)*a
    return cv2.resize(o,(w0,h0),interpolation=cv2.INTER_CUBIC)
def near_water(O):
    """the colour of the water beside the edge, carried outward (seen only inside the owner's video, without gold and lamps)"""
    return lp(pull(O,(INN*(1-melted(O))).astype(np.float32)),6.)
def fill(O,m,bad,t):
    """calm water in the colours beside it, with soft real ripples"""
    near=np.where(OUT,1.,(DI>-60)*1.);return pull(O,((1-np.clip(bad*1.6,0,1))*near).astype(np.float32))+ripples(t)
def paint(R,t,tc,h):
    """the outside of picture t: the water that is there stays, only the melted ring goes out of it, and the video's own ring goes in. Also gives how much of each place is ring"""
    c=FARP;O=pic(t);s,a,u,v=place(R,t);r=R['rb']*s;d=np.hypot(X-u,Y-v);q=d/r;tp=R['ts']-1;here=r*.8<560
    lag=R['rb']*(place(R,t-2)[0]*.5+place(R,t-3)[0]*.5) if t>R['ts']+2 else R['rb']*place(R,R['ts']-1)[0]*.95              # the old ring in the strips came two to three pictures behind
    M=melted(O,near_water(O));old=np.clip(lp(cv2.dilate(M.astype(np.float32),EL(25)),6.)*1.5,0,1)*ss(lag*.74,lag*.82,d);zone=ss(.80,.87,q)*(1-ss(1.36,1.50,q)) if here else 0*q;m=np.maximum(old,zone)
    bad=np.maximum(np.where(OUT,m,0),cv2.dilate((M*(d>r*.78)).astype(np.float32),EL(29)));P=fill(O,m,bad,t)
    if here:k=ss(.98,1.04,q)[...,None];P=P*(1-k)+warp(tp,c,h**(tp-t))*k                                                     # water in front of the ring: from the picture before
    N=O*(1-m[...,None])+P*m[...,None];a=np.zeros(X.shape,np.float32)
    if here:col,a=ringpart(R,t);N=N*(1-a[...,None])+col*a[...,None]
    return N,a
WIPE={37:0,38:0,39:0,267:1,268:2,279:1,280:1,291:1,292:1}                    # the doorway's ring and the rainbow rings stayed in the strips too long (0: gold, 1: rainbow colours, 2: only its light)
ARC={267:285,268:300,279:285,280:305}                                    # the thin rainbow arc in these pictures: up to here nothing is wiped
def wipe(t):
    O=pic(t);W=near_water(O);M=melted(O,W) if WIPE[t]==0 else ss(.07,.16,np.abs(lp(O,2.)-W).max(-1));m=np.clip(lp(cv2.dilate((M*OUT).astype(np.float32),EL(25)),6.)*1.5,0,1)*(1-ss(330,420,Y))*ss(ARC.get(t,0),ARC.get(t,0)+30,np.hypot(X-240,Y-305))*(WIPE[t]<2);bad=np.where(OUT,m,0);P=fill(O,m,bad,t);return O*(1-m[...,None])+P*m[...,None],np.zeros(X.shape,np.float32)
SIDE=np.exp(-np.hypot(np.maximum(np.maximum(-X,X-480),0),np.maximum(-Y,0))/34.)*OUT
def seamed(N,t):
    """at the edge of the owner's video the new strips take on its light (every place from the nearest place of the edge, also round the corners; water from water, ring from ring). The first few pixels are the video itself, mirrored: no line"""
    N,a=N;O=pic(t);y0,x0,x1=156,72,791;M=melted(O);n=1428-y0;w=x1+1-x0
    path=lambda v:np.concatenate([v[y0:,x0+1:x0+7].mean(1)[::-1],v[y0+1:y0+7,x0:x1+1].mean(0),v[y0:,x1-6:x1].mean(1)]);G=lambda v:cv2.GaussianBlur(v[None],(0,0),9)[0].reshape(len(v),-1)                       # up the left side, along the top, down the right side
    yi=np.clip(np.arange(1428)-y0,0,n-1)[:,None];xi=np.clip(np.arange(864)-x0,0,w-1)[None];k=np.clip(np.where(X<0,np.where(Y<0,n,n-1-yi),np.where(X>480,np.where(Y<0,n+w-1,n+w+yi),n+xi)).astype(int),0,2*n+w-1);D=np.zeros_like(N)
    for ok,where,most,few in (((1-np.clip(M*1.5,0,1))*(1-np.clip(a*2,0,1)),1-a,.14,.05),(np.clip(M*1.3-.3,0,1)*np.clip(a*1.5-.5,0,1),a,.36,.14)):
        e=(O-N)*ok[...,None];D+=(G(path(e))/(G(path(ok[...,None]))+few)).clip(-most,most)[k]*(SIDE*where)[...,None]
    N=N+D;ox=np.where(X<0,1.2,np.where(X>480,-1.2,0));oy=np.where(Y<0,1.2,0);mir=cv2.remap(O,(MX+ox).astype(np.float32),(MY+oy).astype(np.float32),cv2.INTER_LINEAR);q=((1-ss(.3,4.5,DI))*OUT)[...,None];N=N*(1-q)+mir*q
    low=((1-ss(690,730,Y))*OUT)[...,None];return N*low+O*(1-low)                    # the video itself stays untouched up to its last pixel
def todo():
    for R in json.load(open(G_+'ringtop.json')):
        tc=clean_after(R);h=flowk(tc,min(tc+1,360))
        for t in range(R['ts']+1,tc):yield R,t,tc,h
    for t in WIPE:yield None,t,0,0
def make(R,t,tc,h):return seamed(wipe(t) if R is None else paint(R,t,tc,h),t)
if __name__=='__main__' and sys.argv[1]=='look':
    want=[int(v) for v in sys.argv[3:]];L=[]
    for R in json.load(open(G_+'ringtop.json')):
        if not any(R['ts']<t<R['ts']+10 for t in want):continue
        tc=clean_after(R);h=flowk(tc,min(tc+1,360));print(R['ts'],'clean',tc,'water',round(h,3),flush=True)
        for t in want:
            if R['ts']<t<R['ts']+10:
                O=pic(t);N=make(R,t,tc,h) if t<tc else O;v=np.vstack([cv2.resize(z[:900],None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA) for z in (O,N)]);v=(v.clip(0,1)*255).astype(np.uint8);cv2.putText(v,str(t),(5,20),0,.7,(255,255,255),2);L.append(v)
    cv2.imwrite(sys.argv[2],np.hstack(L),[1,90])
if __name__=='__main__' and sys.argv[1]=='prep':
    from multiprocessing import Pool
    def job(q):
        R,t,tc,h=q;N=make(R,t,tc,h);u=lambda v:(v.clip(0,1)*255+.5).astype(np.uint8);return t,u(cv2.resize(N[:168],(576,112),interpolation=cv2.INTER_AREA)),u(N[156:156+1272,:78]),u(N[156:156+1272,786:])
    Q=list(todo());o={}
    with Pool(int(os.environ.get('PARTS','3'))) as P:
        for t,a,b,c in P.imap(job,Q,chunksize=4):o[f't{t}'],o[f'l{t}'],o[f'r{t}']=a,b,c
    np.savez_compressed(G_+'ringtop.npz',**o);print(len(Q),'pictures',sorted({q[1] for q in Q}))
