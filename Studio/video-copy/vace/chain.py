# chain.py top|low [first last] : paints the strip above (104 film pixels) or below (168) the owner's opening film, picture 41..398, in pieces of 41 pictures;
# every piece begins with the last 5 pictures of the piece before it, so nothing jumps. Goes on where it stopped. -> strip/top/NNNN.png, strip/low/NNNN.png, sheets strip/*.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/vace')
from film import *
side=sys.argv[1];A,Z=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (41,398);N,L=41,5
O=D+'vace/strip/'+side+'/%04d.png';y0,y1=(0,304) if side=='top' else (752,1120);r=[0,176] if side=='top' else [128,368]
def words(n):
    if side=='top':return 'top' if n<158 else 'zoom' if n<172 else 'drum' if n<246 else 'swirl' if n<296 else 'world'
    return 'bottom' if n<150 else 'zoom' if n<172 else 'drum' if n<246 else 'swirl' if n<296 else 'world'
def still(n):                                     # the pictures 1..45: the camera stands still, one painted strip for all
    p=cv2.imread(D+('sd/t/top.png' if side=='top' else 'sd/t/bot.png'));return p[:TOP] if side=='top' else p[-LOW:]
TURN=cv2.imread(D+'bw/cam/out/154.png')[:,72:792]                                                  # first picture of the camera turn: the opening must run into it
def end(n):                                       # from picture 376 on the camera stands still in the new world: above is the turn's knitted wall; below the water of the turn from picture 396 on
    if side=='top' and n>=376:return cv2.resize(TURN[:156],(480,TOP),interpolation=cv2.INTER_AREA)
    if side=='low' and n>=396:return cv2.resize(TURN[1428:],(480,LOW),interpolation=cv2.INTER_AREA)
def known(n):return cv2.imread(O%n) if os.path.exists(O%n) else still(n) if n<=45 else end(n)
a=A
while a<Z:
    z=min(a+N-1,398);a0=z-N+1 if z-a+1<N else a
    if all(os.path.exists(O%n) for n in range(a0,z+1)):a=z-L+1 if z<398 else 999;continue
    V=[];M=[]
    for i,n in enumerate(range(a0,z+1)):
        c,m=canvas(n);s=known(n)
        if s is not None:
            if side=='top':c[:TOP]=s;m[:TOP]=0
            else:c[-LOW:]=s;m[-LOW:]=0
        V.append(c[y0:y1]);M.append(m[y0:y1])
    name=f'{side}{a0:03d}';t=time.time();job(name,V,M,words((a0+z)//2),rows=r,seed=int(os.environ.get('SEED','1')));o=take(name,9000);R=[]
    for i,n in enumerate(range(a0,z+1)):
        v,p,m=V[i],o[i].astype(np.float32),M[i];k=slice(TOP,r[1]) if side=='top' else slice(r[0],368-LOW)          # rows that are known, near the seam
        d=(v[k].astype(np.float32)-p[slice(TOP,r[1]) if side=='top' else slice(0,368-LOW-r[0])]);w=np.linspace(1,0,d.shape[0]) if side=='top' else np.linspace(0,1,d.shape[0])
        e=(d*w[:,None,None]).sum(0)/w.sum();e=cv2.GaussianBlur(e[None],(0,0),40)[0]                                    # small colour difference to the film along the seam
        s=p[:TOP] if side=='top' else p[-LOW:];h=len(s);q=np.linspace(.35,1,h) if side=='top' else np.linspace(1,.35,h);s=(s+e[None]*q[:,None,None]).clip(0,255).astype(np.uint8)
        k=known(n)
        if not os.path.exists(O%n):cv2.imwrite(O%n,s if k is None else k)
        if i%4==0:
            g=V[i].copy();g[M[i]>127]=90;w2=V[i].copy();st=cv2.imread(O%n)
            if side=='top':w2[:TOP]=st
            else:w2[-LOW:]=st
            R.append(np.vstack([g,w2]))
    cv2.imwrite(D+f'vace/strip/{name}.jpg',np.hstack(R),[1,84]);print(name,a0,z,words((a0+z)//2),'%.0fs'%(time.time()-t),flush=True)
    if z>=398:break
    a=z-L+1
print(side,'done',flush=True)
