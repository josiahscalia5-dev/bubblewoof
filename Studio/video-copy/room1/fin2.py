# fin2.py [pictures...] : ext2, ext4 and ext3 become the final tall pictures ext/.
# While a rainbow ring flies past, the strip under the video is not carried along but goes on along the lines of his wake (they all come from one point),
# so there is no border to be seen, and the ring above the video gets the very colours it has inside.
import sys,shutil
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
import tall2
from tall2 import *
WIN=((183,186,190,193),(216,218,223,226),(234,236,241,244),(256,258,263,266),(272,274,279,282),(289,291,296,299))
os.makedirs('ext',exist_ok=True)
for f in [int(v) for v in sys.argv[1:]] or range(331):
    s=f'ext2/{f:03d}.png' if f<60 else f'ext4/{f:03d}.png' if f<183 else f'ext3/{f:03d}.png';w=max(float(np.interp(f,p,(0,1,1,0))) for p in WIN)
    if w<=0: shutil.copyfile(s,f'ext/{f:03d}.png');continue
    P=cv2.imread(s).astype(np.float32)/255;E=canvas0(f);ra,rc=ring(f)
    if ra.max()>.05:
        m=(IN>0)&(ra>.8)&(y<330);g=np.ones(3,np.float32) if m.sum()<400 else (E[m].mean(0)/(rc[m].mean(0)+1e-3)).clip(.8,1.25).astype(np.float32)
        m=(IN>0)&(ra>.8)&(y<150)&(DO>2)
        if m.sum()>3000:                                                      # colours of the ring just inside the border -> just outside
            a=np.c_[rc[m],np.ones(m.sum(),np.float32)];b=E[m];R=np.eye(4)*m.sum()*.004;T0=np.vstack([np.diag(g),np.zeros(3)]);Mx=np.linalg.solve(a.T@a+R,a.T@b+R@T0).astype(np.float32)
            c2=(rc@Mx[:3]+Mx[3]).clip(0,1);up=(ra*(1-ss(640,800,y))*(1-(ss(0,4.5,DO)*IN)))[...,None];P=(P+(c2-(rc*g).clip(0,1))*up).clip(0,1)
    ks=(ss(0,4.5,np.minimum(x,480-x))*IN*(y>560)*w)[...,None];P=P*(1-ks)+E*ks
    r=y-283.;y1=np.where(y>841,841-(y-841)*.42,y);r1=y1-283.;x1=240+(x-240)*r1/np.maximum(r,1.)
    M=samp(P,np.where(y>841,x1,x),y1,K,-MX,-MT);a=(ss(841,847.4,y)*w)[...,None];save(f'ext/{f:03d}.png',P*(1-a)+M*a)
