# water.py A|B [seed] : the water below the film from the moment he sits (whirlpool pictures 375..398 = w) into the camera's way round him (cam/ext 154..201 = e, scenery without him), painted in one go.
# Before, it was a second copy of the water above it (every bubble twice). A = w370..398 + e154..165, B = e161..201. -> water/w0375.png .. water/e0201.png (576x168, film x -48..528, y 848..1016), sheet water/A_1.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/vace')
from film import *
part=sys.argv[1];seed=int(sys.argv[2]) if len(sys.argv)>2 else 1;OUT=D+f'vace/water{"" if seed==1 else "_s%d"%seed}/';os.makedirs(OUT,exist_ok=True)
S=[('w',n) for n in range(370,399)]+[('e',n) for n in range(154,166)] if part=='A' else [('e',n) for n in range(161,202)];L=5;MX=48;assert len(S)==41
def ext(n):                                        # 576x1120, the sign taken out
    a=cv2.resize(cv2.imread(D+f'bw/cam/ext/{n}.png'),(576,1120),interpolation=cv2.INTER_AREA);m=np.zeros((1120,576),np.uint8);m[TOP+800:TOP+842,MX+306:MX+478]=255 if n<=160 else 0
    return cv2.inpaint(a,m,5,cv2.INPAINT_TELEA) if m.any() else a
def known(k,n):
    p=OUT+f'{k}{n:04d}.png'
    if os.path.exists(p):return cv2.imread(p)
    if k=='w' and n<375:
        b=np.zeros((LOW,576,3),np.uint8);b[:,MX:MX+480]=cv2.imread(D+f'vace/strip/low/{n:04d}.png');return b
V=[];M=[];FILM=[]
for i,(k,n) in enumerate(S):
    c=np.zeros((1120,576,3),np.uint8);m=np.full((1120,576),255,np.uint8)
    if k=='w':c[TOP:TOP+848,MX:MX+480]=small(n);m[TOP:TOP+848,MX:MX+480]=0
    else:c[:TOP+848]=ext(n)[:TOP+848];m[:TOP+848]=0
    s=known(k,n) if i<L else None
    if s is not None:
        q=slice(MX,MX+480) if k=='w' else slice(0,576);c[TOP+848:,q]=s[:,q];m[TOP+848:,q]=0
    V.append(c[752:1120]);M.append(m[752:1120])
name=f'water{part}_{seed}';t=time.time();r=[128,368];job(name,V,M,'sea',rows=r,seed=seed);o=take(name,9000);R=[]
for i,(k,n) in enumerate(S):
    v,p=V[i],o[i].astype(np.float32);kk=slice(r[0],368-LOW);d=v[kk].astype(np.float32)-p[:368-LOW-r[0]];w=np.linspace(0,1,d.shape[0]);e=(d*w[:,None,None]).sum(0)/w.sum()
    if k=='w':e[:MX]=e[MX+4];e[MX+480:]=e[MX+475]
    e=cv2.GaussianBlur(e[None],(0,0),40)[0];s=p[-LOW:];s=(s+e[None]*np.linspace(1,.35,LOW)[:,None,None]).clip(0,255).astype(np.uint8);f=OUT+f'{k}{n:04d}.png'
    if known(k,n) is None:cv2.imwrite(f,s)
    if i%4==0:
        g=V[i].copy();g[M[i]>127]=90;w2=V[i].copy();w2[-LOW:]=cv2.imread(f) if os.path.exists(f) else s;x=np.vstack([g,w2]);cv2.putText(x,f'{k}{n}',(6,22),0,.7,(255,255,255),2);R.append(x)
cv2.imwrite(OUT+f'{part}_{seed}.jpg',np.hstack(R),[1,88]);print(name,'%.0fs'%(time.time()-t),flush=True)
