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
    for t in [t for t in (tc-1,tc-2,tc+1,tc+2,tc+3) if t in T+[ts]]:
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
    if not only:json.dump(o,open(G_+'ringtop.json','w'))
    for R in o:print(R['ts'],'middle',R['c'],'radius',R['rb'],'rays',R['n'],'off by',R['fit'],'| size',' '.join(f'{t}:{v[0]:.3f}({v[1]*57.3:+.1f} {v[2]:.0f},{v[3]:.0f})e{R["err"].get(t,R["err"].get(int(t),0))}' for t,v in R['at'].items()),'| then',' '.join('%d:%.0f'%(t,R['rb']*place(R,t)[0]) for t in range(R['ts']+2,R['ts']+6)))
# ---- painting
OUT=(X<0)|(X>480)|(Y<0)                                             # everything outside the owner's video
DI=np.maximum(np.maximum(-X,X-480),-Y)                              # how far outside
TOPIC={}
def ringness(a,x,y,c,r):
    """how much of each place is ring (gold, dark rim, lamps) and not water, only near the ring"""
    b=lp(a,.8);q=np.hypot(x-c[0],y-c[1])/r;return ss(-.27,-.05,b[...,2]-b[...,0])*ss(.80,.88,q)*(1-ss(1.33,1.43,q))
def melted(a):
    """what is left of the old ring in the strips: gold, brown murk, greenish lamps"""
    b=lp(a,2.);d=b[...,2]-b[...,0];g=ss(.80,.90,b[...,1])*ss(.30,.45,b[...,2])*ss(-.10,.0,b[...,1]-b[...,0]);return np.maximum(ss(-.34,-.20,d),g)
def warp(f,c,k):return at(f,c[0]+(X-c[0])*k,c[1]+(Y-c[1])*k)
def ringpart(R,t):
    """the ring of the owner's video in picture t: colour, how solid. Upper part from ts, the sides from two pictures earlier (there the sides are still inside the video), the lower half is the upper one mirrored"""
    c=R['c'];col=0;al=0;side=np.abs(np.rad2deg(np.arctan2(X-c[0],np.abs(Y-c[1]))));w2=ss(50,58,side)
    for ts,w in ((R['ts'],1-w2),(R['ts']-3,w2)):
        g=growth(R,t)/growth(R,ts);xs=c[0]+(X-c[0])/g;ys=c[1]-np.abs(Y-c[1])/g;v=at(ts,xs,ys)
        if (ts,R['ts']) not in TOPIC:
            if len(TOPIC)>6:TOPIC.pop(next(iter(TOPIC)))
            TOPIC[ts,R['ts']]=ringness(pic(ts),X,Y,c,R['r']*growth(R,ts))*(Y>1.5)*(X>1.5)*(X<478.5)
        a=cv2.remap(TOPIC[ts,R['ts']].astype(np.float32),((xs+48)*1.5-.5).astype(np.float32),((ys+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR);col=col+v*(a*w)[...,None];al=al+a*w
    return col/np.maximum(al,1e-4)[...,None],np.clip(al,0,1)
def clean_after(R):
    """the first picture after the ring in which nothing of it is left in the strips"""
    b=None
    for t in range(R['ts']+4,min(R['ts']+10,360)):
        if R['r']*growth(R,t)*.84<545 and t<R['ts']+6:continue
        e=float(melted(pic(t))[OUT&(Y<700)].mean())+.004*(t-R['ts'])
        if b is None or e<b[0]:b=(e,t)
    return b[1]
def flowk(R,a,b):
    """how much the water grows in one picture, seen inside the video"""
    c=R['c'];A,B=lp(pic(a),1.5),lp(pic(b),1.5);m=((X>8)&(X<472)&(Y>8)&(Y<250)&(np.hypot(X-c[0],Y-c[1])>110)).astype(np.float32);q=np.s_[::3,::3];o=[]
    for k in np.arange(1.,1.13,.01):
        xs,ys=c[0]+(X-c[0])[q]*k,c[1]+(Y-c[1])[q]*k;v=cv2.remap(B,((xs+48)*1.5-.5).astype(np.float32),((ys+104)*1.5-.5).astype(np.float32),cv2.INTER_LINEAR);w=m[q]*((ys>2)&(xs>2)&(xs<478));o.append(((np.minimum((v-A[q])**2,.05).sum(-1)*w).sum()/w.sum(),k))
    return float(min(o)[1])
def paint(R,t,tc,h):
    """the outside of picture t"""
    c=R['c'];O=pic(t);r=R['r']*growth(R,t);q=np.hypot(X-c[0],Y-c[1])/max(r,1);tp=R['ts']-1
    Wi=warp(tc,c,h**(tc-t));Wo=warp(tp,c,h**(tp-t));k=ss(1.02,1.12,q)[...,None];Wt=Wi*(1-k)+Wo*k                         # water seen through the ring | water in front of it
    zone=ss(.74,.82,q)*(1-ss(1.45,1.60,q));old=np.clip(lp(cv2.dilate(melted(O).astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))),5.)*1.3,0,1)
    m=np.maximum(old,zone*1.);N=O*(1-m[...,None])+Wt*m[...,None];col,a=ringpart(R,t) if r*.8<560 else (0*O,0*q);N=N*(1-a[...,None])+col*a[...,None]
    return N,a,m
