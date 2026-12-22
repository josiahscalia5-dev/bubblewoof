# redo.py : paint everything around him flat in the doubtful pictures, so he can be cut out cleanly
import sys,glob
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
from pose2 import colours,E,xb,yb
Q=np.vstack([np.load(p) for p in sys.argv[2].split(',')]);F=Q[:,0].astype(int)
extra=set(int(v) for v in sys.argv[3].split(',')) if len(sys.argv)>3 and sys.argv[3] else set()
area=Q[:,5];good=(Q[:,6]<=.02*area)&(Q[:,7]<=.035*area)&(area>16500)&(Q[:,8]>5000)&(Q[:,9]>5000)&np.isfinite(Q[:,1])
good|=(F<37)&(area>24000)&(area<36000)
good&=~np.isin(F,list(extra))
g=np.nonzero(good)[0]
def seat_len(f,p,u):                                          # from the body middle down to his bottom
    m=cv2.resize(matte(f),(320,320),interpolation=cv2.INTER_AREA);al=(xb-p[0])*(-u[0])+(yb-p[1])*(-u[1]);ac=(xb-p[0])*(-u[1])+(yb-p[1])*u[0]
    k=(m>.5)&(np.abs(ac)<12)&(al>0);return al[k].max() if k.any() else np.nan
hat,body=Q[:,1:3].copy(),Q[:,3:5].copy();sl=np.full(len(F),np.nan)
for i in g:
    u=hat[i]-body[i];u/=np.hypot(*u);sl[i]=seat_len(F[i],body[i],u)
ok=good&(sl>30)&(sl<95);k=np.nonzero(ok)[0]
for a in(hat,body):
    for c in(0,1): a[:,c]=np.interp(F,F[k],a[k,c])
sl=np.interp(F,F[k],sl[k]);np.save(sys.argv[1]+'.npy',np.c_[F,hat,body,sl,ok])
todo=[i for i in range(len(F)) if not good[i]]
for i in todo:
    f=F[i];im,mg,H,S,V,c=colours(f);p=body[i];u=hat[i]-p;L=np.hypot(*u);u=u/L
    # follow him if he stands a little elsewhere than in between his neighbours
    for _ in range(3):
        al=(xb-p[0])*(-u[0])+(yb-p[1])*(-u[1]);ac=(xb-p[0])*(-u[1])+(yb-p[1])*u[0]
        q=c&(al>-(L+104))&(al<sl[i]-3)&(np.abs(ac)<100)&((np.abs(ac)<62)|(al>-82))&((np.hypot(ac,al+L+60)<43)|(al>-(L+26)))
    q=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_OPEN,E(1));q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,E(13))
    n,l,s,_=cv2.connectedComponentsWithStats(q);q=(l==1+s[1:,4].argmax()) if n>1 else q>0
    z=cv2.dilate(q.astype(np.uint8),E(8))>0
    z&=al<np.where(np.abs(ac)<44,sl[i]+3,sl[i]+9)
    a=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.5)[...,None]
    o=raw(f);o[:]=(.42,.55,.42);o[HY:HY+320,HX:HX+320]=im*a+np.array((.42,.55,.42),np.float32)*(1-a);save(f'pnt/{f:03d}.png',o)
print(' '.join(str(F[i]) for i in todo))
