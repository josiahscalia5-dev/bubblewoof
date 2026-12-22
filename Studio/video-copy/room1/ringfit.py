# ringfit.py : circle (middle, radius of its yellow line) of every rainbow ring in every picture -> rings.npy [ring, picture, cx, cy, r]
# 1/r falls evenly from picture to picture, so the circle is known too when it has just left the video.
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
SPAN=[(168,186),(207,219),(224,237),(254,260),(264,275),(280,292)]             # pictures where each ring is big enough and still in the video
def yellow(f):
    n=lp(raw(f),1.2);b,g,r=n[...,0],n[...,1],n[...,2];return np.minimum(r,g)-b,n
def circle(f,c,r0):
    Y,n=yellow(f);P=[]
    for th in np.radians(np.arange(-172,-7,3)):
        R=np.arange(r0*.84,r0*1.17,.5);x=(c[0]+R*np.cos(th)).astype(np.float32);y=(c[1]+R*np.sin(th)).astype(np.float32);ok=(x>2)&(x<477)&(y>2)
        v=samp(Y,x[None],y[None],1.,0,0,cv2.INTER_LINEAR)[0];v[~ok]=-1;i=int(v.argmax())
        if v[i]>.33 and 2<i<len(R)-3 and ok[i-2:i+3].all(): P.append((x[i],y[i]))
    if len(P)<7: return None
    P=np.array(P,float);w=np.ones(len(P))
    for _ in range(12):
        A=np.c_[P,np.ones(len(P))]*w[:,None];s=np.linalg.lstsq(A,-(P**2).sum(1)*w,rcond=None)[0];cx,cy=-s[0]/2,-s[1]/2;r=np.sqrt(max(cx*cx+cy*cy-s[2],1));e=np.abs(np.hypot(P[:,0]-cx,P[:,1]-cy)-r);w=1/(1+(e/1.5)**2)
    return cx,cy,r,np.median(e),len(P)
if __name__=='__main__':
    np.set_printoptions(suppress=True,precision=2,linewidth=170);out=[]
    chart=[(170,115),(212,115),(230,100),(254,113),(270,103),(286,97)]          # (picture, radius of the yellow line) read off a chart
    for k,(a,b) in enumerate(SPAN):
        t0,r0=chart[k];c=(240.,345.);got={}
        for step in(1,-1):
            r=r0;c=(240.,345.);t=t0 if step>0 else t0-1;hist=[]
            while a<=t<=b:
                q=circle(t,c,r)
                if q is None: break
                got[t]=q;hist.append(1/q[2]);c=q[:2];g=(hist[-1]-hist[-2]) if len(hist)>1 else (-.0006 if step>0 else .0006);r=1/max(hist[-1]+g,.0015);t+=step
        T=np.array(sorted(got));Q=np.array([got[t] for t in T]);big=Q[:,2]>95
        if big.sum()<4: big=Q[:,2]>70
        p=np.polyfit(T[big],1/Q[big,2],1,w=np.sqrt(Q[big,2]));print('ring',k+1,'passes at picture',(-p[1]/p[0]).round(2),'slope',p[0].round(6));print(np.c_[T,Q,1/np.polyval(p,T)])
        cx=np.polyfit(1/Q[big,2],Q[big,0],1);cy=np.polyfit(1/Q[big,2],Q[big,1],1)
        for t in range(int(T[0]),int(-p[1]/p[0])+1):
            i=np.polyval(p,t);r=1/i;d=got.get(t)
            out.append([k,t,*(d[:3] if d and d[2]<330 else (np.polyval(cx,i),np.polyval(cy,i),r))])
    np.save('rings.npy',np.array(out));o=np.array(out);print(o[o[:,4]>200])
