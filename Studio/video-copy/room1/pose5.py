# pose5.py : where Room 1's toy sits (middle of his bottom) and how he leans in every picture, measured on the final cut-outs -> seat.npy, lean.npy
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
N=331
def gs(a,s):
    r=int(4*s+1);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();return np.convolve(np.pad(a,(r,r),mode='edge'),k,'valid')
def med(a,k): p=np.pad(a,(k//2,k//2),'edge');return np.median(np.lib.stride_tricks.sliding_window_view(p,k),-1)
yb,xb=np.mgrid[0:320,0:320].astype(np.float32);xb+=HX+.5;yb+=HY+.5
P=np.zeros((N,6))
for f in range(N):
    m=cv2.resize(cv2.imread(f'mat/{f:03d}.png',0),(320,320),interpolation=cv2.INTER_AREA)>127
    top=np.nonzero(m.any(1))[0].min()+HY;bot=np.nonzero(m.any(1))[0].max()+HY;h=bot-top
    pom=m&(yb<top+.30*h);c1=np.array([xb[pom].mean(),yb[pom].mean()])
    # lean: axis through the pompom's middle and the body's middle; paws: lowest points left and right
    bod=m&(yb>top+.62*h);c2=np.array([xb[bod].mean(),yb[bod].mean()])
    L=[]
    for side in(-1,1):
        q=m&((xb-c2[0])*side>38)&((xb-c2[0])*side<95);L.append((xb[q].mean(),yb[q&(yb>bot-60)].mean() if (q&(yb>bot-60)).any() else np.nan))
    u=c1-c2;P[f]=[*c1,*c2,np.arctan2(u[0],-u[1]),0]
    ph=P[f,4];al=(xb-c2[0])*(-np.sin(ph))+(yb-c2[1])*np.cos(ph);ac=(xb-c2[0])*np.cos(ph)+(yb-c2[1])*np.sin(ph)
    k=m&(np.abs(ac)<16);P[f,5]=np.percentile(al[k],99.5)
t=np.arange(N);tl=P[:,4];rest=np.median(tl[205:300]);tl=gs(med(tl,5),1.6)-rest;on=np.interp(t,(18,32,132,150),(0,1,1,0));tl=tl*on
sl=gs(med(P[:,5],5),1.2);x=gs(med(P[:,2],5),1.2);y=gs(med(P[:,3],3),.8);s=np.c_[x-np.sin(tl)*sl,y+np.cos(tl)*sl]
np.save('seat.npy',s);np.save('lean_real.npy',tl);np.save('lean.npy',tl*0)      # he leans into the bends, but the water stays level: steering always goes level;open('seat1.ok','w').write('ok')
np.set_printoptions(suppress=True,precision=1,linewidth=190);print(np.c_[t,np.degrees(P[:,4]),np.degrees(tl),s,P[:,2:4]][::12])
