# ringfit2.py : exact circles while the rings leave the video (matched with their own colours) -> ringc.npy [ring, picture, cx, cy, r], ringp.npy (colours from inside to outside)
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
A=np.load('rings.npy');U=np.arange(.4,1.6,.004);rows=[]
for f in (178,182,214,216,233,234,256,257,272,273,288,289,290):
    q=A[A[:,1]==f][0];n=lp(raw(f),.8);o=[]
    for th in np.radians(np.arange(-150,-29,3)):
        x=q[2]+U*q[4]*np.cos(th);y=q[3]+U*q[4]*np.sin(th);v=samp(n,x[None].astype(np.float32),y[None].astype(np.float32),1.)[0];v[~((x>1)&(x<479)&(y>1))]=np.nan;o.append(v)
    rows.append(np.nanmedian(np.stack(o),0))
P=np.nanmedian(np.stack(rows),0);np.save('ringp.npy',np.c_[U,P])
START=[(182,188),(216,222),(234,240),(256,263),(272,278),(289,295)]
yy,xx=np.mgrid[0:848:3,0:480:3].astype(np.float32)
def cost(n,cx,cy,r):
    u=np.hypot(xx-cx,yy-cy)/r;m=(u>.72)&(u<1.24)&(yy<cy-15);k=m.sum()
    if k<900: return 9.,k
    m2=(u>.5)&(u<1.5)&(yy<cy-15);p=np.stack([np.interp(u[m],U,P[:,i]) for i in range(3)],-1);return float(np.abs(n[m]-p).mean()),k
out=[]
for k,(a,b) in enumerate(START):
    q=A[(A[:,0]==k)&(A[:,1]==a)][0];r=q[4];cx,cy=q[2],q[3];h=[(a-1,1/A[(A[:,0]==k)&(A[:,1]==a-1)][0][4])]
    for t in range(a,b+1):
        n=lp(raw(t),1.)[::3,::3];g=(h[-1][1]-h[-2][1]) if len(h)>1 else -.0009
        if t==a: R=np.linspace(r*.94,r*1.06,13)
        else: R=1/np.linspace(max(h[-1][1]+g*1.7,.0008),h[-1][1]+g*.35,40)
        best=min((cost(n,cx,cy+dy,v)[0],v,dy) for v in R for dy in(-12,-6,0,6,12))
        if best[0]<.16:
            e,v,dy=best
            best=min((cost(n,cx+dx,cy+dy+d2,v*s)[0],v*s,dy+d2,dx) for s in(.97,.98,.99,1.,1.01,1.02,1.03) for d2 in(-4,-2,0,2,4) for dx in(-6,-3,0,3,6));e,v,dy,dx=best
            cx+=dx*.7;cy+=dy*.7;h.append((t,1/v));ok=1
        else: e=best[0];i=h[-1][1]+(g if len(h)<3 else min(g,(h[-1][1]-h[-3][1])/2));ok=0;v=1/i if i>.0006 else 9999.;h.append((t,max(i,1e-6)))
        out.append((k,t,cx,cy,v));print('ring',k+1,'picture',t,'middle',round(cx),round(cy),'r',round(v,1),'match' if ok else 'carried on',round(e,3))
B=[tuple(r) for r in A if not any(r[0]==o[0] and r[1]==o[1] for o in out) and r[1]<START[int(r[0])][0]]
o=np.array(sorted(B+out));np.save('ringc.npy',o)
