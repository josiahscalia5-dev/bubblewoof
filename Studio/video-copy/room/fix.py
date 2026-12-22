# fix.py part parts [frames...] : takes his standing marks and wrong tints out of the clean worlds (cw0 -> cw)
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
import flat;from flat import *
flat.rd=rd=lambda f:cv2.imread(f'cw0/{f:03d}.png').astype(np.float32)/255
msk=lambda f:cv2.resize(cv2.imread(f'cw0/{f:03d}_m.png').astype(np.float32)/255,(576,716),interpolation=cv2.INTER_LINEAR)
def gold(a):                                                   # the big gold buttons (not the thin gold rings), their glassy middle included
    g=cv2.GaussianBlur(a,(0,0),2.);v=ss(.06,.20,g[...,2]-g[...,0]);v=v*ss(74,56,np.abs(xx-240.5))      # the buttons come down the middle of the slide
    v=cv2.morphologyEx(v,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    k=cv2.morphologyEx((v>.5).astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));o=np.zeros_like(k)
    cs,_=cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        x,y,w,h=cv2.boundingRect(c)
        if cv2.contourArea(cv2.convexHull(c))>260 and abs(x+w/2-288)<16: cv2.fillPoly(o,[cv2.convexHull(c)],1)
    return cv2.GaussianBlur(cv2.dilate(np.maximum(v,o.astype(np.float32)),np.ones((13,13),np.uint8)),(0,0),3.)
