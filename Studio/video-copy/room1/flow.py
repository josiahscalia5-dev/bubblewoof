# flow.py : how the water and the tunnel move in Room 1, picture by picture. Everything else uses these rules.
#  water: r = y-HZ (distance below the horizon). It grows by c[t]*r^PW per picture (measured on the video's own floating buttons and on the foam).
#  sideways: towards/away from the middle like r, plus the bend of the river. walls: maps.npy (maps3.py)
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
HZ,PW,N=283.,1.42,331
def gs(a,s):
    r=int(4*s+1);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();return np.convolve(np.pad(a,(r,r),mode='edge'),k,'valid')
MP=np.load('maps.npy')
_w=np.vstack([np.load('w0.npy'),np.load('w1.npy')])[:,1]
_k=np.r_[.15,_w];_t=np.arange(N);_ok=np.isfinite(_k)&~((_t>182)&(_t<199))&~(_t<4)&~((_t>273)&(_t<279));_ok[0]=True
_k=np.interp(_t,_t[_ok],_k[_ok]);_p=np.pad(_k,4,mode='edge');_k=np.median(np.lib.stride_tricks.sliding_window_view(_p,9),-1)
SP=gs(_k,3.);C=SP*1e-4*235.**2/252.**PW                       # speed of the water
SX=gs(MP[:,4],2.)*np.interp(_t,(138,146),(1,0))                 # bend: how far the far end goes sideways per picture (only in the curved part)
def BD(r): return np.interp(r,(0,100,195,260,367,522,735),(1.416,.69,0.,-.2,-.4,-.97,-1.3))     # the bend works on what is far away, and the other way close by
def back(t,x,y,n=1):
    """where a place on the water was n pictures earlier"""
    r=np.maximum(np.asarray(y,float)-HZ,1.);x=np.asarray(x,float)
    for i in range(n):
        q=(r**(1-PW)+(PW-1)*C[max(t-i,0)])**(1/(1-PW));x=240+(x-240)*q/r+SX[max(t-i,0)]*BD(r);r=q
    return x,HZ+r
def fore(t,x,y,n=1):
    """where a place on the water will be n pictures later"""
    r=np.maximum(np.asarray(y,float)-HZ,1.);x=np.asarray(x,float)
    for i in range(1,n+1):
        s=min(t+i,N-1);q=np.maximum(r**(1-PW)-(PW-1)*C[s],2000.**(1-PW))**(1/(1-PW));x=240+(x-SX[s]*BD(q)-240)*q/r;r=q
    return x,HZ+r
def wall(t,x,y):
    """where a place on the tunnel was one picture earlier"""
    v=MP[t];qx,qy=x-240.,y-320.;r=np.hypot(qx,qy)+1e-3;s,c=qy/r,qx/r
    k=np.maximum((v[0]+v[1]*s+v[2]*c+v[3]*s*s)*1e-4,-4e-4);g=1/np.maximum(1+k*r,.4)
    return 240+(qx-v[6]*1e-2*qy)*g+v[4],320+(qy+v[6]*1e-2*qx)*g+v[5]
if __name__=='__main__':
    np.set_printoptions(suppress=True,precision=3,linewidth=170)
    T=np.load('gold2.npy');A,b,W_=[],[],[];er=[]
    for n in range(int(T[:,0].max())+1):
        q=T[T[:,0]==n];ok=(np.abs(q[:,4]/(q[:,3]-HZ)-.255)<.05)&(q[:,5]/q[:,4]<.72);q=q[ok]   # only when seen alone and whole
        for i in range(len(q)):
            for j in range(i+1,len(q)):
                d=int(q[j,1]-q[i,1])
                if d!=6: continue
                t=int(q[j,1]);x,y=q[j,2],q[j,3];r=y-HZ;sa=sb=0.;X=x
                # carry it back 6 pictures with unknown bend a,b
                f=1.
                for k in range(d):
                    u=(r**(1-PW)+(PW-1)*C[t-k])**(1/(1-PW));z=u/r;X=240+(X-240)*z;sa=sa*z+SX[t-k];sb=sb*z-SX[t-k]*r;r=u
                er.append((n,t,HZ+r-q[i,3]));A.append((sa,sb*1e-3));b.append(q[i,2]-X)
    A,b=np.array(A),np.array(b);s=np.linalg.lstsq(A,b,rcond=None)[0];er=np.array(er)
    print('bend a',s[0],'b',s[1]*1e-3,'zero at r=',s[0]/(s[1]*1e-3),'| left over sideways error (6 pictures) px',np.abs(A@s-b).mean().round(2),'without bend',np.abs(b).mean().round(2),'| up/down error px',np.abs(er[:,2]).mean().round(2),er[:,2].mean().round(2),len(er))
    print('speed c x1000',(C[::15]*1000).round(2));print('bend SX',SX[:150:10].round(2))