def seamed(N,t):
    """at the edge of the owner's video the new strips take on its light, and go over within two pixels"""
    O=pic(t);D=np.zeros_like(N);W_=np.zeros(N.shape[:2],np.float32)
    y0=156
    d=(O[y0+1:y0+7]-N[y0+1:y0+7]).mean(0);d=cv2.GaussianBlur(d[None],(0,0),12)[0].clip(-.12,.12);u=np.exp(-np.maximum(-Y[:y0],0)/30.);D[:y0]+=(d[None]*u[...,None]);W_[:y0]+=u
    for l,sl,e in ((True,np.s_[:,:72],np.s_[:,73:79]),(False,np.s_[:,792:],np.s_[:,785:791])):
        d=(O[e]-N[e]).mean(1);d=cv2.GaussianBlur(d[:,None],(0,0),12)[:,0].clip(-.12,.12);x=(np.maximum(-X,0) if l else np.maximum(X-480,0))[sl];u=np.exp(-x/30.);D[sl]+=d[:,None]*u[...,None];W_[sl]+=u
    N=N+D/np.maximum(W_,1)[...,None];k=ss(-1.6,.4,DI)[...,None];low=(1-ss(690,730,Y))[...,None];return N*k*low+O*(1-k*low)
def todo():
    for R in json.load(open(G_+'ringtop.json')):
        tc=clean_after(R);h=flowk(R,tc,min(tc+1,360))
        for t in range(R['ts']+1,tc):yield R,t,tc,h
if __name__=='__main__' and sys.argv[1]=='look':
    want=[int(v) for v in sys.argv[3:]];L=[]
    for R in json.load(open(G_+'ringtop.json')):
        if not any(R['ts']<t<R['ts']+10 for t in want):continue
        tc=clean_after(R);h=flowk(R,tc,min(tc+1,360));print(R['ts'],'clean',tc,'water',round(h,3),flush=True)
        for t in want:
            if R['ts']<t<R['ts']+10:
                O=pic(t);N=seamed(paint(R,t,tc,h)[0],t) if t<tc else O;v=np.vstack([cv2.resize(z[:900],None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA) for z in (O,N)]);v=(v.clip(0,1)*255).astype(np.uint8);cv2.putText(v,str(t),(5,20),0,.7,(255,255,255),2);L.append(v)
    cv2.imwrite(sys.argv[2],np.hstack(L),[1,90])
if __name__=='__main__' and sys.argv[1]=='prep':
    from multiprocessing import Pool
    def job(q):
        R,t,tc,h=q;N=seamed(paint(R,t,tc,h)[0],t);u=lambda v:(v.clip(0,1)*255+.5).astype(np.uint8);return t,u(cv2.resize(N[:168],(576,112),interpolation=cv2.INTER_AREA)),u(N[156:156+1272,:78]),u(N[156:156+1272,786:])
    Q=list(todo());o={}
    with Pool(int(os.environ.get('PARTS','3'))) as P:
        for t,a,b,c in P.imap(job,Q,chunksize=4):o[f't{t}'],o[f'l{t}'],o[f'r{t}']=a,b,c
    np.savez_compressed(G_+'ringtop.npz',**o);print(len(Q),'pictures',sorted({q[1] for q in Q}))
