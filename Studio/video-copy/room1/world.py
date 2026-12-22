# world.py : Room 1's clean world (calm.py's water, the video's own buttons and rings, and what is behind his hat) -> cw/NNN.png, cw/NNN_m.png
#   python3 -I world.py save part parts [first last]      python3 -I world.py look out f...   (video | clean | steered left | right | jump)
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from calm import *
import tall
RC=np.load('ringc.npy');RP=np.load('ringp.npy')
def ringband(f):
    a=np.zeros_like(xx);c=np.zeros(xx.shape+(3,),np.float32)
    for k,p,cx,cy,r in RC[RC[:,1]==f]:
        if r>1500 or r<40: continue
        u=np.hypot(xx-cx,yy-cy)/r;b=ss(.63,.73,u)*(1-ss(1.245,1.31,u));low=ss(120,330,yy-cy);col=np.stack([np.interp(u,RP[:,0],RP[:,1+i]) for i in range(3)],-1).astype(np.float32)
        col=col+(1-col)*(low*ss(1.05,1.18,u)*.75)[...,None];b=(b*(1-.12*low)).astype(np.float32);c=c*(1-b[...,None])+col*b[...,None];a=np.maximum(a,b)
    return a,c/np.maximum(a,1e-3)[...,None]
SPR=None
def sprite():
    """the video's own floating button, cut from the picture where it is near and whole"""
    global SPR
    if SPR is None:
        f=34;x,y=tracks()['B'][f];r=(y-HZ)*.29;im=cv2.imread(f'{EXT}/{f:03d}.png').astype(np.float32)/255;n=192;v,u=np.mgrid[0:n,0:n].astype(np.float32);u=(u+.5)/n*3-1.5;v=(v+.5)/n*3-1.5
        a=samp(im,x+u*r,y+v*r,K,-MX,-MT);g=a[...,2]-a[...,0];m=((g>.22)&(np.hypot(u/1.12,(v-.02)/.86)<1)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(6));k,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+s[1:,4].argmax()).astype(np.uint8)
        c=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];m=cv2.drawContours(m*0,[cv2.convexHull(max(c,key=len))],-1,1,-1);SPR=(a,cv2.GaussianBlur(cv2.erode(m,E(1)).astype(np.float32),(0,0),1.2))
    return SPR
import btnfit
BF=None
def draw_buttons(P,f):
    """the line of gold buttons goes on behind him until it reaches him, each exactly where the real one is (btnfit.py)"""
    global BF,SPR
    if BF is None: BF={(chr(65+int(r[0])),int(r[1])):r[2:5] for r in np.load('btnfit.npy')};SPR=btnfit.sprite()
    a,m,ray=SPR
    for (k,g),(x,y,r) in sorted(BF.items(),key=lambda e:e[1][1]):
        if g!=f or (k=='B' and f>=44) or f>=ARR.get(k,999)+(6 if k=='A' else 0): continue       # B is already glowing in picture 44; A never meets him
        c,q=btnfit.lay(a,m,x,y,r,xx,yy);l,_=btnfit.lay(ray,m,x,y,r,xx,yy);w=float(ss(345,362,y)) if k!='K' else 1.;P=P*(1-(q*w)[...,None])+c*(q*w)[...,None]+l*w
    return P
def clouds(f,O,A):
    """the foam clouds and big bubbles that lie on the water near the camera at the start: they stay where they are when he moves"""
    if f>22: return None
    L=lp(O,1.5);m=((L[...,2]>.50)&(L[...,0]>.55)&(L[...,1]>.42)&(L.max(-1)-L.min(-1)<.42)).astype(np.uint8);m=m*(np.abs(xx-240)>np.interp(yy,(600,700,850,1016),(150,165,170,170)))*(yy>674)
    k=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,E(4));o=cv2.morphologyEx(k,cv2.MORPH_OPEN,E(9));n,l,s,_=cv2.connectedComponentsWithStats(k);keep=np.unique(l[o>0]);big=np.isin(l,keep[keep>0]).astype(np.uint8)
    big=cv2.morphologyEx(cv2.dilate(big,E(4)),cv2.MORPH_CLOSE,E(10));return cv2.GaussianBlur(big.astype(np.float32),(0,0),2.2)*float(np.interp(f,(14,22),(1,0)))
def wk(f): return float(np.interp(f,(183,186,196.5,201.5,331),(1,0,0,1,1)))              # during the big splash there is no wake of his own
def lamaset(f):
    """how much of the place behind him comes from the free fill-in program (slow start, far edge of the water behind his hat, big splash)"""
    return float(np.interp(f,(0,44,54,103,109,331),(1,1,0,0,1,1)))
