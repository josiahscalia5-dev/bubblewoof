# crown.py : the white crown of water he throws up at a rainbow ring, six pictures (290-295) cut out of the owner's video -> foam.npy
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from clean import *
SW,SH,LX,LY=440,370,220,240                                  # size of one piece, and where his seat is in it
FR=list(range(290,296));out=[]
for f in FR:
    O=patch(f);H=him(f);m=cv2.imread(f'cw/{f:03d}_m.png').astype(np.float32)/255;S=m[...,1]
    sx,sy=np.load('seat.npy')[f];X=xx-sx;Y=yy-sy
    R=O[...,2];lo=O.min(-1)
    # white water has red in it, the dark tube, the blue slide and the blue water have none
    base=.24+.22*S*ss(-70,-140,Y)+.12*ss(-30,40,Y)
    a=ss(base,.86,.7*R+.3*lo)
    a=a*(1-ss(172,218,np.abs(X)+14*np.sin(Y*.09)+9*np.sin(Y*.23+1)))*ss(-238,-205,Y)*(1-ss(30,122,Y+12*np.sin(X*.11)))
    a*=1-(1-ss(58,92,np.abs(X)-.22*np.maximum(Y,0)))*ss(-26,0,Y)          # his rainbow begins here
    a*=1-(1-ss(34,62,np.abs(X)))*ss(-105,-135,Y)                          # the slide far behind his hat
    a*=1-ss(.03,.10,O[...,2]-O[...,0])*ss(-60,-110,Y)                      # not the light bulbs of the ring behind
    j=10*np.sin(X*.13)+7*np.sin(X*.31+2);e=ss(82,98,np.abs(X)-.26*(Y+177))
    a*=1-(1-e)*(ss(-78,-150,Y+j) if f>=292 else ss(-150,-172,Y+j))         # nor the thin edges of the slide
    a*=ss(-222,-188,Y+.6*j)
    hole=cv2.dilate(ss(.02,.2,H),np.ones((5,5),np.uint8));w=(1-hole)
    ink=pull(np.dstack([O]*1),w*np.maximum(a,.002)**2,1.,8,1.5).clip(0,1)
    a2=pull(np.dstack([a,a,a]),w,1.,7)[...,0].clip(0,1);a=np.where(hole>0,a2*hole+a*(1-hole),a)
    ink=np.maximum(ink,.70*np.array([1.,.97,.90],np.float32));k=(.28+.45*ss(-30,40,Y))[...,None];ink=ink*(1-k)+k*np.array([1.,.985,.965],np.float32)
    A=np.dstack([ink,a]).astype(np.float32)
    px,py=np.meshgrid(np.arange(SW)+.5-LX+sx,np.arange(SH)+.5-LY+sy)
    pre=A.copy();pre[...,:3]*=a[...,None]
    c=cv2.remap(pre,(px-PX0-.5).astype(np.float32),(py-PY0-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    c[...,:3]=np.where(c[...,3:]>.004,c[...,:3]/np.maximum(c[...,3:],.004),1.);out.append(c.clip(0,1))
F=np.stack(out);np.save('foam.npy',F)
bg=[(.65,.45,.12),(.35,.20,.10),(.55,.45,.95)]
t=[np.hstack([cv2.resize(f[...,:3]*f[...,3:]+np.array(b,np.float32)*(1-f[...,3:]),(396,333),interpolation=cv2.INTER_AREA) for f in F]) for b in bg]
save('v_crown.jpg',np.vstack(t))
