# title.py : the first screen: him in his own picture from the whirlpool video, in focus, the lights behind him soft
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
K=2.25;TOP,BOT=230,130;W_,H_=1080,round((848+TOP+BOT)*K);oy=round(TOP*K)
still=cv2.imread(S+'/turn/up/152.png').astype(np.float32)/255;plate=cv2.imread(S+'/turn/up/153.png').astype(np.float32)/255
mt=cv2.imread(S+'/turn/S_matte.png',0).astype(np.float32)/255
def tall(a):                                       # the picture runs on above and below by itself
    t=a[1:oy+1][::-1];n=H_-oy-a.shape[0];b=a[-n-1:-1][::-1];return np.vstack([t,a,b])
tp=cv2.imread('top1.png').astype(np.float32)/255;tp=np.vstack([np.repeat(cv2.GaussianBlur(tp[:12],(0,0),9)[:1],TOP-176,0),tp]);t1=cv2.resize(tp,(1080,round(tp.shape[0]*K)),interpolation=cv2.INTER_CUBIC).clip(0,1)
P,St=tall(plate),tall(still);Y0=np.arange(H_)[:,None,None]
v=np.array([.30,.10,.22],np.float32);t1=t1*.0+t1*1.;e=ss(TOP-26,TOP-156,np.arange(oy+40)[:,None,None]/K)*.80;t2=t1[:oy+40]*(1-e)+v*e      # the far end: calm plum, not grey
g=ss(oy+38,oy+2,np.arange(oy+40)[:,None,None]);P[:oy+40]=P[:oy+40]*(1-g)+t2*g;b=np.zeros((H_,W_),np.float32);b[oy:oy+80,28:135]=1;b=cv2.GaussianBlur(b,(0,0),6)[...,None];P=P*(1-b)+np.vstack([t1,P[t1.shape[0]:]])[:H_]*b
Y,X=np.mgrid[0:H_,0:W_].astype(np.float32);ny=Y/K-TOP;nx=X/K
him=np.zeros((H_,W_),np.float32);n=round(410*K);y,x=oy+round(262*K),round(36*K);him[y:y+n,x:x+n]=cv2.resize(mt,(n,n),interpolation=cv2.INTER_AREA)
# a lens: bright lamps become round soft discs
lin=lambda a:np.power(a,2.2)*(1+1.5*ss(.84,1.,a.min(-1,keepdims=True)*.35+a.max(-1,keepdims=True)*.65));inv=lambda a:np.power(np.clip(a,0,None),1/2.2)
def disc(a,r):
    q=int(np.ceil(r));v,u=np.mgrid[-q:q+1,-q:q+1];k=np.clip(r+.5-np.hypot(u,v),0,1).astype(np.float32);k/=k.sum();return cv2.filter2D(a,-1,k,borderType=cv2.BORDER_REFLECT)
L=lin(P);R=[0,5,11,20,32];lay=[L]+[disc(L,r) for r in R[1:]]
far=np.clip(ss(395,300,ny)*.40+ss(300,20,ny)*.42+ss(60,-150,ny)*.18,0,1)*32          # how far behind him, in pixels of blur
far=cv2.GaussianBlur(far.astype(np.float32),(0,0),6);o=np.zeros_like(L)
for i in range(len(R)):
    w=np.clip(1-np.abs(far-R[i])/((R[i]-R[i-1]) if i else R[1]),0,1)*(far<=R[i])+np.clip(1-np.abs(far-R[i])/((R[i+1]-R[i]) if i<len(R)-1 else 1),0,1)*(far>R[i]);o+=lay[i]*w[...,None]
bg=inv(o).clip(0,1)
# the water right round him stays as it was filmed, so he sits in it and not on it
wat=ss(395,440,ny)[...,None];bg=bg*(1-wat)+P*wat
near=cv2.GaussianBlur(cv2.dilate(him,np.ones((31,31))),(0,0),16);keep=(near*ss(560,600,ny))[...,None];bg=bg*(1-keep)+St*keep
# calm and dark behind the name, a little darker at the sides, deep water under the button
d=(.66*ss(235,20,ny)+.10*ss(20,-150,ny))[...,None];bg=bg*(1-d)+bg*np.array([.52,.22,.34],np.float32)*d
bg=bg*(1-.10*ss(300,380,ny)*ss(520,420,ny))[...,None]
sd=(ss(.62,1.05,np.abs(nx/240-1))*.30)[...,None];bg=bg*(1-sd*np.array([.6,1.,.9],np.float32))
a=ss(.06,.95,him)[...,None];o=bg*(1-a)+St*a
d=(ss(690,850,ny)*.80)[...,None];o=o*(1-d)+(o*np.array([.62,.30,.36],np.float32)+np.array([.10,.02,.07],np.float32))*d
np.savez('title_raw.npz',o=o.astype(np.float16),him=him.astype(np.float16));cv2.imwrite('title.png',(o*255+.5).clip(0,255).astype(np.uint8));cv2.imwrite('title_raw.jpg',cv2.resize((o*255).clip(0,255).astype(np.uint8),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA),[1,92])

cv2.imwrite('/home/user/bubblewoof/Game/web/art/title.webp',(o*255+.5).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
