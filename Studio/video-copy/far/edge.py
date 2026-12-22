# edge.py : inner edge of the second golden arch, measured in the game's own pictures: for every direction from the ring centre the radius (in ring radii) where gold turns into wool
from base import *
r=np.load('ring.npy');T=r[:,0].astype(int);P=r[:,1:4].copy()
def smooth(v,s,w=None):
    n=len(v);t=np.arange(n);o=np.zeros(n)
    for i in range(n):
        k=np.exp(-.5*((t-i)/s)**2);X=np.c_[np.ones(n),t-i,(t-i)**2];WX=X*k[:,None];o[i]=np.linalg.solve(X.T@WX,WX.T@v)[0]
    return o
ok=T<=66
Q=np.stack([smooth(P[ok,k],2.0) for k in range(3)],1);RING={int(t):q for t,q in zip(T[ok],Q)}
if __name__=='__main__':
    print('ring, measured minus smoothed, worst:',np.abs(P[ok]-Q).max(0).round(2))
    th=np.arange(-180,46,3)                        # 0 = right, -90 = top (y down), 45 = right below
    E=np.full((len(RING),len(th)),np.nan)
    for n,(i,(cx,cy,R)) in enumerate(RING.items()):
        a=cv2.GaussianBlur(ext(i),(0,0),.6);f=a[...,0]-a[...,1]
        rr=np.arange(.99,.60,-.004)
        for k,t in enumerate(np.radians(th)):
            x=(cx+rr*R*np.cos(t)).astype(np.float32);y=(cy+rr*R*np.sin(t)).astype(np.float32)
            v=cv2.remap(f,x[None],y[None],cv2.INTER_LINEAR)[0]
            if x.min()<100 and i<14:pass
            c=np.r_[0,np.cumsum(v)];q=np.arange(8,len(v)-10);before=(c[q]-c[q-8])/8;after=(c[q+10]-c[q+2])/8
            g=np.where((v[q]<4)&(v[q+1]>=4)&(before<-6)&(after>8))[0]
            if len(g):
                z=q[g[0]];E[n,k]=rr[z]-.004*(4-v[z])/(v[z+1]-v[z]+1e-6)
    np.save('edge.npy',E)
    m=np.nan_to_num((E-.7)/.3*255,nan=0).clip(0,255).astype(np.uint8);m=cv2.applyColorMap(m,cv2.COLORMAP_TURBO);m[np.isnan(E)]=0
    m=cv2.resize(m,None,fx=16,fy=12,interpolation=cv2.INTER_NEAREST)
    for k,t in enumerate(th):
        if t%30==0:cv2.putText(m,str(t),(k*16,12),0,.45,(255,255,255),1)
    for n,i in enumerate(RING):
        if i%6==0:cv2.putText(m,str(i),(0,n*12+12),0,.45,(255,255,255),1)
    show('/tmp/claude-0/s/518830892029/scratchpad/ref/edge.jpg',m)
    for i in (12,24,36,48,58):print(i,' '.join('%d:%.3f'%(t,e) for t,e in zip(th[::4],E[list(RING).index(i)][::4])))
