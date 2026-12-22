# geo.py : the second golden arch in Room 1's pictures 0..70: smooth ring (centre, radius) and its inner edge for every direction -> geo.npz
from base import *
UP=S+'/r1/up/%03d.png'
def film(i):
    """the game's own picture i, the piece of base.py; 0..11 are not in the game's Room 1 file (the camera turn shows them): from the enlarged original"""
    if i>=12:return ext(i)
    m=cv2.imread(UP%i).astype(np.float32);s=2.25/K;m=cv2.GaussianBlur(m,(0,0),.5)
    M=np.float32([[s,0,.5*s+2.25*X0-.5],[0,s,.5*s+2.25*Y0-.5]]);return cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def lamps(a):
    L=a.min(2);b=cv2.GaussianBlur(L,(0,0),1.0);m=(b>200).astype(np.uint8);n,lab,st,ce=cv2.connectedComponentsWithStats(m,connectivity=4);o=[]
    for k in range(1,n):
        x,y,w,h,s=st[k]
        if 25<s<900 and .5<w/h<2 and s>.55*w*h:
            v=(lab==k)*(b-195);o.append(((v*np.arange(W)[None]).sum()/v.sum(),(v*np.arange(H)[:,None]).sum()/v.sum(),s))
    return np.array(o)
def circle(p,w):
    A=np.c_[2*p[:,0],2*p[:,1],np.ones(len(p))]*w[:,None];c=np.linalg.lstsq(A,(p[:,0]**2+p[:,1]**2)*w,rcond=None)[0];return np.array([c[0],c[1],np.sqrt(c[2]+c[0]**2+c[1]**2)])
def follow(rng,cur,out):
    for i in rng:
        q=lamps(film(i))
        for _ in range(6):
            r=np.hypot(q[:,0]-cur[0],q[:,1]-cur[1]);ok=(abs(r-cur[2])<cur[2]*.06)&(q[:,1]<cur[1]+cur[2]*.33)
            if ok.sum()<5:break
            e=np.abs(r[ok]-cur[2]);cur=circle(q[ok,:2],1/np.maximum(e,1.))
        out[i]=(*cur,ok.sum())
def smooth(t,v,s,w):                    # local parabola, outliers count less and less
    o=np.zeros(len(t))
    for i in range(len(t)):
        k0=np.exp(-.5*((t-t[i])/s)**2)*w;X=np.c_[np.ones(len(t)),t-t[i],(t-t[i])**2];k=k0.copy()
        for _ in range(4):
            c=np.linalg.lstsq(X*k[:,None]**.5,v*k**.5,rcond=None)[0];e=np.abs(X@c-v);k=k0/np.maximum(1,e/(1.2*np.median(e[k0>.05])+1e-9))
        o[i]=c[0]
    return o
if __name__=='__main__':
    c=np.array([*px(290.7,272.1),125.6*K]);o={};follow(range(60,-1,-1),c.copy(),o);follow(range(61,72),np.array(o[60][:3]),o)
    t=np.array(sorted(o));P=np.array([o[i] for i in t]);w=P[:,3]/12
    Q=np.stack([smooth(t,P[:,0],4,w),smooth(t,P[:,1],6,w),1/smooth(t,1/P[:,2],5,w)],1)
    d=np.abs(P[:,:3]-Q);print('measured against smooth: mean',d.mean(0).round(2),'worst',d.max(0).round(2),'at',t[d.argmax(0)])
    for i in range(0,72,6):print(i,'centre (%.1f, %.1f) radius %.1f'%(Q[i,0]/K+X0+.33,Q[i,1]/K+Y0+.33,Q[i,2]/K),'lamps',int(P[i,3]))
    np.savez('geo.npz',t=t,ring=Q,raw=P)
