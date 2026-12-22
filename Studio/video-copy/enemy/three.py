# three.py [wall] : picture 3 for the owner: the Lint Trap slides shut in the round golden door, home and his basket shine through the gap
import sys;AR=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/enemy')
from post import *
from one import screen,sharp,save
W,H=1080,2403;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
rng=np.random.default_rng(4)
wall=AR[0] if AR else 'l1';bg=screen('R_32_bg');wk=screen('R_32_wake');him=cv2.imread(O+'R_32_him.png',-1).astype(np.float32)/255
DX,DY,RI,RO=484.,872.,432.,522.;U=440.;FLOOR=1292.                 # the door: middle, hole, outer edge; one unit of the wall; where the slide runs through it
d=np.hypot(xx-DX,yy-DY)
def grade(c,k=1.):
    """the water slide becomes a dry, warm, shining copper slide: only what is blue changes"""
    l=(c@np.array([.114,.587,.299],np.float32));blue=np.clip((c[...,0]-c[...,2])*3.2+.05,0,1)*k;g=np.clip((l-.06)*1.12,0,1)
    P=np.array([0,.18,.38,.58,.78,1.]);col=np.stack([np.interp(g,P,v) for v in ([.13,.22,.26,.36,.60,.88],[.04,.12,.32,.58,.82,.97],[.22,.52,.86,1.,1.,1.])],-1);return c*(1-blue[...,None])+col*blue[...,None]
def light_from(c,p,n=48,f=.90):
    """rays: the bright parts of c smeared away from the point p"""
    o=c.copy();w=1.;s=1.
    for i in range(1,n):z=1+i*.030;M=np.array([[z,0,p[0]*(1-z)],[0,z,p[1]*(1-z)]],np.float32);w*=f;o+=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR)*w;s+=w
    return o/s
def lay(o,im,k=1.):a=im[...,3:]*k;return o*(1-a)+im[...,:3]*a
def fluffs(o,N,seed,lo,hi,blur,x0,x1,y0,y1,c=(.98,.90,.97)):
    """little fluffs in the air, near ones out of focus"""
    r=np.random.default_rng(seed)
    for _ in range(N):
        q=r.uniform(lo,hi);x,y=r.uniform(x0,x1),r.uniform(y0,y1);R=int(q*2.4)+4;v=np.zeros((2*R,2*R),np.float32)
        for k in range(int(46+q*2)):
            a=r.uniform(0,6.28);L=q*r.uniform(.5,1.25);b=r.normal()*.5;m=np.array([R+L*.55*np.cos(a),R+L*.55*np.sin(a)]);e=np.array([R+L*np.cos(a+b*.6),R+L*np.sin(a+b*.6)]);cv2.polylines(v,[np.int32(np.array([[R,R],m,e])*16)],False,1.,max(1,int(q/22)),cv2.LINE_AA,4)
        v=np.clip(cv2.GaussianBlur(v,(0,0),max(.6,blur*q))*1.25+.55*np.exp(-((np.mgrid[0:2*R,0:2*R]-R)**2).sum(0)/(.30*q)**2),0,1)*r.uniform(.75,1.);X,Y=int(x)-R,int(y)-R;a0,b0=max(0,X),max(0,Y);a1,b1=min(W,X+2*R),min(H,Y+2*R)
        if a1<=a0 or b1<=b0:continue
        m=v[b0-Y:b1-Y,a0-X:a1-X,None]*.9;o[b0:b1,a0:a1]=o[b0:b1,a0:a1]*(1-m)+np.array(c)*m
    return o
if __name__=='__main__':
    t=wk.copy()
    # ---- home, seen through the door
    home=cv2.imread('/home/user/bubblewoof/Game/web/art/nest.webp').astype(np.float32)/255;z=.64;M=np.float32([[z,0,806-566*z],[0,z,905-655*z]]);hm=cv2.warpAffine(home,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);hm=np.clip(G(hm,1.1)*1.10+np.array([.0,.03,.07]),0,1)
    inside=ss(RI+1.5,RI-1.5,d)*ss(FLOOR-34,FLOOR-40,yy);edge=ss(RI-46,RI,d)*inside;hm=hm*(1-.35*edge)[...,None];o=t*(1-inside[...,None])+hm*inside[...,None]
    # ---- the wall of fluff
    c,al,g=develop(wall,1.45,.8);n=c.shape[0];s=2.6*U/n;M=np.float32([[s,0,DX-1.3*U],[0,s,DY-1.3*U+.10*U]]);w=lambda v:cv2.warpAffine(v,M,(W,H),flags=cv2.INTER_CUBIC);C,A=w(c),np.clip(w(al[...,0]),0,1)
    cutf=ss(FLOOR+4,FLOOR-22,yy+7*np.sin(xx*.05)+4*np.sin(xx*.13)+3*np.sin(xx*.31));rimcut=ss(RO-2,RO-30,d);k=cutf*rimcut;A=A*k;C=C*k[...,None]
    sh=G(np.roll(A,(30,22),(0,1)),26);o=o*(1-.45*sh*ss(RO+30,RO-40,d)*ss(FLOOR+90,FLOOR-10,yy))[...,None]
    # its soft lilac shine on the wet slide
    M2=np.float32([[1,0,0],[0,-.55,FLOOR*1.55-14]]);mir=G(cv2.warpAffine(C,M2,(W,H)),16);ma=G(cv2.warpAffine(A,M2,(W,H)),16)*ss(FLOOR-6,FLOOR+10,yy)*ss(FLOOR+250,FLOOR,yy)*.34;o=o*(1-ma[...,None])+mir*(ma/np.maximum(G(cv2.warpAffine(A,M2,(W,H)),16),.05)*.99)[...,None]
    o=o*(1-A[...,None])+C
    # ---- warm light out of the gap: a shine, rays and a golden road on the slide
    gap=inside*(1-A);src=(hm*gap[...,None])*np.array([.50,.86,1.]);ray=light_from(cv2.resize(src,None,fx=1,fy=1),(DX+150,DY-40),40,.955);glow=G(src,60)*.38+G(src,150)*.48
    o=o+(ray*.85*(1-gap[...,None])+glow)*(1-o*.75)
    road=np.exp(-((xx-(DX+235+(yy-FLOOR)*.10))/(56+np.maximum(yy-FLOOR,0)*.20))**2)*ss(FLOOR-8,FLOOR+20,yy)*np.exp(-np.maximum(yy-FLOOR,0)/330);o=o+road[...,None]*np.array([.18,.52,.78])*(1-o*.55)

    # ---- he races for it
    a=him[...,3];o=o*(1-.35*G(np.roll(a,(16,-10),(0,1)),16)*(1-a))[...,None];h=him.copy();rim=np.clip(a-np.roll(G(a,5),(6,-9),(0,1)),0,1);h[...,:3]=np.clip(h[...,:3]+rim[...,None]*np.array([.20,.55,.85])*.75,0,1);o=lay(o,h)

    np.save(O+'three_o.npy',o.astype(np.float16))
    hud=cv2.imread(O+'hud.png',-1).astype(np.float32)/255;hud=cv2.resize(np.dstack([hud[...,:3]*hud[...,3:],hud[...,3]]),(W,H),interpolation=cv2.INTER_CUBIC);o=o*(1-hud[...,3:])+hud[...,:3]
    o=over(o,'dialC',540,238,440,e=1.35,k=1.,dim=.60);save(o,'pic3')
