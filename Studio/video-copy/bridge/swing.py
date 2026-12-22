# swing.py part parts [pictures...] : the second half of the camera turn new: from picture 181 on the camera swings over ONE wide picture (wide15.png: film's place | painted piece | Room 1), no soft edge between two worlds any more.
#  His wake grows behind him while he starts to swim. Uses cam/comp.py for him, his shade and the foam. -> out/NNN.png (181..207)
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/cam');B='/tmp/claude-0/s/518830892029/scratchpad/bridge/'
os.chdir('/tmp/claude-0/s/518830892029/scratchpad/cam')
from comp import *
G0,G9=184,207;S0=568.;V0=42.8;CUT,GAP=408,160
W=rd(B+'wide15.png');C0=rd(B+'calm15.png')
A_=S0/(V0*(G9-G0));A_=A_/(1-A_)                                                                       # speed V0*(1-t^A_) from picture 184 to 207: begins as fast as the film's camera, ends at rest
def s(g):
    """how far Room 1 still is to the right (film px)"""
    if g<=G0:return S0+sum(DX[k-154] for k in range(int(g),G0))
    t=min((g-G0)/(G9-G0),1.);return S0-V0*(G9-G0)*(t-t**(A_+1)/(A_+1))
def toG0(g):
    """places of picture g -> places of picture 184 (g<=184), by the measured way of the wall"""
    H=np.eye(3)
    for k in range(g,G0):H=np.vstack([M[f'fwd_{k}'],[0,0,1]])@H
    return H
def far(g):
    """wall, lamps, clouds and the water behind him, all from the wide picture"""
    if g<=G0:
        H=toG0(g);d=H[2,0]*xx+H[2,1]*yy+H[2,2];X=(H[0,0]*xx+H[0,1]*yy+H[0,2])/d;Y=(H[1,0]*xx+H[1,1]*yy+H[1,2])/d;u=X+48
    else:u=xx+48+(S0-s(g))*fall(yy);Y=yy
    return at(W,u,Y,0,-MT),u
def fall(y):return 1-.55*ss(500,640,y)                                                             # the water near him moves less than the wall: the camera goes round him
def wake(g):
    """how much of his wake is there (0..1): it grows from him outward and down"""
    t=(g-189)/16.;r=np.sqrt(((xx-240)/1.25)**2+((yy-676)*np.where(yy>676,.62,1.))**2);R=-40+430*t;return 1-ss(R-70,R+70,r)
def back2(g):
    P,u=far(g);p=max(0,g-196)
    # old water near him: the film's own, living; it goes over into Room 1's calm water in time, not with an edge
    old=grade(rd(f'ext/{min(g,206)}.png'),g);n=ss(184,195,g)
    seam=1-ss(CUT-60,CUT-20,u)                                                                          # left of the painted piece the living picture goes on (until 184 everywhere, later only near him)
    if g<=G0:near=np.maximum(ss(505,600,yy),seam);O=P*(1-near[...,None])+old*near[...,None]
    else:near=ss(490,590,yy);nw=old*(1-n)+C0*n;O=P*(1-near[...,None])+nw*near[...,None]
    E=room(p,True) if False else rd(R1+f'ext/{p:03d}.png');k=wake(g)
    live=ss(198,205,g);w=np.maximum(k*ss(470,520,yy),live)[...,None]                                   # his wake from the real pictures; at the end everything is the living video
    if g>=189:
        a=cv2.imread(R1+f'mat/{p:03d}.png',0).astype(np.float32)/255;a=cv2.dilate(a,np.ones((11,11)));a=lp(a,3.);m=at(a,xx,yy,80,380,1.6,cv2.BORDER_CONSTANT,cv2.INTER_LINEAR)[...,None]   # he himself is not taken from there
        c=at(rd(R1+f'cw/{p:03d}.png'),xx,yy,-48,300,1.);E=E*(1-m)+c*m;O=O*(1-w)+E*w
    return O.clip(0,1)
def shot2(g):
    if g>=206:return room(g-196,False)
    P=back2(g);F=him_on(g);e=ss(200.5,205.5,g);P=ground(P,F,g)
    if e>0:F=F*(1-e)+real(g-196)*e
    return foam(P*(1-F[...,3:])+F[...,:3],F,g).clip(0,1)
if __name__=='__main__':
    os.makedirs(B+'out',exist_ok=True);a,n=int(sys.argv[1]),int(sys.argv[2])
    for g in [int(v) for v in sys.argv[3:]] or range(178,208):
        if g%n==a:cv2.imwrite(B+f'out/{g}.png',(shot2(g)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]);print(g,round(s(g),1),flush=True)
