# swing.py part parts [pictures...] : the camera turn from picture 181 on, new (22 Dec): the camera swings over ONE wide picture (wide15.png: film's place | painted piece | Room 1), no soft edge between two worlds any more.
#  His wake grows behind him while he starts to swim. Pictures n = 154..225 (72, way2.py); 154..180 are the ones of cam/out as they were; from 216 on Room 1's own (its picture n-204). Uses cam/comp.py for him, his shade and the foam. -> out/NNN.png
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/cam');sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bridge');B='/tmp/claude-0/s/518830892029/scratchpad/bridge/'
os.chdir('/tmp/claude-0/s/518830892029/scratchpad/cam')
import comp
from comp import *
from way2 import s,old,N0,N9
P0=204;CUT,GAP=408,160;W=rd(B+'wide15.png');C0=rd(B+'calm15.png');W[80:336,int((CUT+GAP)*K):int((CUT+GAP)*K)+256]=rd(B+'sg/000.png')*1.
fig0=comp.figure
def figure2(n):
    if n<=N0 or n>214:return fig0(int(round(old(n))) if n>214 else n)
    f=cv2.imread(B+f'fig/{n}.png',-1).astype(np.float32)/255;a=f[...,3:];return np.dstack([f[...,:3]*a,a])
def him2(n):
    q=old(n);F=at(figure2(n),xx,yy,0,250,K,cv2.BORDER_CONSTANT);return tint(like(F,ss(184,199,q)),ss(172,197,q)).clip(0,1)
def toN0(n):
    H=np.eye(3)
    for k in range(n,N0):H=np.vstack([M[f'fwd_{k}'],[0,0,1]])@H
    return H
law=lambda y:1-ss(505,684,y)                                                                          # wall, lamps, tube and lane go all the way; the water under him stays with him
trail=lambda y:np.minimum(0,1-(y-283)/401.)                                                           # nearer than he the ground goes the other way: so his wake trails off to the side until the camera is behind him
def far(n):
    if n<=N0:H=toN0(n);u=H[0,0]*xx+H[0,1]*yy+H[0,2]+48;Y=H[1,0]*xx+H[1,1]*yy+H[1,2]
    else:u=xx+48+(568.-s(n))+s(n)*(1-law(yy));Y=yy
    return at(W,u,Y,0,-MT),u
def live(p):
    E=room(p).copy();E[80:336,:256]=rd(B+f'sg/{p:03d}.png')*1.;return E
def back2(n):
    P,u=far(n);p=max(0,n-P0);sh=float(s(n)) if n>N0 else 0.
    if p>0:                                                                                           # Room 1 begins to live
        X=xx-sh*law(yy);R=at(live(p),X,yy);k=ss(-44,-26,X)[...,None];P=P*(1-k)+R*k
    q=old(n);o=grade(rd(f'ext/{min(n,206)}.png'),q);nn=ss(184,197,n)                                    # the film's own living water near him goes over into Room 1's calm water in time, not with an edge
    nn=np.maximum(nn,ss(184.5,189.,n)*ss(170,470,xx+(yy-640)*.45)*ss(560,670,yy))[...,None]                         # the foam clouds beside him dissolve a little earlier (their lower edge is cut off straight in the film)
    if n<=N0:seam=1-ss(CUT-60,CUT-20,u);near=np.maximum(ss(505,600,yy),seam);O=P*(1-near[...,None])+o*near[...,None]
    elif p==0:near=(ss(490,590,yy)*(1-ss(204,205,n)))[...,None];O=P*(1-near)+(o*(1-nn)+C0*nn)*near
    else:O=P*(1-ss(600,684,yy)[...,None])+C0*ss(600,684,yy)[...,None]
    if n>=185:
        U=xx-sh*trail(yy);t=(n-185)/20.;r=np.sqrt(((U-240)/1.25)**2+((yy-676)*np.where(yy>676,.62,1.))**2);rad=-60+470*t;k=(1-ss(rad-80,rad+80,r))*ss(470,520,yy);k=np.maximum(k,ss(204,212,n))[...,None]
        E=at(live(p),U,yy) if sh>.05 else live(p)
        if p>0:e=ss(520,600,yy)[...,None];E=E*e+P*(1-e)                                               # above him it is the same picture anyway
        O=O*(1-k)+E*k
    return O.clip(0,1)
_dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);_dis.setFinestScale(1)
def morph(F,R,e):
    """the drawn him becomes the real him: both are bent towards each other while one goes over into the other, so no double outline is seen"""
    bg=np.array([.72,.55,.10],np.float32);g=lambda P:cv2.cvtColor(((P[...,:3]+bg*(1-P[...,3:])).clip(0,1)*255).astype(np.uint8),cv2.COLOR_BGR2GRAY);y0,y1=int((330+MT)*K),int((720+MT)*K);f=np.zeros(F.shape[:2]+(2,),np.float32)
    f[y0:y1]=cv2.GaussianBlur(_dis.calc(g(F)[y0:y1],g(R)[y0:y1],None),(0,0),5.);cy_,cx_=np.mgrid[0:F.shape[0],0:F.shape[1]].astype(np.float32);t=lambda P,k:cv2.remap(P,cx_+k*f[...,0],cy_+k*f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return (t(F,-e)*(1-e)+t(R,1-e)*e).clip(0,1)
def shot2(n):
    if n>=N9:return room(n-P0,False)
    P=back2(n);F=him2(n);e=ss(208.5,214.8,n);q=old(n);P=ground(P,F,q)
    if e>0:F=morph(F,real(n-P0),e)
    O=foam(P*(1-F[...,3:])+F[...,:3],F,q)
    if n>210:w=ss(210,215,n);O[80:336,:256]=O[80:336,:256]*(1-w)+room(n-P0,False)[80:336,:256]*w
    return O.clip(0,1)
comp.CU_=comp.CU;comp.CU=lambda g:comp.CU_(int(g))
if __name__=='__main__':
    os.makedirs(B+'out',exist_ok=True);a,m=int(sys.argv[1]),int(sys.argv[2])
    for n in [int(v) for v in sys.argv[3:]] or range(181,226):
        if n%m==a:cv2.imwrite(B+f'out/{n}.png',(shot2(n)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]);print(n,flush=True)
