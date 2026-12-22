# thin.py : the thin grey ring in the bend (pictures 204..223): its circle, measured -> thin.npy
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/'
P={204:(346,359,69),206:(313,359,75),208:(297,355,82.5),210:(270.9,352.6,91.4),212:(262.9,346.9,101.7),214:(245.7,343.4,115.4),216:(236.6,343.4,136),218:(234.3,343.4,165.7),220:(228.6,338.9,206.9),222:(241.1,346.9,271)}
k=sorted(P);th=np.deg2rad(np.arange(-172,-8,2.));o=[]
for f in range(204,224):
    a=cv2.imread(D+f'bw/r2/n/{f:03d}.png').astype(np.float32)/255;Rr=cv2.GaussianBlur(a[...,2]-.35*a[...,0],(0,0),.7);p=np.array([np.interp(f,k,[P[q][j] for q in k]) if f<=222 else P[222][j]+(P[222][j]-P[220][j])*.5*(f-222)*(1.2 if j==2 else 1) for j in range(3)]);best=(-9,p)
    for st,sp in ((3,4),(1,3),(.5,2)):
        c=best[1]
        for x in np.arange(-sp,sp+1)*st:
            for y in np.arange(-sp,sp+1)*st:
                for r in np.arange(-sp,sp+1)*st:
                    q=c+(x,y,r)
                    def m(d):
                        X=q[0]+(q[2]+d)*np.cos(th);Y=q[1]+(q[2]+d)*np.sin(th);ok=(X>2)&(X<477)&(Y>2)&(Y<840)
                        return cv2.remap(Rr,X.astype(np.float32)[None],Y.astype(np.float32)[None],cv2.INTER_LINEAR)[0],ok
                    g=max(3.5,.045*q[2]);(i,k0),(u,k1),(v,k2)=m(0),m(g),m(-g);w=k0&k1&k2
                    if w.sum()<20:continue
                    s=float(np.clip(i-np.maximum(u,v),-.05,.10)[w].mean())
                    if s>best[0]:best=(s,q)
    o.append((f,*best[1],best[0]));print(f,best[1].round(1),'%.3f'%best[0],'first guess',p.round(1))
np.save('thin.npy',np.array(o))
