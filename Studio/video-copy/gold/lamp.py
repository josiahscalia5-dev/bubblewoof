# lamp.py : the lamp ring that crosses the second pair of glassy shapes (pictures 286..297): its circle -> lamp.npy
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';th=np.deg2rad(np.r_[np.arange(5,60,2),np.arange(120,176,2)]);G={286:(243,284,75),288:(243,283,82),290:(243,284,92),292:(243,288,108),293:(242,294,113),295:(241,300,133),297:(240,306,160)};k=sorted(G);o=[]
for f in range(286,298):
    a=cv2.imread(D+f'bw/r2/n/{f:03d}.png').astype(np.float32)/255;q=cv2.GaussianBlur(a[...,2]-a[...,0],(0,0),.8);p=np.array([np.interp(f,k,[G[t][i] for t in k]) for i in range(3)]);b=(-9,p)
    def m(c,r):
        return cv2.remap(q,(c[0]+r*np.cos(th)).astype(np.float32)[None],(c[1]+r*np.sin(th)).astype(np.float32)[None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
    for st,n in ((4,3),(2,3),(1,2),(.5,2)):
        c=b[1]
        for x in np.arange(-n,n+1)*st:
            for y in np.arange(-n,n+1)*st:
                for r in np.arange(-n,n+1)*st:
                    z=c+(x,y,r);s=float(np.median(m(z,z[2]))*1.0+np.mean(np.clip(m(z,z[2]),0,.6))-.8*np.mean(np.clip(m(z,z[2]+9),-.3,.6))-.4*np.mean(np.clip(m(z,z[2]-9),-.3,.6)))
                    if s>b[0]:b=(s,z)
    o.append((f,*b[1]));print(f,b[1].round(1),'%.2f'%b[0])
o=np.array(o);
for i in (1,2,3):o[:,i]=np.polyval(np.polyfit(o[:,0],o[:,i],3),o[:,0])
np.save('lamp.npy',o);print(o.round(1).tolist())
