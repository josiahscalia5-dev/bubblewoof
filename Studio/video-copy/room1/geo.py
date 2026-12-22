# per picture: where he sits, how he leans, the trail's lines, and the way the water runs. Saved once, used everywhere.
from importlib.machinery import SourceFileLoader
rl=SourceFileLoader('rl','rl.py').load_module();cv2,np=rl.cv2,rl.np
def med(a,n): 
    p=np.pad(a,(n//2,n//2),mode='edge');return np.median(np.lib.stride_tricks.sliding_window_view(p,n),-1)
def gs(a,s):
    r=int(4*s+1);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum();return np.convolve(np.pad(a,(r,r),mode='edge'),k,'valid')
def lines():
    L=np.load('trail_raw.npy');t=np.arange(361);turn=rl.ss(168,175,t)*(1-rl.ss(221,227,t))
    bad=(L[:,4]<150)|(L[:,5]<250)|((t>138)&(t<160))|((t>250)&(t<270))|((t>284)&(t<296))
    o=[]
    for i in range(4):
        a=L[:,i].copy();a[bad&(turn<.01)]=np.interp(t[bad&(turn<.01)],t[~bad],a[~bad])
        o.append(gs(med(a,9),4)*(1-turn)+gs(med(a,3),.8)*turn)
    return np.array(o).T                    # pink a,b ; purple a,b   (x = a + b*(y-700))
class Geo:
    def __init__(s):
        s.L=lines();a1,b1,a2,b2=s.L.T
        s.axis=np.stack([(b1+b2)/2,np.ones(361)],1);s.axis/=np.hypot(*s.axis.T)[:,None]      # the way the trail runs, down the screen
        spread=np.clip((b2-b1)/(a2-a1),1/330.,1/150.);s.apexy=700-1/spread                     # where trail and foam lines meet
        s.apex=np.stack([(a1+a2)/2+(b1+b2)/2*(s.apexy-700),s.apexy],1)
        k=np.load('maps.npy');s.speed=gs(np.clip(k[:,0],2.2,5.),6)
G=Geo()
if __name__=='__main__':
    np.set_printoptions(precision=2,suppress=True,linewidth=150)
    i=[0,20,60,100,130,150,172,181,187,194,200,206,212,219,230,240,250,260,280,300,340,360]
    print(np.c_[i,G.L[i],G.axis[i],G.apex[i],G.speed[i]])
