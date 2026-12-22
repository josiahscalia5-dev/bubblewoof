# prop.py : his final cut-out for every picture -> mat/NNN.png
# Good pictures keep their own cut-out. In the others his outline is carried over from the neighbours on both sides
# (he hardly changes from one picture to the next) and only used where the picture's own cut-out ran out into the world.
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
N=512;E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
CH={}
def pic(f):                                                   # even light and contrast, so flashes do not matter
    if f not in CH:
        if len(CH)>12: CH.pop(next(iter(CH)))
        n=cv2.resize(raw(f)[HY:HY+320,HX:HX+320],(N,N),interpolation=cv2.INTER_CUBIC);g=n@np.array([.2,.4,.4],np.float32)
        m=lp(g,14);s=np.sqrt(np.maximum(lp((g-m)**2,14),1e-5));CH[f]=((g-m)/(s+.02)).clip(-3,3).astype(np.float32)
    return CH[f]
def first(f):
    a=cv2.imread(f'matte/{f:03d}.png',0).astype(np.float32)/255
    n,l,s,_=cv2.connectedComponentsWithStats((a>.12).astype(np.uint8))
    if n>2: k=1+s[1:,4].argmax();a=a*(cv2.dilate((l==k).astype(np.uint8),E(2)))
    if 230<=f<=249: a=np.maximum(a,feet(f))
    return a
def feet(f):                                                  # tucked-in feet during the drop: deeper pink than the rainbow
    n=cv2.resize(raw(f)[HY:HY+320,HX:HX+320],(N,N),interpolation=cv2.INTER_CUBIC);b,g,r=n[...,0],n[...,1],n[...,2]
    st=np.load('seat.npy')[f];dx=np.abs((xx+.5)/1.6+HX-st[0]);dy=(yy+.5)/1.6+HY-st[1]
    m=ss(.24,.34,r-g)*(1-ss(.40,.52,g))*ss(.02,.09,r-b)*(dx>20)*(dx<92)*(dy>-52)*(dy<12)
    m=cv2.morphologyEx(m.astype(np.float32),cv2.MORPH_CLOSE,E(3));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,E(4));return m
