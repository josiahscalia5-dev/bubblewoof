# tall.py strips|make|look|sheet : the opening films as tall as the phone. The owner's own pictures (open/up, 720x1272, untouched) in the middle, above and below the strips of the film painter (vace/strip)
#   strips part parts [first last]  : sharpens the strips (Real-ESRGAN general v3, 720 wide)  -> up/top/NNNN.png 720x156 (+24 rows of film as a help), up/low/NNNN.png 720x252
#   make part parts [first last]    : film/NNNN.png 720x1680, colour step at the seam taken out, soft seam of a few pixels
#   look out.jpg pictures...        : finished pictures side by side       near out.jpg pictures... : both seams enlarged
import sys,os;S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';sys.path.insert(0,S+'bw/pylib')
import cv2,numpy as np,time
W=S+'tall/';UP=S+'bw/open/up/%04d.png';ST=S+'vace/strip/%s/%04d.png';K=1.5;TOP,LOW=156,252;ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
def src(side,n):return cv2.imread(ST%(side,n))         # strip of picture n (pictures 1..45: glide.py, one painted picture that glides along with the camera; from 41/46 on: chain.py)
def film(n):return cv2.imread(UP%n)
def strips(n,s):
    f=cv2.resize(film(n),(480,848),interpolation=cv2.INTER_AREA)
    for side in ('top','low'):
        o=W+f'up/{side}/{n:04d}.png'
        if os.path.exists(o):continue
        a=src(side,n)
        if a is None:continue
        h=a.shape[0];x=np.vstack([a,f[:24]]) if side=='top' else np.vstack([f[-24:],a]);x=cv2.copyMakeBorder(x,16,16,16,16,cv2.BORDER_REFLECT_101)[...,::-1].astype(np.float32)/255
        r=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[64:-64,64:-64,::-1].clip(0,1);r=r[:h*4] if side=='top' else r[24*4:]
        r=cv2.resize(r,(720,round(h*K)),interpolation=cv2.INTER_AREA);b=cv2.resize(a.astype(np.float32)/255,(720,round(h*K)),interpolation=cv2.INTER_CUBIC);r=.8*r+.2*b      # a little of the unsharpened picture stays: no hard paint look
        cv2.imwrite(o+'.tmp.png',(r.clip(0,1)*255+.5).astype(np.uint8));os.replace(o+'.tmp.png',o)
_d={}
def step(side,n):                                      # what is brighter or darker along the seam (one value per column)
    if (side,n) not in _d:
        a=cv2.imread(W+f'up/{side}/{n:04d}.png');f=film(n) if 1<=n<=398 else None
        if a is None or f is None:return None
        a=a.astype(np.float32);f=f.astype(np.float32);q=lambda v:cv2.GaussianBlur(v,(0,0),1.2)
        d=(f[1:9].mean(0)-a[-9:-1].mean(0)) if side=='top' else (f[-9:-1].mean(0)-a[1:9].mean(0));_d[side,n]=np.clip(d,-60,60)
    return _d[side,n]
def make(n):
    f=film(n).astype(np.float32);P=[None,f,None]
    for i,side in ((0,'top'),(2,'low')):
        a=cv2.imread(W+f'up/{side}/{n:04d}.png').astype(np.float32);h=a.shape[0];D=[step(side,k) for k in range(max(1,n-2),min(398,n+2)+1) if (k<229)==(n<229)];D=[d for d in D if d is not None];d0=np.mean(D,0)*.6+step(side,n)*.4
        dist=(np.arange(h)[::-1] if side=='top' else np.arange(h)).astype(np.float32);B=lambda q:cv2.GaussianBlur(d0[None],(0,0),q)[0];C=np.zeros((h,720,3),np.float32);L=[(0,2.),(6,6.),(16,14.),(40,30.),(100,48.)];bl=[B(q) for _,q in L]
        for y in range(h):
            t=dist[y];j=max(k for k,(v,_) in enumerate(L) if v<=t)
            if j+1<len(L):w=(t-L[j][0])/(L[j+1][0]-L[j][0]);c=bl[j]*(1-w)+bl[j+1]*w
            else:c=bl[-1]
            C[y]=c*(np.exp(-t/38.)*.75+.25*(1-.7*min(t/h,1)))
        e=(1.5*f[0]-.5*f[1])-(a[-1]+C[-1]) if side=='top' else (1.5*f[-1]-.5*f[-2])-(a[0]+C[0])      # what is still different in the very last row: gone within a few rows
        P[i]=a+C+cv2.GaussianBlur(e[None],(0,0),.6)[0][None]*(np.exp(-(dist+.5)/3.)[:,None,None]*.6+.4*np.exp(-(dist+.5)/9.)[:,None,None])
    T=np.vstack(P)
    return (T.clip(0,255)+.5).astype(np.uint8)
if __name__=='__main__':
    w=sys.argv[1]
    if w in('strips','make'):
        p,q=int(sys.argv[2]),int(sys.argv[3]);a,b=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (1,398);cv2.setNumThreads(1)
        if w=='strips':
            import onnxruntime as ort
            o=ort.SessionOptions();o.intra_op_num_threads=1;o.inter_op_num_threads=1;o.log_severity_level=3;s=ort.InferenceSession(S+'bw/dl/m_general/model.onnx',o,providers=['CPUExecutionProvider'])
            for d in('top','low'):os.makedirs(W+'up/'+d,exist_ok=True)
        else:os.makedirs(W+'film',exist_ok=True)
        for n in range(a+p,b+1,q):
            t=time.time()
            if w=='strips':strips(n,s)
            else:cv2.imwrite(W+f'film/{n:04d}.tmp.png',make(n),[cv2.IMWRITE_PNG_COMPRESSION,1]);os.replace(W+f'film/{n:04d}.tmp.png',W+f'film/{n:04d}.png')
            print(n,round(time.time()-t,1),flush=True)
    if w=='look':
        R=[]
        for n in map(int,sys.argv[3:]):b=cv2.resize(make(n),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);cv2.putText(b,str(n),(6,24),0,.8,(255,255,255),2);R.append(b)
        cv2.imwrite(sys.argv[2],np.hstack(R),[1,92])
    if w=='near':
        R=[]
        for n in map(int,sys.argv[3:]):a=make(n);b=np.vstack([a[40:290],a[1330:1580]]);cv2.putText(b,str(n),(6,34),0,1.1,(255,255,255),2);R.append(b)
        cv2.imwrite(sys.argv[2],np.hstack(R),[1,92])
