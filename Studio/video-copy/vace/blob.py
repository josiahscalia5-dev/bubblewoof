# blob.py [seed] : pictures 194..201 below the film: a flesh-coloured lump stood at the right in the steel of the drum. Only that corner (film x 320..480) is painted again. -> strip/low (the old ones stay in strip/low_old)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/vace')
from film import *
import shutil
seed=int(sys.argv[1]) if len(sys.argv)>1 else 1;a0,A,Z,X=177,194,201,316;y0=752;r=[128,368];V=[];M=[];st=lambda n:cv2.imread(D+f'vace/strip/low_old/{n:04d}.png') if os.path.exists(D+f'vace/strip/low_old/{n:04d}.png') else cv2.imread(D+f'vace/strip/low/{n:04d}.png')
for n in range(a0,a0+41):
    c,m=canvas(n);c[-LOW:]=st(n);m[-LOW:]=0
    if A<=n<=Z:m[-LOW:,X:]=255
    V.append(c[y0:]);M.append(m[y0:])
name=f'blob_{seed}';t=time.time();job(name,V,M,'drum',rows=r,seed=seed);o=take(name,9000);R=[];os.makedirs(D+'vace/strip/low_old',exist_ok=True)
for n in range(A,Z+1):
    i=n-a0;v,p=V[i],o[i].astype(np.float32);k=slice(r[0],368-LOW);d=v[k].astype(np.float32)-p[:368-LOW-r[0]];w=np.linspace(0,1,d.shape[0]);e=(d*w[:,None,None]).sum(0)/w.sum();e=cv2.GaussianBlur(e[None],(0,0),30)[0]
    s=p[-LOW:]+e[None]*np.linspace(1,.35,LOW)[:,None,None];b=st(n).astype(np.float32);a=np.clip((np.arange(480)-X-4)/16.,0,1)[None,:,None];q=(b*(1-a)+s*a).clip(0,255).astype(np.uint8)
    f=D+f'vace/strip/low_old/{n:04d}.png';os.path.exists(f) or shutil.copy(D+f'vace/strip/low/{n:04d}.png',f);cv2.imwrite(D+f'vace/strip/blob_{seed}_{n:04d}.png',q)
    c=V[i].copy();c[-LOW:]=b.astype(np.uint8);c2=V[i].copy();c2[-LOW:]=q;R.append(np.vstack([c,c2]))
cv2.imwrite(D+f'vace/strip/{name}.jpg',np.hstack(R),[1,88]);print(name,'%.0fs'%(time.time()-t),flush=True)
