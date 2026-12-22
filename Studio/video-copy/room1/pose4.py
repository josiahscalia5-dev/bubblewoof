# pose4.py : where he sits and how he leans in every picture, measured on the final cut-outs -> seat.npy, lean.npy
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
from geo import med,gs
yb,xb=np.mgrid[0:320,0:320].astype(np.float32);xb+=HX+.5;yb+=HY+.5
P=np.zeros((361,7))
for f in range(361):
    A=cv2.resize(cv2.imread(f'mat/{f:03d}.png',0),(320,320),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    n=lp(raw(f)[HY:HY+320,HX:HX+320],1.);b,g,r=n[...,0],n[...,1],n[...,2];m=A>.5
    hat=m&(r-b<.22)&(b-g>.07)&(r-g>.02);body=m&(r-b>.24)&(r-g>.18)
    big=lambda q:(lambda k:(k[1]==1+k[2][1:,4].argmax()) if k[0]>1 else q)(cv2.connectedComponentsWithStats(cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))))
    hat,body=big(hat),big(body);h=np.array([xb[hat].mean(),yb[hat].mean()]);c=np.array([xb[m].mean(),yb[m].mean()])
    u=h-c;u/=np.hypot(*u);al=(xb-c[0])*(-u[0])+(yb-c[1])*(-u[1]);ac=(xb-c[0])*(-u[1])+(yb-c[1])*u[0]
    k=m&(np.abs(ac)<16);s=np.percentile(al[k],99.6) if k.any() else 0;P[f]=[*h,*c,s,hat.sum(),m.sum()]
np.save('pose4.npy',P);t=np.arange(361);u=P[:,:2]-P[:,2:4];tl=np.unwrap(np.arctan2(u[:,0],-u[:,1]))
calm=1-ss(168,175,t)*(1-ss(221,227,t));raw_t=np.degrees(tl).copy();tl=gs(med(tl,3),1.)*(1-calm)
sl=gs(med(P[:,4],5),1.);x=gs(med(P[:,2],3),.8)-np.sin(tl)*sl;y=gs(med(P[:,3],3),.8)+np.cos(tl)*sl
old=np.load('seat.npy');ol=np.load('lean.npy');np.save('seat_old.npy',old);np.save('lean_old.npy',ol);np.save('seat.npy',np.c_[x,y]);np.save('lean.npy',tl)
np.set_printoptions(suppress=True,precision=1,linewidth=190)
i=[0,20,60,100,118,122,124,126,128,130,132,133,134,135,136,140,150,156,160,166,172,176,182,187,192,197,202,206,212,218,224,230,236,240,246,250,252,254,256,262,270,290,312,340,360]
print(np.c_[t,raw_t,np.degrees(tl),x,y,old,P[:,4],P[:,5]/100,P[:,6]/100][i])
