# pose3.py : final seat point and lean for every picture, smooth over time
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
from geo import med,gs
R=np.load('re0.npy');F=R[:,0].astype(int);hat,body,sl,ok=R[:,1:3],R[:,3:5],R[:,5],R[:,6]>0
u=hat-body;tl=np.unwrap(np.arctan2(u[:,0],-u[:,1]));t=np.arange(361)
k=ok&np.isfinite(tl);tl=np.interp(t,F[k],tl[k]);bx=np.interp(t,F[k],body[k,0]);by=np.interp(t,F[k],body[k,1]);sl=np.interp(t,F[k],sl[k])
calm=(1-rl_ss(168,175,t)*(1-rl_ss(221,227,t))) if 0 else (1-ss(168,175,t)*(1-ss(221,227,t)))
tl=gs(med(tl,3),1.)*(1-calm)+gs(med(tl,9),3.)*0*calm              # upright except in the turns
sl=gs(med(sl,7),1.5);sx=gs(med(bx,3),.8)-np.sin(tl)*sl;sy=gs(med(by,3),.8)+np.cos(tl)*sl
np.save('lean.npy',tl);np.save('seat.npy',np.c_[sx,sy])
np.set_printoptions(suppress=True,precision=1,linewidth=170);print(np.c_[t,np.degrees(tl),sx,sy,sl][[0,20,60,100,118,124,128,132,136,150,160,166,176,182,187,192,197,202,206,212,218,224,230,240,250,256,262]])