def carry(a,s,t):                                              # cut-out a of picture s moved to picture t
    S_,T=pic(s),pic(t);m=(cv2.erode(a,E(4))>.6).astype(np.uint8);W=np.eye(2,3,dtype=np.float32)
    # a rough place first: he can hop a good way from one picture to the next
    q4=lambda v,i=cv2.INTER_AREA:cv2.resize(v,(N//4,N//4),interpolation=i);m4=q4(m.astype(np.float32));R=9;ys,xs=np.nonzero(m4>.5);y0,y1,x0,x1=max(ys.min(),R),min(ys.max()+1,N//4-R),max(xs.min(),R),min(xs.max()+1,N//4-R)
    c=cv2.matchTemplate(q4(T)[y0-R:y1+R,x0-R:x1+R],q4(S_)[y0:y1,x0:x1],cv2.TM_CCORR_NORMED,mask=(m4[y0:y1,x0:x1]>.5).astype(np.float32));c=np.where(np.isfinite(c),c,-1)
    c=c-.0006*np.hypot(*np.mgrid[-R:R+1,-R:R+1]);iy,ix=np.unravel_index(c.argmax(),c.shape);W[0,2],W[1,2]=-(ix-R)*4,-(iy-R)*4;W0=W.copy()
    try: _,W=cv2.findTransformECC(T,S_,W,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,60,1e-5),m,5)
    except cv2.error: W=W0
    mx=W[0,0]*xx+W[0,1]*yy+W[0,2];my=W[1,0]*xx+W[1,1]*yy+W[1,2]
    if max(np.abs(mx-xx)[m>0].max(),np.abs(my-yy)[m>0].max())>60: mx,my=xx+W0[0,2],yy+W0[1,2]
    q=lambda v:((v+3)/6*255).clip(0,255).astype(np.uint8)
    Sw=cv2.remap(S_,mx,my,cv2.INTER_LINEAR);d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(1)
    fl=d.calc(q(T),q(Sw),None);in_=cv2.remap(cv2.erode(a,E(5)),mx,my,cv2.INTER_LINEAR)
    Sf=cv2.remap(Sw,xx+fl[...,0],yy+fl[...,1],cv2.INTER_LINEAR);e=lp(np.abs(Sf-T),3);w=(in_*np.exp(-(e/.55)**2)*(np.hypot(fl[...,0],fl[...,1])<14)).astype(np.float32)
    s1,s2=lp(w,7),lp(w,26);f1=np.dstack([lp(fl[...,i]*w,7) for i in(0,1)]);f2=np.dstack([lp(fl[...,i]*w,26) for i in(0,1)])
    g=(s1/(s1+.02))[...,None];f=f1/(s1[...,None]+1e-4)*g+(f2/(s2[...,None]+1e-3))*(1-g)
    x,y=xx+f[...,0],yy+f[...,1];X=mx+0;c=lambda m_:cv2.remap(m_.astype(np.float32),x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(a,c(mx),c(my),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
def colour(f):                                                # 1 where the picture has his colours (pinks and purples, also washed out by a flash)
    n=cv2.resize(raw(f)[HY:HY+320,HX:HX+320],(N,N),interpolation=cv2.INTER_CUBIC);n=lp(n,1.);b,g,r=n[...,0],n[...,1],n[...,2]
    return ss(.10,.20,r-g)*ss(-.10,-.02,b-g)
SE=np.load('seat.npy')
def fuse(own,P,f):
    """the picture's own cut-out, except where it runs out into the world (or misses him): there the carried one"""
    hard=(P>.5).astype(np.uint8);out=cv2.distanceTransform(1-hard,cv2.DIST_L2,5);ins=cv2.distanceTransform(hard,cv2.DIST_L2,5)
    ys=np.nonzero(hard[:,(np.abs(xx[0]-(SE[f,0]-HX)*1.6)<30)])[0];low=yy>(ys.max() if len(ys) else 440)-3      # below his bottom only the rainbow has his colours
    dx=np.abs(xx-(SE[f,0]-HX)*1.6);C=colour(f)*(~low)*(out<34)
    k=cv2.morphologyEx((C>.5).astype(np.uint8),cv2.MORPH_OPEN,E(4));k=k|(hard&(ins>4));n,l,s,_=cv2.connectedComponentsWithStats(k)
    if n>1: k=(l==1+s[1:,4].argmax()).astype(np.uint8)                                                         # only what hangs together with him
    keep=cv2.dilate(k,E(5))>0
    if own is None or own.sum()<8000:
        if ONLYCOL.get(f): return np.maximum(P,lp((k>0).astype(np.float32),1.2)*(out>0))
        return P
    sole=(dx>36)&(~low|(ins>0))&(yy>(ys.max() if len(ys) else 440)-85)
    bad=((own>.12)&(out>6)&~keep)|((own<.6)&(ins>6)&((C>.5)|sole|low))
    w=cv2.dilate(bad.astype(np.uint8),E(9)).astype(np.float32);w=lp(w,4)
    r=own*(1-w)+P*w;return r*np.maximum(1-ss(6,9,out),lp(keep.astype(np.float32),1.5)*(1-w))
ONLYCOL={253:1}
Q=None
def good_list():
    Q=np.vstack([np.load(p) for p in('q0.npy','q1.npy')]);F=Q[:,0].astype(int);area=Q[:,5]
    g=(Q[:,6]<=.02*area)&(Q[:,7]<=.035*area)&(area>16500)&(Q[:,8]>5000)&(Q[:,9]>5000)&np.isfinite(Q[:,1]);g|=(F<37)&(area>24000)&(area<36000)
    o=np.zeros(361,bool);o[F]=g
    for f in EXTRA_GOOD: o[f]=True
    for f in EXTRA_BAD: o[f]=False
    return o
EXTRA_GOOD=[148,156,157,158,255,256];EXTRA_BAD=[263,96,152,153,230,238,239,242,243,244,246,247,249]
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='test':               # how exact is it? carry 6 pictures along, compare with a good one
        for s in(40,64,88,137,168,186,200,214,230,280,291):
            a=first(s)
            for t in range(s+1,s+7): a=carry(a,t-1,t)
            b=first(s+6);u=(a>.5)^(b>.5);e,_=cv2.findContours((b>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);print(s,'mean edge error in video pixels',round(float(u.sum()/len(max(e,key=len))/1.6),2),flush=True)
        sys.exit()
    g=good_list();runs=[];f=0
    while f<361:
        if not g[f]:
            a=f
            while f<361 and not g[f]: f+=1
            runs.append((a,f-1))
        else: f+=1
    i,n=int(sys.argv[1]),int(sys.argv[2])
    if i==0:
        for f in range(361):
            if g[f]: cv2.imwrite(f'mat/{f:03d}.png',(first(f)*255+.5).astype(np.uint8))
        print('runs',runs,flush=True)
    runs=sorted(runs,key=lambda r:r[0]-r[1])[i::n]
    for a,b in runs:
        fw,bw={},{}
        if a>0:
            c=first(a-1)
            for t in range(a,b+1): P=carry(c,t-1,t);c=fuse(first(t),P,t);fw[t]=P
        if b<360:
            c=first(b+1)
            for t in range(b,a-1,-1): P=carry(c,t+1,t);c=fuse(first(t),P,t);bw[t]=P
        for t in range(a,b+1):
            if t in fw and t in bw: k=(t-a+1)/(b-a+2);P=fw[t]*(1-k)+bw[t]*k
            else: P=fw.get(t,bw.get(t))
            P=ss(.12,.88,P) if t in fw and t in bw else P
            cv2.imwrite(f'mat/{t:03d}.png',(fuse(first(t),P,t).clip(0,1)*255+.5).astype(np.uint8))
        print(a,b,'done',flush=True)