def prepare():
    o={}
    for n,L,ap,m in (('A',A,(240,324),(60,70,80)),('C',C,(240,316),(290,320,350))):
        t=np.stack([rd(f) for f in L]).mean(0);k=np.mean([msk(f) for f in m],0);D,b=marks(t,k[...,0],k[...,1],ap)
        an=np.degrees(np.arctan2(yy-ap[1],xx-ap[0]))-90;inner=(1-ss(17.5,22.5,np.abs(an)))*ss(60,110,np.hypot(xx-ap[0],yy-ap[1]))
        # frozen streaks: the average must be even across the slide too
        r=np.hypot(xx-ap[0],yy-ap[1]);q=b;s=cv2.GaussianBlur(q,(0,0),sigmaX=NA*5/180,sigmaY=.01)
        e=cv2.remap(q-s,((an+90)/180*(NA-1)).astype(np.float32),((np.log(np.maximum(r,R0))-np.log(R0))/(np.log(R1)-np.log(R0))*(NR-1)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        o[n]=(D+.8*e*inner[...,None]).astype(np.float32)
    def low(f,D):
        a=rd(f);m=msk(f);g=gold(a);a=a-D*m[...,:1]*(1-g[...,None]);q=cv2.erode(m[...,1],np.ones((9,9)))*(1-g);return tone(a,q)
    o['RA']=np.median([low(f,o['A']) for f in (44,47,56,59,62,72,75,78,87,90,92)],0).astype(np.float32)
    o['RC']=np.median([low(f,o['C']) for f in (293,294,295,296,325,326,328,329,346)],0).astype(np.float32)
    np.savez('fix.npz',**o)
def tone(a,q,s=13): return (cv2.GaussianBlur(a*q[...,None],(0,0),s)+1e-3*a)/(cv2.GaussianBlur(q,(0,0),s)[...,None]+1e-3)
STAND=((36,0),(39,1),(107,1),(114,0),(134,0),(135.5,1),(143,1),(145,0),(285,0),(287,.6),(291,1),(309,1),(310.5,0),(317,0),(319,1),(334,1),(335.5,0),(343,0),(346,1),(361,1))
TINT=((93,0),(95,1),(108,1),(113,0),(293,0),(296,1),(308,1),(310.5,0),(316,0),(318,1),(333,1),(335.5,0),(345,0),(347,1),(361,1))
SIDE=((37,0),(40,1),(106,1),(112,0),(134.5,0),(136.5,1),(144,1),(146,0),(292,0),(296,1),(306,1),(309,0),(317,0),(319,1),(330,1),(333,0),(344,0),(347,1),(361,1))
FOG=((222,0),(226,1),(238,1),(245,0))                          # inside the small ring: the same deep blue as the water one can really see there
E=lambda T,f:float(np.interp(f,[p[0] for p in T],[p[1] for p in T],left=0,right=T[-1][1]))
def fix(f,o):
    a=rd(f);k1,k2=E(STAND,f),E(TINT,f)
    k3=E(SIDE,f)
    if 222<f<245:
        m=msk(f);k=E(FOG,f);lamp=ss(-.06,.08,cv2.GaussianBlur(a,(0,0),1.5)[...,2]-cv2.GaussianBlur(a,(0,0),1.5)[...,0]);lamp=cv2.dilate(lamp,np.ones((5,5)))
        sl=cv2.GaussianBlur(m[...,1],(0,0),2.);air=(1-sl)*(yy<560);q=(1-ss(.02,.3,m[...,0]))*air*(1-lamp);w=m[...,0]*air
        L=(cv2.GaussianBlur(a*q[...,None],(0,0),34)+1e-5*a)/(cv2.GaussianBlur(q,(0,0),34)[...,None]+1e-5);C=(cv2.GaussianBlur(a*(air*(1-lamp)+1e-3)[...,None],(0,0),9))/(cv2.GaussianBlur(air*(1-lamp)+1e-3,(0,0),9)[...,None])
        return (a+(L-C)*(k*w*(1-lamp*.85))[...,None]).clip(0,1),None
    if k1<=0 and k2<=0 and k3<=0: return None,None
    m=msk(f);g=gold(a);n='A' if f<200 else 'C';free=(1-g)*m[...,0]
    a=a-o[n]*(free*k1)[...,None]
    if k2>0:
        q=cv2.erode(m[...,1],np.ones((9,9)))*(1-g);L=tone(a,q);w=free*m[...,1]*k2
        a=a+(o['R'+n]-L)*w[...,None]
    M=None
    if k3>0:                                                   # even water along both inner edges of the slide, where his hat, arms and feet were
        S=cv2.GaussianBlur(m[...,1],(0,0),1.);di=cv2.distanceTransform((S>.5).astype(np.uint8),cv2.DIST_L2,5)
        ring=134<f<147;z=ss(390,406,yy)*(1-ss(604,652,yy)) if ring else ss(520,548,yy)*(1-ss(604,652,yy))
        band=(1-ss(24,44,di))*ss(.25,.75,S)*z*k3*(1-g)
        q=ss(28,46,di)*ss(.6,.95,m[...,0])*(1-g);L=tone(a,q,15);d=a-cv2.GaussianBlur(a,(0,0),7);keep=(.15 if ring else .4)
        a=a*(1-band[...,None])+(L+keep*d.clip(-.06,.06))*band[...,None]
        M=np.maximum(m[...,0],band*ss(0,6,di))
    return a.clip(0,1),M
if __name__=='__main__':
    if sys.argv[1]=='prepare': prepare();sys.exit()
    p,n=int(sys.argv[1]),int(sys.argv[2]);o=np.load('fix.npz');o={k:o[k] for k in o.files};cv2.setNumThreads(1)
    for f in [int(v) for v in sys.argv[3:]] or range(361):
        if f%n!=p: continue
        a,M=fix(f,o);k=cv2.imread(f'cw0/{f:03d}_m.png')
        if M is not None: k[...,0]=(cv2.resize(M,(k.shape[1],k.shape[0]),interpolation=cv2.INTER_AREA)*255+.5).astype(np.uint8)
        cv2.imwrite(f'cw/{f:03d}_m.png',k)
        if a is None: cv2.imwrite(f'cw/{f:03d}.png',cv2.imread(f'cw0/{f:03d}.png'))
        else: save(f'cw/{f:03d}.png',a)