def clean(f):
    O=patch(f);A=him(f);wide=int(round(float(np.interp(f,(181,184,203,209),(7,15,15,7)))));Ag=cv2.GaussianBlur(cv2.dilate((A>.05).astype(np.float32),E(wide)),(0,0),2.5)
    b,_,w=base(f);d,acc,mid=ripples(f);P=(b+d).clip(0,1)
    cl=clouds(f,O,A)
    if cl is not None: P=P*(1-cl[...,None])+O*cl[...,None]
    ra,rc=ringband(f);P=P*(1-ra[...,None])+rc*ra[...,None]
    e=edge(f)-np.interp(f,(0,14,30),(12,15,20));Wk=ss(-8,9,yy-e)*wk(f);R=rainbow(f);M=np.maximum(np.maximum(Ag,Wk),R)
    l=lamaset(f)
    if l>0:
        W0=O*(1-np.maximum(Wk,R)[...,None])+P*np.maximum(Wk,R)[...,None];hole=(cv2.dilate((A>.05).astype(np.float32),E(wide+2))>.5).astype(np.float32)
        x0,y0,n=48,326,384;r=np.s_[y0-PY0:y0-PY0+n,x0-PX0:x0-PX0+n];L=W0.copy();L[r]=tall.lama(W0[r],hole[r])
        m0=float(np.interp(f,RIMM[:,0],RIMM[:,1]));lo=float(np.interp(f,(183,206,214,331),(900,900,500,500)));low=ss(545,600,yy) if f<60 else ss(m0+45,m0+85,yy) if f<183 else ss(lo,lo+60,yy);q=(l*(1-low))[...,None];P=np.where((Ag>.002)[...,None],P*(1-q)+L*q,P)
    if 43<=f<=66:                                          # the golden burst of button B on his left belongs to what moves with him: under it is calm water
        t=max(f-45,0);k=float(np.interp(f,(43,44,60,66),(0,1,1,0)));M=np.maximum(M,k*(1-ss(.62,1.,np.hypot((xx-(52-2.*t))/(165+4*t),(yy-(585+5*t))/(150+4*t))))*ss(6,40,yy-rim(f)))
    P=draw_buttons(P,f);keep=(1-ss(0.,.02,M))[...,None]
    P=O*keep+P*(1-keep);S=ss(6,26,yy-rim(f));return O,A,P.clip(0,1),M.clip(0,1).astype(np.float32),S.astype(np.float32)
# --- the game's own way of putting the layers together, for looking at the result here
def at_(img,X,Y,mode=cv2.BORDER_CONSTANT): return cv2.remap(img,(X-PX0-.5).astype(np.float32),(Y-PY0-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=mode)
def compose(f,ox,oy,parts,cam=.34,wet=1.):
    O,A,P,M,S=parts;W=O*(1-M[...,None])+P*M[...,None];s=SEAT[f];ap=(240.,283.)
    d=yy-s[1];at=(1-((O+.02)/(W+.02)).min(-1)).clip(0,1);dom=ss(-46,-22,d);up=ss(-172,-140,d);body=A<=.004;A2=np.where(body,0,np.maximum(A,at*up));T=(O-W*(1-at[...,None])).clip(0,1);dm=up*body;T=T*dm[...,None];at=at*dm
    y1=yy-320;q=np.minimum(np.maximum(y1,.9*np.hypot(xx-240,y1))/303,1.75);c=cam*ox;wx=xx+c*q;o=at_(W,wx,yy,cv2.BORDER_REPLICATE)
    ux=xx+c*np.clip(y1/303,1,1.75);k=ox*(1+np.maximum(yy-s[1]-36,0)/303);X=ux-k;Y=yy.copy();e=np.maximum(X-524,0)+np.maximum(-44-X,0);X=np.where(X>524,1048-X,np.where(X<-44,-88-X,X));Y=Y-2.06*e;Y=np.where(Y>1010,2020-Y,Y)
    if wet>0:
        cl=at_(S,wx,yy)*wet;a=at_(at.astype(np.float32),X,Y)*cl;o=o*(1-a[...,None])+at_(T.astype(np.float32),X,Y)*cl[...,None]
    hx,hy=ux-ox,yy+oy;a=at_(A2.astype(np.float32),hx,hy);H=np.minimum((O-W*(1-A2[...,None])).clip(0,1),np.maximum(A2,up)[...,None])*(A>.004)[...,None];o=o*(1-a[...,None])+at_(H.astype(np.float32),hx,hy);return o.clip(0,1)
if __name__=='__main__':
    if sys.argv[1]=='look':
        r=[]
        for f in [int(v) for v in sys.argv[3:]]:
            p=clean(f);O,A,P,M,S=p;v=np.hstack([O,O*(1-M[...,None])+P*M[...,None],compose(f,-80,0,p),compose(f,80,0,p),compose(f,30,112,p,wet=0.)]);v=cv2.resize(v,None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA);v=(v*255).astype(np.uint8);cv2.putText(v,str(f),(5,20),0,.7,(255,255,255),2);r.append(v)
        cv2.imwrite(sys.argv[2],np.vstack(r),[1,90])
    if sys.argv[1]=='save':
        a,b=int(sys.argv[2]),int(sys.argv[3]);lo,hi=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,N);os.makedirs('cw',exist_ok=True)
        for f in range(lo,hi):
            if f%b==a:
                O,A,P,M,S=clean(f);save(f'cw/{f:03d}.png',P);save(f'cw/{f:03d}_m.png',np.dstack([M,S,M*0]))
