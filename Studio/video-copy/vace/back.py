# back.py first known [seed] : paints the strip ABOVE the girl's film again, backwards: 41 pictures from `first` on; the ones from `known` on are already right (strip/top or strip/back) and show the painter
# what is there (three towels, no cord on the star, whole bun). -> strip/back/NNNN.png (480x104), sheet strip/back_FIRST_SEED.jpg. The old strips stay as they are.
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/vace')
from film import *
a0,kn=int(sys.argv[1]),int(sys.argv[2]);seed=int(sys.argv[3]) if len(sys.argv)>3 else 1;N=41;y0,y1,r=0,304,[0,176];OUT=D+f'vace/strip/back{"" if seed==1 else "_s%d"%seed}/';os.makedirs(OUT,exist_ok=True)
def known(n):
    for p in (OUT,D+'vace/strip/top/'):
        if os.path.exists(p+'%04d.png'%n):return cv2.imread(p+'%04d.png'%n)
V=[];M=[]
for i in range(N):
    n=a0+i;c,m=canvas(n)
    if n>=kn:c[:TOP]=known(n);m[:TOP]=0
    V.append(c[y0:y1]);M.append(m[y0:y1])
name=f'back{a0:03d}_{seed}';t=time.time();job(name,V,M,'top',rows=r,seed=seed);o=take(name,9000);R=[]
for i in range(N):
    n=a0+i;v,p,m=V[i],o[i].astype(np.float32),M[i];k=slice(TOP,r[1]);d=v[k].astype(np.float32)-p[k];w=np.linspace(1,0,d.shape[0])
    e=(d*w[:,None,None]).sum(0)/w.sum();e=cv2.GaussianBlur(e[None],(0,0),40)[0];s=p[:TOP];s=(s+e[None]*np.linspace(.35,1,TOP)[:,None,None]).clip(0,255).astype(np.uint8)
    if n>=kn:s=known(n)
    cv2.imwrite(OUT+'%04d.png'%n,s)
    if i%4==0:
        g=V[i].copy();g[M[i]>127]=90;w2=V[i].copy();w2[:TOP]=s;R.append(np.vstack([g,w2]))
cv2.imwrite(D+f'vace/strip/{name}.jpg',np.hstack(R),[1,88]);print(name,a0,a0+N-1,'%.0fs'%(time.time()-t),flush=True)
