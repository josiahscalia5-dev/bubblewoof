# layspin.py : clean layouts for World 3 out of the owner's own older films: 1. the drum with the rainbow ring (spin12), 2. the golden door in the drum (done13). His exact pixels (him.png) and rainbow go on top, in exactly the place of the start picture
import numpy as np,cv2
cv2.setNumThreads(2);DOOR=(.5,.375,.555);STAR=(.5,.115,.13)
S='/tmp/claude-0/s/248242175845/scratchpad/';J=S+'paint/journey/';H,W=1920,1080;Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W;ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
a=cv2.imread(S+'ref/world-3-start-picture.png').astype(np.float32);h=cv2.imread(S+'paint/refs/him.png',-1).astype(np.float32);k=h[...,3:]/255
q=(y-.727)/(1-.727);l,r=.402+(.325-.402)*q,.603+(.680-.603)*q;bow=(ss(l-.02,l+.02,x)*ss(r+.02,r-.02,x)*ss(.715,.735,y))[...,None]
def him(p): p=p*(1-bow)+a*bow;return p*(1-k)+h[...,:3]*k
def load(n): return cv2.resize(cv2.imread(J+n+'.png'),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
def fill(p,m):                                       # m = 1 where something has to go: smooth colours from all around
    m=(m>.02).astype(np.float32);v,w=p*(1-m[...,None]),1-m
    out=v.copy();ww=w.copy()
    for s in (4,8,16,32,64,128):
        n=cv2.GaussianBlur(v,(0,0),s);d=cv2.GaussianBlur(w,(0,0),s);c=np.clip((d-.02)/.08,0,1)*(1-np.clip(ww,0,1));out+=(n/np.maximum(d,1e-3)[...,None])*c[...,None];ww=np.clip(ww+c,0,1)
    return out
def sides(p,half,top,soft=.03):                      # the water beside him is folded in where the old toy and the old rainbow were
    ax=np.abs(x-.5);f=np.where(ax<half,half+(half-ax)*.75,ax);u=np.where(x<.5,.5-f,.5+f)*W;c=cv2.remap(p,np.clip(u,2,W-3).astype(np.float32),Y,cv2.INTER_LINEAR);m=(ss(half+soft,half-.01,ax)*ss(top-.02,top+.02,y))[...,None];return p*(1-m)+c*m
# ---- 1. the drum: the slide stays as it is in the film, only the old toy, his old rainbow and the letterings go
p=load('spin12');m=np.zeros((H,W),np.float32);cv2.rectangle(m,(735,1800),(1079,1912),1,-1);cv2.rectangle(m,(30,20),(125,105),1,-1)
for c,r in (((503,1012),(132,118)),((530,1175),(190,140)),((540,1290),(285,95)),((540,1375),(262,140)),((748,1228),(78,62)),((330,1240),(80,66))):cv2.ellipse(m,c,r,0,0,360,1,-1)
cv2.fillPoly(m,[np.array([(400,1440),(700,1440),(805,1919),(355,1919)],np.int32)],1);g=cv2.GaussianBlur(m,(0,0),7)[...,None];p1=p*(1-g)+fill(p,m)*g
foam=np.array([250,238,226],np.float32)                                              # his white wake from the start picture, so that the slide has foam on both sides
rr=a[...,2];fo=np.clip((cv2.GaussianBlur(rr,(0,0),1.2)-cv2.GaussianBlur(rr,(0,0),70)*.62-34)/118,0,1);v=.20+.72*np.clip(y-.655,0,1);fo=(fo*ss(v+.13,v-.05,np.abs(x-.5))*ss(.672,.745,y)*.8)[...,None];p1=p1*(1-fo)+foam*fo
cv2.imwrite(S+'paint/refs/world_spin.png',p1.clip(0,255).astype(np.uint8));A=him(p1);cv2.imwrite(S+'paint/refs/lay_spin.png',A.clip(0,255).astype(np.uint8))
# ---- 2. the door at the end of the same drum
d=load('done11');m=np.zeros((H,W),np.float32)
for c,r in (((540,1215),(125,105)),((540,1330),(165,115)),((540,1450),(255,100)),((540,1560),(235,125))):cv2.ellipse(m,c,r,0,0,360,1,-1)
g=cv2.GaussianBlur(m,(0,0),8)[...,None];d=d*(1-g)+fill(d,m)*g
s=.80;M=np.array([[s,0,(1-s)*.5*W],[0,s,(.601-s*.731)*H]],np.float32);D=cv2.warpAffine(d,M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
dx,dy,dr=DOOR;cx=dx;cy=.601+s*(dy-.731);R=np.hypot(x-cx,(y-cy)*H/W);ring=ss(dr*s+.004,dr*s-.010,R);st=np.zeros((H,W),np.float32);cv2.circle(st,(int(STAR[0]*W),int((.601+s*(STAR[1]-.731))*H)),int(STAR[2]*W*s),1,-1);st=cv2.GaussianBlur(st,(0,0),8)
p2=cv2.remap(p1,X,(np.where(y>.34,np.clip(.68-y,.004,1),y)*H).astype(np.float32),cv2.INTER_LINEAR)   # the drum without the rainbow ring: its upper half, mirrored downwards
wall=cv2.warpAffine(p2,np.array([[1.25,0,-.125*W],[0,1.25,-.02*H]],np.float32),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*np.array([1.0,.93,.93],np.float32)
gold=np.exp(-((x-.5)/(.17+.30*np.clip(y-.60,0,1)))**2)[...,None];deep=np.array([120,72,34],np.float32)*(1.15-.55*np.clip((y-.6)/.4,0,1))[...,None];n=np.random.default_rng(3).normal(size=(H//6,W//40)).astype(np.float32);n=cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
low=deep*(1-gold)+np.array([70,178,250],np.float32)*gold*(1.0-.35*np.clip((y-.62)/.38,0,1))[...,None];low=low*(1+.13*n)
water=ss(.590,.625,y)[...,None];B=wall*(1-water)+low*water;z=np.maximum(ring*(1-ss(.60,.66,y)),st)[...,None];B=B*(1-z)+D*z
glow=(np.exp(-(np.maximum(R-dr*s,0)/.10)**2)*(1-ring)*.30)[...,None];B=B*(1-glow)+np.array([90,190,255],np.float32)*glow
cv2.imwrite(S+'paint/refs/world_door.png',B.clip(0,255).astype(np.uint8));C=him(B);cv2.imwrite(S+'paint/refs/lay_door.png',C.clip(0,255).astype(np.uint8))
cv2.imwrite(S+'w3/look.jpg',cv2.resize(np.hstack([load('done11'),p1,A,B,C]).clip(0,255).astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA),[1,88]);print('ok')
