# sea.py : the rest of the strip below the arrival, pictures 330..398: known is what swirl/stitch.py took from the film (to 349, part of the strip) and the water of the camera turn (from 395); the painter fills what no picture ever showed.
#   sea.py ask    : both pieces into the painter's queue one after the other, results to strip/low/NNNN.png (480x168) and swirl/low/NNNN.png (720x252)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/vace')
from film import *
W=D+'bw/swirl/low/%04d';y0,y1=752,1120;WORDS=os.environ.get('WORDS','sea');SEED=int(os.environ.get('SEED','1'))
TURN=cv2.imread(D+'bw/cam/out/154.png')[:,72:792]
done={}
def known(n):                                     # strip 168x480 and how sure it is (1 known, 0 unknown)
    if n in done:return done[n],np.ones((168,480),np.float32)
    if n>=395:return cv2.resize(TURN[1428:],(480,168),interpolation=cv2.INTER_AREA),np.ones((168,480),np.float32)
    if n<=333:return cv2.resize(cv2.imread(W%n+'.png'),(480,168),interpolation=cv2.INTER_AREA),np.ones((168,480),np.float32)
    if n<=349:
        a=cv2.imread(W%n+'.water.png').astype(np.float32);m=cv2.imread(W%n+'.mask.png',0);m=(cv2.erode(m,np.ones((7,7),np.uint8))>250).astype(np.uint8);m[-4:]=0;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((15,15),np.uint8)).astype(np.float32)      # thin stripes are left to the painter too
        k=cv2.resize(m,(480,168),interpolation=cv2.INTER_AREA);s=cv2.resize(a*m[...,None],(480,168),interpolation=cv2.INTER_AREA)/np.maximum(k,1e-3)[...,None];return s.clip(0,255).astype(np.uint8),(k>.98).astype(np.float32)
    return np.zeros((168,480,3),np.uint8),np.zeros((168,480),np.float32)
for a0 in (330,358):
    z=a0+40;V=[];M=[];K_=[]
    KN=[known(n) for n in range(a0,z+1)];G=lambda i:0 if i==0 else 1+(i-1)//4
    for i,n in enumerate(range(a0,z+1)):
        c,m=canvas(n);s,k=KN[i];K_.append((s,k));k=np.min([KN[j][1] for j in range(len(KN)) if G(j)==G(i)],0)      # the painter works in groups of four pictures: known is only what is known in all four
        c[-168:]=np.where(k[...,None]>0,s,127).astype(np.uint8);m[-168:]=np.where(k>0,0,255);V.append(c[y0:y1]);M.append(m[y0:y1])
    name=f'sea{a0}';t=time.time();job(name,V,M,WORDS,rows=[128,368],seed=SEED);o=take(name,3000);R=[]
    for i,n in enumerate(range(a0,z+1)):
        p=o[i].astype(np.float32);v=V[i].astype(np.float32);s,k=K_[i];b=p[-168:];ref=np.concatenate([v[128:200],np.where(k[...,None]>0,s,0)]);got=p;w=np.concatenate([np.ones((72,480)),k])*np.concatenate([np.linspace(.2,1,72),np.ones(168)])[:,None]
        e=((ref-got)*w[...,None]).sum(0)/np.maximum(w.sum(0),1e-3)[:,None];e=cv2.GaussianBlur(e[None],(0,0),40)[0];b=(b+e[None]*np.linspace(1,.6,168)[:,None,None]).clip(0,255)
        g=cv2.GaussianBlur(cv2.erode(k,np.ones((9,9),np.uint8)),(0,0),3)[...,None] if 0<k.mean()<1 else k[...,None];f=s*g+b*(1-g);done[n]=f.clip(0,255).astype(np.uint8);cv2.imwrite(D+f'vace/strip/low/{n:04d}.png',done[n])
        if i%4==0:q=np.vstack([v,np.vstack([v[:200],f])]);R.append(q)
    cv2.imwrite(D+f'vace/strip/{name}.jpg',np.hstack(R).clip(0,255).astype(np.uint8),[1,86]);print(name,'%.0f s'%(time.time()-t),flush=True)
