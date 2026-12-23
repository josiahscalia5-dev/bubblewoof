# laydoor.py : second, better layout for the golden door (picture done11 of the owner's film): the ring is cut exactly at its golden edge, missing parts at the picture's sides are taken from the neighbours, the water is the golden water of the same film
import numpy as np,cv2
src=open('/tmp/claude-0/s/248242175845/scratchpad/paint/tools/layspin.py').read();exec(src[:src.index('# ---- 1. the drum')])
p1=cv2.imread(S+'paint/out/spin_t.png').astype(np.float32)                                  # the painted drum, so that both pictures have the same wall
d0=load('done11');m=np.zeros((H,W),np.float32)
for c,r in (((540,1215),(130,112)),((540,1330),(172,120)),((540,1470),(300,118)),((540,1505),(290,100)),((540,1625),(262,112)),((655,1235),(44,62))):cv2.ellipse(m,c,r,0,0,360,1,-1)
m[1850:,700:]=1;g=cv2.GaussianBlur(m,(0,0),8)[...,None];d=d0*(1-g)+fill(d0,m)*g
cx,cy=.5*W,.375*H;ang=np.linspace(0,2*np.pi,720,endpoint=False);rad=np.arange(0,.60*W,1.0)
def polar(im,border): return cv2.remap(im,(cx+rad[None]*np.cos(ang)[:,None]).astype(np.float32),(cy+rad[None]*np.sin(ang)[:,None]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=border)
P=polar(d,(0,0,0));inside=polar(np.ones((H,W,3),np.float32),(0,0,0))[...,0]>.99;gold=(P[...,2]-P[...,0]>75)&(P[...,1]-P[...,0]>14)
edge=np.full(720,np.nan)
for i in range(720):
    q=np.where(gold[i]&inside[i]&(rad>.44*W))[0]
    if len(q) and q.max()<inside[i].nonzero()[0].max()-6:edge[i]=q.max()
up=[i for i in range(720) if np.pi*1.12<ang[i]<np.pi*1.88 and not np.isnan(edge[i])];print('outer edge of the ring, parts of the width: %.3f %.3f %.3f'%tuple(np.percentile(edge[up],[10,50,90])/W))
RO=np.median(edge[up])/W-.006
# rim colour at every radius from the parts that are really in the film, used where the film's picture ends
ok=inside&(rad[None]<RO*W);prof=np.zeros((len(rad),3),np.float32)
for u in range(len(rad)):
    w=ok[:,u];prof[u]=np.median(P[w,u],axis=0) if w.sum()>40 else prof[u-1]
s=.80;yc=.601+s*(.375-.731);Rr=np.hypot(x-.5,(y-yc)*H/W);M=np.array([[s,0,(1-s)*.5*W],[0,s,(.601-s*.731)*H]],np.float32);D=cv2.warpAffine(d,M,(W,H),flags=cv2.INTER_AREA);have=cv2.warpAffine(np.ones((H,W),np.float32),M,(W,H),flags=cv2.INTER_AREA);have=cv2.erode((have>.99).astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32);have=cv2.GaussianBlur(have,(0,0),4)[...,None]
rim=prof[np.clip((Rr*W/s).astype(int),0,len(rad)-1)];D=D*have+rim*(1-have)
ring=ss(RO*s+.003,RO*s-.003,Rr);sy=(.601+s*(.115-.731))*H;star=np.zeros((H,W),np.float32);pts=[(540+q*s*np.cos(np.deg2rad(-90+36*i)),(.601+s*(197/H-.731))*H+q*s*np.sin(np.deg2rad(-90+36*i))) for i in range(10) for q in [(133 if i%2==0 else 80)]];cv2.fillPoly(star,[np.array(pts,np.int32)],1);star=cv2.GaussianBlur(star,(0,0),2.2)
wall=cv2.remap(p1,X,(np.where(y>.34,np.clip(.68-y,.004,1),y)*H).astype(np.float32),cv2.INTER_LINEAR);wall=cv2.warpAffine(wall,np.array([[1.25,0,-.125*W],[0,1.25,-.02*H]],np.float32),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
v=np.clip((y-.585)/(1-.585),0,1);low=cv2.remap(d,X,((.735+.262*v)*H).astype(np.float32),cv2.INTER_CUBIC);cool=np.clip(np.abs(x-.5)/.5,0,1)[...,None]**1.6*.45;low=low*(1-cool)+(low@np.array([.114,.587,.299],np.float32))[...,None]*np.array([1.25,.80,.50],np.float32)*cool
# the water flows through the door, as in the film: near the door the film's own water, further down the stretched one
near=cv2.warpAffine(d,M,(W,H),flags=cv2.INTER_AREA);near=cv2.remap(near,np.where(x<.115,(.23-x)*W,np.where(x>.885,(1.77-x)*W,X)).astype(np.float32),Y,cv2.INTER_LINEAR);t=ss(.575,.68,y)[...,None];near=near*(1-cool*.8)+(near@np.array([.114,.587,.299],np.float32))[...,None]*np.array([1.25,.80,.50],np.float32)*cool*.8;low=near*(1-t)+low*t
line=.507+.004*np.sin(x*23)+.003*np.sin(x*61+1);water=ss(-.004,.006,y-line)[...,None];B=wall*(1-water)+low*water;z=np.maximum(ring*(1-water[...,0]),star)[...,None];B=B*(1-z)+D*z
glow=(np.exp(-(np.maximum(Rr-RO*s,0)/.07)**2)*(1-np.maximum(ring,star))*.28*(1-water[...,0]))[...,None];B=B*(1-glow)+np.array([90,190,255],np.float32)*glow
cv2.imwrite(S+'paint/refs/world_door2.png',B.clip(0,255).astype(np.uint8));C=him(B);cv2.imwrite(S+'paint/refs/lay_door2.png',C.clip(0,255).astype(np.uint8));cv2.imwrite(S+'w3/look.jpg',cv2.resize(np.hstack([d,B,C]).clip(0,255).astype(np.uint8),None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA),[1,90])
