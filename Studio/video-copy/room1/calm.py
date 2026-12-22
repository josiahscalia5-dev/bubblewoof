# calm.py : Room 1's world without him and his wake.
#   python3 -I calm.py det a b        glints and ripples of the calm water in pictures a..b-1 -> det/NNN.npy (colour minus its surroundings, and where it is really calm water)
#   python3 -I calm.py look out f...  previews
# Calm water = its plain colour (taken from this picture's calm places and from the dark water between the foam) + the video's own ripples,
# which are carried along by the measured motion (flow.py): what is hidden now was open water a few pictures earlier.
import sys
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
from rl import *
import flow
from flow import HZ,PW as POW,C,SX,BD,N
EXT='ext2' if len(os.listdir('ext2'))>=331 else 'ext'
PX0,PY0,PW_,PH_=-48,300,576,716
yy,xx=np.mgrid[0:PH_,0:PW_].astype(np.float32);xx+=PX0+.5;yy+=PY0+.5
LUM=np.array([.114,.587,.299],np.float32);E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def patch(f): return samp(cv2.GaussianBlur(cv2.imread(f'{EXT}/{f:03d}.png').astype(np.float32)/255,(0,0),.5),xx,yy,K,-MX,-MT,cv2.INTER_LINEAR)
def him(f): return cv2.remap(cv2.imread(f'mat/{f:03d}.png',0).astype(np.float32)/255,(xx-HX)*1.6-.5,(yy-HY)*1.6-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
# far edge of the water: in the middle behind him, at the left and at the right border
RIMM=np.array([(0,300),(60,325),(90,340),(100,348),(105,360),(110,372),(115,382),(120,388),(125,400),(130,414),(135,431),(140,445),(147,455),(154,438),(161,416),(168,400),(175,378),(182,368),(190,362),(210,345),(331,345)],float)
RIMB=np.array([(0,441,419),(48,429,419),(90,441,449),(144,441,426),(168,460,467),(204,468,470),(240,482,484),(300,500,500),(331,500,500)],float)
def rim(f):
    m=np.interp(f,RIMM[:,0],RIMM[:,1]);l,r=(np.interp(f,RIMB[:,0],RIMB[:,i]) for i in(1,2));u=(xx-240)/240
    e=np.where(u<0,m+(l-m)*np.abs(u)**1.0,m+(r-m)*np.abs(u)**1.0)
    return np.maximum(e,m if f>=110 and f<=170 else 0)
# --- his wake: everything below its upper edge moves with him
def edge(f):
    """upper edge of the wake at every x"""
    d=np.maximum(np.abs(xx-240)-88,0);w=float(ss(196,214,np.float32(f)));a=(505+23*w)+d*(.90+.06*w)
    if f<26: b=np.interp(f,(0,14,26),(533,518,505))+d*np.interp(f,(0,12,26),(.02,.12,.90));a=np.minimum(a,b) if f<20 else b
    return a
SPL=(183,207)                                                   # the big splash of the first ring: water everywhere, it belongs to the world
def splash(f): return float(np.interp(f,(181.5,184.5,199,207),(0,1,1,0)))
def rainbow(f):
    """1 on his rainbow trail (only after the first ring)"""
    if f<184: return np.zeros_like(xx)
    s=SEAT[f];d=yy-s[1];c=s[0]+(240-s[0])*np.clip(d/330,0,1);h=52+np.maximum(d,0)*.205
    return ((1-ss(h*.98,h*1.16,np.abs(xx-c)))*ss(-22,-4,d)).astype(np.float32)
SEAT=np.load('seat.npy') if os.path.exists('seat1.ok') else None
TR=None
ARR=dict(A=31,B=45,C=60,D=70,E=82.5,F=94,G=103.5,H=114,I=120.5,J=128.5,K=137.5)        # when each of the video's own gold buttons reaches him
def tracks():
    """place of each floating gold button in every picture, from where it was seen last on by the motion rules"""
    global TR
    if TR is None:
        T=np.load('gold2.npy');end=dict(A=(24,43,549),B=(42,77,538),C=(41,216,413),D=(56,262,430),E=(66,250,414.5),F=(72,245.5,394.5),G=(88,221.5,422),H=(96,236,411),I=(106,227.5,420),J=(114,231,416),K=(120,235.5,402));TR={}
        for i,k in enumerate(end):
            q=T[T[:,0]==i];t,x,y=end[k];o={int(r[1]):(r[2],r[3]) for r in q if r[1]<=t}
            for n in range(1,60):
                if t+n>=N: break
                X,Y=flow.fore(t,x,y,n);o[t+n]=(float(X),float(Y))
            TR[k]=o
    return TR
def buttons(f,which=None,grow=1.):
    """1 on the gold buttons that float on the water in picture f"""
    o=np.zeros_like(xx)
    for k,t in tracks().items():
        if f not in t or (which is not None and k not in which): continue
        x,y=t[f];r=(y-HZ)*.29*grow;o=np.maximum(o,1-ss(.92,1.12,np.hypot((xx-x)/(r+1.5),(yy-y+.05*r)/(r*.72+1.5))))
    return o
RINGW=[(172,184),(211,221),(230,241),(250,263),(266,279),(283,296),(312,331)];BURST=[(43,54),(66,79),(94,102),(112,141)]
inw=lambda f,L:any(a<=f<=b for a,b in L)
def calm_mask(f):
    """1 where picture f shows calm open water (its glints count as water; walls of water, rings and golden bursts do not)"""
    A=cv2.dilate((him(f)>.05).astype(np.float32),E(5));e=edge(f);m=(yy>rim(f)+10)*(yy<e-np.interp(f,(0,14,30),(12,16,20)))*(1-A)
    if splash(f)>0: m=m*(np.abs(xx-240)<62)*(yy<400)                                   # between the walls of water
    O=patch(f);bad=np.zeros_like(xx)
    if inw(f,RINGW): L=lp(O,2.5);v=L.max(-1);bad=np.maximum(bad,((v>.86)|((v-L.min(-1)>.5)&(v>.72)&(L[...,0]-L[...,2]<.3))|((L[...,2]>.6)&(L[...,0]>.6))))
    if inw(f,BURST): L=lp(O,2.);bad=np.maximum(bad,(L[...,2]>.72)&(L[...,2]-L[...,0]>.18))
    bad=cv2.dilate(bad.astype(np.uint8),E(5)).astype(np.float32)
    return lp((m*(1-bad)).astype(np.float32),3.),O
def nmean(a,w,sx,sy):
    n=cv2.GaussianBlur(w,(0,0),sigmaX=sx,sigmaY=sy)+1e-4;return np.dstack([cv2.GaussianBlur(a[...,i]*w,(0,0),sigmaX=sx,sigmaY=sy)/n for i in range(a.shape[2])])
def det(f):
    m,O=calm_mask(f);g=buttons(f,grow=1.15);w=(m*(1-g)).astype(np.float32);r=nmean(O,w,26.,13.);d=(O-r)*(1-g)[...,None]
    ok=ss(.3,.95,m);np.save(f'det/{f:03d}.npy',np.dstack([d.clip(-.35,.5)*ok[...,None],ok]).astype(np.float16))
DET={}
def getdet(f):
    if f not in DET:
        if len(DET)>90: DET.pop(next(iter(DET)))
        DET[f]=np.load(f'det/{f:03d}.npy').astype(np.float32)
    return DET[f]
BAD=[(174,208),(214,220),(232,239),(253,261),(269,277),(286,293)]               # rings and splash pass the line beside him: take the pictures next to them
def good(s):
    s=int(s)
    if s<50: s=(s+440)%88;s=60+(s if s<44 else 87-s)                              # soap bubbles float past the line at the start: take the river a little later instead
    for _ in range(3):
        for a,b in BAD:
            if a<=s<=b: s=a-1-(s-a)
    return min(max(s,0),N-1)
def speed(i): return (C[i],SX[i]) if i>=0 else (C[24]*1.,0.)
RSL=((0,180,215,331),(206,206,238,238))                                                                          # the line beside him (distance below the horizon) where calm water is always to be seen
def ripples(f):
    """the calm water's own ripples in picture f, everywhere"""
    q=2;h,w=PH_//q,PW_//q;Y=yy[::q,::q]+.5;X=xx[::q,::q]+.5;r=np.maximum(Y-HZ,2.).astype(np.float64);x=X.astype(np.float64)
    out=np.zeros((h,w,3),np.float32);acc=np.zeros((h,w),np.float32);o2=np.zeros((h,w,3),np.float32);a2=np.zeros((h,w),np.float32)
    lim=getdet(0).shape
    for n in range(0,150):
        i=f-n;s=good(i)
        D=getdet(i) if i>=0 else getdet(s)
        # 1. straight back until it is open water
        todo=acc<.99
        if n==0: vis=0
        if i>=-45:
            sm=cv2.remap(D,(x-PX0-.5).astype(np.float32),(r+HZ-PY0-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
            ok1=0. if inw(i,BAD) else 1.;a=sm[...,3]*(1-acc)*ok1;out+=sm[...,:3]*(1-acc)[...,None]*ok1;acc+=a
        # 2. along the line beside him, moved to the middle
        D=getdet(s)
        RS=float(np.interp(max(i,0),*RSL));c=speed(i)[0];dr=c*RS**POW;z=np.clip(1-np.abs((r-RS)/dr-.5+.5)/1.,0,1).astype(np.float32)
        if (z>0).any():
            sx=240+175+(x-240)*.70;sm=cv2.remap(D,(sx-PX0-.5).astype(np.float32),(r+HZ+4-PY0-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
            o2+=sm[...,:3]*z[...,None];a2+=z
        if r.max()<112: break
        c,sX=speed(i);k=(r**(1-POW)+(POW-1)*c)**(1/(1-POW));x=240+(x-240)*k/r+sX*BD(r);r=k
    r0=np.maximum(Y-HZ,1.);mid=(1-ss(.42,.62,np.abs(X-240)/r0))*ss(245,300,r0);mid=np.maximum(mid,(1-acc)*(a2>.3))
    o1=out/np.maximum(acc,.35)[...,None];o2=o2/np.maximum(a2,.6)[...,None]
    lum=lambda a:(a@LUM)[...,None]
    o2=lum(o2).clip(-.08,.13)*np.array([.92,1.,1.],np.float32)*.62+(o2-lum(o2)).clip(-.12,.12)*.2                  # under his wake only quiet ripples: strong lights there would shine through the foam
    lowq=(ss(255,330,r0)*(1-ss(.62,.95,np.abs(X-240)/r0)))[...,None];o1=o1*(1-lowq)+(lum(o1).clip(-.08,.13)*.62+(o1-lum(o1))*.2)*lowq
    o=o1*(1-mid[...,None])+o2*mid[...,None];return cv2.resize(o,(PW_,PH_),interpolation=cv2.INTER_CUBIC),cv2.resize(acc,(PW_,PH_)),cv2.resize(mid.astype(np.float32),(PW_,PH_))
def pull(img,w,aspect=1.6,levels=8):
    """smooth fill: every point takes the colour of the nearest trusted places"""
    h0,w0=w.shape;w1=max(8,int(round(w0/aspect)));I=cv2.resize(img*w[...,None],(w1,h0),interpolation=cv2.INTER_AREA);A=cv2.resize(w,(w1,h0),interpolation=cv2.INTER_AREA);st=[(I,A)]
    for _ in range(levels):
        if min(I.shape[:2])<4: break
        I=cv2.pyrDown(I);A=cv2.pyrDown(A);st.append((I,A))
    I,A=st[-1];o=I/(A[...,None]+1e-4)
    for I,A in st[-2::-1]:
        o=cv2.pyrUp(o,dstsize=(I.shape[1],I.shape[0]));o=cv2.GaussianBlur(o,(0,0),1.2);a=np.minimum(A*3.,1.)[...,None];o=o*(1-a)+I/(A[...,None]+1e-4)*a
    return cv2.resize(o,(w0,h0),interpolation=cv2.INTER_CUBIC)
def bare(O,allow,sel=.05):
    """how much each place is plain water: dark compared with what is around it"""
    L=cv2.GaussianBlur(O@LUM,(0,0),2.);big=np.where(allow>.5,L,9.).astype(np.float32);m=cv2.erode(big,np.ones((31,61),np.uint8));ok=(m<5).astype(np.float32);m=np.where(m<5,m,0)
    ref=cv2.GaussianBlur(m,(0,0),16)/(cv2.GaussianBlur(ok,(0,0),16)+1e-4);return np.exp(-(np.maximum(L-ref-.015,0)/sel)**2)*allow
def base(f):
    m,O=calm_mask(f);g=buttons(f,grow=1.25);A=cv2.dilate((him(f)>.05).astype(np.float32),E(7));low=ss(4,16,yy-edge(f))*(1-A)*(1-rainbow(f))*(yy<1012)
    w=m*(1-g)+.5*bare(O,(low>.9).astype(np.float32),.045);b=pull(O,w.astype(np.float32));return nmean(b,np.ones_like(m),14.,14.),O,w
if __name__=='__main__':
    if sys.argv[1]=='look':
        r=[]
        for f in [int(v) for v in sys.argv[3:]]:
            b,O,w=base(f);d,acc,mid=ripples(f);v=np.hstack([O,np.repeat(w[...,None],3,2),b,b+d,np.dstack([acc,mid,acc*0])]);v=cv2.resize(v,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA);v=(v.clip(0,1)*255).astype(np.uint8);cv2.putText(v,str(f),(5,20),0,.7,(255,255,255),2);r.append(v)
        cv2.imwrite(sys.argv[2],np.vstack(r),[1,88])
    if sys.argv[1]=='det':
        os.makedirs('det',exist_ok=True)
        for f in range(int(sys.argv[2]),int(sys.argv[3])): det(f)
