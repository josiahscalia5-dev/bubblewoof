import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
a=cv2.imread('lg/001.png').astype(np.float32)/255;n=a.shape[0];print(n);Y,X=np.mgrid[0:n,0:n].astype(np.float32);cx,cy,r=145,150,125;d=np.hypot(X-cx,Y-cy);bg=np.array([.6902,.6196,.0275],np.float32)
al=np.where(a>bg,(a-bg)/(1-bg),(bg-a)/bg).max(-1);al=np.clip((al-.05)/.95,0,1);F=np.clip(bg+(a-bg)/np.maximum(al,.02)[...,None],0,1);al*=ss(1.07,1.01,d/r)*.86
R=r*1.09;M=np.float32([[128/(2*R),0,-(cx-R)*128/(2*R)],[0,128/(2*R),-(cy-R)*128/(2*R)]]);p=cv2.warpAffine(cv2.GaussianBlur(np.dstack([F*al[...,None],al]),(0,0),.8),M,(128,128),flags=cv2.INTER_LINEAR);A=p[...,3];col=p[...,:3]/np.maximum(A,1e-3)[...,None]
cv2.imwrite('/home/user/bubblewoof/Game/web/art/bubble.webp',(np.dstack([col.clip(0,1),A])*255+.5).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,95])
t=cv2.resize(cv2.imread('title.png'),None,fx=.4,fy=.4)[330:458,40:168].astype(np.float32)/255;b=cv2.imread('/home/user/bubblewoof/Game/web/art/name.webp',-1)[690:790,300:720].astype(np.float32);b=b[...,:3]*b[...,3:]/255+60*(1-b[...,3:]/255);cv2.imwrite('bub.jpg',np.hstack([cv2.resize(t*(1-A[...,None])+col*A[...,None],(256,256))*255,cv2.resize(b,(1075,256))]))
