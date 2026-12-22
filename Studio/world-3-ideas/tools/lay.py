# lay.py W H world.png out.png : a rough layout: the owner's exact toy, rainbow and wake exactly where World 2 ends, the new world's parts put around him. The painter makes one picture of it.
import sys,numpy as np,cv2
cv2.setNumThreads(1)
S='/tmp/claude-0/s/248242175845/scratchpad/paint/';W,H=map(int,sys.argv[1:3]);k=cv2.imread(sys.argv[3]).astype(np.float32);out=sys.argv[4];h0,w0=k.shape[:2];u=H/768.
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W
def mix(a,b,m): return a*(1-m[...,None])+b*m[...,None]
def warp(cx,cy,dx,dy,s): return cv2.remap(k,(cx+(X-dx*W)/s/u).astype(np.float32),(cy+(Y-dy*H)/s/u).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)   # source point (cx,cy) comes to (dx,dy), scale s
hor=.418
river=np.array([74,34,26],np.float32)*(1.0+.55*ss(1,hor,y)[...,None])+np.array([18,10,8])*np.sin(Y/u*.9+2*np.sin(X/u*.035))[...,None]*ss(hor,.6,y)[...,None]*.35
far=warp(216,398,.5,hor,.87)                                  # sky, moon, castle
near=warp(216,398,.5,hor-.012,1.28)                           # foam banks, nearer
p=river.copy();gold=np.exp(-((x-.5)/(.05+.10*(y-hor).clip(0)))**2)*ss(.60,hor,y);p=mix(p,np.array([120,205,255],np.float32),(gold*.75).astype(np.float32))
half=.13+1.02*(y-hor).clip(0)**.86;bank=ss(half,half+.05,np.abs(x-.5))*ss(hor-.004,hor+.02,y)*ss(.93,.70,y);p=mix(p,near,bank.astype(np.float32));p=mix(p,far,ss(hor+.012,hor-.012,y).astype(np.float32))
# his own wake from World 2: the white foam stays white, the blue water becomes night water
a=cv2.resize(cv2.imread(S+'../ref/world-3-start-picture.png'),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32);foam=np.clip((a[...,2]-70)/150,0,1)**1.25;night=np.array([92,44,34],np.float32)+foam[...,None]*np.array([163,206,212],np.float32)
v=.235+.62*(y-.66).clip(0);wm=ss(v+.10,v-.02,np.abs(x-.5))*ss(.655,.735,y);p=mix(p,night,(wm*.92).astype(np.float32))
t=(y-.727)/(1-.727);l,r=.402+(.325-.402)*t,.603+(.680-.603)*t;tm=ss(l-.022,l+.022,x)*ss(r+.022,r-.022,x)*ss(.715,.735,y);p=mix(p,a,tm.astype(np.float32))
him=cv2.imread(S+'refs/him.png',-1).astype(np.float32);al=him[...,3:]/255;pre=cv2.resize(np.dstack([him[...,:3]*al,al*255]),(W,H),interpolation=cv2.INTER_AREA);m=pre[...,3]/255;p=p*(1-m[...,None])+pre[...,:3]
cv2.imwrite(out,p.clip(0,255).astype(np.uint8));keep=np.maximum(m,tm*ss(.70,.76,y)*.0);cv2.imwrite(out.replace('.png','_keep.png'),(np.maximum(keep,0)*255).astype(np.uint8));print('layout',out,W,H)
