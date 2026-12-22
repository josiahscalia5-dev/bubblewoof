# two.py [film picture] : picture 2 for the owner: the pin is on SPIN, the whole drum whirls, the lamps of the tunnel become circles of light and he tumbles back into the whirlpool (the owner's own film)
import sys;AR=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/enemy')
from post import *
from one import screen,sharp,save
W,H=1080,2403;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(5);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
N=int(AR[0]) if AR else 262;C0=(540.,800.);C=(548.,1092.)            # far point of the tunnel in the game picture; middle of the whirl in the film
lin=lambda c:np.maximum(c,0)**2.2
def polar(c,q,n=2880,R=1900):
    th=np.linspace(0,2*np.pi,n,endpoint=False)[:,None].astype(np.float32);r=np.arange(R,dtype=np.float32)[None];return cv2.remap(c.astype(np.float32),q[0]+r*np.cos(th),q[1]+r*np.sin(th),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def back(p,q,scale=1.,twist=None):
    dx,dy=xx-q[0],yy-q[1];r=np.hypot(dx,dy)/scale;a=np.arctan2(dy,dx)
    if twist is not None:a=a-twist(r)
    n=p.shape[0];v=((a/(2*np.pi))%1)*n;p2=np.concatenate([p,p[:4]],0);return cv2.remap(p2,r.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def smear(p,deg,tail=False):               # turning blur; tail: bright head, the light trails behind
    n=p.shape[0];k=max(1,int(n*deg/360));q=np.concatenate([p[-k*2:],p,p[:k*2]],0);w=np.ones(k) if not tail else np.linspace(1,0,k)**1.5;w=(w/w.sum()).astype(np.float32);return cv2.filter2D(q,-1,w[:,None],borderType=cv2.BORDER_REPLICATE)[k*2:-k*2]
def place(im,x,y,size,rot,flat=1.):
    """im = bgra (colour not multiplied) onto an empty sheet, width = size"""
    h,w=im.shape[:2];z=size/w;p=np.dstack([im[...,:3]*im[...,3:],im[...,3]]).astype(np.float32);p=G(p,max(.01,.35/z)) if z<.8 else p;c,s=np.cos(np.radians(rot))*z,np.sin(np.radians(rot))*z;M=np.float32([[c,-s*flat,x-c*w/2+s*flat*h/2],[s,c*flat,y-s*w/2-c*flat*h/2]]);return cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_LINEAR)
if 1:
    f=cv2.imread('/tmp/claude-0/s/518830892029/scratchpad/tall/film/%04d.png'%N).astype(np.float32)/255;f=cv2.resize(f,(1080,2520),interpolation=cv2.INTER_LANCZOS4)[49:49+H];f=sharp(f,.35,1.6);o=f.copy()
    r=np.hypot(xx-C[0],yy-C[1]);an=np.arctan2(yy-C[1],xx-C[0])
    # ---- he, kept free: a soft mask round him from his own colours (pink skin, purple hat, golden button)
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);hue=hsv[...,0];pink=((hue>300)|(hue<20))*(hsv[...,1]>.25)*(hsv[...,2]>.35);hat=(hue>262)*(hue<300)*(hsv[...,1]>.45)*(hsv[...,2]<.72);gold=(hue>35)*(hue<56)*(hsv[...,1]>.6);m=((pink|hat|gold)*(np.hypot((xx-548)/1.,(yy-1085)/1.)<430)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(61,61)));k,lb,st,_=cv2.connectedComponentsWithStats(m);him=(lb==1+st[1:,4].argmax()).astype(np.float32);bob=((hue>250)*(hue<310)*(hsv[...,1]>.42)*(hsv[...,2]<.66)*(xx>690)*(xx<900)*(yy>1290)*(yy<1500)).astype(np.uint8);bob=cv2.morphologyEx(cv2.morphologyEx(bob,cv2.MORPH_OPEN,np.ones((5,5))),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(31,31)));him=np.maximum(him,bob.astype(np.float32));cv2.imwrite(O+'himmask.jpg',np.hstack([cv2.resize((him*255).astype(np.uint8),(360,801)),cv2.resize((cv2.cvtColor((f*255).astype(np.uint8),cv2.COLOR_BGR2GRAY)*him).astype(np.uint8),(360,801))]));him=G(him,3.)
    # ---- the golden lamp rings of the tunnel, spinning: the hoop is the owner's own (its colours along the radius), every lamp draws a tail of light
    g=lin(screen('L_236_bg'));P=polar(g,(540.,1097.));n=P.shape[0];pr=np.percentile(P[int(n*.62):int(n*.88)],22,0);rad=np.arange(P.shape[1]);warm=np.clip((pr[:,2]-pr[:,0])*3.,0,1);warm[(rad<285)|(rad>372)]=0
    def hoop(R,lamps,deg,phase,k,soft):
        global o
        z=R/330.;q=np.clip(r/z,0,1899);prof=np.stack([np.interp(q,rad,pr[:,i])*(1.05,1.75,2.1)[i] for i in range(3)],-1);a=G(np.interp(q,rad,warm).astype(np.float32),soft)*k*(1-him);o=o*(1-a[...,None]*.85)+(np.clip(prof,0,1)**(1/2.2))*(a*.85)[...,None]
        L=np.zeros((H,W),np.float32)
        for off,w,b in ((-17*z,8.5*z,1.),(29*z,6.0*z,.85)):
            for i in range(lamps):
                a0=np.radians(phase+i*360/lamps+(180/lamps if off>0 else 0));da=((a0-an)/(2*np.pi)%1)*360;t=np.clip(1-da/deg,0,1)*(da<deg);head=np.exp(-((np.minimum(da,360-da)*np.pi/180*R)/(w*1.5))**2);ww=w*(.55+.6*t);L=np.maximum(L,b*np.exp(-((r-R-off)/ww)**2)*np.maximum(t**1.25*.95,head*1.3))
        L=G(L,soft)*k*(1-him);o=1-(1-o)*(1-np.clip(L[...,None]*np.array([.62,.90,1.])*1.6,0,1));gl=G(L,16)*1.5+G(L,46)*1.6;o=1-(1-o)*(1-np.clip(gl[...,None]*np.array([.06,.42,.95]),0,1))
    hoop(800,18,16,8,.85,2.4);hoop(468,16,19,0,1.,1.)
    # ---- his rainbow, whirled once round
    turns=1.14;a0=np.radians(28);best=np.zeros((H,W,3),np.float32);al=np.zeros((H,W),np.float32);rain=np.float32([[.62,.40,1.],[.45,.62,1.],[.42,.90,1.],[.62,.95,.55],[1.,.85,.40],[1.,.55,.55],[.95,.42,.88]])
    for k in range(-1,3):                    # angle grows clockwise on the glass; s: 0 = at him, 1 = where it began
        s=((a0-an)/(2*np.pi)+k)/turns;ok=(s>=0)&(s<=1);s0=np.clip(s,0,1);R=330+(s0**1.25)*1010;w=34+s0*150;q=(r-R)/w;e=ss(1.,.62,np.abs(q))*ok*ss(0,.05,s)*ss(1.,.80,s);i=np.clip((q+1)/2*6,0,5.999);j=i.astype(int);col=rain[j]+(rain[np.minimum(j+1,6)]-rain[j])*(i-j)[...,None];st=.80+.20*np.sin(q*17+3*np.sin(an*2+k))*np.sin(an*9+q*5);b=e*st;best=np.where((b>al)[...,None],col,best);al=np.maximum(al,b)
    al=G(al,2.2)*(1-him)*.86;best=G(best,2.);o=o*(1-al[...,None]*.80)+best*(al*.80)[...,None];o=1-(1-o)*(1-best*(G(al,26)*.30)[...,None]*(1-him)[...,None])
    # ---- everything that is loose flies round with him
    coin=cv2.imread('/tmp/claude-0/s/518830892029/scratchpad/coin/new.png',-1).astype(np.float32)/255;S={}
    for i in (1,2,3):c,a,_=develop('sock%d'%i,1.5,.3);S[i]=np.dstack([c/np.maximum(a,.02),a[...,0]])
    def fly(im,ang,R,size,rot,flat,deg):
        global o
        x,y=C[0]+R*np.cos(np.radians(ang)),C[1]+R*np.sin(np.radians(ang));p=place(im,x,y,size,rot,flat);p=back(smear(polar(p,C),deg),C);p=p*(1-him*.999)[...,None];o=o*(1-.35*G(np.roll(p[...,3],12,0),14))[...,None];o=o*(1-p[...,3:])+p[...,:3]
    for q in ((S[1],155,470,400,-70,1.,1.6),(S[2],36,560,400,62,1.,1.6),(S[3],97,800,420,-8,1.,1.6),(coin,118,470,150,20,.62,2.2),(coin,62,700,176,-30,.80,2.),(coin,8,430,120,60,.45,2.6),(coin,140,850,200,10,.70,2.)):fly(*q)
    # ---- drops thrown outwards
    dr=np.zeros((H,W),np.float32)
    for _ in range(150):
        a=rng.uniform(0,2*np.pi);R=rng.uniform(330,1250);l=np.radians(rng.uniform(.6,2.4));t=np.linspace(0,l,6);p=np.stack([C[0]+(R+t*60)*np.cos(a+t),C[1]+(R+t*60)*np.sin(a+t)],1);cv2.polylines(dr,[np.int32(p*16)],False,float(rng.uniform(.5,1.)),int(rng.integers(2,6)),cv2.LINE_AA,4)
    dr=(G(dr,1.)+G(dr,5)*.5)*(1-him);o=1-(1-o)*(1-np.clip(dr,0,1)[...,None]*np.array([1.,.95,.88])*.72)
    # ---- red light of the dial, dark corners
    d=np.hypot(xx-540,yy-385);o=o*(1-.22*np.exp(-(d/560)**2))[...,None];o=1-(1-o)*(1-np.exp(-(np.maximum(d-250,0)/240)**2)[...,None]*np.array([.24,.04,.62])*.62);v=ss(700,1500,np.hypot(xx-540,yy-1200));o=o*(1-.34*v)[...,None]+np.array([.16,.02,.34])*(.42*v)[...,None]
    hud=cv2.imread(O+'hud.png',-1).astype(np.float32)/255;hud=cv2.resize(np.dstack([hud[...,:3]*hud[...,3:],hud[...,3]]),(W,H),interpolation=cv2.INTER_CUBIC);o=o*(1-hud[...,3:])+hud[...,:3]
    g1=over(o,'dialB',540-9,385+4,730,e=1.4,k=1.3,dim=.5,rot=5);g2=over(o,'dialB',540+9,385-4,730,e=1.4,k=1.3,dim=.5,rot=-1);o=over(o,'dialB',540,385,730,e=1.4,k=1.3,dim=.6,rot=2)*.84+(g1+g2)*.08;save(o,'pic2')
